"""The lead's watch on the Mac run agent (the Mac self-report): wakes the lead only when something happened on the Mac.

    python scripts/mac_watch.py            # one check: one line; exit 1 on a new event, 0 when none, 2 git failed
    python scripts/mac_watch.py --loop     # a check every 15 minutes, silent; exits (1) only on an event, one line

Run on this PC. A check fetches from origin only `master` and the `mac/*` branches (`refs/remotes/origin/...`),
reads the agent's heartbeat (`origin/mac/status`'s `status.json`, pushed by `scripts/mac_agent.py`) and the
assignments (`origin/master`'s `config/mac_assignments.json`), and finds the **events**:

- the status is `failed` or `blocked` (a failure is one event per failed run, whether the status says `failed` or
  `blocked` by it; any other blocking is one event per state, run and reason, its numbers ignored, until an `idle` or
  `running` status clears it);
- a recheck (Q-262: the status's `rechecks`, kept by the agent whatever its state) refused, or passed while its
  `mac/<run>` has not arrived: one event per run, origin/master commit `at` and outcome -- a failure already reported
  does not silence it, and a new refusal at a new origin/master is reported again;
- a result branch `mac/<run>` appeared since the last check (the first check only records the branches); for a
  **check run** (Q-265: `outputs: []`) the event names its verdict -- the summary in its `run.json` (exit, holds,
  verdict; `check_verdicts`) -- once, as every branch event is once;
- the agent's pinned packages (Q-269: the status's `packages`, kept by the agent whatever its state) `failed` or
  `refused`: one event per outcome, package file and reason (its numbers ignored), until a `satisfied` or `installed`
  outcome clears it;
- the heartbeat is older than `STALE_MIN` minutes, or absent, while an assignment remains (one not on a `mac/<run>`
  branch and not an acknowledged failure): the Mac asleep, off or stuck. Fired once; a fresh heartbeat clears it.
  With nothing remaining it is ignored.

Every event already reported is recorded in the state file (`--state`, default
`%LOCALAPPDATA%/stage2-extended-runs/mac-watch.json`) and never fires again. On an event the check writes the details
(the events, the status as read, the remaining assignments) to `mac-watch-latest.json` beside the state file and
prints one line naming it. `--loop` prints nothing on a check without an event; a fetch that fails `FETCH_FAILS`
times in a row is an event too. Reads and fetches only: no push, no record, no model session -- the lead runs the loop
once in the background and is woken by its exit.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import RUNS_DIR  # noqa: E402
from extended import mac_assignments as MA  # noqa: E402
from extended import mac_checks as MC  # noqa: E402  (Q-265: a check run's verdict words)

REMOTE = "origin"
STATUS = "status"                       # mac/status: the heartbeat, not a result
STATUS_FILE = "status.json"
STATE_DEFAULT = RUNS_DIR / "mac-watch.json"
DETAILS_NAME = "mac-watch-latest.json"
STALE_MIN = 90
INTERVAL_S = 900
FETCH_FAILS = 4
QUIET, EVENT, GIT_FAILED = 0, 1, 2
#: Q-269: the agent's provisioning outcomes that are events (its status's `packages.state`)
PACKAGES_BAD = ("failed", "refused")


class FetchFailed(RuntimeError):
    pass


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    out = subprocess.run(["git", *args], cwd=repo, capture_output=True, env=env, timeout=300)
    if check and out.returncode:
        raise FetchFailed(f"git {' '.join(args)}: {out.stderr.decode('utf-8', 'replace').strip()[:300]}")
    return out


def fetch(repo: Path, remote: str = REMOTE) -> None:
    _git(repo, "fetch", "--quiet", remote, f"+refs/heads/master:refs/remotes/{remote}/master",
         f"+refs/heads/mac/*:refs/remotes/{remote}/mac/*")


def read(repo: Path, remote: str = REMOTE) -> tuple[dict | None, list[str], MA.Book | None]:
    """The status as last fetched (None: none or unreadable), the result branches' run names, the assignments."""
    out = _git(repo, "show", f"refs/remotes/{remote}/mac/{STATUS}:{STATUS_FILE}", check=False)
    try:
        status = json.loads(out.stdout.decode("utf-8")) if out.returncode == 0 else None
    except ValueError:
        status = None
    prefix = f"refs/remotes/{remote}/mac/"
    refs = _git(repo, "for-each-ref", "--format=%(refname)", prefix).stdout.decode("utf-8").split()
    branches = sorted(r[len(prefix):] for r in refs
                      if r.startswith(prefix) and r[len(prefix):] != STATUS and MA.NAME.fullmatch(r[len(prefix):]))
    cfg = _git(repo, "show", f"refs/remotes/{remote}/master:{MA.CONFIG_REL}", check=False)
    try:
        book = MA.parse(cfg.stdout.decode("utf-8")) if cfg.returncode == 0 else None
    except MA.AssignmentError:
        book = None
    return status, branches, book


def check_verdicts(repo: Path, branches: list[str], book: MA.Book | None, remote: str = REMOTE) -> dict[str, str]:
    """For each branch of a check run (Q-265), its verdict's words from its `run.json` summary; unreadable: said."""
    out: dict[str, str] = {}
    for b in branches:
        run = book.by_name(b) if book is not None else None
        if run is None or not run.is_check:
            continue
        got = _git(repo, "show", f"refs/remotes/{remote}/mac/{b}:run.json", check=False)
        try:
            summary = json.loads(got.stdout.decode("utf-8"))["check"]["summary"]
            out[b] = MC.summary_words(summary)
        except (ValueError, KeyError, TypeError):
            out[b] = "its record's verdict unreadable"
    return out


def _age_min(status: dict | None, now: datetime) -> float | None:
    try:
        return (now - datetime.fromisoformat(status["time_utc"])).total_seconds() / 60
    except (TypeError, KeyError, ValueError):
        return None


def evaluate(status: dict | None, branches: list[str], book: MA.Book | None, memo: dict,
             now: datetime, verdicts: dict[str, str] | None = None) -> tuple[list[tuple[str, str]], list[str] | None]:
    """The new events as (key, words), and the remaining assignments (None: the file unreadable); `memo` updated.
    `verdicts`: a check run's verdict words by branch (Q-265), named in its branch's event."""
    events: list[tuple[str, str]] = []
    reported = set(memo.get("reported", []))
    acked = book.failures_acknowledged if book is not None else frozenset()
    remaining = None if book is None else [r.name for r in book.runs if r.name not in branches and r.name not in acked]
    known = memo.get("branches")
    if known is not None:
        for b in sorted(set(branches) - set(known)):
            if verdicts and b in verdicts:
                events.append((f"branch|{b}", f"new check branch mac/{b}: {verdicts[b]}"))
            else:
                events.append((f"branch|{b}", f"new result branch mac/{b}"))
    memo["branches"] = sorted(set(branches) | set(known or []))
    state = (status or {}).get("state")
    run, reason = (status or {}).get("run"), str((status or {}).get("reason") or "")
    names: list[str] = []
    if state == "failed" and run:
        names = [run]
    elif state == "blocked" and "unacknowledged failure" in reason:
        names = [n for n in (status or {}).get("failed_markers") or [] if n not in acked]
    if names:                                   # a failure: one event per failed run, ever
        new = [n for n in names if f"failure|{n}" not in reported]
        if new:
            events.append((f"failure|{new[0]}", f"{state} {', '.join(new)}: {reason[:200]}"))
        reported |= {f"failure|{n}" for n in names}
    elif state in ("failed", "blocked"):         # any other: once per state, run and reason (numbers ignored)
        key = f"state|{state}|{run}|{re.sub(r'[0-9.]+', '#', reason)}"
        if key not in reported:
            events.append((key, f"{state}{' ' + run if run else ''}: {reason[:200]}"))
            reported.add(key)
    elif state in ("idle", "running"):          # cleared: the same blocking later is a new event
        reported = {k for k in reported if not k.startswith("state|")}
    rechecks = (status or {}).get("rechecks")
    for name, r in sorted(rechecks.items() if isinstance(rechecks, dict) else []):
        if not isinstance(r, dict) or r.get("outcome") not in ("refused", "passed"):
            continue
        if r["outcome"] == "passed" and name in branches:
            continue
        key = f"recheck|{name}|{r.get('at')}|{r['outcome']}"
        if key in reported:
            continue
        at = str(r.get("at"))[:12]
        if r["outcome"] == "refused":
            found = "; ".join(str(f) for f in r.get("findings") or [])
            words = f"recheck of {name} refused at {at}: {str(r.get('reason') or '')[:200]}" + \
                (f" -- {found[:300]}" if found else "")
        else:
            words = f"recheck of {name} passed at {at} ({r.get('detail')}) but mac/{name} has not arrived"
        events.append((key, words))
        reported.add(key)
    pk = (status or {}).get("packages")                 # Q-269: the agent's pinned packages, kept whatever its state
    if isinstance(pk, dict) and pk.get("state") in PACKAGES_BAD:
        why = str(pk.get("reason") or "")
        key = f"packages|{pk['state']}|{pk.get('file_sha256')}|{re.sub(r'[0-9.]+', '#', why)}"
        if key not in reported:
            events.append((key, f"the Mac's pinned packages {pk['state']} ({pk.get('file')}): {why[:300]}"))
            reported.add(key)
    elif isinstance(pk, dict) and pk.get("state") in ("satisfied", "installed"):     # cleared: a later failure is new
        reported = {k for k in reported if not k.startswith("packages|")}
    age = _age_min(status, now)
    if age is not None and age <= STALE_MIN:
        memo["stale_reported"] = False
    elif (remaining is None or remaining) and not memo.get("stale_reported"):
        when = "no heartbeat on origin" if status is None else f"the heartbeat is {age:.0f} min old" if age is not None \
            else "the heartbeat has no time"
        left = "unknown (the assignment file is unreadable)" if remaining is None else str(len(remaining))
        events.append(("stale", f"{when} (over {STALE_MIN}), assignments remaining {left}: the Mac asleep, off or "
                                f"stuck"))
        memo["stale_reported"] = True
    memo["reported"] = sorted(reported)
    return events, remaining


def _load(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(path: Path, d: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def check(repo: Path, state_path: Path, *, now: Callable[[], datetime] = _now,
          remote: str = REMOTE) -> tuple[list[tuple[str, str]], str]:
    """One check: (the new events, one line). Raises FetchFailed when git cannot fetch or read."""
    memo = _load(state_path)
    try:
        fetch(repo, remote)
        status, branches, book = read(repo, remote)
    except (FetchFailed, OSError, subprocess.SubprocessError) as exc:
        memo["fetch_failures"] = int(memo.get("fetch_failures", 0)) + 1
        _save(state_path, memo)
        raise FetchFailed(str(exc)) from None
    memo["fetch_failures"] = 0
    t = now()
    known = set(memo.get("branches") or [])
    fresh = [b for b in branches if b not in known] if memo.get("branches") is not None else []
    events, remaining = evaluate(status, branches, book, memo, t, verdicts=check_verdicts(repo, fresh, book, remote))
    memo["last_check_utc"] = t.replace(microsecond=0).isoformat()
    details = state_path.with_name(DETAILS_NAME)
    if events:
        _save(details, {"checked_utc": memo["last_check_utc"], "events": [w for _, w in events], "status": status,
                        "remaining": remaining, "result_branches": branches})
    _save(state_path, memo)
    if events:
        line = f"mac_watch: {'; '.join(w for _, w in events)} -- details: {details}"
    else:
        age = _age_min(status, t)
        s = status or {}
        line = (f"mac_watch: {s.get('state', 'no status')} {s.get('run') or ''} at {s.get('time_utc')} "
                f"({'?' if age is None else f'{age:.0f}'} min old); remaining "
                f"{'?' if remaining is None else len(remaining)}; result branches {len(branches)}")
    return events, re.sub(r"\s+", " ", line)


def loop(repo: Path, state_path: Path, *, interval: float = INTERVAL_S, now: Callable[[], datetime] = _now,
         sleep: Callable[[float], None] = time.sleep, max_checks: int | None = None, remote: str = REMOTE,
         out: Callable[[str], None] = print) -> int:
    """Check every `interval` seconds, silent; return EVENT (after one line) at the first event."""
    n = 0
    while True:
        try:
            events, line = check(repo, state_path, now=now, remote=remote)
        except FetchFailed as exc:
            fails = int(_load(state_path).get("fetch_failures", 0))
            if fails >= FETCH_FAILS:
                out(f"mac_watch: the fetch from {remote} failed {fails} times in a row: {exc}"[:400])
                memo = _load(state_path)
                memo["fetch_failures"] = 0
                _save(state_path, memo)
                return EVENT
            events, line = [], ""
        if events:
            out(line)
            return EVENT
        n += 1
        if max_checks is not None and n >= max_checks:
            return QUIET
        sleep(interval)


def main(argv: list[str] | None = None, *, now: Callable[[], datetime] = _now,
         sleep: Callable[[float], None] = time.sleep) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=ROOT, help="the clone to fetch into (default: this tree)")
    ap.add_argument("--state", type=Path, default=STATE_DEFAULT, help="the watch's own state file")
    ap.add_argument("--loop", action="store_true", help="check every --interval seconds; exit only on an event")
    ap.add_argument("--interval", type=float, default=INTERVAL_S, help="seconds between checks (--loop)")
    a = ap.parse_args(argv)
    if a.loop:
        return loop(a.repo, a.state, interval=a.interval, now=now, sleep=sleep)
    try:
        events, line = check(a.repo, a.state, now=now)
    except FetchFailed as exc:
        print(f"mac_watch: git failed: {exc}"[:400])
        return GIT_FAILED
    print(line)
    return EVENT if events else QUIET


if __name__ == "__main__":
    raise SystemExit(main())

"""Q-294b: the trigger screen's reader purposes `ts_choose` and `ts_rank` (F-15 sections 4 and 16; released by Q-189's
close, E-397) -- beside `extended/reader.py`, which W42-R1's and W42-R2's freezes pin byte for byte
(tests/test_w42_freeze_on_disk.py), so nothing here is added to it.

The screen's two reads of the search years, both inside the choice block, are made only through the screen's door
(`ts_reader.ReaderDoor`, which applies section 16's rules -- the confinement, the once rule by declaration and by
category, the recompute ledgered and finished before the ranking read, the line written before any bar -- over the
reader's ledger):

* every read the door makes is checked here first (`ts_span`, with the door's token): `ts_choose` reads only
  2020-01-02 to 2021-12-31 (run 1, and run 2's one recompute); `ts_rank` only 2021-11-01 (the normalisers' look-back)
  to 2023-12-29; neither ever reaches 2024-01-02 (the held-out years); the bars then come from `reader.read_bars` under
  the grant's purpose and declaration (a choice-block read: the reader's own checks, no ledger line of its own);
* a grant (`ts_authorise`) is made only inside a clean run of a committed tree (`reader._clean_run`), for the run id
  the clean run carries, under F-15 as pinned (its LF sha256 the pin rows carry and `ts_screen.DECLARATION_SHA256`); a
  `ts_rank` grant only with the freeze row (`ts_freeze.check_freeze_row`);
* each grant and each finish is one line of the reader's ledger `results/read_ledger.jsonl` (`TSLedger`: the reader's
  line with a `ts` field the door reads back), written before any bar, so a crash spends the read;
* **the ranking read's once rule across checkouts** (the red team's B-1 on Q-294b): a clean run is a `git worktree` of
  this repository, and its ledger copy is the commit's, so before the `ts_rank` line the door takes create-only
  markers in the shared repository (`take_rank_markers`: `refs/s2x/ts-rank/<declaration id>` and
  `refs/s2x/ts-rank/category/<category>`, one atomic `git update-ref --stdin` transaction of `create`s, which fails if
  any exists). Every worktree and clean checkout sees them; nothing here deletes them.

**What the freeze costs** (an interpretation, for the lead): the reader itself does not know these purposes, so a
caller other than the door that names `ts_choose` reaches `read_bars` as any choice-block read would; the screen's
rules bind the screen's runs (they read only through the door), not every caller. Moving the token check into
`reader.authorise` waits for the W42 freezes to lift.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from extended import reader as R
from extended.reader import JudgedBlockSealed, LedgerError, ReadRefused

TASK = "Q-294b"
ROOT = R.ROOT

TS_CHOOSE, TS_RANK = "ts_choose", "ts_rank"
TS_PURPOSES = (TS_CHOOSE, TS_RANK)
#: each purpose's span (F-15 section 4; held equal to `ts_screen`'s dates by tests/test_ts_q294b.py)
TS_SPANS = {TS_CHOOSE: (date(2020, 1, 2), date(2021, 12, 31)), TS_RANK: (date(2021, 11, 1), date(2023, 12, 29))}
TS_DECLARATION = "prereg/F-15_trigger_screen_w1.md"
TS_LEDGER_KIND = "ts_screen"


class _TSToken:
    __slots__ = ()

    def __repr__(self) -> str:
        return "<the trigger screen's door>"


_TS_TOKEN = _TSToken()


def ts_span(purpose: Any, s: date, e: date, what: str, token: Any) -> None:
    """Refuse a `ts_choose` or `ts_rank` read without the screen door's token or outside its purpose's span (and the
    token under any other purpose)."""
    if purpose not in TS_PURPOSES:
        raise ReadRefused(f"REFUSED: {what}: the trigger screen's door reads only under {TS_PURPOSES}, not {purpose!r}")
    if token is not _TS_TOKEN:
        raise ReadRefused(f"REFUSED: {what}: {purpose!r} is read only through the trigger screen's door "
                          "(ts_reader.production(), F-15 section 16): an exploratory call, a test or a script naming "
                          "the purpose is refused")
    a, b = TS_SPANS[purpose]
    if s < a or e > b:
        raise JudgedBlockSealed(f"REFUSED: {what}: {purpose!r} reads {a} to {b} only, not {s} to {e} (F-15 sections 4 "
                                "and 16)")


def ts_authorise(purpose: str, *, declaration: str, run: str, what: str, repo: Path | str | None = None,
                 freeze_rel: str | None = None, freeze_sha256: str | None = None) -> str:
    """Whether the screen's door may grant `purpose` (the block above); returns the declaration's LF sha256, raises
    otherwise. Writes nothing."""
    tree = Path(repo).resolve() if repo is not None else ROOT
    if purpose not in TS_PURPOSES:
        raise ReadRefused(f"REFUSED: {what}: {purpose!r} is not one of the trigger screen's purposes {TS_PURPOSES}")
    head = f"{what} ({purpose})"
    R._clean_run(tree, head)
    _, run_id = R._run()
    if str(run) != str(run_id):
        raise JudgedBlockSealed(f"REFUSED: {head}: the run named {run!r} is not this clean run's id {run_id!r}")
    if str(declaration).replace("\\", "/") != TS_DECLARATION:
        raise ReadRefused(f"REFUSED: {head}: the screen's purposes are F-15's ({TS_DECLARATION}), not {declaration!r}")
    p = tree / TS_DECLARATION
    if not p.is_file():
        raise ReadRefused(f"REFUSED: {head}: {TS_DECLARATION} is not in {tree}")
    from extended import ts_screen as TSS

    sha = R.sha256_lf(p)
    pinned = R.pins(R._decisions(tree)).get(TS_DECLARATION, set())
    if sha != TSS.DECLARATION_SHA256 or pinned != {sha}:
        raise JudgedBlockSealed(f"REFUSED: {head}: {TS_DECLARATION} is not read as pinned (its LF sha256 "
                                f"{sha[:12]}..., the log's pins {sorted(x[:12] for x in pinned)})")
    if purpose == TS_RANK:
        from extended import ts_freeze as FZ

        if not freeze_rel or not freeze_sha256:
            raise JudgedBlockSealed(f"REFUSED: {head}: a ts_rank grant names the freeze file and its sha256")
        try:
            FZ.check_freeze_row(tree, freeze_rel, freeze_sha256)
        except FZ.FreezeRefused as exc:
            raise JudgedBlockSealed(f"REFUSED: {head}: no freeze row -- {exc}") from None
    return sha


class TSLedger:
    """The screen door's ledger (`ts_reader.LedgerDoor`'s `ledger`): its lines are the `ts` fields of this tree's read
    ledger's screen lines, in order; `append` writes one reader line (who, what, which dates, which declaration and
    purpose, when) carrying the door's line as `ts`, before any bar is read."""

    def __init__(self, repo: Path | str | None = None):
        self.repo = Path(repo).resolve() if repo is not None else ROOT

    def _lines(self) -> list[dict[str, Any]]:
        return [dict(r["ts"]) for r in R.read_ledger(R.ledger_path(self.repo))
                if isinstance(r.get("ts"), dict) and (r.get("what") or {}).get("kind") == TS_LEDGER_KIND]

    def __iter__(self):
        return iter(self._lines())

    def __len__(self) -> int:
        return len(self._lines())

    def append(self, line: Mapping[str, Any]) -> None:
        purpose = str(line.get("purpose"))
        if purpose not in TS_PURPOSES:
            raise LedgerError(f"REFUSED: a screen line's purpose is one of {TS_PURPOSES}, not {purpose!r}")
        a, b = TS_SPANS[purpose]
        commit = R._commit(self.repo, "the screen's ledger line")
        clean, run_id = R._run()
        script = R._main_script()
        decl = str(line.get("declaration"))
        p = self.repo / decl
        rec = {
            "ledger": R.LEDGER_VERSION,
            "when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "who": {"script": (R._rel(script, self.repo) or R._sanitise(str(script), self.repo)) if script else None,
                    "argv": [R._sanitise(str(x), self.repo) for x in sys.argv[1:]], "caller": R._caller(self.repo),
                    "commit": commit, "dirty": bool(R._dirty(self.repo)), "pid": os.getpid(), "clean_run": clean,
                    "run_id": run_id},
            "what": {"kind": TS_LEDGER_KIND, "files": [], "columns": None, "description": str(line.get("what", ""))},
            "dates": {"start": a.isoformat(), "end": b.isoformat(), "blocks": ["choice"], "judged_first": None,
                      "judged_last": None},
            "declaration": {"ref": decl, "sha256": R.sha256_lf(p) if p.is_file() else None, "kind": TS_LEDGER_KIND},
            "purpose": purpose,
            "repeat": None,
            "ts": json.loads(json.dumps(dict(line), default=str)),
        }
        path = R.ledger_path(self.repo)
        R.read_ledger(path)
        data = (json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o644)
            try:
                if os.write(fd, data) != len(data):
                    raise OSError("short write")
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError as exc:
            raise LedgerError(f"REFUSED: the read ledger {path} cannot be written ({exc}); no screen read without its "
                              "line") from None


# ------------------------------------------------------------------------------------------------ the markers (B-1)

MARKER_ROOT = "refs/s2x/ts-rank"
_SAFE = re.compile(r"[^A-Za-z0-9_.-]+")


def norm_declaration(declaration: Any) -> str:
    """A declaration's path in one form (the red team's m-10): forward slashes, lower case, no leading `./`."""
    d = str(declaration).replace("\\", "/").strip()
    while d.startswith("./"):
        d = d[2:]
    return d.lower()


def declaration_key(declaration: Any) -> str:
    """The marker's key of a declaration: its F- id (`F-15`) when its file name carries one, else its normalised stem."""
    d = norm_declaration(declaration)
    m = re.search(r"(?:^|/)(f-\d+)[_.]", d)
    stem = m.group(1).upper() if m else Path(d).stem
    return _SAFE.sub("_", stem) or "_"


def rank_markers(declaration: Any, categories: Any) -> list[str]:
    return ([f"{MARKER_ROOT}/{declaration_key(declaration)}"]
            + [f"{MARKER_ROOT}/category/{_SAFE.sub('_', str(c)) or '_'}" for c in sorted(set(categories))])


def _env() -> dict[str, str]:
    """The environment without git's own variables (GIT_DIR, GIT_COMMON_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, ...): the
    markers are judged by the repository `repo` belongs to, never by one an inherited variable points at (the red
    team's n-3)."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}


def _git(repo: Path, *a: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *a], cwd=str(repo), input=stdin, capture_output=True, text=True, env=_env())


def _common_dir_of(repo: Path, env: Mapping[str, str]) -> str | None:
    r = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=str(repo),
                       capture_output=True, text=True, env=dict(env))
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return os.path.normcase(os.path.realpath(r.stdout.strip()))


def check_common_dir(repo: Path | str) -> str:
    """The common git dir of the repository `repo` belongs to (GIT_* stripped), refused unless it is one, and unless
    the environment as inherited resolves the same one (a planted GIT_DIR, GIT_COMMON_DIR or GIT_WORK_TREE pointing
    elsewhere is refused, never followed). Pushing the markers to origin is the lead's procedure, never this code's."""
    mine = _common_dir_of(Path(repo), _env())
    if mine is None:
        raise JudgedBlockSealed(f"REFUSED (16 (f)): {repo} is not in a git repository; the once-rule markers need one")
    inherited = _common_dir_of(Path(repo), os.environ)
    if inherited != mine:
        raise JudgedBlockSealed(f"REFUSED (16 (f)): the inherited git environment resolves the common dir {inherited}, "
                                f"not this repository's {mine} (a GIT_* variable points elsewhere)")
    return mine


def held_markers(repo: Path | str, declaration: Any, categories: Any) -> list[str]:
    """The markers of `rank_markers` that exist in the repository `repo` belongs to."""
    check_common_dir(repo)
    return [r for r in rank_markers(declaration, categories)
            if _git(Path(repo), "show-ref", "--verify", "--quiet", r).returncode == 0]


def take_rank_markers(repo: Path | str, declaration: Any, categories: Any) -> list[str]:
    """Create every marker of `rank_markers` at HEAD in one transaction, refused (nothing created) if any exists: the
    ranking read of the declaration and of each category is spent for every checkout of this repository."""
    repo = Path(repo)
    check_common_dir(repo)
    refs = rank_markers(declaration, categories)
    held = held_markers(repo, declaration, categories)
    if held:
        raise JudgedBlockSealed(f"REFUSED (16 (f)): the ranking read is spent -- the repository holds {held} (a ts_rank "
                                "read of this declaration or category was granted to a checkout of it: the once rule)")
    head = _git(repo, "rev-parse", "--verify", "HEAD")
    if head.returncode != 0:
        raise JudgedBlockSealed("REFUSED (16 (f)): no HEAD to mark the ranking read at")
    tx = "start\n" + "".join(f"create {r} {head.stdout.strip()}\n" for r in refs) + "prepare\ncommit\n"
    r = subprocess.run(["git", "update-ref", "--stdin"], cwd=str(repo), input=tx.encode("utf-8"),
                       capture_output=True, env=_env())                     # bytes: no newline translation on Windows
    if r.returncode != 0:
        raise JudgedBlockSealed(f"REFUSED (16 (f)): the once-rule markers {refs} could not be created (one exists, or "
                                f"git refused): {r.stderr.decode('utf-8', 'replace').strip()[:300]}")
    return refs


__all__ = ["TASK", "MARKER_ROOT", "norm_declaration", "declaration_key", "rank_markers", "held_markers", "check_common_dir",
           "take_rank_markers", "TS_CHOOSE", "TS_RANK", "TS_PURPOSES", "TS_SPANS", "TS_DECLARATION", "TS_LEDGER_KIND", "ts_span",
           "ts_authorise", "TSLedger"]

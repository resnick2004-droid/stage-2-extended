"""The PC's chain of heavy runs (Q-245 (e), E-339 (1)): a plan's runs, one at a time, each by `scripts/run_clean.py`.

    python scripts/pc_chain.py --plan C:/Users/.../pc_parts.json                 # run the chain
    python scripts/pc_chain.py --plan C:/Users/.../pc_parts.json --check         # parse the plan, print each launch

**Why** (E-338 (1), E-339 (1)). The lead's bash chain lost two launches on 2026-12-01 and 2026-12-02 to its own
quoting: a plan written by Windows Python with CRLF left a carriage return on each command's last word, and a command
kept as one shell string is split by the shell. Here the plan is JSON and every command an argument list, handed to
`run_clean.py` as an argument list (`subprocess.run(argv)`, never a shell), so nothing is split, joined or quoted.

**The plan** (JSON): `{"runs": [<run>, ...]}`, each run an object with exactly these keys (`load_plan` refuses
anything else, before any launch -- a plan is checked whole):

| key | what |
|---|---|
| `name` | the run's name (`run_clean.py --name`): letters, digits, `.`, `_`, `-`; unique in the plan |
| `commit` | the commit to run (`--commit`), 7 to 40 hex digits |
| `hours` | the lock's expected hours (`--hours`), a number above 0 |
| `mem_gb` | the memory the job needs (`--mem-gb`), a number above 0 |
| `task` | the TASK_QUEUE id recorded in the lock (`--task`) |
| `command` | the command, **a JSON list of strings** (a string is refused: no shell, no splitting) |
| `supply` | optional: `"<commit>=<path>"`, or a list of them (`--supply`, each repeated) |
| `preflight` | optional, default false: run the command with `--preflight` appended first, light (no lock, its own checkout `<name>-preflight`, the same commit and supply), and launch the heavy run only after it exits 0 |

No string anywhere in a run may hold a carriage return, a line feed or a NUL (the fault the bash chain hit).

**One chain at a time** (Q-245 B-1, the red team): the chain holds `<runs>/pc-chain.lock` (`CHAIN_LOCK`, created with
`O_EXCL`, its pid, host, start and plan inside) for its whole run and removes it after, whatever the exit. A lock on
record refuses a second chain (`EXIT_LOCKED`): a live holder is named; a dead holder's lock is reported STALE, and an
unreadable one as such -- **never taken over**: the lead investigates and removes it by hand.

**Each run, in the plan's order** (`run_chain`):
1. **On record** -- its name exists in the runs folder (its checkout, its log or its supply record): **skipped** only
   when run_clean's own last line of its log is `EXIT 0`; anything else -- a failed run, a checkout without a log (a
   run still going, or lost), a supply record alone -- **stops the chain** with that exit (1 when none) (m-7): a
   failed run stays on record and is never rerun, and the chain never reports complete over it.
2. With `preflight`: the light pre-flight (above); a failure stops the chain; a pass removes its checkout
   (`run_clean.py --remove`) and records the run it passed for (`<name>-preflight.chain.json`: commit, supply,
   command). A pre-flight already on record counts as passed only when its log's last line is `EXIT 0` **and** that
   record names this run's commit, supply and command exactly (m-8); anything else stops the chain (the lead looks).
3. **Waits** until `run.lock` is free and available memory is at least `mem_gb` -- the readings are
   `scripts/run_lock.py`'s own (`run_lock.read`, `run_lock.available_gb`; unreadable memory waits) -- polling every
   `POLL_S`, a line in the log every `SAY_EVERY_S`.
4. **Re-checks the name, then launches** (Q-245 B-1): immediately before every launch -- the first, and each retry's
   -- the name is checked again; if it appeared during the wait (another launcher ran it) the chain **stops**
   (`EXIT_APPEARED`), never skips and never launches. Then
   `python scripts/run_clean.py --name <name> --new --commit --hours --mem-gb --task [--supply ...] -- <command>`
   with the plan's argument list, its output appended to the chain's log. `--new` makes run_clean refuse a checkout
   or log of that name made after this re-check, and open the log exclusively: no run is ever rerun in a reused
   checkout, and no record is overwritten.
5. **Exit 3 (the lock held) or 4 (memory short) with nothing made** -- no checkout and no log of that name, so the
   command never ran -- waits one poll (never at once: run_clean's reading can refuse while the chain's said there
   was room, and an immediate relaunch would loop hot) and goes back to step 3. An exit 3 or 4 after the command ran
   (its log exists) is
   the command's own exit and stops the chain like any other.
6. **Any other non-zero exit stops the chain** (the failure protocol: never rerun until it passes); exit 0 goes on.
The wait of one run (steps 3 and 5) is bounded by `--max-wait-hours` (default `MAX_WAIT_H`): past it the chain stops
with `EXIT_WAIT`. Every step is logged with its UTC time (`--log`, default `<runs>/pc-chain.log`).

`--poll-s` must be at least 1 and finite, `--max-wait-hours` finite and above 0 (m-10): argparse refuses otherwise.

Exit: 0 when every run is done or skipped as passed; `EXIT_PLAN` when the plan is refused (nothing launched); the
failed run's exit code (a run on record that did not pass: its code, 1 when none); `EXIT_WAIT` when a wait ran out;
`EXIT_APPEARED` when a run's name appeared during its wait; `EXIT_LOCKED` when another chain's lock is on record.
Light itself: it runs nothing but `run_clean.py`, never takes the run lock.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import run_lock as RL  # noqa: E402  (the lock's file and the memory reading: one implementation)
from fasttier_lock import pid_alive  # noqa: E402  (whether a chain lock's holder still runs)

ROOT = HERE.parent
RUN_CLEAN = HERE / "run_clean.py"
RUNS = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "stage2-extended-runs"
#: run_clean's exits when the command never started (scripts/run_lock.py `take`: held 3, memory short 4)
LOCK_HELD, MEMORY_SHORT = 3, 4
EXIT_PLAN, EXIT_WAIT = 2, 75
#: Q-245 B-1: a run's name appeared while the chain waited; another chain's lock is on record
EXIT_APPEARED, EXIT_LOCKED = 76, 73
CHAIN_LOCK = "pc-chain.lock"
NEW_FLAG = "--new"
POLL_S = 120
SAY_EVERY_S = 1800
MAX_WAIT_H = 48.0
PREFLIGHT_FLAG = "--preflight"
PREFLIGHT_SUFFIX = "-preflight"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
COMMIT = re.compile(r"[0-9a-fA-F]{7,40}")
KEYS = {"name", "commit", "hours", "mem_gb", "task", "command"}
OPTIONAL = {"supply", "preflight"}
BAD_CHARS = ("\r", "\n", "\0")


class PlanRefused(ValueError):
    """The plan is not one this chain can launch exactly; nothing is launched."""


@dataclass(frozen=True)
class Run:
    name: str
    commit: str
    hours: float
    mem_gb: float
    task: str
    command: tuple[str, ...]
    supply: tuple[str, ...] = ()
    preflight: bool = False

    def argv(self, python: str, run_clean: Path | str) -> list[str]:
        """The heavy launch: run_clean with the lock, as an argument list."""
        out = [python, str(run_clean), "--name", self.name, NEW_FLAG, "--commit", self.commit, "--hours",
               _num(self.hours), "--mem-gb", _num(self.mem_gb), "--task", self.task]
        for s in self.supply:
            out += ["--supply", s]
        return out + ["--", *self.command]

    def preflight_name(self) -> str:
        return self.name + PREFLIGHT_SUFFIX

    def preflight_argv(self, python: str, run_clean: Path | str) -> list[str]:
        """The light pre-flight: run_clean without the lock, its own checkout, the command with `--preflight`."""
        out = [python, str(run_clean), "--name", self.preflight_name(), NEW_FLAG, "--commit", self.commit]
        for s in self.supply:
            out += ["--supply", s]
        return out + ["--", *self.command, PREFLIGHT_FLAG]


def _num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else repr(float(x))


def _text(v, where: str) -> str:
    if not isinstance(v, str) or not v:
        raise PlanRefused(f"{where} is not a non-empty string: {v!r}")
    bad = [c for c in BAD_CHARS if c in v]
    if bad:
        raise PlanRefused(f"{where} holds {', '.join(repr(c) for c in bad)} ({v!r}): a carriage return, line feed or "
                          "NUL is never part of an argument (the bash chain's fault, E-338 (1))")
    return v


def _number(v, where: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) or float(v) <= 0:
        raise PlanRefused(f"{where} is not a number above 0: {v!r}")
    return float(v)


def parse_run(d, i: int) -> Run:
    where = f"run {i + 1}"
    if not isinstance(d, dict):
        raise PlanRefused(f"{where} is not an object")
    missing, unknown = sorted(KEYS - set(d)), sorted(set(d) - KEYS - OPTIONAL)
    if missing or unknown:
        raise PlanRefused(f"{where}: " + "; ".join(x for x in (f"missing {missing}" if missing else "",
                                                               f"unknown keys {unknown}" if unknown else "") if x))
    name = _text(d["name"], f"{where}'s name")
    where = f"run {name!r}"
    if not NAME.fullmatch(name) or name.endswith(PREFLIGHT_SUFFIX):
        raise PlanRefused(f"{where}: a name is letters, digits, '.', '_', '-' (not ending {PREFLIGHT_SUFFIX!r})")
    commit = _text(d["commit"], f"{where}'s commit")
    if not COMMIT.fullmatch(commit):
        raise PlanRefused(f"{where}: the commit {commit!r} is not 7 to 40 hex digits")
    cmd = d["command"]
    if isinstance(cmd, str):
        raise PlanRefused(f"{where}: the command is a string ({cmd!r}); it must be a JSON list of arguments (no shell, "
                          "no splitting)")
    if not isinstance(cmd, list) or not cmd:
        raise PlanRefused(f"{where}: the command is not a non-empty list of arguments")
    command = tuple(_text(a, f"{where}'s command argument {k + 1}") for k, a in enumerate(cmd))
    sup = d.get("supply", [])
    sup = [sup] if isinstance(sup, str) else sup
    if not isinstance(sup, list):
        raise PlanRefused(f"{where}: the supply is not a string or a list of strings")
    supply = tuple(_text(s, f"{where}'s supply") for s in sup)
    for s in supply:
        ref, _, path = s.partition("=")
        if not COMMIT.fullmatch(ref) or not path:
            raise PlanRefused(f"{where}: the supply {s!r} is not <commit>=<path>")
    pf = d.get("preflight", False)
    if not isinstance(pf, bool):
        raise PlanRefused(f"{where}: preflight is true or false, got {pf!r}")
    return Run(name, commit, _number(d["hours"], f"{where}'s hours"), _number(d["mem_gb"], f"{where}'s mem_gb"),
               _text(d["task"], f"{where}'s task"), command, supply, pf)


def load_plan(path: Path | str) -> list[Run]:
    """The plan's runs, every one checked before any is launched; PlanRefused otherwise."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise PlanRefused(f"the plan {path} is not readable JSON ({e})") from None
    if not isinstance(data, dict) or set(data) != {"runs"} or not isinstance(data["runs"], list) or not data["runs"]:
        raise PlanRefused('the plan is {"runs": [<run>, ...]} with at least one run and nothing else')
    runs = [parse_run(d, i) for i, d in enumerate(data["runs"])]
    names = [r.name for r in runs]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        raise PlanRefused(f"names used twice: {twice}")
    return runs


# ------------------------------------------------------------------------------------------------ the chain


@dataclass
class Env:
    """What the chain reads and calls (the tests replace each)."""
    runs_dir: Path = RUNS
    run_clean: Path = RUN_CLEAN
    python: str = sys.executable
    cwd: Path = ROOT
    log: Path | None = None
    lock_read: Callable[[], dict | None] = RL.read
    free_gb: Callable[[], float | None] = RL.available_gb
    sleep: Callable[[float], None] = time.sleep
    clock: Callable[[], float] = time.monotonic
    poll_s: float = POLL_S
    say_every_s: float = SAY_EVERY_S
    max_wait_s: float = MAX_WAIT_H * 3600
    lines: list[str] = field(default_factory=list)

    def say(self, msg: str) -> None:
        line = f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {msg}"
        self.lines.append(line)
        print(line, flush=True)
        if self.log is not None:
            with open(self.log, "a", encoding="utf-8") as f:
                f.write(line + "\n")

    def call(self, argv: list[str]) -> int:
        """run_clean, by its argument list (never a shell), its output appended to the chain's log."""
        self.say("LAUNCH " + json.dumps(argv[1:]))
        if self.log is None:
            return subprocess.run(argv, cwd=self.cwd, shell=False).returncode
        with open(self.log, "a", encoding="utf-8") as f:
            return subprocess.run(argv, cwd=self.cwd, shell=False, stdout=f, stderr=subprocess.STDOUT).returncode


def exists(env: Env, name: str) -> bool:
    """A run of this name is on record: its checkout, its log, or its supply record (run_clean's names)."""
    d = env.runs_dir
    return any(p.exists() for p in (d / name, d / f"{name}.log", d / f"{name}.supply.json"))


def last_exit(env: Env, name: str) -> int | None:
    """The code of run_clean's own final `EXIT <code>` line -- the log's last non-empty line, nothing else (m-8: a line
    the command printed earlier never counts); None when the log is absent or does not end so."""
    p = env.runs_dir / f"{name}.log"
    if not p.is_file():
        return None
    lines = [x for x in p.read_text(encoding="utf-8", errors="replace").splitlines() if x.strip()]
    m = re.fullmatch(r"EXIT (-?\d+)", lines[-1]) if lines else None
    return int(m.group(1)) if m else None


def chain_record_path(env: Env, pf: str) -> Path:
    return env.runs_dir / f"{pf}.chain.json"


def chain_record(run: Run) -> dict:
    """What a passed pre-flight is recorded for (m-8): the run's commit, supply and the pre-flight's command."""
    return {"commit": run.commit, "supply": list(run.supply), "command": [*run.command, PREFLIGHT_FLAG]}


def record_problem(env: Env, run: Run, pf: str) -> str | None:
    """Why the pre-flight on record is not this run's (m-8); None when its record names this run exactly."""
    p = chain_record_path(env, pf)
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return f"no readable chain record {p.name}"
    want = chain_record(run)
    diff = sorted(k for k in want if rec.get(k) != want[k])
    return f"{p.name} names another {', '.join(diff)}" if diff else None


def room_problem(env: Env, run: Run) -> str | None:
    """Why the run cannot start now (run.lock held; memory below its need or unreadable); None when it can."""
    held = env.lock_read()
    if held is not None:
        return f"run.lock held by {held.get('job', '?')}"
    gb = env.free_gb()
    if gb is None:
        return "available memory unreadable"
    if gb < run.mem_gb:
        return f"{gb:.1f} GB available, {run.mem_gb:g} GB needed"
    return None


def wait_for_room(env: Env, run: Run, t0: float) -> bool:
    """Wait until the run can start (`room_problem`); False when the run's wait passed `max_wait_s` since `t0`."""
    last_said = None
    while True:
        why = room_problem(env, run)
        if why is None:
            return True
        now = env.clock()
        if now - t0 >= env.max_wait_s:
            env.say(f"WAIT OVER {run.name}: {why} after {(now - t0) / 3600:.1f} h; the chain stops")
            return False
        if last_said is None or now - last_said >= env.say_every_s:
            env.say(f"WAIT {run.name}: {why}")
            last_said = now
        env.sleep(env.poll_s)


def preflight(env: Env, run: Run) -> int:
    """The run's light pre-flight (the module docstring, step 2): 0 when it passed (now or on record)."""
    pf = run.preflight_name()
    if exists(env, pf):
        code = last_exit(env, pf)
        if code == 0 and not (env.runs_dir / pf).exists():
            why = record_problem(env, run, pf)
            if why is None:
                env.say(f"PREFLIGHT {run.name}: passed on record ({pf}.log, EXIT 0, at this commit and supply)")
                return 0
            env.say(f"FAILED {run.name}: the pre-flight {pf} on record (EXIT 0) is not this run's: {why}; the chain "
                    "stops (the lead looks first)")
            return 1
        env.say(f"FAILED {run.name}: its pre-flight {pf} is on record (exit {code}, checkout "
                f"{'kept' if (env.runs_dir / pf).exists() else 'removed'}); the chain stops (the lead looks first)")
        return code if code else 1
    rc = env.call(run.preflight_argv(env.python, env.run_clean))
    if rc != 0:
        env.say(f"FAILED {run.name}: its pre-flight {pf} exit {rc}; the heavy run is not launched; the chain stops "
                "(failure protocol)")
        return rc
    rm = env.call([env.python, str(env.run_clean), "--name", pf, "--remove"])
    if rm != 0:
        env.say(f"FAILED {run.name}: its pre-flight passed but its checkout {pf} was not removed (exit {rm}); the "
                "chain stops (the lead looks first)")
        return rm
    chain_record_path(env, pf).write_text(json.dumps(chain_record(run), sort_keys=True) + "\n", encoding="utf-8")
    env.say(f"PREFLIGHT {run.name}: passed ({pf}, EXIT 0; checkout removed; recorded for this commit and supply)")
    return 0


def run_one(env: Env, run: Run) -> int:
    if exists(env, run.name):
        code = last_exit(env, run.name)
        if code == 0:
            env.say(f"SKIP {run.name} (on record, EXIT 0, in {env.runs_dir})")
            return 0
        env.say(f"ON RECORD {run.name}: its name exists in {env.runs_dir} without run_clean's EXIT 0 (exit {code}): a "
                "failed, running or lost run stays on record and is never rerun; the chain stops (the lead looks first)")
        return code if code else 1
    if run.preflight:
        rc = preflight(env, run)
        if rc != 0:
            return rc
    t0 = env.clock()
    while True:
        if not wait_for_room(env, run, t0):
            return EXIT_WAIT
        if exists(env, run.name):          # Q-245 B-1: re-checked at every launch, after every wait
            env.say(f"APPEARED {run.name}: its name appeared in {env.runs_dir} while the chain waited (another "
                    "launcher ran it); not launched, not skipped; the chain stops (the lead looks first)")
            return EXIT_APPEARED
        env.say(f"START {run.name} at {run.commit[:7]}")
        rc = env.call(run.argv(env.python, env.run_clean))
        never_ran = not (env.runs_dir / run.name).exists() and not (env.runs_dir / f"{run.name}.log").exists()
        if rc in (LOCK_HELD, MEMORY_SHORT) and never_ran:
            why = "the lock held" if rc == LOCK_HELD else "memory short"
            if env.clock() - t0 >= env.max_wait_s:
                env.say(f"WAIT OVER {run.name}: run_clean exit {rc} ({why}) after {(env.clock() - t0) / 3600:.1f} h; "
                        "the chain stops")
                return EXIT_WAIT
            env.say(f"RETRY {run.name}: run_clean exit {rc} ({why}); the command never ran; again in {env.poll_s:g} s")
            env.sleep(env.poll_s)          # never at once: run_clean's reading and ours can differ (no hot loop)
            continue
        if rc != 0:
            env.say(f"FAILED {run.name} exit {rc}; the chain stops (failure protocol)")
            return rc
        env.say(f"DONE {run.name} exit 0")
        return 0


def run_chain(runs: list[Run], env: Env) -> int:
    env.say(f"CHAIN START: {len(runs)} run(s): {', '.join(r.name for r in runs)}")
    for run in runs:
        rc = run_one(env, run)
        if rc != 0:
            env.say(f"CHAIN STOPPED at {run.name} (exit {rc})")
            return rc
    env.say("CHAIN COMPLETE")
    return 0


def take_chain_lock(runs_dir: Path, plan: Path) -> tuple[Path | None, str | None]:
    """`<runs>/pc-chain.lock`, created exclusively with this process's pid (Q-245 B-1); (path, None), or (None, why)
    when a lock is on record -- a live holder, a dead one (STALE) or an unreadable record: never taken over."""
    lock = Path(runs_dir) / CHAIN_LOCK
    rec = {"pid": os.getpid(), "host": os.environ.get("COMPUTERNAME", ""), "plan": str(plan),
           "start": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}"}
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            held = json.loads(lock.read_text(encoding="utf-8"))
            pid = int(held["pid"])
        except (OSError, ValueError, KeyError, TypeError):
            return None, (f"REFUSED: {lock} is on record and unreadable; never taken over -- the lead investigates "
                          "and removes it by hand; nothing launched")
        if pid_alive(pid):
            return None, (f"REFUSED: another chain is running (pid {pid}, plan {held.get('plan')}, since "
                          f"{held.get('start')}); one chain at a time; nothing launched")
        return None, (f"REFUSED: {lock} is STALE (pid {pid} is not running; plan {held.get('plan')}, since "
                      f"{held.get('start')}); never taken over -- the lead investigates (what did that chain leave on "
                      "record?) and removes it by hand; nothing launched")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return lock, None


def release_chain_lock(lock: Path) -> None:
    """Remove the chain lock only while it is still this process's."""
    try:
        if int(json.loads(lock.read_text(encoding="utf-8"))["pid"]) == os.getpid():
            lock.unlink()
    except (OSError, ValueError, KeyError, TypeError):
        pass


def _poll_s(v: str) -> float:
    x = float(v)
    if not (math.isfinite(x) and x >= 1):
        raise argparse.ArgumentTypeError(f"a poll is a finite number of seconds, at least 1 (m-10), not {v!r}")
    return x


def _wait_h(v: str) -> float:
    x = float(v)
    if not (math.isfinite(x) and x > 0):
        raise argparse.ArgumentTypeError(f"the wait bound is a finite number of hours above 0 (m-10), not {v!r}")
    return x


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", type=Path, required=True, help="the plan (JSON; the module docstring)")
    ap.add_argument("--check", action="store_true", help="parse the plan and print each launch; launch nothing")
    ap.add_argument("--log", type=Path, default=None, help="the chain's log (default <runs>/pc-chain.log)")
    ap.add_argument("--runs-dir", type=Path, default=RUNS, help=argparse.SUPPRESS)
    ap.add_argument("--run-clean", type=Path, default=RUN_CLEAN, help=argparse.SUPPRESS)
    ap.add_argument("--max-wait-hours", type=_wait_h, default=MAX_WAIT_H)
    ap.add_argument("--poll-s", type=_poll_s, default=POLL_S, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        runs = load_plan(a.plan)
    except PlanRefused as e:
        print(f"REFUSED (the plan): {e}; nothing launched", file=sys.stderr)
        return EXIT_PLAN
    # the readings resolved now (not the dataclass's import-time defaults): run_lock's own, at the call
    env = Env(runs_dir=a.runs_dir, run_clean=a.run_clean, log=None if a.check else (a.log or a.runs_dir / "pc-chain.log"),
              max_wait_s=a.max_wait_hours * 3600, poll_s=a.poll_s, lock_read=RL.read, free_gb=RL.available_gb)
    if a.check:
        for r in runs:
            state = "on record (exists)" if exists(env, r.name) else "launch"
            if r.preflight:
                print(json.dumps({"run": r.name, "state": state, "preflight": r.preflight_argv(env.python, env.run_clean)}))
            print(json.dumps({"run": r.name, "state": state, "argv": r.argv(env.python, env.run_clean)}))
        return 0
    env.runs_dir.mkdir(parents=True, exist_ok=True)
    lock, why = take_chain_lock(env.runs_dir, a.plan)
    if lock is None:
        print(why, file=sys.stderr)
        return EXIT_LOCKED
    try:
        return run_chain(runs, env)
    finally:
        release_chain_lock(lock)


if __name__ == "__main__":
    raise SystemExit(main())

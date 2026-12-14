"""The Mac self-report (2026-12-01): the lead's watch on the Mac run agent (`scripts/mac_watch.py`), on the
synthetic origin of `tests/mac_world.py`.

The heartbeat is pushed by the agent's own `push_status` (the real path) or by a whole wake of the agent; the watch
reads it from the PC's clone. Each event fires once (the dedupe), a quiet check prints nothing in the loop, and the loop
exits only on an event. No real Mac, no network, no model session.
"""
from __future__ import annotations

import json
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import mac_world as MW
import run_lock as RL  # noqa: E402  (mac_world put scripts/ on the path)
import worktrees as W  # noqa: E402
import mac_agent as AG  # noqa: E402
import mac_watch as WA  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)



RC = MW.load_run_clean()
HOST = socket.gethostname()


@pytest.fixture()
def world(tmp_path, monkeypatch):
    w = MW.templated("bare", MW.make_world, tmp_path / "w")
    monkeypatch.setattr(W, "ROOT", w.mac)
    monkeypatch.setattr(RC, "RUNS", w.runs)
    monkeypatch.setattr(RL, "LOCK", w.tmp / "run.lock")
    monkeypatch.setattr(RL, "available_gb", lambda: 8.0)
    yield w
    if w.runs.is_dir():
        for wt in w.runs.iterdir():
            if wt.is_dir() and (wt / ".git").exists():
                MW.subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=w.mac, capture_output=True)


def mac(w: MW.World, **kw) -> AG.Agent:
    kw.setdefault("sh", lambda argv, timeout: (None, "(not available)"))
    if "installer" not in kw:                           # Q-269: a fake interpreter holding every pin
        fp = MW.satisfied_pip()
        kw["installer"], kw["version_of"] = fp, fp.version
    return AG.Agent(repo=w.mac, runs=w.runs, state=w.state, run_clean=MW.in_process_run_clean(RC),
                    say=lambda s: None, update=False, report_dirs=(w.tmp / "none",), **kw)


def beat(w: MW.World, state: str, *, run=None, reason="", age_min: float = 0.0, failed=(), rechecks=None) -> None:
    """Push a heartbeat of `state` through the agent's own push, `age_min` minutes old."""
    a = mac(w)
    a.git("fetch", "--quiet", "origin")
    t = (datetime.now(timezone.utc) - timedelta(minutes=age_min)).replace(microsecond=0).isoformat()
    a.push_status({"schema": 1, "host": HOST, "time_utc": t, "state": state, "run": run, "reason": reason,
                   "failed_markers": list(failed), "rechecks": rechecks or {}})


def push_result_branch(w: MW.World, name: str) -> None:
    MW.git(w.lead, "push", "-q", "origin", f"{w.commit}:refs/heads/mac/{name}")


def watch(w: MW.World, **kw):
    return WA.check(w.pc, w.tmp / "watch" / "mac-watch.json", **kw)


def keys(events):
    return [k for k, _ in events]


def test_a_quiet_check_prints_one_line_and_exits_0(world, capsys):
    world.assign([world.entry()])
    beat(world, "idle", reason="nothing to run")
    rc = WA.main(["--repo", str(world.pc), "--state", str(world.tmp / "watch" / "mac-watch.json")])
    out = capsys.readouterr().out.splitlines()
    assert rc == WA.QUIET and len(out) == 1 and out[0].startswith("mac_watch: idle")


def test_a_failure_fires_once_and_its_blocked_wakes_do_not_fire_again(world, capsys):
    world.assign([world.entry(), world.entry(name="t-next")])
    beat(world, "failed", run="t-run", reason="t-run: died without EXIT", failed=["t-run"])
    st = world.tmp / "watch" / "mac-watch.json"
    rc = WA.main(["--repo", str(world.pc), "--state", str(st)])
    line = capsys.readouterr().out.strip()
    assert rc == WA.EVENT and "failed t-run" in line and str(st.with_name(WA.DETAILS_NAME)) in line
    details = json.loads(st.with_name(WA.DETAILS_NAME).read_text(encoding="utf-8"))
    assert details["status"]["state"] == "failed" and details["remaining"] == ["t-run", "t-next"]
    assert WA.main(["--repo", str(world.pc), "--state", str(st)]) == WA.QUIET          # reported: never again
    beat(world, "blocked", reason="BLOCKED: unacknowledged failure(s) ['t-run']; nothing new starts",
         failed=["t-run"])
    assert WA.main(["--repo", str(world.pc), "--state", str(st)]) == WA.QUIET          # the same failure
    beat(world, "failed", run="t-next", reason="t-next: the run exited 1", failed=["t-run", "t-next"])
    ev, _ = watch(world)
    assert keys(ev) == ["failure|t-next"]                                             # a new one fires


def test_a_blocking_fires_once_until_cleared(world):
    world.assign([world.entry()])
    beat(world, "blocked", reason="2.10 GB available, t-run needs 3.00 GB: nothing started")
    assert keys(watch(world)[0]) == ["state|blocked|None|# GB available, t-run needs # GB: nothing started"]
    beat(world, "blocked", reason="1.70 GB available, t-run needs 3.00 GB: nothing started")
    assert watch(world)[0] == []                                                       # the numbers are ignored
    beat(world, "running", run="t-run")
    assert watch(world)[0] == []
    beat(world, "blocked", reason="2.10 GB available, t-run needs 3.00 GB: nothing started")
    assert len(watch(world)[0]) == 1                                                   # cleared, then again


def test_a_new_result_branch_fires_once(world):
    world.assign([world.entry(), world.entry(name="t-next")])
    beat(world, "idle")
    push_result_branch(world, "old-run")
    assert watch(world)[0] == []                         # the first check records the branches
    push_result_branch(world, "t-run")
    ev, line = watch(world)
    assert keys(ev) == ["branch|t-run"] and "new result branch mac/t-run" in line
    assert watch(world)[0] == []
    assert "status" not in WA.read(world.pc)[1]          # the heartbeat is not a result branch


def test_a_stale_heartbeat_fires_once_until_a_fresh_one(world):
    world.assign([world.entry()])
    beat(world, "running", run="t-run", age_min=120)
    ev, line = watch(world)
    assert keys(ev) == ["stale"] and "120 min old" in line
    assert watch(world)[0] == []                                                       # once
    beat(world, "running", run="t-run", age_min=1)
    assert watch(world)[0] == []                                                       # fresh: cleared
    later = lambda: datetime.now(timezone.utc) + timedelta(minutes=WA.STALE_MIN + 5)  # noqa: E731
    assert keys(watch(world, now=later)[0]) == ["stale"]                               # stale again: fires again


def test_staleness_is_ignored_when_nothing_remains(world):
    world.assign([world.entry(), world.entry(name="t-gone")], acks=("t-gone",))
    push_result_branch(world, "t-run")
    beat(world, "idle", age_min=600)
    assert watch(world)[0] == []                        # t-run on its branch, t-gone acknowledged


def test_no_heartbeat_at_all_while_work_remains_fires(world):
    world.assign([world.entry()])
    ev, line = watch(world)
    assert keys(ev) == ["stale"] and "no heartbeat" in line


def test_the_loop_is_silent_until_an_event_then_exits_with_one_line(world):
    world.assign([world.entry()])
    beat(world, "idle")
    st = world.tmp / "watch" / "mac-watch.json"
    lines, sleeps = [], []

    def sleep(s):
        sleeps.append(s)
        if len(sleeps) == 2:
            beat(world, "failed", run="t-run", reason="t-run: died without EXIT", failed=["t-run"])

    rc = WA.loop(world.pc, st, interval=0.01, sleep=sleep, out=lines.append, max_checks=10)
    assert rc == WA.EVENT and len(sleeps) == 2 and len(lines) == 1 and "failed t-run" in lines[0]
    assert "details:" in lines[0]
    # the same event does not wake the lead again: a new loop runs its checks out silently
    again: list[str] = []
    assert WA.loop(world.pc, st, interval=0.0, sleep=lambda s: None, out=again.append, max_checks=3) == WA.QUIET
    assert again == []


def test_the_loop_reports_a_fetch_that_keeps_failing(world, tmp_path):
    MW.git(world.pc, "remote", "set-url", "origin", str(tmp_path / "gone.git"))
    st = world.tmp / "watch" / "mac-watch.json"
    lines: list[str] = []
    rc = WA.loop(world.pc, st, interval=0.0, sleep=lambda s: None, out=lines.append, max_checks=20)
    assert rc == WA.EVENT and len(lines) == 1 and f"failed {WA.FETCH_FAILS} times" in lines[0]
    assert WA.main(["--repo", str(world.pc), "--state", str(st)]) == WA.GIT_FAILED


def test_a_refused_recheck_is_reported_once_per_master_after_its_failure(world):
    """Q-262: the failure was reported; the lead lists the run in guard_recheck; the recheck is refused (an unlisted
    pair). The refusal is its own event (run, origin/master, outcome) though `failure|t-run` is deduplicated; once only;
    and again after master moves and it is refused anew -- whatever the status's state."""
    world.assign([world.entry(mode="pair")])
    assert mac(world).wake() == AG.FAILED
    assert keys(watch(world)[0]) == ["failure|t-run"]
    world.assign([world.entry(mode="pair")], acks=("t-run",), recheck=("t-run",))
    at1 = MW.git(world.lead, "rev-parse", "HEAD")
    assert mac(world).wake() == AG.FAILED
    ev, line = watch(world)
    assert keys(ev) == [f"recheck|t-run|{at1}|refused"]
    assert "recheck of t-run refused" in line and "pair 100*G/R" in line and at1[:12] in line
    assert mac(world).wake() == AG.OK                                                  # not tried again
    assert watch(world)[0] == []
    (world.lead / "notes.txt").write_text("master moves\n", encoding="utf-8")
    MW.git(world.lead, "add", "-A")
    MW.git(world.lead, "commit", "-q", "-m", "master moves")
    MW.git(world.lead, "push", "-q", "origin", "master")
    at2 = MW.git(world.lead, "rev-parse", "HEAD")
    assert mac(world).wake() == AG.FAILED                                              # refused anew
    ev, _ = watch(world)
    assert keys(ev) == [f"recheck|t-run|{at2}|refused"]
    assert watch(world)[0] == []
    beat(world, "running", run="t-other", rechecks=world.status()["rechecks"])         # another run: still silent
    assert watch(world)[0] == []


def test_a_passed_recheck_whose_branch_has_not_arrived_is_reported_once(world):
    world.assign([world.entry()])
    rc = {"t-run": {"at": "a" * 40, "outcome": "passed", "detail": "push failed", "when": None}}
    beat(world, "idle", rechecks=rc)
    ev, line = watch(world)
    assert keys(ev) == [f"recheck|t-run|{'a' * 40}|passed"] and "mac/t-run has not arrived" in line
    assert watch(world)[0] == []
    rc2 = {"t-run": {"at": "b" * 40, "outcome": "passed", "detail": "pushed", "when": None}}
    push_result_branch(world, "t-run")
    beat(world, "idle", rechecks=rc2)
    assert keys(watch(world)[0]) == ["branch|t-run"]                                   # arrived: no recheck event
    beat(world, "idle", rechecks={"t-run": {"at": None, "outcome": "waiting", "detail": None, "when": None}})
    assert watch(world)[0] == []                                                       # waiting: no event


def test_a_real_wake_that_fails_wakes_the_lead(world):
    """End to end: the agent's own wake (a run that exits 1) pushes `failed`; the watch fires on it."""
    world.assign([world.entry(mode="fail")])
    a = mac(world)
    assert a.wake() == AG.FAILED
    ev, line = watch(world)
    assert keys(ev) == ["failure|t-run"] and "the run exited 1" in line

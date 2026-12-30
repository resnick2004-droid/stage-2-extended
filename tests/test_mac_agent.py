"""Q-229 part 2: the Mac run agent (`scripts/mac_agent.py`), its assignment file (`extended/mac_assignments.py`,
`config/mac_assignments.json`), the lead's collect step (`scripts/mac_collect.py`), the lock's TAKEN line with its
memory, and the host named in run_clean's log and the agent's record (never in a manifest: `extended/results.py` is
frozen by W42-R1 and W42-R2).

Each refusal has its planted defect: the schema (a missing field, a short sha, a duplicate name, a command outside
`python scripts/` and `python identity/`, shell syntax, every held-out and confirmation-window marker); a lock held;
memory unreadable or short; the price-level guard refusing; a non-zero exit; a wrong commit (and a dirty one) in a
manifest; a push to a ref that is not `mac/<run>`. The guard runs before the push: `test_guard_refusal_pushes_nothing`
fails if the order is swapped. All on synthetic stand-ins (`tests/mac_world.py`): a fake origin made by
`git init --bare` in a temporary folder, a fake run command, darwin mocked; no real bars, no heavy run, and the run lock
a temporary file, never this machine's.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import plistlib
import subprocess
import sys
from pathlib import Path

import pytest

import mac_world as MW

ROOT = MW.ROOT
import run_lock as RL  # noqa: E402  (mac_world put scripts/ on the path)
import worktrees as W  # noqa: E402
import mac_agent as AG  # noqa: E402
import mac_collect as CO  # noqa: E402
from extended import mac_assignments as MA  # noqa: E402
from extended import mac_transport as MT  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)


RC = MW.load_run_clean()


# ------------------------------------------------------------------------------------------------------ fixtures

def _patch(w: MW.World, set_):
    set_(W, "ROOT", w.mac)                               # run_clean makes its checkouts from the Mac's clone
    set_(RC, "RUNS", w.runs)
    set_(RL, "LOCK", w.tmp / "run.lock")
    set_(RL, "available_gb", lambda: 8.0)


def _cleanup(w: MW.World) -> None:
    if w.runs.is_dir():
        for wt in w.runs.iterdir():
            if wt.is_dir() and (wt / ".git").exists():
                subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=w.mac, capture_output=True)


@pytest.fixture()
def world(tmp_path, monkeypatch):
    w = MW.templated("bare", MW.make_world, tmp_path / "w")
    _patch(w, monkeypatch.setattr)
    yield w
    _cleanup(w)


def _build_pushed(base: Path, mode: str = "ok") -> MW.World:
    """A world in which the agent has run and pushed `mac/t-run` (the collect tests' start), its checkout removed."""
    w = MW.make_world(base)
    mp = pytest.MonkeyPatch()
    try:
        _patch(w, mp.setattr)
        w.assign([w.entry(mode=mode)])
        a, said = agent(w)
        assert a.wake() == AG.OK, said
    finally:
        mp.undo()
        _cleanup(w)
    return w


@pytest.fixture()
def pushed(tmp_path, monkeypatch):
    w = MW.templated("pushed", _build_pushed, tmp_path / "w")
    _patch(w, monkeypatch.setattr)
    yield w
    _cleanup(w)


def agent(w: MW.World, run_clean=None, **kw) -> tuple[AG.Agent, list[str]]:
    said: list[str] = []
    rc = run_clean or MW.in_process_run_clean(RC)
    kw.setdefault("report_dirs", (w.tmp / "no-reports",))
    kw.setdefault("sh", lambda argv, timeout: (None, f"(not available: {argv[0]} is not on this machine)"))
    _pip(kw)
    return AG.Agent(repo=w.mac, runs=w.runs, state=w.state, run_clean=rc, say=said.append, **kw), said


def _pip(kw: dict) -> None:
    """Q-269: no pip and no metadata of this machine -- a fake interpreter holding every pin, unless a test gives one."""
    if "installer" not in kw:
        fp = MW.satisfied_pip()
        kw["installer"] = fp
        kw.setdefault("version_of", fp.version)


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def plain_verify(csv: Path) -> tuple[bool, str]:
    """The vendored check's rule (the CSV's sha256 against its manifest's), in this process."""
    m = json.loads(Path(str(csv) + MA.MANIFEST_SUFFIX).read_text(encoding="utf-8"))
    return (sha256(csv.read_bytes()) == m["sha256"]), "sha256"


# --------------------------------------------------------------------------------------------------- the schema

GOOD = {"name": "h4b-naive-p1", "commit": "7ed79fb6e5a8179311548e3574f76a503b38a115",
        "command": "python scripts/h4_rebaseline.py --part H4-B --baseline naive_coin --start-lo 0 --start-hi 150 "
                   "--part-tag p1 --workers 2",
        "hours": 6.0, "mem_gb": 3.0, "task": "Q-188b",
        "outputs": ["results/h4_units_naive_coin_p1.csv", "results/h4_readings_naive_coin_p1.csv",
                    "results/h4_trades_naive_coin_p1.csv"]}


def doc(*runs, acks=()):
    return json.dumps({"version": 1, "about": "x", "runs": list(runs), "failures_acknowledged": list(acks)})


def problems(**change):
    e = dict(GOOD)
    for k, v in change.items():
        if v is None:
            e.pop(k)
        else:
            e[k] = v
    with pytest.raises(MA.AssignmentError) as ei:
        MA.parse(doc(e))
    return " | ".join(ei.value.problems)


def test_a_good_entry_is_accepted():
    book = MA.parse(doc(GOOD))
    assert book.runs[0].name == "h4b-naive-p1" and book.runs[0].argv()[:2] == ["python", "scripts/h4_rebaseline.py"]
    assert MA.expected_files(book.runs[0]) == {p for o in GOOD["outputs"] for p in (o, o + ".manifest.json")}


def test_the_committed_file_is_accepted():
    book = MA.parse((ROOT / MA.CONFIG_REL).read_text(encoding="utf-8"))
    assert isinstance(book.runs, tuple)


@pytest.mark.parametrize("field", MA.FIELDS)
def test_a_missing_field_is_refused(field):
    assert f"the field {field!r} is missing" in problems(**{field: None})


@pytest.mark.parametrize("sha", ["7ed79fb", "7ed79fb6e5a8179311548e3574f76a503b38a11", "7ED79FB6E5A8179311548E3574F76A503B38A115",
                                 "7ed79fb6e5a8179311548e3574f76a503b38a115-dirty", 12345])
def test_a_short_or_malformed_sha_is_refused(sha):
    assert "full 40-character" in problems(commit=sha)


def test_a_duplicate_name_is_refused():
    other = dict(GOOD, outputs=["results/x.csv"])
    with pytest.raises(MA.AssignmentError) as ei:
        MA.parse(doc(GOOD, other))
    assert any("appears more than once" in p for p in ei.value.problems)


@pytest.mark.parametrize("cmd", ["bash scripts/x.sh", "python -c print(1)", "python vendor/stage2/scripts/x.py",
                                 " python scripts/x.py", "python3 scripts/x.py", "python scripts/x.sh",
                                 "python results/x.py", "python  scripts/x.py", "python scripts/../vendor/x.py",
                                 "python scripts"])
def test_a_command_outside_scripts_and_identity_is_refused(cmd):
    assert "command" in problems(command=cmd)


@pytest.mark.parametrize("cmd", ["python scripts/x.py; rm -rf ~", "python scripts/x.py && git push",
                                 "python scripts/x.py | tee y", "python scripts/x.py $(whoami)",
                                 "python scripts/x.py > out.txt", "python scripts/x.py 'quoted'",
                                 "python scripts/x.py `id`"])
def test_shell_syntax_is_refused(cmd):
    assert "characters outside" in problems(command=cmd)


@pytest.mark.parametrize("script", ["scripts/run_clean.py", "scripts/mac_agent.py", "scripts/run_lock.py"])
def test_the_agents_own_scripts_are_refused(script):
    assert "agent's own scripts" in problems(command=f"python {script} --x")


@pytest.mark.parametrize("cmd", [
    "python scripts/x.py --from 2024-01-02", "python scripts/x.py --day 2026-07-17", "python scripts/x.py --d 20260717",
    "python scripts/x.py --start 2025/03/04", "python scripts/x.py --block judged", "python scripts/x.py --block=heldout",
    "python scripts/x.py --journey-block test", "python scripts/x.py --part heldout_test", "python scripts/x.py --held-out",
    "python scripts/x.py --confirmation", "python scripts/x.py --mode verdict", "python scripts/x.py --year 2024",
    "python scripts/x.py --years 2026", "python scripts/x.py --window oos", "python scripts/x.py --end-date 2023-12-30",
    "python identity/stage2_identity.py --only u1 --judged"])
def test_held_out_and_confirmation_markers_are_refused(cmd):
    assert "marks" in problems(command=cmd) or "date" in problems(command=cmd) or "block" in problems(command=cmd) \
        or "year" in problems(command=cmd)


@pytest.mark.parametrize("cmd", ["python scripts/x.py --until 2023-12-29", "python scripts/x.py --block search",
                                 "python scripts/x.py --start-hi 2048 --workers 2", "python scripts/x.py --year 2023",
                                 "python identity/stage2_identity.py --only u1 --u1-starts all"])
def test_search_year_commands_are_not_markers(cmd):
    assert MA.window_markers(cmd) == [] and MA.parse(doc(dict(GOOD, command=cmd)))


def test_markers_in_names_and_outputs_are_refused():
    assert "marks" in problems(name="p14-heldout")
    assert "date" in problems(outputs=["results/x_20240102.csv"])


@pytest.mark.parametrize("change", [dict(hours=0), dict(hours=-1), dict(hours=True), dict(hours="6"),
                                    dict(mem_gb=0), dict(mem_gb=1e9), dict(task="188b"), dict(name="H4B"),
                                    dict(name="a/b"), dict(name="x" * 65), dict(outputs=[]),
                                    dict(outputs=["results/a.csv", "results/a.csv"]), dict(outputs=["out/a.csv"]),
                                    dict(outputs=["results/a.csv.manifest.json"]), dict(outputs=["results/sub/a.csv"]),
                                    dict(extra=1)])
def test_other_malformed_fields_are_refused(change):
    assert problems(**change)


def test_top_level_problems_are_refused():
    for bad in ('{"version": 2, "runs": []}', '{"version": 1, "runs": {}}', '{"version": 1, "runs": [], "x": 1}',
                '{"version": 1, "runs": [], "failures_acknowledged": ["A B"]}', '[]', 'not json',
                '{"version": 1, "version": 1, "runs": []}', '{"version": 1, "runs": [], "about": NaN}'):
        with pytest.raises(MA.AssignmentError):
            MA.parse(bad)


# ------------------------------------------------------------------------------------- the lock's TAKEN line

VM_STAT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                               65536.
Pages active:                            400000.
Pages inactive:                          131072.
Pages speculative:                        65536.
"""


def test_taken_line_prints_the_memory_on_darwin(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(RL, "LOCK", tmp_path / "run.lock")
    monkeypatch.setattr(RL.sys, "platform", "darwin")
    monkeypatch.setattr(RL.os, "name", "posix")

    class Done:
        stdout = VM_STAT

    monkeypatch.setattr(RL.subprocess, "run", lambda *a, **k: Done())
    assert RL.main(["take", "--job", "j", "--task", "Q-229", "--holder", "t", "--hours", "1", "--mem-gb", "3"]) == 0
    line = [x for x in capsys.readouterr().out.splitlines() if x.startswith("TAKEN")][0]
    rec = json.loads((tmp_path / "run.lock").read_text(encoding="utf-8"))
    assert rec["mem_gb_available_at_start"] == 4.0 and rec["mem_gb_needed"] == 3.0
    assert "memory available at the take 4.00 GB, needed 3.00 GB" in line


@pytest.mark.skipif(os.name != "nt", reason="the Windows reading")
def test_taken_line_prints_the_memory_on_windows(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(RL, "LOCK", tmp_path / "run.lock")
    assert RL.main(["take", "--job", "j", "--task", "Q-229", "--holder", "t", "--hours", "1", "--mem-gb", "0.01"]) == 0
    line = [x for x in capsys.readouterr().out.splitlines() if x.startswith("TAKEN")][0]
    rec = json.loads((tmp_path / "run.lock").read_text(encoding="utf-8"))
    assert f"memory available at the take {rec['mem_gb_available_at_start']:.2f} GB, needed 0.01 GB" in line


def test_memory_words_come_from_the_record():
    assert RL.memory_words({"mem_gb_available_at_start": 5.5, "mem_gb_needed": 2}) == \
        "memory available at the take 5.50 GB, needed 2.00 GB"
    assert "unread" in RL.memory_words({"mem_gb_needed": 2})


# ---------------------------------------------------------------------------------------------- a good run

def test_a_run_is_pushed_to_its_mac_branch_only(world):
    world.assign([world.entry()])
    before = world.remote_refs()
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.trace == ["guard", "push"]                              # the guard, then the push
    after = world.remote_refs()
    new = {r for r in after if r not in before}
    assert new == {"refs/heads/mac/t-run", AG.STATUS_REF}            # the run's ref and the heartbeat's, no other
    assert all(after[r] == before[r] for r in before)
    assert world.status_files() == [AG.STATUS_FILE] and world.status()["state"] == "idle"
    files = MW.git(world.origin, "ls-tree", "-r", "--name-only", "refs/heads/mac/t-run").splitlines()
    assert sorted(files) == sorted(["results/t_units.csv.gz", "results/t_units.csv.manifest.json",      # Q-258
                                    "results/t_trades.csv.gz", "results/t_trades.csv.manifest.json", "run.log",
                                    "run.json"])
    log = MW.git(world.origin, "show", "refs/heads/mac/t-run:run.log").splitlines()
    assert log[0].startswith("host: ") and log[-1] == "EXIT 0"      # run_clean names the host in its log
    rec = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-run:run.json"))
    assert rec["assignment"]["commit"] == world.commit and rec["host"]
    assert (world.state / "t-run.done").is_file()
    assert MW.git(world.mac, "status", "--porcelain") == ""          # nothing written into the agent's tree
    # the exact command was run through run_clean with the lock's figures
    args = a.run_clean.calls[0]
    assert args[:10] == ["--name", "t-run", "--commit", world.commit, "--hours", "1.0", "--mem-gb", "1.0", "--task",
                         "Q-229"]
    assert args[args.index("--") + 1:][1:] == world.entry()["command"].split()[1:]
    # a second wake runs nothing
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK and not a2.run_clean.calls and any("nothing to run" in s for s in said2)


def test_the_assignment_is_read_from_origin_master_not_a_local_edit(world):
    world.assign([])
    cfg = world.mac / MA.CONFIG_REL
    cfg.parent.mkdir(exist_ok=True)
    cfg.write_text(MW.json.dumps({"version": 1, "runs": [world.entry()], "failures_acknowledged": []}),
                   encoding="utf-8")
    MW.git(world.mac, "add", "-A")
    MW.git(world.mac, "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-q", "-m", "local")
    # the self-update refuses this diverged tree first (the Mac self-report): nothing read, nothing run, the status blocked
    a0, said0 = agent(world)
    assert a0.wake() == AG.BAD and not a0.run_clean.calls and world.status()["state"] == "blocked"
    # without it (the read alone under test): the local edit is not read either
    a, said = agent(world, update=False)
    assert a.wake() == AG.OK and not a.run_clean.calls and world.mac_refs_on_origin() == []


def test_a_branch_already_on_origin_is_skipped(world):
    world.assign([world.entry()])
    MW.git(world.lead, "push", "-q", "origin", f"{world.commit}:refs/heads/mac/t-run")
    a, said = agent(world)
    assert a.wake() == AG.OK and not a.run_clean.calls and (world.state / "t-run.done").is_file()


def test_stop_file_starts_nothing(world):
    world.assign([world.entry()])
    world.state.mkdir(parents=True)
    (world.state / "STOP").write_text("")
    a, said = agent(world)
    assert a.wake() == AG.OK and not a.run_clean.calls


def test_a_refused_file_starts_nothing(world):
    world.assign([world.entry(commit="abc1234")])
    a, said = agent(world)
    assert a.wake() == AG.BAD and not a.run_clean.calls and any("full 40-character" in s for s in said)


def test_a_commit_not_on_origin_starts_nothing(world):
    world.assign([world.entry(commit="1" * 40)])
    a, said = agent(world)
    assert a.wake() == AG.BAD and not a.run_clean.calls


# ---------------------------------------------------------------------------------- the lock and the memory

def test_a_held_lock_starts_nothing_and_is_not_stolen(world):
    world.assign([world.entry()])
    RL.LOCK.write_text(json.dumps({"job": "other", "expected_end": "2000-01-01T00:00:00+00:00"}), encoding="utf-8")
    a, said = agent(world)
    assert a.wake() == AG.HELD and not a.run_clean.calls
    assert json.loads(RL.LOCK.read_text(encoding="utf-8"))["job"] == "other"      # stale or not, never taken
    assert not (world.runs / "t-run").exists() and not list(world.state.glob("t-run.*"))


def test_unreadable_memory_starts_nothing(world, monkeypatch):
    world.assign([world.entry()])
    monkeypatch.setattr(RL, "available_gb", lambda: None)
    a, said = agent(world)
    assert a.wake() == AG.MEMORY and not a.run_clean.calls and not RL.LOCK.exists()


def test_short_memory_starts_nothing(world, monkeypatch):
    world.assign([world.entry(mem_gb=6.0)])
    monkeypatch.setattr(RL, "available_gb", lambda: 2.0)
    a, said = agent(world)
    assert a.wake() == AG.MEMORY and not a.run_clean.calls


def test_unreadable_memory_at_run_cleans_take_starts_nothing(world, monkeypatch):
    # the agent's own look passed; run_clean's take (run_lock) then reads no memory: exit 4, no command, no marker
    world.assign([world.entry()])
    rc = MW.in_process_run_clean(RC)

    def unreadable_then(args):
        monkeypatch.setattr(RL, "available_gb", lambda: None)
        return rc(args)

    a, said = agent(world, run_clean=unreadable_then)
    assert a.wake() == AG.MEMORY
    assert not (world.runs / "t-run.log").exists() and not list(world.state.glob("t-run.*"))
    assert world.mac_refs_on_origin() == [] and not RL.LOCK.exists()


def test_a_lock_taken_at_run_cleans_take_starts_nothing(world):
    world.assign([world.entry()])
    rc = MW.in_process_run_clean(RC)

    def held_then(args):
        RL.LOCK.write_text(json.dumps({"job": "other", "expected_end": "2999-01-01T00:00:00+00:00"}), encoding="utf-8")
        return rc(args)

    a, said = agent(world, run_clean=held_then)
    assert a.wake() == AG.HELD and not list(world.state.glob("t-run.*"))
    assert json.loads(RL.LOCK.read_text(encoding="utf-8"))["job"] == "other"


def test_a_second_agent_at_once_starts_nothing(world):
    world.assign([world.entry()])
    with AG.single_instance(world.state / "agent.instance") as alone:
        assert alone
        a, said = agent(world)
        assert a.wake() == AG.HELD and not a.run_clean.calls


# ----------------------------------------------------------------------------------------------- failures

def test_a_non_zero_exit_pushes_nothing_and_is_never_rerun(world):
    world.assign([world.entry(mode="fail"), world.entry(name="t-next")])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    assert world.mac_refs_on_origin() == [] and "push" not in a.trace
    rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
    assert any("planted failure" in x for x in rec["log_tail"]) and rec["log_tail"][-1] == "EXIT 1"
    assert any(s.startswith("mac_agent: FAILED: t-run") for s in said)
    a2, _ = agent(world)                                         # blocked: nothing new until the lead acknowledges
    assert a2.wake() == AG.BLOCKED and not a2.run_clean.calls
    world.assign([world.entry(mode="fail"), world.entry(name="t-next")], acks=("t-run",))
    a3, _ = agent(world)
    assert a3.wake() == AG.OK
    assert [c[1] for c in a3.run_clean.calls] == ["t-next"]       # the failed one is never re-run
    assert world.mac_refs_on_origin() == ["refs/heads/mac/t-next"]


def test_an_interrupted_run_is_a_failure_not_a_rerun(world):
    world.assign([world.entry()])
    (world.runs / "t-run").mkdir(parents=True)
    a, said = agent(world)
    assert a.wake() == AG.FAILED and not a.run_clean.calls and (world.state / "t-run.failed").is_file()


@pytest.mark.parametrize("mode,why", [("wrongcommit", "not the assignment's"), ("dirty", "not the assignment's"),
                                      ("badsha", "sha256"), ("extra", "not assigned")])
def test_a_wrong_manifest_or_file_pushes_nothing(world, mode, why):
    world.assign([world.entry(mode=mode)])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    assert why in json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]
    assert a.trace == []                                          # refused before the guard and the push


def test_a_missing_output_pushes_nothing(world):
    e = world.entry()
    e["outputs"] = e["outputs"] + ["results/t_absent.csv"]
    world.assign([e])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []


# ------------------------------------------------------------------------------- the guard, before the push

def test_guard_refusal_pushes_nothing(world):
    """The real guard refuses a CSV with a price level; nothing is pushed. Swapping the guard and the push in
    `publish` makes this fail (the push would have happened)."""
    world.assign([world.entry(mode="price")])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    assert a.trace == ["guard"] and world.mac_refs_on_origin() == []
    assert not a.local(MA.parse(MW.git(world.lead, "show", "HEAD:" + MA.CONFIG_REL)).runs[0])
    reason = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]
    assert "price-level guard refused" in reason and "close" in reason


def test_a_refusing_guard_stops_any_run(world, monkeypatch):
    world.assign([world.entry()])
    a, said = agent(world)
    pushed = []
    monkeypatch.setattr(a, "guard", lambda run, idx: (a.trace.append("guard"), ["REFUSED planted"])[1])
    monkeypatch.setattr(a, "push", lambda ref: pushed.append(ref))
    assert a.wake() == AG.FAILED and pushed == [] and world.mac_refs_on_origin() == []


#: an allow-list accepting every finding of the fake run's two files (every rule, any column)
ALLOW_ALL = MW.ALLOWLIST + "".join(f"results/{f}.csv,{rule},*,a test's planted entry\n"
                                   for f in ("t_units", "t_trades") for rule in ("name", "level", "pair", "timestamp"))


def test_the_guard_reads_origin_masters_allow_list(world):
    """A local edit of the allow-list that would accept the price column is not read (the mutant A17's test: the
    entries cover every rule, so only the list's source decides)."""
    world.assign([world.entry(mode="price")])
    (world.mac / "tests" / "price_level_allowlist.csv").write_text(ALLOW_ALL, encoding="utf-8")
    a0, _ = agent(world)                                 # a tracked file edited: the self-update refuses (the Mac self-report)
    assert a0.wake() == AG.BAD and not a0.run_clean.calls
    a, said = agent(world, update=False)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []


def test_origin_masters_allow_list_is_the_one_applied(world):
    # the positive control: the same entries committed on master let the run through
    (world.lead / "tests" / "price_level_allowlist.csv").write_text(ALLOW_ALL, encoding="utf-8")
    world.assign([world.entry(mode="price")])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.trace == ["guard", "push"] and world.mac_refs_on_origin() == ["refs/heads/mac/t-run"]


def test_a_failed_push_is_retried_with_the_guard_first(world, monkeypatch):
    world.assign([world.entry()])
    a, said = agent(world)
    real = a.git

    def offline(*args, **kw):
        if args and args[0] == "push":
            raise RuntimeError("git push: offline")
        return real(*args, **kw)

    monkeypatch.setattr(a, "git", offline)
    assert a.wake() == AG.BAD and world.mac_refs_on_origin() == [] and not (world.state / "t-run.done").exists()
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK and a2.trace == ["guard", "push"] and not a2.run_clean.calls
    assert world.mac_refs_on_origin() == ["refs/heads/mac/t-run"]


@pytest.mark.parametrize("ref", ["refs/heads/master", "refs/heads/wt/wt-mac", "mac/t-run", "refs/heads/mac/T",
                                 "refs/heads/mac/t-run:refs/heads/master", "refs/heads/mac/../master",
                                 "refs/tags/mac/t-run", "+refs/heads/mac/t-run", "refs/heads/mac/a/b",
                                 "refs/heads/mac/status"])
def test_a_push_to_any_other_ref_is_refused(world, ref):
    a, _ = agent(world)
    before = world.remote_refs()
    with pytest.raises(AG.AgentRefused):
        a.push(ref)
    assert world.remote_refs() == before and "push" not in a.trace


def test_a_push_to_another_remote_is_refused(world):
    a, _ = agent(world)
    a.remote = "elsewhere"
    with pytest.raises(AG.AgentRefused):
        a.push("refs/heads/mac/t-run")


# --------------------------------------------------------------------------------------------- the timer, status

def test_the_plist_is_a_launchd_timer_for_this_tree(tmp_path):
    p = plistlib.loads(AG.plist(repo=Path("/Users/op/stage2x/stage-2-extended"), runs=Path("/Users/op/runs"),
                                python="/Users/op/stage2x/venv/bin/python"))
    assert p["Label"] == AG.LABEL and p["StartInterval"] == AG.INTERVAL_S and p["RunAtLoad"] is True
    assert p["ProgramArguments"] == ["/usr/bin/caffeinate", "-i", "/Users/op/stage2x/venv/bin/python",
                                     str(Path("/Users/op/stage2x/stage-2-extended") / "scripts" / "mac_agent.py")]
    assert p["EnvironmentVariables"]["OMP_NUM_THREADS"] == "1"
    assert p["StandardOutPath"].endswith("agent.log")
    # the Mac self-report: the run outlives a killed agent (the agent waits on it, so a normal end leaves nothing); no throttling
    assert p["AbandonProcessGroup"] is True and p["ProcessType"] == "Interactive"
    assert set(p) == {"Label", "AbandonProcessGroup", "ProcessType", "ProgramArguments", "WorkingDirectory",
                      "StartInterval", "RunAtLoad", "StandardOutPath", "StandardErrorPath", "EnvironmentVariables"}


def test_status_changes_nothing(world, capsys):
    world.assign([world.entry()])
    MW.git(world.mac, "fetch", "-q", "origin")
    a, said = agent(world)
    assert a.status() == AG.OK and not a.run_clean.calls and world.mac_refs_on_origin() == []
    assert any("not done or failed: ['t-run']" in s for s in said)


# ---------------------------------------------------------------------------------------------- the collect

def run_and_push(world, **kw) -> None:
    world.assign([world.entry(**kw)])
    a, said = agent(world)
    assert a.wake() == AG.OK, said


def craft(world, name: str, edit) -> None:
    """Rewrite the run's branch on origin with `edit(files: dict[path, bytes])` applied -- what a broken or forged
    branch would hold (the agent itself refuses these before pushing)."""
    ref = f"refs/heads/mac/{name}"
    files = {p: subprocess.run(["git", "show", f"{ref}:{p}"], cwd=world.origin, capture_output=True,
                               check=True).stdout
             for p in MW.git(world.origin, "ls-tree", "-r", "--name-only", ref).splitlines()}
    edit(files)
    idx = world.tmp / "craft.index"
    if idx.exists():
        idx.unlink()
    env = {**os.environ, "GIT_INDEX_FILE": str(idx)}
    for p, data in files.items():
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=world.origin, input=data,
                              capture_output=True, check=True).stdout.decode().strip()
        subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},{p}"], cwd=world.origin,
                       env=env, check=True, capture_output=True)
    tree = subprocess.run(["git", "write-tree"], cwd=world.origin, env=env, capture_output=True,
                          check=True).stdout.decode().strip()
    c = subprocess.run(["git", "commit-tree", tree, "-m", "crafted"], cwd=world.origin, capture_output=True, check=True,
                       env={**os.environ, **AG.IDENT}).stdout.decode().strip()
    MW.git(world.origin, "update-ref", ref, c)


def manifest_edit(path: str, **change):
    def edit(files):
        m = json.loads(files[path])
        for k, v in change.items():
            if k == "clean_run":
                m["provenance"]["clean_run"].update(v)
                for kk, vv in list(v.items()):
                    if vv is None:
                        m["provenance"]["clean_run"].pop(kk)
            else:
                m[k] = v
        files[path] = json.dumps(m).encode()
    return edit


def gz_bytes(raw: bytes) -> bytes:
    """`raw` gzipped in the agent's declared form (Q-258)."""
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", compresslevel=MT.GZ_LEVEL, fileobj=buf, mtime=0) as g:
        g.write(raw)
    return buf.getvalue()


def gz_forge(path: str, change, *, record: bool = True, raw_sha: bool = True, manifest: bool = False):
    """An edit of a compressed branch (Q-258): the output `path`'s raw bytes changed by `change`, its gz rewritten,
    and -- unless told not to -- `run.json`'s gz sha256 (`record`), its raw sha256 and files entry (`raw_sha`) and the
    manifest's sha256 (`manifest`) made to agree, so that only the check left out can tell."""
    def edit(files):
        raw = change(gzip.decompress(files[path + ".gz"]))
        files[path + ".gz"] = gz = gz_bytes(raw)
        rec = json.loads(files["run.json"])
        if record:
            rec["compressed"][path].update(gz_sha256=sha256(gz), gz_bytes=len(gz))
        if raw_sha:
            rec["compressed"][path].update(raw_sha256=sha256(raw), raw_bytes=len(raw))
            rec["files"][path] = sha256(raw)
        files["run.json"] = json.dumps(rec, indent=2, sort_keys=True).encode()
        if manifest:
            m = json.loads(files[path + MA.MANIFEST_SUFFIX])
            m["sha256"] = sha256(raw)
            files[path + MA.MANIFEST_SUFFIX] = json.dumps(m, indent=2, sort_keys=True).encode()
            rec["files"][path + MA.MANIFEST_SUFFIX] = sha256(files[path + MA.MANIFEST_SUFFIX])
            files["run.json"] = json.dumps(rec, indent=2, sort_keys=True).encode()
    return edit


def collect(world, name="t-run", hold=None):
    return CO.collect(world.pc, name, hold or world.tmp / "held", verify=plain_verify, say=lambda s: None)


def test_collect_copies_a_good_run(pushed):
    world = pushed
    dest = collect(world)
    assert sorted(p.name for p in dest.iterdir()) == sorted(["t_units.csv", "t_units.csv.manifest.json", "t_trades.csv",
                                                             "t_trades.csv.manifest.json", "run.log", "run.json"])
    body = gzip.decompress(subprocess.run(["git", "show", "refs/heads/mac/t-run:results/t_units.csv.gz"],
                                          cwd=world.origin, capture_output=True, check=True).stdout)
    assert (dest / "t_units.csv").read_bytes() == body and body.startswith(b"unit,value\n")
    assert not list(world.tmp.glob("held/**/*.gz")) and not list(world.tmp.glob("held/.*"))   # never the gz
    with pytest.raises(CO.CollectRefused, match="never overwritten"):
        collect(world)


M = "results/t_units.csv.manifest.json"


@pytest.mark.parametrize("edit,match", [
    (manifest_edit(M, git_commit="0" * 40), "not the assignment's"),
    (manifest_edit(M, git_commit=None), "not the assignment's"),
    (manifest_edit(M, git_dirty=True), "not clean"),
    (manifest_edit(M, result_file="other.csv"), "is for"),
    (manifest_edit(M, clean_run={"name": "another"}), "not from the clean run"),
    (lambda f: f.pop("results/t_trades.csv"), "missing"),
    (lambda f: f.update({"results/more.csv": b"a\n1\n"}), "not assigned"),
    (lambda f: f.update({"run.log": f["run.log"] + b"EXIT 1\n"}), "EXIT 0"),
    (lambda f: f.update({"run.json": f["run.json"].replace(b"Q-229", b"Q-999")}), "assignment is not"),
    (lambda f: f.update({"results/t_units.csv": f["results/t_units.csv"] + b"9,9\n"}), "verify_result"),
])
def test_collect_refuses_a_mismatch(pushed, edit, match):
    """On the plain form a branch pushed before Q-258 holds (each refusal as before)."""
    world = pushed
    world.to_plain("refs/heads/mac/t-run")
    craft(world, "t-run", edit)
    with pytest.raises(CO.CollectRefused, match=match):
        collect(world)
    assert not (world.tmp / "held" / "t-run").exists()


def test_collect_refuses_a_holding_folder_in_results_or_a_tree(pushed):
    world = pushed
    with pytest.raises(CO.CollectRefused, match="results/ folder"):
        collect(world, hold=world.tmp / "results" / "held")
    with pytest.raises(CO.CollectRefused, match="tree of this repository"):
        collect(world, hold=ROOT / "held")


def test_collect_refuses_a_run_not_assigned(pushed):
    world = pushed
    world.assign([world.entry(name="other")])
    with pytest.raises(CO.CollectRefused, match="has no run"):
        collect(world)


def _checkouts(world, checkout: str) -> None:
    def edit(files):
        for p in (M, "results/t_trades.csv.manifest.json"):
            m = json.loads(files[p])
            m["provenance"]["clean_run"]["checkout"] = checkout
            files[p] = json.dumps(m).encode()
    craft(world, "t-run", edit)


def test_the_host_is_taken_from_the_log_and_the_record(pushed):
    """A manifest never names the host (extended/results.py is frozen, the corrective cycle's ruling 2): the log's
    first line, the record and the POSIX checkout paths name it, and must agree."""
    world = pushed
    said = []
    CO.collect(world.pc, "t-run", world.tmp / "held", verify=plain_verify, say=said.append)
    rec = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-run:run.json"))
    assert f"host {rec['host']}: from the run's log and the record" in said[0]
    for p in (M, "results/t_trades.csv.manifest.json"):
        assert "host" not in json.loads(MW.git(world.origin, "show", f"refs/heads/mac/t-run:{p}"))["provenance"][
            "clean_run"]


@pytest.mark.parametrize("checkout", [r"C:\Users\x\stage2-extended-runs\t-run",
                                      "/Users/op/stage2-extended-runs/another-run", "/Users/op/runs/t-run", ""])
def test_the_checkout_must_be_a_posix_runs_path_of_the_run(pushed, checkout):
    _checkouts(pushed, checkout)
    with pytest.raises(CO.CollectRefused, match="POSIX"):
        collect(pushed)


def test_the_logs_host_must_be_the_records(pushed):
    craft(pushed, "t-run", lambda f: f.update({"run.log": b"host: elsewhere (darwin)\n" + f["run.log"]}))
    with pytest.raises(CO.CollectRefused, match="does not name the record's host"):
        collect(pushed)


def test_the_records_host_must_be_the_logs(pushed):
    def edit(f):
        rec = json.loads(f["run.json"])
        rec["host"] = "elsewhere"
        f["run.json"] = json.dumps(rec).encode()
    craft(pushed, "t-run", edit)
    with pytest.raises(CO.CollectRefused, match="does not name the record's host"):
        collect(pushed)


def test_a_record_without_a_host_is_refused(pushed):
    def edit(f):
        rec = json.loads(f["run.json"])
        rec.pop("host")
        f["run.json"] = json.dumps(rec).encode()
    craft(pushed, "t-run", edit)
    with pytest.raises(CO.CollectRefused, match="names no host"):
        collect(pushed)


def test_the_collect_script_uses_the_vendored_verify(pushed):
    """End to end in its own process (the vendored verify_result imports the engine's results module): a good run is
    collected; a CSV changed after its manifest is refused with nothing copied."""
    world = pushed
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = [sys.executable, str(ROOT / "scripts" / "mac_collect.py"), "--repo", str(world.pc), "--run", "t-run"]
    ok = subprocess.run([*cmd, "--hold", str(world.tmp / "held")], capture_output=True, text=True, env=env, timeout=300)
    assert ok.returncode == 0 and "COLLECTED" in ok.stdout and "2 decompressed from gz" in ok.stdout, ok.stderr
    # the raw bytes changed, the gz and run.json made to agree: only the manifest (verify_result) can tell
    craft(world, "t-run", gz_forge("results/t_units.csv", lambda raw: raw + b"9,9\n"))
    bad = subprocess.run([*cmd, "--hold", str(world.tmp / "held2")], capture_output=True, text=True, env=env,
                         timeout=300)
    assert bad.returncode == 1 and "has been modified since it was written" in bad.stderr, bad.stderr
    assert not (world.tmp / "held2" / "t-run").exists()


def test_the_agents_git_never_prompts(world, monkeypatch):
    seen = []
    real = AG.subprocess.run

    def spy(cmd, *a, **kw):
        seen.append((kw.get("env") or {}).get("GIT_TERMINAL_PROMPT"))
        return real(cmd, *a, **kw)

    a, _ = agent(world)
    monkeypatch.setattr(AG.subprocess, "run", spy)
    a.git("rev-parse", "HEAD")
    assert seen == ["0"]


# ======================================================================== the Mac self-report: the agent reports its own state
#
# The incident (the operator, 2026-12-01): a run's whole process tree died with no EXIT and no marker, the lock stayed
# held, every later wake said "HELD ... STALE" and no one on the PC knew. Each test below is that incident's piece.

import getpass  # noqa: E402
import socket  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

HOST = socket.gethostname()


def _iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def dead_pid() -> int:
    p = subprocess.Popen([sys.executable, "-c", "0"])
    p.wait()
    assert not AG.pid_alive(p.pid)
    return p.pid


def _age(path: Path, seconds: float) -> None:
    t = time.time() - seconds
    os.utime(path, (t, t))


def held_lock(world, *, holder=None, pid=None, log_age_s=1200.0, job="t-run", log=True) -> dict:
    """The incident's lock: this host's agent's run, started hours ago, its log `log_age_s` seconds old."""
    now = datetime.now(timezone.utc)
    lg = world.runs / f"{job}.log"
    if log:
        world.runs.mkdir(parents=True, exist_ok=True)
        lg.write_text("host: a-mac (darwin)\n" + "".join(f"start {i} of 150 done\n" for i in range(80)),
                      encoding="utf-8")
        _age(lg, log_age_s)
    lock = {"job": job, "task": "Q-229", "holder": holder or f"mac_agent ({HOST})", "start": _iso(now - timedelta(hours=3)),
            "expected_end": _iso(now - timedelta(hours=1)), "mem_gb_needed": 1.0, "mem_gb_available_at_start": 8.0,
            "cmd": "python scripts/fake_run.py --mode ok", "pid": pid, "log": str(lg)}
    RL.LOCK.write_text(json.dumps(lock, indent=2), encoding="utf-8")
    return lock


USER = getpass.getuser()
#: long numbers made here, never typed: the scrub's planted figures (one repeated digit, no seed's form)
LONG8, LONG5 = "8" * 8, "7" * 5


class FakeTools:
    """The diagnostic commands as a Mac would answer them (one missing), every call recorded."""

    def __init__(self):
        self.calls: list[list[str]] = []

    def __call__(self, argv, timeout):
        self.calls.append(list(argv))
        assert timeout > 0
        tool = argv[0]
        if tool == "log":
            return 0, "".join(f"kernel: memorystatus: line {i}\n" for i in range(500)) + \
                "kernel: memorystatus: killing_specific_process pid 4242 [python3.12] (per-process-limit)\n"
        if tool == "pmset":
            return 0, "".join(f"2026-12-01 0{i % 10}:00:00 +0000 Sleep  Entering Sleep state\n"
                              f"2026-12-01 0{i % 10}:30:00 +0000 Assertions  PID 1 noise\n" for i in range(200))
        if tool == "last":
            return 0, f"{USER}  console  Mon Dec  1 01:00   still logged in\nreboot  ~  Mon Dec  1 00:59\n"
        if tool == "sysctl":
            return 0, "hw.memsize: 17179869184\n"
        return None, f"(not available: {tool} is not on this machine)"


def reports(world) -> Path:
    d = world.tmp / "reports"
    d.mkdir(exist_ok=True)
    (d / "JetsamEvent-2026-12-01-010203.ips").write_text("".join(f'{{"line": {i}}}\n' for i in range(300)),
                                                         encoding="utf-8")
    (d / "old.crash").write_text("old\n", encoding="utf-8")
    _age(d / "old.crash", 3 * 86400)
    return d


def sections(diag: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    cur = None
    for line in diag.splitlines():
        if line.startswith("== "):
            cur = line
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


# ------------------------------------------------------------------------------------------- (1) the heartbeat

def test_every_wake_pushes_one_status_file_to_mac_status_only(world):
    world.assign([])
    a, said = agent(world)
    assert a.wake() == AG.OK
    st = world.status()
    assert st["state"] == "idle" and st["host"] == HOST and st["wake_exit"] == AG.OK
    for k in ("time_utc", "reason", "run", "log", "memory", "lock", "agent_head"):
        assert k in st
    assert st["memory"]["free_gb"] == 8.0
    assert world.status_files() == [AG.STATUS_FILE]
    assert set(world.remote_refs()) == {"refs/heads/master", AG.STATUS_REF}       # nothing else on origin
    first = world.remote_refs()[AG.STATUS_REF]
    second = int(time.time())
    while int(time.time()) == second:      # git's clock counts whole seconds: two equal wakes in one second are one commit
        time.sleep(0.02)
    a2, _ = agent(world)
    assert a2.wake() == AG.OK
    # replaced, not stacked: one parentless commit, a new one each wake
    assert world.remote_refs()[AG.STATUS_REF] != first
    assert MW.git(world.origin, "rev-list", "--count", AG.STATUS_REF) == "1"
    assert json.loads((world.state / AG.STATUS_FILE).read_text(encoding="utf-8"))["state"] == "idle"


def test_the_status_is_force_pushed_on_mac_status_alone(world, monkeypatch):
    """Every push the agent makes in a wake that runs and publishes: the forced ones name only mac/status; the run's
    branch is never forced."""
    world.assign([world.entry()])
    a, said = agent(world)
    pushes = []
    real = a.git

    def spy(*args, **kw):
        if args and args[0] == "push":
            pushes.append(list(args))
        return real(*args, **kw)

    monkeypatch.setattr(a, "git", spy)
    assert a.wake() == AG.OK, said
    forced = [p for p in pushes if any(x.startswith("--force") or x.startswith("+") for x in p)]
    assert forced and all(p[-1].endswith(":" + AG.STATUS_REF) for p in forced)
    assert all(x.startswith(f"--force-with-lease={AG.STATUS_REF}:") for p in forced for x in p if x.startswith("--f"))
    runs = [p for p in pushes if p not in forced]
    assert runs == [["push", "--porcelain", "origin", "refs/heads/mac/t-run:refs/heads/mac/t-run"]]
    assert [d["state"] for d in a.pushed_status] == ["running", "idle"]
    assert world.status()["run"] == "t-run" and world.status()["log"]["tail"][-1] == "EXIT 0"


def test_the_status_push_refuses_another_remote(world):
    a, _ = agent(world)
    a.remote = "elsewhere"
    with pytest.raises(AG.AgentRefused):
        a.push_status({"state": "idle"})


def test_a_failed_status_push_never_stops_the_wake(world, monkeypatch):
    world.assign([world.entry()])
    a, said = agent(world)
    monkeypatch.setattr(a, "push_status", lambda doc: (_ for _ in ()).throw(RuntimeError("offline")))
    assert a.wake() == AG.OK and world.mac_refs_on_origin() == ["refs/heads/mac/t-run"] and a.pushed_status == []


@pytest.mark.parametrize("case,state", [("stop", "blocked"), ("memory", "blocked"), ("refused", "blocked"),
                                        ("failed", "failed")])
def test_the_status_names_the_wakes_state(world, monkeypatch, case, state):
    world.assign([world.entry(mode="fail" if case == "failed" else "ok",
                              **({"commit": "abc"} if case == "refused" else {}))])
    if case == "stop":
        world.state.mkdir(parents=True)
        (world.state / "STOP").write_text("")
    if case == "memory":
        monkeypatch.setattr(RL, "available_gb", lambda: 0.5)
    a, said = agent(world)
    a.wake()
    st = world.status()
    assert st["state"] == state, (st, said)
    if case == "failed":
        assert "t-run" in st["reason"] and st["failed_markers"] == ["t-run"]
        a2, _ = agent(world)
        assert a2.wake() == AG.BLOCKED and world.status()["state"] == "blocked"
        assert "unacknowledged" in world.status()["reason"]


def test_the_status_holds_no_personal_detail_and_no_long_number(world):
    home = str(Path.home())
    world.assign([])
    world.runs.mkdir(parents=True, exist_ok=True)
    log = world.runs / "t-run.log"
    log.write_text(f"running in {home}/stage2-extended-runs/t-run\nwritten by someone@example.com\n"
                   f"user {USER} at /Users/someone/x and C:\\Users\\someone\\y\nseed {LONG8} rows 1234 pid {LONG5}\n",
                   encoding="utf-8")
    a, _ = agent(world)
    a._run_name = "t-run"
    doc = a.write_status("idle", f"look at {home}/x")
    text = json.dumps(world.status())
    assert doc is not None and world.status()["log"]["tail"]
    for bad in (home, home.replace("\\", "/"), "someone@example.com", "someone", LONG8, LONG5):
        assert bad not in text, bad
    if len(USER) >= 3:
        assert USER not in text
    assert "rows 1234" in text and "<email>" in text and "<n>" in text and "/Users/<user>/x" in text


def test_scrub_unit():
    assert AG.scrub(f"seed {LONG8} and 3.14159 and 2026-12-01 and abc{LONG5}") == \
        f"seed <n> and 3.14159 and 2026-12-01 and abc{LONG5}"
    assert AG.scrub("x@y.org /home/bob/z") == "<email> /home/<user>/z"
    assert AG.scrub_obj({"a": ["/Users/bob/q"], "n": 7}) == {"a": ["/Users/<user>/q"], "n": 7}


# ------------------------------------------------------------------------------- (3) the run's memory, sampled

def test_tree_rss_sums_the_runs_tree_only():
    table = [(10, 1, 100), (11, 10, 200), (12, 11, 300), (13, 10, 400), (20, 1, 9999), (21, 20, 5), (1, 0, 7)]
    assert AG.tree_rss_kb(table, 10) == 1000
    assert AG.tree_rss_kb(table, 11) == 500
    assert AG.tree_rss_kb(table, 99) is None and AG.tree_rss_kb(None, 10) is None
    assert AG.tree_rss_kb([(5, 6, 1), (6, 5, 2)], 5) == 3                 # a cycle ends


def test_the_heartbeat_and_the_memory_during_a_run(world, monkeypatch):
    world.assign([world.entry()])
    low = {"on": False}
    monkeypatch.setattr(RL, "available_gb", lambda: 2.5 if low["on"] else 8.0)
    gb = 2**20

    def table():
        return [(4242, 1, 1 * gb), (4243, 4242, 2 * gb), (77, 1, 9 * gb)]

    holder = {}

    def slow(args):
        a = holder["a"]
        a._child_pid = 4242
        low["on"] = True
        time.sleep(0.8)
        low["on"] = False
        return 1, ["planted: the run's tail"]

    a, said = agent(world, run_clean=slow, table=table, sample_s=0.02, heartbeat_s=0.15)
    holder["a"] = a
    assert a.wake() == AG.FAILED
    running = [d for d in a.pushed_status if d["state"] == "running"]
    assert len(running) >= 2, [d["reason"] for d in a.pushed_status]       # the start, then the thread's beats
    beat = running[-1]
    assert beat["memory"]["run"]["peak_rss_gb"] == 3.0 and beat["memory"]["run_tree_rss_gb"] == 3.0
    rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
    assert rec["memory"]["peak_rss_gb"] == 3.0 and rec["memory"]["free_low_gb"] == 2.5
    assert rec["memory"]["samples"] >= 3
    assert world.status()["state"] == "failed" and world.status()["memory"]["run"]["peak_rss_gb"] == 3.0
    assert not [t for t in threading.enumerate() if t.name == "mac-agent-status"]   # the thread ended with the run


def test_a_done_marker_records_the_memory(world):
    world.assign([world.entry()])
    a, said = agent(world)
    assert a.wake() == AG.OK
    rec = json.loads((world.state / "t-run.done").read_text(encoding="utf-8"))
    assert rec["memory"]["free_low_gb"] == 8.0 and rec["memory"]["samples"] >= 2


# ------------------------------------------------------------------------- (2) its own dead run, diagnosed

def test_pid_alive():
    assert AG.pid_alive(os.getpid()) and not AG.pid_alive(dead_pid())
    assert not AG.pid_alive(None) and not AG.pid_alive(0) and not AG.pid_alive(True)


def test_its_own_dead_run_is_diagnosed_marked_released_and_reported(world):
    """The incident, replayed: the lock held by this host's agent, the pid dead, the log unchanged twenty minutes."""
    world.assign([world.entry(), world.entry(name="t-next")])
    held_lock(world, pid=dead_pid())
    tools = FakeTools()
    a, said = agent(world, sh=tools, report_dirs=(reports(world), world.tmp / "absent"))
    assert a.wake() == AG.FAILED
    assert not a.run_clean.calls                                        # nothing run, nothing re-run
    assert not RL.LOCK.exists()                                         # released, in this case only
    rel = [json.loads(x) for x in (world.state / "lock-releases.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rel) == 1 and rel[0]["job"] == "t-run" and "died without EXIT" in rel[0]["reason"]
    rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
    assert rec["reason"].startswith("died without EXIT") and rec["diagnosis"] and rec["commit"] == world.commit
    diag = (world.state / "t-run.diag.txt").read_text(encoding="utf-8")
    assert diag == rec["diagnosis"]
    sec = sections(diag)
    assert [t[0] for t in tools.calls] == ["log", "pmset", "last", "sysctl", "memory_pressure"]
    heads = list(sec)
    for want in ("== the log t-run.log", "== log show", "== the newest DiagnosticReports", "== pmset -g log",
                 "== last -10", "== sysctl hw.memsize", "== memory_pressure"):
        assert any(h.startswith(want) for h in heads), (want, heads)
    for h, lines in sec.items():
        if h != "== the lock":
            assert len(lines) <= AG.DIAG_LINES + 2, (h, len(lines))
    log_sec = next(v for h, v in sec.items() if h.startswith("== the log"))
    assert len(log_sec) == AG.STATUS_TAIL
    assert "killing_specific_process" in diag                           # the last of the log show lines kept
    assert "not available: memory_pressure" in diag                     # a missing tool noted, not fatal
    assert "JetsamEvent-2026-12-01-010203.ips" in diag and "absent: not read" in diag
    pm = next(v for h, v in sec.items() if h.startswith("== pmset"))
    assert pm and all("Sleep" in x for x in pm)                          # sleep and wake lines only
    assert "17179869184" not in diag and "(= 16.0 GB)" in diag
    if len(USER) >= 3:
        assert USER not in diag
    st = world.status()
    # Q-265 m-2: the pushed status carries the diagnosis through the text guard (here a jetsam file's time-of-day
    # stamp sits in the level band, so it is masked); the local record keeps it whole
    assert st["state"] == "failed" and st["run"] == "t-run" and st["diagnostics"] == AG.MC.mask_text(diag)[0]
    assert "died without EXIT" in st["reason"]
    # never re-run until the lead acknowledges it; then the queue moves on, without it
    a2, _ = agent(world)
    assert a2.wake() == AG.BLOCKED and not a2.run_clean.calls and world.status()["state"] == "blocked"
    world.assign([world.entry(), world.entry(name="t-next")], acks=("t-run",))
    a3, said3 = agent(world)
    assert a3.wake() == AG.OK, said3
    assert [c[1] for c in a3.run_clean.calls] == ["t-next"]


def test_a_dead_run_without_a_recorded_pid_is_diagnosed(world):
    world.assign([world.entry()])
    held_lock(world, pid=None, log=False)
    a, said = agent(world)
    assert a.wake() == AG.FAILED and not RL.LOCK.exists()
    assert "pid is not recorded" in json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]


@pytest.mark.parametrize("case", ["another host", "another holder", "a live pid", "a growing log"])
def test_a_lock_that_is_not_its_own_dead_run_is_never_touched(world, case):
    world.assign([world.entry()])
    kw = {"another host": dict(holder="mac_agent (another-mac)", pid=dead_pid()),
          "another holder": dict(holder="run_clean (stage-2-extended)", pid=dead_pid()),
          "a live pid": dict(pid=os.getpid()),
          "a growing log": dict(pid=dead_pid(), log_age_s=5.0)}[case]
    held_lock(world, **kw)
    before = RL.LOCK.read_bytes()
    a, said = agent(world, sh=FakeTools())
    assert a.wake() == AG.HELD and not a.run_clean.calls
    assert RL.LOCK.read_bytes() == before                                # not released, not rewritten
    assert not (world.state / "t-run.failed").exists() and not (world.state / "t-run.diag.txt").exists()
    assert not (world.state / "lock-releases.jsonl").exists() and not a.sh.calls
    st = world.status()
    assert st["state"] == ("running" if case in ("a live pid", "a growing log") else "blocked")
    assert st["lock"]["job"] == "t-run"


def test_a_young_lock_without_a_pid_is_not_touched(world):
    world.assign([world.entry()])
    lock = held_lock(world, pid=None, log=False)
    lock["start"] = _iso(datetime.now(timezone.utc) - timedelta(minutes=2))
    RL.LOCK.write_text(json.dumps(lock), encoding="utf-8")
    a, _ = agent(world)
    assert a.wake() == AG.HELD and RL.LOCK.exists() and not (world.state / "t-run.failed").exists()


# ------------------------------------------------------------------------------ (4) the run outlives the agent

def test_the_agent_waits_on_its_run(tmp_path):
    """`AbandonProcessGroup` is set because the agent waits on its child: `_run_clean_child` returns only when the
    child has ended (a stand-in run_clean that sleeps, then writes a file)."""
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    done = tmp_path / "child-done"
    (repo / "scripts" / "run_clean.py").write_text(
        "import sys, time\nfrom pathlib import Path\ntime.sleep(1.0)\nprint('child out', flush=True)\n"
        f"Path({str(done)!r}).write_text('x')\nsys.exit(3)\n", encoding="utf-8")
    a = AG.Agent(repo=repo, runs=tmp_path / "runs", state=tmp_path / "state", say=lambda s: None)
    rc, tail = a._run_clean_child([])
    assert rc == 3 and done.is_file() and tail == ["child out"] and not AG.pid_alive(a._child_pid)


def test_a_run_that_outlived_its_agent_is_a_failure_named_so(world):
    world.assign([world.entry()])
    world.runs.mkdir(parents=True)
    (world.runs / "t-run.log").write_text("host: a-mac (darwin)\nEXIT 0\n", encoding="utf-8")
    a, _ = agent(world)
    assert a.wake() == AG.FAILED and not a.run_clean.calls
    assert "outlived the agent" in json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]


# ------------------------------------------------------------------------------------------ (5) the self-update

def _code_change(world, name="scripts/new_tool.py") -> str:
    (world.lead / name).write_text("X = 1\n", encoding="utf-8")
    MW.git(world.lead, "add", "-A")
    MW.git(world.lead, "commit", "-q", "-m", "code")
    MW.git(world.lead, "push", "-q", "origin", "master")
    return MW.git(world.lead, "rev-parse", "HEAD")


def test_the_self_update_pulls_and_waits_a_wake_when_the_code_changed(world):
    world.assign([world.entry()])
    new = _code_change(world)
    a, said = agent(world)
    assert a.wake() == AG.OK and not a.run_clean.calls
    assert MW.git(world.mac, "rev-parse", "HEAD") == new
    assert world.status()["state"] == "idle" and "next wake" in world.status()["reason"]
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK and [c[1] for c in a2.run_clean.calls] == ["t-run"]


def test_the_self_update_goes_on_when_only_the_assignments_changed(world):
    world.assign([world.entry()])
    a, said = agent(world)
    assert a.wake() == AG.OK and [c[1] for c in a.run_clean.calls] == ["t-run"]
    assert MW.git(world.mac, "rev-parse", "HEAD") == MW.git(world.lead, "rev-parse", "HEAD")


@pytest.mark.parametrize("case", ["dirty", "branch", "diverged"])
def test_the_self_update_refuses(world, case):
    world.assign([world.entry()])
    before = MW.git(world.mac, "rev-parse", "HEAD")
    if case == "dirty":
        (world.mac / "scripts" / "fake_run.py").write_text("# changed\n", encoding="utf-8")
    elif case == "branch":
        MW.git(world.mac, "checkout", "-q", "-b", "elsewhere")
    else:
        (world.mac / "local.txt").write_text("x\n", encoding="utf-8")
        MW.git(world.mac, "add", "-A")
        MW.git(world.mac, "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-q", "-m", "local")
        before = MW.git(world.mac, "rev-parse", "HEAD")
    a, said = agent(world)
    assert a.wake() == AG.BAD and not a.run_clean.calls and world.mac_refs_on_origin() == []
    assert MW.git(world.mac, "rev-parse", "HEAD") == before
    st = world.status()
    assert st["state"] == "blocked" and "REFUSED self-update" in st["reason"]


def test_the_self_update_never_runs_during_a_run(world):
    world.assign([world.entry()])
    _code_change(world)
    before = MW.git(world.mac, "rev-parse", "HEAD")
    held_lock(world, pid=os.getpid())
    a, said = agent(world)
    assert a.wake() == AG.HELD and MW.git(world.mac, "rev-parse", "HEAD") == before
    assert world.status()["state"] == "running"


def test_a_run_named_status_is_refused():
    assert "reserved" in problems(name="status")


# ------------------------------------------------------------------- (l) a guard refusal re-checked (Q-243)

def _recheck_doc(runs, acks=(), recheck=()):
    return json.dumps({"version": 1, "about": "x", "runs": list(runs), "failures_acknowledged": list(acks),
                       "guard_recheck": list(recheck)})


def test_the_schema_reads_guard_recheck():
    other = dict(GOOD, name="h4b-naive-p2")
    book = MA.parse(_recheck_doc([GOOD, other], acks=("h4b-naive-p1",), recheck=("h4b-naive-p1",)))
    assert book.guard_recheck == ("h4b-naive-p1",)
    assert MA.parse(doc(GOOD)).guard_recheck == ()


@pytest.mark.parametrize("acks,recheck,match", [
    ((), ("h4b-naive-p1",), "not in failures_acknowledged"),          # the lead acknowledges before a recheck
    (("h4b-naive-p9",), ("h4b-naive-p9",), "not a run of the file"),
    (("h4b-naive-p1",), ("h4b-naive-p1", "h4b-naive-p1"), "twice"),
    (("h4b-naive-p1",), ("H4B P1",), "list of run names"),
])
def test_the_schema_refuses_a_recheck_not_acknowledged_or_not_a_run(acks, recheck, match):
    with pytest.raises(MA.AssignmentError) as ei:
        MA.parse(_recheck_doc([GOOD], acks=acks, recheck=recheck))
    assert any(match in p for p in ei.value.problems)
    with pytest.raises(MA.AssignmentError):
        MA.parse(json.dumps({"version": 1, "runs": [GOOD], "failures_acknowledged": [], "guard_recheck": "x"}))


def _guard_refused(world) -> None:
    """The run computes (exit 0) and the guard refuses its files: the failure (e), with the files' sha256 recorded."""
    world.assign([world.entry(mode="price")])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and a.trace == ["guard"] and world.mac_refs_on_origin() == []
    rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
    assert rec["reason"].startswith(AG.GUARD_REFUSED)
    assert set(rec["files"]) == {"results/t_units.csv", "results/t_units.csv.manifest.json", "results/t_trades.csv",
                                 "results/t_trades.csv.manifest.json"}


def _fix_guard_on_master(world) -> None:
    """A stand-in for the guard fixed on master: the allow-list classing the fake run's columns, committed."""
    (world.lead / "tests" / "price_level_allowlist.csv").write_text(ALLOW_ALL, encoding="utf-8")
    MW.git(world.lead, "add", "-A")
    MW.git(world.lead, "commit", "-q", "-m", "the guard fixed")
    MW.git(world.lead, "push", "-q", "origin", "master")


def test_a_guard_refusal_is_rechecked_and_pushed_without_recomputing(world):
    _guard_refused(world)
    failed_before = (world.state / "t-run.failed").read_bytes()
    computed = {p: (world.runs / "t-run" / p).read_bytes() for p in ("results/t_units.csv", "results/t_trades.csv")}
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.run_clean.calls == []                                    # nothing recomputed, no run command
    assert a.trace == ["recheck", "guard", "push"]
    assert world.mac_refs_on_origin() == ["refs/heads/mac/t-run"]
    for p, body in computed.items():                                  # the computed files, byte for byte
        assert gzip.decompress(subprocess.run(["git", "show", f"refs/heads/mac/t-run:{p}.gz"], cwd=world.origin,
                                              capture_output=True).stdout) == body
    record = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-run:run.json"))
    assert record["guard_recheck"]["files_matched_marker"] is True
    assert json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["outcome"] == "pushed"
    r = world.status()["rechecks"]["t-run"]                           # Q-262: the outcome in the status
    assert r["outcome"] == "passed" and r["detail"] == "pushed" and "reason" not in r
    assert (world.state / "t-run.failed").read_bytes() == failed_before   # the first refusal stays on record
    assert "guard_recheck" in json.loads((world.state / "t-run.done").read_text(encoding="utf-8"))
    dest = collect(world)                                             # the lead's collect accepts it as any run
    assert (dest / "t_units.csv").read_bytes() == computed["results/t_units.csv"]
    a2, _ = agent(world)
    assert a2.wake() == AG.OK and "recheck" not in a2.trace           # done: never again


def test_no_recheck_without_the_leads_entry(world):
    _guard_refused(world)
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",))        # acknowledged, not listed
    a, said = agent(world)
    assert a.wake() == AG.OK and a.trace == [] and a.run_clean.calls == []
    assert world.mac_refs_on_origin() == [] and not (world.state / "t-run.recheck").exists()


def test_a_recheck_refused_again_is_tried_once_per_master(world):
    """The guard runs again on the recheck (the mutant that skips it pushes here); refused, nothing is pushed and it
    is not tried again until origin/master moves."""
    _guard_refused(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))   # the guard not fixed
    a, said = agent(world)
    assert a.wake() == AG.FAILED and a.trace == ["recheck", "guard"] and world.mac_refs_on_origin() == []
    rec = json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))
    assert rec["outcome"] == "refused" and "refused the run's files again" in rec["reason"]
    assert any(s.startswith("mac_agent: RECHECK REFUSED: t-run") for s in said)
    a2, _ = agent(world)
    assert a2.wake() == AG.OK and "recheck" not in a2.trace and a2.run_clean.calls == []
    _fix_guard_on_master(world)
    a3, said3 = agent(world)
    assert a3.wake() == AG.OK, said3
    assert a3.trace == ["recheck", "guard", "push"] and world.mac_refs_on_origin() == ["refs/heads/mac/t-run"]


def test_a_recheck_never_touches_a_failure_that_was_not_the_guards(world):
    world.assign([world.entry(mode="fail")])
    a0, _ = agent(world)
    assert a0.wake() == AG.FAILED
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="fail")], acks=("t-run",), recheck=("t-run",))
    a, said = agent(world)
    assert a.wake() == AG.FAILED and a.trace == ["recheck"] and a.run_clean.calls == []
    assert "not the price-level guard's refusal" in json.loads(
        (world.state / "t-run.recheck").read_text(encoding="utf-8"))["reason"]
    assert world.mac_refs_on_origin() == []


def _reforge(world, rel: str, body: bytes) -> None:
    """Change a computed CSV and make its manifest agree (so only the failure marker's sha256 can tell)."""
    p = world.runs / "t-run" / rel
    p.write_bytes(body)
    mp = Path(str(p) + MA.MANIFEST_SUFFIX)
    m = json.loads(mp.read_text(encoding="utf-8"))
    m["sha256"] = sha256(body)
    mp.write_text(json.dumps(m, indent=2, sort_keys=True) + "\n", encoding="utf-8")


@pytest.mark.parametrize("defect,match", [
    ("changed", "differ from those the guard refused"),
    ("gone", "checkout or log is gone"),
    ("no_exit", "does not end 'EXIT 0'"),
    ("log_changed", "log differs from the one beside"),
    ("badsha", "the run's files are not the assignment's"),
    ("commit", "not the assignment's"),
])
def test_a_recheck_refuses_files_that_are_not_the_computed_ones(world, defect, match):
    _guard_refused(world)
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    if defect == "changed":
        _reforge(world, "results/t_units.csv", b"unit,value\n0,1\n")
    elif defect == "gone":
        (world.runs / "t-run.log").unlink()
    elif defect == "no_exit":
        log = world.runs / "t-run.log"
        log.write_text(log.read_text(encoding="utf-8") + "appended\n", encoding="utf-8")
    elif defect == "log_changed":                                     # still ending EXIT 0
        log = world.runs / "t-run.log"
        lines = log.read_text(encoding="utf-8").splitlines(True)
        log.write_text("".join(lines[:-1]) + "an inserted line\n" + lines[-1], encoding="utf-8")
    elif defect == "badsha":
        (world.runs / "t-run" / "results" / "t_trades.csv").write_bytes(b"unit,value\n")
    else:
        rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
        rec["commit"] = "0" * 40
        (world.state / "t-run.failed").write_text(json.dumps(rec), encoding="utf-8")
    a, said = agent(world)
    assert a.wake() == AG.FAILED and "push" not in a.trace and a.run_clean.calls == []
    assert world.mac_refs_on_origin() == []
    assert match in json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["reason"]


def _legacy_marker(world) -> None:
    """The failure marker as one written before Q-243 (h4-b-coin-p6's): no files' or log's sha256."""
    mp = world.state / "t-run.failed"
    rec = json.loads(mp.read_text(encoding="utf-8"))
    rec.pop("files")
    rec.pop("log_sha256")
    mp.write_text(json.dumps(rec), encoding="utf-8")


def test_a_legacy_marker_refuses_files_forged_after_the_run(world):
    """The red team's m-1 probe: a marker without sha256, a CSV and its manifest rewritten together after the run --
    `file_problems` agrees, and only their modification times, later than the log's `EXIT 0`, tell. Refused."""
    _guard_refused(world)
    _legacy_marker(world)
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    _reforge(world, "results/t_units.csv", b"unit,value\n0,1\n1,2\n2,3\n")
    a, said = agent(world)
    assert a.wake() == AG.FAILED and "push" not in a.trace and a.run_clean.calls == []
    assert world.mac_refs_on_origin() == []
    why = json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["reason"]
    assert "modified after its log's last line" in why and "results/t_units.csv" in why


def test_a_legacy_marker_refuses_a_log_pushed_past_the_refusal(world):
    """f-2 of the fix check (its probe `test_legacy_marker2.py`): the files reforged and the log's modification time
    pushed forward past them -- the files are no newer than the log, but the log is newer than the failure marker's
    `when`. Refused."""
    _guard_refused(world)
    _legacy_marker(world)
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    _reforge(world, "results/t_units.csv", b"unit,value\n0,1\n1,2\n2,3\n")
    log = world.runs / "t-run.log"
    later = time.time() + 5
    os.utime(log, (later, later))
    a, said = agent(world)
    assert a.wake() == AG.FAILED and "push" not in a.trace and a.run_clean.calls == []
    assert world.mac_refs_on_origin() == []
    why = json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["reason"]
    assert "log was modified after the failure was marked" in why


def test_a_legacy_marker_with_the_computed_files_is_pushed_dated_by_its_log(world):
    """The positive control of m-1, with m-5: untouched files pass; `run.json` dates the computation by the log's
    `EXIT 0` write time and the recheck separately."""
    _guard_refused(world)
    _legacy_marker(world)
    log = world.runs / "t-run.log"
    then = int(time.time()) - 7200                            # the run's files and log, dated two and one hours ago
    for p in (world.runs / "t-run").rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            os.utime(p, (then, then))
    os.utime(log, (then + 3600, then + 3600))
    ended = datetime.fromtimestamp(then + 3600, timezone.utc).isoformat()
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.trace == ["recheck", "guard", "push"]
    record = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-run:run.json"))
    assert record["finished"] == ended
    rc = record["guard_recheck"]
    assert rc["files_matched_marker"] is False and rc["files_not_newer_than_log"] is True
    assert "rechecked" in rc and "EXIT 0" in rc["finished_is"]


def test_a_recheck_waits_for_masters_guard_code(world):
    """m-2: with this tree's guard code behind origin/master's (no self-update this wake: here `update=False`, as on
    a wake the lock is held), the recheck is not made and its try is not spent; after the self-update it runs."""
    _guard_refused(world)
    (world.lead / "extended").mkdir(exist_ok=True)
    (world.lead / "extended" / "price_levels.py").write_text("# master's guard code\n", encoding="utf-8")
    _fix_guard_on_master(world)                               # commits and pushes both
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    a, said = agent(world, update=False)
    assert a.wake() == AG.OK and "recheck" not in a.trace and a.run_clean.calls == []
    assert any(s.startswith("mac_agent: RECHECK WAITS: t-run") and "extended/price_levels.py" in s for s in said)
    assert not (world.state / "t-run.recheck").exists() and world.mac_refs_on_origin() == []
    assert world.status()["rechecks"] == {"t-run": {"at": None, "outcome": "waiting", "detail": None, "when": None}}
    a1, said1 = agent(world)                                  # the self-update: new code, nothing else this wake
    assert a1.wake() == AG.OK and "recheck" not in a1.trace
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK, said2
    assert a2.trace == ["recheck", "guard", "push"] and world.mac_refs_on_origin() == ["refs/heads/mac/t-run"]


def test_a_local_edit_of_the_guard_code_holds_the_recheck(world):
    """m-2, the working copy: a tracked guard file edited in the agent's tree (not committed) differs from master's."""
    (world.lead / "extended").mkdir(exist_ok=True)
    (world.lead / "extended" / "price_levels.py").write_text("# master's guard code\n", encoding="utf-8")
    MW.git(world.lead, "add", "-A")
    MW.git(world.lead, "commit", "-q", "-m", "guard code")
    MW.git(world.lead, "push", "-q", "origin", "master")
    MW.git(world.mac, "pull", "-q", "--ff-only", "origin", "master")
    _guard_refused(world)
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    MW.git(world.mac, "pull", "-q", "--ff-only", "origin", "master")
    (world.mac / "extended" / "price_levels.py").write_text("# a local edit\n", encoding="utf-8")
    a, said = agent(world, update=False)
    assert a.wake() == AG.OK and "recheck" not in a.trace
    assert not (world.state / "t-run.recheck").exists() and world.mac_refs_on_origin() == []


def _cells(world, run: str = "t-run") -> list[str]:
    """Every value cell of the run's computed CSVs with a decimal point (the price-like ones), and the prices the
    pair 100*G/R hides in them."""
    out: list[str] = []
    for p in ("results/t_units.csv", "results/t_trades.csv"):
        for line in (world.runs / run / p).read_text(encoding="utf-8").splitlines()[1:]:
            out += [c for c in line.split(",") if "." in c]
    return out + [str(round(float(c) * 100, 2)) for c in out]


def test_a_refused_recheck_shows_in_status_with_its_finding_names_and_no_cell(world):
    """Q-262: a recheck refused by the guard (an unlisted pair) is in `status.json` -- the origin/master commit it was
    made at, the outcome, the guard's REFUSED lines (file and finding names) -- on that wake and on every later one;
    no cell value of the run's files is ever in the status."""
    world.assign([world.entry(mode="pair")])
    a0, _ = agent(world)
    assert a0.wake() == AG.FAILED
    world.assign([world.entry(mode="pair")], acks=("t-run",), recheck=("t-run",))
    at1 = MW.git(world.lead, "rev-parse", "HEAD")
    a, said = agent(world)
    assert a.wake() == AG.FAILED and a.trace == ["recheck", "guard"], said
    st = world.status()
    r = st["rechecks"]["t-run"]
    assert r["at"] == at1 and r["outcome"] == "refused" and r["detail"] == "refused"
    assert r["reason"] == AG.GUARD_REFUSED.rstrip(": ")
    assert "results/t_units.csv: pair 100*G/R (share 1.00)" in " ".join(r["findings"])
    assert all(f.startswith("REFUSED ") and len(f) <= AG.RECHECK_TEXT for f in r["findings"])
    assert len(r["findings"]) <= AG.RECHECK_FINDINGS and r["findings_more"] == 0 and r["other_guard_problems"] == 0
    cells = _cells(world)
    leak = lambda text: [c for c in cells if c in text]                       # noqa: E731
    csv_text = (world.runs / "t-run" / "results/t_units.csv").read_text(encoding="utf-8")
    assert len(cells) == 40 and len(leak(csv_text)) == 20                    # the check can fail: it finds the cells
    assert leak(json.dumps(st)) == []
    assert leak((world.state / "status.json").read_text(encoding="utf-8")) == []
    a2, _ = agent(world)                                                      # not tried again at this master
    assert a2.wake() == AG.OK and "recheck" not in a2.trace
    assert world.status()["rechecks"]["t-run"] == r                           # the refusal still in the status


def test_rechecks_lists_only_the_leads_entries_and_a_non_guard_refusal_by_its_reason(world):
    """No `guard_recheck`: `rechecks` is empty. A refusal other than the guard's gives its reason (capped; a number
    with a decimal point masked), no findings."""
    world.assign([world.entry(mode="fail")])
    a0, _ = agent(world)
    assert a0.wake() == AG.FAILED and world.status()["rechecks"] == {}
    world.assign([world.entry(mode="fail")], acks=("t-run",), recheck=("t-run",))
    a, _ = agent(world)
    assert a.wake() == AG.FAILED
    r = world.status()["rechecks"]["t-run"]
    assert r["outcome"] == "refused" and "not the price-level guard's refusal" in r["reason"]
    assert "findings" not in r and len(r["reason"]) <= AG.RECHECK_TEXT
    a.recheck_note(a.assignments().by_name("t-run"), "x", "refused",
                   "its last line: 'close 15000.25' " + "y" * 400)
    r2 = a.recheck_status()["t-run"]
    assert "15000.25" not in r2["reason"] and "<x>" in r2["reason"] and len(r2["reason"]) == AG.RECHECK_TEXT


def test_the_guard_reads_origin_masters_pair_list(world, monkeypatch):
    """The reviewed pair list the guard applies is origin/master's (a local copy is not read); none on master: an
    empty list, every pair of a declared schema refused."""
    from extended import price_levels as PL
    seen = []
    real = PL.check_tree

    def spy(*args, **kw):
        seen.append(kw.get("pairs"))
        return real(*args, **kw)

    monkeypatch.setattr(PL, "check_tree", spy)
    world.assign([world.entry()])
    (world.mac / "tests" / "price_level_pairs.csv").write_text(
        "schema,kind,pair,reason\nH4-B,units,100*obs/paid_by_21,a local entry\n", encoding="utf-8")
    a, said = agent(world, update=False)
    assert a.wake() == AG.OK, said
    assert seen == [{}]
    (world.mac / "tests" / "price_level_pairs.csv").unlink()
    (world.lead / "tests" / "price_level_pairs.csv").write_text(
        "schema,kind,pair,reason\nH4-B,trades,100*G/R,master's entry\n", encoding="utf-8")
    MW.git(world.lead, "add", "-A")
    MW.git(world.lead, "commit", "-q", "-m", "the pair list")
    MW.git(world.lead, "push", "-q", "origin", "master")
    world.assign([world.entry(), world.entry(name="t-run2")])
    seen.clear()
    a2, said2 = agent(world)                                  # the self-update brings the list (no code changed)
    assert a2.wake() == AG.OK, said2
    assert seen == [{("H4-B", "trades"): {"100*G/R": "master's entry"}}]


# ================================================================ Q-258: large files compressed; Q-250: kept awake
#
# GitHub refuses any file over 100 MB (GH001); the Mac's push of coin p6 was declined. The fake origin refuses a blob
# over a size set by the test (`MW.World.limit_push`, a pre-receive hook), as GitHub does.

OUTS = ("results/t_units.csv", "results/t_trades.csv")
REF = "refs/heads/mac/t-run"


def _offline(a, monkeypatch):
    """The agent's pushes of `mac/<run>` fail (the network), its status pushes too."""
    real = a.git

    def git(*args, **kw):
        if args and args[0] == "push":
            raise RuntimeError("git push: offline")
        return real(*args, **kw)

    monkeypatch.setattr(a, "git", git)


def _unpushed(world, monkeypatch) -> str:
    """A run computed and committed on a local `mac/t-run` whose push failed: (the local commit)."""
    a, said = agent(world)
    _offline(a, monkeypatch)
    assert a.wake() == AG.BAD, said
    monkeypatch.undo()
    _patch(world, monkeypatch.setattr)                                 # the world's own patches, undone above
    assert world.mac_refs_on_origin() == []
    return MW.git(world.mac, "rev-parse", REF)


def test_the_gzip_form_is_deterministic_and_reads_back(tmp_path):
    src = tmp_path / "a.csv"
    src.write_bytes(b"unit,value\n" + b"".join(b"%d,%d\n" % (i, i % 7) for i in range(3000)))
    one, two = MT.gzip_file(src, tmp_path / "1.gz"), MT.gzip_file(src, tmp_path / "2.gz")
    data = (tmp_path / "1.gz").read_bytes()
    assert data == (tmp_path / "2.gz").read_bytes() and one["gz_sha256"] == two["gz_sha256"] == sha256(data)
    assert data[:3] == b"\x1f\x8b\x08" and data[3] == 0 and data[4:8] == b"\0\0\0\0"   # no name, mtime 0
    assert one["raw_sha256"] == sha256(src.read_bytes()) and one["raw_bytes"] == src.stat().st_size
    assert one["gz_bytes"] == len(data) < one["raw_bytes"]
    assert MT.gunzip_file(tmp_path / "1.gz", tmp_path / "back.csv") == (one["raw_sha256"], one["raw_bytes"])
    (tmp_path / "bad.gz").write_bytes(data[:-9])                        # truncated: not a whole gzip file
    with pytest.raises(MT.TransportError):
        MT.gunzip_file(tmp_path / "bad.gz", tmp_path / "x.csv")
    assert MT.GZ_LIMIT_BYTES < 100 * 2**20 and MT.GZ_LIMIT_BYTES < 100 * 10**6


def test_outputs_are_pushed_compressed_with_both_sha256_recorded(world):
    world.assign([world.entry()])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    files = world.branch_files(REF)
    rec = json.loads(files["run.json"])
    assert rec["gzip"]["level"] == MT.GZ_LEVEL and rec["gzip"]["mtime"] == 0 and rec["gzip"]["name"] is None
    assert set(rec["compressed"]) == set(OUTS)
    for o in OUTS:
        raw = (world.runs / "t-run" / o).read_bytes()
        gz = files[o + ".gz"]
        assert gzip.decompress(gz) == raw and o not in files
        info = rec["compressed"][o]
        assert info["raw_sha256"] == sha256(raw) == rec["files"][o] and info["gz_sha256"] == sha256(gz)
        assert info["raw_bytes"] == len(raw) and info["gz_bytes"] == len(gz) and info["path"] == o + ".gz"
        m = json.loads(files[o + MA.MANIFEST_SUFFIX])
        assert m["sha256"] == sha256(raw)                                # the manifest unchanged: the raw CSV's
        assert files[o + MA.MANIFEST_SUFFIX] == (world.runs / "t-run" / (o + MA.MANIFEST_SUFFIX)).read_bytes()


def test_the_guard_scans_the_raw_csvs_not_the_gz(world, monkeypatch):
    from extended import price_levels as PL
    seen = []
    real = PL.check_tree

    def spy(*args, **kw):
        rep = real(*args, **kw)
        seen.append(sorted(rep.files))
        return rep

    monkeypatch.setattr(PL, "check_tree", spy)
    world.assign([world.entry()])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert seen == [sorted(OUTS)]


def test_an_output_over_the_push_limit_is_compressed_and_pushed(world, monkeypatch):
    world.assign([world.entry(mode="big")])
    limit = 20000
    world.limit_push(limit)
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert world.mac_refs_on_origin() == [REF] and a.trace == ["guard", "push"]
    rec = json.loads(world.branch_files(REF)["run.json"])
    for o in OUTS:
        assert rec["compressed"][o]["raw_bytes"] > limit > rec["compressed"][o]["gz_bytes"]
    # the positive control: the plain form is declined by the same origin, as GitHub declined coin p6
    plain = world.to_plain(REF, repo=world.mac)
    assert len(plain["results/t_units.csv"]) > limit
    out = subprocess.run(["git", "push", "origin", f"{REF}:refs/heads/mac/t-plain"], cwd=world.mac,
                         capture_output=True, text=True)
    assert out.returncode != 0 and "GH001" in out.stderr


def test_a_compressed_output_over_the_limit_is_refused_and_never_pushed(world):
    world.assign([world.entry(mode="big"), world.entry(name="t-next")])
    a, said = agent(world, gz_limit=1000)
    assert a.wake() == AG.FAILED
    assert world.mac_refs_on_origin() == [] and a.trace == ["guard"] and not a.local(_run(world, "t-run"))
    rec = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))
    assert AG.TOO_LARGE in rec["reason"] and "over the limit of 1000 bytes" in rec["reason"]
    assert "results/t_units.csv.gz" in rec["reason"] and set(rec["files"]) == MA.expected_files(_run(world, "t-run"))
    a2, _ = agent(world, gz_limit=1000)
    assert a2.wake() == AG.BLOCKED                                      # a failure: the lead decides


def test_a_compressed_output_that_does_not_read_back_is_refused(world, monkeypatch):
    world.assign([world.entry()])
    monkeypatch.setattr(AG.MT, "gunzip_file", lambda src, dst: ("0" * 64, 0))
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == [] and "push" not in a.trace
    assert "does not read back" in json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]


def _run(world, name="t-run") -> MA.Run:
    return MA.parse(MW.git(world.lead, "show", "HEAD:" + MA.CONFIG_REL)).by_name(name)


def test_a_declined_plain_branch_is_rebuilt_compressed_and_pushed(world, monkeypatch):
    """The stuck state of a run (an agent before Q-258 made the plain branch; GitHub declined it): the next wake
    rebuilds it from its own blobs, compressed, the guard first, and pushes it."""
    world.assign([world.entry(mode="big")])
    world.limit_push(20000)
    _unpushed(world, monkeypatch)
    plain = world.to_plain(REF, repo=world.mac)                        # the old agent's branch
    old = MW.git(world.mac, "rev-parse", REF)
    declined = subprocess.run(["git", "push", "origin", f"{REF}:{REF}"], cwd=world.mac, capture_output=True, text=True)
    assert declined.returncode != 0 and "GH001" in declined.stderr     # as GitHub declined it
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.trace == ["rebuild", "guard", "push"] and not a.run_clean.calls
    assert world.mac_refs_on_origin() == [REF]
    files = world.branch_files(REF)
    rec = json.loads(files["run.json"])
    assert rec["rebuilt"]["from_commit"] == old
    for o in OUTS:
        assert gzip.decompress(files[o + ".gz"]) == plain[o] and rec["compressed"][o]["raw_sha256"] == sha256(plain[o])
    assert json.loads((world.state / "t-run.done").read_text(encoding="utf-8"))["commit"] == world.remote_refs()[REF]
    tmp = world.state / "tmp"                                          # the wake's large copies are removed
    assert not list(tmp.glob("*.gz")) and not list(tmp.glob("*.unpushed"))
    dest = collect(world)
    assert (dest / "t_units.csv").read_bytes() == plain["results/t_units.csv"]


def test_the_stuck_recheck_is_rebuilt_and_pushed(world, monkeypatch):
    """The Mac's state of 2026-12-03: a guard refusal re-checked, its push declined for size, the branch left local in
    the plain form, the recheck marker saying the push failed, origin/master moved on. The next wake rebuilds it and
    pushes; the first refusal's marker stays as it was."""
    world.assign([world.entry(mode="big")])
    a0, _ = agent(world)
    monkeypatch.setattr(a0, "guard", lambda run, idx: (a0.trace.append("guard"), ["REFUSED planted"])[1])
    assert a0.wake() == AG.FAILED
    monkeypatch.undo()
    _patch(world, monkeypatch.setattr)
    failed_before = (world.state / "t-run.failed").read_bytes()
    world.assign([world.entry(mode="big")], acks=("t-run",), recheck=("t-run",))
    world.limit_push(20000)
    a1, said1 = agent(world)
    _offline(a1, monkeypatch)
    assert a1.wake() == AG.BAD, said1                                  # the recheck passed; its push failed
    monkeypatch.undo()
    _patch(world, monkeypatch.setattr)
    assert json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["outcome"] == "push failed"
    world.to_plain(REF, repo=world.mac)
    old = MW.git(world.mac, "rev-parse", REF)
    _code_change(world, "docs_note.txt")                               # origin/master moves (no agent code)
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert a.trace == ["rebuild", "guard", "push"] and not a.run_clean.calls
    assert world.mac_refs_on_origin() == [REF]
    assert json.loads(world.branch_files(REF)["run.json"])["rebuilt"]["from_commit"] == old
    assert json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["outcome"] == "pushed"
    assert (world.state / "t-run.failed").read_bytes() == failed_before
    a2, _ = agent(world)
    assert a2.wake() == AG.OK and a2.trace == []


def test_a_branch_on_origin_is_never_rebuilt_or_altered(world, monkeypatch):
    world.assign([world.entry(mode="big")])
    a0, _ = agent(world)
    assert a0.wake() == AG.OK
    on_origin = world.remote_refs()[REF]
    world.to_plain(REF, repo=world.mac)                                # a local plain copy, as a stale one would be
    local = MW.git(world.mac, "rev-parse", REF)
    (world.state / "t-run.done").unlink()
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    assert "rebuild" not in a.trace and "push" not in a.trace
    assert world.remote_refs()[REF] == on_origin and MW.git(world.mac, "rev-parse", REF) == local
    assert json.loads((world.state / "t-run.done").read_text(encoding="utf-8"))["commit"] == on_origin
    # even asked directly, the rebuild leaves both refs as they are
    (world.state / "t-run.done").unlink()
    assert a.republish(_run(world)) == AG.OK
    assert world.remote_refs()[REF] == on_origin and MW.git(world.mac, "rev-parse", REF) == local


def _plant_plain(files: dict, o: str, raw: bytes) -> None:
    """A plain branch's output `o` replaced by `raw`, its manifest and the record's sha256 made to agree."""
    files[o] = raw
    m = json.loads(files[o + MA.MANIFEST_SUFFIX])
    m["sha256"] = sha256(raw)
    files[o + MA.MANIFEST_SUFFIX] = json.dumps(m, indent=2, sort_keys=True).encode()
    rec = json.loads(files["run.json"])
    rec["files"][o], rec["files"][o + MA.MANIFEST_SUFFIX] = sha256(raw), sha256(files[o + MA.MANIFEST_SUFFIX])
    files["run.json"] = json.dumps(rec, indent=2, sort_keys=True).encode()


@pytest.mark.parametrize("form", ["compressed", "plain"])
def test_an_unpushed_compressed_branch_is_guarded_on_its_raw_csvs(world, monkeypatch, form):
    """A planted price column inside a compressed output (or a plain one, rebuilt), made consistent with the record
    and the manifest: the guard, run on the raw CSVs, refuses it; nothing is pushed."""
    world.assign([world.entry()])
    _unpushed(world, monkeypatch)
    price = b"row,close\n" + b"".join(b"%d,%s\n" % (i, str(15000 + i * 0.25).encode()) for i in range(10))
    if form == "compressed":
        files = world.branch_files(REF, repo=world.mac)
        gz_forge("results/t_units.csv", lambda raw: price, manifest=True)(files)
    else:
        files = world.to_plain(REF, repo=world.mac)
        _plant_plain(files, "results/t_units.csv", price)
    world.commit_files(world.mac, REF, files)
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    assert a.trace == (["guard"] if form == "compressed" else ["rebuild", "guard"])
    reason = json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]
    assert reason.startswith(AG.GUARD_REFUSED) and "close" in reason


@pytest.mark.parametrize("defect,match", [
    ("gz_sha", "compressed sha256"),
    ("raw_sha", "raw sha256"),
    ("record_files", "do not match its record's sha256"),
    ("manifest", "manifest"),
    ("extra", "holds"),
])
def test_an_unpushed_branch_that_disagrees_with_its_record_is_refused(world, monkeypatch, defect, match):
    world.assign([world.entry()])
    _unpushed(world, monkeypatch)
    plain = defect == "record_files"
    files = world.to_plain(REF, repo=world.mac) if plain else world.branch_files(REF, repo=world.mac)
    o = "results/t_units.csv"
    if defect == "gz_sha":
        gz_forge(o, lambda raw: raw + b"9,9\n", record=False)(files)
    elif defect == "raw_sha":
        gz_forge(o, lambda raw: raw + b"9,9\n", raw_sha=False)(files)
    elif defect == "record_files":
        files[o] = files[o] + b"9,9\n"
    elif defect == "manifest":
        gz_forge(o, lambda raw: raw + b"9,9\n")(files)                 # gz and record agree; the manifest does not
    else:
        files["results/more.csv.gz"] = gz_bytes(b"a\n1\n")
    world.commit_files(world.mac, REF, files)
    a, said = agent(world)
    assert a.wake() == AG.FAILED and "push" not in a.trace and world.mac_refs_on_origin() == []
    assert match in json.loads((world.state / "t-run.failed").read_text(encoding="utf-8"))["reason"]


def test_a_blocked_agent_still_self_updates(world, monkeypatch):
    """Blocked on a push GitHub declines (here even the compressed file is over the origin's limit): every wake
    retries and fails -- and a wake after a code change on master updates the agent first, the branch untouched."""
    world.assign([world.entry(mode="big")])
    world.limit_push(200)
    a0, said0 = agent(world)
    assert a0.wake() == AG.BAD and world.mac_refs_on_origin() == []
    assert any("declined for a file's size (GH001)" in s for s in said0)
    local = MW.git(world.mac, "rev-parse", REF)
    a1, _ = agent(world)
    assert a1.wake() == AG.BAD and a1.trace == ["guard", "push"]       # retried, declined again
    new = _code_change(world)
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK and MW.git(world.mac, "rev-parse", "HEAD") == new
    assert a2.trace == [] and MW.git(world.mac, "rev-parse", REF) == local
    assert any("UPDATED the agent's tree" in s and "next wake" in s for s in said2)
    world.limit_push(10**9)                                            # the fix: the push now fits
    a3, said3 = agent(world)
    assert a3.wake() == AG.OK, said3
    assert world.mac_refs_on_origin() == [REF]


# --------------------------------------------------------------------------------- the collect, compressed

def test_collect_accepts_a_plain_branch_pushed_before_q258(pushed):
    world = pushed
    plain = world.to_plain(REF)
    dest = collect(world)
    for o in OUTS:
        assert (dest / Path(o).name).read_bytes() == plain[o]


@pytest.mark.parametrize("edit,match", [
    (gz_forge("results/t_units.csv", lambda r: r + b"9,9\n", record=False), "gz_sha256"),
    (gz_forge("results/t_units.csv", lambda r: r + b"9,9\n", raw_sha=False), "raw_sha256"),
    (gz_forge("results/t_units.csv", lambda r: r + b"9,9\n"), "verify_result"),
    (lambda f: f.update({"results/t_units.csv": gzip.decompress(f["results/t_units.csv.gz"])}), "both a CSV"),
    (lambda f: f.update({"results/more.csv.gz": gz_bytes(b"a\n1\n")}), "not assigned"),
    (lambda f: f.update({"results/t_units.csv.gz.gz": gz_bytes(b"a\n1\n")}), "not assigned"),
    (lambda f: f.update({"run.json": json.dumps({**json.loads(f["run.json"]), "compressed": {}}).encode()}),
     "records no compression"),
    (lambda f: (f.update({"results/t_units.csv": gzip.decompress(f.pop("results/t_units.csv.gz"))})),
     "says it was compressed"),
    (lambda f: f.update({"run.json": json.dumps(dict(json.loads(f["run.json"]), files={})).encode()}),
     "not its files entry"),
])
def test_collect_refuses_a_compressed_branch_that_disagrees(pushed, edit, match):
    world = pushed
    craft(world, "t-run", edit)
    with pytest.raises(CO.CollectRefused, match=match):
        collect(world)
    assert not (world.tmp / "held" / "t-run").exists() and not (world.tmp / "held" / ".t-run.partial").exists()


def test_collect_refuses_a_gz_that_is_not_gzip(pushed):
    def edit(f):
        f["results/t_units.csv.gz"] = bad = b"\x1f\x8b\x08\x00not gzip at all"
        rec = json.loads(f["run.json"])
        rec["compressed"]["results/t_units.csv"]["gz_sha256"] = sha256(bad)
        f["run.json"] = json.dumps(rec).encode()
    craft(pushed, "t-run", edit)
    with pytest.raises(CO.CollectRefused, match="not a whole gzip"):
        collect(pushed)
    assert not (pushed.tmp / "held" / "t-run").exists()


# ----------------------------------------------------------------------------------- Q-250: kept awake

class FakeCaffeinate:
    """A keep-awake process as the agent sees it: its argv recorded, its start and end put in the agent's trace."""

    def __init__(self):
        self.argvs: list[list[str]] = []
        self.agent = None
        self.live = 0

    def __call__(self, argv):
        self.argvs.append(list(argv))
        self.live += 1
        if self.agent is not None:
            self.agent.trace.append("awake")
        fake = self

        class Proc:
            def terminate(self):
                fake.live -= 1
                if fake.agent is not None:
                    fake.agent.trace.append("asleep")

            def wait(self, timeout=None):
                return 0

            def kill(self):
                pass
        return Proc()


def test_caffeinate_is_held_from_before_the_run_to_after_its_push(world):
    world.assign([world.entry()])
    caf = FakeCaffeinate()
    seen = []
    inner = MW.in_process_run_clean(RC)

    def run_clean(args):
        seen.append(caf.live)
        return inner(args)

    a, said = agent(world, run_clean=run_clean, keep_awake=caf)
    caf.agent = a
    assert a.wake() == AG.OK, said
    assert a.trace == ["awake", "guard", "push", "asleep"] and seen == [1] and caf.live == 0
    assert caf.argvs == [["/usr/bin/caffeinate", "-s", "-w", str(os.getpid())]] == [AG.caffeinate_argv(os.getpid())]


def test_caffeinate_ends_after_a_failed_run_and_covers_a_recheck_and_an_unpushed_branch(world, monkeypatch):
    world.assign([world.entry(name="t-fail", mode="fail")])
    caf = FakeCaffeinate()
    a, _ = agent(world, keep_awake=caf)
    caf.agent = a
    assert a.wake() == AG.FAILED and a.trace == ["awake", "asleep"] and caf.live == 0
    _guard_refused(world)                                               # t-fail is no longer assigned
    _fix_guard_on_master(world)
    world.assign([world.entry(mode="price")], acks=("t-run",), recheck=("t-run",))
    a2, said2 = agent(world, keep_awake=caf)
    caf.agent = a2
    _offline(a2, monkeypatch)
    assert a2.wake() == AG.BAD, said2
    assert a2.trace == ["awake", "recheck", "guard", "push", "asleep"]
    monkeypatch.undo()
    _patch(world, monkeypatch.setattr)
    a3, said3 = agent(world, keep_awake=caf)
    caf.agent = a3
    assert a3.wake() == AG.OK, said3
    assert a3.trace == ["awake", "guard", "push", "asleep"] and caf.live == 0


def test_caffeinate_covers_the_runs_own_process(tmp_path):
    """The run's own process gets its own `caffeinate -s -w <its pid>`, so a run that outlives its agent stays awake."""
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "scripts" / "run_clean.py").write_text("import sys\nprint('child', flush=True)\nsys.exit(0)\n",
                                                   encoding="utf-8")
    caf = FakeCaffeinate()
    a = AG.Agent(repo=repo, runs=tmp_path / "runs", state=tmp_path / "state", say=lambda s: None, keep_awake=caf)
    rc, tail = a._run_clean_child([])
    assert rc == 0 and caf.argvs == [AG.caffeinate_argv(a._child_pid)]


def test_without_caffeinate_the_run_goes_on(world):
    assert AG.default_keep_awake("linux", True) is None and AG.default_keep_awake("darwin", False) is None
    assert callable(AG.default_keep_awake("darwin", True))
    if sys.platform != "darwin":
        assert AG.default_keep_awake() is None
    world.assign([world.entry()])

    def broken(argv):
        raise OSError("no such tool")

    a, said = agent(world, keep_awake=broken)
    assert a.wake() == AG.OK and world.mac_refs_on_origin() == [REF]
    assert any("caffeinate could not start" in s for s in said)
    a2, said2 = agent(world, keep_awake=None)
    assert a2.keep_awake is None


# ----------------------------------- the lead's report of 2026-12-03: the next wake after a push declined for size

def _recheck_declined_for_size(world, monkeypatch):
    """The Mac's sequence: a run computed and refused by the guard; the lead lists it for a recheck; the recheck
    passes, commits `mac/t-run` locally and its push is declined by origin for a file's size (GH001)."""
    world.assign([world.entry(mode="big")])
    a0, _ = agent(world)
    monkeypatch.setattr(a0, "guard", lambda run, idx: (a0.trace.append("guard"), ["REFUSED planted"])[1])
    assert a0.wake() == AG.FAILED
    monkeypatch.undo()
    _patch(world, monkeypatch.setattr)
    world.assign([world.entry(mode="big")], acks=("t-run",), recheck=("t-run",))
    world.limit_push(200)                                              # even the compressed files are over it
    a1, said1 = agent(world)
    assert a1.wake() == AG.BAD and a1.trace == ["recheck", "guard", "push"], said1
    assert any("declined for a file's size (GH001)" in s for s in said1)
    assert json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["outcome"] == "push failed"
    assert world.mac_refs_on_origin() == []
    return MW.git(world.mac, "rev-parse", REF)


def test_the_wake_after_a_push_declined_for_size_does_not_raise(world, monkeypatch):
    """The Mac's heartbeat (the lead, 2026-12-03): after the declined push origin/master moved, and the next wake's
    recheck rebuilt the commit and raised on `git update-ref <ref> <new> ""` -- the ref existed locally. Here the
    same sequence: the next wake takes the unpushed branch up instead (the guard, then the push of the same commit),
    raises nothing and leaves the ref where it was; once the push fits it goes."""
    local = _recheck_declined_for_size(world, monkeypatch)
    _code_change(world, "docs_note.txt")                               # origin/master moves (no agent code)
    a2, said2 = agent(world)
    assert a2.wake() == AG.BAD, said2                                  # declined again: no exception
    assert a2.trace == ["guard", "push"] and MW.git(world.mac, "rev-parse", REF) == local
    world.limit_push(10**9)
    a3, said3 = agent(world)
    assert a3.wake() == AG.OK, said3
    assert a3.trace == ["guard", "push"] and world.remote_refs()[REF] == local
    assert json.loads((world.state / "t-run.recheck").read_text(encoding="utf-8"))["outcome"] == "pushed"


def test_a_recheck_over_an_unpushed_ref_moves_it_by_compare_and_swap(world, monkeypatch):
    """The recheck itself, run with the declined ref still local (the call that raised on the Mac): the new commit
    replaces the local ref only because origin lacks it, from exactly the commit it held."""
    local = _recheck_declined_for_size(world, monkeypatch)
    world.limit_push(10**9)
    MW.git(world.mac, "fetch", "-q", "origin")
    a, said = agent(world)
    run = _run(world)
    assert a.recheck(run, MW.git(world.mac, "rev-parse", "origin/master")) == AG.OK, said
    new = MW.git(world.mac, "rev-parse", REF)
    assert new != local and world.remote_refs()[REF] == new
    for o in OUTS:                                     # the same compressed bytes: the gzip form is deterministic
        assert MW.git(world.mac, "rev-parse", f"{new}:{o}.gz") == MW.git(world.mac, "rev-parse", f"{local}:{o}.gz")
    # the mutant's view: had the ref been made only if absent, this call would have raised as on the Mac
    with pytest.raises(RuntimeError, match="update-ref"):
        a.git("update-ref", REF, local, "")

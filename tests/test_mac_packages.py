"""Q-269: the Mac run agent provisions its own pinned packages (`scripts/mac_agent.py` (r), (s);
`config/mac_packages.txt`), and the lead's watch shows a failure (`scripts/mac_watch.py`).

No network and no pip: `tests/mac_world.FakePip` stands in for pip and for importlib.metadata (the fake interpreter's
distributions), on the synthetic origin of `tests/mac_world.py`; the real `run_pip` is exercised only with
`subprocess.run` replaced, and refuses off the Mac. The cases: already satisfied (no pip); missing, then installed once
with the exact command; a version that differs replaced, nothing else touched; a hash mismatch, a time-out, still short
after a "successful" pip, and a failure after the install -- each refusing the run before it starts, no failure marker;
a file with a line without a digest (or any other form) refused before pip; the file read from origin/master; never
under a held lock; never retried on one wake; the gate when the packages were not checked on the wake; the status and
the watch. Each guard's mutant is in `tests/mac_agent_mutants.py` (K1 to K15, W12, W13).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

import mac_world as MW

import run_lock as RL  # noqa: E402  (mac_world put scripts/ on the path)
import worktrees as W  # noqa: E402
import mac_agent as AG  # noqa: E402
import mac_watch as WA  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py): mac_world's assignments

ROOT = MW.ROOT
RC = MW.load_run_clean()
H1, H2 = "ab" * 32, "cd" * 32
#: the one pip command, written out here (not from the agent's own `pip_argv`, so a change to it is caught)
FLAGS = ["-m", "pip", "install", "--no-deps", "--only-binary=:all:", "--require-hashes", "--no-input",
         "--disable-pip-version-check", "--index-url", "https://pypi.org/simple/", "-r"]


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
                subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=w.mac, capture_output=True)


def agent(w: MW.World, fp: MW.FakePip, **kw) -> tuple[AG.Agent, list[str]]:
    said: list[str] = []
    kw.setdefault("sh", lambda argv, timeout: (None, "(not available)"))
    a = AG.Agent(repo=w.mac, runs=w.runs, state=w.state, run_clean=MW.in_process_run_clean(RC), say=said.append,
                 report_dirs=(w.tmp / "none",), installer=fp, version_of=fp.version, **kw)
    return a, said


def origin_file(w: MW.World) -> bytes:
    return subprocess.run(["git", "show", f"master:{AG.PACKAGES_REL}"], cwd=w.origin, capture_output=True,
                          check=True).stdout


def set_file(w: MW.World, body: str) -> None:
    (w.lead / AG.PACKAGES_REL).write_text(body, encoding="utf-8")         # as every file of the world
    MW.git(w.lead, "add", "-A")
    MW.git(w.lead, "commit", "-q", "-m", "packages")
    MW.git(w.lead, "push", "-q", "origin", "master")


def marker(w: MW.World) -> dict:
    return json.loads((w.state / AG.PACKAGES_MARKER).read_text(encoding="utf-8"))


def assert_not_started(w: MW.World, a: AG.Agent) -> None:
    """The run was refused before it started: run_clean never called, no checkout or log, no marker of the run."""
    assert not a.run_clean.calls
    assert not (w.runs / "t-run").exists() and not (w.runs / "t-run.log").exists()
    assert not list(w.state.glob("t-run.*")) and not RL.LOCK.exists()
    assert w.mac_refs_on_origin() == []


# ------------------------------------------------------------------------------------------------- the file

def test_the_committed_file_pins_the_kernels_versions_with_their_digests():
    from extended import topstep_kernel as KN
    text = MW.PACKAGES_FILE.read_text(encoding="utf-8")
    pins = AG.parse_packages(text)
    assert {n: v for n, (v, _) in pins.items()} == {"numba": KN.NUMBA_VERSION, "llvmlite": KN.LLVMLITE_VERSION}
    assert all(len(h) >= 1 and all(re.fullmatch(r"[0-9a-f]{64}", x) for x in h) for _, h in pins.values())
    fast = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["optional-dependencies"]["fast"]
    assert sorted(fast) == sorted(f"{n}=={v}" for n, (v, _) in pins.items())
    for url in ("https://pypi.org/pypi/numba/0.68.1/json", "https://pypi.org/pypi/llvmlite/0.50.0/json"):
        assert url in text                                         # the source of every digest, cited
    assert re.search(r"read with curl from the JSON API on \d{4}-\d{2}-\d{2}", text)
    for wheel in ("numba-0.68.1-cp312-cp312-macosx_12_0_arm64.whl", "llvmlite-0.50.0-cp312-cp312-macosx_12_0_arm64.whl"):
        assert wheel in text


def test_the_operator_setup_names_the_file_as_the_agents_own():
    text = (ROOT / "docs" / "OPERATOR_SETUP.md").read_text(encoding="utf-8")
    item = text[text.index("## Item 12"):text.index("## Item 13")]
    assert AG.PACKAGES_REL in item and "numba" in item and "nothing" in item


def test_a_good_file_with_continuations_and_several_digests_parses():
    pins = AG.parse_packages(f"# a comment\n\nNumba==0.68.1 \\\n    --hash=sha256:{H1} \\\n    --hash=sha256:{H2}\n"
                             f"llvm_lite==0.50.0 --hash=sha256:{H2}\r\n")
    assert pins == {"numba": ("0.68.1", (H1, H2)), "llvm-lite": ("0.50.0", (H2,))}


@pytest.mark.parametrize("body", [
    "numba==0.68.1\n",                                                     # no digest
    f"numba==0.68.1 \\\n    --hash=sha256:{H1}\nllvmlite==0.50.0\n",       # one line without a digest
    f"numba==0.68.1 --hash=md5:{H1[:32]}\n",
    f"numba==0.68.1 --hash=sha256:{H1[:40]}\n",
    f"numba==0.68.1 --hash=sha256:{H1.upper()}\n",
    f"--index-url https://elsewhere.example/simple\nnumba==0.68.1 --hash=sha256:{H1}\n",
    f"--extra-index-url https://elsewhere.example/simple\nnumba==0.68.1 --hash=sha256:{H1}\n",
    f"-i https://elsewhere.example/simple\nnumba==0.68.1 --hash=sha256:{H1}\n",
    f"--find-links /tmp/wheels\nnumba==0.68.1 --hash=sha256:{H1}\n",
    f"-r other.txt\nnumba==0.68.1 --hash=sha256:{H1}\n",
    f"-e git+https://elsewhere.example/numba.git#egg=numba --hash=sha256:{H1}\n",
    f"https://elsewhere.example/numba-0.68.1.whl --hash=sha256:{H1}\n",
    f"numba>=0.68.1 --hash=sha256:{H1}\n",
    f"numba[extra]==0.68.1 --hash=sha256:{H1}\n",
    f"numba==0.68.1 --hash=sha256:{H1} ; sys_platform == 'darwin'\n",
    f"numba==0.68.1 --hash=sha256:{H1} # inline\n",
    f"numba==${{V}} --hash=sha256:{H1}\n",
    f"numba==0.68.1 --hash=sha256:{H1} --no-binary=:all:\n",
    f"numba==0.68.1 --hash=sha256:{H1}\nNumba==0.68.1 --hash=sha256:{H2}\n",   # pinned twice
    f"numba==0.68.1 \\\n# a comment inside\n    --hash=sha256:{H1}\n",
    "numba==0.68.1 \\",                                                    # a continuation past the end
    "# nothing pinned\n\n",
])
def test_a_malformed_file_is_refused_whole(body):
    with pytest.raises(AG.PackageFileError):
        AG.parse_packages(body)


# --------------------------------------------------------------------------------------- (r) the provisioning

def test_already_satisfied_calls_no_pip(world):
    world.assign([world.entry()])
    fp = MW.satisfied_pip()
    a, said = agent(world, fp)
    assert a.wake() == AG.OK, said
    assert fp.calls == [] and [c[1] for c in a.run_clean.calls] == ["t-run"]
    assert a.provision_calls == 1 and marker(world)["state"] == "satisfied"
    assert world.status()["packages"]["state"] == "satisfied"


def test_missing_packages_are_installed_once_with_the_exact_command_then_the_run(world):
    world.assign([world.entry()])
    fp = MW.FakePip({"numpy": "2.5.2"})
    a, said = agent(world, fp)
    inner, seen = a.run_clean, []

    def run_clean(args):                                            # how many pip calls when the run starts
        seen.append(len(fp.calls))
        return inner(args)

    run_clean.calls = inner.calls                                   # type: ignore[attr-defined]
    a.run_clean = run_clean
    assert a.wake() == AG.OK, said
    assert len(fp.calls) == 1
    argv, timeout, data = fp.calls[0]
    assert argv[:-1] == [sys.executable, *FLAGS] and Path(argv[-1]).parent == world.state / "tmp"
    assert data == origin_file(world)                               # origin/master's bytes, nothing else
    assert timeout == AG.PIP_TIMEOUT_S and 0 < timeout <= 3600
    assert sorted(fp.added) == sorted(MW.file_pins())                # nothing outside the file (--no-deps)
    assert fp.installed["numpy"] == "2.5.2"
    m = marker(world)
    assert m["state"] == "installed" and m["pip_exit"] == 0 and m["short_after"] == [] and len(m["short"]) == 2
    assert world.status()["packages"]["state"] == "installed"
    assert any(s.startswith("mac_agent: PACKAGES INSTALLED") for s in said)
    assert [c[1] for c in a.run_clean.calls] == ["t-run"] and seen == [1]             # pip before the run


def test_a_version_that_differs_is_replaced_and_no_other_package_touched(world):
    world.assign([])
    others = {"numpy": "2.5.2", "pandas": "3.0.5", "scipy": "1.18.1"}
    fp = MW.FakePip({"numba": "0.60.0", "llvmlite": MW.file_pins()["llvmlite"], **others})
    a, said = agent(world, fp)
    assert a.wake() == AG.OK, said
    assert len(fp.calls) == 1 and fp.installed["numba"] == MW.file_pins()["numba"]
    assert {k: fp.installed[k] for k in others} == others and set(fp.added) <= set(MW.file_pins())
    assert marker(world)["short"] == [f"numba 0.60.0 (pinned {MW.file_pins()['numba']})"]


@pytest.mark.parametrize("mode,words", [("mismatch", "a hash mismatch"), ("timeout", "pip did not finish"),
                                        ("noop", "still short after it"), ("late", "pip exited 1")])
def test_a_failed_install_refuses_the_run_before_it_starts(world, mode, words):
    world.assign([world.entry()])
    fp = MW.FakePip({}, mode=mode)
    a, said = agent(world, fp)
    assert a.wake() == AG.PACKAGES, said
    assert len(fp.calls) == 1                                       # never retried on one wake
    assert_not_started(world, a)
    m = marker(world)
    assert m["state"] == "failed" and words in m["reason"], m
    st = world.status()
    assert st["state"] == "blocked" and "pinned packages" in st["reason"] and "REFUSED to start t-run" in st["reason"]
    assert st["packages"]["state"] == "failed" and st["failed_markers"] == []
    if mode == "timeout":
        assert "timed out" in m["reason"]


def test_a_hash_mismatch_is_named_in_the_status(world):
    world.assign([world.entry()])
    fp = MW.FakePip({}, mode="mismatch")
    a, said = agent(world, fp)
    assert a.wake() == AG.PACKAGES
    pk = world.status()["packages"]
    assert "hash mismatch" in pk["reason"] and pk["pip_exit"] == 1
    assert any("DO NOT MATCH THE HASHES" in x for x in pk["pip_tail"])


def test_no_retry_on_one_wake_and_one_try_at_the_next(world):
    world.assign([world.entry()])
    fp = MW.FakePip({}, mode="mismatch")
    a, said = agent(world, fp)
    assert a.wake() == AG.PACKAGES and len(fp.calls) == 1
    a2, said2 = agent(world, fp)
    assert a2.wake() == AG.PACKAGES and len(fp.calls) == 2
    fp.mode = "ok"                                                  # the network came back
    a3, said3 = agent(world, fp)
    assert a3.wake() == AG.OK and len(fp.calls) == 3 and [c[1] for c in a3.run_clean.calls] == ["t-run"]


@pytest.mark.parametrize("have", ["none", "all"])
def test_a_hashless_line_is_refused_before_pip_and_refuses_the_run(world, have):
    pins = MW.file_pins()
    set_file(world, f"numba=={pins['numba']}\nllvmlite=={pins['llvmlite']} --hash=sha256:{H1}\n")
    world.assign([world.entry()])
    fp = MW.FakePip({} if have == "none" else pins)
    a, said = agent(world, fp)
    assert a.wake() == AG.PACKAGES, said
    assert fp.calls == [] and fp.added == []
    assert_not_started(world, a)
    m = marker(world)
    assert m["state"] == "refused" and "pip is not called" in m["reason"] and "line 1" in m["reason"]
    assert world.status()["packages"]["state"] == "refused"


def test_a_missing_file_is_refused(world):
    (world.lead / AG.PACKAGES_REL).unlink()
    world.assign([world.entry()])
    fp = MW.satisfied_pip()
    a, said = agent(world, fp)
    assert a.wake() == AG.PACKAGES and fp.calls == []
    assert marker(world)["state"] == "refused" and "has no config/mac_packages.txt" in marker(world)["reason"]
    assert_not_started(world, a)


def test_the_file_is_read_from_origin_master_not_the_local_tree(world):
    world.assign([])
    MW.git(world.mac, "pull", "-q", "--ff-only", "origin", "master")
    (world.mac / AG.PACKAGES_REL).write_text("numba==0.68.1\n", encoding="utf-8")     # a local commit, never read
    MW.git(world.mac, "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-q", "-am", "local")
    fp = MW.FakePip({})
    a, said = agent(world, fp, update=False)
    assert a.wake() == AG.OK, said
    assert len(fp.calls) == 1 and fp.calls[0][2] == origin_file(world) and marker(world)["state"] == "installed"


def test_never_installs_under_a_held_lock(world):
    world.assign([world.entry()])
    RL.LOCK.write_text(json.dumps({"job": "other", "holder": "someone else", "pid": os.getpid(),
                                   "expected_end": "2000-01-01T00:00:00+00:00"}), encoding="utf-8")
    fp = MW.FakePip({})
    a, said = agent(world, fp)
    assert a.wake() == AG.HELD, said
    assert fp.calls == [] and a.provision_calls == 0 and not (world.state / AG.PACKAGES_MARKER).exists()
    # the provisioning's own look: called with the lock held, it installs nothing
    a2, said2 = agent(world, fp)
    assert a2.provision() is None and fp.calls == [] and not (world.state / AG.PACKAGES_MARKER).exists()
    assert any("not checked: the run lock is held" in s for s in said2)


def test_another_interpreter_is_refused(world):
    world.assign([world.entry()])
    fp = MW.FakePip({})
    a, said = agent(world, fp, python=sys.executable + "-other")
    assert a.wake() == AG.PACKAGES and fp.calls == []
    assert marker(world)["state"] == "refused" and "not the agent's own" in marker(world)["reason"]


# ----------------------------------------------------------------------------- (s) the gate before a run

def _book(a: AG.Agent):
    a.git("fetch", "--quiet", "origin")
    return a.assignments()


def test_a_run_is_refused_when_the_packages_were_not_checked_on_this_wake(world):
    world.assign([world.entry()])
    fp = MW.satisfied_pip()
    a, said = agent(world, fp)
    run = _book(a).runs[0]
    assert a.start(run) == AG.PACKAGES and not a.run_clean.calls
    assert any("not checked on this wake" in s for s in said)


def test_a_run_is_refused_when_a_package_went_short_after_the_check(world):
    world.assign([world.entry()])
    fp = MW.satisfied_pip()
    a, said = agent(world, fp)
    run = _book(a).runs[0]
    assert a.provision()["state"] == "satisfied"
    del fp.installed["numba"]
    assert a.start(run) == AG.PACKAGES and not a.run_clean.calls
    assert any("short now" in s and "numba missing" in s for s in said)


def test_a_recheck_or_an_unpushed_branch_is_not_held_by_the_packages():
    """(s) holds only `start`: the recheck (l) and the unpushed branch (n) start no run and call no gate."""
    src = (ROOT / "scripts" / "mac_agent.py").read_text(encoding="utf-8")
    assert src.count("self.packages_short()") == 1
    start = src[src.index("    def start(self, run: MA.Run) -> int:"):src.index("    def _run_and_publish(")]
    assert "self.packages_short()" in start


# ------------------------------------------------------------------------------------- the real pip, stood in

def test_run_pip_runs_only_on_the_mac_with_a_clean_environment(monkeypatch):
    seen: list[dict] = []

    def fake_run(argv, **kw):
        seen.append({"argv": argv, **kw})
        return subprocess.CompletedProcess(argv, 0, "ok out\n", "")

    monkeypatch.setattr(AG.subprocess, "run", fake_run)
    argv = [sys.executable, *FLAGS, "req.txt"]
    for plat in ("win32", "linux"):
        rc, text = AG.run_pip(argv, 5.0, platform=plat)
        assert rc is None and text.startswith("REFUSED") and seen == []
    for k, v in (("PIP_INDEX_URL", "https://elsewhere.example/simple"), ("PIP_EXTRA_INDEX_URL", "https://x.example"),
                 ("pip_find_links", "/tmp/w"), ("PIP_CONFIG_FILE", "/tmp/pip.conf"), ("PIP_REQUIRE_HASHES", "0")):
        monkeypatch.setenv(k, v)
    rc, text = AG.run_pip(argv, 5.0, platform="darwin")
    assert rc == 0 and text == "ok out\n" and len(seen) == 1
    s = seen[0]
    assert s["argv"] == argv and s["timeout"] == 5.0 and s["stdin"] == subprocess.DEVNULL
    env = s["env"]
    assert [k for k in env if k.upper().startswith("PIP_")] == ["PIP_CONFIG_FILE"] and env["PIP_CONFIG_FILE"] == os.devnull
    assert env.get("PATH") == os.environ.get("PATH")


def test_run_pip_names_a_time_out(monkeypatch):
    def slow(argv, **kw):
        raise subprocess.TimeoutExpired(argv, kw["timeout"])

    monkeypatch.setattr(AG.subprocess, "run", slow)
    rc, text = AG.run_pip(["pip"], 7.0, platform="darwin")
    assert rc is None and "timed out after 7 s" in text


def test_the_agents_defaults_are_pip_and_importlib_metadata(tmp_path):
    import importlib.metadata
    a = AG.Agent(repo=tmp_path, runs=tmp_path / "runs", state=tmp_path / "state", say=lambda s: None)
    assert a.installer is AG.run_pip and a.version_of is AG.installed_version
    assert AG.installed_version("pip") == importlib.metadata.version("pip")
    assert AG.installed_version("no-such-distribution-q269") is None


# ------------------------------------------------------------------------------------------------ the watch

def test_the_watch_reports_a_packages_failure_once_and_again_after_a_clear(world):
    world.assign([])
    state = world.tmp / "watch" / "mac-watch.json"
    fp = MW.FakePip({}, mode="mismatch")
    a, _ = agent(world, fp)
    assert a.wake() == AG.OK                                        # nothing assigned: idle, the failure in packages
    events, line = WA.check(world.pc, state)
    pk = [k for k, _ in events if k.startswith("packages|failed|")]
    assert len(pk) == 1 and "hash mismatch" in line and world.status()["state"] == "idle", line
    a, _ = agent(world, fp)
    a.wake()
    events, _ = WA.check(world.pc, state)
    assert not [k for k, _ in events if k.startswith("packages|")]   # once
    fp.mode = "ok"
    a, _ = agent(world, fp)
    a.wake()
    events, _ = WA.check(world.pc, state)
    assert events == [] and world.status()["packages"]["state"] == "installed"
    fp.installed.clear()
    fp.mode = "timeout"
    a, _ = agent(world, fp)
    a.wake()
    events, _ = WA.check(world.pc, state)
    assert [k for k, _ in events if k.startswith("packages|failed|")]   # a later failure is new

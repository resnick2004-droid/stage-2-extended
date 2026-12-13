"""Q-265: the Mac takes the lead's heavy checks -- a git-ignored input (S1's range) rebuilt in the run's checkout and
used only at its pinned sha256 (`extended/mac_supply.py`, `scripts/run_clean.py --build-supply`), and check runs that
write no result file (`outputs: []`, `extended/mac_checks.py`, `scripts/mac_agent.py` (p) and (q),
`scripts/mac_collect.py` item 6, `scripts/mac_watch.py`).

Each guard has its planted defect, on the synthetic world of `tests/mac_world.py` (a fake origin, the agent's clone,
a fake builder writing git-ignored files, a fake check): a matching rebuild runs; a mismatch refuses with a hash-only
reason (and its line-ending diagnosis); a builder failure, a manifest not the checkout's and a refusing S1 loader
refuse; the rebuilt file never appears in any pushed tree; a check run's verdict ships and collects with no level and
no cell; a check that fails, or writes a file, is a failure on record; the schema refuses `outputs: []` for a
`scripts/` command. Mutants: `tests/mac_agent_mutants.py`, the rows naming this file. No real bars, no engine run,
no run lock of this machine (the lock is a temporary file).

Q-271: F-13's resolution map and stop reference in the table, one item (one run of `scripts/f13_resolution_map.py`
writes both), each pin equal to its cites (the F-13 draft, `identity/screen_identity.py`); on the synthetic world, a
fake builder run writing two files (`MW.MULTI`): the builder runs once whichever is named, both are verified, read-only
and recorded with their pins; a mismatch in either refuses in hashes; the second file's manifest defects and its
presence before the rebuild refuse.

Q-272 (the red team's m-1, m-2, m-4 on Q-271): each manifest's `script` must be its item's builder, and the manifests
of one builder run must carry the same `script` and `provenance.clean_run` (`run_clean.one_run_words`) -- the binding
read from the files alone; every real builder passes its own `SCRIPT` to `write_result`; the cite test also reads
E-357, the pins' origin row; the closure's second index check has its own mutant (S23b).
"""
from __future__ import annotations

import hashlib
import ast
import json
import os
import re
import stat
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
import mac_watch as WA  # noqa: E402
import run_with_linesep as RW  # noqa: E402
from extended import mac_assignments as MA  # noqa: E402
from extended import mac_checks as MC  # noqa: E402
from extended import mac_supply as MS  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)


RC = MW.load_run_clean()
DEP, S1 = MW.SUPPLIED
TMAP, TSTOPS = MW.MULTI                     # Q-271: one fake builder run writing two files
RW_PATH = ROOT / "scripts" / "run_with_linesep.py"
#: Q-271: F-13's resolution map and stop reference, written by one run of scripts/f13_resolution_map.py (E-357)
MAP, STOPS = "results/f13_resolution_map.csv", "results/f13_stop_reference.csv"
Q121, REAL_S1 = "results/q121_vol_descriptive_a1.csv", "results/s1_range.csv"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git_blob_id(b: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def fake_table(dep_mode="lf", s1_mode="lf", dep_eol="\n", s1_eol="\n", s1_verifier="manifest",
               linesep="lf") -> dict:
    """The test's supply table: `DEP` built first, `S1` needing it; each pin the fake builder's bytes at `*_eol`; both
    declared in the line convention `linesep` (the modes lf and crlf write their own line endings whatever it is;
    native writes `os.linesep`'s)."""
    dep = MS.Supplied(path=DEP, builder=("scripts/fake_build.py", "--out", DEP, "--mode", dep_mode),
                      sha256=sha(MW.supply_body(DEP, dep_eol)), pinned_by="a test's pin (dep)", linesep=linesep)
    s1 = MS.Supplied(path=S1, builder=("scripts/fake_build.py", "--out", S1, "--needs", DEP, "--mode", s1_mode),
                     sha256=sha(MW.supply_body(S1, s1_eol)), pinned_by="a test's pin (s1)", needs=(DEP,),
                     verifier=s1_verifier, linesep=linesep)
    return {dep.path: dep, s1.path: s1}


@pytest.fixture()
def world(tmp_path, monkeypatch):
    w = MW.templated("bare", MW.make_world, tmp_path / "w")
    monkeypatch.setattr(W, "ROOT", w.mac)
    monkeypatch.setattr(RC, "RUNS", w.runs)
    monkeypatch.setattr(RL, "LOCK", w.tmp / "run.lock")
    monkeypatch.setattr(RL, "available_gb", lambda: 8.0)
    monkeypatch.setattr(MS, "SUPPLY", fake_table())
    monkeypatch.setattr(MA, "CHECK_SCRIPTS", MA.CHECK_SCRIPTS + ("identity/fake_check.py",))   # the world's reviewed check
    yield w
    if w.runs.is_dir():
        for wt in w.runs.iterdir():
            if wt.is_dir() and (wt / ".git").exists():
                for p in (wt / "results").glob("*"):
                    os.chmod(p, stat.S_IREAD | stat.S_IWRITE)
                subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=w.mac, capture_output=True)


def agent(w: MW.World, **kw) -> tuple[AG.Agent, list[str]]:
    said: list[str] = []
    kw.setdefault("report_dirs", (w.tmp / "no-reports",))
    kw.setdefault("sh", lambda argv, timeout: (None, f"(not available: {argv[0]} is not on this machine)"))
    if "installer" not in kw:                           # Q-269: a fake interpreter holding every pin
        fp = MW.satisfied_pip()
        kw["installer"], kw["version_of"] = fp, fp.version
    return AG.Agent(repo=w.mac, runs=w.runs, state=w.state, run_clean=MW.in_process_run_clean(RC), say=said.append,
                    **kw), said


def check_entry(w: MW.World, name="t-check", mode="ok", supply=(S1,), need=(S1,)) -> dict:
    cmd = f"python identity/fake_check.py --mode {mode}" + "".join(f" --need {n}" for n in need)
    e = {"name": name, "commit": w.commit, "command": cmd, "hours": 1.0, "mem_gb": 1.0, "task": "Q-265",
         "outputs": []}
    if supply:
        e["supply"] = list(supply)
    return e


def failed(w: MW.World, name: str) -> dict:
    return json.loads((w.state / f"{name}.failed").read_text(encoding="utf-8"))


def all_origin_paths(w: MW.World) -> list[str]:
    """Every path of every object reachable from any ref of origin (every branch, every commit)."""
    out = MW.git(w.origin, "rev-list", "--objects", "--all")
    return [line.split(" ", 1)[1] for line in out.splitlines() if " " in line]


# ------------------------------------------------------------------------------------------------ the schema

GOOD = {"name": "q234-mac", "commit": "7ed79fb6e5a8179311548e3574f76a503b38a115",
        "command": "python identity/stop_column_check.py", "hours": 4.0, "mem_gb": 4.0, "task": "Q-234",
        "outputs": [], "supply": ["results/s1_range.csv"]}


def doc(*runs) -> str:
    return json.dumps({"version": 1, "about": "x", "runs": list(runs), "failures_acknowledged": []})


def problems(e: dict) -> str:
    with pytest.raises(MA.AssignmentError) as ei:
        MA.parse(doc(e))
    return " | ".join(ei.value.problems)


def test_a_check_run_with_no_output_and_a_supply_is_accepted():
    run = MA.parse(doc(GOOD)).runs[0]
    assert run.is_check and run.outputs == () and run.supply == ("results/s1_range.csv",)
    assert MA.expected_files(run) == set()
    assert run.as_dict()["supply"] == ["results/s1_range.csv"] and "supply" in MA.IDENTITY_FIELDS
    plain = MA.parse(doc({k: v for k, v in GOOD.items() if k != "supply"}))
    assert "supply" not in plain.runs[0].as_dict() and plain.runs[0].supply == ()


@pytest.mark.parametrize("cmd", ["python scripts/h4_rebaseline.py --part H4-B", "python scripts/s1_range.py"])
def test_no_output_is_refused_for_a_scripts_command(cmd):
    why = problems(dict(GOOD, command=cmd))
    assert "accepted only for a check run, whose command starts 'python identity/'" in why   # its own reason


#: the red team's accepted wrapped forms (Q265_REDTEAM B-1), each now refused by the schema
WRAPPED = ["python scripts/run_with_linesep.py --linesep lf scripts/run_clean.py --name y --remove",
           "python scripts/run_with_linesep.py --linesep lf scripts/run_lock.py release --job x",
           "python scripts/run_with_linesep.py --linesep lf tests/mac_world.py",
           "python scripts/run_with_linesep.py --linesep lf /Users/someone/Downloads/x.py"]


@pytest.mark.parametrize("cmd", WRAPPED)
def test_the_runner_wrapped_is_refused_as_an_assignment(cmd):
    assert "scripts/run_with_linesep.py, one of the agent's own scripts" in problems(
        dict(GOOD, command=cmd, outputs=["results/y.csv"]))
    assert "scripts/run_with_linesep.py" in MA.FORBIDDEN_SCRIPTS


def _case_variants(script: str) -> list[str]:
    folder, name = script.split("/", 1)
    """The variants the command grammar itself accepts (the name in other case)."""
    return [f"{folder}/{name.upper().replace('.PY', '.py')}", f"{folder}/{name.title().replace('.Py', '.py')}",
            f"{folder}/{name.swapcase().replace('.PY', '.py')}"]


def _grammar_refused_variants(script: str) -> list[str]:
    """Variants the grammar refuses on its own (a folder or suffix in other case, a `./` prefix, doubled or dotted separators): refused, for any reason."""
    folder, name = script.split("/", 1)
    return [f"{folder.capitalize()}/{name}", script.upper().replace(".PY", ".py"), f"./{script}",
            f"{folder}//{name}", f"{folder}/./{name}", f"{folder}/{name[:-3]}.PY"]


@pytest.mark.parametrize("script", MA.FORBIDDEN_SCRIPTS)
def test_every_forbidden_script_is_refused_in_any_case_and_form(script):
    """Q-268 n-2: on a case-insensitive filesystem `Scripts/Mac_Agent.py` is the agent's file. Each listed script,
    its exact form and each variant (case, `./`, doubled and dotted separators: the first group named by the schema, the rest by its grammar), as a result run and as a runner's
    wrapped target. The control: a neighbouring unlisted script is not refused for being one."""
    for form in [script] + _case_variants(script):
        got = problems(dict(GOOD, command=f"python {form}", outputs=["results/y.csv"]))
        assert "one of the agent's own scripts" in got, form
    for form in _grammar_refused_variants(script):
        problems(dict(GOOD, command=f"python {form}", outputs=["results/y.csv"]))     # refused, whatever the reason
    ok = MA.parse(doc(dict(GOOD, command="python scripts/h4_rebaseline.py", outputs=["results/y.csv"])))
    assert ok.runs[0].command == "python scripts/h4_rebaseline.py"


def test_the_case_variants_are_each_a_different_string_for_a_case_sensitive_comparison():
    """The positive control of the test above: every variant differs from the listed text, so an exact comparison
    would have accepted it."""
    for script in MA.FORBIDDEN_SCRIPTS:
        assert all(v != script for v in _case_variants(script) + _grammar_refused_variants(script))


@pytest.mark.parametrize("script", MA.CHECK_SCRIPTS)
def test_each_reviewed_check_script_may_run_as_a_check(script):
    assert script.startswith("identity/") and (ROOT / script).is_file()
    assert MA.parse(doc(dict(GOOD, command=f"python {script} --preflight"))).runs[0].is_check


@pytest.mark.parametrize("script", ["identity/stage2_identity.py", "identity/fake_check.py", "identity/x/y.py"])
def test_an_unreviewed_check_script_is_refused(script):
    assert "has no review row" in problems(dict(GOOD, command=f"python {script}"))
    assert MA.parse(doc(dict(GOOD, command=f"python {script}", outputs=["results/y.csv"])))   # a result run: as before


def test_a_check_run_with_an_output_is_still_a_result_run():
    run = MA.parse(doc(dict(GOOD, outputs=["results/x.csv"]))).runs[0]
    assert not run.is_check and MA.expected_files(run) == {"results/x.csv", "results/x.csv.manifest.json"}


@pytest.mark.parametrize("supply,why", [(["results/other.csv"], "not a suppliable file"), ([], "non-empty list"),
                                        ("results/s1_range.csv", "non-empty list"), ([3], "non-empty list"),
                                        (["results/s1_range.csv", "results/s1_range.csv"], "listed twice")])
def test_a_bad_supply_is_refused(supply, why):
    assert why in problems(dict(GOOD, supply=supply))


@pytest.mark.parametrize("out", ["results/s1_range.csv", "results/q121_vol_descriptive_a1.csv"])
def test_a_supplied_file_as_an_output_is_refused(out):
    assert "is a supplied input" in problems(dict(GOOD, outputs=[out]))


def test_the_supply_is_read_for_markers():
    assert problems(dict(GOOD, supply=["results/s1_range_heldout.csv"]))


# --------------------------------------------------------------------------------------------------- the table

def test_the_table_is_the_code_s_pins_and_builders():
    from extended import s1_range as S1R
    s1 = MS.SUPPLY["results/s1_range.csv"]
    assert s1.sha256 == S1R.PINNED_SHA256 and s1.builder == (S1R.SCRIPT,) and s1.verifier == "s1_range"
    assert "results/" + S1R.RESULT + ".csv" == s1.path
    src = (ROOT / "scripts" / "s1_range.py").read_text(encoding="utf-8")
    q121_sha = re.search(r'^Q121_SHA256 = "([0-9a-f]{64})"$', src, re.M).group(1)
    q121_name = re.search(r'^Q121_NAME = "([^"]+)"$', src, re.M).group(1)
    q = MS.SUPPLY["results/" + q121_name]
    assert q.sha256 == q121_sha and s1.needs == (q.path,)
    vsrc = (ROOT / "scripts" / "vol_descriptive.py").read_text(encoding="utf-8")
    assert q.builder == (re.search(r'^SCRIPT = "([^"]+)"$', vsrc, re.M).group(1),)
    assert [s.path for s in MS.closure([s1.path])] == [q.path, s1.path]
    # each file's line convention, declared and cited: Q-121's and S1's by the lead's ruling on Q-265, F-13's map and
    # stop reference by Q-271's byte count of the main tree's copies -- every pinned file written on the PC, CRLF
    ruling = {q.path: MS.CRLF_RULING, s1.path: MS.CRLF_RULING, MAP: MS.CRLF_Q271}
    assert {s.path for s in MS.items()} == set(ruling)
    for s in MS.items():
        assert (ROOT / s.builder[0]).is_file()
        assert s.linesep == "crlf"
        for pin in s.pins():
            assert pin.pinned_by.endswith("its line convention: " + ruling[s.path]), pin.path
    assert "the lead's ruling on Q-265" in MS.CRLF_RULING and "byte count" in MS.CRLF_RULING
    assert "Q-271" in MS.CRLF_Q271 and "byte count" in MS.CRLF_Q271 and "CRLF" in MS.CRLF_Q271
    assert set(MS.LINESEPS) == set(RW.LINESEPS)                           # the table's conventions are the runner's


# ------------------------------------------------------------------------------- the line convention, at write

PROBE = r'''"""A probe (Q-265 tests): the vendored writer, through extended.results, into a temporary folder."""
import sys
sys.path.insert(0, sys.argv[2])
import pandas as pd
from extended import results as R
R.write_result(pd.DataFrame({"session": ["ny", "london"], "k": [1.25, 1.5]}), "probe", script="tests/probe",
               seed=None, require_seed=False, parameters={}, results_dir=sys.argv[1])
'''


def _probe(tmp_path: Path, name: str, runner: list[str], lf_env: dict) -> tuple[bytes, dict]:
    out = tmp_path / name
    (tmp_path / "scripts").mkdir(exist_ok=True)
    (tmp_path / "scripts" / "probe.py").write_text(PROBE, encoding="utf-8")
    p = subprocess.run([*runner, "scripts/probe.py", str(out), str(ROOT)], cwd=tmp_path, env=lf_env,
                       capture_output=True, text=True, timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]
    data = (out / "probe.csv").read_bytes()
    return data, json.loads((out / "probe.csv.manifest.json").read_text(encoding="utf-8"))


def test_the_runner_makes_the_vendored_writer_write_the_declared_convention(tmp_path):
    """On an LF-native platform (the Mac, emulated by `MW.lf_platform`), the vendored writer -- `df.to_csv` with no
    line terminator of its own -- writes CRLF under `--linesep crlf`, and the manifest's sha256 is those very bytes;
    LF under `--linesep lf`; and LF with no runner (the control: the emulation is real)."""
    env = {**os.environ, "PYTHONPATH": str(MW.lf_platform(tmp_path / "lf")), "OMP_NUM_THREADS": "1"}
    runner = [sys.executable, str(RW_PATH), "--linesep"]
    crlf, m_crlf = _probe(tmp_path, "crlf", [*runner, "crlf"], env)
    lf, m_lf = _probe(tmp_path, "lf_run", [*runner, "lf"], env)
    plain, _ = _probe(tmp_path, "plain", [sys.executable], env)
    assert crlf.count(b"\r\n") == crlf.count(b"\n") == 3 and b"\r\n" not in lf and lf.count(b"\n") == 3
    assert plain == lf and crlf == lf.replace(b"\n", b"\r\n")
    assert m_crlf["sha256"] == sha(crlf) and m_lf["sha256"] == sha(lf)    # the manifest hashes the bytes written


@pytest.mark.parametrize("argv", [[], ["--linesep", "crlf"], ["--linesep", "cr", "x.py"], ["--eol", "crlf", "x.py"],
                                  ["--linesep", "crlf", "no_such_script.py"], ["--linesep", "crlf", "scripts/none.py"]])
def test_the_runner_refuses_a_bad_call(argv, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before = os.linesep
    assert RW.main(argv) == 2 and os.linesep == before


#: a marker script: if the runner ran it, it would write this file
RAN = "import pathlib\npathlib.Path('ran.txt').write_text('ran')\n"


@pytest.mark.parametrize("where", ["absolute", "tests", "vendor", "climb", "identity_climb", "outside"])
def test_the_runner_runs_only_a_repository_script(where, tmp_path, monkeypatch, capsys):
    """Q-265 B-1: only a relative scripts/ or identity/ path of the repository it is started in, staying inside."""
    repo = tmp_path / "repo"
    for d in ("scripts", "identity", "tests", "vendor"):
        (repo / d).mkdir(parents=True)
        (repo / d / "x.py").write_text(RAN, encoding="utf-8")
    (tmp_path / "x.py").write_text(RAN, encoding="utf-8")
    monkeypatch.chdir(repo)
    script = {"absolute": str(repo / "scripts" / "x.py"), "tests": "tests/x.py", "vendor": "vendor/x.py",
              "climb": "scripts/../tests/x.py", "identity_climb": "identity/../../x.py", "outside": "../x.py"}[where]
    before = os.linesep
    assert RW.main(["--linesep", "crlf", script]) == 2 and os.linesep == before
    err = capsys.readouterr().err
    assert "REFUSED (Q-265 B-1)" in err and (where != "absolute" or "is an absolute path" in err)
    assert not (repo / "ran.txt").exists()


def _link_dir(link: Path, target: Path) -> None:
    """A directory link (a junction on Windows: no privilege needed; a symlink elsewhere)."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def test_the_runner_refuses_a_script_reached_through_a_link_out_of_its_folder(tmp_path, monkeypatch, capsys):
    """Q-265 B-1: `scripts/<link>/x.py` passes the path's words, but resolves outside the repository's scripts/."""
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    (repo / "scripts").mkdir(parents=True)
    outside.mkdir()
    (outside / "x.py").write_text(RAN, encoding="utf-8")
    _link_dir(repo / "scripts" / "link", outside)
    monkeypatch.chdir(repo)
    try:
        assert RW.main(["--linesep", "crlf", "scripts/link/x.py"]) == 2
        assert "resolves outside the repository's scripts/" in capsys.readouterr().err
        assert not (repo / "ran.txt").exists()
    finally:
        os.rmdir(repo / "scripts" / "link") if os.name == "nt" else (repo / "scripts" / "link").unlink()


@pytest.mark.parametrize("top", RW.ROOTS)
def test_the_runner_refuses_a_scripts_or_identity_folder_that_is_itself_a_link(top, tmp_path, monkeypatch, capsys):
    """Q-268 n-3: `scripts` (or `identity`) a link or junction out of the checkout: every path under it resolves
    outside the checkout and, before, inside the (outside) folder, so it was run. A junction on Windows, a symlink
    elsewhere (`_link_dir`); the control is the same layout with a real folder."""
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    repo.mkdir()
    outside.mkdir()
    (outside / "x.py").write_text(RAN, encoding="utf-8")
    _link_dir(repo / top, outside)
    monkeypatch.chdir(repo)
    try:
        assert RW.refused(f"{top}/x.py") and "outside the checkout" in RW.refused(f"{top}/x.py")
        assert RW.main(["--linesep", "crlf", f"{top}/x.py"]) == 2
        assert "link or junction resolving outside the checkout" in capsys.readouterr().err
        assert not (repo / "ran.txt").exists()
    finally:
        os.rmdir(repo / top) if os.name == "nt" else (repo / top).unlink()
    (repo / top).mkdir()
    (repo / top / "x.py").write_text(RAN, encoding="utf-8")
    assert RW.refused(f"{top}/x.py") is None                                # a real folder is still run


@pytest.mark.parametrize("script", ["scripts/x.py", "identity/x.py"])
def test_the_runner_runs_a_repository_script(script, tmp_path, monkeypatch):
    (tmp_path / script).parent.mkdir(parents=True)
    (tmp_path / script).write_text(RAN, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(os, "linesep", os.linesep)                       # restored after: main sets it
    monkeypatch.setattr(sys, "argv", list(sys.argv))
    monkeypatch.setattr(sys, "path", list(sys.path))
    assert RW.main(["--linesep", "lf", script]) == 0 and (tmp_path / "ran.txt").read_text() == "ran"


def _store_targets(tree, name: str) -> list:
    """Every store whose target is `name` or a subscript or attribute of it, and every setattr naming it."""
    out = []
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for t in targets:
            for sub in ast.walk(t):
                if ast.unparse(sub) == name or (isinstance(sub, (ast.Subscript, ast.Attribute))
                                                and ast.unparse(sub.value) == name):
                    out.append(node)
                    break
        if isinstance(node, ast.Call) and ast.unparse(node.func) in ("setattr", "object.__setattr__") \
                and len(node.args) > 1 and isinstance(node.args[1], ast.Constant) \
                and f"{ast.unparse(node.args[0])}.{node.args[1].value}" == name:
            out.append(node)
    return out


def test_the_runner_stores_sys_argv_once_to_its_own_script():
    """Q-265 m-6: the audit scan's ALLOW row is keyed by kind; this pins the one store it allows -- `sys.argv` set to
    exactly `[script, *argv[3:]]` -- and that the runner stores no `__file__` and nothing into `sys.modules`."""
    tree = ast.parse(RW_PATH.read_text(encoding="utf-8"))
    stores = _store_targets(tree, "sys.argv")
    assert len(stores) == 1 and isinstance(stores[0], ast.Assign)
    assert ast.unparse(stores[0].targets[0]) == "sys.argv"
    assert ast.unparse(stores[0].value) == "[script, *argv[3:]]"
    assert not _store_targets(tree, "sys.modules")
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "__file__"
                and not isinstance(n.ctx, ast.Load)]
    src = RW_PATH.read_text(encoding="utf-8")
    assert "spawned child does not inherit" in src                       # m-8, said


def test_run_clean_runs_each_builder_through_the_runner():
    item = MS.SUPPLY["results/s1_range.csv"]
    argv = RC.build_argv(item)
    assert argv[1:4] == [str(RC.LINESEP_RUNNER), "--linesep", "crlf"] and tuple(argv[4:]) == item.builder
    assert RC.LINESEP_RUNNER.resolve() == RW_PATH.resolve()


@pytest.mark.parametrize("linesep", [None, "cr", "CRLF"])
def test_an_undeclared_line_convention_is_refused(linesep, monkeypatch):
    monkeypatch.setattr(MS, "SUPPLY", fake_table(linesep=linesep))
    with pytest.raises(SystemExit, match="line convention .* is not declared"):
        RC.plan_build([S1])


@pytest.mark.parametrize("rel", [p + suf for p in ("results/s1_range.csv", "results/q121_vol_descriptive_a1.csv",
                                                    MAP, STOPS)
                                 for suf in ("", ".manifest.json")])
def test_every_supplied_file_is_git_ignored_here(rel):
    assert subprocess.run(["git", "check-ignore", "-q", rel], cwd=ROOT).returncode == 0


def test_the_closure_refuses_an_unknown_file_and_a_cycle(monkeypatch):
    with pytest.raises(MS.SupplyError, match="not a suppliable"):
        MS.closure(["results/nope.csv"])
    a = MS.Supplied("results/a.csv", ("x.py",), "0" * 64, "t", needs=("results/b.csv",))
    b = MS.Supplied("results/b.csv", ("x.py",), "0" * 64, "t", needs=("results/a.csv",))
    monkeypatch.setattr(MS, "SUPPLY", {a.path: a, b.path: b})
    with pytest.raises(MS.SupplyError, match="cycle"):
        MS.closure([a.path])


def test_mismatch_words_are_hashes_only_and_diagnose_line_endings():
    lf, crlf = MW.supply_body(S1, "\n"), MW.supply_body(S1, "\r\n")
    pinned_pc = MS.Supplied(S1, ("x.py",), sha(crlf), "a PC pin")
    words = MS.mismatch_words(pinned_pc, lf)
    assert sha(lf) in words and sha(crlf) in words and "line endings only" in words
    assert "london" not in words and "1.25" not in words                 # no byte of the file
    pinned_mac = MS.Supplied(S1, ("x.py",), sha(lf), "a LF pin")
    assert "as LF its sha256 equals the pin" in MS.mismatch_words(pinned_mac, crlf)
    other = MS.Supplied(S1, ("x.py",), sha(b"other"), "a pin")
    assert "the content differs" in MS.mismatch_words(other, lf)
    assert "mixed" in MS.mismatch_words(other, b"a\r\nb\nc\n")


def test_touches_supply_sees_every_shipped_form():
    assert MS.touches_supply("results/s1_range.csv") and MS.touches_supply("results/q121_vol_descriptive_a1.csv.gz")
    assert MS.touches_supply("results/s1_range.csv.gz") and MS.touches_supply("results/s1_range.csv.manifest.json")
    assert not MS.touches_supply("results/s1_range_other.csv")


# ------------------------------------------------------- Q-271: F-13's map and stop reference, one builder run, two pins

_CITE = r'"{key}": \{{"result": "{path}", "sha256": "([0-9a-f]{{64}})"\}}'


def _cites(rel: str, key: str, path: str) -> list[str]:
    """Every sha256 the file `rel` cites for `path` under the parameter `key` (its `{"result": ..., "sha256": ...}`)."""
    text = (ROOT / rel).read_text(encoding="utf-8")
    return re.findall(_CITE.format(key=re.escape(key), path=re.escape(path)), text)


def _const(rel: str, name: str) -> str:
    return re.search(rf'^{name} = "([^"]+)"$', (ROOT / rel).read_text(encoding="utf-8"), re.M).group(1)


def test_the_f13_files_are_one_builders_two_pins_as_cited():
    """The table equals the cites: the map's pin is the F-13 draft's `space.params.resolution` and the screen
    identity's; the stop reference's is the draft's `space.params.stops` and `runner.params.stops` and the screen
    identity's -- each cite found, every one equal; the builder is the script that writes both (resolution_range's
    `SCRIPT`, its `RESULT` and `STOPS_RESULT` the two paths, the script's own names), it needs S1 (the S1 path the
    script reads), and both files are one item: the stop reference's key is the map's builder run."""
    m = MS.SUPPLY[MAP]
    draft, ident = "prereg/DRAFT_F-13_topstep_survey.md", "identity/screen_identity.py"
    map_cites = _cites(draft, "resolution", MAP) + _cites(ident, "resolution", MAP)
    stop_cites = _cites(draft, "stops", STOPS) + _cites(ident, "stops", STOPS)
    assert len(_cites(draft, "resolution", MAP)) >= 1 and len(_cites(ident, "resolution", MAP)) == 1
    assert len(_cites(draft, "stops", STOPS)) >= 2 and len(_cites(ident, "stops", STOPS)) == 1
    assert set(map_cites) == {m.sha256}
    assert [p.path for p in m.pins()] == [MAP, STOPS] and m.paths() == (MAP, STOPS)
    assert set(stop_cites) == {m.pins()[1].sha256}
    assert MS.SUPPLY[STOPS] is m                                           # one item, keyed by both files
    rr = "extended/resolution_range.py"
    assert m.builder == (_const(rr, "SCRIPT"),) == ("scripts/f13_resolution_map.py",)
    assert _const(rr, "RESULT") == MAP and _const(rr, "STOPS_RESULT") == STOPS
    fm = "scripts/f13_resolution_map.py"
    assert {f"results/{_const(fm, 'NAME')}.csv", f"results/{_const(fm, 'STOPS_NAME')}.csv"} == {MAP, STOPS}
    assert m.needs == (_const("extended/lever_space.py", "S1_RESULT"),) == (REAL_S1,)
    assert m.verifier == "manifest" and m.linesep == "crlf"
    for pin in m.pins():
        assert "E-357" in pin.pinned_by and draft in pin.pinned_by and ident in pin.pinned_by
    assert "space.params.resolution" in m.pinned_by and "runner.params.stops" in m.pins()[1].pinned_by
    # Q-272 (m-2): the pins' origin row, E-357, cites each file with exactly its pin, and no other hash
    rows = [x for x in (ROOT / "DECISIONS.md").read_text(encoding="utf-8").splitlines() if x.startswith("| E-357 |")]
    assert len(rows) == 1
    for pin in m.pins():
        assert re.findall(rf"`{re.escape(pin.path)}`, ([0-9a-f]{{64}})\)", rows[0]) == [pin.sha256], pin.path
    assert set(re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", rows[0])) == {p.sha256 for p in m.pins()}


def test_the_closure_of_the_map_is_q121_s1_and_the_map_each_once():
    """Either file, or both, or with S1 named too: Q-121, S1 and the map's one builder run, dependencies first, each
    once -- and run_clean's plan the same."""
    for names in ([MAP], [STOPS], [MAP, STOPS], [STOPS, MAP], [REAL_S1, MAP, STOPS, Q121]):
        got = MS.closure(names)
        assert [s.path for s in got] == [Q121, REAL_S1, MAP], names
        assert [s.path for s in RC.plan_build(names)] == [Q121, REAL_S1, MAP]
    assert [p for s in MS.closure([STOPS]) for p in s.paths()] == [Q121, REAL_S1, MAP, STOPS]


def test_a_check_run_may_be_supplied_with_either_f13_file_and_neither_is_an_output():
    for sup in ([MAP], [STOPS], [MAP, STOPS]):
        assert MA.parse(doc(dict(GOOD, supply=sup))).runs[0].supply == tuple(sup)
    for out in (MAP, STOPS):
        assert "is a supplied input" in problems(dict(GOOD, command="python scripts/x.py", outputs=[out]))


@pytest.mark.parametrize("form", ["", ".manifest.json", ".gz", ".manifest.json.gz"])
def test_touches_supply_sees_the_second_file_of_a_run(form):
    assert MS.touches_supply(STOPS + form) and MS.touches_supply(MAP + form)
    assert MS.touches_supply(TSTOPS + form) is False                      # the control: not in the real table


def test_every_file_of_the_table_is_a_key_and_git_ignored_here():
    keys = sorted(MS.SUPPLY)
    assert keys == sorted(p for s in MS.items() for p in s.paths())       # every file a key, every key a file
    for rel in keys:
        for r in (rel, rel + ".manifest.json"):
            assert subprocess.run(["git", "check-ignore", "-q", r], cwd=ROOT).returncode == 0, r


def _pin(path: str, eol: str = "\n") -> MS.Pinned:
    return MS.Pinned(path, sha(MW.supply_body(path, eol)), f"a test's pin ({path})")


def test_the_table_refuses_a_file_written_by_two_builders():
    a = MS.Supplied(TMAP, ("x.py",), "0" * 64, "t", also=(_pin(TSTOPS),))
    b = MS.Supplied(TSTOPS, ("y.py",), "0" * 64, "t")
    with pytest.raises(MS.SupplyError, match="written by two"):
        MS.table(a, b)
    with pytest.raises(MS.SupplyError, match="written by two"):
        MS.table(MS.Supplied(TMAP, ("x.py",), "0" * 64, "t", also=(_pin(TMAP),)))
    assert set(MS.table(a)) == {TMAP, TSTOPS} and MS.table(a)[TSTOPS] is a


def test_the_closure_refuses_a_key_not_its_items_file(monkeypatch):
    """A hand-made table whose key names a file its item does not write (the index broken) is refused, and an item
    whose second file is not a key is refused too (`touches_supply` and the schema read the keys)."""
    a = MS.Supplied(TMAP, ("x.py",), "0" * 64, "t", also=(_pin(TSTOPS),))
    monkeypatch.setattr(MS, "SUPPLY", {TMAP: a, "results/t_other.csv": a, TSTOPS: a})
    with pytest.raises(MS.SupplyError, match="is not a file its builder writes"):
        MS.closure([TMAP])
    monkeypatch.setattr(MS, "SUPPLY", {TMAP: a})
    with pytest.raises(MS.SupplyError, match="is not a key of the table"):
        MS.closure([TMAP])
    monkeypatch.setattr(MS, "SUPPLY", {TMAP: a, TSTOPS: a})
    assert [s.path for s in MS.closure([TSTOPS])] == [TMAP]


def test_run_clean_refuses_a_second_file_not_a_plain_results_csv(monkeypatch):
    bad = MS.Supplied(TMAP, ("x.py",), "0" * 64, "t", linesep="lf",
                      also=(MS.Pinned("results/sub/t.csv", "0" * 64, "t"),))
    monkeypatch.setattr(MS, "SUPPLY", {TMAP: bad, "results/sub/t.csv": bad})
    with pytest.raises(SystemExit, match="is not a plain results/ CSV"):
        RC.plan_build([TMAP])


# ----------------------------------------------------------------------------------------------- the text guard

@pytest.mark.parametrize("text,masked", [
    ("a level 15000.25 here", 1), ("17500", 1), ("x=21000.5,", 1), ("-15000.75", 1), ("15000.25pts", 1),
    ("2023-12-29 15:10", 0), ("0.95 and 4999 and 30000.5", 0), ("12345.1 off the grid", 0),
    ("sha ab15000cd and q121 and 0.15000", 0), ("lanes 12, trades 7", 0),
    ("sha256 12345abcdef0", 0), ("commit 17500ab3", 0), ("head 15000aa", 0),               # m-5: hashes kept
    ("17500 points", 1), ("15000.25abcdef", 1), ("17500e", 1), ("15000ab_x", 1), ("15000ABCDEF0", 1)])
def test_the_text_guard_masks_levels_only(text, masked):
    out, n = MC.mask_text(text)
    assert n == masked and MC.levels_in(out) == 0 and (out == text) == (masked == 0)


def test_a_hash_is_kept_whole_in_a_masked_verdict():
    h = "17500ab3" + "c" * 32
    out, n = MC.mask_obj({"commit": h, "at": "15000.25 then " + h})
    assert n == 1 and out == {"commit": h, "at": MC.LEVEL + " then " + h}


def test_a_preflight_is_named_as_a_preflight():
    s = MC.summary([{"preflight": "Q-234 stop columns", "holds": True}], 0)
    assert s["preflight"] == "Q-234 stop columns"
    w = MC.summary_words(s)
    assert w.startswith("exit 0, PREFLIGHT ONLY (Q-234 stop columns), not the check's verdict") and "holds True" in w
    assert "PREFLIGHT" not in MC.summary_words(MC.summary([{"holds": True}], 0))


def test_mask_strings_masks_every_text_and_keeps_numbers():
    doc = {"reason": "the last line: close 15000.25", "pid": 17500, "lock": {"log": "at 21000 points"},
           "tail": ["17500.5", "ok"], "15000": None, "free_gb": 7.5}
    out, n = MC.mask_strings(doc)
    assert n == 4 and out["pid"] == 17500 and out["free_gb"] == 7.5
    assert MC.levels_in(json.dumps({k: v for k, v in out.items() if k != "pid"})) == 0


def test_the_text_guard_masks_inside_a_verdict():
    v = {"holds": True, "lanes": 7, "level": 17500.5, "note": "at 21000 points", "15000": [15000.25, 3]}
    out, n = MC.mask_obj(v)
    assert n == 4 and out["holds"] is True and out["lanes"] == 7 and out["level"] == MC.LEVEL
    assert MC.levels_in(json.dumps(out)) == 0


# ------------------------------------------------------------------------------------- a rebuild, in the world

def test_a_matching_rebuild_runs_and_is_never_shipped(world):
    world.assign([check_entry(world), world.entry(name="t-run", supply=[S1])])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK, said2
    calls = a.run_clean.calls[0]
    assert calls[calls.index("--build-supply") + 1] == S1                 # the agent passes the supply to run_clean
    log = (world.runs / "t-check.log").read_text(encoding="utf-8").splitlines()
    builds = [x for x in log if x.startswith(("SUPPLY BUILD", "SUPPLY VERIFIED"))]
    assert [x.split()[2].rstrip(":") for x in builds] == [DEP, DEP, S1, S1]   # the dependency first, each verified
    assert "supplied input present: " + S1 in log and log[-1] == "EXIT 0"
    wt = world.runs / "t-check"
    for rel in (DEP, S1):
        assert (wt / rel).read_bytes() == MW.supply_body(rel)
        assert not os.access(wt / rel, os.W_OK)                           # read-only, as a copied supply
    rec = json.loads((world.runs / "t-check.supply.json").read_text(encoding="utf-8"))
    assert rec["built"] == 1 and {f["path"] for f in rec["files"]} == {DEP, S1, DEP + ".manifest.json",
                                                                         S1 + ".manifest.json"}
    run_json = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-check:run.json"))
    assert run_json["supply"]["files"][S1] == {"sha256": MS.SUPPLY[S1].sha256, "pinned_sha256": MS.SUPPLY[S1].sha256}
    # never shipped: no path of any object on origin, and no blob of the rebuilt bytes
    paths = all_origin_paths(world)
    assert not [p for p in paths if "t_s1" in p or "t_dep" in p]
    for rel in (DEP, S1):
        assert subprocess.run(["git", "cat-file", "-e", git_blob_id(MW.supply_body(rel))], cwd=world.origin,
                              capture_output=True).returncode != 0
    assert sorted(MW.git(world.origin, "ls-tree", "-r", "--name-only", "refs/heads/mac/t-check").split()) == \
        ["run.json", "run.log"]
    assert "results/t_units.csv.gz" in MW.git(world.origin, "ls-tree", "-r", "--name-only", "refs/heads/mac/t-run")


def test_a_mismatch_refuses_with_a_hash_only_reason(world, monkeypatch):
    """The pin is the CRLF form (as the PC wrote it), declared crlf; the builder writes LF of its own (as a writer with
    an explicit line terminator would, which the runner does not reach): refused before the command, in hashes --
    never converted to pass."""
    monkeypatch.setattr(MS, "SUPPLY", fake_table(dep_eol="\r\n", s1_eol="\r\n", linesep="crlf"))
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    log = (world.runs / "t-check.log").read_text(encoding="utf-8")
    assert "fake check" not in log and log.splitlines()[-1] == f"EXIT {RC.SUPPLY_REFUSED}"   # the command never ran
    assert "fake build " + S1 not in log                                   # the dependent file was never built
    reason = failed(world, "t-check")["reason"]
    assert reason.startswith("the supply refused the run before its command")
    assert sha(MW.supply_body(DEP)) in reason and MS.SUPPLY[DEP].sha256 in reason and "line endings only" in reason
    st = world.status()
    assert st["state"] == "failed" and MS.SUPPLY[DEP].sha256 in st["reason"]
    for doc_ in (reason, json.dumps(st)):
        assert "london" not in doc_ and "1.25" not in doc_                # hashes only, never a byte of the file
    assert world.mac_refs_on_origin() == []


@pytest.mark.parametrize("change,why", [
    (dict(s1_mode="fail"), "its builder scripts/fake_build.py exited 3"),
    (dict(s1_mode="nomanifest"), "with its manifest"),
    (dict(s1_mode="wrongcommit"), "its manifest's commit"),
    (dict(s1_mode="dirty"), "its manifest's commit"),
    (dict(s1_mode="badsha"), "its manifest's sha256 is not the file's"),
    (dict(s1_mode="wrongname"), "its manifest names 'other.csv'"),
    (dict(s1_mode="wrongrun"), "its manifest is not from this clean run ('another-run')"),
    (dict(s1_mode="wrongscript"), "its manifest's script is 'scripts/other_build.py', not the item's builder "
                                  "'scripts/fake_build.py'"),
    (dict(s1_verifier="s1_range"), "load_range refused it"),
])
def test_a_rebuild_not_this_checkouts_refuses(world, monkeypatch, change, why):
    monkeypatch.setattr(MS, "SUPPLY", fake_table(**change))
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    assert why in failed(world, "t-check")["reason"]
    assert "fake check" not in (world.runs / "t-check.log").read_text(encoding="utf-8")
    assert world.mac_refs_on_origin() == []


def _crlf_pins_native(monkeypatch, tmp_path, linesep="crlf"):
    """The Mac, emulated (`MW.lf_platform` on PYTHONPATH: every Python the run starts has `os.linesep` LF); a builder
    writing `os.linesep` as pandas' `to_csv` does; both pins the CRLF bytes, as the PC wrote them."""
    monkeypatch.setenv("PYTHONPATH", str(MW.lf_platform(tmp_path / "lf_platform")))
    monkeypatch.setattr(MS, "SUPPLY", fake_table(dep_mode="native", s1_mode="native", dep_eol="\r\n", s1_eol="\r\n",
                                                 linesep=linesep))


def test_an_lf_native_builder_through_the_runner_writes_the_crlf_pin(world, monkeypatch, tmp_path):
    _crlf_pins_native(monkeypatch, tmp_path)
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    log = (world.runs / "t-check.log").read_text(encoding="utf-8")
    assert "under its declared line convention crlf" in log and "supplied input present: " + S1 in log
    for rel in (DEP, S1):
        data = (world.runs / "t-check" / rel).read_bytes()
        assert data == MW.supply_body(rel, "\r\n") and sha(data) == MS.SUPPLY[rel].sha256   # raw bytes, the pin


def test_without_the_runner_an_lf_native_builder_is_refused_by_line_endings(world, monkeypatch, tmp_path):
    """The positive control: the same LF-native builder run directly writes LF, and the CRLF pin refuses it, the
    reason saying the bytes differ by line endings only -- nothing is converted to make it pass."""
    _crlf_pins_native(monkeypatch, tmp_path)
    monkeypatch.setattr(RC, "build_argv", lambda s: [sys.executable, *s.builder])
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    reason = failed(world, "t-check")["reason"]
    assert sha(MW.supply_body(DEP, "\n")) in reason and MS.SUPPLY[DEP].sha256 in reason
    assert "line endings only" in reason and "fake check" not in (world.runs / "t-check.log").read_text("utf-8")


def test_a_declared_lf_convention_against_a_crlf_pin_is_refused(world, monkeypatch, tmp_path):
    _crlf_pins_native(monkeypatch, tmp_path, linesep="lf")
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and "line endings only" in failed(world, "t-check")["reason"]


def test_a_supplied_file_already_in_the_checkout_is_refused_never_overwritten(world):
    """Q-265 m-1 (E4): a supplied file (or its manifest) already in the checkout refuses the rebuild; nothing is
    built, the file is not touched."""
    wt = world.mac
    (wt / DEP).parent.mkdir(parents=True, exist_ok=True)
    (wt / DEP).write_bytes(b"left here")
    log = world.tmp / "already.log"
    with open(log, "w", encoding="utf-8") as f:
        rec, extra, rc = RC.build_supply(wt, RC.plan_build([S1]), dict(os.environ), log, f, None)
    assert (rec, extra, rc) == (None, {}, RC.SUPPLY_REFUSED)
    text = log.read_text(encoding="utf-8")
    assert "exist in the checkout before the rebuild" in text and "fake build" not in text
    assert (wt / DEP).read_bytes() == b"left here" and not (wt / S1).exists()


def multi_table(map_eol="\n", stops_eol="\n", mode="lf", also_mode=None, linesep="lf") -> dict:
    """Q-271: `fake_table()`'s DEP and S1, and one builder run writing `TMAP` and `TSTOPS` (TMAP's item, needing S1,
    as F-13's map's builder needs S1); each pin the fake builder's bytes at its `*_eol`."""
    argv = ("scripts/fake_build.py", "--out", TMAP, "--needs", S1, "--also", TSTOPS, "--mode", mode)
    if also_mode is not None:
        argv += ("--also-mode", also_mode)
    m = MS.Supplied(path=TMAP, builder=argv, sha256=sha(MW.supply_body(TMAP, map_eol)), pinned_by="a test's pin (map)",
                    needs=(S1,), linesep=linesep,
                    also=(MS.Pinned(TSTOPS, sha(MW.supply_body(TSTOPS, stops_eol)), "a test's pin (stops)"),))
    return MS.table(*fake_table(linesep=linesep).values(), m)


def _builds(log: list[str], path: str) -> int:
    """How many times the fake builder ran for `path` (its first line, one a run)."""
    return sum(1 for x in log if x.startswith("fake build ") and x.split()[2] == path)


@pytest.mark.parametrize("supply", [(TMAP,), (TSTOPS,), (TMAP, TSTOPS)])
def test_one_builder_run_writes_both_files_each_at_its_pin(world, monkeypatch, supply):
    """Q-271: whichever of the two files the assignment names, the builder runs once, after S1 and Q-121's stand-in,
    and both files are verified (raw sha256, manifest), read-only, recorded with their pins, never shipped."""
    monkeypatch.setattr(MS, "SUPPLY", multi_table())
    world.assign([check_entry(world, supply=supply, need=(TMAP, TSTOPS))])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    log = (world.runs / "t-check.log").read_text(encoding="utf-8").splitlines()
    assert [_builds(log, p) for p in (DEP, S1, TMAP, TSTOPS)] == [1, 1, 1, 0]   # one run writes both
    builds = [x for x in log if x.startswith("SUPPLY BUILD")]
    verified = [x for x in log if x.startswith("SUPPLY VERIFIED")]
    assert [x.split()[2].rstrip(":") for x in builds] == [DEP, S1, TMAP]
    assert [x.split()[2].rstrip(":") for x in verified] == [DEP, S1, TMAP]
    assert TSTOPS in builds[2] and TSTOPS in verified[2] and TSTOPS not in builds[1] + verified[1]
    assert {"supplied input present: " + TMAP, "supplied input present: " + TSTOPS} <= set(log)
    assert log[-1] == "EXIT 0"
    wt = world.runs / "t-check"
    for rel in (TMAP, TSTOPS):
        assert (wt / rel).read_bytes() == MW.supply_body(rel)
        assert not os.access(wt / rel, os.W_OK) and not os.access(wt / (rel + ".manifest.json"), os.W_OK)
    rec = json.loads((world.runs / "t-check.supply.json").read_text(encoding="utf-8"))
    pins = {f["path"]: f.get("pinned_sha256") for f in rec["files"]}
    assert set(pins) == {p + suf for p in (DEP, S1, TMAP, TSTOPS) for suf in ("", ".manifest.json")}
    assert pins[TMAP] == MS.SUPPLY[TMAP].sha256 and pins[TSTOPS] == MS.SUPPLY[TMAP].pins()[1].sha256
    run_json = json.loads(MW.git(world.origin, "show", "refs/heads/mac/t-check:run.json"))
    assert run_json["supply"]["files"][TSTOPS] == {"sha256": pins[TSTOPS], "pinned_sha256": pins[TSTOPS]}
    assert not [p for p in all_origin_paths(world) if "t_map" in p or "t_stops" in p]


@pytest.mark.parametrize("which", ["map", "stops", "both"])
def test_a_mismatch_in_either_file_refuses_in_hashes(world, monkeypatch, which):
    """Q-271: one builder run, two pins: either file's raw sha256 differing (here the pin is the CRLF form, the bytes
    LF) refuses the run before its command, said in hashes only, the file named; the other file, matching, is not
    called a mismatch; the builder ran once; nothing is converted."""
    eols = {"map": ("\r\n", "\n"), "stops": ("\n", "\r\n"), "both": ("\r\n", "\r\n")}[which]
    monkeypatch.setattr(MS, "SUPPLY", multi_table(map_eol=eols[0], stops_eol=eols[1]))
    world.assign([check_entry(world, supply=(TMAP,), need=(TMAP, TSTOPS))])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    log = (world.runs / "t-check.log").read_text(encoding="utf-8").splitlines()
    assert log[-1] == f"EXIT {RC.SUPPLY_REFUSED}" and "fake check" not in "\n".join(log)
    assert _builds(log, TMAP) == 1 and not [x for x in log if x.startswith("SUPPLY VERIFIED " + TMAP)]
    reason = failed(world, "t-check")["reason"]
    assert reason.startswith("the supply refused the run before its command")
    for rel, eol in ((TMAP, eols[0]), (TSTOPS, eols[1])):
        got, pin = sha(MW.supply_body(rel, "\n")), sha(MW.supply_body(rel, eol))
        if eol == "\n":
            assert f"{rel}: its raw sha256" not in reason                  # the matching file is not refused
        else:
            assert f"{rel}: its raw sha256 is {got}, not the pinned {pin}" in reason and "line endings only" in reason
    assert "london" not in reason and "1.25" not in reason and "session,k_lo" not in reason   # never a byte
    assert world.mac_refs_on_origin() == []


@pytest.mark.parametrize("also_mode,why", [
    ("nomanifest", "its builder wrote no " + TSTOPS + " with its manifest"),
    ("wrongname", "its manifest names 'other.csv'"),
    ("wrongcommit", "its manifest's commit"),
    ("badsha", "its manifest's sha256 is not the file's"),
    ("wrongrun", "its manifest is not from this clean run ('another-run')"),
    ("wrongscript", "its manifest's script is 'scripts/other_build.py', not the item's builder 'scripts/fake_build.py'"),
])
def test_the_second_files_manifest_not_this_checkouts_refuses(world, monkeypatch, also_mode, why):
    monkeypatch.setattr(MS, "SUPPLY", multi_table(also_mode=also_mode))
    world.assign([check_entry(world, supply=(TMAP,), need=(TMAP, TSTOPS))])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    reason = failed(world, "t-check")["reason"]
    assert f"{TSTOPS}: {why}" in reason and f"{TMAP}: " not in reason          # the map itself is this checkout's
    assert "fake check" not in (world.runs / "t-check.log").read_text(encoding="utf-8")


def test_one_runs_manifests_naming_two_clean_runs_refuse(world, monkeypatch):
    """Q-272 (m-1): each manifest alone passes (its pin, its commit, this run's name, its builder), but the second's
    `provenance.clean_run` is not the first's -- the files do not read as one invocation: refused before the command,
    led by the item; the per-file reasons are absent."""
    monkeypatch.setattr(MS, "SUPPLY", multi_table(also_mode="otherclean"))
    world.assign([check_entry(world, supply=(TMAP,), need=(TMAP, TSTOPS))])
    a, said = agent(world)
    assert a.wake() == AG.FAILED
    reason = failed(world, "t-check")["reason"]
    assert f"{TMAP}: the manifests of its one builder run differ in provenance.clean_run ({TMAP}, {TSTOPS})" in reason
    assert "differ in script" not in reason and f"{TSTOPS}: its manifest" not in reason
    assert "fake check" not in (world.runs / "t-check.log").read_text(encoding="utf-8")


def test_a_single_files_clean_run_record_is_not_compared(world, monkeypatch):
    """The control for the test above: the same manifest (another checkout named in its clean-run record) on an item
    that writes one file has nothing to be compared with, and every per-file check passes: the run goes ahead."""
    monkeypatch.setattr(MS, "SUPPLY", fake_table(s1_mode="otherclean"))
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.OK, said


def _manifests(wt: Path, **fields) -> None:
    """Write a manifest for `TMAP` and `TSTOPS` in `wt`, each `{script, provenance: {clean_run}}`; `fields` maps a
    path to its replacement manifest (a dict, or a str written as raw text)."""
    base = {"script": "scripts/fake_build.py", "provenance": {"clean_run": {"name": "r", "marker": "S2X_CLEAN_RUN"}}}
    for rel in (TMAP, TSTOPS):
        m = fields.get(rel, base)
        p = wt / (rel + ".manifest.json")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(m if isinstance(m, str) else json.dumps(m), encoding="utf-8")


def test_one_run_words_compares_script_and_clean_run_across_one_runs_manifests(tmp_path):
    """`one_run_words` itself, on hand-made manifests: equal -> no reason; a different `script` (a check computed
    apart from the per-file one, which would also refuse it) or `clean_run` -> named; an unreadable one -> refused; an
    item writing one file -> nothing compared."""
    item = MS.Supplied(TMAP, ("scripts/fake_build.py",), "0" * 64, "t", also=(_pin(TSTOPS),))
    base = {"script": "scripts/fake_build.py", "provenance": {"clean_run": {"name": "r", "marker": "S2X_CLEAN_RUN"}}}
    cases = [({}, []),
             ({TSTOPS: dict(base, script="scripts/x.py")}, ["script"]),
             ({TSTOPS: dict(base, provenance={"clean_run": {"name": "r2", "marker": "S2X_CLEAN_RUN"}})},
              ["provenance.clean_run"]),
             ({TSTOPS: dict(base, provenance={})}, ["provenance.clean_run"]),
             ({TMAP: {"script": "scripts/x.py", "provenance": {}}}, ["script", "provenance.clean_run"])]
    for i, (fields, differ) in enumerate(cases):
        wt = tmp_path / f"c{i}"
        _manifests(wt, **fields)
        assert RC.one_run_words(wt, item) == [
            f"{TMAP}: the manifests of its one builder run differ in {f} ({TMAP}, {TSTOPS})" for f in differ], fields
    wt = tmp_path / "bad"
    _manifests(wt, **{TSTOPS: "[not json"})
    assert RC.one_run_words(wt, item) == [f"{TMAP}: a manifest of its builder run is not readable JSON"]
    assert RC.one_run_words(wt, MS.Supplied(TMAP, ("scripts/fake_build.py",), "0" * 64, "t")) == []
    assert RC.ONE_RUN_FIELDS == ("script", "provenance.clean_run")


def test_every_real_builder_writes_its_own_script_into_its_manifest():
    """Q-272 (m-1): run_clean requires a manifest's `script` to be its item's builder; each real builder passes a
    `script=` to every `write_result` it calls, and that name is the module constant equal to the item's builder
    (`SCRIPT`; F-13's map builder `RES.SCRIPT`, resolution_range's)."""
    consts = {"SCRIPT": None, "RES.SCRIPT": _const("extended/resolution_range.py", "SCRIPT")}
    for s in MS.items():
        src = (ROOT / s.builder[0]).read_text(encoding="utf-8")
        calls = re.findall(r"write_result\((?:[^()]|\([^()]*\))*?script=([A-Za-z_.]+)", src)
        assert calls and len(calls) == len(s.pins()), (s.path, calls)    # one write a file of the item
        for name in calls:
            assert name in consts, (s.path, name)
            value = consts[name]
            if value is None:                                               # the script's own SCRIPT
                m = re.search(r'^SCRIPT = (?:"([^"]+)"|S\.SCRIPT)$', src, re.M)
                from extended import s1_range as S1R
                value = m.group(1) or S1R.SCRIPT
            assert value == s.builder[0], (s.path, name, value)


def test_the_second_file_already_in_the_checkout_is_refused_never_overwritten(world, monkeypatch):
    monkeypatch.setattr(MS, "SUPPLY", multi_table())
    wt = world.mac
    (wt / TSTOPS).parent.mkdir(parents=True, exist_ok=True)
    (wt / TSTOPS).write_bytes(b"left here")
    log = world.tmp / "already2.log"
    with open(log, "w", encoding="utf-8") as f:
        rec, extra, rc = RC.build_supply(wt, RC.plan_build([TMAP]), dict(os.environ), log, f, None)
    assert (rec, extra, rc) == (None, {}, RC.SUPPLY_REFUSED)
    text = log.read_text(encoding="utf-8")
    assert "exist in the checkout before the rebuild" in text and TSTOPS in text and "fake build" not in text
    assert (wt / TSTOPS).read_bytes() == b"left here" and not (wt / TMAP).exists()


@pytest.mark.parametrize("verifier", ["s1-range", "", "S1_RANGE"])
def test_an_unknown_verifier_is_refused(verifier, monkeypatch):
    """Q-265 m-1 (E5): a verifier not in `VERIFIERS` (a typo would skip load_range) refuses before anything runs."""
    monkeypatch.setattr(MS, "SUPPLY", fake_table(s1_verifier=verifier))
    with pytest.raises(SystemExit, match="verifier .* is not one of"):
        RC.plan_build([S1])


def test_run_clean_refuses_a_bad_build_supply_before_the_lock(world):
    for argv, why in ((["--build-supply", "results/nope.csv"], "not a suppliable file"),
                      (["--build-supply", S1, "--supply", f"{world.commit}=x.csv"], None)):
        with pytest.raises(SystemExit) as ei:
            RC.main(["--name", "t-x", "--commit", world.commit, "--hours", "1", "--mem-gb", "1", "--task", "Q-265",
                     *argv, "--", "python", "identity/fake_check.py", "--mode", "ok"])
        assert why is None or why in str(ei.value.code)
        assert not RL.LOCK.exists() and not (world.runs / "t-x").exists()
    (world.runs / "t-y").mkdir(parents=True)
    with pytest.raises(SystemExit, match="a rebuild is made at a checkout's creation"):
        RC.main(["--name", "t-y", "--commit", world.commit, "--build-supply", S1, "--", "python", "x.py"])


def test_a_supplied_file_on_a_branch_is_refused_before_any_commit(world):
    world.assign([check_entry(world)])
    a, _ = agent(world)
    run = MA.parse(MW.git(world.lead, "show", "HEAD:" + MA.CONFIG_REL)).runs[0]
    for p in (S1, S1 + ".gz", DEP + ".manifest.json"):
        with pytest.raises(AG.AgentRefused, match="never shipped"):
            a.commit_and_push(run, AG.Package(world.tmp / "none", {p: world.tmp / "none"}, {}, []))
    assert world.mac_refs_on_origin() == []


# ------------------------------------------------------------------------------------------------ a check run

def test_a_check_runs_verdict_ships_masked_and_collects_with_no_cell(world):
    world.assign([check_entry(world, mode="price")])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    files = world.branch_files("refs/heads/mac/t-check")
    assert sorted(files) == ["run.json", "run.log"]                       # no CSV, no manifest: no cell
    text = files["run.log"].decode() + files["run.json"].decode()
    assert "15000.25" not in text and "17500.5" not in text and "21000" not in text and MC.LEVEL in text
    assert "2023-12-29" in text and '"lanes": 7' in text                  # dates and counts kept
    log = files["run.log"].decode().splitlines()
    assert log[0].startswith("host: ") and log[-1] == "EXIT 0" and len(log) <= MC.CHECK_TAIL + 2
    assert "earlier line(s) not shipped" in log[1]
    rec = json.loads(files["run.json"])
    assert rec["check"]["summary"] == {"exit": 0, "verdict_lines": 1, "holds": True, "verdict": "HOLDS",
                                       "identity": "fake"}
    assert rec["files"] == {} and rec["check"]["masked_levels"] >= 3 and a.trace == ["guard", "push"]
    dest = CO.collect(world.pc, "t-check", world.tmp / "held", say=lambda s: None)
    assert sorted(p.name for p in dest.iterdir()) == ["run.json", "run.log", "verdict.json"]
    lead = json.loads((dest / "verdict.json").read_text(encoding="utf-8"))
    assert lead["summary"]["holds"] is True and lead["commit"] == world.commit and lead["exit"] == 0
    assert lead["branch_commit"] == MW.git(world.origin, "rev-parse", "refs/heads/mac/t-check")


def craft(world, name: str, edit) -> None:
    ref = f"refs/heads/mac/{name}"
    files = world.branch_files(ref)
    edit(files)
    world.commit_files(world.origin, ref, files)


@pytest.mark.parametrize("edit,why", [
    (lambda f: f.update({"run.log": f["run.log"].replace(b"EXIT 0", b"close 15000.25\nEXIT 0")}), "level band"),
    (lambda f: f.update({"run.json": f["run.json"].replace(b'"lanes": 12', b'"lanes": 15000.25')}), "level band"),
    (lambda f: f.update({"results/x.csv": b"a\n1\n"}), "not exactly"),
    (lambda f: f.update({"run.log": f["run.log"] + b"EXIT 1\n"}), "EXIT 0"),
    (lambda f: f.update({"run.json": f["run.json"].replace(b'"exit": 0', b'"exit": 1')}), "check run's record"),
    (lambda f: f.update({"run.json": f["run.json"].replace(b"Q-265", b"Q-999")}), "assignment is not"),
])
def test_the_collect_refuses_a_check_branch_with_a_level_or_a_cell(world, edit, why):
    world.assign([check_entry(world)])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    craft(world, "t-check", edit)
    with pytest.raises(CO.CollectRefused, match=why):
        CO.collect(world.pc, "t-check", world.tmp / "held", say=lambda s: None)
    assert not (world.tmp / "held" / "t-check").exists()


def test_a_check_that_fails_is_a_failure_on_record(world):
    world.assign([check_entry(world, mode="fail"), check_entry(world, name="t-next")])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    reason = failed(world, "t-check")["reason"]
    assert reason.startswith("the check exited 1; its verdict:") and '"verdict": "DIFFERS"' in reason
    assert "15000.25" not in reason and MC.LEVEL in reason
    st = world.status()
    assert st["state"] == "failed" and "DIFFERS" in st["reason"]
    assert not [x for x in st["log"]["tail"] if "15000.25" in x]          # the status's tail masked too
    # the inner layer: status_doc's own tail is masked before write_status masks every text (m-2)
    assert not [x for x in a.status_doc("failed", "x", run="t-check")["log"]["tail"] if "15000.25" in x]
    a2, _ = agent(world)
    assert a2.wake() == AG.BLOCKED and not a2.run_clean.calls            # nothing new until the lead acknowledges


def test_a_check_that_writes_a_file_is_refused(world):
    world.assign([check_entry(world, mode="write", supply=(), need=())])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    assert "a check run writes no file" in failed(world, "t-check")["reason"]


def test_the_agents_ledger_constants_equal_the_readers():
    """Q-268 m-7: the agent does not import the reader; its two constants are the reader's."""
    from extended import reader as RD
    assert AG.LEDGER_REL == RD.LEDGER_REL and AG.LEDGER_KEYS == RD.LEDGER_KEYS


def test_a_check_runs_ledger_line_reaches_the_collected_record(world):
    """Q-268 m-7: a check whose identity read is ledgered in the Mac checkout is not refused for the changed file; it
    ships, and its ledger line rides with the verdict -- in the pushed record, the watcher's words and the lead-side
    verdict.json -- never as a file of the branch (the branch is still exactly run.json and run.log)."""
    world.assign([check_entry(world, mode="ledger", supply=(), need=())])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    files = world.branch_files("refs/heads/mac/t-check")
    assert sorted(files) == ["run.json", "run.log"]
    rec = json.loads(files["run.json"])
    assert rec["check"]["summary"]["ledger_lines"] == 1 and len(rec["check"]["ledger_lines"]) == 1
    line = rec["check"]["ledger_lines"][0]
    assert line["purpose"] == "identity" and line["dates"] == ["2024-01-02", "2026-07-16"]
    assert line["who"]["run_id"] == "t-check" and set(line) == set(AG.LEDGER_KEYS)
    said2: list[str] = []
    dest = CO.collect(world.pc, "t-check", world.tmp / "held", say=said2.append)
    lead = json.loads((dest / "verdict.json").read_text(encoding="utf-8"))
    assert lead["ledger_lines"] == rec["check"]["ledger_lines"] and lead["summary"]["ledger_lines"] == 1
    assert any("READ LEDGER" in x and "bring them home" in x for x in said2), said2
    assert "READ LEDGER: 1 line(s)" in MC.summary_words(lead["summary"])


def test_the_watch_names_a_check_branchs_ledger_line(world):
    world.assign([check_entry(world, mode="ledger", supply=(), need=())])
    st = world.tmp / "watch" / "mac-watch.json"
    WA.check(world.pc, st)
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    events, line = WA.check(world.pc, st)
    words = dict(events)["branch|t-check"]
    assert "READ LEDGER: 1 line(s) written on the Mac" in words and "bring them home" in words, words


def test_a_check_without_a_ledger_line_is_as_before(world):
    world.assign([check_entry(world, supply=(), need=())])
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    rec = json.loads(world.branch_files("refs/heads/mac/t-check")["run.json"])
    assert "ledger_lines" not in rec["check"] and "ledger_lines" not in rec["check"]["summary"]
    dest = CO.collect(world.pc, "t-check", world.tmp / "held", say=lambda s: None)
    assert json.loads((dest / "verdict.json").read_text(encoding="utf-8"))["ledger_lines"] == []


def test_a_failed_check_that_ledgered_a_read_says_so_in_its_failure(world):
    """The read happened although the check exited 1: the failure reason and the marker carry the ledger line."""
    world.assign([check_entry(world, mode="ledgerfail", supply=(), need=())])
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    f = failed(world, "t-check")
    assert "READ LEDGER: 1 ledger line(s) were written on this machine" in f["reason"]
    assert len(f["ledger_lines"]) == 1 and f["ledger_lines"][0]["purpose"] == "identity"
    assert "READ LEDGER" in world.status()["reason"]


@pytest.mark.parametrize("edit,why", [
    (lambda c: c["summary"].update({"ledger_lines": 2}), "do not agree"),
    (lambda c: c.pop("ledger_lines"), "do not agree"),
    (lambda c: c.update({"ledger_lines": "x"}), "do not agree"),
])
def test_the_collect_refuses_a_ledger_count_that_does_not_match(world, edit, why):
    world.assign([check_entry(world, mode="ledger", supply=(), need=())])
    a, said = agent(world)
    assert a.wake() == AG.OK, said

    def e(f):
        rec = json.loads(f["run.json"])
        edit(rec["check"])
        f["run.json"] = (json.dumps(rec, indent=2, sort_keys=True) + "\n").encode()
    craft(world, "t-check", e)
    with pytest.raises(CO.CollectRefused, match=why):
        CO.collect(world.pc, "t-check", world.tmp / "held", say=lambda s: None)


def _ledger_repo(tmp_path: Path, committed: list[str]) -> Path:
    repo = tmp_path / "led"
    (repo / "results").mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / AG.LEDGER_REL).write_text("".join(x + "\n" for x in committed), encoding="utf-8", newline="\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "x"], cwd=repo, check=True)
    return repo


def _rec(i: int) -> str:
    return json.dumps({k: (i if k == "ledger" else "x") for k in AG.LEDGER_KEYS})


def test_the_ledger_delta_is_the_appended_lines_and_refuses_an_edited_prefix(tmp_path, world):
    a, _ = agent(world)
    repo = _ledger_repo(tmp_path, [_rec(1)])
    p = repo / AG.LEDGER_REL
    assert a.ledger_delta(repo) == ([], [])                                  # unchanged: nothing
    p.write_text(_rec(1) + "\n" + _rec(2) + "\n" + _rec(3) + "\n", encoding="utf-8", newline="\n")
    lines, bad = a.ledger_delta(repo)
    assert [x["ledger"] for x in lines] == [2, 3] and not bad
    p.write_text(_rec(9) + "\n" + _rec(2) + "\n", encoding="utf-8", newline="\n")      # an earlier line changed
    assert a.ledger_delta(repo)[1] and "no longer starts" in a.ledger_delta(repo)[1][0]
    p.write_text(_rec(1) + "\nnot json\n" + json.dumps({"ledger": 1}) + "\n", encoding="utf-8", newline="\n")
    assert len(a.ledger_delta(repo)[1]) == 2                                 # a line that is not a ledger record


def test_a_check_whose_text_guard_finds_a_level_pushes_nothing(world, monkeypatch):
    world.assign([check_entry(world, mode="price", supply=(), need=())])
    monkeypatch.setattr(MC, "mask_text", lambda t: (t, 0))               # the mask broken: the re-scan stops it
    a, said = agent(world)
    assert a.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    assert failed(world, "t-check")["reason"].startswith(AG.CHECK_GUARD_REFUSED)


def test_the_watch_reports_a_check_verdict_once(world):
    world.assign([check_entry(world, supply=(), need=())])
    st = world.tmp / "watch" / "mac-watch.json"
    WA.check(world.pc, st)                                               # the first check records the branches
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    events, line = WA.check(world.pc, st)
    assert ("branch|t-check", "new check branch mac/t-check: exit 0, holds True, verdict HOLDS") in events, line
    again, _ = WA.check(world.pc, st)
    assert not [k for k, _ in again if k.startswith("branch|")]


def test_the_watch_reports_a_preflight_as_a_preflight(world):
    """Q-265 m-4: a check run with only its preflight line is reported as a preflight, not as the check holding."""
    world.assign([check_entry(world, mode="preflight", supply=(), need=())])
    st = world.tmp / "watch" / "mac-watch.json"
    WA.check(world.pc, st)
    a, said = agent(world)
    assert a.wake() == AG.OK, said
    events, line = WA.check(world.pc, st)
    words = dict(events)["branch|t-check"]
    assert words.startswith("new check branch mac/t-check: exit 0, PREFLIGHT ONLY (fake check)"), line


def test_the_pushed_status_is_masked_in_every_text(world):
    """Q-265 m-2: a failure's reason or diagnosis quoting a log line with a level is masked in the pushed status, not
    only the log tail; the agent's own numbers are kept."""
    a, said = agent(world)
    doc_ = a.write_status("failed", "the run's last line: close 15000.25", run="t-x",
                          diagnostics="== a diagnosis\nlevel 17500.5 at 21000 points")
    assert doc_ is not None and MC.LEVEL in doc_["reason"] and MC.LEVEL in doc_["diagnostics"]
    pushed = MW.git(world.origin, "show", f"{MW.STATUS_REF}:status.json")
    assert "15000.25" not in pushed and "17500.5" not in pushed and "21000" not in pushed
    assert json.loads(pushed)["state"] == "failed"


def _offline(a: AG.Agent, monkeypatch) -> None:
    real = a.git

    def offline(*args, **kw):
        if args and args[0] == "push":
            raise RuntimeError("git push: offline")
        return real(*args, **kw)

    monkeypatch.setattr(a, "git", offline)


def test_an_unpushed_check_branch_is_guarded_again_then_pushed(world, monkeypatch):
    world.assign([check_entry(world, supply=(), need=())])
    a, _ = agent(world)
    _offline(a, monkeypatch)
    assert a.wake() == AG.BAD and world.mac_refs_on_origin() == []
    a2, said2 = agent(world)
    assert a2.wake() == AG.OK, said2
    assert a2.trace == ["guard", "push"] and not a2.run_clean.calls
    assert world.mac_refs_on_origin() == ["refs/heads/mac/t-check"]


def test_an_unpushed_check_branch_with_a_level_is_refused(world, monkeypatch):
    world.assign([check_entry(world, supply=(), need=())])
    a, _ = agent(world)
    _offline(a, monkeypatch)
    assert a.wake() == AG.BAD
    ref = "refs/heads/mac/t-check"
    files = world.branch_files(ref, world.mac)
    files["run.log"] = files["run.log"].replace(b"EXIT 0", b"close 15000.25\nEXIT 0")
    rec = json.loads(files["run.json"])
    rec["log_sha256"] = sha(files["run.log"])
    files["run.json"] = (json.dumps(rec, indent=2, sort_keys=True) + "\n").encode()
    world.commit_files(world.mac, ref, files)
    a2, said2 = agent(world)
    assert a2.wake() == AG.FAILED and world.mac_refs_on_origin() == []
    assert failed(world, "t-check")["reason"].startswith(AG.CHECK_GUARD_REFUSED)

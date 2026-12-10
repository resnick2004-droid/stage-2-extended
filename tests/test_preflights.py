"""Q-245 (d): the pre-flights (E-325 (5), E-339 (1)) -- each heavy runner runs every refusal that needs no bars before
its first heavy step, and `--preflight` stops there.

- `identity/stop_column_check.py`: S1 supplied, the space (`survey_parts.require_s1`), the declared designs drawn and
  routed, the inputs, H4's runner loadable -- before the baseline part (E-337 (2): its first run built all four
  baselines and only then refused for S1);
- `identity/topstep_fast_levers_identity.py` and `identity/screen_identity.py`: the same kind, before the search cut;
- `scripts/h4_rebaseline.py --part H4-B --preflight`: H4-B's own checks in its order, without any part.

Light: S1 stood in or absent (`survey_route_world.s1_loaded` / `s1_absent`), inputs in temporary trees, H4's
preconditions stood in, every heavy step a stub that fails the test (in process) or exits 97 (the child) if reached.
No bar, no result file, no run lock."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import survey_route_world as RW  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

CHILD = HERE / "preflight_child.py"
#: a refusal "within seconds": the runner's `main` from its call to its exit, and the child from its start (imports
#: included) -- generous against a loaded machine, far below any heavy step (the baseline part ran for minutes)
MAIN_S, CHILD_S = 20.0, 90.0


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class Reached(AssertionError):
    pass


def _never(*_a, **_k):
    raise Reached("a heavy step was reached")


def _tree(tmp_path: Path, rels) -> Path:
    for rel in rels:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x\n", encoding="utf-8")
    return tmp_path


@pytest.fixture()
def no_cut(monkeypatch):
    """The search cut stood in by a stub that fails the test: nothing past the pre-flight is opened."""
    from extended import search_cut as SC

    monkeypatch.setattr(SC, "authorise", _never)
    monkeypatch.setattr(SC, "cut", _never)


# ------------------------------------------------------------------------------------------------ the stop columns


@pytest.fixture()
def scc(no_cut, monkeypatch):
    m = _load("identity/stop_column_check.py", "q245_stop_column_check")
    monkeypatch.setattr(m, "baselines_part", _never)
    monkeypatch.setattr(m, "designs_part", _never)
    return m


def test_the_stop_column_preflight_refuses_a_missing_s1_before_the_baselines(scc, tmp_path):
    root = _tree(tmp_path, scc.INPUTS)
    with RW.s1_absent():
        t = time.perf_counter()
        pf = scc.preflight(root=root)
        assert time.perf_counter() - t < MAIN_S
        assert pf["holds"] is False and len(pf["why"]) == 1 and "S1 does not load" in pf["why"][0]
        assert scc.main([]) == 1                       # no baseline built: the stub was never reached
        assert scc.main(["--preflight"]) == 1


def test_the_stop_column_preflight_holds_with_s1_and_then_the_baselines_run(scc, tmp_path, monkeypatch):
    root = _tree(tmp_path, scc.INPUTS)
    with RW.s1_loaded():
        pf = scc.preflight(root=root)
        assert pf["holds"] is True and pf["why"] == [], pf["why"]
        assert pf["designs"] == scc.SAMPLE + 2
        monkeypatch.setattr(scc, "INPUTS", ())         # main reads its own ROOT: the inputs stood in by none
        assert scc.main(["--preflight"]) == 0          # stops at the pre-flight: no stub reached
        with pytest.raises(Reached):                   # positive control: a holding pre-flight lets the run go on
            scc.main([])


def test_the_stop_column_preflight_names_each_refusal(scc, tmp_path):
    root = _tree(tmp_path, scc.INPUTS[1:])
    with RW.s1_loaded():
        pf = scc.preflight(root=root)
        assert pf["holds"] is False and any(scc.INPUTS[0] in w for w in pf["why"])
        # the plant: P-14's side rule withdrawn (every declared design's on slots take P-14; none takes RL3, so
        # withdrawing RL3's would plant nothing -- the first version of this test did, and found it vacuous)
        pf = scc.preflight(root=_tree(tmp_path, scc.INPUTS[:1]), side_rules={"rl3": "fade"})
        bad = [w for w in pf["why"] if "does not route" in w]
        assert pf["holds"] is False and bad and bad == pf["why"] and all("'p14'" in w for w in bad), pf["why"]


def test_the_designs_part_draws_the_preflights_designs():
    """One drawing of the declared designs: the design part calls the pre-flight's `declared_designs` and
    `route_params`, never a second copy."""
    src = (ROOT / "identity" / "stop_column_check.py").read_text(encoding="utf-8")
    body = src.split("def designs_part", 1)[1].split("\ndef ", 1)[0]
    assert "designs = declared_designs(space)" in body and "params = route_params()" in body
    assert "sample_designs(" not in body
    main = src.split("def main", 1)[1]
    assert main.index("pf = preflight()") < main.index("baselines_part(h4)")


# ------------------------------------------------------------------------------------------------ the child


def _child(mode: str, which: str) -> tuple[dict, float, str]:
    t = time.perf_counter()
    r = subprocess.run([sys.executable, str(CHILD), mode, which], cwd=ROOT, capture_output=True, text=True,
                       timeout=600)
    wall = time.perf_counter() - t
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1]), wall, r.stdout


@pytest.mark.parametrize("which", ["stop_columns", "levers", "screen"])
def test_a_missing_supply_refuses_within_seconds(which):
    """The runner launched as run_clean launches it (no argument), S1 absent: it exits 1 within seconds, before any
    stub past the pre-flight (exit 97) is reached, its pre-flight's line naming S1."""
    out, wall, stdout = _child("missing", which)
    assert out["exit"] == 1, (out, stdout[-2000:])
    assert out["main_s"] < MAIN_S and out["child_s"] < CHILD_S and wall < CHILD_S + 30, (out, wall)
    pf = [json.loads(x) for x in stdout.splitlines() if x.startswith("{") and '"preflight": ' in x]
    assert pf and pf[0]["holds"] is False and "S1 does not load" in pf[0]["why"][0]


@pytest.mark.parametrize("which", ["levers", "screen"])
def test_the_identity_preflight_holds_with_s1_and_then_the_run_goes_on(which):
    """Positive control: with S1 stood in and the inputs present, every declared variant or design builds and routes,
    `--preflight` exits 0 reaching no stub, and a run without it goes on to the first heavy step (the stub, 97)."""
    out, _, _ = _child("holds", which)
    assert out["pf"]["holds"] is True and out["pf"]["why"] == [], out["pf"]
    assert out["pf"]["variants" if which == "levers" else "designs"] == out["count"]
    assert out["preflight_exit"] == 0 and out["run_exit"] == 97, out


@pytest.mark.parametrize("which", ["levers", "screen"])
def test_the_identity_preflight_names_each_refusal(which):
    out, _, _ = _child("planted", which)
    pi, pp = out["pf_input"], out["pf_plant"]
    assert pi["holds"] is False and any(out["missing_input"] in w for w in pi["why"]), pi
    assert pp["holds"] is False, pp
    if which == "levers":
        assert pp["why"] and all(w.startswith("REFUSED: variant planted") for w in pp["why"]), pp
    else:
        assert pp["why"] and all(w.startswith("REFUSED: design ") and "'p14'" in w for w in pp["why"]), pp


# ------------------------------------------------------------------------------------------------ H4-B


@pytest.fixture()
def h4(monkeypatch):
    m = _load("scripts/h4_rebaseline.py", "q245_h4_rebaseline")
    calls = {}

    def pre(root, **kw):
        calls["pre"] = kw
        return {"search_sessions": 1006}

    def disk(root, rows, **kw):
        calls["disk"] = (rows, kw)

    monkeypatch.setattr(m.HA, "assert_h4_preconditions", pre)
    monkeypatch.setattr(m.HA, "check_trade_log_disk", disk)
    for f in ("run_h4_b", "build_bundle", "run_h4_0", "run_h4_s", "run_h4_s_checks", "run_h4_a", "merge_h4_b_parts",
              "run_h4_audit"):
        monkeypatch.setattr(m, f, _never)
    m._calls = calls
    return m


def test_h4b_preflight_holds_and_runs_no_part(h4, capsys):
    assert h4.main(["--part", "H4-B", "--baseline", "p14", "--start-lo", "0", "--start-hi", "500", "--workers", "4",
                    "--preflight"]) == 0
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert out["holds"] is True and out["starts"] == [0, 500] and out["search_sessions"] == 1006
    assert out["arms"] == [a[0] for a in h4.ARM_SPECS]
    # H4-B's own checks, the lock not required (a pre-flight runs light); the disk as the part sizes it
    assert h4._calls["pre"] == {"require_clean": True, "require_lock": False, "require_disk": True}
    assert h4._calls["disk"][0] == len(h4.BASELINES) * h4.HA.H4_TRADE_ROWS_PER_BASELINE


@pytest.mark.parametrize("argv, why", [
    (["--workers", "5"], "worker count"),
    (["--workers", "0"], "worker count"),
    (["--arms", "no_such_arm"], "no matching arms"),
    (["--start-lo", "1006"], "invalid start range"),
    (["--start-lo", "10", "--start-hi", "10"], "invalid start range"),
])
def test_h4b_preflight_refuses_what_the_part_would(h4, capsys, argv, why):
    assert h4.main(["--part", "H4-B", "--baseline", "p16", "--preflight", *argv]) == 1
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert out["holds"] is False and any(why in w for w in out["why"]), out


def test_h4b_preflight_reports_a_failed_precondition_and_needs_h4b(h4, capsys, monkeypatch):
    def refuse(root, **kw):
        raise h4.HA.H4AuditRefused("REFUSED: not a clean run")

    monkeypatch.setattr(h4.HA, "assert_h4_preconditions", refuse)
    assert h4.main(["--part", "H4-B", "--baseline", "naive_coin", "--preflight"]) == 1
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert out["holds"] is False and "not a clean run" in out["why"][0]
    assert h4.main(["--part", "H4-B", "--preflight"]) == 1          # no baseline: refused, nothing run
    with pytest.raises(SystemExit) as e:
        h4.main(["--part", "H4-A", "--preflight"])
    assert e.value.code == 2


def test_h4b_preflight_changes_no_part():
    """The pre-flight is additive: `run_h4_b` is the commit's own, byte for byte, and `main` reaches `--preflight`'s
    branch before any part's."""
    import ast
    import subprocess as sp

    src = (ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8")
    old = sp.run(["git", "show", "eda7477:scripts/h4_rebaseline.py"], cwd=ROOT, capture_output=True,
                 text=True, encoding="utf-8")
    if old.returncode != 0:
        pytest.skip("the base commit is not in this clone")

    def fn(text, name):
        tree = ast.parse(text)
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        return ast.get_source_segment(text, node)

    # `run_h4_audit` left this list at Q-188e: its first real run found it read the adapter's BaselineReading wrongly,
    # and the fix changed it on purpose (its own tests: tests/test_h4_audit_stream.py)
    for name in ("run_h4_b", "build_bundle", "merge_h4_b_parts"):
        assert fn(src, name) == fn(old.stdout, name), name
    main = fn(src, "main")
    assert main.index("if args.preflight:") < main.index('if args.part == "H4-0":')

"""Q-237 (E-323 (3) B-1, m-6, m-8): the run-time guard of the vectorised Topstep path (`extended/topstep_audit.py`).

- **Refusing**: in a process with no named exemption (`tests/topstep_guard_probe.py`, pytest's variable removed from
  its environment), every way of reaching the fast path or its kernel -- a direct call, the private body, a bound
  alias, `functools.partial`, `getattr`, `sys.modules`, a dynamic import, a process pool's child, each kernel entry, a
  call inside an open audit but not through it, an audit run outside its `with` block, the tests' spec, a planted
  defect even through an audit, a mutant ledger, a kernel mutant -- refuses; a run through `Audit` under a declared
  spec runs and audits lanes.
- **The named exemptions, exactly**: pytest, the identity script and the bench (`exemption_of` on main files and
  environments); the bench only on synthetic fixtures (`bench_admits`: the tests' issued role in the tests' part, no
  bar-building module imported); the bench itself runs a synthetic fixture from the command line.
- **The sealed audit** (E-328 B2-1): under no exemption, every way of emptying an `Audit` refuses -- its share, least
  count, a counter or its spec stored; a subclass; the spec table replaced or a spec altered in place; a member
  replaced on the class, or past its seal; a fake open run or an open audit's run variable without its ticket; an
  exception swallowed around the block or a refusal caught inside it (the results then refused for good); the results
  read inside the block; the block closed by hand; the audit re-initialised. A clean run hands its results out only
  after its exit. The audits drawing the run's role read a history the run never reads (m2-2).
- **The pytest exemption needs pytest loaded** (E-328 m2-1): the variable alone, in a child that is not pytest's, is
  refused at run time; the main file needs `__main__.__file__` and `sys.argv[0]` to agree.
- **A difference under `values=False`** names a trade's row and column, never TB's law or exit (m2-6).
- **The pins** (m-6): the kernel refuses another llvmlite, as another numba.

Synthetic; no bar, no result. The probe and the bench run TB or the path for a few seconds each.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import types
from pathlib import Path

import pytest

from extended import three_way_seeds as S
from extended import topstep_audit as TA

ROOT = Path(__file__).resolve().parent.parent


def _env_without_pytest() -> dict:
    env = {k: v for k, v in os.environ.items() if k != "PYTEST_CURRENT_TEST"}
    env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    return env


@pytest.fixture(scope="module")
def probe() -> dict:
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "topstep_guard_probe.py")], capture_output=True,
                         text=True, timeout=900, cwd=str(ROOT), env=_env_without_pytest())
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


BYPASSES = ("direct simulate", "private body", "bound alias", "partial", "getattr", "sys.modules", "dynamic import",
            "pool map (a child process)", "kernel make", "kernel uniforms", "kernel walk", "kernel walk_ib",
            "tests spec outside pytest", "run outside the with block", "direct call inside an open audit",
            "planted defect through an audit", "mutant ledger", "kernel mutant")


#: E-328 B2-1: every way of emptying an Audit, each planted under no exemption
B2_1 = ("B2-1 share reassigned", "B2-1 least count reassigned", "B2-1 counter reassigned", "B2-1 subclass",
        "B2-1 spec replaced on the audit", "B2-1 spec replaced in the table", "B2-1 spec altered in place",
        "B2-1 member replaced on the class", "B2-1 member replaced past the seal", "B2-1 a fake open run",
        "B2-1 an open audit's run variable without its ticket", "B2-1 exception swallowed: results",
        "B2-1 refusal caught inside the block", "B2-1 results read inside the block",
        "B2-1 closed by hand inside the block", "B2-1 reinitialised inside the block")
#: Q-238: the fix check's m3-1 to m3-3 at run time, each planted under no exemption
M3 = ("m3-1 a function the audit calls replaced through its globals", "m3-2 the private body from a copied context",
      "m3-2 the kernel from a copied context", "m3-3 a refused re-entrant call caught inside the run")


@pytest.mark.parametrize("case", M3)
def test_the_fix_checks_minors_refuse_at_run_time(probe, case):
    assert probe[case] == "refused", (case, probe[case])


#: Q-238 fix round (the red team's m-2): each store into a lever job's TB side, under no exemption
M2 = ("m-2 survey_replay.simulate wrapped", "m-2 survey_replay.replay replaced",
      "m-2 levers_path.simulate_lockstep_path wrapped", "m-2 TB's replay replaced through survey_replay",
      "m-2 a LeverState method replaced")


@pytest.mark.parametrize("case", M2)
def test_a_store_into_the_lever_tb_side_refuses_the_audit(probe, case):
    assert probe[case] == "refused", (case, probe[case])


def test_a_lever_jobs_audit_runs_clean_before_and_after(probe):
    assert probe["m-2 a lever job's audit, clean"] == "ran", probe["m-2 a lever job's audit, clean"]
    assert probe["m-2 restored, clean again"] == "ran", probe["m-2 restored, clean again"]
    assert probe["m-2 the clean lever audit's result"]["audited"] >= 1
    assert probe["m-2 TB's replay restored"] is True


def test_the_m3_controls_are_not_vacuous(probe):
    """The capturing run itself is clean (its copy taken inside an admitted call), and the re-entrant call was made and
    refused before the audit failed."""
    assert probe["m3-2 the capturing run itself"] == "ran", probe["m3-2 the capturing run itself"]
    assert probe["m3-3 re-entrant calls refused"] >= 1, probe["m3-3 re-entrant calls refused"]


@pytest.mark.parametrize("case", B2_1)
def test_an_audit_cannot_be_emptied_by_its_caller(probe, case):
    assert probe[case] == "refused", (case, probe[case])


def test_a_swallowed_exception_leaves_no_clean_result(probe):
    assert probe["B2-1 exception swallowed: result"] is None
    assert probe["B2-1 exception swallowed: failed"] is True
    assert probe["B2-1 refusal caught inside the block: results"] == "refused"   # after its refused exit too


def test_the_probe_runs_under_no_exemption(probe):
    assert probe["exemption"] is None


@pytest.mark.parametrize("case", BYPASSES)
def test_every_bypass_is_refused_at_run_time(probe, case):
    assert probe[case] == "refused", (case, probe[case])


def test_a_run_through_the_audit_runs_and_audits_lanes(probe):
    assert probe["clean run through an audit"] == "ran", probe["clean run through an audit"]
    assert probe["clean audit result"]["audited"] >= 1
    assert probe["clean audit result"]["spec"] == "q237_identity_rate"
    assert probe["clean audit results"] == [32]          # handed out after the clean exit (E-328 B2-1)


def test_the_named_exemptions_are_exactly_three():
    assert TA.EXEMPTIONS == ("pytest", "identity", "bench")
    assert TA.exemption_of(str(ROOT / "scripts" / "topstep_fast_identity.py"), {}, {}) == "identity"
    assert TA.exemption_of(str(ROOT / "scripts" / "topstep_fast_bench.py"), {}, {}) == "bench"
    assert TA.exemption_of(str(ROOT / "scripts" / "h4_rebaseline.py"), {}, {}) is None
    assert TA.exemption_of(str(ROOT / "extended" / "topstep_runner.py"), {}, {}) is None
    assert TA.exemption_of(None, {}, {}) is None
    pyt = {"PYTEST_CURRENT_TEST": "t"}
    assert TA.exemption_of(None, pyt, {"_pytest": object()}) == "pytest"


def test_the_pytest_variable_alone_exempts_nothing():
    """E-328 m2-1: pytest's variable set in a shell or by a script, without pytest loaded, is no exemption (the planted
    control: the variable set, `_pytest` absent); nor is pytest loaded without its variable."""
    assert TA.exemption_of(None, {"PYTEST_CURRENT_TEST": "t"}, {}) is None
    assert TA.exemption_of(str(ROOT / "scripts" / "h4_rebaseline.py"), {"PYTEST_CURRENT_TEST": "t"}, {"json": 1}) is None
    assert TA.exemption_of(None, {}, {"_pytest": object()}) is None


def test_the_variable_set_in_a_script_outside_pytest_is_refused_at_run_time():
    """E-328 m2-1, executed: a child that is not pytest's, started with pytest's variable in its environment, is refused
    on the fast path (no exemption) -- the shell-exported form the scan cannot see."""
    code = ("import sys; sys.path.insert(0, r'%s'); sys.path.insert(0, r'%s')\n"
            "from extended import use_vendored_stage2; use_vendored_stage2()\n"
            "import topstep_fast_fixture as FX\n"
            "from extended import topstep_audit as TA\n"
            "import importlib\n"
            "TF2 = importlib.import_module('extended.' + 'topstep_fast')\n"
            "b, a, f = FX.job('base')\n"
            "print(TA.exemption(), '_pytest' in sys.modules)\n"
            "try:\n"
            "    TF2.simulate(b, a, f, 0, range(2), 5, seed=FX.SEED, part=FX.PART, history=1)\n"
            "    print('ran')\n"
            "except TA.GuardRefused:\n"
            "    print('refused')\n") % (ROOT, ROOT / "tests")
    env = dict(_env_without_pytest(), PYTEST_CURRENT_TEST="tests/x.py::t (call)")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600, cwd=str(ROOT),
                         env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    lines = out.stdout.strip().splitlines()
    assert lines[-2] == "None False" and lines[-1] == "refused", lines


def test_the_main_file_needs_main_and_argv_to_agree(monkeypatch):
    """E-328 m2-1: `__main__.__file__` spoofed to the identity script, `sys.argv[0]` not, exempts nothing; both
    agreeing does (what remains: a process that stores both -- the scan flags either store)."""
    ident = str(ROOT / "scripts" / "topstep_fast_identity.py")
    fake = types.SimpleNamespace(__file__=ident)
    monkeypatch.setitem(sys.modules, "__main__", fake)
    monkeypatch.setattr(sys, "argv", [str(ROOT / "scripts" / "other.py")])
    assert TA._main_file() is None
    monkeypatch.setattr(sys, "argv", [ident])
    assert TA._main_file() == str(Path(ident).resolve())
    monkeypatch.setattr(sys, "argv", ["-c"])
    assert TA._main_file() is None


def test_the_bench_is_limited_to_synthetic_fixtures():
    tests, part = S.issue("tests"), S.PARTS["tests"]
    assert TA.bench_admits(tests, part, {}) is None
    assert TA.bench_admits(S.issue("h4b_coins"), S.PARTS["H4-B"], {}) is not None      # a registered job's coin field
    assert TA.bench_admits(int(tests), part, {}) is not None                          # a literal, not the issued role
    assert TA.bench_admits(tests, S.PARTS["H4-B"], {}) is not None
    for m in ("h4_rebaseline", "customer_slices", "extended.search_cut"):
        assert TA.bench_admits(tests, part, {m: object()}) is not None, m


def test_the_bench_runs_a_synthetic_fixture_under_its_exemption():
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "topstep_fast_bench.py"), "--fast-only", "--variants",
                          "race", "--lanes", "3", "--scale", "4", "--horizons", "21"], capture_output=True, text=True,
                         timeout=900, cwd=str(ROOT), env=_env_without_pytest())
    assert out.returncode == 0, out.stderr[-3000:]
    lines = [json.loads(x) for x in out.stdout.strip().splitlines()]
    assert lines[-1].get("EXIT") == 0 and any("fast_s" in x for x in lines)


def test_the_kernel_refuses_another_llvmlite(monkeypatch):
    KN = pytest.importorskip("extended.topstep_kernel")
    pytest.importorskip("numba")
    monkeypatch.setitem(sys.modules, "numba", types.SimpleNamespace(__version__=KN.NUMBA_VERSION))
    monkeypatch.setitem(sys.modules, "llvmlite", types.SimpleNamespace(__version__="0.0.0"))
    with pytest.raises(KN.KernelMissing, match="llvmlite"):
        KN.require()
    monkeypatch.setitem(sys.modules, "llvmlite", None)
    with pytest.raises(KN.KernelMissing, match="llvmlite"):
        KN.require()


def test_a_difference_under_values_false_names_the_row_and_column_never_the_law_or_exit():
    """E-328 m2-6: under `values=False` a trade's difference is branched by its column and described by its row --
    never TB's law or exit code (the planted control: a booked outcome differing on a race row with an exit code)."""
    import numpy as np

    row = (3, 0, 0, 0, 100.0, 250.0, "race", 2, 2.0, 1.22)
    lane = {"trades": [row], "combines": [], "funded": [], "path": {}, "trades_by_day": np.zeros(2, np.int64),
            "active_funded": np.zeros(2, np.int64), "cash": np.zeros(2)}
    other = dict(lane, trades=[row[:5] + (-250.0,) + row[6:]])
    branch, where = TA.first_difference(other, lane, values=False)
    assert branch == "trades.out" and where == "row 0", (branch, where)
    assert "race" not in branch + where and "exit" not in branch + where and "250" not in branch + where
    branch_v, where_v = TA.first_difference(other, lane, values=True)
    assert branch_v == "trade law race exit 2" and "theirs" in where_v          # the tests' specs keep the values

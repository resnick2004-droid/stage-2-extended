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


def test_the_probe_runs_under_no_exemption(probe):
    assert probe["exemption"] is None


@pytest.mark.parametrize("case", BYPASSES)
def test_every_bypass_is_refused_at_run_time(probe, case):
    assert probe[case] == "refused", (case, probe[case])


def test_a_run_through_the_audit_runs_and_audits_lanes(probe):
    assert probe["clean run through an audit"] == "ran", probe["clean run through an audit"]
    assert probe["clean audit result"]["audited"] >= 1
    assert probe["clean audit result"]["spec"] == "q237_identity_rate"


def test_the_named_exemptions_are_exactly_three():
    assert TA.EXEMPTIONS == ("pytest", "identity", "bench")
    assert TA.exemption_of(str(ROOT / "scripts" / "topstep_fast_identity.py"), {}) == "identity"
    assert TA.exemption_of(str(ROOT / "scripts" / "topstep_fast_bench.py"), {}) == "bench"
    assert TA.exemption_of(str(ROOT / "scripts" / "h4_rebaseline.py"), {}) is None
    assert TA.exemption_of(str(ROOT / "extended" / "topstep_runner.py"), {}) is None
    assert TA.exemption_of(None, {}) is None
    assert TA.exemption_of(None, {"PYTEST_CURRENT_TEST": "t"}) == "pytest"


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

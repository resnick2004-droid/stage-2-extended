"""Q-238 (E-326 (3), E-330): the vectorised Topstep path widened to F-13's design options, its admission on synthetic
jobs (`tests/topstep_lever_checks.py`, its own process: both paths import the vendored engine). No bar, no result.

- **The lever fixtures** (`tests/topstep_lever_fixture.py`): F-13's shape (the room cap and stand-aside, `able`
  routing, the strict rule with the holding, the need-aware exits, the joint cap lifted, D-501's budget) with every
  lever off under the declared causal threshold and under D-318's log minimum, the consistency cap, A10's `stop` and
  `zero`, A12 at one and two reactivations, a reactivation refused for cash and lapsing, one in its lost account's own seat with the
  seats full, a waiting one refused for want of a free seat (`react_no_seat`, the red team's m-1), the hold queue
  past eight, and the stress arms: each equals F-13's replay (`survey_replay.simulate`) lane for lane at tolerance zero, numpy and numba;
  its declared branches fire on the reference's side; every compared branch count -- TB's counters and the lever
  path's own (`LEVER_PAIRS`) -- is equal.
- **The new logic mutants** (`topstep_fast.LOGIC_MUTANTS`, Q-238's) and **option mutants**: each changes some lane
  against the reference, with no exception (killed by the identity, not by a crash).
- **The refusals**: the expiry, the levers' seat and price keywords, a threshold without levers or levers without
  one, a reactivation without dates, A18's lock -- each by name; the room cap under another issued role runs with the
  causal threshold and refuses under the log minimum (E-323 m-5).
- **The coverage**: every `Levers` field is a row; the refused rows refuse by name.
- **The audit** runs F-13's replay as its TB side; a lever mutant through it is refused.
- **The evaluator switch** (`survey_fast.run_units`; the runner's closure holds no part of the fast path): the replay is the default; the fast evaluator, through the
  audit, equals the replay evaluator lane for lane on F-13's toy designs (every lever off, A10, A12); its records
  refuse (E-328 (4)(b)); A18's lock refuses by name.
- **The rate diagnostic's change**: the vectorised cents equal Python's `round(x, 2)` bit for bit.

The fixtures and the runner run TB and the engine for minutes: marked `slow`; the rest stay in the fast tier.
"""
from __future__ import annotations

import ast
import dataclasses
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ROOT / "tests" / "topstep_lever_checks.py"
sys.path.insert(0, str(ROOT / "tests"))


def _checks(*argv: str, timeout: int = 1500) -> dict:
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    out = subprocess.run([sys.executable, str(CHECKS), *argv], capture_output=True, text=True, timeout=timeout,
                         cwd=str(ROOT), env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def fx() -> dict:
    return _checks("fixtures", "numpy")


@pytest.fixture(scope="module")
def fx_numba() -> dict:
    pytest.importorskip("numba")
    return _checks("fixtures", "numba")


@pytest.fixture(scope="module")
def refused() -> dict:
    return _checks("refusals")


def _dict_keys(path: Path, name: str) -> list[str]:
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == name:
            return [k.value for k in node.value.keys]
    raise AssertionError(f"{name} not found in {path}")


def _fixture_names() -> list[str]:
    return _dict_keys(ROOT / "tests" / "topstep_lever_fixture.py", "LEVER_FIXTURES")


def _new_mutants() -> list[str]:
    names = _dict_keys(ROOT / "extended" / "topstep_fast.py", "LOGIC_MUTANTS")
    return names[names.index("house_trigger_before_arrivals"):]


# ------------------------------------------------------------------------------------------------ the fixtures


def _fixture_holds(res: dict, name: str) -> None:
    r = res["fixtures"][name]
    assert r["diff_lanes"] == 0, (name, r["diff_by_branch"], r["examples"])
    unfired = [b for b, k in r["must_fire"].items() if k == 0]
    assert not unfired, (name, "these declared branches never fired on the reference's side", unfired)
    unequal = {k: v for k, v in r["count_pairs"].items() if v[0] != v[1]}
    assert not unequal, (name, unequal)
    assert r["derived_equal"], name


@pytest.mark.slow
@pytest.mark.parametrize("name", _fixture_names())
def test_each_lever_fixture_equals_f13s_replay_with_every_branch_count_equal(fx, name):
    _fixture_holds(fx, name)


@pytest.mark.slow
@pytest.mark.parametrize("name", _fixture_names())
def test_each_lever_fixture_equals_f13s_replay_on_the_compiled_kernel(fx_numba, name):
    _fixture_holds(fx_numba, name)


@pytest.mark.slow
@pytest.mark.parametrize("name", _new_mutants())
def test_each_new_logic_mutant_is_killed_by_the_identity(fx, name):
    rec = fx["mutants"][name]
    assert rec["error"] is None, (name, rec["error"])
    assert any(v > 0 for v in rec["fixtures"].values()), (name, rec["fixtures"])


@pytest.mark.slow
def test_each_option_mutant_is_killed_by_the_identity(fx):
    for name, rec in fx["option_mutants"].items():
        assert rec["error"] is None, (name, rec["error"])
        assert any(v > 0 for v in rec["fixtures"].values()), (name, rec["fixtures"])


def test_every_new_mutant_has_its_fixtures():
    src = (ROOT / "tests" / "topstep_lever_checks.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    keys = None
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "MUTANT_FIXTURES":
            keys = [k.value for k in node.value.keys]
    assert keys is not None and sorted(keys) == sorted(_new_mutants()), (keys, _new_mutants())


def test_the_lever_fixtures_cover_each_new_branch():
    """Every lever and threshold the widened path adds is held by a fixture: A10's two rules, A12 at one and two, a
    reactivation's cash, seat and lapse, the causal threshold and D-318's log minimum, a stress arm."""
    import re

    src = (ROOT / "tests" / "topstep_lever_fixture.py").read_text(encoding="utf-8")
    for needle in ('"A10": "house_stop"', '"A10": "house_zero"', '"A12": 1', '"A12": 2', "min_rpc=VENDORED",
                   "min_rpc=CAUSAL", 'arm="worse"', 'arm="missed"', "reactivations_refused_cash",
                   '"reactivations_refused_seat"',
                   "max_concurrent_accounts=1", 'seat_frees="same_evening"'):
        assert needle in src, needle
    assert re.search(r"CAUSAL = 12\.5", src)


# ------------------------------------------------------------------------------------------------ the refusals


REFUSALS = ("levers.expiry", "levers.max_concurrent_combines", "levers.stop_buying_when_queued", "levers.subscription",
            "levers.activation", "levers.lift_joint_cap", "min_rpc without levers", "levers without min_rpc",
            "min_rpc a label", "min_rpc not positive", "reactivation without dates", "levers not a Levers",
            "A18 lock (path.funded_account_cls)", "room cap, another role, log minimum",
            "room cap, another role, log minimum (tests role)", "room cap, another role, a bare number",
            "room cap, another role, a bare number (tests role)", "room cap, another role, the log's least stop",
            "room cap, another role, the log's least stop (tests role)")


@pytest.mark.parametrize("case", REFUSALS)
def test_each_option_outside_the_widened_path_refuses_by_name(refused, case):
    assert refused[case] == "refused-by-name", (case, refused[case])


def test_the_room_cap_runs_under_another_role_with_the_causal_threshold(refused):
    """m-6: F-13's own coin role (and the survey's tests role) runs under a declared rule's threshold; m-7: only a
    `survey_runner.CausalThreshold` made by a declared rule opens the gate (a bare number refuses, above)."""
    assert refused["declared threshold's type"] == "CausalThreshold"
    assert refused["room cap, another role, causal"] == "ran", refused["room cap, another role, causal"]
    assert refused["room cap, another role, causal (tests role)"] == "ran"
    assert refused["a CausalThreshold made by hand"] == "refused"
    assert refused["counters off ran"] == "ran", refused["counters off ran"]


def test_every_levers_field_is_a_coverage_row(refused):
    cov = refused["coverage"]
    assert cov["levers_missing"] == [], cov["levers_missing"]
    assert cov["tb_rows"] is True
    refused_rows = set(cov["levers_refused_rows"])
    assert refused_rows <= {c for c in REFUSALS if c.startswith("levers.")}, refused_rows
    # m-7: only a declared rule's CausalThreshold opens the gate -- a bare number, D-318's label, no levers, a bool do not
    assert cov["causal_threshold"] == [True, False, False, False, False], cov["causal_threshold"]


# ------------------------------------------------------------------------------------------------ the audit, the runner


@pytest.mark.slow
def test_the_audit_runs_f13s_replay_as_its_tb_side_and_refuses_a_lever_mutant():
    res = _checks("audit")
    for name in ("react_one", "house_stop"):
        assert res[f"{name} clean"]["audited"] >= 2, res
        assert res[f"{name} results"] == [12], res
    assert res["react_one mutant reactivation_fee_free"] == "refused", res
    assert res["house_stop mutant house_purchase_ignored"] == "refused", res


@pytest.mark.slow
def test_the_fast_evaluator_equals_the_replay_evaluator_on_f13s_toy_designs():
    res = _checks("runner")
    assert res["default"] == "replay" and res["evaluators"] == ["replay", "fast"]
    assert res["runner_imports_no_fast_path"] is True
    assert res["make_runner default"] == "replay"
    assert res["fast without its audit spec"] == "refused"
    for label in ("off", "A10 house_stop", "A10 house_zero", "A12 one", "A12 two"):
        r = res[label]
        assert "refused" not in r, (label, r)                       # a difference from the replay refuses the audit
        assert r["lanes"] == 9 and r["audited"] == 9, (label, r)    # share one: every lane compared by the audit
        assert r["trades"] == r["replay_trades"] > 0 and r["taken_checked"] == r["trades"], (label, r)
        assert r["records_sealed"] == "refused" and r["lanes_sealed"] == "refused", (label, r)
    assert res["off"]["reactivated_replay"] == 0 == res["off"]["reactivated_fast"]
    # not vacuous: A12 reactivates accounts (on both sides alike), and A10's rules act
    for label in ("A12 one", "A12 two"):
        assert res[label]["reactivated_fast"] == res[label]["reactivated_replay"] > 0, res[label]
    assert res["A10 house_stop"]["house_triggered_fast"] > 0 and res["A10 house_zero"]["house_triggered_fast"] > 0
    assert res["A10 house_stop"]["trades"] != res["off"]["trades"]
    assert res["A18 lock on the fast evaluator"] == "refused-by-name", res["A18 lock on the fast evaluator"]


def test_the_replay_stays_the_default_evaluator(refused):
    ev = refused["evaluator"]
    assert ev["default"] == "replay" and ev["evaluators"] == ["replay", "fast"]
    assert ev["unknown evaluator"] == "refused" and ev["replay with an audit spec"] == "refused"
    assert ev["fast without an audit spec"] == "refused" and ev["fast with another keyword"] == "refused"


# ------------------------------------------------------------------------------------------------ the cents


def test_the_vectorised_cents_equal_pythons_round_bit_for_bit():
    res = _checks("cents")
    assert res["differ"] == 0, res["first"]
    assert res["n"] > 900000 and res["shape_kept"]


# ------------------------------------------------------------------------------------------------ the real-bar identity


def _identity_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("q238_levers_identity_light",
                                                  ROOT / "identity" / "topstep_fast_levers_identity.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_real_bar_identity_compares_every_lane_on_lanes_the_survey_never_reads():
    """The heavy script's light parts (it is not run here): its audit spec is declared at share one (every lane
    compared, not a sample), and its seed indices lie outside every range the survey reads."""
    from extended import survey_seeds as SVS
    from extended import topstep_seeds as TS

    m = _identity_module()
    sp = TS.declared(TS.spec(m.AUDIT_SPEC))
    assert sp.share == 1.0 and not sp.tests_only and sp.role == "q237_audit"
    m.check_seeds()
    assert all(not (lo <= c <= hi) for c in m.IDENTITY_SEEDS for lo, hi in SVS.INDEX_RANGES.values())
    scr = SVS.screen_range(int(SVS.SCREEN_SEED_COUNT[1]))
    assert not set(m.IDENTITY_SEEDS) & set(scr)
    assert {"A10_stop", "A10_zero", "A12_1", "A12_2", "off"} <= set(m.VARIANTS)
    assert set(m.STRESS) <= set(m.VARIANTS)
    # m-4: the real-bar identities' own role, never the survey's reading role
    seed, part = m.coin()
    assert getattr(seed, "role", None) == SVS.IDENTITY_ROLE and part == SVS.PARTS["SV-I"]
    # m-3: every variant declares the branches its lever must fire; a variant whose lever never acted is vacuous
    assert set(m.REQUIRED) == set(m.VARIANTS)
    assert m.acted("A12_1", {"combine room capped": 3, "reactivation: an eligible loss": 2}) == ["reactivation"]
    assert m.acted("A12_1", {"combine room capped": 3, "reactivation: an eligible loss": 2, "reactivation": 1}) == []
    assert m.acted("A10_zero", {"combine room capped": 1, "house money triggered": 1}) != []
    assert m.acted("off", {}) == ["combine room capped"]

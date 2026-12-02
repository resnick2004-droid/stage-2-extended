"""Q-235 (text 4's costing, the operator's directive of 2026-12-01): `docs/plans/H3D_COSTING_TRIMMED_2026-12-01.py`'s
arithmetic, each check with a planted control. No run, no bar, no outcome; fast.

- the lane-sessions a seed equal a brute-force count over every start (a dropped horizon or gate changes it);
- the size rule's n holds the union rule over [n, 2n] and n - 1 does not (a margin of zero refuses);
- the price is linear in the rate and the workers, and the affordable n and the break-even rate agree;
- E-320 (4)'s worker count (cores less two; free memory less 2 GB over the peak);
- the rate log is read by key and refused unless the run ended HOLDS with its rate done (m-3).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "docs" / "plans" / "H3D_COSTING_TRIMMED_2026-12-01.py"


@pytest.fixture(scope="module")
def C():
    spec = importlib.util.spec_from_file_location("h3d_costing_trimmed_for_test", PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _brute(n: int, horizons, gate) -> int:
    hs = sorted(horizons)
    total = 0
    for s in range(n):
        left = n - s
        done = [h for h in hs if h <= left]
        if not done:
            continue
        run = max(done)
        if gate and gate <= left:
            run = gate
        total += run
    return total


def test_lane_sessions_equal_a_brute_force_count(C) -> None:
    for n in (63, 200, 600, 700):
        assert C.lane_sessions_per_seed(n) == _brute(n, C.wave42.HORIZONS, C.TS.H_GATE)
        assert C.lane_sessions_per_seed(n, gate=None) == _brute(n, C.wave42.HORIZONS, None)
    # planted: a dropped horizon or the gate left out changes the count where they bind
    n = 700
    assert C.lane_sessions_per_seed(n, horizons=sorted(C.wave42.HORIZONS)[:-1]) != C.lane_sessions_per_seed(n)
    assert C.lane_sessions_per_seed(n, gate=None) != C.lane_sessions_per_seed(n)


def test_the_size_holds_the_union_rule_and_is_least(C) -> None:
    for conf in C.CONFS:
        for m in C.MARGINS:
            n = C.least_histories(m, conf)
            p = C.PI + m
            assert n >= C.FLOOR
            assert all(C.joint_union(k, p, conf) >= C.PROB for k in range(n, C.HOLD * n + 1))
            assert n == C.FLOOR or not all(C.joint_union(k, p, conf) >= C.PROB for k in range(n - 1, C.HOLD * (n - 1) + 1))
    # planted: at a margin of zero a line at pi* passes the bound with at most 1 - conf, so no size meets the rule
    with pytest.raises(ValueError):
        C.least_histories(0.0, 0.95, cap=400)


def test_a_line_at_pi_star_passes_at_most_its_level(C) -> None:
    for conf in C.CONFS:
        for n in (200, 213, 565):
            assert C.line_pass_prob(n, C.PI, conf) <= 1 - conf + 1e-12


def test_the_price_is_linear_and_the_break_even_agrees(C) -> None:
    su, ss = C.lane_sessions_per_seed(C.weekdays(C.HELD_OUT)), C.lane_sessions_per_seed(C.weekdays(C.SEARCH), gate=None)
    tot = sum(C.parts(200, su, ss).values())
    assert C.wall_hours(tot, 10.0, 5) == pytest.approx(2 * C.wall_hours(tot, 10.0, 10))
    assert C.wall_hours(tot, 20.0, 10) == pytest.approx(2 * C.wall_hours(tot, 10.0, 10))
    c = C.break_even_rate(200, 10, su, ss)
    assert C.wall_hours(tot, c, 10) == pytest.approx(C.PLAN_FRACTION * C.CAP_HOURS)
    assert C.affordable(c * 0.999, 10, su, ss) >= 200 > C.affordable(c * 1.01, 10, su, ss)
    # planted: a part left out of the price makes the break-even rate too generous
    full = C.parts(200, su, ss)
    assert C.PLAN_FRACTION * C.CAP_HOURS * 10 * 3.6e9 / (tot - full["P3 calibration"]) > c


def test_workers_follow_e320(C) -> None:
    assert C.workers_by_e320(free_gb=14.0, peak_mb=500.0, physical_cores=12) == 10      # the cores bind
    assert C.workers_by_e320(free_gb=4.0, peak_mb=500.0, physical_cores=12) == 4        # the memory binds
    assert C.workers_by_e320(free_gb=2.4, peak_mb=500.0, physical_cores=12) == 0        # below the margin: none


def _log(exit_identity="HOLDS", exit_rate="done", rates=((12.0, 300.0), (30.0, 410.0)), summary_peak=450.0) -> list:
    out = [json.dumps({"stage": "summary", "identity": exit_identity, "worker_peaks_mb": {"1": summary_peak}})]
    for i, (c, pk) in enumerate(rates):
        out.append(json.dumps({"baseline": f"b{i}", "stage": "rate", "fast_us_lane_session": c, "peak_mb": pk}))
    out.append(json.dumps({"stage": "EXIT", "identity": exit_identity, "rate": exit_rate}))
    return out


def test_the_rate_log_is_read_by_key(C) -> None:
    got = C.read_rate_log(_log())
    assert got["c_us"] == 30.0 and got["peak_mb"] == 450.0 and got["baselines"] == ["b0", "b1"]


def test_the_rate_log_is_refused_unless_it_holds_with_its_rate_done(C) -> None:
    with pytest.raises(C.CostingRefused):
        C.read_rate_log(_log(exit_identity="DIFFERS"))
    with pytest.raises(C.CostingRefused):
        C.read_rate_log(_log(exit_rate="REFUSED"))
    with pytest.raises(C.CostingRefused):
        C.read_rate_log(_log(rates=()))
    with pytest.raises(C.CostingRefused):
        C.read_rate_log(_log()[:-1])                                     # no EXIT line: the run did not end


def test_the_report_prints_from_declared_constants(C) -> None:
    out = C.report()
    assert "break-even rate" in out and "affords" in out and f"cap {C.CAP_HOURS} h" in out
    assert C.S2_ARMS == 6 and C.POWER_LINES == 2

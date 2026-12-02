"""Q-235 text 4's plan (the operator's question of 2026-12-01; E-326 (1)-(2), E-330 (4)):
`docs/plans/H3D_REDESIGN_COSTING_2026-12-01.py`'s arithmetic and exact normal integrals, each check with a control that
can fail. No run, no bar, no outcome; the Monte Carlo controls draw only from the tests' role (`three_way_seeds`'
`tests` seed, the `test` key kind at the `power` test id, replicates `MC_REPLICATES`), synthetic normals only.

- the strided lane-sessions equal an independent count, and stride 1 equals the trimmed costing's;
- R0's history price is its arms' sum (E-015's arm folded into the best's; the gate tail on the gated arms only);
- D1 by construction keeps every pooled count's n at the draft's ratio and floor;
- the rate model recovers a planted c_inf + o / L, is anchored at the measured rate, and refuses a one-point bench;
- the curtailment's thresholds hold the declared per-history errors and are the least that do; the closed forms
  equal a seeded Monte Carlo; the curtailed rate lies within the errors of the true one;
- the capped line's pass probability reduces to a binomial when nothing binds, and the cap only lowers it; at true
  power pi* the line read at pi* + EPS_PASS passes with at most 0.05 (the false pass kept);
- the price is linear, the affordable extensions agree with the budget, R2 fits by the same arithmetic it prints.
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "docs" / "plans" / "H3D_REDESIGN_COSTING_2026-12-01.py"
MC_REPLICATES = (300, 301, 302)      # the tests' role, `power` test id: this file's replicates, used nowhere else


@pytest.fixture(scope="module")
def R():
    spec = importlib.util.spec_from_file_location("h3d_redesign_costing_for_test", PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rng(replicate: int) -> np.random.Generator:
    from extended import three_way_keys as K
    from extended import three_way_seeds as S

    assert replicate in MC_REPLICATES
    return np.random.default_rng(K.seed_key(S.issue("tests"), "test", test=S.TEST_IDS["power"], replicate=replicate))


def _brute(n: int, stride: int, horizons, gate) -> int:
    total = 0
    s = 0
    while s < n:
        left = n - s
        run = 0
        for h in horizons:
            if h <= left and h > run:
                run = h
        if run and gate and gate <= left:
            run = gate
        total += run
        s += stride
    return total


def test_strided_lane_sessions_equal_an_independent_count(R) -> None:
    for n in (63, 300, 663, 1042):
        assert R.lane_sessions_strided(n) == R.T.lane_sessions_per_seed(n)
        assert R.lane_sessions_strided(n, gate=None) == R.T.lane_sessions_per_seed(n, gate=None)
        for st in (5, 7, 21):
            for g in (R.TS.H_GATE, None):
                assert R.lane_sessions_strided(n, st, gate=g) == _brute(n, st, R.wave42.HORIZONS, g)
    # planted: a stride changes the count where starts exist to drop
    assert R.lane_sessions_strided(663, 21) < R.lane_sessions_strided(663, 5) < R.lane_sessions_strided(663)


def test_r0_history_price_is_its_arms(R) -> None:
    sh = R.shapes()
    assert R.ARMS_GATED + R.ARMS_UNGATED == len(R.wave42.BASELINES) + 1      # P3 and the four baselines
    fj = R.full_j_history(sh)
    assert fj == R.J * (2 * sh["su_g"] + (len(R.wave42.BASELINES) - 1) * sh["su_ng"])
    assert sh["su_ng"] < sh["su_g"]                                          # the gate tail is real
    trimmed = R.T.S2_ARMS * R.J * sh["su_g"]
    # planted: the E-015 arm put back and every arm gated is the trimmed costing's history
    assert fj + R.J * sh["su_g"] + R.ARMS_UNGATED * R.J * (sh["su_g"] - sh["su_ng"]) == trimmed
    p = R.parts_r0(200, sh)
    assert p["D3 S2 arms (R0)"] == 200 * fj


def test_d1_by_construction_keeps_every_count(R) -> None:
    anti, disj = R.d1_tests_per_history()
    assert R.D.D1_R_CLASS * min(anti, disj) >= R.D.D1_N_MIN
    assert R.D1_M_PLAN * R.D.J_PRIME == R.D.D1_M * R.D1_JPRIME_PLAN               # the draft's tests a history kept
    # planted: halving M alone breaks the floor
    assert R.D.D1_R_CLASS * (R.D1_M_PLAN // 2 // 2 // R.D1_JPRIME_PLAN) < R.D.D1_N_MIN


def test_the_rate_model(R) -> None:
    pts = [(L, 40.0 + 9000.0 / L) for L in (32, 128, 512, 2048)]
    ci, o = R.fit_rate(pts)
    assert ci == pytest.approx(40.0) and o == pytest.approx(9000.0)
    share = R.overhead_share(ci, o, 128)
    assert R.rate_at(110.0, 128, share, 128) == pytest.approx(110.0)
    for L in (512, 4096):
        assert R.rate_at(110.0, 128, share, L) == pytest.approx(110.0 * (ci + o / L) / (ci + o / 128))
    assert R.rate_at(110.0, 128, 0.0, 4096) == 110.0                          # no overhead: flat
    cs = [R.rate_at(110.0, 128, 0.9, L) for L in R.LANES_GRID]
    assert all(a >= b for a, b in zip(cs, cs[1:]))
    with pytest.raises(R.BenchRefused):
        R.fit_rate([(128, 50.0), (128, 51.0)])
    lines = [json.dumps({"variant": "base", "scale_lanes": L, "fast_us_lane_session": c, "peak_mb": 300 + L / 8})
             for L, c in pts] + ["not json", json.dumps({"variant": "base", "fast_s": 1.0})]
    got = R.read_bench(lines)
    assert len(got["rate"]) == 4 and len(got["peak"]) == 4
    assert R.peak_at(got["peak"], 2000.0, 128, 4096) == pytest.approx(2000.0 + (4096 - 128) / 8)
    assert R.peak_at([], 2000.0, 128, 4096) == 2000.0
    with pytest.raises(R.BenchRefused):
        R.read_bench(lines[:1])


@pytest.mark.parametrize("j1", [64, 250])
def test_thresholds_hold_their_errors_and_are_least(R, j1: int) -> None:
    f = j1 / R.J
    for side, eps, err in (("pass", R.EPS_PASS, R.pass_error), ("fail", R.EPS_FAIL, R.fail_error)):
        k = R.threshold(f, eps, side)
        assert R.worst_error(err, f, k) <= eps + 1e-6
        assert R.worst_error(err, f, k - 0.05) > eps                            # least: a looser k breaks it


def test_the_closed_forms_equal_a_seeded_monte_carlo(R) -> None:
    rng = _rng(MC_REPLICATES[0])
    f, n_mc = 125 / R.J, 400_000
    kp, kf = R.threshold(f, R.EPS_PASS, "pass"), R.threshold(f, R.EPS_FAIL, "fail")
    tp, tf = kp * math.sqrt((1 - f) / f), kf * math.sqrt((1 - f) / f)
    # one history at the pass side's worst z: A ~ N(z, 1/f), T = f A + (1 - f) B, B ~ N(z, 1/(1 - f))
    z = max(R.Z_GRID, key=lambda x: R.pass_error(float(x), f, kp))
    A = rng.normal(z, math.sqrt(1 / f), n_mc)
    T = f * A + (1 - f) * rng.normal(z, math.sqrt(1 / (1 - f)), n_mc)
    mc = float(((A >= tp) & (T < 0)).mean())
    se = math.sqrt(mc * (1 - mc) / n_mc)
    assert abs(mc - R.pass_error(float(z), f, kp)) < 5 * se + 1e-4
    # across histories, z ~ N(m, v^2)
    rng = _rng(MC_REPLICATES[1])
    v = 4.0
    m = R.m_for_power(R.PI + R.MARGIN, v)
    pop = R.curtail_population(m, v, f, kp, kf)
    zh = rng.normal(m, v, n_mc)
    A = rng.normal(zh, math.sqrt(1 / f))
    T = f * A + (1 - f) * rng.normal(zh, math.sqrt(1 / (1 - f)))
    und = (A > -tf) & (A < tp)
    for key, val in (("a", (A >= tp).mean()), ("b", (A <= -tf).mean()), ("q", und.mean()), ("p", (T >= 0).mean()),
                     ("r", (T[und] >= 0).mean())):
        assert abs(pop[key] - float(val)) < 0.005, key
    # planted: the wrong covariance (the pilot independent of the full statistic) misses the Monte Carlo's r
    wrong = R._bvn(tp - m, -m, v * v + 1 / f, v * v + 1, 0.0)
    right = R._bvn(tp - m, -m, v * v + 1 / f, v * v + 1, v * v + 1)
    assert abs(wrong - right) > 0.01


def test_the_curtailed_rate_lies_within_its_errors(R) -> None:
    for j1 in (64, 500):
        f = j1 / R.J
        kp, kf = R.threshold(f, R.EPS_PASS, "pass"), R.threshold(f, R.EPS_FAIL, "fail")
        for v in R.V_GRID:
            for p in (R.PI, R.PI + R.MARGIN):
                pop = R.curtail_population(R.m_for_power(p, v), v, f, kp, kf)
                assert pop["p"] == pytest.approx(p, abs=1e-9)
                assert pop["p"] - R.EPS_FAIL - 1e-6 <= pop["curtailed"] <= pop["p"] + R.EPS_PASS + 1e-6


def test_the_capped_line(R) -> None:
    n = 200
    target = R.PI + R.EPS_PASS
    c = R.passing_count(n, target)
    pop = {"a": 0.6, "b": 0.1, "q": 0.3, "r": 0.7}
    full = R.line_pass_prob_r1(n, n, pop, target)
    assert full == pytest.approx(float(stats.binom.sf(c - 1, n, 0.6 + 0.3 * 0.7)), abs=1e-9)   # thinning, exact
    assert R.line_pass_prob_r1(n, 0, pop, target) < R.line_pass_prob_r1(n, 30, pop, target) <= full
    none = {"a": 0.85, "b": 0.15, "q": 0.0, "r": 0.0}
    assert R.line_pass_prob_r1(n, 0, none, target) == pytest.approx(float(stats.binom.sf(c - 1, n, 0.85)), abs=1e-9)


def test_the_false_pass_is_kept_at_pi_star(R) -> None:
    n = R.T.least_histories(R.MARGIN, R.T.CONFS[0])
    for j1 in (64, 250):
        f = j1 / R.J
        kp, kf = R.threshold(f, R.EPS_PASS, "pass"), R.threshold(f, R.EPS_FAIL, "fail")
        for v in (0.5, 4.0, 16.0):
            pop = R.curtail_population(R.m_for_power(R.PI, v), v, f, kp, kf)
            assert R.line_pass_prob_r1(n, n, pop, R.PI + R.EPS_PASS) <= 0.05
    # planted: read at pi* alone, a curtailed line whose recorded passes run EPS_PASS high can pass more often
    hi = {"a": R.PI + R.EPS_PASS, "b": 1 - R.PI - R.EPS_PASS, "q": 0.0, "r": 0.0}
    assert R.line_pass_prob_r1(n, n, hi, R.PI) > R.line_pass_prob_r1(n, n, hi, R.PI + R.EPS_PASS)


def test_the_price(R) -> None:
    sh = R.shapes()
    n, j1 = 200, 125
    tot = sum(R.parts_r1(n, j1, 40, sh).values())
    assert R.T.wall_hours(tot, 20.0, 5) == pytest.approx(2 * R.T.wall_hours(tot, 20.0, 10))
    budget_h = R.T.PLAN_FRACTION * R.T.CAP_HOURS
    for c, w in ((2.0, 10), (5.0, 4), (50.0, 10)):
        nx = R.affordable_extensions(n, j1, sh, c, w)
        if nx >= 0:
            assert R.T.wall_hours(sum(R.parts_r1(n, j1, nx, sh).values()), c, w) <= budget_h + 1e-9
            assert R.T.wall_hours(sum(R.parts_r1(n, j1, nx + 1, sh).values()), c, w) > budget_h
    r0 = sum(R.parts_r0(n, sh).values())
    c_be = R.T.PLAN_FRACTION * R.T.CAP_HOURS * 10 * 3.6e9 / r0
    assert R.missing_factor(r0, c_be, 10) == pytest.approx(1.0)
    # R1 with every history extended is R0 (the pilot nests in the full run)
    assert sum(R.parts_r1(n, j1, n, sh).values()) == pytest.approx(r0)
    r2 = R.parts_r2(sh)
    assert r2["S2 baseline check (R2)"] == R.R2_HISTORIES * R.R2_SEEDS * len(R.wave42.BASELINES) * sh["su_r2"]


def test_the_floor_and_the_unfloored_rule(R) -> None:
    n = R.least_histories_unfloored(R.MARGIN, 0.95)
    p = R.PI + R.MARGIN
    assert all(R.T.joint_union(m, p, 0.95) >= R.T.PROB for m in range(n, 2 * n + 1))
    assert not all(R.T.joint_union(m, p, 0.95) >= R.T.PROB for m in range(n - 1, 2 * (n - 1) + 1))
    assert n <= R.T.least_histories(R.MARGIN, 0.95)


def test_the_report_reads_by_key(R, tmp_path: Path) -> None:
    log = tmp_path / "rate.log"
    rows = [{"stage": "summary", "identity": "HOLDS", "worker_peaks_mb": {"1": 900.0}},
            {"baseline": "b0", "stage": "rate", "lanes": 128, "fast_us_lane_session": 30.0, "peak_mb": 800.0},
            {"stage": "EXIT", "identity": "HOLDS", "rate": "done"}]
    log.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    bench = tmp_path / "bench.log"
    bench.write_text("\n".join(json.dumps({"scale_lanes": L, "fast_us_lane_session": 5.0 + 800.0 / L,
                                           "peak_mb": 200 + L / 16}) for L in (64, 1024)), encoding="utf-8")
    assert R.main(["--rate-log", str(log), "--free-gb", "12", "--bench-log", str(bench)]) == 0
    with pytest.raises(R.T.CostingRefused):
        bad = tmp_path / "bad.log"
        bad.write_text("\n".join(json.dumps(r) for r in rows[:-1]), encoding="utf-8")
        R.main(["--rate-log", str(bad), "--free-gb", "12"])

"""Q-233's check script (`scripts/q233_h3a_twin_check.py`): each check holds on the real code and fails on a planted
defect (a positive control a check).

**Seeds (B-3):** every draw here is the tests' seed in the tests' part on a tiny S1 toy; H3-A's declared roles are
never drawn here (the declaration's seed table is parsed and compared with `issue`, nothing drawn). No bar, no file
written outside pytest's temporary folder, no result read.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from extended import three_way_fastkeys as F
from extended import three_way_h3a as H
from extended import three_way_journey as J
from extended import three_way_keys as K
from extended import three_way_s1 as S1
from extended import three_way_seeds as S
from scripts import h3a_run as HR
from scripts import q233_h3a_twin_check as Q

TP = S.PARTS["tests"]
SEED = S.issue("tests")
#: a toy with R-10 walks on most windows (a short time limit) and races
TOY = S1.S1Params(n_sessions=30, vol_mean=6.0, phi=0.9, vol_sd=0.15, regime_amp=0.2, rate=1.5, rate_beta=1.0,
                  hold_mean=30.0, hold_stop=40.0, time_limit=40.0)
STARTS, HORIZON = (0, 1), 10
SEEDS = tuple(range(8))
RULES = H.TOY_RULES_EXACT


@pytest.fixture(scope="module")
def sched():
    hist = S1.generate(SEED, TP, 0, TOY)
    sc = S1.schedule(H.A1_DESIGN, hist)
    laws = {t.law for t in sc.trades if t.session < STARTS[-1] + HORIZON}
    assert laws == {"race", "walk"}, laws                   # the toy exercises both draw kinds
    return sc


def test_the_twin_arithmetic_is_exact_on_the_grid() -> None:
    r = Q.float_identity(5000)
    assert r["indices"] == 5010 and r["mismatches"] == 0 and r["sum_not_one"] == 0 and not r["a_half_on_the_grid"]
    assert len(set(Q.weyl_indices(5000, 2 ** 52).tolist())) == 5000


def test_the_superset_check_holds_and_catches_a_reader_that_ignores_the_twin_or_one_bit(sched) -> None:
    ok = Q.superset_complement(SEED, TP, 0, sched, STARTS, HORIZON, SEEDS)
    assert ok["ok"] and ok["race_keys"] > 0 and ok["walk_keys"] > 0 and ok["mismatching_keys"] == 0

    def no_twin(seed, part, history, sid, start, moment, kind, n=1, twin=False, und="NQ", first=0):
        return F.coin_uniforms(seed, part, history, sid, start, moment, kind, n, False, und, first)

    bad = Q.superset_complement(SEED, TP, 0, sched, STARTS, HORIZON, SEEDS, twin_reader=no_twin)
    assert not bad["ok"] and bad["mismatching_keys"] == ok["race_keys"] + ok["walk_keys"]

    def one_bit(seed, part, history, sid, start, moment, kind, n=1, twin=False, und="NQ", first=0):
        out = F.coin_uniforms(seed, part, history, sid, start, moment, kind, n, twin, und, first)
        if kind == K.WALK and first == 0 and start == STARTS[-1]:   # the last uniform of one lane's walk read
            hit = np.flatnonzero(np.asarray(sid) == SEEDS[3])
            if hit.size:
                out = out.copy()
                out.view(np.uint64)[hit[0], -1] ^= np.uint64(1)
        return out

    one = Q.superset_complement(SEED, TP, 0, sched, STARTS, HORIZON, SEEDS, twin_reader=one_bit)
    walks_at_last = sum(1 for _, k, _ in Q.key_bounds(sched, STARTS[-1], HORIZON) if k == K.WALK)
    assert not one["ok"] and one["mismatching_keys"] == walks_at_last >= 1


def test_the_numpy_philox_leg_holds(sched) -> None:
    r = Q.numpy_philox_sample(SEED, TP, 0, sched, STARTS, HORIZON, SEEDS, 20)
    assert r["ok"] and r["walk_keys"] >= 1 and r["base_mismatches"] == r["twin_mismatches"] == 0


def _ins(sched, **kw):
    args = dict(seed=SEED, part=TP, history=0, starts=STARTS, seed_indices=SEEDS, horizon=HORIZON,
                block_sessions=TOY.n_sessions, budget=H.BUDGET, philox_cap=20)
    args.update(kw)
    return Q.instrumented_reads(sched, RULES, **args)


def test_the_instrumented_journey_holds_and_catches_planted_twin_defects(sched) -> None:
    ok = _ins(sched)
    assert ok["ok"], ok
    assert ok["twin"]["draw_kinds"] == [K.RACE, K.WALK] and ok["twin"]["numpy_philox_checked"] > 0
    # (a) a twin arm that is not the twin
    a = _ins(sched, twin_arm=J.ArmSpec())
    assert not a["ok"] and a["twin"]["defects"]["flag"] > 0
    # (b) the walk's reads bypassing the twin inside the journey (the flag dropped before the logged reader)
    real = F.coin_uniforms

    def sim_walk_untwinned(*args, **kw):
        logged = F.coin_uniforms

        def bad(seed, part, history, sid, start, moment, kind, n=1, twin=False, und="NQ", first=0):
            return logged(seed, part, history, sid, start, moment, kind, n, twin and kind != K.WALK, und, first)

        F.coin_uniforms = bad
        try:
            return J.simulate(*args, **kw)
        finally:
            F.coin_uniforms = logged

    b = _ins(sched, simulate=sim_walk_untwinned)
    assert not b["ok"] and b["twin"]["defects"]["flag"] > 0 and b["base"]["ok"]
    assert F.coin_uniforms is real

    # (c) a wrong complement inside the generator, below the logged reader (the flag passed through)
    def wrong(seed, part, history, sid, start, moment, kind, n=1, twin=False, und="NQ", first=0):
        out = real(seed, part, history, sid, start, moment, kind, n, False, und, first)
        return np.minimum(out * 1.0000001, 1.0) if twin else out

    F.coin_uniforms = wrong
    try:
        c = _ins(sched)
    finally:
        F.coin_uniforms = real
    assert not c["ok"] and c["twin"]["defects"]["complement"] > 0 and c["base"]["ok"]

    # (d) a read outside the pool's key superset: every race moment shifted by one sub
    def sim_shifted(*args, **kw):
        logged = F.coin_uniforms

        def bad(seed, part, history, sid, start, moment, kind, n=1, twin=False, und="NQ", first=0):
            return logged(seed, part, history, sid, start, np.asarray(moment) + (kind == K.RACE), kind, n, twin,
                          und, first)

        F.coin_uniforms = bad
        try:
            return J.simulate(*args, **kw)
        finally:
            F.coin_uniforms = logged

    d = _ins(sched, simulate=sim_shifted)
    assert not d["ok"] and d["base"]["defects"]["outside_superset"] > 0
    assert F.coin_uniforms is real


def test_a_lanes_reads_do_not_depend_on_the_other_lanes(sched) -> None:
    """The claim the note's sample rests on: a lane's uniforms at a key are the same in a run of one lane and of many,
    and its reads alone are a subset of its reads among many (a race reads every lane once any lane is active)."""
    many = _ins(sched, keep_calls=True)
    for lane in (SEEDS[0], SEEDS[7]):
        one = _ins(sched, seed_indices=(lane,), keep_calls=True)
        for arm in ("base", "twin"):
            a, b = Q.lane_reads(one[arm]["calls_log"], lane), Q.lane_reads(many[arm]["calls_log"], lane)
            assert a and set(a) <= set(b) and all(a[k] == b[k] for k in a)


def test_the_premise_replica_gives_the_runs_own_n() -> None:
    """The replica of `check_twin_uniforms` (both arms through the two sets' sampled guards) gives the `n` the runner's
    `a1_history` records, on a tiny A1 under the tests' seed."""
    M, disj, jp, starts, h = 80, ((0, 40), (40, 80)), 20, (0, 1), H.HORIZON
    toy = replace(TOY, n_sessions=h + len(starts), time_limit=90.0)
    task = HR.HistoryTask(part="A1", part_id=TP, roles=("tests", "tests"), history=0, M=M, starts=starts,
                          horizon=h, j=jp, disjoint=disj, s1_params=toy, rules=RULES, cap_mb=1e9)
    rec = HR.a1_history(task)
    want = [p for p in rec["premise"] if p["check"] == "twin_uniforms"]
    assert len(want) == 1 and want[0]["ok"]
    hist = S1.generate(SEED, TP, 0, toy)
    rep = Q.twin_premise_replica(HR, S1.schedule(H.A1_DESIGN, hist), RULES, seed=SEED, part=TP, history=0,
                                 disjoint=disj, starts=starts, horizon=h, block_sessions=toy.n_sessions,
                                 budget=H.BUDGET)
    assert rep["ok"] and rep["n"] == want[0]["n"] > 0


def test_key_states_are_disjoint_and_a_shared_history_word_is_caught(sched) -> None:
    others = [S.ROLES["h3_0_probe"]]
    ok = Q.key_state_disjointness(SEED, SEED, TP, 0, sched, STARTS[:1], HORIZON, SEEDS, [1, 2], [S.PARTS["A1"]],
                                  others)
    assert ok["ok"] and ok["pool_keys"] > 0 and ok["pool_keys_distinct"]
    bad = Q.key_state_disjointness(SEED, SEED, TP, 0, sched, STARTS[:1], HORIZON, SEEDS, [0, 2], [S.PARTS["A1"]],
                                   others)
    assert not bad["ok"] and bad["shared"]["history"]["shared_states"] == ok["pool_keys"]


def test_the_declared_seed_table_names_the_runners_roles() -> None:
    text = (Q.ROOT / "prereg" / "H3_three_way.md").read_text(encoding="utf-8")
    rows = Q.declared_seed_rows(text)
    assert sorted(rows) == ["h3a_coins", "h3a_histories"]
    assert all(rows[r] == int(S.issue(r)) for r in rows)
    assert HR.PART_ROLES["A1"] == ("h3a_histories", "h3a_coins")
    planted = text.replace("| H3-A: the coin fields of A1, A2 and A4", "| H3-A: the coin field of A1")
    assert "h3a_coins" not in Q.declared_seed_rows(planted)


def test_the_runners_tasks_differ_only_by_the_history() -> None:
    tasks = Q.runner_tasks(HR, range(20))
    d = Q.task_differences(tasks)
    assert d["tasks"] == 20 and d["fields_that_differ"] == ["history"]
    assert {t.part_id for t in tasks} == {S.PARTS["A1"]} and {t.M for t in tasks} == {H.SEEDS}
    assert tasks[10].s1_params == H.S1_PARAMS and tasks[10].disjoint == H.DISJOINT
    planted = list(tasks)
    planted[10] = replace(planted[10], M=H.SEEDS // 2)
    assert Q.task_differences(planted)["fields_that_differ"] == ["M", "history"]


def test_every_history_branch_is_classified_and_a_new_one_is_caught(tmp_path) -> None:
    sites = Q.find_history_sites(Q.A1_FILES[:-1])
    c = Q.classify_sites(sites)
    assert c["ok"], c
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "m.py").write_text(
        "def a1_history(task):\n    if task.history == 3:\n        return 1\n    return [x for x in range(9) if x == 10]\n",
        encoding="utf-8")
    new = Q.find_history_sites(["scripts/m.py"], root=tmp_path)
    assert [s[2] for s in new] == ["task.history == 3", "x == 10"]
    bad = Q.classify_sites(sites + new)
    assert not bad["ok"] and len(bad["unclassified"]) == 2
    stale = Q.classify_sites(sites[1:])
    assert not stale["ok"] and len(stale["stale"]) == 1


def test_the_count_check_reads_the_declared_sizes_and_catches_a_double_count() -> None:
    M, jp, disj = 400, 20, ((0, 200), (200, 400))
    ok = Q.count_check(M, 6, jp, disj)
    assert ok["ok"] and ok["count_n"] == [M // jp]
    assert all(v == {"seed_pool_n": M, "set_pool_n": M // jp} for v in ok["composites"].values())

    def double_first_start(Xf, Xb, dims):
        return Q.REP.composite_per_seed_diffs({k: np.vstack([v[:1], v]) for k, v in Xf.items()},
                                              {k: np.vstack([v[:1], v]) for k, v in Xb.items()}, dims)

    assert not Q.count_check(M, 6, jp, disj, diffs=double_first_start)["each_unit_once"]


def test_the_s1_check_holds_and_catches_undeclared_parameters() -> None:
    text = (Q.ROOT / "prereg" / "H3_three_way.md").read_text(encoding="utf-8")
    ok = Q.s1_generator_check(SEED, TP, 0, H.S1_PARAMS, text)
    assert ok["deterministic"] and ok["params_as_declared"] and ok["key_words"] == 4 and all(ok["key_fields"])
    planted = text.replace("S1_PARAMS = S1Params(n_sessions=200, vol_mean=6.0", "S1_PARAMS = S1Params(n_sessions=200, "
                                                                                   "vol_mean=6.5")
    assert not Q.s1_generator_check(SEED, TP, 0, H.S1_PARAMS, planted)["params_as_declared"]


def test_the_recorded_counts_read_sizes_only(tmp_path) -> None:
    """Only the `n` of the size checks is read: the symmetry check's `n` (its nonzero replicates) and every statistic
    column are left unread (an outcome column made unreadable here would fail the read if it were used)."""
    import pandas as pd

    (tmp_path / "results").mkdir()
    rows = [("A1", 0, "antithetic", c, pool, chk, 7) for c in ("p_b", "toy_composite")
            for pool, chk in (("seed", "centring"), ("set", "centring_beside"), ("seed", "symmetry"),
                              ("seed", "serial_lag1_beside"))] + [("A1", 0, "antithetic", "all", "sample",
                                                                     "twin_uniforms", 5)]
    pre = pd.DataFrame(rows, columns=["part", "history", "null_class", "composite", "pool", "check", "n"])
    pre["abs_z"] = "unreadable"
    pre.to_csv(tmp_path / "results" / "h3a_a1_premises.csv", index=False)
    cnt = pd.DataFrame([("A1", 0, "antithetic", "p_b", "eb", 0.05, 100)],
                       columns=["part", "history", "null_class", "composite", "bound", "level", "n"])
    cnt["rejections"] = "unreadable"
    cnt.to_csv(tmp_path / "results" / "h3a_a1_h000.csv", index=False)
    r = Q.recorded_counts(tmp_path, [0])[0]
    assert not any("symmetry" in k for k in r["premise_n"]) and r["premise_n"]["all/sample/twin_uniforms"] == 5
    assert len(r["premise_n"]) == 7 and r["count_n"] == [100]

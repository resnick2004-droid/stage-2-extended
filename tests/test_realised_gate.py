"""Q-246 (the operator's directive E-339 (2); re-declared at the red team's B-1, the lead's remedy (a)): the
realised-risk gate on the reading's pooled share, start-clustered (`extended/survey_parts.py`'s docstring, "The
realised-risk gate: the reading's pooled share, start-clustered").

What these refuse:
- the declared quantile is not its recomputation from the declared level, or the fewest starts are not the coarsest
  screen's on the pinned search calendar;
- the seeded simulation the calibration prints is not the gate's own statistic (reading by reading, through
  `make_gate`), or the pooled share is not pooled (a mean of shares) or its error not clustered at the start;
- a legitimate design at exactly the contract's edge (0.90) is refused at a rate away from the declared level, or the
  rate is not flat across the trades a start books (9, 10, 16, 32, 160) and the start counts (103 to 1034) -- the
  red team's B-1: the share-of-starts rule's null depended on the trades a start books, which the levers set;
- designs at 0.85 and 0.80 are not refused with power at least 0.99 at every start count and trade count
  (including the 10-12 a start the red team named), or the power at 0.88 does not rise with the starts, or the
  printed normal approximation strays from the simulated power;
- the old share-of-starts rule (line 0.728) is not killed at 10 trades a start and 0.80, the old any-unit rule is
  not killed at the edge, an unclustered error is not killed under within-start dependence;
- a view that is not a whole-count start-by-seed pair, or a reading of fewer than two starts, is not refused.

Draws: `np.random.default_rng` at the declared `survey_parts.REALISED_SIM_SEED` (the brief's number), fixed before
the run. Light: no bar, no survey reading.
"""
from __future__ import annotations

import inspect
import textwrap

import numpy as np
import pytest
from scipy.stats import binom, norm

from extended import survey_parts as SP

SCREEN_STARTS = 103                  # the draft's screen: every 10th of the pinned calendar's 1034 (text 3, Q-279)
DECIDING_STARTS = 1034               # the deciding size: every start
NULL_TRADES = (9, 10, 16, 32, 160)   # the lead's brief: flat across these trades a start ...
NULL_STARTS = (103, 129, 258, 517, 1034)    # ... and these start counts
REPS = SP.REALISED_SIM_REPS
OLD_START_LINE = 0.728               # the share-of-starts rule's declared line (5eee015), kept here as the mutant


def test_the_declared_quantile_is_its_recomputation():
    assert SP.REALISED_ALPHA == 0.05 and SP.REALISED_SHARE == 0.90 and SP.REALISED_TOL == 0.10
    assert SP.REALISED_Z == float(norm.ppf(1.0 - SP.REALISED_ALPHA))
    for gone in ("REALISED_START_LINE", "realised_start_shares", "realised_q_star", "chernoff", "REALISED_N_MAX"):
        assert not hasattr(SP, gone), gone


def test_the_fewest_starts_are_the_coarsest_screen_on_the_pinned_calendar():
    from extended import search_calendar as SCAL
    from extended import survey_seeds as SS

    n = len(SCAL.load_search_calendar().dates)
    assert n == DECIDING_STARTS
    st = max(SS.SCREEN_STRIDE)
    assert SP.REALISED_STARTS_MIN == SP.realised_starts(n, st) == min(NULL_STARTS)
    assert min(len(range(o, n, st)) for o in range(st)) == SP.REALISED_STARTS_MIN
    assert SP.realised_starts(n, 10) == SCREEN_STARTS and SP.realised_starts(n, 1) == DECIDING_STARTS   # Q-279: stride 10
    with pytest.raises(SP.PartsRefused):
        SP.realised_starts(0, 8)


def _view(rr: np.ndarray, booked: np.ndarray) -> dict:
    s = np.shape(rr)
    return {"supply": np.full(s, 3.0), "unresolved_share": np.zeros(s), "stop_band": np.zeros(s),
            "pair_share": np.zeros(s), "realised_risk": rr, "realised_booked": booked}


def _gate_with(old: str, new: str):
    src = textwrap.dedent(inspect.getsource(SP.make_gate))
    assert src.count(old) == 1
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SP.__file__, "exec"), SP.__dict__, ns)
    return ns["make_gate"](pair_cap=0.05)


GATE_LINE = "if realised_refuses(share, se):"
#: the share-of-starts rule of 5eee015: refuse when more than the line's share of starts sit below the edge
OLD_STARTS = (f"if np.mean(np.divide(*realised_start_counts(x['realised_risk'], x['realised_booked'])) < "
              f"REALISED_SHARE) > {OLD_START_LINE}:")
#: the rule before Q-246's follow-up: refuse when any unit sits below the edge
OLD_ANY = "if (x['realised_risk'] < REALISED_SHARE).any():"


def _readings(p: float, trades: int, starts: int, reps: int, seeds_a_start: int = 1):
    """`realised_simulate`'s draws (same generator, same order), as views: units with `trades` booked trades each."""
    r = np.random.default_rng(SP.REALISED_SIM_SEED)
    k = r.binomial(trades, p, size=(reps, starts, seeds_a_start)).astype(float)
    b = np.full(k.shape[1:], float(trades))
    for i in range(reps):
        yield k[i] / trades, b


def test_the_simulation_is_the_gates_own_statistic_reading_by_reading():
    g = SP.make_gate(pair_cap=0.05)
    for p, n, s, j, reps in ((0.9, 9, 103, 1, 400), (0.9, 10, 103, 3, 200), (0.88, 10, 129, 2, 200)):
        refused = 0
        for rr, b in _readings(p, n, s, reps, j):
            why = g(_view(rr, b))
            pooled, se = SP.realised_pooled(*SP.realised_start_counts(rr, b))
            assert (why is not None) == SP.realised_refuses(pooled, se)
            assert why is None or why.startswith("realised_risk: the pooled share")
            refused += why is not None
        assert refused / reps == SP.realised_simulate(p, n, s, seed=SP.REALISED_SIM_SEED, reps=reps,
                                                      seeds_a_start=j), (p, n, s, j)


def test_the_share_is_pooled_and_its_error_clustered_at_the_start():
    # pooled, not averaged: 1 of 1 and 8 of 10 pool to 9 of 11 (one start), never the mean of 1.0 and 0.8
    w, b = SP.realised_start_counts([[1.0, 0.8], [1.0, 1.0]], [[1.0, 10.0], [5.0, 5.0]])
    assert list(w) == [9.0, 10.0] and list(b) == [11.0, 10.0]
    p, se = SP.realised_pooled(w, b)
    assert p == 19 / 21
    assert se == pytest.approx(np.sqrt(2 / 1 * ((9 - p * 11) ** 2 + (10 - p * 10) ** 2)) / 21, rel=1e-12)
    # clustered: moving a miss between one start's seed indices changes nothing; spreading it over the starts
    # leaves the share and removes the spread
    a = SP.realised_pooled(*SP.realised_start_counts([[0.5, 1.0], [1.0, 1.0]], [[4.0, 4.0], [4.0, 4.0]]))
    c = SP.realised_pooled(*SP.realised_start_counts([[1.0, 0.5], [1.0, 1.0]], [[4.0, 4.0], [4.0, 4.0]]))
    d = SP.realised_pooled(*SP.realised_start_counts([[0.75, 1.0], [0.75, 1.0]], [[4.0, 4.0], [4.0, 4.0]]))
    assert a == c and a[0] == d[0] and d[1] == 0.0 < a[1]
    assert SP.realised_pooled([0.0, 0.0], [0.0, 0.0]) == (1.0, 0.0)          # no booked trade: nothing departs
    assert not SP.realised_refuses(1.0, 0.0)
    assert not SP.realised_refuses(SP.REALISED_SHARE, 0.0) and SP.realised_refuses(SP.REALISED_SHARE - 1e-12, 0.0)


def test_a_view_that_is_not_whole_counts_or_has_one_start_refuses():
    g = SP.make_gate(pair_cap=0.05)
    ok = np.ones((4, 4))
    for rr, b, match in ((np.full(4, 1.0), np.full(4, 2.0), "start-by-seed"),              # one-dimensional
                         (ok, np.ones((4, 3)), "start-by-seed"),                          # shapes differ
                         (np.full((4, 4), np.nan), ok, "not finite"),
                         (np.full((4, 4), 1.2), ok, "outside"),
                         (ok, np.full((4, 4), 2.5), "not whole"),
                         (np.full((4, 4), 0.505), np.full((4, 4), 1.0), "whole count")):
        with pytest.raises(SP.PartsRefused, match=match):
            g(_view(rr, b))
    with pytest.raises(SP.PartsRefused, match="two starts"):
        g(_view(np.ones((1, 16)), np.full((1, 16), 9.0)))
    with pytest.raises(SP.PartsRefused, match="two starts"):
        SP.realised_pooled([], [])
    v = _view(np.ones((4, 4)), np.full((4, 4), 9.0))
    del v["realised_booked"]
    with pytest.raises(SP.PartsRefused, match="reads exactly"):
        g(v)


def _rates(p: float, trades, starts, **kw) -> dict:
    return {(n, s): SP.realised_simulate(p, n, s, seed=SP.REALISED_SIM_SEED, reps=REPS, **kw)
            for n in trades for s in starts}


def test_a_design_at_the_edge_is_refused_at_the_declared_rate_flat_across_trades_and_starts():
    """B-1: at exactly 0.90 the refusal rate is about `REALISED_ALPHA` at every trade count a start and start count,
    with no trend in either -- the share enforced no longer depends on the trades the levers set. The upper bound is
    the simulation's own spread at `REALISED_SIM_REPS` readings (the 1e-4 tail of a binomial at the level); the lower
    bound leaves room for the ratio estimator's small-sample conservatism at the fewest starts."""
    hi = binom.isf(1e-4, REPS, SP.REALISED_ALPHA) / REPS
    lo = 0.03
    rates = _rates(SP.REALISED_SHARE, NULL_TRADES, NULL_STARTS)
    assert all(lo <= r <= hi for r in rates.values()), {k: v for k, v in rates.items() if not lo <= v <= hi}
    assert max(rates.values()) - min(rates.values()) <= 0.02
    for s in NULL_STARTS:                                   # flat in the trades at each start count
        row = [rates[(n, s)] for n in NULL_TRADES]
        assert max(row) - min(row) <= 0.02, (s, row)
    # one start's seed indices reading the same historical trades (the dependence inside a cluster): the same level
    blocks = _rates(SP.REALISED_SHARE, (9, 10, 16), (103, 1034), seeds_a_start=16, block=True)
    assert all(lo <= r <= hi for r in blocks.values()), blocks
    # independent trades over 16 seed indices a start at the fewest starts: the same level
    many = _rates(SP.REALISED_SHARE, (9, 10), (103,), seeds_a_start=16)
    assert all(lo <= r <= hi for r in many.values()), many
    # inside the contract the rate falls far below the level
    inside = _rates(0.92, (9, 10, 32), (103, 1034))
    assert all(r <= 0.02 for r in inside.values()), inside


POWER_TRADES = (9, 10, 11, 12, 16, 20, 30, 32, 160)
POWER_STARTS = (103, 129, 517, 1034)


@pytest.mark.parametrize("p", [0.80, 0.85])
def test_designs_off_the_contract_are_refused_at_every_trade_count_and_start_count(p):
    rates = _rates(p, POWER_TRADES, POWER_STARTS)
    assert all(r >= 0.99 for r in rates.values()), {k: v for k, v in rates.items() if v < 0.99}
    for n in POWER_TRADES:                                  # the power never falls as the starts grow
        row = [SP.realised_power(p, n, s) for s in POWER_STARTS]
        assert all(b >= a for a, b in zip(row, row[1:])), (n, row)
        assert all(r >= 0.99 for r in row)


def test_the_power_at_088_rises_with_the_starts_and_the_printed_approximation_holds():
    rates = _rates(0.88, POWER_TRADES, POWER_STARTS)
    for n in POWER_TRADES:
        row = [rates[(n, s)] for s in POWER_STARTS]
        approx = [SP.realised_power(0.88, n, s) for s in POWER_STARTS]
        assert all(b > a for a, b in zip(approx, approx[1:])) or approx[0] > 0.999, (n, approx)
        assert all(b >= a - 0.01 for a, b in zip(row, row[1:])), (n, row)
        assert all(abs(x - y) <= 0.03 for x, y in zip(row, approx)), (n, row, approx)
        assert rates[(n, DECIDING_STARTS)] >= 0.99
    # the effective line rises towards the edge with the starts read, below it always
    lines = [SP.realised_effective_line(10, s) for s in POWER_STARTS]
    assert all(b > a for a, b in zip(lines, lines[1:])) and lines[-1] < SP.REALISED_SHARE
    with pytest.raises(SP.PartsRefused):
        SP.realised_effective_line(0, 103)
    with pytest.raises(SP.PartsRefused):
        SP.realised_power(1.0, 10, 103)


def test_the_old_share_of_starts_rule_is_killed_at_ten_trades_and_080():
    """The mutant (5eee015's rule, put back into the gate): at 10 trades a start and 0.80 within, a start sits below
    the edge only when two or more trades miss (chance 1 - P(9) - P(10), under the line), so the share-of-starts rule
    passes the design; the gate refuses it every time. At the edge the old rule's chance of a start below moves with
    the trades a start books (the B-1 finding); the pooled gate's rate does not (the test above)."""
    g = SP.make_gate(pair_cap=0.05)
    old = _gate_with(GATE_LINE, OLD_STARTS)
    assert binom.cdf(8, 10, 0.80) < OLD_START_LINE
    for s, reps in ((SCREEN_STARTS, 200), (DECIDING_STARTS, 50)):
        kills = new_refused = 0
        for rr, b in _readings(0.80, 10, s, reps):
            n = g(_view(rr, b))
            new_refused += n is not None and n.startswith("realised_risk")
            kills += old(_view(rr, b)) is None and n is not None
        assert new_refused == reps and kills >= 0.95 * reps, (s, new_refused, kills)
    # 11 trades a start at 0.80: the old rule's chance of a start below is under its line too
    assert binom.cdf(9, 11, 0.80) < OLD_START_LINE
    edge = [binom.cdf(int(np.ceil(SP.REALISED_SHARE * n)) - 1, n, SP.REALISED_SHARE) for n in NULL_TRADES]
    assert max(edge) - min(edge) > 0.1


def test_the_old_any_unit_rule_and_an_unclustered_error_are_killed_at_the_edge():
    g = SP.make_gate(pair_cap=0.05)
    old = _gate_with(GATE_LINE, OLD_ANY)
    reps = 200
    new_r = old_r = 0
    for rr, b in _readings(SP.REALISED_SHARE, 10, SP.REALISED_STARTS_MIN, reps, 4):
        new_r += g(_view(rr, b)) is not None
        old_r += old(_view(rr, b)) is not None
    assert old_r == reps and new_r <= binom.isf(1e-4, reps, SP.REALISED_ALPHA)
    # an error that treats every booked trade as independent: with one start's trades read alike on its 16 seed
    # indices it is a quarter of the clustered one and refuses a legitimate design far above the level
    r = np.random.default_rng(SP.REALISED_SIM_SEED)
    J, N, S = 16, 10, SP.REALISED_STARTS_MIN
    iid = clus = 0
    for _ in range(reps):
        k = r.binomial(N, SP.REALISED_SHARE, size=S).astype(float)
        rr, b = np.repeat((k / N)[:, None], J, axis=1), np.full((S, J), float(N))
        p, se = SP.realised_pooled(*SP.realised_start_counts(rr, b))
        iid += SP.realised_refuses(p, np.sqrt(p * (1 - p) / b.sum()))
        clus += SP.realised_refuses(p, se)
    assert iid >= 0.2 * reps and clus <= binom.isf(1e-4, reps, SP.REALISED_ALPHA), (iid, clus)


def _script():
    import importlib.util
    from pathlib import Path

    p = Path(__file__).resolve().parent.parent / "scripts" / "f13_realised_line.py"
    spec = importlib.util.spec_from_file_location("f13_realised_line", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_script_prints_the_drafts_sizes_and_refuses_a_smaller_screen():
    m = _script()
    raw = m.DRAFT.read_bytes()
    sz = m.sizes_of(raw)
    assert set(sz) == {"screen", "deciding", "reread"} and sz["deciding"][1] == sz["reread"][1] == 1
    cal = m.calibrate(raw, DECIDING_STARTS)
    assert cal["problems"] == [] and cal["z_recomputed"] == SP.REALISED_Z
    assert cal["sizes"]["screen"]["starts"] == SCREEN_STARTS and cal["sizes"]["deciding"]["starts"] == DECIDING_STARTS
    hi = binom.isf(1e-4, REPS, SP.REALISED_ALPHA) / REPS
    for v in cal["sizes"].values():
        assert set(v["rate_at_edge"]) == {str(t) for t in SP.REALISED_POWER_TRADES}
        assert all(0.03 <= r <= hi for r in v["rate_at_edge"].values()), v["rate_at_edge"]
        assert set(v["power"]) == {str(p) for p in SP.REALISED_POWER_P}
        assert all(x >= 0.99 for x in v["power"]["0.8"].values())
    small = raw.replace(b'"start_stride": 10, "start_offset": 0', b'"start_stride": 32, "start_offset": 0')   # Q-279
    assert small != raw and any("below the calibration" in p for p in m.calibrate(small, DECIDING_STARTS)["problems"])

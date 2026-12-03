"""Q-246 (the operator's directive E-339 (2); calibrated on starts at the lead's follow-up): the realised-risk gate's
share-of-starts rule (`extended/survey_parts.py`'s docstring, "The realised-risk gate's share-of-starts rule").

What these refuse:
- the declared line, q* and the fewest starts are not their recomputation (from the model, the screen band of
  `survey_seeds` and the pinned search calendar's session count);
- the model's q(N) is not the gate's own comparison (the reading's pooled share on synthetic trades, every count), or
  a start's share is not pooled over its seed indices;
- the false-refusal rate at the model exceeds `REALISED_ALPHA` at any start count from the fewest up (exact binomial
  tails over starts, each under Chernoff's bound, which falls with S);
- a design inside the contract has any trade count above q* (the stochastic order the model rests on), or a start of
  repeated trades escapes q*;
- a design truly off its intention (planted shifts 0.5, 0.7, 0.8) is not refused at the screen's and the deciding
  size's start counts where the declared power says it is; the weak-power limits (0.8 at 10 trades a start, 0.85) are
  pinned so a change to them is seen;
- the old any-unit rule is not caught: its rate at the model grows towards one with the units (the positive control),
  and the gate with the old rule put back refuses a legitimate reading;
- the gate counts units instead of starts: a view whose seed indices differ at a start refuses, and readings whose
  units at one start share their trades (the dependence the per-unit form ignored) are refused no more often than the
  exact rate over starts allows.

Exact (binomial) except the seeded readings, which draw from `np.random.default_rng(246)` (the brief's number as the
seed). Light: no bar, no survey reading, seconds.
"""
from __future__ import annotations

import inspect
import math
import textwrap

import numpy as np
import pytest
from scipy.stats import binom

from extended import survey_parts as SP

SCREEN_STARTS = 129                  # the draft's screen: every 8th of the pinned calendar's 1034 sessions
DECIDING_STARTS = 1034               # the deciding size: every start


def test_the_declared_line_is_its_recomputation():
    q, n = SP.realised_q_star()
    assert n == 9 and 0.6 < q < 0.62
    assert SP.realised_line() == SP.REALISED_START_LINE
    assert SP.chernoff(SP.REALISED_STARTS_MIN, SP.REALISED_START_LINE, q) <= SP.REALISED_ALPHA
    # the least such line on the lattice: one step lower fails the level
    assert SP.chernoff(SP.REALISED_STARTS_MIN, round(SP.REALISED_START_LINE - SP.REALISED_LINE_STEP, 10), q) > \
        SP.REALISED_ALPHA
    assert not hasattr(SP, "REALISED_UNIT_LINE") and not hasattr(SP, "REALISED_UNITS_MIN")


def test_the_fewest_starts_are_the_coarsest_screen_on_the_pinned_calendar():
    from extended import search_calendar as SCAL
    from extended import survey_seeds as SS

    n = len(SCAL.load_search_calendar().dates)
    assert n == DECIDING_STARTS
    st = max(SS.SCREEN_STRIDE)
    assert SP.REALISED_STARTS_MIN == SP.realised_starts(n, st)
    # every offset below the stride leaves at least that many starts, and one leaves exactly that many
    assert min(len(range(o, n, st)) for o in range(st)) == SP.REALISED_STARTS_MIN
    assert SP.realised_starts(n, 8) == SCREEN_STARTS and SP.realised_starts(n, 1) == DECIDING_STARTS
    with pytest.raises(SP.PartsRefused):
        SP.realised_starts(0, 8)
    with pytest.raises(SP.PartsRefused):
        SP.realised_refusal(0, 0.5)


def _trades(k: int, n: int) -> list[dict]:
    return [{"contracts": 1, "realised_risk": 100.0, "intended_capped_risk": 100.0}] * k + \
           [{"contracts": 1, "realised_risk": 150.0, "intended_capped_risk": 100.0}] * (n - k) + \
           [{"contracts": 0}]                                                # not booked: not counted


def test_q_is_the_gates_own_comparison_on_every_pooled_count():
    """For N pooled trades of which k are within the tolerance, the start's pooled share falls below the gate's
    `REALISED_SHARE` exactly when k <= `_below_count(N)` -- the count q(N) sums over -- however the N trades are spread
    over the start's seed indices."""
    from extended import survey_reading as RD

    for n in range(1, 41):
        cut = SP._below_count(n, SP.REALISED_SHARE)
        for k in range(n + 1):
            a = k // 2
            lanes = [{"_trades": _trades(a, n // 2)}, {"_trades": _trades(k - a, n - n // 2)}] \
                if a <= n // 2 and k - a <= n - n // 2 else [{"_trades": _trades(k, n)}]
            share = RD.start_realised_share(lanes)
            assert share == pytest.approx(k / n, abs=0)
            assert (SP.realised_below_share([share]) == 1.0) == (k <= cut), (n, k)
        assert SP.realised_q(SP.REALISED_SHARE, n) == pytest.approx(binom.cdf(cut, n, SP.REALISED_SHARE), abs=0)
    assert RD.start_realised_share([{"_trades": []}, {"_trades": [{"contracts": 0}]}]) == 1.0   # never below
    assert SP.realised_q(0.5, 0) == 0.0
    # pooled, not averaged: 1 of 1 and 8 of 10 pool to 9 of 11, never the mean of 1.0 and 0.8
    assert RD.start_realised_share([{"_trades": _trades(1, 1)}, {"_trades": _trades(8, 10)}]) == 9 / 11


def test_q_star_is_the_largest_over_every_trade_count_and_legitimate_rate():
    q, _ = SP.realised_q_star()
    assert max(SP.realised_q(SP.REALISED_SHARE, n) for n in range(1, 2001)) == q
    for p in (0.9, 0.92, 0.95, 0.99, 1.0):                                  # inside the contract: never above q*
        assert max(SP.realised_q(p, n) for n in range(1, 301)) <= q + 1e-15, p
    # a start whose seed indices repeat its distinct trades (all within or all not) has the distinct trades' share:
    # q of n distinct trades repeated J times is q(n) <= q*
    for n in (5, 9, 17):
        for J in (2, 16):
            rep = sum(binom.pmf(k, n, SP.REALISED_SHARE) for k in range(n + 1) if (k * J) / (n * J) < SP.REALISED_SHARE)
            assert rep == pytest.approx(SP.realised_q(SP.REALISED_SHARE, n), abs=1e-12) and rep <= q + 1e-15
    with pytest.raises(SP.PartsRefused, match="raise n_max"):
        SP.realised_q_star(n_max=5)


STARTS = [SP.REALISED_STARTS_MIN, SCREEN_STARTS, 160, 206, 257, 412, 517, 824, DECIDING_STARTS, 2068, 4136]


def test_the_false_refusal_rate_over_starts_is_at_most_alpha():
    """At the model's least favourable design every start count from the fewest up is refused at most `REALISED_ALPHA`
    of the time, the bound never rises with the starts; the old any-unit rule's rate rises to one."""
    q, _ = SP.realised_q_star()
    exact = [SP.realised_refusal(s, q) for s in STARTS]
    bound = [SP.chernoff(s, SP.REALISED_START_LINE, q) for s in STARTS]
    assert all(e <= b + 1e-15 for e, b in zip(exact, bound))
    assert all(b <= SP.REALISED_ALPHA for b in bound)
    assert all(b2 <= b1 for b1, b2 in zip(bound, bound[1:]))
    # every start count between the fewest and the deciding size, exactly (the tail is not monotone step by step)
    assert max(SP.realised_refusal(s, q) for s in range(SP.REALISED_STARTS_MIN, DECIDING_STARTS + 1)) <= \
        SP.REALISED_ALPHA
    # the positive control: the old rule (any unit below refuses) at the same model grows with the units, and on the
    # fewest starts' units at 16 seeds a start it refuses (all but) surely
    old = [1.0 - (1.0 - q) ** u for u in (1, 2, 4, 8)]
    assert all(b > a for a, b in zip(old, old[1:])) and old[-1] > 0.99
    assert 1.0 - (1.0 - q) ** (16 * SP.REALISED_STARTS_MIN) > 1 - 1e-12
    # and at a design well inside the contract (99 % of trades within, 50 a unit) it still grows with the units
    q99 = SP.realised_q(0.99, 50)
    assert 0 < q99 < 1e-4 and 1 - (1 - q99) ** (16 * 4136) > 10 * (1 - (1 - q99) ** (16 * 103))
    assert SP.realised_refusal(DECIDING_STARTS, q99) == 0.0


@pytest.mark.parametrize("p,trades", [(0.5, 5), (0.5, 9), (0.5, 160), (0.7, 9), (0.7, 16), (0.7, 160),
                                      (0.8, 9), (0.8, 16), (0.8, 32), (0.8, 160)])
def test_a_planted_shift_is_refused_at_the_screen_and_the_deciding_size(p, trades):
    """A design off its intention -- each trade within the tolerance at 0.5, 0.7 or 0.8, well under the contract's
    0.9 -- is refused with near certainty at the fewest starts, the screen's and the deciding size's."""
    q = SP.realised_q(p, trades)
    assert q > SP.REALISED_START_LINE + 0.05
    for s in (SP.REALISED_STARTS_MIN, SCREEN_STARTS, DECIDING_STARTS):
        assert SP.realised_power(p, trades, s) > 0.999, (p, trades, s)
    assert SP.realised_power(0.7, 10, SCREEN_STARTS) > 0.999        # 0.7 with 10 a start: refused too


def test_the_weak_power_is_on_record():
    """The limits the hand-back reports, pinned so a change is seen: (1) 0.8 within with exactly 10 trades a start
    -- a start falls below only when two or more trades miss, so the share of starts below sits under the line and the
    shift passes, more surely as the starts grow; (2) a shift to 0.85 is refused only part of the time at 16 or 32
    trades a start, and never at 10."""
    q = SP.realised_q(0.8, 10)
    assert q < SP.REALISED_START_LINE
    assert SP.realised_power(0.8, 10, SCREEN_STARTS) < 0.05
    assert SP.realised_power(0.8, 10, DECIDING_STARTS) < 1e-6
    for t in (16, 32):
        for s in (SCREEN_STARTS, DECIDING_STARTS):
            assert 0.1 < SP.realised_power(0.85, t, s) < 0.6, (t, s)
    assert SP.realised_power(0.85, 10, SCREEN_STARTS) < 1e-3


def _gate_with(old: str, new: str):
    src = textwrap.dedent(inspect.getsource(SP.make_gate))
    assert src.count(old) == 1
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SP.__file__, "exec"), SP.__dict__, ns)
    return ns["make_gate"](pair_cap=0.05)


def _view(rr: np.ndarray) -> dict:
    s = rr.shape
    return {"supply": np.full(s, 3.0), "unresolved_share": np.zeros(s), "stop_band": np.zeros(s),
            "pair_share": np.zeros(s), "realised_risk": rr}


def _start_view(per_start: np.ndarray, seeds: int = 16) -> np.ndarray:
    return np.repeat(np.asarray(per_start, float)[:, None], seeds, axis=1)


def test_the_gate_on_seeded_readings_with_dependent_units():
    """Readings of the fewest starts drawn from the model (nine pooled trades a start, each within at 0.9: q*'s count,
    every seed index of a start reading the start's trades -- the dependence the per-unit form ignored): the gate
    refuses no more often than the exact rate over starts allows (the 1e-6 upper tail), the old any-unit gate refuses
    all; readings at a planted 0.5 are all refused."""
    g = SP.make_gate(pair_cap=0.05)
    old = _gate_with("below = realised_below_share(realised_start_shares(x[\"realised_risk\"]))",
                     "below = 1.0 if (x['realised_risk'] < REALISED_SHARE).any() else 0.0")
    q, n = SP.realised_q_star()
    r = np.random.default_rng(246)
    reps, starts = 300, SP.REALISED_STARTS_MIN
    refused = old_refused = shifted = 0
    for _ in range(reps):
        rr = _start_view(r.binomial(n, SP.REALISED_SHARE, size=starts) / n)
        refused += g(_view(rr)) is not None
        old_refused += old(_view(rr)) is not None
        why = g(_view(_start_view(r.binomial(n, 0.5, size=starts) / n)))
        shifted += why is not None and why.startswith("realised_risk")
    assert refused <= binom.isf(1e-6, reps, SP.realised_refusal(starts, q))
    assert old_refused == reps and shifted == reps


def test_the_gate_compares_the_share_of_starts_with_the_line():
    g = SP.make_gate(pair_cap=0.05)
    s = SP.REALISED_STARTS_MIN
    at = math.floor(SP.REALISED_START_LINE * s)                   # starts below: at the line's share, then one more
    assert g(_view(_start_view(np.where(np.arange(s) < at, SP.REALISED_SHARE - 1e-9, 1.0)))) is None
    why = g(_view(_start_view(np.where(np.arange(s) < at + 1, SP.REALISED_SHARE - 1e-9, 1.0))))
    assert why.startswith("realised_risk") and "of starts" in why
    assert g(_view(np.full((4, 4), SP.REALISED_SHARE))) is None             # at the share exactly: not below
    with pytest.raises(SP.PartsRefused, match="start-by-seed"):
        SP.realised_start_shares(np.full((4, 4), np.nan))
    with pytest.raises(SP.PartsRefused, match="start-by-seed"):
        g(_view(np.full(4, 1.0)))                                           # one-dimensional: no starts
    with pytest.raises(SP.PartsRefused, match="not finite"):
        SP.realised_below_share([])


def test_a_view_of_units_is_refused_not_counted():
    """Seed indices of one start carrying different shares (a per-unit view) refuse: the gate never counts dependent
    units as if independent."""
    g = SP.make_gate(pair_cap=0.05)
    rr = np.ones((6, 4))
    rr[2, 1] = 0.5
    with pytest.raises(SP.PartsRefused, match="one pooled share a start"):
        g(_view(rr))
    assert list(SP.realised_start_shares(_start_view([1.0, 0.5, 0.9], 3))) == [1.0, 0.5, 0.9]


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
    assert cal["problems"] == [] and cal["line_recomputed"] == SP.REALISED_START_LINE
    assert cal["sizes"]["screen"]["starts"] == SCREEN_STARTS and cal["sizes"]["deciding"]["starts"] == DECIDING_STARTS
    assert all(v["false_refusal"] <= v["chernoff"] <= SP.REALISED_ALPHA for v in cal["sizes"].values())
    assert all(v["old_any_unit_rule"] > 0.99 for v in cal["sizes"].values())
    assert set(cal["sizes"]["screen"]["power"]) == {str(p) for p in SP.REALISED_POWER_P}
    small = raw.replace(b'"start_stride": 8, "start_offset": 0', b'"start_stride": 32, "start_offset": 0')
    assert small != raw and any("below the calibration" in p for p in m.calibrate(small, DECIDING_STARTS)["problems"])

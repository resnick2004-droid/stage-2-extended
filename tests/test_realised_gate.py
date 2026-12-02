"""Q-246 (the operator's directive E-339 (2)): the realised-risk gate's share-of-units rule
(`extended/survey_parts.py`'s docstring, "The realised-risk gate's share-of-units rule").

What these refuse:
- the declared line, q* and the fewest units are not their recomputation (from the model, the screen bands of
  `survey_seeds` and the pinned search calendar's session count);
- the model's q(n) is not the gate's own comparison (the reading's `realised_share` on synthetic trades, every count);
- the false-refusal rate at the model exceeds `REALISED_ALPHA` at any unit count from the fewest up, or grows with the
  unit count (exact binomial tails on a grid, each under Chernoff's bound, which falls with U);
- a design inside the contract (each trade within the tolerance at a rate above the edge) has any unit count above
  q* -- the stochastic order the model rests on;
- a design truly off its intention (a planted shift: each trade within the tolerance at 0.5, or at 0.8 with 20 trades
  a unit) is not refused at the fewest units;
- the old any-unit rule is not caught: its rate at the model grows towards one with the units (the positive control),
  and the gate with the old line put back refuses a legitimate reading;
- the gate itself, on seeded synthetic readings drawn from the model, refuses more often than the exact rate allows.

Exact (binomial) except the last, which draws from `np.random.default_rng(246)` (the brief's number as the seed).
Light: no bar, no survey reading, seconds.
"""
from __future__ import annotations

import inspect
import math
import textwrap

import numpy as np
import pytest
from scipy.stats import binom

from extended import survey_parts as SP


def test_the_declared_line_is_its_recomputation():
    q, n = SP.realised_q_star()
    assert n == 9 and 0.6 < q < 0.62
    assert SP.realised_line() == SP.REALISED_UNIT_LINE
    assert SP.chernoff(SP.REALISED_UNITS_MIN, SP.REALISED_UNIT_LINE, q) <= SP.REALISED_ALPHA
    # the least such line on the lattice: one step lower fails the level
    assert SP.chernoff(SP.REALISED_UNITS_MIN, round(SP.REALISED_UNIT_LINE - SP.REALISED_LINE_STEP, 10), q) > \
        SP.REALISED_ALPHA


def test_the_fewest_units_are_the_coarsest_screen_on_the_pinned_calendar():
    from extended import search_calendar as SCAL
    from extended import survey_seeds as SS

    n = len(SCAL.load_search_calendar().dates)
    assert SP.REALISED_UNITS_MIN == SP.realised_units(n, min(SS.SCREEN_SEED_COUNT), max(SS.SCREEN_STRIDE))
    # every offset below the stride leaves at least that many starts
    st = max(SS.SCREEN_STRIDE)
    assert min(len(range(o, n, st)) for o in range(st)) * min(SS.SCREEN_SEED_COUNT) == SP.REALISED_UNITS_MIN
    with pytest.raises(SP.PartsRefused):
        SP.realised_units(0, 16, 8)


def test_q_is_the_gates_own_comparison_on_every_count():
    """For n booked trades of which k are within the tolerance, the reading's `realised_share` falls below the gate's
    `REALISED_SHARE` exactly when k <= `_below_count(n)` -- the count q(n) sums over."""
    from extended import survey_reading as RD

    for n in range(1, 41):
        cut = SP._below_count(n, SP.REALISED_SHARE)
        for k in range(n + 1):
            trades = [{"contracts": 1, "realised_risk": 100.0, "intended_capped_risk": 100.0}] * k + \
                     [{"contracts": 1, "realised_risk": 150.0, "intended_capped_risk": 100.0}] * (n - k) + \
                     [{"contracts": 0}]                                        # not booked: not counted
            below = SP.realised_below_share([RD.realised_share(trades)]) == 1.0
            assert below == (k <= cut), (n, k)
        assert SP.realised_q(SP.REALISED_SHARE, n) == pytest.approx(binom.cdf(cut, n, SP.REALISED_SHARE), abs=0)
    assert SP.realised_below_share([RD.realised_share([])]) == 0.0              # no trade: never below
    assert SP.realised_q(0.5, 0) == 0.0


def test_q_star_is_the_largest_over_every_trade_count_and_legitimate_rate():
    q, _ = SP.realised_q_star()
    assert max(SP.realised_q(SP.REALISED_SHARE, n) for n in range(1, 2001)) == q
    for p in (0.9, 0.92, 0.95, 0.99, 1.0):                                  # inside the contract: never above q*
        assert max(SP.realised_q(p, n) for n in range(1, 301)) <= q + 1e-15, p
    # the Berry-Esseen tail check refuses a cap too low to bound the rest
    with pytest.raises(SP.PartsRefused, match="raise n_max"):
        SP.realised_q_star(n_max=5)


UNITS = [SP.REALISED_UNITS_MIN, 1700, 2064, 2500, 4096, 8192, 16544, 33088, 66176, 132352]


def test_the_false_refusal_rate_is_flat_in_the_unit_count():
    """At the model's least favourable design every unit count from the fewest up is refused at most `REALISED_ALPHA`
    of the time, and the bound never rises with the units; the old any-unit rule's rate rises to one."""
    q, _ = SP.realised_q_star()
    exact = [SP.realised_refusal(u, q) for u in UNITS]
    bound = [SP.chernoff(u, SP.REALISED_UNIT_LINE, q) for u in UNITS]
    assert all(e <= b + 1e-15 for e, b in zip(exact, bound))
    assert all(b <= SP.REALISED_ALPHA for b in bound)
    assert all(b2 <= b1 for b1, b2 in zip(bound, bound[1:]))
    assert max(exact) <= SP.REALISED_ALPHA
    # every unit count between the fewest and twice it, exactly (the binomial tail is not monotone step by step)
    assert max(SP.realised_refusal(u, q) for u in range(SP.REALISED_UNITS_MIN, 2 * SP.REALISED_UNITS_MIN + 1, 7)) <= \
        SP.REALISED_ALPHA
    # the positive control: the old rule (any unit below refuses) at the same model
    old = [1.0 - (1.0 - q) ** u for u in (1, 2, 4, 8)]
    assert all(b > a for a, b in zip(old, old[1:])) and old[-1] > 0.99
    # and at a design well inside the contract (99 % of trades within, 50 a unit) it still grows with the units
    q99 = SP.realised_q(0.99, 50)
    assert 0 < q99 < 1e-4 and 1 - (1 - q99) ** 66176 > 10 * (1 - (1 - q99) ** 1648)
    assert SP.realised_refusal(66176, q99) == 0.0


@pytest.mark.parametrize("p,n", [(0.5, 5), (0.5, 9), (0.5, 50), (0.7, 10), (0.8, 20), (0.8, 50)])
def test_a_planted_shift_is_refused(p, n):
    """A design off its intention -- each trade within the tolerance at `p`, well under the contract's 0.9 -- is
    refused at the fewest units with near certainty."""
    q = SP.realised_q(p, n)
    assert q > SP.REALISED_UNIT_LINE + 0.05
    assert SP.realised_refusal(SP.REALISED_UNITS_MIN, q) > 1 - 1e-9


def test_the_power_limit_at_few_trades_is_on_record():
    """The discreteness the hand-back reports: at 0.8 within with exactly 10 trades a unit, a unit falls below only
    when two or more trades miss, so the share of units below sits under the line and the shift passes. Recorded, not
    hidden (a design's trade count is its own; the test pins the limit so a change to it is seen)."""
    q = SP.realised_q(0.8, 10)
    assert q < SP.REALISED_UNIT_LINE
    assert SP.realised_refusal(SP.REALISED_UNITS_MIN, q) < 0.1           # near the line at the fewest units ...
    assert SP.realised_refusal(16544, q) < 1e-5                           # ... and passed at the deciding size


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


def test_the_gate_on_seeded_readings_from_the_model():
    """Readings of the fewest units drawn from the model (nine trades a unit, each within at 0.9: q*'s count): the
    gate refuses no more often than the exact rate allows (the 1e-6 upper tail), the old any-unit gate refuses all;
    readings at a planted 0.5 are all refused."""
    g = SP.make_gate(pair_cap=0.05)
    old = _gate_with("if below > REALISED_UNIT_LINE:", "if (x['realised_risk'] < REALISED_SHARE).any():")
    q, n = SP.realised_q_star()
    r = np.random.default_rng(246)
    reps, units = 300, SP.REALISED_UNITS_MIN
    refused = old_refused = shifted = 0
    for _ in range(reps):
        rr = (r.binomial(n, SP.REALISED_SHARE, size=units) / n).reshape(-1, 16)
        refused += g(_view(rr)) is not None
        old_refused += old(_view(rr)) is not None
        sh = (r.binomial(n, 0.5, size=units) / n).reshape(-1, 16)
        why = g(_view(sh))
        shifted += why is not None and why.startswith("realised_risk")
    assert refused <= binom.isf(1e-6, reps, SP.realised_refusal(units, q))
    assert old_refused == reps and shifted == reps


def test_the_gate_compares_the_share_with_the_line():
    g = SP.make_gate(pair_cap=0.05)
    u = SP.REALISED_UNITS_MIN
    at = math.floor(SP.REALISED_UNIT_LINE * u)                    # units below: at the line's share, then one more
    rr = np.where(np.arange(u) < at, SP.REALISED_SHARE - 1e-9, 1.0).reshape(-1, 16)
    assert g(_view(rr)) is None
    rr = np.where(np.arange(u) < at + 1, SP.REALISED_SHARE - 1e-9, 1.0).reshape(-1, 16)
    assert g(_view(rr)).startswith("realised_risk")
    assert g(_view(np.full((4, 4), SP.REALISED_SHARE))) is None             # at the share exactly: not below
    with pytest.raises(SP.PartsRefused, match="not finite"):
        g(_view(np.full((4, 4), np.nan)))
    with pytest.raises(SP.PartsRefused, match="not finite"):
        SP.realised_below_share([])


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
    cal = m.calibrate(raw, 1034)
    assert cal["problems"] == [] and cal["line_recomputed"] == SP.REALISED_UNIT_LINE
    assert all(v["false_refusal"] <= SP.REALISED_ALPHA for v in cal["sizes"].values())
    assert all(v["old_any_unit_rule"] > 0.99 for v in cal["sizes"].values())
    small = raw.replace(b'"start_stride": 8, "start_offset": 0', b'"start_stride": 32, "start_offset": 0')
    assert small != raw and any("below the calibration" in p for p in m.calibrate(small, 1034)["problems"])

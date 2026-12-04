"""Q-263 goal (1): the independent reference walk (`extended/route_reference.py`) and the route's table against it.

* hand-built bars, each value derived by hand from the stated conventions: a market target, the stop first on a
  two-barrier bar, a resting fill's own bar (a stop touch counts, a target touch does not), the 15:08 flatten at the
  worst of the bars ending 15:08-15:10 less two ticks, the closed window's flatten at the adverse extreme of the
  08:30 bar less two ticks (and at the stop where it reaches it), a day whose bars end before the window, a market
  order not filled on the bar stamped 08:29 (the minute before the window), a limit void when marketable at live;
* the route's table on the synthetic world (`tests/survey_route_world.py`) equals the reference row for row in fill
  bar, own-w kind, exit, gross, flat and walk end, with every corner present (targets, stops, both flattens);
* positive controls: the route with the closed window's rebooking removed, or with the walker's stop-first rule
  reversed, differs from the reference (so the check can fail), and the reference with its window ignored differs
  from the route.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import design_trades as DT  # noqa: E402
from extended import lever_space as LS  # noqa: E402
from extended import route_reference as RR  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

import survey_route_world as RW  # noqa: E402

N = 1441
CLOSED = (RR.Win(T.CLOSED_FIRST, T.CLOSED_LAST),)


def _flat_day(price: float = 100.0):
    o = np.full(N, np.nan)
    o[1:W.C_FLAT + 1] = price
    h, l, c = o.copy(), o.copy(), o.copy()
    return o, h, l, c


def test_the_constants_are_the_librarys():
    assert RR.LIMIT_WINDOW == int(LS.declared("limit_window_min")) == T.LIMIT_WINDOW
    assert RR.BASE_END == W.FLAT_ENTRY == T.JOURNEY.walk_end and RR.DAY_END == W.C_FLAT
    assert RR.WORST_BARS == W.FLATTEN_BARS and RR.FLAT_SLIP == W.FLATTEN_SLIP_TICKS and RR.TICK == W.TICK


def test_a_market_target_and_the_stop_first_on_a_two_barrier_bar():
    o, h, l, c = _flat_day()
    # decision 1000, L 5: live 1005, the market fill at the open of the bar stamped 1005 (index 1006) at 100
    h[1010] = 100.0 + 2.25                      # 9 ticks up: a long's target at w = 2, S = 4 is 8 ticks: through
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="market", side=1, stop=4, w=2.0, windows=CLOSED)
    assert (r.fill_bar, r.kind, r.exit, r.gross) == (1006, "t", 1010, 8)
    l[1010] = 100.0 - 1.0                       # the same bar touches the stop (4 ticks): the stop's
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="market", side=1, stop=4, w=2.0, windows=CLOSED)
    assert (r.kind, r.exit, r.gross) == ("s", 1010, -4)
    h[1010] = 100.0 + 2.0                       # exactly 8 ticks: a touch, not a trade through
    l[1010] = 100.0
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="market", side=1, stop=4, w=2.0, windows=CLOSED)
    assert r.kind == "f"


def test_a_resting_fill_bar_counts_its_stop_touch_and_not_its_target():
    o, h, l, c = _flat_day()
    for x in (o, h, l, c):
        x[1001:W.C_FLAT + 1] = 100.25                   # after the alert the price stands a tick above the limit
    # a buy limit at the price at the alert (100), live 1005; the bar stamped 1010 trades a tick through and 3 up
    l[1011], h[1011] = 99.75, 100.0 + 3.0
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="limit", side=1, stop=4, w=1.0, windows=CLOSED)
    assert (r.fill_bar, r.kind) == (1011, "f")          # its own bar's target touch is not counted
    l[1011] = 99.0                                      # its own bar reaches the stop: a loss there
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="limit", side=1, stop=4, w=1.0, windows=CLOSED)
    assert (r.kind, r.exit) == ("s", 1011)
    o2, h2, l2, c2 = _flat_day()
    c2[1005] = 99.75                                    # the price at live already through a buy limit at 100: void
    r = RR.reference_trade(o2, h2, l2, c2, decision=1000, latency=5, entry="limit", side=1, stop=4, w=1.0,
                           windows=CLOSED)
    assert r.admitted and not r.filled


def test_the_base_flatten_is_the_worst_of_the_last_three_bars_less_two():
    o, h, l, c = _flat_day()
    l[1329] = 100.0 - 0.5                               # a long's worst: 2 ticks down on the bar ending 15:09
    r = RR.reference_trade(o, h, l, c, decision=1000, latency=5, entry="market", side=1, stop=40, w=1.0,
                           windows=CLOSED)
    assert (r.kind, r.exit, r.gross, r.window) == ("f", 1328, -4, False)


def test_the_closed_window_flattens_an_overnight_trade_at_the_0830_bar():
    o, h, l, c = _flat_day()
    # decision 600 (03:00 CT), market: live 605, fill index 606; the window starts at slot 930 (08:30)
    l[931] = 100.0 - 1.0                                # the bar stamped 08:30: 4 ticks against a long
    r = RR.reference_trade(o, h, l, c, decision=600, latency=5, entry="market", side=1, stop=40, w=1.0, windows=CLOSED)
    assert (r.fill_bar, r.kind, r.exit, r.gross, r.walk_end, r.window) == (606, "f", 931, -6, 930, True)
    l[931] = 100.0 - 10.0                               # 40 ticks: the extreme reaches the stop -- at the stop
    r = RR.reference_trade(o, h, l, c, decision=600, latency=5, entry="market", side=1, stop=40, w=1.0, windows=CLOSED)
    assert (r.kind, r.exit, r.gross) == ("s", 931, -40)
    o[931:] = np.nan                                    # the day's bars end before the window: the last close stands
    r = RR.reference_trade(o, h, l, c, decision=600, latency=5, entry="market", side=1, stop=40, w=1.0, windows=CLOSED)
    assert (r.kind, r.exit, r.gross) == ("f", 930, 0)


def test_no_fill_on_the_bar_before_the_window_and_none_inside_it():
    o, h, l, c = _flat_day()
    # live 928 (the bar stamped 08:28, index 929) is the last bar a market order may fill on before the window
    r = RR.reference_trade(o, h, l, c, decision=923, latency=5, entry="market", side=1, stop=4, w=1.0, windows=CLOSED)
    assert r.fill_bar == 929
    o[929] = np.nan
    r = RR.reference_trade(o, h, l, c, decision=923, latency=5, entry="market", side=1, stop=4, w=1.0, windows=CLOSED)
    assert r.admitted and not r.filled                   # the bar stamped 08:29 (index 930) is never a fill
    r = RR.reference_trade(o, h, l, c, decision=930, latency=5, entry="market", side=1, stop=4, w=1.0, windows=CLOSED)
    assert not r.admitted                                # live 935, inside the window


# ------------------------------------------------------------------------------------------------ the route against it


def _design(sp):
    d = RW.base_point(sp)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=60, last=300, S1=1.5, S2=2.0)
    d = RW.with_slot(sp, d, "ny_am.0", T1="p14", T4=3, T5="limit", first=30, last=120, S1=0.3, S2=1.0)
    d = RW.with_slot(sp, d, "ny_pm.0", T1="p14", T4=2, T5="market", first=0, last=120, S1=0.05, S2=2.5)
    for name in sp.names():
        d.setdefault(name, None)
    return d


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    sp = RW.space()
    with RW.s1_loaded():
        rt = SR.route(sp, _design(sp), side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    return {"hist": hist, "cal": cal, "rt": rt}


def _check(world, out):
    rt, hist, cal = world["rt"], world["hist"], world["cal"]
    probe = T.P14Breakout(latency=5, entry="market", first=T.RTH_OPEN, last=T.P14_LAST)

    def windows_of(i):
        return RR.windows_from_context(SR._context(probe, cal, hist, i, None))

    comps = {s.name: {"latency": s.latency, "entry": s.entry} for s in rt.slots}
    return RR.check_table(out, hist, windows_of, comps)


def _build(world):
    return SR.build(world["rt"], world["hist"], **RW.build_kw(world["hist"], world["cal"]))


def test_the_routes_table_is_the_reference_row_for_row(world):
    diffs, counts = _check(world, _build(world))
    assert diffs == []
    assert counts["rows"] > 50
    for k in ("kind_t", "kind_s", "kind_f", "flat_window", "flat_base"):
        assert counts.get(k, 0) > 0, (k, counts)


def test_a_route_without_the_windows_rebooking_differs(world, monkeypatch):
    monkeypatch.setattr(T, "flatten_bar", lambda o, er, base: None)
    diffs, _ = _check(world, _build(world))
    assert diffs and {d["field"] for d in diffs} & {"exit", "gross"}


def test_a_walker_whose_stop_needs_a_tick_more_differs(world, monkeypatch):
    orig = W.walk

    # the mutant: the stop reached a tick beyond S (its booking kept at -S), the targets unchanged
    def mutant(o, h, l, c, fb, fp, sd, rest, bl, **k):
        bl = list(bl)
        out = orig(o, h, l, c, fb, fp, sd, rest, [(S + 1, R, T_) for (S, R, T_) in bl], **k)
        out["gross"][out["kind"] == W.STOP] = -bl[0][0]
        return out

    monkeypatch.setattr(W, "walk", mutant)
    diffs, _ = _check(world, _build(world))
    assert diffs


def test_a_reference_without_the_window_differs(world, monkeypatch):
    out = _build(world)
    monkeypatch.setattr(RR, "stretch", lambda live, expires, windows: (True, expires, RR.BASE_END, False))
    diffs, _ = _check(world, out)
    assert diffs

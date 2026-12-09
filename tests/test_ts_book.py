"""Q-294: the trigger screen's book, walk, costs and r0 (`extended/ts_book.py`, F-14 sections 5 and 9), on hand-built
days only -- never a real bar.

What is held:
* **the book's five-account rule**: at most five trades a session, each on its own account, the sixth admitted offer
  skipped as `accounts`; the rotation kept across sessions (the next account in rotation);
* **the one-position rule**: an offer arriving while a position is open is skipped (`position`), one in the five
  minutes after an exit (`gap`), one while an order works (`order`); no two positions ever overlap;
* the side is the variant's own (`side_of`), never the coin; a stop refused by the caps stands the offer aside, uses
  no account and keeps nothing busy;
* **r0 at the least cost** (section 9): -(entry ticks x tv + fee) / (S x tv) -- one tick on a market fill, none on a
  resting fill, no exit tick (the target's) -- computed here by hand; the excess is net R - r0; mutation (iv) doubles r0.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pytest

from extended import triggers as T
from extended import ts_book as TB
from extended import walker as W

P = 13000.0
FEE = 1.2
COSTS = W.Costs(FEE, 0.5, 1.0)


def flat_day(price: float = P) -> list[np.ndarray]:
    a = np.full(1441, price)
    a[0] = np.nan
    return [a.copy(), a.copy(), a.copy(), a.copy()]


def churning_day() -> list[np.ndarray]:
    """Every bar from 09:00 opens at P and spans ten ticks either side: a market fill's bracket of four ticks
    settles on its fill bar, stop first."""
    d = flat_day()
    for s in range(W.slot(9, 0), W.slot(15, 10)):
        j = s + 1
        d[0][j], d[1][j], d[2][j], d[3][j] = P, P + 10 * T.TICK, P - 10 * T.TICK, P
    return d


def hist_of(*days, dates=None) -> T.History:
    n = len(days)
    dates = dates or [f"2021-03-{3 + k:02d}" for k in range(n)]
    return T.History.from_arrays(dates, ["NQH1"] * n, *[np.stack([d[q] for d in days]) for q in range(4)])


@dataclass(frozen=True)
class Marks:
    """A hand trigger: market offers at the given alerts (live five minutes later)."""

    alerts: tuple[int, ...]
    source: str = field(default="hand", init=False)

    def offers(self, data, i, ctx):
        return [T.Offer("p16", ctx.session, a, 0, a, a + 5, T.MARKET, tag="hand") for a in self.alerts]


def test_five_accounts_at_most_and_the_rotation():
    hist = hist_of(churning_day(), churning_day())
    trig = Marks(tuple(W.slot(9, 0) + 10 * k for k in range(8)))
    book = TB.Book()
    d0 = TB.book_day(trig, lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=book,
                     stop=4)
    assert len(d0.trades) == 5
    assert [t["account"] for t in d0.trades] == [0, 1, 2, 3, 4]
    assert [r for _, r in d0.skipped] == ["accounts"] * 3
    trig2 = Marks((W.slot(9, 0), W.slot(9, 10)))
    book2 = TB.Book()
    a = TB.book_day(trig2, lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=book2, stop=4)
    b = TB.book_day(trig2, lambda o: -1, hist, 1, T.DayContext(1, hist.days[1]), w=1.0, costs=COSTS, book=book2, stop=4)
    assert [t["account"] for t in a.trades] == [0, 1] and [t["account"] for t in b.trades] == [2, 3]
    assert {t["side"] for t in b.trades} == {-1}                            # the variant's own side, never a coin


def test_one_position_at_a_time_and_the_gap():
    d = flat_day()                                       # a flat day: a market position runs to the flatten
    hist = hist_of(d)
    trig = Marks((W.slot(9, 0), W.slot(9, 1), W.slot(10, 0)))
    day = TB.book_day(trig, lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=TB.Book(),
                      stop=4)
    assert len(day.trades) == 1 and [r for _, r in day.skipped] == ["position", "position"]
    hist = hist_of(churning_day())
    trig = Marks((W.slot(9, 0), W.slot(9, 3), W.slot(9, 11)))   # live 09:05 fills and exits on that bar (ends 09:06)
    day = TB.book_day(trig, lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=TB.Book(),
                      stop=4)
    assert [r for _, r in day.skipped] == ["gap"]                # live 09:08 inside the five minutes after 09:06
    assert len(day.trades) == 2
    for a, b in zip(day.trades, day.trades[1:]):
        assert b["fill_slot"] >= a["exit_slot"] + T.GAP_MINUTES


def test_an_unfilled_limit_keeps_the_book_busy():
    hist = hist_of(flat_day())

    @dataclass(frozen=True)
    class Lim:
        source: str = "hand"

        def offers(self, data, i, ctx):
            a = W.slot(9, 0)
            return [T.Offer("p14", ctx.session, a, 0, a, a + 5, T.LIMIT, P - 40 * T.TICK, expires=a + 34, tag="brk30+"),
                    T.Offer("p14", ctx.session, a + 10, 0, a + 10, a + 15, T.MARKET, tag="brk30+")]

    day = TB.book_day(Lim(), lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=TB.Book(),
                      stop=4)
    assert day.trades == [] and [r for _, r in day.skipped] == ["order"]


def test_a_stop_refused_stands_aside_and_uses_nothing():
    hist = hist_of(churning_day())
    trig = Marks((W.slot(9, 0), W.slot(9, 10)))
    calls = []

    def stop_of(off):
        calls.append(off.alert)
        return (None, "below_floor", 1.0) if len(calls) == 1 else (4, "", 1.0)

    day = TB.book_day(trig, lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0, costs=COSTS, book=TB.Book(),
                      stop_of=stop_of)
    assert [r for _, r in day.stood_aside] == ["below_floor"] and len(day.trades) == 1
    assert day.trades[0]["account"] == 0


def test_r0_by_hand_and_the_excess():
    S = 20
    assert TB.r0(S, W.MARKET, COSTS) == pytest.approx(-(1 * 0.5 + FEE) / (S * 0.5))
    assert TB.r0(S, W.LIMIT_ENTRY, COSTS) == pytest.approx(-FEE / (S * 0.5))
    assert TB.r0(S, W.STOP_ENTRY, COSTS) == pytest.approx(-FEE / (S * 0.5))
    assert TB.r0_twice(S, W.MARKET, COSTS) == pytest.approx(2 * TB.r0(S, W.MARKET, COSTS))
    hist = hist_of(churning_day())
    day = TB.book_day(Marks((W.slot(9, 0),)), lambda o: 1, hist, 0, T.DayContext(0, hist.days[0]), w=1.0,
                      costs=COSTS, book=TB.Book(), stop=4)
    t = day.trades[0]
    assert t["kind"] == "s" and t["gross_ticks"] == -4                     # the tie settles stop first
    net = -4 / 4 - (1 * 0.5 + FEE + 1 * 0.5) / (4 * 0.5)
    assert t["net_r"] == pytest.approx(net)
    assert t["excess"] == pytest.approx(net - TB.r0(4, W.MARKET, COSTS))
    assert t["excess"] < 0


def test_the_week_key():
    assert TB.week_key("2021-01-04") == (2021, 1) and TB.week_key("2021-01-03") == (2020, 53)
    assert TB.week_key("2021-01-04", -1) == (2020, 53) and TB.week_key("2021-01-08", -1) == (2021, 1)

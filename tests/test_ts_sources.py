"""Q-294: the trigger screen's new sources (`extended/ts_sources.py`, F-14 sections 5, 6 and 17), on synthetic bars
only -- never a real bar.

What is held, each written before its source's code (section 17's list):
* **shift-invariance per source** (feature-rules section 2; F-14 section 6's guard; the red team's B-1): every bar
  stamped at or after a cut replaced by a seeded random walk, and separately deleted, leaves every offer of the day
  whose alert is at or before the cut unchanged (its alert, live slot, level, tag, entry, void). The cuts are **every
  offer's own alert and decision (a ticket's publish moment) on every day of the series**, plus fixed clock cuts on a
  roll day, the first day after a DST change and an ordinary day (the session's first minutes and later, with and
  without a news window); each source compares offers, at cuts at its own alerts (not vacuous); **a planted one-bar
  look-ahead per bar-scanning source** (pdhl, vwap beyond and reject, sweep pd and on, gap, ext, vsurge, and the p14
  and rl3 wrappers: `leaky_bars`) fails under replace and under delete, beside the five-minute `LeakyExt`;
* **a hand-computed day per category** (its alert, level, side, entry and live slot), the expected values computed
  here by hand from the bars, not by the source;
* **a `market` entry refused below L = 5** and **a `ticket` refused when published less than five minutes before it
  can fill**;
* **the closed window and a news window refusing a live slot inside them, the refused offer leaving its level armed**;
* **the date rules** (section 16): a 2022 session refused under no purpose, an exploratory purpose and ts_choose, by
  every new source and by p14 and rl3 under F-14's wrappers; admitted under a ts_rank grant; 2024 refused always;
* the sides' closed vocabulary (`trigger_sides`) and the latency cells (`lever_space.latency_cells`).

Seeds: stream 1 of F-14's block only (section 14), keys `[block, 1, i]`, i fixed here per case.
"""
from __future__ import annotations

import math
from dataclasses import replace
from datetime import date

import numpy as np
import pandas as pd
import pytest

from extended import features as F
from extended import lever_space as LS
from extended import synthetic_bars as sb
from extended import trigger_sides as SD
from extended import triggers as T
from extended import ts_reader as TR
from extended import ts_screen as TSS
from extended import ts_sources as SRC
from extended import walker as W

pytestmark = pytest.mark.records  # reads DECISIONS.md through the trigger library's overnight guard

P = 13000.0
TK = T.TICK
CUT_DAYS = ("2021-03-12", "2021-03-15", "2021-03-24")          # the roll (NQH1 -> NQM1), after DST, ordinary
CUT_TIMES = ((8, 29), (8, 30), (9, 0), (9, 6), (9, 31), (10, 17), (12, 0), (13, 0))
#: case indices on stream 1 (section 14): the series (0), then one replacement walk per (day, slot) cut,
#: I_CUTS + day x 1441 + slot (10 000 to about 46 000; the other modules' stream-1 cases lie outside it)
I_SERIES, I_CUTS = 0, 10_000


# ------------------------------------------------------------------------------------------------ helpers


@pytest.fixture(scope="module")
def bars() -> pd.DataFrame:
    return sb.generate(sb.Spec(date(2021, 2, 22), date(2021, 3, 26), seed=TSS.key(TSS.STREAM_TESTS, I_SERIES)))


@pytest.fixture(scope="module")
def cal():
    return F.load_calendars()


@pytest.fixture(scope="module")
def data(bars, cal) -> SRC.ScreenData:
    return SRC.ScreenData.from_bars(bars, cal)


def ctx_of(data, i: int, **kw) -> T.DayContext:
    return T.DayContext(i, data.hist.days[i], **kw)


def okey(o: T.Offer) -> tuple:
    lv = o.level if math.isfinite(o.level) else "nan"
    return (o.source, o.session, o.decision, o.sub, o.alert, o.live, o.entry, lv, o.role, o.expires, o.group,
            o.rewrite, o.tag, o.void)


def thresholds(data) -> tuple[float, float]:
    """Thresholds from the synthetic series' own marks (a test's, not stage A's): low enough that both fire."""
    e = np.abs(data.feats["ext_ma60"])
    v = data.feats["vol_5"]
    return float(np.nanquantile(e, 0.8)), float(np.nanquantile(v, 0.8))


def sources(data) -> dict[str, object]:
    xq, vq = thresholds(data)
    return {"pdhl": SRC.PDHLMarket(), "vwap_s_beyond": SRC.VWAPBand("session", 1, "beyond"),
            "vwap_d_reject": SRC.VWAPBand("day", 1, "reject"), "sweep_pd": SRC.Sweep("pd", 15),
            "sweep_on": SRC.Sweep("on", 5), "gap": SRC.Gap(0.01), "ext": SRC.Ext(xq), "vsurge": SRC.VSurge(vq),
            "p14": SRC.Library(T.P14Breakout(5, "market", first=W.slot(8, 55))),
            "rl3": SRC.Library(T.RL3Tickets("on", T.RL3_CUTOFFS[-1]))}


NEWS = (T.Window(W.slot(9, 25), W.slot(9, 35), "news", "test"),)


# ------------------------------------------------------------------------------------------------ shift-invariance
#
# The red team's B-1 (Q294_BUILD_REDTEAM_2026-12-09): the cuts are every offer's own alert and decision (a ticket's
# publish moment) on every day of the series -- each source's own offers', so a source that reads one bar past its
# alert sees that bar replaced or deleted at its own cut -- plus the fixed clock cuts on the three cut days (the
# session's first minutes, the roll, DST), with and without a news window there. Each cut is built once and every
# source is compared at it (the offers with alert at or before the cut, unchanged). The series is cut after the day
# read (a causal source's day depends on no later day: a stronger delete). Planted one-bar look-aheads, one per
# bar-scanning source, must fail under both replace and delete.


def hhmm(slot: int) -> tuple[int, int]:
    m = (int(slot) + 17 * 60) % (24 * 60)
    return m // 60, m % 60


def cut_case(i: int, slot: int) -> int:
    """The replacement walk's case index on stream 1: one a (day, slot), disjoint from every other case here."""
    return I_CUTS + int(i) * T.DAY_SLOTS + int(slot)


def honest_build(cal):
    return lambda b: SRC.ScreenData.from_bars(b, cal)


def leaky_bars(bars: pd.DataFrame) -> pd.DataFrame:
    """A planted one-bar look-ahead for every reading at once (hist, volume, the library's marks): each bar restamped a
    minute earlier, so the bar stamped a - 1 -- the last one a source may read at alert a -- is the real bar stamped a,
    still open at a. A bar the restamp moves into another trading day (the session's first) is dropped."""
    b = bars.copy()
    b["ts"] = b["ts"] - 60
    shifted = (pd.to_datetime(b["ts"], unit="s", utc=True).dt.tz_convert(sb.CHICAGO).dt.tz_localize(None)
               + pd.Timedelta(hours=7))
    keep = shifted.dt.strftime("%Y-%m-%d").to_numpy() == bars["day"].astype(str).to_numpy()
    return b[keep].reset_index(drop=True)


def leaky_build(cal):
    return lambda b: SRC.ScreenData.from_bars(leaky_bars(b), cal)


def _check_cuts(bars, cal, srcs: dict, which: str, build, *, days=None) -> dict[str, list[int]]:
    """Every cut of every day (the block comment above); returns, per source, [offers compared, cuts at its own
    alert or decision that compared at least one offer]. Raises AssertionError at the first changed offer."""
    data = build(bars)
    counts = {n: [0, 0] for n in srcs}
    dstr = bars["day"].astype(str)
    for i, d in enumerate(data.hist.days):
        if days is not None and d not in days:
            continue
        upto = bars[dstr <= d].reset_index(drop=True)
        fixed = {W.slot(hh, mm) for hh, mm in CUT_TIMES} if d in CUT_DAYS else set()
        for windows in (((), NEWS) if d in CUT_DAYS else ((),)):
            ctx = ctx_of(data, i, windows=windows)
            base = {n: src.offers(data, i, ctx) for n, src in srcs.items()}
            own = {n: {s for o in offs for s in (int(o.alert), int(o.decision))} for n, offs in base.items()}
            for s in sorted(set().union(*own.values()) | fixed):
                if not 0 < s < T.DAY_SLOTS - 1:
                    continue
                cut = sb.ts_of(d, *hhmm(s))
                if which == "replace":
                    alt = sb.replace_from(upto, cut, seed=TSS.key(TSS.STREAM_TESTS, cut_case(i, s)))
                else:
                    alt = upto[upto["ts"] < cut].reset_index(drop=True)
                d2 = build(alt)
                j = d2.hist.days.index(d)
                ctx2 = ctx_of(d2, j, windows=windows)
                for n, src in srcs.items():
                    want = [okey(o) for o in base[n] if o.alert <= s]
                    got = [okey(o) for o in src.offers(d2, j, ctx2) if o.alert <= s]
                    assert got == want, (n, d, hhmm(s), which, windows != ())
                    counts[n][0] += len(want)
                    counts[n][1] += int(s in own[n] and bool(want))
    return counts


def _invariance(data, bars, cal, src, which: str, *, build=None):
    """The harness for one source (the red team's probe calls it so) or a dict of sources: the cuts above at every
    offer's own alert on every day; returns the offers compared (an int for one source, a dict for several)."""
    one = not isinstance(src, dict)
    srcs = {"src": src} if one else src
    counts = _check_cuts(bars, cal, srcs, which, build or honest_build(cal))
    return counts["src"][0] if one else counts


@pytest.mark.parametrize("which", ["replace", "delete"])
def test_shift_invariance_every_source(data, bars, cal, which):
    """Every source unchanged at every cut, and none vacuous: each compares offers, and at cuts at its own alerts."""
    counts = _invariance(data, bars, cal, sources(data), which)
    for name, (compared, own_cuts) in counts.items():
        assert compared > 0 and own_cuts > 0, (name, compared, own_cuts)


def test_every_source_fires_somewhere(data):
    """Not vacuous: each source offers on some day of the series (an admitted offer, not only voids)."""
    for name, src in sources(data).items():
        n = 0
        for i in range(len(data.hist.days)):
            ctx = ctx_of(data, i)
            kept, _ = T.admit(src.offers(data, i, ctx), ctx)
            n += len(kept)
        assert n > 0, name


class LeakyExt(SRC.Ext):
    """A positive control: reads the mark after its alert (one mark too far)."""

    def offers(self, data, i, ctx):
        f = dict(data.feats)
        e = f["ext_ma60"].copy()
        e[:, :-1] = e[:, 1:]
        f["ext_ma60"] = e
        return SRC.Ext.offers(self, replace(data, feats=f), i, ctx)


def test_the_harness_catches_a_leaky_source(data, bars, cal):
    xq, _ = thresholds(data)
    with pytest.raises(AssertionError, match=r"\('src',"):          # the harness's own assertion (n-1)
        _invariance(data, bars, cal, LeakyExt(xq), "replace")


@pytest.mark.parametrize("which", ["replace", "delete"])
@pytest.mark.parametrize("name", ["pdhl", "vwap_s_beyond", "vwap_d_reject", "sweep_pd", "sweep_on", "gap", "ext",
                                  "vsurge", "p14", "rl3"])
def test_a_one_bar_look_ahead_is_caught(data, bars, cal, name, which):
    """The red team's B-1 remedy 3: each bar-scanning source (and the p14 and rl3 wrappers) given a one-bar look-ahead
    (`leaky_bars`: at alert a it reads the bar stamped a) fails the harness, under replace and under delete."""
    src = gap_control(bars, cal) if name == "gap" else sources(data)[name]
    with pytest.raises(AssertionError, match=rf"\('{name}',"):       # the harness's own assertion (n-1)
        _check_cuts(bars, cal, {name: src}, which, leaky_build(cal))


def gap_control(bars, cal) -> SRC.Gap:
    """The gap's control threshold. Its offer reads the last close stamped <= 08:29 only through the gap's sign and
    whether |gap| >= g, so a one-bar leak (the 08:30 close read instead) shows only where it moves |gap| across g or
    flips its sign -- under `delete` the leaked bar is merely absent and the 08:29 close stands in. The control's g is
    set halfway between the leaky |gap| with and without the 08:30 bar on the day the leak moves it most (a
    constructed control, as a hand day is); any source reading that bar then changes its offer at the 08:30 cut.
    The day is one where the leaky |gap| is the larger (Q-296): the leaky source then offers on it, so the harness cuts
    at that offer's own alert; a day where only the cut series crosses g has no offer to cut at (on F-15's series the
    largest move was such a day, and `delete` saw nothing)."""
    build = leaky_build(cal)
    full = build(bars)
    k = full.mark_index(T.RTH_OPEN)
    dstr = bars["day"].astype(str)
    best = (0.0, None)
    for i, d in enumerate(full.hist.days):
        upto = bars[dstr <= d]
        cut = build(upto[upto["ts"] < sb.ts_of(d, 8, 30)].reset_index(drop=True))
        a, b = abs(float(full.feats["gap"][i, k])), abs(float(cut.feats["gap"][cut.hist.days.index(d), k]))
        if math.isfinite(a) and math.isfinite(b) and a > b and a - b > best[0]:
            best = (abs(a - b), 0.5 * (a + b))
    assert best[1] is not None and best[0] > 0, "no day where the leaked 08:30 bar moves the gap"
    return SRC.Gap(best[1])


def test_the_leaky_bars_are_one_bar_ahead(bars):
    """The control's own check: the restamped series reads at index a (bar stamped a - 1) the real bar stamped a."""
    h = T.History.from_bars(bars)
    lk = T.History.from_bars(leaky_bars(bars))
    i = h.days.index("2021-03-24")
    a = W.slot(10, 0)
    assert lk.c[i, a] == h.c[i, a + 1] and lk.c[i, a] != h.c[i, a]


# ------------------------------------------------------------------------------------------------ hand-built days


def flat_day(price: float = P) -> list[np.ndarray]:
    a = np.full(1441, price)
    a[0] = np.nan
    return [a.copy(), a.copy(), a.copy(), a.copy()]


def set_bar(day, stamped: int, o: float, h: float, lo: float, c: float) -> None:
    j = int(stamped) + 1
    day[0][j], day[1][j], day[2][j], day[3][j] = o, h, lo, c


def hand_data(prev, day, *, vol=None, feats=None) -> SRC.ScreenData:
    hist = T.History.from_arrays(["2021-03-02", "2021-03-03"], ["NQH1", "NQH1"],
                                 *[np.stack([a, b]) for a, b in zip(prev, day)])
    v = np.ones((2, 1441)) if vol is None else vol
    v[:, 0] = np.nan
    marks = tuple(int(m) for m in F.ALERT_MARKS)
    fs = {k: np.full((2, len(marks)), np.nan) for k in ("gap", "ext_ma60", "vol_5", "ret_5")}
    for k, vals in (feats or {}).items():
        for s, x in vals.items():
            fs[k][1, marks.index(int(s))] = x
    return SRC.ScreenData(hist, v, marks, fs)


def prior_with_range(hi: float, lo: float) -> list[np.ndarray]:
    prev = flat_day()
    set_bar(prev, W.slot(10, 0), P, hi, P, P)
    set_bar(prev, W.slot(11, 0), P, P, lo, P)
    return prev


def side(src, rule, off) -> int:
    return SD.trigger_side(src, rule, off).side


def test_pdhl_market_hand_day():
    prev, day = prior_with_range(13010.0, 12990.0), flat_day()
    set_bar(day, W.slot(9, 20), P, 13010.25, P, 13010.25)                 # closes a tick above the prior high
    for s in range(W.slot(9, 21), W.slot(9, 50)):
        set_bar(day, s, 13010.25, 13010.25, 13010.25, 13010.25)
    set_bar(day, W.slot(10, 5), P, P, 12989.75, 12989.75)                 # closes a tick below the prior low
    data = hand_data(prev, day)
    src = SRC.PDHLMarket()
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live, o.level, o.entry) for o in offs] == [
        ("pd_hi+", W.slot(9, 21), W.slot(9, 26), 13010.0, T.MARKET),
        ("pd_lo-", W.slot(10, 6), W.slot(10, 11), 12990.0, T.MARKET)]
    assert [side(src, "break", o) for o in offs] == [1, -1]
    assert [side(src, "fade", o) for o in offs] == [-1, 1]


def test_pdhl_a_session_opening_beyond_is_no_cross():
    prev, day = prior_with_range(13010.0, 12990.0), flat_day(13020.0)
    data = hand_data(prev, day)
    assert SRC.PDHLMarket().offers(data, 1, T.DayContext(1, "2021-03-03")) == []


def _vwap_by_hand(day, vol, start_idx: int, j: int, b: float) -> tuple[float, float, float]:
    num = den = 0.0
    tps = []
    for k in range(start_idx, j + 1):
        tp = (day[1][k] + day[2][k] + day[3][k]) / 3.0
        tps.append((tp, vol[k]))
        num += tp * vol[k]
        den += vol[k]
    m = num / den
    sd = math.sqrt(sum(v * (tp - m) ** 2 for tp, v in tps) / den)
    return m, m - b * sd, m + b * sd


def test_vwap_beyond_hand_day():
    prev, day = flat_day(), flat_day()
    set_bar(day, W.slot(9, 10), 13001.0, 13001.0, 13001.0, 13001.0)
    vol = np.ones((2, 1441))
    data = hand_data(prev, day, vol=vol)
    j = W.slot(9, 10) + 1
    m, lo, hi = _vwap_by_hand(day, vol[1], T.RTH_OPEN + 1, j, 1.0)
    assert day[3][j] > hi                                                  # the hand check that it is beyond
    src = SRC.VWAPBand("session", 1, "beyond")
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live) for o in offs] == [("vwap_up+", j, j + 5)]
    assert offs[0].level == pytest.approx(hi)
    assert side(src, "revert", offs[0]) == -1 and side(src, "continue", offs[0]) == 1


def test_vwap_reject_hand_day_and_rearm():
    prev, day = flat_day(), flat_day()
    set_bar(day, W.slot(9, 10), 12998.0, 12998.0, 12998.0, 12998.0)       # beyond the lower band
    vol = np.ones((2, 1441))
    data = hand_data(prev, day, vol=vol)
    j0, j1 = W.slot(9, 10) + 1, W.slot(9, 11) + 1                          # the next bar (13000) is back inside
    m, lo, hi = _vwap_by_hand(day, vol[1], T.RTH_OPEN + 1, j0, 2.0)
    assert day[3][j0] < lo
    m1, lo1, hi1 = _vwap_by_hand(day, vol[1], T.RTH_OPEN + 1, j1, 2.0)
    assert lo1 <= day[3][j1] <= hi1
    src = SRC.VWAPBand("session", 2, "reject")
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live) for o in offs] == [("vwap_dn-", j1, j1 + 5)]
    assert side(src, "revert", offs[0]) == 1


def test_sweep_hand_day_and_W():
    prev, day = prior_with_range(13010.0, 12990.0), flat_day()
    set_bar(day, W.slot(9, 15), P, 13010.25, P, 13010.25)                 # trades (and closes) a tick beyond
    for s in range(W.slot(9, 16), W.slot(9, 25)):
        set_bar(day, s, 13010.25, 13010.25, 13010.25, 13010.25)
    set_bar(day, W.slot(9, 25), 13010.25, 13010.25, 13009.0, 13009.0)     # back inside ten minutes later
    data = hand_data(prev, day)
    ctx = T.DayContext(1, "2021-03-03")
    assert SRC.Sweep("pd", 5).offers(data, 1, ctx) == []
    src = SRC.Sweep("pd", 15)
    offs = src.offers(data, 1, ctx)
    a = W.slot(9, 25) + 1
    assert [(o.tag, o.alert, o.live, o.level) for o in offs] == [("sweep_hi+", a, a + 5, 13010.0)]
    assert side(src, "fade", offs[0]) == -1 and side(src, "follow", offs[0]) == 1


def test_gap_hand_day_scheduled_after_a_window():
    data = hand_data(flat_day(), flat_day(), feats={"gap": {T.RTH_OPEN: 0.6}})
    src = SRC.Gap(0.5)
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live, o.entry) for o in offs] == [("gap+", T.RTH_OPEN, T.LIVE_0900, T.MARKET)]
    assert side(src, "fill", offs[0]) == -1 and side(src, "extend", offs[0]) == 1
    win = (T.Window(W.slot(8, 55), W.slot(9, 5), "news", "test"),)
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03", windows=win))
    assert offs[0].live == W.slot(9, 6)
    assert SRC.Gap(0.75).offers(data, 1, T.DayContext(1, "2021-03-03")) == []


def test_ext_hand_day_rearm():
    e = {W.slot(9, 30): 0.5, W.slot(9, 35): 1.2, W.slot(9, 40): 1.5, W.slot(9, 45): 0.3, W.slot(9, 50): 1.1,
         W.slot(9, 55): -1.4}
    data = hand_data(flat_day(), flat_day(), feats={"ext_ma60": e})
    src = SRC.Ext(1.0)
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live) for o in offs] == [
        ("ext+", W.slot(9, 35), W.slot(9, 40)), ("ext+", W.slot(9, 50), W.slot(9, 55)),
        ("ext-", W.slot(9, 55), W.slot(10, 0))]
    assert [side(src, "revert", o) for o in offs] == [-1, -1, 1]


def test_vsurge_hand_day():
    data = hand_data(flat_day(), flat_day(), feats={"vol_5": {W.slot(9, 5): 2.0, W.slot(9, 10): 2.5},
                                                    "ret_5": {W.slot(9, 5): -0.3, W.slot(9, 10): -0.1}})
    src = SRC.VSurge(1.5)
    offs = src.offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [(o.tag, o.alert, o.live) for o in offs] == [("vsurge-", W.slot(9, 5), W.slot(9, 10))]
    assert side(src, "with", offs[0]) == -1 and side(src, "against", offs[0]) == 1


# ------------------------------------------------------------------------------------------------ latency


def test_market_refused_below_L5_and_ticket_refused_inside_five_minutes():
    with pytest.raises(T.TriggerRefused):
        SRC.PDHLMarket(latency=4)
    for L in (3, 2):                         # declared cells, but the screen's own check refuses them below five
        off = T.Offer("vwap", 0, 1000, 0, 1000, 1000 + L, T.MARKET)
        with pytest.raises(T.TriggerRefused):
            SRC.check_offer_latency(off)
    SRC.check_offer_latency(T.Offer("vwap", 0, 1000, 0, 1000, 1005, T.MARKET))
    late = T.Offer("rl3", 0, 956, 0, 956, 960, T.TICKET, 13000.0, 1)      # published 08:56, live 09:00
    with pytest.raises(T.TriggerRefused):
        SRC.check_offer_latency(late)
    SRC.check_offer_latency(T.Offer("rl3", 0, 930, 0, 930, 960, T.TICKET, 13000.0, 1))


def test_latency_cells_and_side_vocabulary():
    assert LS.latency_cells("gap") == (None,)
    for s in ("pdhl", "vwap", "sweep", "ext", "vsurge"):
        assert LS.latency_cells(s) == tuple(LS.declared("latency"))
    assert LS.latency_cells("p14") == tuple(LS.declared("latency"))       # unchanged
    data = hand_data(flat_day(), flat_day(), feats={"gap": {T.RTH_OPEN: 0.6}})
    src = SRC.Gap(0.5)
    off = src.offers(data, 1, T.DayContext(1, "2021-03-03"))[0]
    with pytest.raises(SD.SideRefused):
        SD.trigger_side(src, "fade", off)
    with pytest.raises(SD.SideRefused):
        SD.trigger_side(src, "fill", replace(off, tag="gap*"))
    with pytest.raises(SD.SideRefused):
        SD.trigger_side(SRC.Ext(1.0), "revert", off)


# ------------------------------------------------------------------------------------------------ windows and arming


def test_news_window_refuses_and_leaves_the_level_armed():
    prev, day = prior_with_range(13010.0, 12990.0), flat_day()
    set_bar(day, W.slot(9, 20), P, 13010.25, P, 13010.25)                 # cross: live 09:26, inside the window
    set_bar(day, W.slot(9, 40), P, 13010.25, P, 13010.25)                 # back inside at 09:21, crosses again
    data = hand_data(prev, day)
    win = (T.Window(W.slot(9, 24), W.slot(9, 30), "news", "test"),)
    ctx = T.DayContext(1, "2021-03-03", windows=win)
    offs = SRC.PDHLMarket().offers(data, 1, ctx)
    assert [o.alert for o in offs] == [W.slot(9, 21), W.slot(9, 41)]
    kept, refused = T.admit(offs, ctx)
    assert [o.alert for o in kept] == [W.slot(9, 41)] and [r for _, r in refused] == ["news"]
    no_win = SRC.PDHLMarket().offers(data, 1, T.DayContext(1, "2021-03-03"))
    assert [o.alert for o in no_win] == [W.slot(9, 21)]                      # without the window the arm is spent


def test_closed_window_refuses_and_leaves_the_level_armed():
    prev, day = prior_with_range(13010.0, 12990.0), flat_day()
    set_bar(day, W.slot(8, 49), P, 13010.25, P, 13010.25)                 # alert 08:50, live 08:55: closed window
    set_bar(day, W.slot(9, 30), P, 13010.25, P, 13010.25)
    data = hand_data(prev, day)
    ctx = T.DayContext(1, "2021-03-03")
    offs = SRC.PDHLMarket(first=W.slot(8, 40)).offers(data, 1, ctx)
    kept, refused = T.admit(offs, ctx)
    assert [r for _, r in refused] == ["closed"] and [o.alert for o in kept] == [W.slot(9, 31)]


def test_vwap_band_side_stays_armed_after_a_refusal():
    prev, day = flat_day(), flat_day()
    set_bar(day, W.slot(9, 10), 13001.0, 13001.0, 13001.0, 13001.0)
    set_bar(day, W.slot(9, 50), 13001.0, 13001.0, 13001.0, 13001.0)
    data = hand_data(prev, day, vol=np.ones((2, 1441)))
    win = (T.Window(W.slot(9, 13), W.slot(9, 20), "news", "test"),)
    ctx = T.DayContext(1, "2021-03-03", windows=win)
    offs = SRC.VWAPBand("session", 1, "beyond").offers(data, 1, ctx)
    kept, refused = T.admit(offs, ctx)
    assert [o.alert for o in kept] == [W.slot(9, 50) + 1] and len(refused) == 1


# ------------------------------------------------------------------------------------------------ the date rules


def _ranking_day_data():
    hist = T.History.from_arrays(["2021-12-31", "2022-01-03"], ["NQH2", "NQH2"],
                                 *[np.stack([a, b]) for a, b in zip(flat_day(), flat_day())])
    marks = tuple(int(m) for m in F.ALERT_MARKS)
    fs = {k: np.zeros((2, len(marks))) for k in ("gap", "ext_ma60", "vol_5", "ret_5")}
    return SRC.ScreenData(hist, np.ones((2, 1441)), marks, fs)


def _all_screen_sources(grant=None):
    return [SRC.PDHLMarket(grant=grant), SRC.VWAPBand("day", 1, "beyond", grant=grant), SRC.Sweep("on", 5, grant=grant),
            SRC.Gap(0.5, grant=grant), SRC.Ext(1.0, grant=grant), SRC.VSurge(1.0, grant=grant),
            SRC.Library(T.P14Breakout(5, "market", first=W.slot(8, 55)), grant=grant),
            SRC.Library(T.RL3Tickets("on", T.RL3_CUTOFFS[-1]), grant=grant)]


def test_a_ranking_year_session_is_refused_without_a_rank_grant():
    data = _ranking_day_data()
    ctx = T.DayContext(1, "2022-01-03")
    door = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    choose = door.choose(declaration=TSS.DECLARATION_REL, run="r1", role="run1", what="test")
    for g in (None, choose):
        for src in _all_screen_sources(g):
            with pytest.raises(TR.RankingYearsRefused):
                src.offers(data, 1, ctx)
    for src in _all_screen_sources():
        src.offers(data, 0, T.DayContext(0, "2021-12-31"))                  # the choice years: no grant needed


def test_a_rank_grant_admits_2022_and_nothing_admits_2024():
    data = _ranking_day_data()
    door = TR.LedgerDoor(lambda a, b: pd.DataFrame())
    rc = door.choose(declaration=TSS.DECLARATION_REL, run="r2", role="recompute", what="test")
    door.finish(rc)
    g = door.rank(declaration=TSS.DECLARATION_REL, categories=TSS.CATEGORIES, run="r2", freeze_rel="f",
                  freeze_sha256="0" * 64, what="test")
    for src in _all_screen_sources(g):
        src.offers(data, 1, T.DayContext(1, "2022-01-03"))
    with pytest.raises(TR.RankingYearsRefused):
        TR.check_session("2024-01-02", g)
    with pytest.raises(TR.TSReadRefused):
        replace(g, purpose=TSS.TS_RANK, run="forged")                       # a grant cannot be made by hand


def test_the_gap_controls_threshold_passes_honestly(bars, cal):
    """The constructed threshold is not what fails: the honest gap at that g passes every cut, under both modes."""
    g = gap_control(bars, cal)
    for which in ("replace", "delete"):
        counts = _check_cuts(bars, cal, {"gap": g}, which, honest_build(cal))
        assert counts["gap"][0] > 0

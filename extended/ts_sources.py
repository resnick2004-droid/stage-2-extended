"""Q-294, Q-296: the trigger screen's new sources (F-15 sections 5, 6 and 17) on the trigger library's interface
(`extended.triggers`: offers with a moment, a level and an entry, never a side), and the wrappers that put P-14 and
RL3 as built under the screen's date rules.

    from extended import ts_sources as SRC
    data = SRC.ScreenData.from_bars(bars)                  # the trigger library's History, volume, the features
    src = SRC.VWAPBand("session", 2, "reject")             # or PDHLMarket(), Sweep("on", 15), Gap(0.5), Ext(x_q), ...
    offers = src.offers(data, i, ctx)                      # day i's offers; refused ones kept, so they are counted
    side = trigger_sides.trigger_side(src, "revert", offer).side

**The clock** is the library's: a slot is minutes after 17:00 CT; day arrays are indexed by each bar's END, so the
bar stamped s is index s + 1 and its close is known at s + 1. **An offer's alert is the index of the bar whose close
completes its event** (the bar's end); it reads only bars stamped at or before alert - 1 (feature-rules section 1).
A `market` offer goes live at alert + L (L = `triggers.REFERENCE_L`, five: F-15 section 5); the gap's `scheduled`
order at 09:00, or the first minute after a window covering it.

**Arming** (F-15 section 5, "a refused offer uses nothing"): each level, band side or sign arms once a session; an
event whose offer `triggers.admit` would refuse (a window, the closed window, the calendar) is emitted -- so it is
counted -- and leaves its level armed: the next qualifying event of the session can still trigger. An admitted offer
spends the arm; whether the book then takes it (busy, five accounts) does not re-arm it (the book's skip is counted
by the book: an interpretation, the declaration says only that a skipped offer is counted).

**The sources** (each `source` name is its category; tags end in the event's sign, `trigger_sides.SCREEN_TAGS`):

* `PDHLMarket` -- 6.1's `market` entry: the prior regular session's high and low (`triggers.rl3_levels(kind="pd")`,
  its levels and void rules); from the 09:00 alert to the 13:00 alert, the first one-minute close beyond a level by at
  least one tick (c >= hi + tick; c <= lo - tick) whose previous close (the last bar before it) was inside (c <= hi;
  c >= lo) -- a cross, never a session that opened beyond. Tags `pd_hi+`, `pd_lo-`. (6.1's `ticket` entry is RL3's
  `pd` tickets exactly: `Library(T.RL3Tickets("pd", cutoff))`.)
* `VWAPBand(anchor, b, event)` -- 6.2: VWAP_t = sum(tp v) / sum(v) and sigma_t = sqrt(sum(v (tp - VWAP_t)^2) / sum(v))
  over the anchor's bars stamped up to t - 1 -- at an alert, the bar just closed included (tp = (h + l + c) / 3;
  `session` from the bar stamped 08:30, `day` from 17:00), at least 30 bars, the band VWAP +/- b sigma. `beyond`: the
  first close strictly beyond a band side; `reject`: after a close beyond, the first close back inside (at or within
  the band) within 30 minutes of the excursion's first close beyond (an excursion not back inside in 30 minutes lapses
  and the side waits for a close inside before a new one starts). A side re-arms after a close strictly back across
  VWAP_t. Alerts 09:00 to 13:00 (events read from the 09:00 alert on). Tags `vwap_up+`, `vwap_dn-`.
* `Sweep(level, W)` -- 6.3: `pd` or `on` (`triggers.rl3_levels`); from the bar stamped 09:00, a bar trading beyond a
  level by at least one tick (h >= hi + tick; l <= lo - tick) whose previous close was inside, then the first close
  back inside (c <= hi; c >= lo) on that bar or within W minutes of it (bars stamped up to W minutes later); alert at
  that close's bar end, to 13:00. Tags `sweep_hi+`, `sweep_lo-` (the sweep's direction: a fade sells a failed high
  sweep).
* `Gap(g)` -- 6.6: the feature library's `gap` at the 08:30 mark (`features.compute`: the last close stamped at or
  before 08:29 less the prior regular close, over atr14; NaN across a roll), an offer when |gap| >= g; decision and
  alert 08:30, `scheduled` market order live at 09:00 or the first minute after a window covering it; latency-free.
  Tags `gap+`, `gap-`; NaN voids the offer (`no_gap`, counted).
* `Ext(x_q)` -- 6.7: the library's `ext_ma60` at its five-minute marks 09:30 to 13:00; an offer when |ext| >= x_q
  (x_q frozen at stage A); a sign re-arms after |ext| falls below x_q at a mark. Tags `ext+`, `ext-`.
* `VSurge(v_q)` -- 6.8: the library's `vol_5` at its marks 09:00 to 13:00, an offer when vol_5 >= v_q and `ret_5` is not
  zero, its sign the move's; a sign re-arms after vol_5 falls below v_q. Tags `vsurge+`, `vsurge-`.
* `Library(trigger)` -- P-14's breakout timing or RL3's tickets as built (`triggers.P14Breakout`, `triggers.RL3Tickets`),
  under the screen's date rules ("`p14` and `rl3` refuse it under this file's id").

**The date rules** (section 16): every source here refuses a session from 2022-01-03 on unless it holds a live
`ts_rank` grant, and anything from 2024-01-02 on (`ts_reader.check_session`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping

import numpy as np
import pandas as pd

from extended import features as F
from extended import triggers as T
from extended import ts_reader as TR
from extended import ts_screen as TSS

TASK = "Q-296"
TICK = T.TICK
L5 = T.REFERENCE_L
ALERT_0900 = T.LIVE_0900                     # 960: the bar stamped 08:59 closes at 09:00
ALERT_0930 = F.slot(9, 30)
ALERT_1300 = F.slot(13, 0)                   # 1200
SWEEP_FIRST_BAR = T.LIVE_0900 + 1            # the index of the bar stamped 09:00
VWAP_MIN_BARS = 30
REJECT_MINUTES = 30
ANCHORS = {"session": T.RTH_OPEN + 1, "day": 1}  # the index of the anchor's first bar (stamped 08:30; 17:00)
EVENTS = ("beyond", "reject")
SWEEP_LEVELS = ("pd", "on")


# ------------------------------------------------------------------------------------------------ the data


@dataclass(frozen=True)
class ScreenData:
    """The trigger library's `History`, the volume in the same layout (`v`, column j the bar ending j), and the four
    library features the screen reads at the library's alert marks (`feats[name]` of shape [days, marks])."""

    hist: T.History
    v: np.ndarray
    marks: tuple[int, ...]
    feats: Mapping[str, np.ndarray]

    @classmethod
    def from_bars(cls, bars: pd.DataFrame, calendars: Any = None) -> "ScreenData":
        hist = T.History.from_bars(bars)
        g = F.grid(bars)
        v = np.concatenate([np.full((len(g.days), 1), np.nan), g.V], axis=1)
        marks = tuple(int(m) for m in F.ALERT_MARKS)
        cal = calendars if calendars is not None else F.load_calendars()
        X = F.compute(bars, marks, cal)
        n, k = len(g.days), len(marks)
        if tuple(X["day"].iloc[::k]) != hist.days:
            raise ValueError("the features' days are not the history's")
        feats = {name: X[name].to_numpy(dtype=float).reshape(n, k) for name in ("gap", "ext_ma60", "vol_5", "ret_5")}
        return cls(hist, v, marks, feats)

    def mark_index(self, s: int) -> int:
        return self.marks.index(int(s))


def _ffill(c: np.ndarray) -> np.ndarray:
    """The close as of each index: the close of the last present bar at or before it (NaN before the first)."""
    idx = np.where(~np.isnan(c), np.arange(c.size), -1)
    np.maximum.accumulate(idx, out=idx)
    out = c[np.maximum(idx, 0)].astype(float)
    out[idx < 0] = np.nan
    return out


def check_offer_latency(off: T.Offer) -> None:
    """F-15 section 5's latency for every offer the screen trades: a `market` or `limit` order goes live at least
    L = 5 minutes after its alert (L = 3 and 2 are the survey's lever, not screened); a `ticket` is published, and a
    `scheduled` order decided, at least five minutes before it can fill (`triggers.check_latency` at the reference L,
    the latency-free cell's own requirement)."""
    T.check_latency(off, T.REFERENCE_L)


def _admissible(off: T.Offer, ctx: T.DayContext) -> bool:
    return bool(T.admit([off], ctx)[0])


@dataclass(frozen=True)
class _Base:
    def _check(self, ctx: T.DayContext) -> None:
        TR.check_session(ctx.date, getattr(self, "grant", None), what=f"source {self.source}")


# ------------------------------------------------------------------------------------------------ pdhl's market entry


@dataclass(frozen=True)
class PDHLMarket(_Base):
    latency: int = L5
    first: int = ALERT_0900
    last: int = ALERT_1300
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="pdhl", init=False)
    latency_free: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        T._latency("pdhl", self.latency)

    def calendar_reads(self) -> tuple[bool, bool]:
        return True, True                          # P_ref (the bar stamped 08:29) voids the levels as RL3's do

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        hist = data.hist
        _, levels = T.rl3_levels(hist, i, "pd", prior_void=ctx.prior_void)
        o, h, l, c = hist.day(i)
        cf = _ffill(c)
        out: list[T.Offer] = []
        for sub, (name, lvl, _role, why) in enumerate(levels):
            sign = 1 if name == "hi" else -1
            tag = f"pd_{name}{'+' if sign > 0 else '-'}"
            if why:
                out.append(T.Offer("pdhl", ctx.session, self.first, sub, self.first, self.first + self.latency,
                                   T.MARKET, lvl, tag=tag, void=why))
                continue
            for a in range(int(self.first), int(self.last) + 1):
                if math.isnan(o[a]) or math.isnan(cf[a - 1]):
                    continue
                now, prev = float(c[a]), float(cf[a - 1])
                cross = (now >= lvl + TICK and prev <= lvl) if sign > 0 else (now <= lvl - TICK and prev >= lvl)
                if not cross:
                    continue
                off = T.Offer("pdhl", ctx.session, a, sub, a, a + int(self.latency), T.MARKET, lvl, tag=tag)
                T.check_latency(off, self.latency)
                out.append(off)
                if _admissible(off, ctx):
                    break
        return out


# ------------------------------------------------------------------------------------------------ vwap


def vwap_bands(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, v: np.ndarray, start: int,
               b: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(VWAP, lower, upper) at every index j >= start over the anchor's present bars start..j (NaN before 30 bars or
    with no volume). Prices are centred on the anchor's first typical price before the sums (a value the band at j
    reads only through bars at or before j)."""
    n = o.size
    vw = np.full(n, np.nan)
    lo = np.full(n, np.nan)
    hi = np.full(n, np.nan)
    seg = slice(int(start), n)
    pres = ~np.isnan(o[seg]) & ~np.isnan(v[seg])
    if not pres.any():
        return vw, lo, hi
    tp = (h[seg] + l[seg] + c[seg]) / 3.0
    ref = float(tp[np.argmax(pres)])
    x = np.where(pres, tp - ref, 0.0)
    vz = np.where(pres, v[seg], 0.0)
    sv = np.cumsum(vz)
    s1 = np.cumsum(vz * x)
    s2 = np.cumsum(vz * x * x)
    cnt = np.cumsum(pres)
    with np.errstate(divide="ignore", invalid="ignore"):
        m = s1 / sv
        var = np.maximum(s2 / sv - m * m, 0.0)
        sig = np.sqrt(var)
    ok = (cnt >= VWAP_MIN_BARS) & (sv > 0)
    vw[seg] = np.where(ok, m + ref, np.nan)
    lo[seg] = np.where(ok, m + ref - float(b) * sig, np.nan)
    hi[seg] = np.where(ok, m + ref + float(b) * sig, np.nan)
    return vw, lo, hi


@dataclass(frozen=True)
class VWAPBand(_Base):
    anchor: str
    b: float
    event: str
    latency: int = L5
    first: int = ALERT_0900
    last: int = ALERT_1300
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="vwap", init=False)
    latency_free: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        T._latency("vwap", self.latency)
        if self.anchor not in ANCHORS or self.event not in EVENTS or float(self.b) <= 0:
            raise T.TriggerRefused(f"vwap: anchor in {tuple(ANCHORS)}, event in {EVENTS}, b > 0")

    def calendar_reads(self) -> tuple[bool, bool]:
        return self.anchor == "day", False

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        o, h, l, c = data.hist.day(i)
        vw, lo, hi = vwap_bands(o, h, l, c, data.v[i], ANCHORS[self.anchor], float(self.b))
        out: list[T.Offer] = []
        for sub, sign in ((0, 1), (1, -1)):
            tag = "vwap_up+" if sign > 0 else "vwap_dn-"
            armed, pending, lapsed = True, None, False
            for a in range(int(self.first), int(self.last) + 1):
                if math.isnan(o[a]) or math.isnan(vw[a]):
                    continue
                x, band, mid = float(c[a]), (hi[a] if sign > 0 else lo[a]), float(vw[a])
                beyond = x > band if sign > 0 else x < band
                if not armed:
                    if (x < mid) if sign > 0 else (x > mid):
                        armed, pending, lapsed = True, None, False
                    continue
                fire = False
                if self.event == "beyond":
                    fire = beyond
                else:
                    if pending is not None and a - pending > REJECT_MINUTES:
                        pending, lapsed = None, True
                    if pending is not None and not beyond:
                        fire = True
                    elif beyond and pending is None and not lapsed:
                        pending = a
                    elif not beyond and lapsed:
                        lapsed = False
                if not fire:
                    continue
                off = T.Offer("vwap", ctx.session, a, sub, a, a + int(self.latency), T.MARKET, float(band), tag=tag)
                T.check_latency(off, self.latency)
                out.append(off)
                pending = None
                if _admissible(off, ctx):
                    armed = False
        return out


# ------------------------------------------------------------------------------------------------ sweep


@dataclass(frozen=True)
class Sweep(_Base):
    level: str
    W: int
    latency: int = L5
    last: int = ALERT_1300
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="sweep", init=False)
    latency_free: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        T._latency("sweep", self.latency)
        if self.level not in SWEEP_LEVELS or int(self.W) < 1:
            raise T.TriggerRefused(f"sweep: level in {SWEEP_LEVELS}, W at least one minute")

    def calendar_reads(self) -> tuple[bool, bool]:
        return True, True

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        hist = data.hist
        _, levels = T.rl3_levels(hist, i, self.level, prior_void=ctx.prior_void)
        o, h, l, c = hist.day(i)
        cf = _ffill(c)
        out: list[T.Offer] = []
        for sub, (name, lvl, _role, why) in enumerate(levels):
            sign = 1 if name == "hi" else -1
            tag = "sweep_hi+" if sign > 0 else "sweep_lo-"
            if why:
                out.append(T.Offer("sweep", ctx.session, ALERT_0900, sub, ALERT_0900, ALERT_0900 + int(self.latency),
                                   T.MARKET, lvl, tag=tag, void=why))
                continue
            j = SWEEP_FIRST_BAR
            while j <= int(self.last):
                if math.isnan(o[j]) or math.isnan(cf[j - 1]):
                    j += 1
                    continue
                prev = float(cf[j - 1])
                swept = (h[j] >= lvl + TICK and prev <= lvl) if sign > 0 else (l[j] <= lvl - TICK and prev >= lvl)
                if not swept:
                    j += 1
                    continue
                back = None
                for k in range(j, min(j + int(self.W), int(self.last)) + 1):
                    if math.isnan(o[k]):
                        continue
                    if (c[k] <= lvl) if sign > 0 else (c[k] >= lvl):
                        back = k
                        break
                if back is None:
                    j += 1
                    continue
                off = T.Offer("sweep", ctx.session, back, sub, back, back + int(self.latency), T.MARKET, lvl, tag=tag)
                T.check_latency(off, self.latency)
                out.append(off)
                if _admissible(off, ctx):
                    break
                j = back + 1
        return out


# ------------------------------------------------------------------------------------------------ the feature sources


def _first_free(slot: int, ctx: T.DayContext) -> int:
    """The first minute at or after `slot` inside no window of the day."""
    cur = int(slot)
    moved = True
    while moved:
        moved = False
        for w in ctx.all_windows():
            if w.contains(cur):
                cur, moved = int(w.last) + 1, True
    return cur


@dataclass(frozen=True)
class Gap(_Base):
    g: float
    latency: int | None = None
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="gap", init=False)
    latency_free: bool = field(default=True, init=False)

    def __post_init__(self) -> None:
        T._latency("gap", self.latency)
        if not float(self.g) > 0:
            raise T.TriggerRefused("gap: g > 0")

    def calendar_reads(self) -> tuple[bool, bool]:
        return True, False

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        x = float(data.feats["gap"][i, data.mark_index(T.RTH_OPEN)])
        live = _first_free(T.LIVE_0900, ctx)
        if math.isnan(x):
            return [T.Offer("gap", ctx.session, T.RTH_OPEN, 0, T.RTH_OPEN, live, T.MARKET, tag="gap+", void="no_gap")]
        if abs(x) < float(self.g):
            return []
        off = T.Offer("gap", ctx.session, T.RTH_OPEN, 0, T.RTH_OPEN, live, T.MARKET, tag="gap+" if x > 0 else "gap-")
        T.check_latency(off, None)
        return [off]


def _mark_offers(source: str, data: ScreenData, i: int, ctx: T.DayContext, marks, value: np.ndarray,
                 sign_of: np.ndarray, threshold: float, latency: int) -> list[T.Offer]:
    """Shared by `Ext` and `VSurge`: at each mark in order, a sign armed and `value >= threshold` with a non-zero sign
    is a candidate; `value < threshold` re-arms both signs; an admitted offer spends its sign's arm."""
    armed = {1: True, -1: True}
    out: list[T.Offer] = []
    for s in marks:
        k = data.mark_index(s)
        x, sg = float(value[k]), float(sign_of[k])
        if math.isnan(x) or math.isnan(sg):
            continue
        if x < float(threshold):
            armed[1] = armed[-1] = True
            continue
        if sg == 0:
            continue
        sign = 1 if sg > 0 else -1
        if not armed[sign]:
            continue
        off = T.Offer(source, ctx.session, int(s), 0 if sign > 0 else 1, int(s), int(s) + int(latency), T.MARKET,
                      tag=f"{source}{'+' if sign > 0 else '-'}")
        T.check_latency(off, latency)
        out.append(off)
        if _admissible(off, ctx):
            armed[sign] = False
    return out


@dataclass(frozen=True)
class Ext(_Base):
    x_q: float
    latency: int = L5
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="ext", init=False)
    latency_free: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        T._latency("ext", self.latency)

    def calendar_reads(self) -> tuple[bool, bool]:
        return False, False

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        marks = [m for m in data.marks if ALERT_0930 <= m <= ALERT_1300]
        e = data.feats["ext_ma60"][i]
        return _mark_offers("ext", data, i, ctx, marks, np.abs(e), e, float(self.x_q), int(self.latency))


@dataclass(frozen=True)
class VSurge(_Base):
    v_q: float
    latency: int = L5
    grant: Any = field(default=None, compare=False, repr=False)
    source: str = field(default="vsurge", init=False)
    latency_free: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        T._latency("vsurge", self.latency)

    def calendar_reads(self) -> tuple[bool, bool]:
        return False, False

    def offers(self, data: ScreenData, i: int, ctx: T.DayContext) -> list[T.Offer]:
        self._check(ctx)
        marks = [m for m in data.marks if ALERT_0900 <= m <= ALERT_1300]
        return _mark_offers("vsurge", data, i, ctx, marks, data.feats["vol_5"][i], data.feats["ret_5"][i],
                            float(self.v_q), int(self.latency))


# ------------------------------------------------------------------------------------------------ p14 and rl3 as built


@dataclass(frozen=True)
class Library:
    """P-14's breakout timing or RL3's tickets as built, under the screen's date rules (F-15 section 16)."""

    trigger: Any
    grant: Any = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.trigger, (T.P14Breakout, T.RL3Tickets)):
            raise T.TriggerRefused("the screen wraps P-14's breakout timing and RL3's tickets only")

    @property
    def source(self) -> str:
        return self.trigger.source

    @property
    def latency(self):
        return self.trigger.latency

    @property
    def latency_free(self) -> bool:
        return self.trigger.latency_free

    @property
    def kind(self) -> str:
        return self.trigger.kind

    @property
    def k(self) -> int:
        return self.trigger.k

    def calendar_reads(self) -> tuple[bool, bool]:
        return self.trigger.calendar_reads()

    def offers(self, data: ScreenData | T.History, i: int, ctx: T.DayContext) -> list[T.Offer]:
        TR.check_session(ctx.date, self.grant, what=f"source {self.source} under {TSS.DECLARATION_ID}")
        hist = data.hist if isinstance(data, ScreenData) else data
        return self.trigger.offers(hist, i, ctx)


NEW_SOURCES = ("pdhl", "vwap", "sweep", "gap", "ext", "vsurge")

__all__ = ["TASK", "ScreenData", "check_offer_latency", "PDHLMarket", "VWAPBand", "vwap_bands", "Sweep", "Gap", "Ext", "VSurge", "Library",
           "NEW_SOURCES", "ANCHORS", "EVENTS", "SWEEP_LEVELS", "REJECT_MINUTES", "VWAP_MIN_BARS"]

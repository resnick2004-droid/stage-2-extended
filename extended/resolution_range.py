"""Q-263 goal (4): a feasible S1 range for F-13 by a declared rule -- **a proposal for the lead**, nothing here is read
by the survey. Stage 2 D-214's resolution map is its model: the stop multiples k at which the brackets of a session
resolve, on the search years, at the unresolved-share line the gate applies (D-212 (2) as Stage 2 D-308 raised it).

    from extended import resolution_range as RES
    counts = RES.session_counts(route, hist, cal=..., day_kinds=..., news_windows=..., fee_for_stop=...,
                                tick_value=..., market_entry_ticks=..., trail=..., ws=(1.0, 3.0))
    share = RES.unresolved_share(counts[w], years)              # the gate's own key on that table
    ceil = RES.k_ceiling(shares_by_k, line)                     # the rule below

**The rule (declared here, before the map is computed).** For each session of the space:

* **the reference cell** -- one P-14 component (the session's source in every session), market entry, L = 5 (the
  reference latency, E-202 (2)(c)), over the session's whole window (its earliest admissible first offset, its
  latest last offset), the design's side rule -- the probe builds it through the runner's own route;
* **the k grid** -- `MAP_K_POINTS` multiples, geometric from the session's S1 range's low end to its high end, both
  ends included (`k_grid`), the range `results/s1_range.csv`'s (raw sha256 cited in the draft's S1 row);
* **the share** -- at each grid k and at S2's two grid ends, the trades of the route's table (`survey_route.build`'s
  walk at the trade's w; `session_counts` reproduces its flags, held equal by a test) and their unresolved share as
  the gate reads it: the largest of the overall share and every search year's (`survey_screen.unresolved_key`), a
  trade unresolved when its own-w kind is the walk's flatten -- **any** forced flatten, the gate as coded;
* **the ceiling** -- `k_ceiling`: the largest grid k such that the share at it **and at every smaller grid k** is at
  or below the line; none when the share at the range's low end is above it;
* **the proposed range** -- [k_lo, min(k_hi, the ceiling at S2's high end)]: the share is monotone in w for a trade
  (the same stop, a farther target: a trade unresolved at a smaller w is unresolved at a larger one), so a ceiling
  read at the high end holds at every w of the searched range; a session with no ceiling there is reported
  (`none`), and the proposal holds its slot off (`narrowed`, `hold_off=True`) or leaves it unchanged.

The share is a property of the bars and the bracket, read before any account takes a trade (the screen's proof); it is
**never a target-against-stop count**: only resolved against unresolved is counted here, no win rate, no outcome.
Nothing here reads a file, a held-out day or the confirmation window (the history comes in through the survey's world,
inside `search_cut`); nothing draws randomness.
"""
from __future__ import annotations

import dataclasses
import math
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import design_trades as DT
from extended import search_space as SS
from extended import survey_route as SR
from extended import triggers as T

TASK = "Q-263"
#: the rule's declared parameters (the module docstring)
MAP_K_POINTS = 24
MAP_SOURCE, MAP_ENTRY, MAP_LATENCY = "p14", "market", 5


class RangeRefused(ValueError):
    """An input the rule cannot stand behind."""


def k_grid(lo: float, hi: float, n: int = MAP_K_POINTS) -> tuple[float, ...]:
    """`n` multiples geometric from `lo` to `hi`, both included (the module docstring)."""
    if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi) or n < 2:
        raise RangeRefused(f"a k grid needs 0 < lo < hi and two points at least, got {lo}, {hi}, {n}")
    r = (hi / lo) ** (1.0 / (n - 1))
    out = [lo * r ** j for j in range(n)]
    out[-1] = hi
    return tuple(float(x) for x in out)


def session_counts(rt: Any, hist: T.History, *, cal: Any, day_kinds: Mapping[str, str],
                   news_windows: Callable[[int], Sequence[T.Window]] | None, fee_for_stop: Callable[[int], float],
                   tick_value: float, market_entry_ticks: float, trail: Mapping[str, np.ndarray],
                   ws: Sequence[float]) -> dict[float, dict[str, list[int]]]:
    """For a one-component route: per w of `ws`, per year, [trades, unresolved] -- `survey_route.build`'s days,
    stops, windows, triggers, contexts and walk (`design_trades.build_trades`), every w of `ws` walked on the same
    fills (a trade's kind at a w does not depend on the other w)."""
    if len(rt.slots) != 1:
        raise RangeRefused(f"the map reads one component a route, got {len(rt.slots)}")
    sl = rt.slots[0]
    st = SR.stops(rt, SR.check_trail(trail, hist))
    grid = tuple(sorted({float(w) for w in ws}))
    cache: dict[tuple[tuple[bool, bool], int], T.DayContext] = {}
    out: dict[float, dict[str, list[int]]] = {w: {} for w in grid}
    for (s, a, b), days in sorted(SR._plans(rt, hist, st)[sl.name].items()):
        trig = sl.trigger(a, b)
        reads = trig.calendar_reads()
        for i in days:
            if (reads, i) not in cache:
                cache[(reads, i)] = SR._context(trig, cal, hist, i, news_windows)
        spec = DT.DesignSpec(f"{sl.name}@{s}:{a}-{b}", SR.Windowed(trig, a, b), sl.side_of(trig), int(s), T.JOURNEY,
                             "journey", True, sl.entry_kind)
        got = DT.build_trades(spec, hist, lambda i, r=reads: cache[(r, i)], day_kinds=day_kinds, rr_grid=grid,
                              fresh_rr=grid[0], fee_micro_eq=float(fee_for_stop(int(s))), tick_value=tick_value,
                              market_entry_ticks=market_entry_ticks, days=days)
        if not len(got.trades):
            continue
        years = got.trades["date"].astype(str).str[:4].to_numpy()
        for w in grid:
            flat = (got.trades[f"o_{w:g}"].astype(str) == "f").to_numpy()
            for y in np.unique(years):
                m = years == y
                c = out[w].setdefault(str(y), [0, 0])
                c[0] += int(m.sum())
                c[1] += int(flat[m].sum())
    return out


def unresolved_share(by_year: Mapping[str, Sequence[int]], years: Sequence[str]) -> float | None:
    """The gate's key on these counts: the largest of the overall share and every search year's (a year with no trade
    has none); None with no trade at all."""
    tot = sum(int(by_year.get(str(y), (0, 0))[0]) for y in years)
    if tot == 0:
        return None
    flat = sum(int(by_year.get(str(y), (0, 0))[1]) for y in years)
    shares = [flat / tot]
    for y in years:
        n, f = by_year.get(str(y), (0, 0))
        if n:
            shares.append(int(f) / int(n))
    return float(max(shares))


def k_ceiling(shares: Sequence[tuple[float, float | None]], line: float) -> float | None:
    """The rule's ceiling: the largest grid k whose share, and every smaller grid k's, is at or below `line` (a k with
    no trade breaks the run: its share is not known); None when the least k's is above it. `shares` (k, share)."""
    best = None
    for k, s in sorted(shares, key=lambda x: x[0]):
        if s is None or not s <= float(line):
            break
        best = float(k)
    return best


def narrowed(space: SS.Space, ceilings: Mapping[str, float | None], *, hold_off: bool = True) -> SS.Space:
    """The space with each slot's S1 high end lowered to its session's ceiling (never raised); a session with no
    ceiling held off (`hold_off`) or left unchanged. Every other dimension, constraint and fixed lever unchanged."""
    dims = []
    sess = {sl.name: sl.session for sl in space.slots}
    for d in space.dims:
        if d.slot is not None and d.lever == "S1":
            c = ceilings.get(sess[d.slot])
            if c is not None and float(c) < float(d.hi):
                if float(c) < float(d.lo):
                    raise RangeRefused(f"{d.name}: the ceiling {c} lies below the range's low end {d.lo}")
                d = dataclasses.replace(d, hi=float(c))
        elif (d.slot is not None and hold_off and d.name == SS.slot_dim(d.slot, "on")
              and ceilings.get(sess[d.slot], 0.0) is None):
            d = dataclasses.replace(d, values=(SS.OFF,))
        dims.append(d)
    return dataclasses.replace(space, dims=tuple(dims))


def inside(space: SS.Space, narrow: SS.Space, design: Mapping[str, Any]) -> bool:
    """Whether a point of `space` lies in `narrow` (every on slot's k at or below its narrowed high end, no held-off
    slot on)."""
    for d in narrow.dims:
        if d.slot is None:
            continue
        if d.name == SS.slot_dim(d.slot, "on") and design.get(d.name) not in d.values:
            return False
        if d.lever == "S1" and design.get(SS.slot_dim(d.slot, "on")) == SS.ON:
            k = design.get(d.name)
            if k is None or float(k) > float(d.hi) + 1e-12:
                return False
    return True


__all__ = ["TASK", "MAP_K_POINTS", "MAP_SOURCE", "MAP_ENTRY", "MAP_LATENCY", "RangeRefused", "k_grid",
           "session_counts", "unresolved_share", "k_ceiling", "narrowed", "inside"]

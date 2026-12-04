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
import re
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import pandas as pd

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


# ------------------------------------------------------------------------------------------------ Q-264: the joint rule
#
# **The lead's rulings (Q-264 (1), (2), round 2; chosen after Q-263's and Q-264's diagnostic reads of the route's
# table on the search years only, no coin, no evaluation outcome).** S1's box, a session: `results/s1_range.csv`'s
# range -- the caps' k range (`s1_range.k_bounds` at the caps' ticks, `s1_range.k_range` at the declared share), which
# the same function on the route's own population of days must reproduce (`population_trails`: walked, not void, a
# defined trailing range; `caps_ranges`' identity, refusing). Round 2: the stop band is each design's own (D-212 (1) at
# its S3 and S4, `lever_space.design_band`), so the map reads the reference cell's route **at the caps alone**
# (`survey_route.at_caps`): the unresolved share depends on k and w only, never on risk; a design's band binds through
# its own stand-asides, gated by `supply`. **The joint region**: per session, on `W_POINTS` w spaced evenly across S2's
# range (both ends) and `MAP_K_POINTS` k geometric across the session's box (both ends), the reference cell's share
# (above); the ceiling at a grid w the largest grid k at which this k and every smaller grid k are at or below the
# gate's line (`k_ceiling`, the caps' stand-asides inside the route); the **envelope** the running minimum of the
# ceilings in w (none once a ceiling is none) -- monotone non-increasing; and **k*(w)** the envelope at the least grid
# w at or above w (`Region.ceiling`): rounded down to the grid in both k and w. Why it holds at every w between grid
# points: a trade unresolved at a nearer target is unresolved at a farther one (the same stop), so on a session's table
# the share at w is at most its share at the grid w above. A design's on component must hold k <= k*(w) of its session
# at the design's w; a draw outside is refused at sampling by `Space.check` under the class `resolution`, counted as
# every refused draw is; a session with no feasible k at any w is held off.
#
# **Round 3 (the lead's ruling, E-333: an exactness argument, not more compute; chosen after Q-264's diagnostic read of
# the route's table on the search years only, no coin, no evaluation outcome): the region is drawn directly, never
# rejected into.** Rejection cannot fill a region this thin, and the Sampler's proposal cap rightly refuses it. The
# resolved space orders each draw: (a) the sessions -- every slot's on/off, as now (a session with no feasible w held
# off); (b) w, the design's one S2, on [S2's low end, the least w_max of its on slots' sessions], where w_max is the
# largest grid w at which the session's k*(w) is defined (`Region.w_max`: the envelope is none from its first none on,
# and `Region.ceiling` reads the grid w at or above, so k*(w) is defined on exactly [S2's low end, w_max]); (c) each on
# slot's k on [its box's low end, min(its box's high end, k*(w) of its session at the drawn w)]. (b) and (c) are
# dependent bounds (`search_space.Dim.hi_of`), every one inside the static box; a unit coordinate is a fraction of the
# slot's feasible span, so the Sobol balance holds on the region. **The marginal changes**: a high w is rarer (it needs
# every on session feasible there) and a session's k span shrinks with w. The `resolution` constraint stays as a
# guard: it never fires on a drawn design (a test) and refuses a hand-built design outside the region.
#
# **Round 4 (the lead's ruling; chosen after round 3's diagnostic read, the route's table keys only): the risk drawn
# consistent with the design's own stops** -- D-212 (1)'s consistency as a sampling bound, as round 3 made the
# resolution ceiling one (E-333). Round 3's refusals were `supply`: S3 and S4 drawn on their static ranges put the
# design's band floor, ceil(risk / (cap_micros x tick value)), above most of the narrow stops the region allows, so its
# days stood aside `below_band`. **s_ref** (`StopReference.s_ref`): over the search-year days, per day the smallest
# rounded stop among the design's on components -- each k_j x T_j(d), T_j(d) the route's own trailing range of the
# component's session (`survey_route.trailing`, from earlier days only), translated and rounded by the route's own
# rule at the caps alone (`survey_route.stop_on`: a day whose stop leaves the caps gives none) -- and its median over
# the days on which at least one on component has a stop, by the inverted empirical CDF (`s1_range.quantile`, Q-121's
# rule: the lower median on an even count, whole ticks). Then S3's upper bound is min(S3's static high end, the Combine
# row's cap_micros x a micro's tick value x s_ref), and S4's min(S4's static high end, the least cap_micros of the
# funded rows a design can reach -- both, a funded account starting below the tier -- x tick value x s_ref)
# (`risk_bounds`); the lower bounds are unchanged. The order: the on/off and w as in round 3, each k, then S3 and S4
# (moved after every other dimension: they read the on/off and the k only), every other dimension in its order. A
# design whose bound falls below its lower bound (or with no stop on any day) is refused under `risk_room`, counted; the
# guard `risk_bound` refuses a hand-built design above its bound and never fires on a drawn one. s_ref reads the
# pinned S1 box's k draws, the slots and the trailing ranges of the search years only (`StopReference` refuses any day
# after 2023-12-29): no outcome, no coin, no held-out day; cached by (session, k).
#
# **Round 5 (the lead's ruling): the stop reference is a pinned input, never a bar read in the pilot's preflight.** The
# map's clean run also writes `STOPS_RESULT` (`StopReference.frame`: per S1 session and search-year day, T(d) in ticks,
# blank where undefined; no price level, no clock time -- the licence guard holds that on the synthetic world -- but a
# licensed derivative on E-245's rule, kept local, git-ignored and cited by sha256, supplied to a run, never committed)
# with its manifest through the results writer. `StopReference.load` verifies the cited raw sha256, the manifest
# (the map's script, a clean run) and the search years, and is what `survey_parts.make_space(stops=...)` takes; after
# its world load the pilot checks the file equals `survey_route.trailing` on the bars, day for day
# (`check_stop_identity`), and refuses on any difference.
#
# **Round 6 (the fix check's n-1, n-4):** both files the map's clean run writes are licensed derivatives on E-245's rule
# (git-ignored, supplied to a run, cited by sha256); `check_one_run` holds them to one clean run (the same `git_commit`
# and run name in both manifests), which `survey_parts.make_space` requires when it cites both; the survey's runner
# (`survey_runner.DesignRunner(stops=...)`) holds the file to every world it loads, as the pilot does.

#: w points across S2's range, both ends (the ruling: at least 5)
W_POINTS = 5
#: the result the map's clean run writes, and the script that writes it
RESULT = "results/f13_resolution_map.csv"
SCRIPT = "scripts/f13_resolution_map.py"
SECTIONS = ("caps_k", "range_k", "grid", "ceiling")
COLUMNS = ("section", "session", "w", "k", "trades", "flat", "share", "k_lo", "k_hi", "ceiling", "envelope")
#: the refusal class a draw outside the joint region takes (`search_space.REFUSAL_CLASSES`)
REFUSAL_CLASS = "resolution"
_EPS = 1e-12


def w_grid(lo: float, hi: float, n: int = W_POINTS) -> tuple[float, ...]:
    """`n` w evenly spaced from `lo` to `hi`, both included."""
    if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi) or n < 2:
        raise RangeRefused(f"a w grid needs 0 < lo < hi and two points at least, got {lo}, {hi}, {n}")
    out = [lo + (hi - lo) * j / (n - 1) for j in range(n)]
    out[-1] = hi
    return tuple(float(x) for x in out)


def population_trails(hist: T.History, *, day_kinds: Mapping[str, str], cal: Any,
                      trail: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Per S1 session, the trailing ranges of its population days (`s1_range.population`: a walked kind, not void, a
    defined trailing range), from the route's own day kinds, void flags and trailing range."""
    from extended import s1_range as S1R

    kinds = SR._kinds(hist, day_kinds)
    _, void = SR.day_ranges(hist, cal)
    walked = np.isin(kinds, S1R.WALKED_KINDS)
    tr = SR.check_trail(trail, hist)
    return {s: np.asarray(tr[s], dtype=float)[walked & ~void[s] & np.isfinite(np.asarray(tr[s], dtype=float))]
            for s in S1R.SESSIONS}


def caps_ranges(pop: Mapping[str, np.ndarray], *, caps: Mapping[str, Any], file_ranges: Mapping[str, tuple[float, float]],
                share: float, rel: float = 1e-9) -> dict[str, tuple[float, float]]:
    """Per S1 session, the caps' k range (`s1_range.k_bounds` at the caps' ticks, `k_range` at `share`) on the route's
    population, refused unless it is `file_ranges`' (the loaded `results/s1_range.csv`) within `rel` -- the population
    is the reading's (the identity)."""
    from extended import s1_range as S1R

    out = {}
    for s, T_ in pop.items():
        if not len(T_):
            raise RangeRefused(f"{s}: no population day")
        got = S1R.k_range(*S1R.k_bounds(T_, int(caps["floor_ticks"]), int(caps["cap_ticks"])), share)
        lo, hi = file_ranges[s]
        if not (math.isclose(got["k_lo"], lo, rel_tol=rel) and math.isclose(got["k_hi"], hi, rel_tol=rel)):
            raise RangeRefused(f"REFUSED: {s}: the caps' k range on the route's population is not results/s1_range.csv's "
                               "(the populations differ)")
        out[s] = (float(got["k_lo"]), float(got["k_hi"]))
    return out


def box(file_range: tuple[float, float], caps_range: tuple[float, float]) -> tuple[float, float] | None:
    """A session's S1 box: the file's range intersected with the caps' range on the route's population (the same,
    within the identity's tolerance; None when they do not meet)."""
    lo, hi = max(file_range[0], caps_range[0]), min(file_range[1], caps_range[1])
    return (float(lo), float(hi)) if lo < hi else None


def envelope(ceilings: Sequence[float | None]) -> tuple[float | None, ...]:
    """The ceilings in increasing w made monotone non-increasing: the running minimum, none once a ceiling is none."""
    out: list[float | None] = []
    cur: float | None = math.inf
    for c in ceilings:
        cur = None if (cur is None or c is None) else min(cur, float(c))
        out.append(cur)
    return tuple(out)


def reference_design(space: SS.Space, base: Mapping[str, Any], session: str, k: float, w: float) -> dict[str, Any]:
    """The reference cell (the module docstring): `base` with every slot off but `session`'s first, which takes
    `MAP_SOURCE` at (`MAP_ENTRY`, `MAP_LATENCY`), its earliest admissible first offset and its latest last, k and w."""
    d = dict(base)
    for sl in space.slots:
        for key in ("on", "T1", "T4", "T5", "first", "last", "S1"):
            n = SS.slot_dim(sl.name, key)
            if n in d:
                d[n] = SS.OFF if key == "on" else None
    name = f"{session}.0"
    first, last = space.dim(SS.slot_dim(name, "first")), space.dim(SS.slot_dim(name, "last"))
    d.update({SS.slot_dim(name, "on"): SS.ON, SS.slot_dim(name, "T1"): MAP_SOURCE,
              SS.slot_dim(name, "T4"): int(MAP_LATENCY), SS.slot_dim(name, "T5"): MAP_ENTRY,
              SS.slot_dim(name, "last"): int(last.hi), SS.slot_dim(name, "S1"): float(k), "S2": float(w)})
    why = None
    for a in range(int(first.lo), int(first.hi) + 1, int(first.step or 5)):
        d[SS.slot_dim(name, "first")] = a
        why = space.check(d)
        if why is None:
            return d
    raise RangeRefused(f"REFUSED: the reference cell for {session} is refused by the space: {why}")


@dataclasses.dataclass(frozen=True)
class Region:
    """The joint region: per space session its S1 box (None: held off), the w grid, and the envelope at each grid w."""

    boxes: Mapping[str, tuple[float, float] | None]
    ws: tuple[float, ...]
    envelopes: Mapping[str, tuple[float | None, ...]]

    def __post_init__(self) -> None:
        if list(self.ws) != sorted(set(self.ws)) or len(self.ws) < 2:
            raise RangeRefused(f"the w grid {self.ws} is not increasing")
        for s, e in self.envelopes.items():
            if len(e) != len(self.ws) or tuple(e) != envelope(e):
                raise RangeRefused(f"{s}: the envelope {e} is not one value a grid w, monotone")

    def ceiling(self, session: str, w: float) -> float | None:
        """k*(w): the envelope at the least grid w at or above `w`; None outside the grid's range or none there."""
        if self.boxes.get(session) is None or session not in self.envelopes:
            return None
        w = float(w)
        if not (self.ws[0] - _EPS <= w <= self.ws[-1] + _EPS):
            return None
        j = next(i for i, x in enumerate(self.ws) if x >= w - _EPS)
        return self.envelopes[session][j]

    def feasible(self, session: str) -> bool:
        return self.boxes.get(session) is not None and any(c is not None for c in self.envelopes.get(session, ()))

    def w_max(self, session: str) -> float | None:
        """The largest grid w at which `session`'s k*(w) is defined (k*(w) is defined on exactly [the grid's low end,
        w_max]: the envelope is none from its first none on); None for a session that is not feasible."""
        if not self.feasible(session):
            return None
        return max(w for w, c in zip(self.ws, self.envelopes[session]) if c is not None)


def map_frame(*, caps: Mapping[str, tuple[float, float]], boxes: Mapping[str, tuple[float, float] | None],
              grid: Sequence[Mapping[str, Any]], ws: Sequence[float], line: float) -> tuple[pd.DataFrame, Region]:
    """The result's rows (`COLUMNS`, sections `SECTIONS`) and the region they declare, from the caps' ranges, the
    boxes and the grid's rows ({session, w, k, trades, flat, share})."""
    rows: list[dict[str, Any]] = []
    for s, (lo, hi) in caps.items():
        rows.append({"section": "caps_k", "session": s, "k_lo": lo, "k_hi": hi})
    for s, bx in boxes.items():
        rows.append({"section": "range_k", "session": s, "k_lo": None if bx is None else bx[0],
                     "k_hi": None if bx is None else bx[1]})
    rows += [{"section": "grid", **r} for r in grid]
    envs = {}
    for s, bx in boxes.items():
        ceils = []
        for w in ws:
            pts = [(float(r["k"]), r["share"]) for r in grid if r["session"] == s and math.isclose(r["w"], w)]
            ceils.append(k_ceiling(pts, line) if (bx is not None and pts) else None)
        envs[s] = envelope(ceils)
        for w, c, e in zip(ws, ceils, envs[s]):
            rows.append({"section": "ceiling", "session": s, "w": float(w), "ceiling": c, "envelope": e})
    return pd.DataFrame(rows, columns=list(COLUMNS)), Region(dict(boxes), tuple(float(w) for w in ws), envs)


def region_of(frame: pd.DataFrame, line: float) -> Region:
    """The region a result frame declares, its ceilings and envelopes recomputed from its grid rows and refused when
    they differ from the frame's own."""
    def num(x):
        return None if x is None or (isinstance(x, float) and math.isnan(x)) or x == "" else float(x)

    f = frame
    caps = {str(r.session): (float(r.k_lo), float(r.k_hi)) for r in f[f["section"] == "caps_k"].itertuples()}
    boxes = {str(r.session): (None if num(r.k_lo) is None else (float(r.k_lo), float(r.k_hi)))
             for r in f[f["section"] == "range_k"].itertuples()}
    grid = [{"session": str(r.session), "w": float(r.w), "k": float(r.k), "trades": int(float(r.trades)),
             "flat": int(float(r.flat)), "share": num(r.share)} for r in f[f["section"] == "grid"].itertuples()]
    ce = f[f["section"] == "ceiling"]
    ws = tuple(sorted({float(x) for x in ce["w"]}))
    _, region = map_frame(caps=caps, boxes=boxes, grid=grid, ws=ws, line=line)
    for r in ce.itertuples():
        want = region.envelopes[str(r.session)][ws.index(float(r.w))]
        got = num(r.envelope)
        if (want is None) != (got is None) or (want is not None and not math.isclose(want, got, rel_tol=1e-12)):
            raise RangeRefused(f"REFUSED: {r.session} at w {r.w}: the file's envelope {got} is not its grid's {want}")
    return region


def compute_map(space: SS.Space, *, route_of: Callable[[Mapping[str, Any]], Any], base: Mapping[str, Any],
                hist: T.History, cal: Any, day_kinds: Mapping[str, str], news_windows: Any,
                fee_for_stop: Callable[[int], float], tick_value: float, market_entry_ticks: float,
                trail: Mapping[str, np.ndarray], file_ranges: Mapping[str, tuple[float, float]], share: float,
                line: float, years: Sequence[str], log: Callable[..., None] = lambda **kw: None
                ) -> tuple[pd.DataFrame, Region]:
    """The map (the block above): the caps' ranges after their identity, each space session's box, its grid of
    shares on the search `years` (the gate's key), the ceilings and envelopes. `route_of(design)` is the runner's
    route of a survey design, read here at the caps alone (`survey_route.at_caps`); `file_ranges` the loaded S1 range
    per S1 session."""
    from extended import lever_space as LS
    from extended import s1_range as S1R

    pop = population_trails(hist, day_kinds=day_kinds, cal=cal, trail=trail)
    caps = caps_ranges(pop, caps=LS.stop_caps(), file_ranges=file_ranges, share=share)
    s2 = space.dim("S2")
    ws = w_grid(float(s2.lo), float(s2.hi))
    boxes: dict[str, tuple[float, float] | None] = {}
    grid: list[dict[str, Any]] = []
    for sl in space.slots:
        sess = sl.session
        if sess in boxes:
            continue
        d1 = space.dim(SS.slot_dim(sl.name, "S1"))
        boxes[sess] = box((float(d1.lo), float(d1.hi)), caps[S1R.LEVER_SESSIONS[sess]])
        log(stage="box", session=sess, box=boxes[sess])
        if boxes[sess] is None:
            continue
        for k in k_grid(*boxes[sess]):
            rt = SR.at_caps(route_of(reference_design(space, base, sess, k, ws[0])))
            if [s.source for s in rt.slots] != [MAP_SOURCE]:
                raise RangeRefused(f"REFUSED: the reference cell for {sess} is not one {MAP_SOURCE} component")
            c = session_counts(rt, hist, cal=cal, day_kinds=day_kinds, news_windows=news_windows,
                               fee_for_stop=fee_for_stop, tick_value=tick_value,
                               market_entry_ticks=market_entry_ticks, trail=trail, ws=ws)
            for w in ws:
                by = {y: v for y, v in c[w].items() if y in set(years)}
                grid.append({"session": sess, "w": float(w), "k": float(k),
                             "trades": int(sum(v[0] for v in by.values())),
                             "flat": int(sum(v[1] for v in by.values())), "share": unresolved_share(by, years)})
            log(stage="grid", session=sess, k=k)
    return map_frame(caps=caps, boxes=boxes, grid=grid, ws=ws, line=line)


def _resolution(slot: str, session: str, region: Region) -> Callable[[Mapping[str, Any]], str | None]:
    def fn(design: Mapping[str, Any]) -> str | None:
        if design.get(SS.slot_dim(slot, "on")) != SS.ON:
            return None
        k, w = design.get(SS.slot_dim(slot, "S1")), design.get("S2")
        if k is None or w is None:
            return None                                     # an invalid design: the earlier class has refused it
        c = region.ceiling(session, float(w))
        if c is None:
            return f"no feasible k for {session} at w {float(w):g} (Q-264)"
        if float(k) > c + _EPS:
            return f"k {float(k):g} above {session}'s resolution ceiling k*(w) = {c:g} at w {float(w):g} (Q-264)"
        return None
    return fn


#: the design-wide w the resolved space bounds (`survey_parts.DESIGN_WIDE`)
W_DIM = "S2"


def _w_hi(ons: Sequence[tuple[str, str]], region: Region, static_hi: float) -> Callable[[Mapping[str, Any]], float]:
    """(b): the least w_max of the design's on slots' sessions (the static high end when no slot is on: the space
    refuses that design as invalid)."""
    def fn(design: Mapping[str, Any]) -> float:
        tops = [region.w_max(s) for name, s in ons if design.get(name) == SS.ON]
        tops = [float(t) for t in tops if t is not None]
        return min(tops) if tops else float(static_hi)
    return fn


def _k_hi(session: str, region: Region) -> Callable[[Mapping[str, Any]], float]:
    """(c): min(the box's high end, k*(w) of the session at the design's w); the box's low end where k*(w) is not
    defined (never on a drawn design: (b) bounds w; the guard refuses it)."""
    lo, hi = region.boxes[session]

    def fn(design: Mapping[str, Any]) -> float:
        c = region.ceiling(session, float(design[W_DIM]))
        return float(lo) if c is None else min(float(hi), float(c))
    return fn


def resolved_space(space: SS.Space, region: Region, stops: "StopReference | None" = None) -> SS.Space:
    """`space` drawn inside the region (round 3, the block above): each slot's S1 box the region's (lowered to it,
    never widened) with its high end k*(w) at the design's w; each session with no feasible k at any w held off; the
    slots' on/off moved ahead of the design's one w, whose high end is the least w_max of the on slots' sessions; and
    the joint constraint (`REFUSAL_CLASS`) a slot, the guard. Every other dimension, constraint and fixed lever
    unchanged, and every other dimension in its order."""
    sess = {sl.name: sl.session for sl in space.slots}
    names = space.names()
    if W_DIM not in names or space.dim(W_DIM).slot is not None or space.dim(W_DIM).kind == SS.CAT:
        raise RangeRefused(f"REFUSED: the resolved space draws one design-wide {W_DIM}; this space has none")
    wd = space.dim(W_DIM)
    if wd.dependent or wd.active_if is not None:
        raise RangeRefused(f"REFUSED: {W_DIM} is already conditioned; the resolved space draws it once")
    if not (math.isclose(region.ws[0], float(wd.lo), abs_tol=1e-9)
            and math.isclose(region.ws[-1], float(wd.hi), abs_tol=1e-9)):
        raise RangeRefused(f"REFUSED: the map's w grid {region.ws} does not span {W_DIM}'s range [{wd.lo}, {wd.hi}]")
    iw = names.index(W_DIM)
    if any(d.slot is not None for d in space.dims[:iw]):
        raise RangeRefused(f"REFUSED: a slot's dimension comes before {W_DIM}; the order (a) (b) (c) needs it first")
    ons = tuple((d.name, sess[d.slot]) for d in space.dims
                if d.slot is not None and d.name == SS.slot_dim(d.slot, "on") and region.feasible(sess[d.slot]))
    if not ons:
        raise RangeRefused("REFUSED: no session of the space is feasible: the region is empty")
    on_dims, rest = [], []
    for d in space.dims:
        if d.slot is not None and d.name == SS.slot_dim(d.slot, "on"):
            if not region.feasible(sess[d.slot]):
                d = dataclasses.replace(d, values=(SS.OFF,))
            on_dims.append(d)
            continue
        if d.slot is not None and d.lever == "S1" and region.feasible(sess[d.slot]):
            lo, hi = region.boxes[sess[d.slot]]
            if lo < float(d.lo) - _EPS or hi > float(d.hi) + _EPS:
                raise RangeRefused(f"{d.name}: the region's box {lo, hi} is not inside [{d.lo}, {d.hi}]")
            if d.dependent or d.after is not None:
                raise RangeRefused(f"REFUSED: {d.name} is already conditioned")
            d = dataclasses.replace(d, lo=float(lo), hi=float(hi), hi_of=_k_hi(sess[d.slot], region),
                                    bound_on=(W_DIM,))
        elif d.name == W_DIM:
            d = dataclasses.replace(d, hi_of=_w_hi(ons, region, float(wd.hi)), bound_on=tuple(n for n, _ in ons))
        rest.append(d)
    dims: list[SS.Dim] = []                     # (a) every slot's on/off just ahead of (b) the design's w
    for d in rest:
        if d.name == W_DIM:
            dims += on_dims
        dims.append(d)
    cons = tuple(space.constraints) + tuple(
        SS.Constraint(f"{sl.name} resolution", REFUSAL_CLASS, _resolution(sl.name, sl.session, region))
        for sl in space.slots if region.feasible(sl.session))
    out = dataclasses.replace(space, dims=tuple(dims), constraints=cons)
    return out if stops is None else risk_bounded(out, stops)       # round 4: the risk after the stops


# -------------------------------------------------------------------------------------------- round 4: the risk bound

#: the risk dimensions bounded by the design's own stops, and their refusal classes (`search_space.REFUSAL_CLASSES`)
RISK_DIMS = ("S3", "S4")
ROOM_CLASS, BOUND_CLASS = "risk_room", "risk_bound"
#: round 5: the stop reference's file (the map's clean run writes it beside the map) and its columns
STOPS_RESULT = "results/f13_stop_reference.csv"
STOPS_COLUMNS = ("session", "day", "trail_ticks")


class StopReference:
    """The search-year days' trailing ranges per S1 session (`survey_route.trailing`'s arrays, aligned on `days`) and
    the caps: the stops a design's components set on each day and their s_ref (the block above). Refused when a day
    lies after the search years' last day (E-208) or in the confirmation window, or an array is not one a day."""

    def __init__(self, days: Sequence[Any], trail: Mapping[str, Any], caps: Mapping[str, Any] | None = None):
        from extended import lever_space as LS
        from extended import s1_range as S1R

        days = tuple(str(d)[:10] for d in days)
        DT.check_search_days(days, "the stop reference")
        S1R.check_days(days)
        bad = [x for x in S1R.SESSIONS if x not in trail or np.asarray(trail[x]).shape != (len(days),)]
        if bad or not days:
            raise RangeRefused(f"REFUSED: the stop reference has no trailing range of its {len(days)} days for {bad}")
        self.days = days
        self.trail = {x: np.array(trail[x], dtype=float) for x in S1R.SESSIONS}
        for a in self.trail.values():
            a.setflags(write=False)
        c = dict(LS.stop_caps() if caps is None else caps)
        self.caps = {**c, "band_lo_ticks": int(c["floor_ticks"]), "band_hi_ticks": int(c["cap_ticks"])}
        self._stops: dict[tuple[str, float], np.ndarray] = {}
        self._ref: dict[tuple[tuple[str, float], ...], float | None] = {}

    # -- round 5: the pinned file
    def frame(self) -> pd.DataFrame:
        """The file's rows (`STOPS_COLUMNS`): per S1 session, per day in order, T(d) in ticks (points / the tick, exact
        in binary), NaN (written blank) where the trailing range is undefined."""
        from extended import s1_range as S1R
        from extended import vol_descriptive as V

        rows = [{"session": x, "day": d, "trail_ticks": float(t) / float(V.TICK)}
                for x in S1R.SESSIONS for d, t in zip(self.days, self.trail[x])]
        return pd.DataFrame(rows, columns=list(STOPS_COLUMNS))

    @classmethod
    def from_csv(cls, raw: bytes) -> "StopReference":
        """The reference a file's bytes hold: exactly `STOPS_COLUMNS`, every S1 session on the same days in the same
        order, each T(d) a finite non-negative number of ticks or blank; the days then checked by the constructor."""
        import io

        from extended import s1_range as S1R
        from extended import vol_descriptive as V

        f = pd.read_csv(io.BytesIO(raw), dtype={"session": str, "day": str}, keep_default_na=False)
        if tuple(f.columns) != STOPS_COLUMNS:
            raise RangeRefused(f"REFUSED: the stop reference's columns are {tuple(f.columns)}, not {STOPS_COLUMNS}")
        if tuple(dict.fromkeys(f["session"])) != tuple(S1R.SESSIONS):
            raise RangeRefused(f"REFUSED: the stop reference's sessions are not {S1R.SESSIONS} in order")
        days = tuple(f.loc[f["session"] == S1R.SESSIONS[0], "day"])
        trail = {}
        for x in S1R.SESSIONS:
            g = f[f["session"] == x]
            if tuple(g["day"]) != days or len(set(days)) != len(days):
                raise RangeRefused(f"REFUSED: the stop reference's {x} rows are not the same distinct days in order")
            cells = [str(c).strip() for c in g["trail_ticks"]]
            v = np.array([float("nan") if c == "" else float(c) for c in cells])
            if (np.isinf(v) | (v < 0)).any() or any(c != "" and not np.isfinite(float(c)) for c in cells):
                raise RangeRefused(f"REFUSED: the stop reference's {x} column holds a value that is not a range")
            trail[x] = v * float(V.TICK)
        return cls(days, trail)

    @classmethod
    def load(cls, path: Path | str, *, sha256: str) -> "StopReference":
        """The reference from the map's clean run's file: its raw sha256 the one cited, its manifest the map's script's
        and a clean run's; then `from_csv`. Refused otherwise."""
        import hashlib
        import json

        p = Path(path)
        mp = Path(str(p) + ".manifest.json")
        if not re.fullmatch(r"[0-9a-f]{64}", str(sha256 or "")):
            raise RangeRefused(f"REFUSED (Q-264 round 5): the stop reference's sha256 is not cited ({sha256!r}): the "
                               f"map's clean run ({SCRIPT}) comes first")
        if not p.is_file() or not mp.is_file():
            raise RangeRefused(f"REFUSED (Q-264 round 5): no stop reference at {p} with its manifest")
        raw = p.read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        m = json.loads(mp.read_text(encoding="utf-8"))
        why = []
        if got != sha256:
            why.append(f"its raw sha256 {got} is not the cited {sha256}")
        if m.get("sha256") != got:
            why.append("its sha256 is not the manifest's")
        if m.get("script") != SCRIPT:
            why.append(f"its script is {m.get('script')!r}")
        if not ((m.get("provenance") or {}).get("clean_run") or {}).get("name"):
            why.append("it is not a clean run's")
        if why:
            raise RangeRefused(f"REFUSED (Q-264 round 5): {p} -- " + "; ".join(why))
        return cls.from_csv(raw)

    def stops(self, session: str, k: float) -> np.ndarray:
        """A lever session's component at multiple k: its stop in ticks on each day, NaN where it gives none --
        `survey_route.stop_on`'s rule at the caps alone, vectorised (held equal to it by a test)."""
        from extended import s1_range as S1R
        from extended import vol_descriptive as V

        key = (S1R.LEVER_SESSIONS[session], float(k))
        got = self._stops.get(key)
        if got is None:
            t = self.trail[key[0]]
            x = key[1] * t
            tick = float(V.TICK)
            lo, hi = int(self.caps["floor_ticks"]) * tick, int(self.caps["cap_ticks"]) * tick
            ok = np.isfinite(t) & (x >= lo) & (x <= hi)
            s = np.full(t.shape, np.nan)
            s[ok] = np.maximum(1.0, np.floor(x[ok] / tick + 0.5))
            s.setflags(write=False)
            got = self._stops[key] = s
        return got

    def s_ref(self, components: Sequence[tuple[str, float]]) -> float | None:
        """The median, over the days on which at least one component has a stop, of the day's smallest stop among
        `components` ((lever session, k) pairs) -- the inverted empirical CDF at one half; None with no such day."""
        from extended import s1_range as S1R

        key = tuple(sorted((str(sn), float(k)) for sn, k in components))
        if key not in self._ref:
            if not key:
                self._ref[key] = None
            else:
                m = np.vstack([self.stops(sn, k) for sn, k in key])
                has = np.isfinite(m).any(axis=0)
                low = np.where(np.isfinite(m), m, np.inf).min(axis=0)[has]
                self._ref[key] = float(S1R.quantile(low, 0.5)) if low.size else None
        return self._ref[key]


def check_stop_identity(ref: StopReference, days: Sequence[Any], trail: Mapping[str, Any]) -> None:
    """Round 5's identity: the pinned reference equals the route's trailing ranges on the bars (`days`, `trail` as
    `survey_route.trailing` gives them), day for day and session by session, exactly in ticks (blank where undefined).
    Refused (`RangeRefused`) on any difference, naming the session and the count, never a value."""
    from extended import s1_range as S1R
    from extended import vol_descriptive as V

    days = tuple(str(d)[:10] for d in days)
    if days != ref.days:
        raise RangeRefused(f"REFUSED (Q-264 round 5): the stop reference's {len(ref.days)} days are not the world's "
                           f"{len(days)}")
    bad = []
    for x in S1R.SESSIONS:
        a = np.asarray(trail[x], dtype=float) / float(V.TICK)
        b = ref.trail[x] / float(V.TICK)
        same = (np.isnan(a) & np.isnan(b)) | (a == b)
        if a.shape != b.shape or not same.all():
            bad.append(f"{x}: {int((~same).sum()) if a.shape == b.shape else 'a different length'}")
    if bad:
        raise RangeRefused("REFUSED (Q-264 round 5): the stop reference differs from the route's trailing ranges on "
                           "the bars -- " + "; ".join(bad))


def risk_caps() -> dict[str, float]:
    """The micros a stop can carry per state: S3 the Combine row's `cap_micros`, S4 the least of the funded rows'
    (`lever_space.STOP_BAND_STATES`), and a micro's tick value (`lever_space.stop_band_rows`)."""
    from extended import lever_space as LS

    rows = LS.stop_band_rows()["rows"]
    by = {lever: [int(rows[st]["cap_micros"]) for st, lv in LS.STOP_BAND_STATES if lv == lever] for lever in RISK_DIMS}
    tvs = {float(r["tick_value"]) for r in rows.values()}
    if any(not v for v in by.values()) or len(tvs) != 1:
        raise RangeRefused(f"REFUSED: the stop band's rows give no cap for {by} or more than one tick value {tvs}")
    return {"S3": float(min(by["S3"])), "S4": float(min(by["S4"])), "tick_value": tvs.pop()}


def _components(slots: Sequence[tuple[str, str, str]], design: Mapping[str, Any]) -> tuple[tuple[str, float], ...]:
    return tuple((sess, float(design[k1])) for on, sess, k1 in slots
                 if design.get(on) == SS.ON and design.get(k1) is not None)


def risk_bounds(ref: StopReference, slots: Sequence[tuple[str, str, str]], design: Mapping[str, Any],
                static: Mapping[str, tuple[float, float]], caps: Mapping[str, float]) -> dict[str, float] | None:
    """{S3, S4: the bound} at the design's on components ((on dim, session, S1 dim) per slot): min(the static high
    end, cap micros x tick value x s_ref); None when no component is on or s_ref is undefined."""
    comps = _components(slots, design)
    if not comps:
        return None
    s = ref.s_ref(comps)
    if s is None:
        return None
    return {d: min(float(static[d][1]), float(caps[d]) * float(caps["tick_value"]) * float(s)) for d in RISK_DIMS}


def _risk_hi(dim: str, ref: StopReference, slots: Sequence[tuple[str, str, str]],
             static: Mapping[str, tuple[float, float]], caps: Mapping[str, float]
             ) -> Callable[[Mapping[str, Any]], float]:
    lo = float(static[dim][0])

    def fn(design: Mapping[str, Any]) -> float:
        b = risk_bounds(ref, slots, design, static, caps)
        return lo if b is None else max(lo, b[dim])       # below the lower bound: drawn at it, refused as risk_room
    return fn


def _risk_room(ref: StopReference, slots: Sequence[tuple[str, str, str]], static: Mapping[str, tuple[float, float]],
               caps: Mapping[str, float]) -> Callable[[Mapping[str, Any]], str | None]:
    def fn(design: Mapping[str, Any]) -> str | None:
        comps = _components(slots, design)
        if not comps:
            return None                                     # no component on: `invalid` has refused it
        b = risk_bounds(ref, slots, design, static, caps)
        if b is None:
            return "no on component has a stop on any search-year day: no risk fits (Q-264 round 4)"
        low = [f"{d} bound {b[d]:g} below its low end {static[d][0]:g}" for d in RISK_DIMS
               if b[d] < float(static[d][0]) - 1e-9 * max(1.0, float(static[d][0]))]
        return "; ".join(low) + " (Q-264 round 4)" if low else None
    return fn


def _risk_guard(ref: StopReference, slots: Sequence[tuple[str, str, str]], static: Mapping[str, tuple[float, float]],
                caps: Mapping[str, float]) -> Callable[[Mapping[str, Any]], str | None]:
    def fn(design: Mapping[str, Any]) -> str | None:
        b = risk_bounds(ref, slots, design, static, caps)
        if b is None:
            return None                                     # refused earlier (invalid or risk_room)
        high = [f"{d} {float(design[d]):g} above the risk its stops carry {b[d]:g}" for d in RISK_DIMS
                if design.get(d) is not None and float(design[d]) > b[d] + 1e-9 * max(1.0, b[d])]
        return "; ".join(high) + " (Q-264 round 4)" if high else None
    return fn


def risk_bounded(space: SS.Space, ref: StopReference) -> SS.Space:
    """`space` (the resolved space) with S3 and S4 drawn after every other dimension, each bounded above by the risk
    the design's own stops carry (`risk_bounds`), and the classes `risk_room` (counted) and `risk_bound` (the guard)."""
    names = space.names()
    for d in RISK_DIMS:
        if d not in names or space.dim(d).slot is not None or space.dim(d).kind == SS.CAT:
            raise RangeRefused(f"REFUSED: the risk bound draws the design-wide {d}; this space has none")
        if space.dim(d).dependent or space.dim(d).active_if is not None or space.dim(d).after is not None:
            raise RangeRefused(f"REFUSED: {d} is already conditioned")
    slots = tuple((SS.slot_dim(sl.name, "on"), sl.session, SS.slot_dim(sl.name, "S1")) for sl in space.slots
                  if SS.slot_dim(sl.name, "S1") in names)
    if not slots:
        raise RangeRefused("REFUSED: the risk bound reads each slot's k; this space has no S1")
    static = {d: (float(space.dim(d).lo), float(space.dim(d).hi)) for d in RISK_DIMS}
    caps = risk_caps()
    reads = tuple(n for on, _, k1 in slots for n in (on, k1))
    rest = [d for d in space.dims if d.name not in RISK_DIMS]
    moved = [dataclasses.replace(space.dim(d), hi_of=_risk_hi(d, ref, slots, static, caps), bound_on=reads)
             for d in RISK_DIMS]
    cons = tuple(space.constraints) + (SS.Constraint("risk room", ROOM_CLASS, _risk_room(ref, slots, static, caps)),
                                       SS.Constraint("risk bound", BOUND_CLASS, _risk_guard(ref, slots, static, caps)))
    return dataclasses.replace(space, dims=tuple(rest + moved), constraints=cons)


def kept_share(old: SS.Space, new: SS.Space, designs: Sequence[Mapping[str, Any]]) -> tuple[int, int]:
    """(kept, of): the designs of the old space (each admitted by it) the new space admits."""
    got = [d for d in designs if old.check(d) is None]
    return sum(new.check(d) is None for d in got), len(got)


def run_of(path: Path | str) -> tuple[str | None, str | None]:
    """(the manifest's `git_commit`, its clean run's name) of a result file (None where absent) -- Q-264 round 6,
    n-4: the map and the stop reference are one clean run's."""
    import json

    mp = Path(str(path) + ".manifest.json")
    if not mp.is_file():
        raise RangeRefused(f"REFUSED (Q-264 round 6): no manifest beside {path}")
    m = json.loads(mp.read_text(encoding="utf-8"))
    return m.get("git_commit"), ((m.get("provenance") or {}).get("clean_run") or {}).get("name")


def check_one_run(map_path: Path | str, stops_path: Path | str) -> tuple[str, str]:
    """Q-264 round 6 (the fix check's n-4): the resolution map and the stop reference come from **one** clean run --
    the same `git_commit` and the same clean run's name in both manifests, neither absent; refused otherwise. Returns
    (commit, run name)."""
    a, b = run_of(map_path), run_of(stops_path)
    if None in a or None in b or a != b:
        raise RangeRefused(f"REFUSED (Q-264 round 6): the resolution map and the stop reference are not one clean run's "
                           f"(the map: commit {a[0]!r}, run {a[1]!r}; the stop reference: commit {b[0]!r}, run "
                           f"{b[1]!r}): the map's clean run writes both")
    return a  # type: ignore[return-value]


def load_map(path: Path | str, *, sha256: str, line: float) -> Region:
    """The region from the map's result file: its raw sha256 the one cited (`sha256`), its manifest the map's clean
    run (`SCRIPT`, a clean run, its gate line `line`), its rows the region's (`region_of`). Refused otherwise."""
    import hashlib
    import json

    p = Path(path)
    mp = Path(str(p) + ".manifest.json")
    if not re.fullmatch(r"[0-9a-f]{64}", str(sha256 or "")):
        raise RangeRefused(f"REFUSED (Q-264): the resolution map's sha256 is not cited ({sha256!r}): the map's clean "
                           f"run ({SCRIPT}) comes first")
    if not p.is_file() or not mp.is_file():
        raise RangeRefused(f"REFUSED (Q-264): no resolution map at {p} with its manifest")
    raw = p.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    m = json.loads(mp.read_text(encoding="utf-8"))
    why = []
    if got != sha256:
        why.append(f"its raw sha256 {got} is not the cited {sha256}")
    if m.get("sha256") != got:
        why.append("its sha256 is not the manifest's")
    if m.get("script") != SCRIPT:
        why.append(f"its script is {m.get('script')!r}")
    if not ((m.get("provenance") or {}).get("clean_run") or {}).get("name"):
        why.append("it is not a clean run's")
    par = m.get("parameters") or {}
    if par.get("line") != float(line):
        why.append(f"its line {par.get('line')} is not the gate's {line}")
    if why:
        raise RangeRefused(f"REFUSED (Q-264): {p} -- " + "; ".join(why))
    import io

    return region_of(pd.read_csv(io.BytesIO(raw)), float(line))


__all__ = ["TASK", "MAP_K_POINTS", "MAP_SOURCE", "MAP_ENTRY", "MAP_LATENCY", "RangeRefused", "k_grid",
           "session_counts", "unresolved_share", "k_ceiling", "narrowed", "inside", "W_POINTS", "RESULT", "SCRIPT",
           "SECTIONS", "COLUMNS", "REFUSAL_CLASS", "w_grid", "population_trails", "caps_ranges", "box", "envelope",
           "reference_design", "Region", "map_frame", "region_of", "compute_map", "W_DIM", "resolved_space",
           "RISK_DIMS", "ROOM_CLASS", "BOUND_CLASS", "STOPS_RESULT", "STOPS_COLUMNS", "StopReference",
           "check_stop_identity", "run_of", "check_one_run", "risk_caps", "risk_bounds", "risk_bounded",
           "kept_share", "load_map"]

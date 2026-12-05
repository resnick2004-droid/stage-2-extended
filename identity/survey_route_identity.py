"""Q-215's identity (heavy; the lead runs it under `run.lock`): the survey's real-bar route (`extended.survey_route`)
on the search years' bars, against two independent records of the same quantities.

    python scripts/run_clean.py --name q215-identity --hours 1 --mem-gb 3 --task Q-215 -- python identity/survey_route_identity.py
    python identity/survey_route_identity.py --part trailing      # I-1 only (needs no S1 file)

**I-1, the stop's unit** (`--part trailing`): the route's trailing range `survey_route.trailing`, on the walker arrays
the route is fed (`atlas_a3.bar_arrays` through `design_trades.history_from_arrays`) and Stage 2's day kinds, equals
Q-171's own (`s1_range.add_trailing` of `s1_range.day_table` on the same arrays, its day kinds by
`vol_descriptive.day_kind` with A1's FOMC and BLS days), in every session, NaN for NaN, tolerance zero; and the two kind
sources disagree on no day's walked status (part of `holds`).

**I-2, a survey point through the route** (`--part route`): RL3's early-look base cell as a survey point of the real
lever space (`search_space.from_lever_space(slots={"ny_am": 1})`: `ny_am.0` on, `rl3`, the window holding 09:00, S1
the midpoint of `lever_space.stop_width("ny_am")`, S2 the midpoint of S2's range, every design-wide lever at its first
cell or low end, T7 off) routed with the early look's declared kind, cutoff and side rule (`scripts/early_look.py`'s
`KIND`, `CUTOFF`, `RULE`), its band the caps alone (`survey_route.at_caps`, Q-264 round 2: the band at a design's
risks is D-212 (1)'s arithmetic, held apart by `tests/test_one_band.py`). Three comparisons, each at tolerance zero:
- **the fills**: on every day the route trades, its fills -- date, alert, fill bar, side, the alert's volatility --
  equal those of the early look itself, rebuilt by **`early_look.build`** (its spec at its 50-tick stop, its A3 grid
  `A.rrs(cfg)`, its own facts and job blocks), row for row (a fill and its side do not depend on the stop);
- **the stops and outcomes**: for every stop group of the route (the days its S1 stop is one value), the route's rows
  equal `design_trades.build_trades(rl3_spec(kind, cutoff, rule, stop))` on those days at the route's own w, column for
  column (the **trade frame**: stop, costs, outcome, MAE, exit and kind at w; the aux frame is not compared here);
- **the stand-aside days**: the route's stand-aside reason on **every day** (`no_trail`, `below_floor`, `above_cap`,
  or none), day by day -- not only the counts, which two compensating days would leave equal -- equals the one
  computed apart from `survey_route.stops`: `s1_range.add_trailing` of `s1_range.day_table` on the same arrays (its
  own day kinds), `ny`'s trailing range times k against `lever_space.stop_caps()`, both edges inclusive;
- **the record**: the rebuilt early look's `trades_sha256` (`search_cut.trades_subhash` of its padded table), trade
  count and counts equal those its committed result records (`results/early_look_rl3_pd_fade.csv.manifest.json`), so
  the reference is the one that run read.
**I-2 at a design's own band** (`--part route`, its second result `route_band`; Q-264 rounds 6 and 7, the fix
check's n-2): the same point with its S1, S3 and S4 set by `band_design`, a declared rule on the stops only (no
outcome, no coin): k runs over the NY AM S1 box in plateau steps, lowest first (the resolution region's narrow stops lie
at the box's low end), and for each k `band_risks`' (S3, S4) grid on its at-caps stops; the design is the smallest k
whose best band leaves at least `BAND_MIN_SIDE` days on each side, else the k with the most. It is routed at
`lever_space.design_band` of those risks, not at the caps: the same three comparisons, the stand-aside days now with
`below_band` and `above_band` computed apart against that band, and **held only if both band reasons occur**
(`band_exercised`). No admissible (k, S3, S4) leaving a stop on both sides refuses the part as vacuous (`BandVacuous`,
`"vacuous": true`), never a planted pick: the band part then cannot be held on these bars. (Round 6's rule kept the
midpoint k, whose NY stops all lay above every reachable band floor on the search years, and returned the grid's first
pair: the run q264-route-identity refused it, E-352.) It reads a subset of the at-caps days, so it costs at most the
route part's own time again (the world, the early look and the fees shared).
**I-2 needs S1 to load** (`results/s1_range.csv`, git-ignored, E-245): a checkout without it refuses I-2 by name
(F-13's build item 6, `run_clean.py` supplying the file in place, comes first).

Why not P-16's registered trades hash through a survey point: no point of the lever space expresses P-16 -- F-13's T1
offers `p14` and `rl3` only (`p16` has no playbook side, `trigger_sides.NO_SIDE`), P-16's registered walk keeps FV3's
breakeven move (S7 is dropped here) and its sides are `coin_table`'s, not a trigger's. Q-213's identity already holds
`design_trades` itself to that hash; this one holds the route's mapping to the early look's reading of `design_trades`.

Heavy: it reads the search years' bars inside `extended.search_cut`, after `search_cut.authorise`. Prints one JSON line;
exits 0 when every part run holds, 1 otherwise. Writes no file. Draws no randomness.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

LAST = "2023-12-29"
PARTS = ("trailing", "route")
EARLY_RECORD = "results/early_look_rl3_pd_fade.csv.manifest.json"
FILL_COLUMNS = ("date", "decision_slot_minutes", "entry_t", "side")
SLOT = "ny_am.0"


def _early_look() -> Any:
    name = "early_look_for_q215_identity"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "early_look.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _same(a: np.ndarray, b: np.ndarray) -> bool:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a.shape == b.shape and bool(np.array_equal(np.isnan(a), np.isnan(b))) and \
        bool(np.array_equal(a[~np.isnan(a)], b[~np.isnan(b)]))


# ------------------------------------------------------------------------------------------------ I-1


def trailing_identity(days: Sequence[str], arrays: Mapping[str, tuple], kinds: Mapping[str, str], cal: Any,
                      fomc: Sequence[int], bls: Sequence[int]) -> dict[str, Any]:
    """I-1 on given arrays (the module docstring)."""
    from extended import design_trades as DT
    from extended import s1_range as S1R
    from extended import survey_route as SR

    hist = DT.history_from_arrays(list(days), arrays)
    frame = pd.DataFrame({"day": list(days)})
    ref = S1R.add_trailing(S1R.day_table(frame, fomc=fomc, bls=bls, src=cal,
                                         day_arrays=lambda g: arrays[str(g["day"].iloc[0])]))
    got = SR.trailing(hist, day_kinds=kinds, cal=cal)
    per = {s: _same(got[s], ref[f"trail_{s}"].to_numpy(float)) for s in S1R.SESSIONS}
    finite = {s: int(np.isfinite(got[s]).sum()) for s in S1R.SESSIONS}
    walked_ref = ref["day_kind"].astype(str).isin(S1R.WALKED_KINDS).to_numpy()
    walked_mine = np.array([str(kinds[d]) in S1R.WALKED_KINDS for d in ref["date"].astype(str)])
    disagree = int((walked_ref != walked_mine).sum())
    return {"part": "trailing", "holds": bool(all(per.values()) and all(v > 0 for v in finite.values())
                                             and disagree == 0),
            "equal_by_session": per, "finite_by_session": finite, "days": len(days),
            "walked_status_disagreements": disagree, "tolerance": 0}


# ------------------------------------------------------------------------------------------------ I-2


def base_point(sp: Any) -> dict[str, Any]:
    """Every design-wide lever at its first cell or its low end (T7 off, A4 standard, A12 zero), every slot off: the
    identity's choice, on levers the compared columns never read (they are the firm path's)."""
    from extended import search_space as SS

    d: dict[str, Any] = {}
    for dim in sp.dims:
        if dim.slot is not None:
            d[dim.name] = SS.OFF if dim.name == SS.slot_dim(dim.slot, "on") else None
        elif dim.kind == SS.CAT:
            d[dim.name] = dim.values[0]
        else:
            d[dim.name] = int(dim.lo) if dim.kind == SS.INT else float(dim.lo)
    d.update({"T7": "off", "A4": "standard", "A12": 0})
    return d


def rl3_point(sp: Any) -> dict[str, Any]:
    """The early look's cell as a point: `ny_am.0` on, `rl3`, its window the offsets of 09:00 to 30 minutes after on
    every date, S1 and S2 at their ranges' midpoints (computed from the loaded space, never typed)."""
    from extended import search_space as SS
    from extended import triggers as T

    d = base_point(sp)
    starts = sorted({int(sp.starts(day)["ny_am"]) for day in sp.days})
    live = sorted({int(T.LIVE_0900) - a for a in starts})
    s1, s2 = sp.dim(SS.slot_dim(SLOT, "S1")), sp.dim(SS.slot_dim(SLOT, "S2"))
    step = int(sp.dim(SS.slot_dim(SLOT, "first")).step)
    d.update({SS.slot_dim(SLOT, "on"): SS.ON, SS.slot_dim(SLOT, "T1"): "rl3", SS.slot_dim(SLOT, "T4"): None,
              SS.slot_dim(SLOT, "T5"): SS.TICKET, SS.slot_dim(SLOT, "first"): live[0],
              SS.slot_dim(SLOT, "last"): live[-1] + 6 * step,
              SS.slot_dim(SLOT, "S1"): 0.5 * (float(s1.lo) + float(s1.hi)),
              SS.slot_dim(SLOT, "S2"): 0.5 * (float(s2.lo) + float(s2.hi))})
    return d


def early_fills(early: Mapping[str, Any]) -> pd.DataFrame:
    """The early look's fills from `early_look.build`'s output, in its (block day, index) order: the date, the alert,
    the fill bar's end, the side (its job blocks' `sides`) and the alert's volatility (its facts)."""
    rows = []
    for (di, j), f in early["facts"].items():
        side = int(np.asarray(early["blocks"][di].sides)[j])
        rows.append({"date": str(early["dates"][di]), "decision_slot_minutes": int(f.decision),
                     "entry_t": float(f.entry), "side": "long" if side > 0 else "short", "sigma": float(f.sigma)})
    return pd.DataFrame(rows, columns=list(FILL_COLUMNS) + ["sigma"])


def record_problems(early: Mapping[str, Any], record: Mapping[str, Any] | None) -> list[str]:
    """The rebuilt early look against its committed record: `trades_sha256`, `trades` and `counts`."""
    if record is None:
        return ["no record of the early look"]
    out = []
    for k in ("trades_sha256", "trades"):
        if early.get(k) != record.get(k):
            out.append(f"{k}: rebuilt {early.get(k)!r}, recorded {record.get(k)!r}")
    if json.loads(json.dumps(early.get("counts"), sort_keys=True)) != record.get("counts"):
        out.append("counts differ")
    return out


def stand_aside_apart(hist: Any, cal: Any, *, k: float, fomc: Sequence[int], bls: Sequence[int], tick: float,
                      band: tuple[int, int] | None = None) -> list[str]:
    """The NY AM slot's stand-aside reason on every day ('' where it trades), computed apart from
    `survey_route.stops`: Q-171's own trailing range (`s1_range.add_trailing` of `s1_range.day_table` on the
    history's arrays, its day kinds by `vol_descriptive.day_kind` with `fomc` and `bls`), `ny`'s times k, against
    `lever_space.stop_caps()`, edges inclusive, then (with `band`, whole ticks (lo, hi)) the stop in whole ticks half up
    against that band, edges inclusive. The identity's real-bar route is `survey_route.at_caps` (Q-264 round 2: the band
    at the design's risks is D-212 (1)'s arithmetic, held by `tests/test_one_band.py`; this identity's subject is the
    walk), so it passes no band; read at a design's own band (`route_identity(risks=...)`, the Q-264 red team's m-4)
    it passes `lever_space.design_band` at those risks."""
    from extended import lever_space as LS
    from extended import s1_range as S1R

    days = list(hist.days)
    arrays = {d: hist.day(i) for i, d in enumerate(days)}
    ref = S1R.add_trailing(S1R.day_table(pd.DataFrame({"day": days}), fomc=fomc, bls=bls, src=cal,
                                         day_arrays=lambda g: arrays[str(g["day"].iloc[0])]))
    caps = LS.stop_caps()
    out = []
    for t in ref["trail_ny"].to_numpy(float):
        if not np.isfinite(t):
            out.append("no_trail")
        elif float(k) * t < int(caps["floor_ticks"]) * tick:
            out.append("below_floor")
        elif float(k) * t > int(caps["cap_ticks"]) * tick:
            out.append("above_cap")
        elif band is not None and int(np.floor(float(k) * t / tick + 0.5)) < band[0]:
            out.append("below_band")
        elif band is not None and int(np.floor(float(k) * t / tick + 0.5)) > band[1]:
            out.append("above_band")
        else:
            out.append("")
    return out


def aside_problems(route: Sequence[str], apart: Sequence[str], days: Sequence[str]) -> list[str]:
    """The days whose stand-aside reason differs between the route and the apart computation (equal counts by
    reason are not enough: two compensating days would pass)."""
    if len(route) != len(apart):
        return [f"the route reads {len(route)} days, the apart computation {len(apart)}"]
    return [f"{d}: route {a or 'trades'!r}, apart {b or 'trades'!r}" for d, a, b in zip(days, route, apart) if a != b]


#: Q-264 round 7: the band design's k grid is S1's static box in plateau steps (sixteenths), both ends
BAND_K_DIVISIONS = 16
#: ... and the smallest k on it whose best band leaves at least this many walked days on each side is taken
BAND_MIN_SIDE = 20


class BandVacuous(ValueError):
    """No admissible band leaves a stop on both sides (Q-264 round 7): the band part cannot be held on these stops."""


def _band_grid(sp: Any, points: int) -> list[tuple[float, float, int, int]]:
    """[(S3, S4, band lo, band hi)] on a `points` x `points` grid, geometric between each lever's static bounds, in
    (S3, S4) order, the empty bands (lo above hi) left out."""
    from extended import lever_space as LS

    grid = {x: np.geomspace(float(sp.dim(x).lo), float(sp.dim(x).hi), int(points)) for x in ("S3", "S4")}
    out = []
    for s3 in grid["S3"]:
        for s4 in grid["S4"]:
            db = LS.design_band(float(s3), float(s4))
            if int(db["lo_ticks"]) <= int(db["hi_ticks"]):
                out.append((float(s3), float(s4), int(db["lo_ticks"]), int(db["hi_ticks"])))
    return out


def _best_band(stops: Sequence[int], bands: Sequence[tuple[float, float, int, int]]
               ) -> tuple[int, tuple[float, float]]:
    """(the most stops left on the thinner side of any band, its (S3, S4); the first such pair in grid order)."""
    st = np.sort(np.asarray([int(s) for s in stops], dtype=np.int64))
    best, pick = 0, None
    for s3, s4, lo, hi in bands:
        n = min(int(np.searchsorted(st, lo, side="left")), int(len(st) - np.searchsorted(st, hi, side="right")))
        if n > best:
            best, pick = n, (s3, s4)
    return best, pick  # type: ignore[return-value]


def band_risks(sp: Any, stops: Sequence[int], *, points: int = 64) -> tuple[float, float]:
    """Q-264 round 6 (the fix check's n-2): the (S3, S4) of a band design on given stops in whole ticks (the trailing
    ranges times k: no outcome, no coin). On a `points` x `points` grid, geometric between each lever's static bounds,
    the pair whose design band (`lever_space.design_band`) leaves the most stops on its thinner side -- max over pairs
    of min(stops below the band, stops above it) -- ties to the smaller S3, then the smaller S4. Refused with fewer
    than three stops, and (round 7) **refused as vacuous (`BandVacuous`) when no pair leaves a stop on both sides**,
    never the grid's first pair."""
    if len(stops) < 3:
        raise ValueError(f"the band design needs at least three traded stops, got {len(stops)}")
    best, pick = _best_band(stops, _band_grid(sp, points))
    if best < 1:
        raise BandVacuous(f"REFUSED (Q-264 round 7): no band on the {points} x {points} (S3, S4) grid leaves a stop "
                          f"both below and above it ({len(stops)} stops, from {min(stops)} to {max(stops)} ticks)")
    return pick


def band_design(sp: Any, trail: Mapping[str, np.ndarray], *, tick: float, points: int = 64,
                min_side: int = BAND_MIN_SIDE) -> dict[str, Any]:
    """Q-264 round 7: I-2's band design, (k, S3, S4), by a declared rule on stops only (no outcome, no coin). Its k runs
    over the NY AM slot's S1 static box in plateau steps (`BAND_K_DIVISIONS` + 1 points, lowest first: the box's low
    end is where the resolution region's narrow stops lie), each k's stops the route's own at the caps
    (`survey_route.stop_on` on the slot's session's trailing ranges), and `band_risks`' grid on them; the design is the
    **smallest k whose best band leaves at least `min_side` days on each side**, else the k with the most (ties to the
    smaller k). Refused as vacuous (`BandVacuous`) when no k and band leave a stop on both sides: the band part then
    cannot be held on these bars, and says so."""
    from extended import lever_space as LS
    from extended import s1_range as S1R
    from extended import search_space as SS
    from extended import survey_route as SR

    d1 = sp.dim(SS.slot_dim(SLOT, "S1"))
    lo, hi = float(d1.lo), float(d1.hi)
    ks = [lo + j * (hi - lo) / BAND_K_DIVISIONS for j in range(BAND_K_DIVISIONS + 1)]
    session = S1R.LEVER_SESSIONS[next(sl.session for sl in sp.slots if sl.name == SLOT)]
    c = LS.stop_caps()
    caps = dict(c, band_lo_ticks=c["floor_ticks"], band_hi_ticks=c["cap_ticks"])
    bands = _band_grid(sp, points)
    tried, chosen, top = [], None, None
    for k in ks:
        st = [s for s, _ in (SR.stop_on(k, float(x), caps, tick) for x in trail[session]) if s is not None]
        best, pick = _best_band(st, bands) if len(st) >= 3 else (0, None)
        tried.append({"k": k, "stops": len(st), "best": best})
        if best > 0 and (top is None or best > top["best"]):
            top = {"k": k, "S3": pick[0], "S4": pick[1], "best": best}
        if chosen is None and best >= int(min_side):
            chosen = {"k": k, "S3": pick[0], "S4": pick[1], "best": best}
    got = chosen or top
    if got is None:
        raise BandVacuous(f"REFUSED (Q-264 round 7): no k on S1's box ({BAND_K_DIVISIONS + 1} points) and no band on "
                          f"the {points} x {points} (S3, S4) grid leave a stop both below and above the band: the "
                          f"band part cannot be held on these bars ({tried})")
    return dict(got, min_side=int(min_side), met=chosen is not None, tried=tried)


def band_exercised(result: Mapping[str, Any]) -> bool:
    """The band part is not vacuous: its route stood days aside both below and above the design's band, computed
    apart (`stand_aside_apart`)."""
    a = result.get("stand_aside_apart") or {}
    return int(a.get("below_band", 0)) > 0 and int(a.get("above_band", 0)) > 0


def route_identity(sp: Any, hist: Any, kinds: Mapping[str, str], cal: Any, *, kind: str, cutoff: int,
                   rule: Mapping[str, str], early: Mapping[str, Any], record: Mapping[str, Any] | None,
                   fee_for_stop: Callable[[int], float], tick_value: float, market_entry_ticks: float, tick: float,
                   fomc: Sequence[int] = (), bls: Sequence[int] = (), route_side: str | None = None,
                   risks: tuple[float, float] | None = None, k: float | None = None) -> dict[str, Any]:
    """I-2 on a given space and history (the module docstring). `early` is `early_look.build`'s output, `record` its
    committed result's parameters (or None: then I-2 does not hold). `route_side` plants a side rule on the route
    alone (a light test's fault); the references keep the declared rule. `risks` (S3, S4) reads the route at the
    design's own stop band at those risks instead of the caps alone (the Q-264 red team's m-4): its `below_band` and
    `above_band` days are then computed apart against `lever_space.design_band` and every traded stop group is walked
    by the references as before. `k` (Q-264 round 7) sets the slot's S1 in place of the midpoint (the band design's).
    """
    from extended import lever_space as LS
    from extended import search_space as _SS

    from extended import design_trades as DT
    from extended import survey_route as SR
    from extended import triggers as T

    side = "fade" if set(rule.values()) == {"fade"} else None
    if side is None:
        raise ValueError(f"the early look's rule {rule!r} is not one word for every level")
    pt = rl3_point(sp) if risks is None else dict(rl3_point(sp), S3=float(risks[0]), S4=float(risks[1]))
    if k is not None:
        pt[_SS.slot_dim(SLOT, "S1")] = float(k)
    rt = SR.route(sp, pt, side_rules={"rl3": route_side or side},
                  source_params={"rl3": {"kind": kind, "cutoff": cutoff}})
    band = None
    if risks is None:
        rt = SR.at_caps(rt)                                                                   # Q-264 round 2
    else:
        db = LS.design_band(float(risks[0]), float(risks[1]))
        band = (int(db["lo_ticks"]), int(db["hi_ticks"]))
    trail = SR.trailing(hist, day_kinds=kinds, cal=cal)
    out = SR.build(rt, hist, cal=cal, day_kinds=kinds, news_windows=None, fee_for_stop=fee_for_stop,
                   tick_value=tick_value, market_entry_ticks=market_entry_ticks, trail=trail, tick=tick)
    w = float(rt.slots[0].w)
    groups: dict[int, list[int]] = {}
    for i, (s, _) in enumerate(SR.stops(rt, trail, tick=tick)[SLOT]):
        if s is not None:
            groups.setdefault(int(s), []).append(i)
    traded = {hist.days[i] for ds in groups.values() for i in ds}
    # the fills, against the early look itself
    ef = early_fills(early)
    ef = ef[ef["date"].isin(traded)].reset_index(drop=True)
    if len(out.trades):
        mine = out.trades.loc[:, list(FILL_COLUMNS)].reset_index(drop=True)
        mine["sigma"] = out.aux["sigma"].to_numpy(float)
    else:
        mine = pd.DataFrame(columns=list(FILL_COLUMNS) + ["sigma"])
    fills = len(mine) > 0 and len(mine) == len(ef) and all(
        np.array_equal(mine[c].astype(str).to_numpy(), ef[c].astype(str).to_numpy()) for c in ("date", "side")) \
        and all(np.array_equal(mine[c].to_numpy(float), ef[c].to_numpy(float))
                for c in ("decision_slot_minutes", "entry_t", "sigma"))
    # the stops and outcomes, group by group, against design_trades on the declared spec
    bad_groups: list[int] = []
    ctxs: dict[int, Any] = {}
    for s, ds in sorted(groups.items()):
        spec = DT.rl3_spec(kind, cutoff, dict(rule), s)
        for i in ds:
            if i not in ctxs:
                ctxs[i] = T.context_for(spec.source, cal, date.fromisoformat(hist.days[i]), i, rules=spec.rules)
        ref = DT.build_trades(spec, hist, lambda i: ctxs[i], day_kinds=kinds, rr_grid=(w,), fresh_rr=w,
                              fee_micro_eq=float(fee_for_stop(s)), tick_value=tick_value,
                              market_entry_ticks=market_entry_ticks, days=ds, tick=tick)
        on = out.trades["date"].isin([hist.days[i] for i in ds]).to_numpy() if len(out.trades) \
            else np.zeros(0, bool)
        if int(on.sum()) != len(ref.trades):
            bad_groups.append(s)
        elif len(ref.trades) and not out.trades.loc[on, list(ref.trades.columns)].reset_index(drop=True).equals(
                ref.trades.reset_index(drop=True)):
            bad_groups.append(s)
    rec = record_problems(early, record)
    apart = stand_aside_apart(hist, cal, k=float(rt.slots[0].k), fomc=fomc, bls=bls, tick=tick, band=band)
    route_why = [why for _, why in SR.stops(rt, trail, tick=tick)[SLOT]]
    aside_bad = aside_problems(route_why, apart, hist.days)
    aside = not aside_bad
    holds = bool(fills and groups and not bad_groups and not rec and aside)
    return {"part": "route", "holds": holds, "fills_equal": bool(fills), "stand_aside_equal": bool(aside),
            "stand_aside_days_unequal": aside_bad[:10],
            "stand_aside_apart": {r: apart.count(r) for r in ("no_trail", "below_floor", "above_cap", "below_band",
                                                              "above_band")}, "band": band,
            "stop_groups": len(groups),
            "stop_groups_unequal": bad_groups[:10], "record_problems": rec, "route_trades": int(len(out.trades)),
            "early_trades_on_route_days": int(len(ef)), "early_trades": int(len(early_fills(early))),
            "route_days": len(traded), "stand_aside": out.counts[SLOT]["stand_aside"], "k": rt.slots[0].k, "w": w,
            "tolerance": 0}


# ------------------------------------------------------------------------------------------------ the run


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--part", choices=PARTS + ("all",), default="all")
    args = ap.parse_args(argv)
    t0 = time.perf_counter()
    from extended import VENDOR_STAGE2, use_vendored_stage2
    from extended import day_calendar as DC
    from extended import design_trades as DT
    from extended import h4_audit as HA
    from extended import lever_space as LS
    from extended import search_cut as SC
    from extended import search_space as SS
    from extended import survey_route as SR
    from extended import three_way_firm as TF

    use_vendored_stage2()
    import atlas_a3 as A
    import rc_screen as RS

    EL = _early_look()
    spec_s1 = _load_script("s1_range_for_q215", ROOT / "scripts" / "s1_range.py")
    cal = DC.load_sources(flags=ROOT / "results" / "h2_overnight_flags.csv", manifest=TF.MANIFEST,
                          calendar=ROOT / "config" / "calendar_early_closes.csv")
    SC.authorise(purpose="survey_route_identity", declaration=None,
                 what="Q-215 identity: the survey route's trailing range and an RL3 survey point on the search years",
                 last=LAST, bars=True, root=VENDOR_STAGE2)
    with SC.cut(last=LAST, root=VENDOR_STAGE2) as cut_log:
        I_in = RS.inputs()
        L = I_in["L"]
        cfg, fcfg, tv = L["cfg"], L["fcfg"], float(L["tv"])
        days_df = L["days"].copy()
        days_df["date"] = days_df["date"].astype(str)
        days_df = days_df.sort_values("date", kind="stable").reset_index(drop=True)
        days = days_df["date"].tolist()
        SC.check_calendar(days, calendar_path=ROOT / HA.H4_SEARCH_CALENDAR_REL, last=LAST)
        kinds = dict(zip(days_df["date"], days_df["day_kind"].astype(str)))
        arr_fn = A.bar_arrays(dict(cfg), list(days))
        arrays = {str(d): arr_fn(str(d)) for d in days}
        fomc, bls, _ = spec_s1.release_days()
        problems = cut_log.problems()
    if problems:
        print(json.dumps({"identity": "Q-215", "holds": False, "why": f"search_cut problems: {problems}"}))
        return 1
    results: list[dict[str, Any]] = []
    if args.part in ("trailing", "all"):
        results.append(trailing_identity(days, arrays, kinds, cal, sorted(fomc), sorted(bls)))
    if args.part in ("route", "all"):
        try:
            LS.bounds("S1")
            sp = SS.from_lever_space(slots={"ny_am": 1})
        except LS.LeverRefused as e:
            results.append({"part": "route", "holds": False,
                            "why": f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); "
                                   "results/s1_range.csv is git-ignored (E-245) -- F-13's build item 6 first"})
        else:
            hist = DT.history_from_arrays(days, arrays)
            del arrays
            rec_path = ROOT / EARLY_RECORD
            record = json.loads(rec_path.read_text(encoding="utf-8")).get("parameters") if rec_path.is_file() else None
            early = EL.build(ROOT)                    # the early look itself: its spec, grid, facts and job blocks
            fees: dict[int, float] = {}

            def fee(s: int) -> float:
                if s not in fees:
                    fees[s] = float(A.fee_by_stop(fcfg, (int(s),), tv)[int(s)])
                return fees[s]

            kw = dict(kind=EL.KIND, cutoff=int(EL.CUTOFF), rule=EL.RULE, early=early, record=record,
                      fee_for_stop=fee, tick_value=tv, market_entry_ticks=float(cfg["slip_ticks"]),
                      tick=float(cfg["contract"]["tick"]), fomc=sorted(fomc), bls=sorted(bls))
            results.append(route_identity(sp, hist, kinds, cal, **kw))
            # Q-264 round 7: one design at its own band, (k, S3, S4) by `band_design` on the stops only
            try:
                bd = band_design(sp, SR.trailing(hist, day_kinds=kinds, cal=cal),
                                 tick=float(cfg["contract"]["tick"]))
            except BandVacuous as e:
                results.append({"part": "route_band", "holds": False, "vacuous": True, "why": str(e)[:2000]})
            else:
                r = dict(route_identity(sp, hist, kinds, cal, risks=(bd["S3"], bd["S4"]), k=bd["k"], **kw),
                         part="route_band", design={x: bd[x] for x in ("k", "S3", "S4", "best", "min_side", "met")})
                r["band_exercised"] = band_exercised(r)
                r["holds"] = bool(r["holds"] and r["band_exercised"])
                results.append(r)
    holds = bool(results) and all(r.get("holds") for r in results)
    print(json.dumps({"identity": "Q-215 survey route", "holds": holds, "parts": results,
                      "seconds": round(time.perf_counter() - t0, 1)}, sort_keys=True, default=str))
    return 0 if holds else 1


def _load_script(name: str, path: Path) -> Any:
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


if __name__ == "__main__":
    raise SystemExit(main())

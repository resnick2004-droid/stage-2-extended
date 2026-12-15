"""Q-300 (E-418; items 1 and 2): **the fill-in measurements the stop-width dial's settings are chosen from** --
exploratory, deciding nothing but the dial's settings (Q-301), computed from two committed search-year result files that
carry no outcome: the re-run map (`results/combined_resolution_map.csv`, E-417: S1's boxes, ceilings and w_max) and its
stop reference (`results/combined_stop_reference.csv`: per S1 session and search-year day, the route's trailing range
T(d) in ticks). No bar, no trade, no outcome, no seed (nothing is drawn).

    from extended import q300_fill as QF
    region = CBS.load_region(map_path, map_sha256)            # combined_base's verified load
    ref = RES.StopReference.load(stops_path, sha256=stops_sha256)
    caps = QF.one_band_caps()                                 # the survey's limits: the caps and the one band
    rows1 = QF.stand_asides(ref, region, caps)                # item 1
    rows2 = QF.realised(ref, region, caps, QF.registered())   # item 2

**The coordinates** (`COORDS`): the unit coordinates j / 6 of each session's feasible span, j = 0 to 6 -- the span's
ends (0, 1) and 1/6 to 5/6 -- where the span is the draft's S1 row's: [the box's low end, min(the box's high end,
k*_s(w_ref,s))], w_ref,s = min(3, w_max,s) (`combined_base.s1_stop`'s own arithmetic, `k_at`; the coordinate 3/6 is
S1's declared k, held equal to `combined_base.s1_stop` by a test). `ny_am` and `ny_pm` read `ny`'s trailing range (the
route's `s1_range.LEVER_SESSIONS`) at their own spans.

**Item 1, stand-asides by reason** (`stand_asides`): for each session and coordinate, every search-year day of the stop
reference through the route's own rule (`survey_route.stop_on` at the survey's limits, `one_band_caps` --
`survey_route.limits` of a one-band route: `lever_space.stop_caps()` and the Combine row of `stop_band.csv`): the
days stood aside by each reason of `survey_route.STAND_ASIDE`, the days with a stop inside the band, and the stops'
quantiles over those days (`s1_range.quantile`, whole ticks). The route counts a slot's stand-asides over every day of
its history (`survey_route.build`), so these are the route's counts on the search years exactly, not an estimate;
what they do not include is which of those days carry a trigger (a day with a stop and no breakout trades nothing).

**Item 2, realised dollars at risk** (`realised`): on each day with a stop, the dollars at the stop a trade asks and
realises under the registered sizing (`survey_runner.registered_sizing`: `score_fv3_grid.sizing_rule` on the
registered configuration -- whole micros rounded down, the current tier's allowance at its headroom, the stand-aside
floor, the room cap on the evaluation; D-117, D-212, D-272, D-313) at the phase's account state: **the evaluation** at
each S3 level (`combined_space.S3_LEVELS`) at a fresh Combine (balance $0, the room the whole drawdown
`combine_mll`); **the funded opening** at S4's rule (`combined_funded.s4_rule`: the registered table's decision at a
fresh funded account, balance $0); **after the opening** at S4's after-dollars at the balance a won opening enters
(the opening's dollars times its R, before costs: the tier it reads). Beside them **P-16's registered funded opening**:
the same arithmetic at P-16's one registered stop (`survey_runner.arm_stops("p16")`) and the same table's fresh
decision -- the figure the survey's funded opening is compared with. Per session, phase and coordinate: the share of
stop-days unsized or stood aside, the realised dollars' quantiles and mean, the share sized at the allowance's cap
(the M3 "full size" condition on a release day, `survey_reading.max_size_micros`), and the share whose realised risk
is below 90 % of the asked (D-308's fidelity line, at the asked risk -- not the gate's allowance-capped form). Day-
weighted: every day with a stop counts once, whether or not a trigger fires that day (no bar is read).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any, Mapping, Sequence

import numpy as np

TASK = "Q-300"
#: the unit coordinates of each session's feasible span (the brief: the span's ends and 1/6 to 5/6)
COORD_STEPS = 6
COORDS: tuple[tuple[int, int], ...] = tuple((j, COORD_STEPS) for j in range(COORD_STEPS + 1))
#: the declared coordinate (the draft's S1 row: 3/6)
DECLARED = (3, 6)
#: the lever sessions, in T2's order
SESSIONS = ("evening", "asia", "london", "ny_am", "ny_pm")
#: the stop quantiles printed (`s1_range.quantile`, the inverted empirical CDF)
QUANTILES = (0.1, 0.25, 0.5, 0.75, 0.9)
#: D-308's fidelity line (realised within 10 % of the asked)
FIDELITY = 0.9
PHASES = ("evaluation", "funded_open", "funded_after", "p16_funded_open")
EPS = 1e-9


class FillRefused(ValueError):
    """An input these measurements cannot stand behind."""


def coord_label(c: tuple[int, int]) -> str:
    return f"{int(c[0])}/{int(c[1])}"


def span(region: Any, session: str) -> tuple[float, float, float] | None:
    """(low end, top, w_ref) of the session's feasible span -- `combined_base.s1_stop`'s arithmetic; None for a session
    with no feasible k at any w."""
    from extended import combined_base as CBS

    wmax = region.w_max(session)
    if wmax is None:
        return None
    w_ref = min(CBS.W_REF_TOP, float(wmax))
    lo, hi = region.boxes[session]
    c = region.ceiling(session, w_ref)
    if c is None:
        raise FillRefused(f"REFUSED: {session}'s k*(w) is not defined at w_ref {w_ref:g}")
    return float(lo), min(float(hi), float(c)), float(w_ref)


def k_at(region: Any, session: str, coord: tuple[int, int]) -> float | None:
    """k at the unit coordinate j / n of the session's feasible span (None: the session held off)."""
    s = span(region, session)
    if s is None:
        return None
    lo, top, _ = s
    return float(lo) + (int(coord[0]) / int(coord[1])) * (float(top) - float(lo))


def one_band_caps() -> dict[str, Any]:
    """The survey's limits: `survey_route.limits` of a one-band route (the caps and the Combine row's band)."""
    from extended import survey_route as SR

    return SR.limits(SimpleNamespace(at_caps=False, one_band=True))


def _stops(trail_pts: np.ndarray, k: float, caps: Mapping[str, Any]) -> list[tuple[int | None, str]]:
    from extended import survey_route as SR

    return [SR.stop_on(float(k), float(x), caps) for x in trail_pts]


def stand_asides(ref: Any, region: Any, caps: Mapping[str, Any], *, sessions: Sequence[str] = SESSIONS,
                 coords: Sequence[tuple[int, int]] = COORDS) -> list[dict[str, Any]]:
    """Item 1's rows (the module docstring), long format: section `stand_aside`, one row a (session, coordinate,
    measure)."""
    from extended import s1_range as S1R
    from extended import survey_route as SR

    out: list[dict[str, Any]] = []
    for s in sessions:
        sp = span(region, s)
        trail = np.asarray(ref.trail[S1R.LEVER_SESSIONS[s]], dtype=float)
        for c in coords:
            k = k_at(region, s, c)
            base = {"section": "stand_aside", "session": s, "coordinate": coord_label(c),
                    "k": float("nan") if k is None else float(k), "w_ref": float("nan") if sp is None else sp[2]}
            if k is None:
                out.append({**base, "measure": "held_off", "unit": "flag", "value": 1.0})
                continue
            st = _stops(trail, k, caps)
            n = len(st)
            why = {r: 0 for r in SR.STAND_ASIDE}
            for v, r in st:
                if v is None:
                    why[r] += 1
            inside = np.asarray([v for v, _ in st if v is not None], dtype=float)
            rows = [("days", "count", float(n)), ("traded_days", "count", float(inside.size)),
                    ("traded_share", "share", inside.size / n if n else float("nan"))]
            rows += [(f"aside_{r}", "count", float(why[r])) for r in SR.STAND_ASIDE]
            rows += [(f"aside_{r}_share", "share", why[r] / n if n else float("nan")) for r in SR.STAND_ASIDE]
            rows += [(f"stop_q{int(round(100 * q))}", "ticks", float(S1R.quantile(inside, q))) for q in QUANTILES]
            out += [{**base, "measure": m, "unit": u, "value": float(v)} for m, u, v in rows]
    return out


# ------------------------------------------------------------------------------------------------ item 2


@dataclass(frozen=True)
class Sizing:
    """The registered sizing's parameters the arithmetic reads, and the states' dollars."""

    rule: Any                      # the vendored `SizingRule` (`survey_runner.registered_sizing`)
    tick_value: float              # a micro's dollars a tick
    combine_room: float            # a fresh Combine's room: the whole drawdown (`combine_mll`)
    s3_levels: tuple[float, ...]
    opening: float                 # S4's rule: the funded opening's dollars
    opening_rr: float
    after: float                   # S4's rule: the dollars after a won opening
    p16_stop: int                  # P-16's one registered stop, ticks
    p16_opening: float             # the registered table's fresh funded dollars (P-16's own table)


def registered() -> Sizing:
    """The registered sizing and the states' dollars, each read from its source (the module docstring)."""
    from extended import combined_funded as CF
    from extended import combined_space as CSP
    from extended import lever_space as LS
    from extended import survey_runner as RN

    tv = RN.micro_tick_value()
    rule = RN.registered_sizing(tv)
    s4 = CF.s4_rule()
    p16 = RN.arm_stops("p16")
    if len(p16) != 1:
        raise FillRefused(f"REFUSED: P-16's declared stops are {p16}, not one")
    return Sizing(rule=rule, tick_value=float(tv), combine_room=float(LS.rule("combine_mll")),
                  s3_levels=tuple(float(x) for x in CSP.S3_LEVELS), opening=float(s4.opening),
                  opening_rr=float(s4.opening_rr), after=float(s4.after), p16_stop=int(p16[0]),
                  p16_opening=float(s4.opening))


def size(rule: Any, kind: str, risk: float, stop_ticks: int, *, balance: float, room: float, tick_value: float
         ) -> tuple[int, str, int]:
    """(micros, why, the cap) at the account's state: the vendored `size_trade` (whole micros down, the current tier's
    cap), the stand-aside (`stand_aside_for`: the share and the cost floor a micro), the room cap where the kind is room
    capped (`TierSizedDraw.can_take`'s order). `why` is '' (sized), `stood_aside` or `unsized` (no micro)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.sizing import size_trade

    rpc = int(stop_ticks) * float(tick_value)
    cap = rule.cap_micros(kind, float(balance))
    s = size_trade(float(risk), rpc, cap)
    sa = rule.stand_aside_for(kind)
    if sa is not None and (s.realised_risk + EPS < sa[0] * s.intended_risk or rpc + EPS < sa[1]):
        return 0, "stood_aside", int(cap)
    n = int(s.contracts)
    if rule.room_capped(kind):
        n = min(n, int(math.floor(max(float(room), 0.0) / rpc + EPS)))
    return (n, "", int(cap)) if n >= 1 else (0, "unsized", int(cap))


def _phase_rows(stops: np.ndarray, *, kind: str, risk: float, balance: float, room: float, sz: Sizing
                ) -> list[tuple[str, str, float]]:
    real, unsized, aside, at_cap, low = [], 0, 0, 0, 0
    for s in stops:
        n, why, cap = size(sz.rule, kind, risk, int(s), balance=balance, room=room, tick_value=sz.tick_value)
        if why == "stood_aside":
            aside += 1
            continue
        if why == "unsized":
            unsized += 1
            continue
        r = n * int(s) * sz.tick_value
        real.append(r)
        at_cap += int(n >= cap)
        low += int(r + EPS < FIDELITY * float(risk))
    m = len(stops)
    v = np.asarray(real, dtype=float)
    from extended import s1_range as S1R

    rows = [("stop_days", "count", float(m)), ("asked", "dollars", float(risk)),
            ("stood_aside_share", "share", aside / m if m else float("nan")),
            ("unsized_share", "share", unsized / m if m else float("nan")),
            ("at_cap_share", "share", at_cap / v.size if v.size else float("nan")),
            ("below_fidelity_share", "share", low / v.size if v.size else float("nan")),
            ("realised_mean", "dollars", float(v.mean()) if v.size else float("nan"))]
    rows += [(f"realised_q{int(round(100 * q))}", "dollars", float(S1R.quantile(v, q))) for q in QUANTILES]
    return rows


def realised(ref: Any, region: Any, caps: Mapping[str, Any], sz: Sizing, *, sessions: Sequence[str] = SESSIONS,
             coords: Sequence[tuple[int, int]] = COORDS) -> list[dict[str, Any]]:
    """Item 2's rows (the module docstring), long format: section `realised`, one row a (session, coordinate, phase,
    level, measure); P-16's registered funded opening once, at its own stop (session and coordinate `p16`)."""
    from extended import s1_range as S1R

    out: list[dict[str, Any]] = []
    won = float(sz.opening_rr) * float(sz.opening)
    for s in sessions:
        trail = np.asarray(ref.trail[S1R.LEVER_SESSIONS[s]], dtype=float)
        for c in coords:
            k = k_at(region, s, c)
            if k is None:
                continue
            st = np.asarray([v for v, _ in _stops(trail, k, caps) if v is not None], dtype=int)
            base = {"section": "realised", "session": s, "coordinate": coord_label(c), "k": float(k)}
            cases = [("evaluation", f"S3={lv:g}", dict(kind="combine", risk=lv, balance=0.0, room=sz.combine_room))
                     for lv in sz.s3_levels]
            cases += [("funded_open", f"S4={sz.opening:g}", dict(kind="funded", risk=sz.opening, balance=0.0,
                                                                 room=float("inf"))),
                      ("funded_after", f"S4_after={sz.after:g}", dict(kind="funded", risk=sz.after, balance=won,
                                                                      room=float("inf")))]
            for ph, lvl, kw in cases:
                for m, u, v in _phase_rows(st, sz=sz, **kw):
                    out.append({**base, "phase": ph, "level": lvl, "measure": m, "unit": u, "value": float(v)})
    for m, u, v in _phase_rows(np.asarray([sz.p16_stop]), kind="funded", risk=sz.p16_opening, balance=0.0,
                               room=float("inf"), sz=sz):
        out.append({"section": "realised", "session": "p16", "coordinate": "p16", "k": float("nan"),
                    "phase": "p16_funded_open", "level": f"S4={sz.p16_opening:g}", "measure": m, "unit": u,
                    "value": float(v)})
    return out


__all__ = ["TASK", "COORD_STEPS", "COORDS", "DECLARED", "SESSIONS", "QUANTILES", "FIDELITY", "PHASES", "FillRefused",
           "coord_label", "span", "k_at", "one_band_caps", "stand_asides", "Sizing", "registered", "size", "realised"]

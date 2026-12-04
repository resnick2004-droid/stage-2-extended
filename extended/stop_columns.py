"""Q-234 (E-324 (3); E-323 (4) m2-3; E-325 (2)): the search years' stop-column check -- the stop column every arm of
F-13's survey reads agrees with the declared rule that sets it, on 2020-01-02 to 2023-12-29, so each arm's causal
out-of-room threshold (the least stop its own rule can issue, `survey_runner.causal_min_rpc` and `arm_min_rpc`) is
truly the least stop its trades carry.

**A baseline** (`baseline_problems`): its trades' `stop_ticks` (and `S` where the table carries it) and its facts'
`stop_ticks` (what the race sizes on, `three_way_baseline.TradeFacts`), row for row in the table's order, each one of
the stops its declared rule can issue (`survey_runner.arm_stops`: P-14's FV3-C rungs, P-15's and P-16's one registered
stop, the naive coin's P-16 stop), so none lies below the threshold.

**A design** (`route_problems`): its route table's stop column (the trades' `stop_ticks`, the aux frame's `stop_ticks`
and the facts', row for row) against S1's rule recomputed from Q-171's own trailing range (`s1_range.add_trailing` on
`s1_range.day_table` of the same bars, the reference `reference_trail` reads; its day ranges come from the raw bars,
apart from the route's walker arrays, while the trailing mean is the one function both call,
`s1_range.trailing_ranges`, read to use earlier days only -- the red team's m-11): each row's stop is `survey_route.stop_on(k, T(d), caps)` of its component's k and its session's
T(d) on its day, and no row lies on a day the rule stands aside (`survey_route.STAND_ASIDE`: `no_trail`,
`below_floor`, `above_cap`, `below_band`, `above_band`); every stop is at least the route's least stop
(`survey_route.limits()`'s `lo_ticks`: the caps' floor and the Combine band's, Q-264 (1)), the design's threshold.

Both refuse a row dated outside the search years. Each returns its problems (empty when it holds). The real-bar run is
`identity/stop_column_check.py` (heavy, the lead's). Nothing here reads a file or draws randomness.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence


TASK = "Q-234"
SEARCH = ("2020-01-02", "2023-12-29")
#: at most this many problems are reported per check (the count beside)
SHOW = 10


def _dates_outside(dates: Sequence[str]) -> list[str]:
    return sorted({str(d) for d in dates if not SEARCH[0] <= str(d)[:10] <= SEARCH[1]})


def _whole(x: Any) -> int | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return int(v) if math.isfinite(v) and v == int(v) else None


def _facts_stops(facts: Mapping[tuple[int, int], Any], dates: Sequence[str], at: Sequence[str]) -> list[int]:
    """The facts' stops in the table's row order (keyed as the facts are: block day, index within the day)."""
    pos = {str(d): i for i, d in enumerate(at)}
    day_n: dict[int, int] = {}
    out = []
    for d in dates:
        di = pos[str(d)]
        j = day_n.get(di, 0)
        day_n[di] = j + 1
        out.append(int(facts[(di, j)].stop_ticks))
    return out


def baseline_problems(name: str, trades: Any, facts: Mapping[tuple[int, int], Any] | None = None, *,
                      dates: Sequence[str] | None = None, stops: Sequence[int] | None = None) -> list[str]:
    """A baseline's stop column against its declared rule (the module docstring). `stops` defaults to
    `survey_runner.arm_stops(name)`; `dates` are the job's session dates (needed with `facts`)."""
    if stops is None:
        from extended import survey_runner as RN

        stops = RN.arm_stops(name)
    allowed = {int(s) for s in stops}
    out: list[str] = []
    if not len(trades):
        return [f"{name}: no trade in the search years"]
    ds = trades["date"].astype(str).tolist()
    bad_d = _dates_outside(ds)
    if bad_d:
        out.append(f"{name}: {len(bad_d)} trade dates outside the search years, first {bad_d[0]}")
    cols = [c for c in ("stop_ticks", "S") if c in trades.columns]
    if "stop_ticks" not in cols:
        return out + [f"{name}: the trades carry no stop_ticks column"]
    col = [_whole(x) for x in trades["stop_ticks"]]
    off = [(i, x) for i, x in enumerate(col) if x is None or x not in allowed]
    if off:
        out.append(f"{name}: {len(off)} trades' stop_ticks off the rule's stops {sorted(allowed)}, first "
                   f"{off[:SHOW]}")
    if "S" in cols:
        other = [i for i, (a, b) in enumerate(zip(col, (_whole(x) for x in trades["S"]))) if a != b]
        if other:
            out.append(f"{name}: {len(other)} rows' S differ from their stop_ticks, first {other[:SHOW]}")
    if facts is not None:
        if dates is None:
            raise ValueError("the facts are read against the job's session dates")
        try:
            fs = _facts_stops(facts, ds, dates)
        except KeyError as e:
            return out + [f"{name}: a trade has no facts ({e})"]
        if len(facts) != len(fs):
            out.append(f"{name}: {len(facts)} facts for {len(fs)} trades")
        diff = [i for i, (a, b) in enumerate(zip(col, fs)) if a != b]
        if diff:
            out.append(f"{name}: {len(diff)} trades' facts stop differs from the table's, first {diff[:SHOW]}")
    if col and all(x is not None for x in col) and min(col) < min(allowed):
        out.append(f"{name}: the least stop {min(col)} lies below the rule's least {min(allowed)} (the threshold)")
    return out


def reference_trail(day_table: Any) -> dict[str, dict[str, float]]:
    """{S1 session: {date: T(d)}} from Q-171's own table (`s1_range.add_trailing` of `s1_range.day_table`)."""
    from extended import s1_range as S1R

    t = S1R.add_trailing(day_table)
    ds = t["date"].astype(str).tolist()
    return {s: dict(zip(ds, t[f"trail_{s}"].astype(float).tolist())) for s in S1R.SESSIONS}


def route_problems(rt: Any, rt_trades: Any, trail: Mapping[str, Mapping[str, float]], *,
                   facts: Mapping[tuple[int, int], Any] | None = None, dates: Sequence[str] | None = None,
                   caps: Mapping[str, Any] | None = None) -> list[str]:
    """A design's route table against S1's rule on the reference trailing range `trail` (the module docstring)."""
    from extended import survey_route as SR

    caps = SR.check_caps(caps)
    t, a = rt_trades.trades, rt_trades.aux
    out: list[str] = []
    if not len(t):
        return out
    ds = t["date"].astype(str).tolist()
    bad_d = _dates_outside(ds)
    if bad_d:
        out.append(f"{len(bad_d)} trade dates outside the search years, first {bad_d[0]}")
    slots = {sl.name: sl for sl in rt.slots}
    aux_s = [_whole(x) for x in a["stop_ticks"]]
    if [_whole(x) for x in t["stop_ticks"]] != aux_s:
        out.append("the trades' stop_ticks differ from the aux frame's")
    off, aside, unknown = [], [], []
    for i, (d, comp, s) in enumerate(zip(ds, a["component"].astype(str), aux_s)):
        sl = slots.get(comp)
        if sl is None:
            unknown.append(comp)
            continue
        x = trail.get(sl.s1_session, {}).get(d, float("nan"))
        want, why = SR.stop_on(float(sl.k), float(x), caps)
        if want is None:
            aside.append((d, comp, why))
        elif s != want:
            off.append((d, comp, s, want))
    if unknown:
        out.append(f"{len(unknown)} rows of components not in the route: {sorted(set(unknown))[:SHOW]}")
    if aside:
        out.append(f"{len(aside)} trades on a day the rule stands aside, first {aside[:SHOW]}")
    if off:
        out.append(f"{len(off)} trades' stop differs from k x T(d) rounded (date, component, got, rule), first "
                   f"{off[:SHOW]}")
    floor = int(caps["lo_ticks"]) if "lo_ticks" in caps else int(SR.limits()["lo_ticks"])
    low = [s for s in aux_s if s is None or s < floor]
    if low:
        out.append(f"{len(low)} stops below the route's least stop {floor} (the design's threshold)")
    if facts is not None:
        if dates is None:
            raise ValueError("the facts are read against the job's session dates")
        try:
            fs = _facts_stops(facts, ds, dates)
        except KeyError as e:
            return out + [f"a trade has no facts ({e})"]
        diff = [i for i, (x, y) in enumerate(zip(aux_s, fs)) if x != y]
        if diff:
            out.append(f"{len(diff)} trades' facts stop differs from the table's, first {diff[:SHOW]}")
    return out


def summary(problems: Mapping[str, Sequence[str]]) -> dict[str, Any]:
    """`holds` when no arm has a problem; the problems by arm beside."""
    bad = {k: list(v) for k, v in problems.items() if v}
    return {"holds": not bad, "arms": len(problems), "problems": bad}


__all__ = ["TASK", "SEARCH", "SHOW", "baseline_problems", "reference_trail", "route_problems", "summary"]

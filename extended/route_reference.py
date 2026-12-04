"""Q-263 goal (1): an **independent reference walk** of the survey route's trades -- written from the conventions as
the docstrings and rows state them, never by calling the walker or `design_trades` -- so that the route's table on
real bars (`survey_route.build`) can be checked trade by trade against it (`compare`).

    from extended import route_reference as RR
    got = RR.check_table(rt_trades, hist, windows_of, comps)      # [(row, field, table's value, reference's)]

**What it recomputes, per row of the route's table** (a P-14 component, market or limit; the row's own date,
decision, side, stop and w, its component's L and entry -- the trigger's own choice of moments is not re-derived):

* **the stretch** -- the order goes live at decision + L; it is not admitted when a window holds that minute; it works
  to the earliest of its expiry (a limit: live + the limit window - 1) and the minute before the next window's first
  (`triggers` module docstring, "News", "The closed window"); the walk ends at that next window's flatten minute (its
  first; an unscheduled release's first + 1) when that is before the base walk's end (15:08 CT, the bar ending 15:08,
  slot 1328), else at the base walk's end;
* **the fill** -- on the day's present bars opening at or after live (index >= live + 1), closing at or before the
  stretch's last minute + 1, and before the walk's last bar: a market order at the first such bar's open; a P-14 limit
  at the price at its alert (the close of the last present bar ending at or before the alert), void when the price at
  live is already at or through it, filled on the first bar trading through it by a tick, at the limit price;
* **the walk**, bar by bar from the fill bar to the walk's last bar (the walk end or the day's last bar at or before
  15:10 CT, the earlier): the stop reached on a touch (S ticks against, the excursion in whole ticks, half to even as
  numpy rounds), the target floor(w x S + 1e-9) ticks needing a trade through (more than T ticks in favour), **the stop
  first on a bar touching both**; on a resting fill's own bar a stop touch counts and a target touch does not;
* **an unresolved trade** -- exit at the walk's end minute (the rule's, not the day's last bar); at the base walk the
  worst of the bars ending 15:08-15:10 less two ticks (else the last close); at a window (E-223 M-4) the adverse
  extreme of the first present bar from the window's first minute to 15:08, less two ticks, exiting at that bar --
  at the stop when that extreme reaches it -- unless the day's bars end before the window, when the last close
  stands.

Kinds are Stage 2's codes ('s', 't', 'f'); 'a' (the pair rule's) never arises here (the route walks each trade under
the declared fill-bar rule). Nothing here reads a file, a held-out day or an outcome beyond the row it checks; nothing
draws randomness.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

TASK = "Q-263"
TICK = 0.25
BASE_END = 1328                      # the bar ending 15:08 CT (Stage 2's FLAT_ENTRY)
DAY_END = 1330                       # the bar ending 15:10 CT
WORST_BARS = (1328, 1329, 1330)      # the bars ending 15:08 to 15:10
FLAT_SLIP = 2
LIMIT_WINDOW = 30                    # F-04 6.1 (`lever_space.DECLARED['limit_window_min']`), checked by the tests


class ReferenceRefused(ValueError):
    """A row the reference does not cover (a source other than P-14, an entry it does not know)."""


@dataclass(frozen=True)
class Win:
    """A window: no fill on the bars stamped first .. last; `unscheduled` a release known only from its minute."""

    first: int
    last: int
    unscheduled: bool = False


@dataclass(frozen=True)
class Ref:
    """The reference's reading of one trade: admitted, filled, fill bar, kind, exit bar, gross ticks, the walk's end
    minute and whether a window ended it."""

    admitted: bool
    filled: bool
    fill_bar: int = -1
    kind: str = ""
    exit: int = -1
    gross: int = 0
    walk_end: int = BASE_END
    window: bool = False


def _present(x: float) -> bool:
    return not (x is None or (isinstance(x, float) and math.isnan(x)))


def _ticks(x: float) -> int:
    return int(round(x / TICK))                                   # Python's round: half to even, as numpy's


def _last_bar(o: Sequence[float]) -> int | None:
    for j in range(min(DAY_END, len(o) - 1), 0, -1):
        if _present(float(o[j])):
            return j
    return None


def _price_at(o: Sequence[float], c: Sequence[float], t: int) -> float:
    for j in range(min(int(t), len(o) - 1), 0, -1):
        if _present(float(o[j])):
            return float(c[j])
    return float("nan")


def stretch(live: int, expires: int | None, windows: Sequence[Win]) -> tuple[bool, int | None, int, bool]:
    """(admitted, the stretch's last minute or None, the walk's end minute, a window ends the walk)."""
    if any(w.first <= live <= w.last for w in windows):
        return False, None, BASE_END, False
    later = [w for w in windows if w.first > live]
    nxt = min(later, key=lambda w: (w.first, w.last)) if later else None
    if nxt is None:
        last = expires
    else:
        last = nxt.first - 1 if expires is None else min(int(expires), nxt.first - 1)
    if last is not None and last < live:
        return False, None, BASE_END, False
    if nxt is not None:
        flat = nxt.first + (1 if nxt.unscheduled else 0)
        if flat < BASE_END:
            return True, last, flat, True
    return True, last, BASE_END, False


def reference_trade(o, h, l, c, *, decision: int, latency: int, entry: str, side: int, stop: int, w: float,
                    windows: Sequence[Win]) -> Ref:
    """One P-14 offer (alert = decision) traded on `side` at stop `stop` ticks and reward-to-risk `w` (the module
    docstring)."""
    if entry not in ("market", "limit"):
        raise ReferenceRefused(f"the reference walks P-14's market and limit entries, not {entry!r}")
    d = 1 if int(side) > 0 else -1
    live = int(decision) + int(latency)
    expires = live + LIMIT_WINDOW - 1 if entry == "limit" else None
    ok, last, end_rule, window = stretch(live, expires, windows)
    if not ok:
        return Ref(False, False)
    lb = _last_bar(o)
    if lb is None:
        return Ref(True, False, walk_end=end_rule, window=window)
    end = min(lb, end_rule)
    hi = end - 1
    if last is not None and last + 1 < hi:
        hi = last + 1
    js = [j for j in range(live + 1, hi + 1) if _present(float(o[j]))]
    resting = entry == "limit"
    if entry == "market":
        if not js:
            return Ref(True, False, walk_end=end_rule, window=window)
        j0, e = js[0], float(o[js[0]])
    else:
        P = _price_at(o, c, int(decision))
        ref = _price_at(o, c, live)
        if math.isnan(P) or math.isnan(ref):
            return Ref(True, False, walk_end=end_rule, window=window)
        if (d > 0 and ref <= P + 1e-6) or (d < 0 and ref >= P - 1e-6):
            return Ref(True, False, walk_end=end_rule, window=window)         # marketable at live: void
        hit = [j for j in js if (float(l[j]) <= P - TICK + 1e-6 if d > 0 else float(h[j]) >= P + TICK - 1e-6)]
        if not hit:
            return Ref(True, False, walk_end=end_rule, window=window)
        j0, e = hit[0], P
    S = int(stop)
    T = int(math.floor(float(w) * S + 1e-9))
    for j in range(j0, end + 1):
        if not _present(float(o[j])):
            continue
        adv = _ticks(e - float(l[j])) if d > 0 else _ticks(float(h[j]) - e)
        if adv >= S:
            return Ref(True, True, j0, "s", j, -S, end_rule, window)
        if resting and j == j0:
            continue                                               # a target touch on a resting fill's bar: not counted
        fav = _ticks(float(h[j]) - e) if d > 0 else _ticks(e - float(l[j]))
        if fav > T:
            return Ref(True, True, j0, "t", j, T, end_rule, window)
    # unresolved
    if window and lb >= end_rule:
        fb = next((j for j in range(end_rule + 1, min(BASE_END, len(o) - 1) + 1) if _present(float(o[j]))), None)
        if fb is not None:
            ext = float(l[fb]) if d > 0 else float(h[fb])
            a = _ticks(d * (e - ext))
            if a >= S:
                return Ref(True, True, j0, "s", fb, -S, end_rule, window)
            return Ref(True, True, j0, "f", fb, -a - FLAT_SLIP, end_rule, window)
    jc = next((j for j in range(min(end, len(o) - 1), 0, -1) if _present(float(c[j]))), None)
    close = _ticks(d * (float(c[jc]) - e)) if jc is not None else 0
    if window:
        return Ref(True, True, j0, "f", end_rule, close, end_rule, window)
    worst = [d * ((float(l[j]) if d > 0 else float(h[j])) - e) for j in WORST_BARS
             if j < len(o) and _present(float(l[j] if d > 0 else h[j]))]
    g = _ticks(min(worst)) - FLAT_SLIP if worst else close
    return Ref(True, True, j0, "f", end_rule, g, end_rule, window)


def check_table(rt_trades: Any, hist: Any, windows_of: Callable[[int], Sequence[Win]],
                comps: Mapping[str, Mapping[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Every row of a route table (`survey_route.RouteTrades`) against the reference: its fill bar (`entry_t`), its
    own-w kind (`o_<w>`), exit (`exit_t_<w>`, `exit_t`), gross (`g_<w>` x S) and `flat`. `windows_of(i)` the day's
    windows (the closed window, a report day's, the news windows), `comps` each component's `latency` and `entry`.
    Returns (the differences, the counts: rows, by kind, by the window that ended the walk)."""
    t, a = rt_trades.trades, rt_trades.aux
    at = {str(d): i for i, d in enumerate(hist.days)}
    diffs: list[dict[str, Any]] = []
    counts: dict[str, int] = {"rows": 0}
    for p in range(len(t)):
        r, x = t.iloc[p], a.iloc[p]
        comp = str(x["component"])
        if str(x["source"]) != "p14":
            raise ReferenceRefused(f"row {p}: the reference covers P-14 components, not {x['source']!r}")
        cs = comps[comp]
        i = at[str(r["date"])]
        o, h, l, c = hist.day(i)
        w = float(x["rr"])
        S = int(x["stop_ticks"])
        side = 1 if str(r["side"]) == "long" else -1
        ref = reference_trade(o, h, l, c, decision=int(r["decision_slot_minutes"]), latency=int(cs["latency"]),
                              entry=str(cs["entry"]), side=side, stop=S, w=w, windows=windows_of(i))
        counts["rows"] += 1
        lab = f"{w:g}"
        got = {"admitted": True, "filled": True, "fill_bar": int(round(float(r["entry_t"]))),
               "kind": str(r[f"o_{lab}"]), "exit": int(round(float(r[f"exit_t_{lab}"]))),
               "exit_t": int(round(float(r["exit_t"]))), "gross": int(round(float(r[f"g_{lab}"]) * S)),
               "flat": bool(r["flat"]), "walk_end": int(x["time_limit"])}
        want = {"admitted": ref.admitted, "filled": ref.filled, "fill_bar": ref.fill_bar, "kind": ref.kind,
                "exit": ref.exit, "exit_t": ref.exit, "gross": ref.gross, "flat": ref.kind == "f",
                "walk_end": ref.walk_end}
        for k in got:
            if got[k] != want[k]:
                diffs.append({"row": p, "date": str(r["date"]), "component": comp,
                              "decision": int(r["decision_slot_minutes"]), "field": k, "table": got[k],
                              "reference": want[k]})
        counts[f"kind_{ref.kind or 'none'}"] = counts.get(f"kind_{ref.kind or 'none'}", 0) + 1
        if ref.kind == "f":
            key = "flat_window" if ref.window else "flat_base"
            counts[key] = counts.get(key, 0) + 1
    return diffs, counts


def windows_from_context(ctx: Any) -> tuple[Win, ...]:
    """A `triggers.DayContext`'s windows (`all_windows`: the verified news windows, the closed window, a report day's)
    as the reference's -- the calendar's data, never its rules."""
    return tuple(Win(int(w.first), int(w.last), str(w.kind) == "unscheduled") for w in ctx.all_windows())


__all__ = ["TASK", "TICK", "BASE_END", "DAY_END", "WORST_BARS", "FLAT_SLIP", "LIMIT_WINDOW", "ReferenceRefused", "Win",
           "Ref", "stretch", "reference_trade", "check_table", "windows_from_context"]

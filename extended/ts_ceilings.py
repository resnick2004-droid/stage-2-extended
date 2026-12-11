"""Q-294b: production k*(1), the trigger screen's resolution ceiling (F-15 section 5): per S1 session, the largest k of
`resolution_range`'s grid on stage A's k range at which the reference design's unresolved share over the choice years
2020 and 2021, and at every smaller grid k, is at or below K2's line -- `resolution_range`'s rule (`k_grid`,
`unresolved_share`, `k_ceiling`) on the walks of `resolution_range.reference_design` at the base
`scripts/f13_resolution_map.py` builds (`setup`), both files at their pinned git blob ids
(`ts_runner.check_reference_blobs`, checked before anything here runs).

    from extended import ts_ceilings as TC
    ceil = TC.ceilings(k_range, TC.reference_counts(world), years=TSS.CHOICE_YEARS, line=TSS.K2_FLAT_MAX)
    ceil[("ny", 1.0)]                       # k*(1) of NY's S1 session, or None (no k of the grid resolves)

**The rule, step by step** (each an existing function, read, never re-written):

* **the grid** -- `resolution_range.k_grid(lo, hi)`: `MAP_K_POINTS` multiples geometric over stage A's k range of the
  S1 session (choice years only, `s1_range.k_bounds` and `k_range` at `SHARE`; never `results/s1_range.csv`);
* **the reference cell** -- for each lever session of the S1 session present in F-13's space
  (`s1_range.LEVER_SESSIONS`: NY's are `ny_am` and `ny_pm`), `resolution_range.reference_design(space, base, session,
  k, w)` at `setup()`'s space and base: one P-14 component (`MAP_SOURCE` p14, `MAP_ENTRY` market, `MAP_LATENCY` 5),
  the session's earliest admissible first offset and latest last; its route as `survey_runner.design_job` builds it
  (`survey_parts.expand` onto the schedule's route space, `survey_route.route`, the runner's side rules and source
  parameters), read at the caps alone (`survey_route.at_caps`), refused unless it is one p14 component;
* **k and w on the cell** -- the design is built at a k and w inside F-13's space box (its S1 dimension's low end, its
  S2's low end: `reference_design` checks the design against the space, whose S1 box is F-13's range on 2020-2023), and
  the route's one slot then carries the grid k (`dataclasses.replace`); the walk is at w = 1 (`session_counts`' `ws`).
  So no bound of F-13's box enters k*(1): the box only admits the design (an interpretation: the declaration pins the
  reference design and the grid on stage A's range, and F-13's space refuses a k outside its own box);
* **the counts** -- `resolution_range.session_counts` on the choice years' history at w = 1: per year, the trades and
  the flattened ones (any forced flatten, the gate as coded), with no news window (F-13's world's, `news_windows`
  none) and the screen's own day calendar;
* **the share and the ceiling** -- per lever session, as `resolution_range`'s rule computes them (the lead's ruling on
  the red team's m-2 of Q-294b: NY's `ny_am` and `ny_pm` are **not pooled**): `unresolved_share` over 2020 and 2021
  (the larger of the overall share and each year's), `k_ceiling` at K2's line; the S1 session's k*(1) is the smallest
  of its lever sessions' ceilings, and none when any of them has none (an interpretation: the screen keys k by S1
  session, and a k above a lever session's ceiling is outside that session's resolved range); the same value for
  every w of `TSS.WS` (w = 1 only).

Nothing here reads a bar of its own: the history, the day kinds, the trailing ranges and the calendar come in from the
runner's `ts_choose` read; nothing draws randomness.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from extended import resolution_range as RES
from extended import s1_range as S1
from extended import ts_screen as TSS

TASK = "Q-294b"
W_WALK = 1.0                                     # the walk's w (F-15: k*(1) at w = 1 only)

Counts = Mapping[str, Sequence[int]]             # year -> [trades, flattened]


class CeilingRefused(RuntimeError):
    """An input k*(1) cannot stand behind."""


def lever_sessions(s1_session: str, available: Sequence[str] | None = None) -> tuple[str, ...]:
    """The lever sessions whose S1 session is `s1_session` (`s1_range.LEVER_SESSIONS`), those of `available` only."""
    out = tuple(ls for ls, s in S1.LEVER_SESSIONS.items() if s == s1_session)
    return out if available is None else tuple(ls for ls in out if ls in set(available))


def pooled(counts: Sequence[Counts], years: Sequence[str]) -> dict[str, list[int]]:
    """The per-year counts summed over lever sessions, the given years only."""
    out: dict[str, list[int]] = {}
    for c in counts:
        for y, v in c.items():
            if str(y) in {str(x) for x in years}:
                a = out.setdefault(str(y), [0, 0])
                a[0] += int(v[0])
                a[1] += int(v[1])
    return out


def ceiling_of(k_range: tuple[float, float], counts_at: Callable[[str, float], Counts], sessions: Sequence[str], *,
               years: Sequence[str], line: float) -> tuple[float | None, list[dict[str, Any]]]:
    """One S1 session's k*(1) and its grid rows ({k, trades, flat, share}): `k_ceiling` over the grid's pooled
    shares. None when the session has no lever session, or the grid's least k is above the line."""
    lo, hi = (float(x) for x in k_range)
    rows: list[dict[str, Any]] = []
    if not sessions:
        return None, rows
    pts = []
    for k in RES.k_grid(lo, hi):
        p = pooled([counts_at(ls, float(k)) for ls in sessions], years)
        sh = RES.unresolved_share(p, years)
        pts.append((float(k), sh))
        rows.append({"k": float(k), "trades": sum(v[0] for v in p.values()), "flat": sum(v[1] for v in p.values()),
                     "share": sh})
    return RES.k_ceiling(pts, float(line)), rows


def ceilings(k_range: Mapping[str, Sequence[float]], counts_at: Callable[[str, float], Counts], *,
             years: Sequence[str] = TSS.CHOICE_YEARS, line: float | None = None, available: Sequence[str] | None = None,
             ws: Sequence[float] = TSS.WS, log: Callable[[str], None] | None = None
             ) -> dict[tuple[str, float], float | None]:
    """{(S1 session, w): k*(1)} for every S1 session of `k_range` (the module docstring); `available` the lever
    sessions F-13's space holds (None: all)."""
    if tuple(str(y) for y in years) != tuple(TSS.CHOICE_YEARS):
        raise CeilingRefused(f"REFUSED: k*(1) is read over the choice years {TSS.CHOICE_YEARS} only, not {tuple(years)}")
    ln = float(TSS.K2_FLAT_MAX if line is None else line)
    out: dict[tuple[str, float], float | None] = {}
    for s, kr in k_range.items():
        each = [ceiling_of((float(kr[0]), float(kr[1])), counts_at, (ls,), years=years, line=ln)[0]
                for ls in lever_sessions(s, available)]
        c = None if not each or any(x is None for x in each) else float(min(each))
        if log:
            log(f"k*(1) {s}: {c} (lever sessions {each})")
        for w in ws:
            out[(s, float(w))] = c
    return out


# ------------------------------------------------------------------------------------------------ production


def load_map_script(repo: Path | str) -> Any:
    """`scripts/f13_resolution_map.py` as a module (its `setup` builds the base; the file's blob is checked first by
    the runner), loaded through `survey_reading.load_script` (registered before it runs)."""
    from extended import survey_reading as RD

    return RD.load_script(Path(repo) / "scripts" / "f13_resolution_map.py", "f13_resolution_map")


@dataclass
class Reference:
    """F-13's space, base, schedule builder and runner, as `f13_resolution_map.setup()` builds them."""

    space: Any
    base: Mapping[str, Any]
    build: Callable[[Mapping[str, Any]], Mapping[str, Any]]
    runner: Any

    @classmethod
    def from_setup(cls, env: Mapping[str, Any]) -> "Reference":
        return cls(env["space"], env["base"], env["build"], env["runner"])

    def sessions(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(sl.session for sl in self.space.slots))

    def route(self, session: str, k: float) -> Any:
        """The reference cell's route of `session` at stop multiple `k` (the module docstring), at the caps alone."""
        from extended import search_space as SS
        from extended import survey_parts as SP
        from extended import survey_route as SR

        name = f"{session}.0"
        k_in = float(self.space.dim(SS.slot_dim(name, "S1")).lo)
        w_in = float(self.space.dim("S2").lo)
        d = RES.reference_design(self.space, self.base, session, k_in, w_in)
        sched = self.build(dict(d))
        rspace = SP.route_space(sched["slots"])
        rd = SP.expand(rspace, sched["design"])
        rt = SR.at_caps(SR.route(rspace, rd, side_rules=self.runner.side_rules,
                                 source_params=self.runner.source_params))
        return with_k(rt, k)


def with_k(rt: Any, k: float) -> Any:
    """The route with its one p14 slot at stop multiple `k`; refused unless the route is one p14 component."""
    if len(rt.slots) != 1 or rt.slots[0].source != RES.MAP_SOURCE:
        raise CeilingRefused(f"REFUSED: the reference cell is not one {RES.MAP_SOURCE} component: "
                             f"{[s.source for s in rt.slots]}")
    sl = rt.slots[0]
    if sl.entry != RES.MAP_ENTRY or int(sl.latency) != int(RES.MAP_LATENCY):
        raise CeilingRefused(f"REFUSED: the reference cell's entry and L are {sl.entry}, {sl.latency}, not "
                             f"{RES.MAP_ENTRY}, {RES.MAP_LATENCY}")
    return dataclasses.replace(rt, slots=(dataclasses.replace(sl, k=float(k)),))


def counts_on(route_at: Callable[[str, float], Any], *, hist: Any, cal: Any, day_kinds: Mapping[str, str],
              trail: Mapping[str, Any], fee_for_stop: Callable[[int], float], tick_value: float,
              market_entry_ticks: float) -> Callable[[str, float], Counts]:
    """`counts_at(session, k)`: `resolution_range.session_counts` of the reference route at w = 1, no news window."""
    def counts_at(session: str, k: float) -> Counts:
        c = RES.session_counts(route_at(session, k), hist, cal=cal, day_kinds=day_kinds, news_windows=None,
                               fee_for_stop=fee_for_stop, tick_value=tick_value,
                               market_entry_ticks=market_entry_ticks, trail=trail, ws=(W_WALK,))
        return c[W_WALK]
    return counts_at


__all__ = ["TASK", "CeilingRefused", "lever_sessions", "pooled", "ceiling_of", "ceilings", "load_map_script",
           "Reference", "with_k", "counts_on"]

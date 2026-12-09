"""Q-290 (F-13 text 3's head item 14; sections 3, 6, 7 and 13): the narrowed survey's **grid** -- the survey-spec
block's `grid` key read and refused off its declared form, its cells enumerated on the space's own dependent spans in
the declared order, each checked by `Space.check` and recorded by the ledger, and the plateau's neighbours on it.

    from extended import survey_grid as SG
    g = SG.check_grid(block["grid"], n=block["survey"]["n"], max_proposals=block["survey"]["max_proposals"])
    cells = SG.cells(g)                       # [GridCell], the declared order: the schedule, then w, then k, then risk
    plan = SG.Plan.of(space, g)               # every dimension placed: on the grid, fixed, or refused at the build
    design = plan.design(cell)                # the space's own `decode` at the cell's unit point
    out = SG.enumerate_grid(space, g, pen)    # every cell recorded (a refused one never replaced); the admitted designs

**The form** (`GRID_KEYS`, every key required, none other): `schedules` -- the nested schedules, each a list of
distinct sessions, each holding the one before it (section 4: NY AM alone; NY AM and NY PM; all five); `levels` -- the
unit coordinates of the searched levers' levels, each `[numerator, denominator]` strictly inside (0, 1), strictly
increasing; `order` -- exactly `ORDER` (the schedule, then w, then each on slot's k, then S3), the enumeration's nesting
and the decode's; `tied` -- exactly `TIED` (S4 at S3's unit level of its own span); `stop_after` -- one of
`STOP_AFTER` (`screen`: the run ends after the grid's screen and the baselines' screen readings); `fixed` -- every
non-grid lever's one value, and the shared cap `joint_cap`. The block's `survey.method` is `grid`, its `n` and
`max_proposals` the grid's product, len(schedules) x len(levels)^3.

**A cell's design** (`Plan.design`): a unit point decoded by the space's own `Space.decode` -- so every dependent span
(the design's w bounded by its on sessions' region, each S1 by k*(w), the risk by the design's own stops) is the
space's, never recomputed here -- with each dimension's coordinate: an on/off slot at its schedule's cell; S2, each on
slot's S1 and S3 at the cell's levels; S4 at S3's (`TIED`); a fixed categorical at its cell's centre; a fixed integer
or real at its value's lattice point (a value naming a verified rule key -- A6's `max_active_funded_accounts` -- read
from Stage 2's verified ledger through `firm_terms.stage2_value`, never typed); T3's `whole` the window's first mark at its lowest and its last at its
highest; an inactive dimension at the space's inactive coordinate. The decoded design is then read back against every
intended value (`Plan.design` refuses a decode that moved one: a fixed value off its cells, an `on` the region holds
off is recorded as a refused cell instead, below). A dimension the grid neither steps nor fixes refuses the build
(`GridRefused`): nothing is left to a default.

**The ledger** (`enumerate_grid`): every cell, in the declared order, checked by `Space.check` and recorded through the
survey role's pen with its refusal -- a cell the space refuses is recorded and **never replaced** (no fill-in draw); a
schedule holding a session the region holds off is recorded refused (class `invalid`), its design the space's decode.

**The plateau on the grid** (section 7, the full-scope family's, kept to reuse): `neighbours(g, cell)` -- the axes
neighbourhood at radius one grid level along S2, S1 (every on slot together) and the risk (S3 with S4), tested, and
the schedule's nested neighbours read beside; `k_tested(g)` the most tested neighbours a cell can have (k = 6 at three
levels each, refused above `K_TESTED_DECLARED`), `k_max(g)` with the beside ones (8).

**The pilot's sizes** (`pilot_sizes`): the grid's cell count and its stop, for `scripts/f13_pilot.py`'s `sizes`.

Pure: reads the space handed in and, for a rule-key value, the verified record; no bar, no file of results, no draw.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from fractions import Fraction
from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

import numpy as np

TASK = "Q-290"
GRID = "grid"
METHOD = "grid"
GRID_KEYS = ("schedules", "levels", "order", "tied", "stop_after", "fixed")
#: the enumeration's nesting and the decode's: the schedule, then w (S2), then each on slot's k (S1), then the risk
ORDER = ("schedule", "S2", "S1", "S3")
#: the searched levers on the grid's levels (every on slot's S1 together)
SEARCHED = ("S2", "S1", "S3")
#: S4 at S3's unit level of its own span (section 3's S3 and S4 rows)
TIED = MappingProxyType({"S4": "S3"})
#: `screen`: the run ends after the grid's screen and the baselines' screen readings (the lead's scope change of
#: 2026-12-07: text 3 is the screen stage only)
STOP_AFTER = ("screen",)
SCREEN_STOP = "screen"
#: the fixed map's one key that is no lever: the shared cap of live accounts (the engine's `max_total_accounts`)
JOINT_CAP = "joint_cap"
#: T3's fixed cell: the whole session window -- each slot's first mark at its lowest, its last at its highest
WHOLE = "whole"
#: the plateau on the grid: tested neighbours a cell can have at most (section 7: three levers, two each), and the
#: declared bound with the schedule's read beside (two more)
K_TESTED_DECLARED = 6
K_BESIDE_DECLARED = 2


class GridRefused(ValueError):
    """The `grid` key off its declared form, or a space the grid cannot place: a defect, never a refused cell."""


@dataclass(frozen=True)
class Grid:
    schedules: tuple[tuple[str, ...], ...]
    levels: tuple[Fraction, ...]
    order: tuple[str, ...]
    tied: Mapping[str, str]
    stop_after: str
    fixed: Mapping[str, Any]
    joint_cap: int

    @property
    def n(self) -> int:
        return len(self.schedules) * len(self.levels) ** len(SEARCHED)

    def unit(self, i: int) -> float:
        return float(self.levels[int(i)])


@dataclass(frozen=True)
class GridCell:
    """One cell: the schedule's index and the level index of S2, S1 and S3 (S4 tied to S3)."""

    schedule: int
    S2: int
    S1: int
    S3: int

    @property
    def label(self) -> str:
        return f"grid[{self.schedule},{self.S2},{self.S1},{self.S3}]"

    def index(self, lever: str) -> int:
        return int(getattr(self, lever))


# ------------------------------------------------------------------------------------------------ the form


def _whole(x: Any, what: str, lo: int = 0) -> int:
    if isinstance(x, bool) or not isinstance(x, int) or x < lo:
        raise GridRefused(f"{what} is a whole number at least {lo}, got {x!r}")
    return int(x)


def check_grid(g: Any, *, n: Any, max_proposals: Any, method: Any = METHOD) -> Grid:
    """The `grid` key checked against its declared form (the module docstring), or `GridRefused`."""
    if method != METHOD:
        raise GridRefused(f"a grid is read under the survey method {METHOD!r}, got {method!r}")
    if not isinstance(g, Mapping) or set(g) != set(GRID_KEYS):
        got = sorted(g) if isinstance(g, Mapping) else type(g).__name__
        raise GridRefused(f"the grid holds exactly {sorted(GRID_KEYS)}, got {got}")
    sch = g["schedules"]
    if not isinstance(sch, list) or not sch:
        raise GridRefused("the grid's schedules are a non-empty list")
    schedules: list[tuple[str, ...]] = []
    for s in sch:
        if not isinstance(s, list) or not s or not all(isinstance(x, str) and x for x in s) or len(set(s)) != len(s):
            raise GridRefused(f"a schedule is a non-empty list of distinct sessions, got {s!r}")
        schedules.append(tuple(s))
    for a, b in zip(schedules, schedules[1:]):
        if not set(a) < set(b):
            raise GridRefused(f"the schedules are nested, each adding sessions to the one before: {list(a)} then "
                              f"{list(b)}")
    lv = g["levels"]
    if not isinstance(lv, list) or len(lv) < 2:
        raise GridRefused("the grid's levels are a list of at least two unit coordinates")
    levels = []
    for x in lv:
        if not isinstance(x, list) or len(x) != 2:
            raise GridRefused(f"a level is [numerator, denominator], got {x!r}")
        num, den = _whole(x[0], "a level's numerator", 1), _whole(x[1], "a level's denominator", 1)
        f = Fraction(num, den)
        if not 0 < f < 1:
            raise GridRefused(f"a level lies strictly inside (0, 1), got {num}/{den}")
        levels.append(f)
    if any(b <= a for a, b in zip(levels, levels[1:])):
        raise GridRefused(f"the levels are strictly increasing, got {[str(f) for f in levels]}")
    if g["order"] != list(ORDER):
        raise GridRefused(f"the grid's order is exactly {list(ORDER)}, got {g['order']!r}")
    if g["tied"] != dict(TIED):
        raise GridRefused(f"the grid's tie is exactly {dict(TIED)}, got {g['tied']!r}")
    if g["stop_after"] not in STOP_AFTER:
        raise GridRefused(f"the grid's stop is one of {list(STOP_AFTER)}, got {g['stop_after']!r}")
    fx = g["fixed"]
    if not isinstance(fx, Mapping) or not fx or JOINT_CAP not in fx:
        raise GridRefused(f"the grid's fixed levers are a mapping holding the shared cap {JOINT_CAP!r}")
    bad = [k for k in fx if k in SEARCHED or k in TIED or k == "T2" or not isinstance(k, str)]
    if bad:
        raise GridRefused(f"a fixed lever is one the grid steps (the schedule, S1, S2, S3 or S4): {bad}")
    cap = _whole(fx[JOINT_CAP], "the shared cap", 1)
    for k in ("A6", "A7"):
        v = fx.get(k)
        if isinstance(v, int) and not isinstance(v, bool) and v > cap:
            raise GridRefused(f"{k} = {v} lies above the shared cap of {cap} live accounts (no cap lifted)")
    grid = Grid(tuple(schedules), tuple(levels), tuple(ORDER), TIED, str(g["stop_after"]),
                MappingProxyType({k: v for k, v in fx.items() if k != JOINT_CAP}), cap)
    nn, mp = _whole(n, "the survey's n", 1), _whole(max_proposals, "max_proposals", 1)
    if nn != grid.n or mp != grid.n:
        raise GridRefused(f"the survey's n and max_proposals are the grid's product {len(schedules)} x "
                          f"{len(levels)}^{len(SEARCHED)} = {grid.n}, got {nn} and {mp}")
    return grid


def cells(g: Grid) -> list[GridCell]:
    """Every cell in the declared order: the schedule outermost, then S2, then S1, then S3 (S4 tied)."""
    r = range(len(g.levels))
    return [GridCell(s, w, k, x) for s, w, k, x in itertools.product(range(len(g.schedules)), r, r, r)]


# ------------------------------------------------------------------------------------------------ the decode


def rule_value(key: str) -> Any:
    """A fixed value that names a verified rule key, read from Stage 2's verified ledger (`firm_terms.stage2_value`,
    which refuses any status but `verified`) -- never typed. A6's `max_active_funded_accounts` is such a key."""
    from extended import firm_terms as FT

    return FT.stage2_value(key)


@dataclass(frozen=True)
class Plan:
    """Where each of the space's dimensions takes its coordinate (the module docstring)."""

    space: Any
    grid: Grid
    #: dimension name -> ("on", session) | ("level", lever) | ("fixed", value) | ("first",) | ("last",)
    how: Mapping[str, tuple] = field(repr=False)

    @classmethod
    def of(cls, space: Any, g: Grid, *, resolve: Callable[[str], Any] = rule_value) -> "Plan":
        from extended import search_space as SS

        sess = {sl.name: sl.session for sl in space.slots}
        sessions = set(sess.values())
        used = {x for s in g.schedules for x in s}
        if not used <= sessions:
            raise GridRefused(f"a schedule names a session no slot holds: {sorted(used - sessions)}")
        how: dict[str, tuple] = {}
        fixed_used: set[str] = set()
        for d in space.dims:
            lever = d.lever
            if d.slot is not None and d.name == SS.slot_dim(d.slot, "on"):
                how[d.name] = ("on", sess[d.slot])
            elif lever in SEARCHED or lever in TIED:
                if d.kind == SS.CAT:
                    raise GridRefused(f"{d.name}: a searched lever on the grid is numeric, got a categorical")
                how[d.name] = ("level", TIED.get(lever, lever))
            elif lever in g.fixed:
                v = g.fixed[lever]
                fixed_used.add(lever)
                if lever == "T3" and v == WHOLE:
                    if d.name.endswith(".first"):
                        how[d.name] = ("first",)
                    elif d.name.endswith(".last"):
                        how[d.name] = ("last",)
                    else:
                        raise GridRefused(f"{d.name}: T3 {WHOLE!r} places a window's first and last marks only")
                else:
                    if d.kind != SS.CAT and isinstance(v, str):
                        v = resolve(v)
                        if isinstance(v, bool) or not isinstance(v, (int, float)):
                            raise GridRefused(f"{d.name}: the rule key {g.fixed[lever]!r} reads {v!r}, not a number")
                        if lever in ("A6", "A7") and v > g.joint_cap:
                            raise GridRefused(f"{lever} = {v} (rule key {g.fixed[lever]!r}) lies above the shared cap "
                                              f"of {g.joint_cap} live accounts")
                    how[d.name] = ("fixed", v)
            else:
                raise GridRefused(f"the grid neither steps nor fixes the dimension {d.name} (lever {lever}): nothing is "
                                  "left to a default")
        unused = sorted(set(g.fixed) - fixed_used)
        if unused:
            raise GridRefused(f"the grid fixes levers the space does not hold: {unused}")
        return cls(space, g, MappingProxyType(how))

    def unit_point(self, cell: GridCell) -> tuple[np.ndarray, dict[str, Any]]:
        """The cell's unit point and the intended value of every categorical and fixed dimension (read back by
        `design`); built dimension by dimension on the space's own decode of the prefix (dependent cells and spans)."""
        from extended import search_space as SS

        sp, g = self.space, self.grid
        sched = set(g.schedules[cell.schedule])
        u = np.full(sp.d, SS._INACTIVE_U)
        intended: dict[str, Any] = {}
        top = float(np.nextafter(1.0, 0.0))
        for j, d in enumerate(sp.dims):
            prefix = sp.decode(u)                        # the coordinates before j decide j's cells and bounds
            part = {k: prefix[k] for k in sp.names()[:j]}
            if not sp.active(d, part):
                continue
            h = self.how[d.name]
            if h[0] == "on":
                want = SS.ON if h[1] in sched else SS.OFF
                cs = d.cells_of(part)
                intended[d.name] = want
                u[j] = (cs.index(want) + 0.5) / len(cs) if want in cs else 0.5
            elif h[0] == "level":
                u[j] = g.unit(cell.index(h[1]))
            elif h[0] == "first":
                u[j] = 0.0
                intended[d.name] = ("bound", "lo")
            elif h[0] == "last":
                u[j] = top
                intended[d.name] = ("bound", "hi")
            else:
                v = h[1]
                intended[d.name] = v
                if d.kind == SS.CAT:
                    cs = d.cells_of(part)
                    if v not in cs:
                        raise GridRefused(f"{d.name}: the fixed value {v!r} is not one of its cells {cs}")
                    u[j] = (cs.index(v) + 0.5) / len(cs)
                else:
                    lo, hi = d.bounds(part)
                    if not lo - 1e-9 <= float(v) <= hi + 1e-9:
                        raise GridRefused(f"{d.name}: the fixed value {v!r} lies outside [{lo}, {hi}]")
                    if d.step is None:
                        u[j] = 0.5 if hi == lo else (float(v) - lo) / (hi - lo)
                    else:
                        k = (float(v) - lo) / float(d.step)
                        if abs(k - round(k)) > 1e-9:
                            raise GridRefused(f"{d.name}: the fixed value {v!r} is off its lattice from {lo}")
                        u[j] = (round(k) + 0.5) / d.lattice(lo, hi)
        return u, intended

    def design(self, cell: GridCell) -> tuple[dict[str, Any], tuple[str, str] | None]:
        """(the cell's design by the space's decode, a grid refusal or None): the decode read back against every
        intended value -- a fixed value or a window bound the decode moved refuses the build (`GridRefused`); a
        schedule's `on` the region holds off is the cell's refusal (class `invalid`)."""
        sp = self.space
        u, intended = self.unit_point(cell)
        design = sp.decode(u)
        firsts = self._earliest_firsts(design)
        if firsts:                                       # the whole window's admissible first marks, then decoded again
            design.update(firsts)
            design = sp.decode(sp.unit_of(design))
            if any(design[k] != v for k, v in firsts.items()):
                raise GridRefused(f"the whole window's first marks {firsts} did not decode back")
        why = None
        for name, want in intended.items():
            got = design.get(name)
            d = sp.dim(name)
            if isinstance(want, tuple) and want and want[0] == "bound":
                lo, hi = d.bounds(design)
                if want[1] == "hi" and got != _top(d, lo, hi):
                    raise GridRefused(f"{name}: the window's last mark decoded to {got!r}")
                if want[1] == "lo" and got != firsts.get(name, int(round(lo))):
                    raise GridRefused(f"{name}: the window's first mark decoded to {got!r}")
            elif self.how[name][0] == "on":
                if got != want:
                    why = why or ("invalid", f"grid: the schedule {list(self.grid.schedules[cell.schedule])} needs "
                                             f"{name} = {want!r}, which the space holds off (the region)")
            elif not _same(got, want):
                raise GridRefused(f"{name}: the fixed value {want!r} decoded to {got!r}")
        return design, why

    def _earliest_firsts(self, design: Mapping[str, Any]) -> dict[str, int]:
        """T3's `whole` on each on slot: its first mark the earliest on the lattice that no `session`-class constraint
        of its own slot refuses (the closed 08:30-08:59 CT window, RL3's live time), its last the latest -- the
        resolution map's reference cell (`resolution_range.reference_design`: "its earliest admissible first offset
        and its latest last"). A slot no mark admits keeps its lowest, and `Space.check` refuses the cell."""
        from extended import search_space as SS

        sp, out = self.space, {}
        for sl in sp.slots:
            name = SS.slot_dim(sl.name, "first")
            if self.how.get(name, ("",))[0] != "first" or design.get(name) is None:
                continue
            own = [c for c in sp.constraints if c.cls == "session" and c.name.startswith(f"{sl.name} ")]
            d = sp.dim(name)
            lo, hi = d.bounds(design)
            trial = dict(design)
            for a in range(int(round(lo)), int(round(hi)) + 1, int(d.step or 1)):
                trial[name] = a
                if all(c.fn(trial) is None for c in own):
                    out[name] = a
                    break
        return out


def _top(d: Any, lo: float, hi: float) -> Any:
    n = d.lattice(lo, hi)
    v = lo + (n - 1) * float(d.step)
    return int(round(v))


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(b)))
    return a == b


def enumerate_grid(space: Any, g: Grid, pen: Any, *, resolve: Callable[[str], Any] = rule_value,
                   round_index: int | None = None) -> list[tuple[GridCell, dict[str, Any]]]:
    """Every cell in the declared order, its design checked by `Space.check` (after a grid refusal, which comes
    first) and recorded through `pen` with its refusal; returns the admitted (cell, design) pairs. A refused cell is
    recorded and never replaced."""
    plan = Plan.of(space, g, resolve=resolve)
    out = []
    for c in cells(g):
        design, why = plan.design(c)
        refusal = why or space.check(design)
        pen.record(space, design, refusal=refusal, round_index=round_index)
        if refusal is None:
            out.append((c, design))
    return out


# ------------------------------------------------------------------------------------------------ the plateau


def neighbours(g: Grid, c: GridCell) -> dict[str, list[GridCell]]:
    """{"tested": one level up and down along S2, S1 and the risk (an edge level has one), "beside": the schedule's
    nested neighbours (one schedule more or fewer)} -- section 7's plateau on the grid."""
    top = len(g.levels) - 1
    tested = []
    for lever in SEARCHED:
        i = c.index(lever)
        for j in (i - 1, i + 1):
            if 0 <= j <= top:
                tested.append(GridCell(**{**_fields(c), lever: j}))
    beside = [GridCell(**{**_fields(c), "schedule": s}) for s in (c.schedule - 1, c.schedule + 1)
              if 0 <= s < len(g.schedules)]
    return {"tested": tested, "beside": beside}


def _fields(c: GridCell) -> dict[str, int]:
    return {"schedule": c.schedule, "S2": c.S2, "S1": c.S1, "S3": c.S3}


def k_tested(g: Grid) -> int:
    """The most tested neighbours a grid cell can have (the plateau's exact-law family), refused above
    `K_TESTED_DECLARED`."""
    k = max(len(neighbours(g, c)["tested"]) for c in cells(g))
    if k > K_TESTED_DECLARED:
        raise GridRefused(f"a grid cell has {k} tested neighbours, above the declared k = {K_TESTED_DECLARED}")
    return k


def k_max(g: Grid) -> int:
    """Every neighbour a grid cell can have, the schedule's read beside included (section 13's bound)."""
    k = max(len(nb["tested"]) + len(nb["beside"]) for nb in (neighbours(g, c) for c in cells(g)))
    if k > K_TESTED_DECLARED + K_BESIDE_DECLARED:
        raise GridRefused(f"a grid cell has {k} neighbours, above the declared {K_TESTED_DECLARED} + "
                          f"{K_BESIDE_DECLARED}")
    return k


# ------------------------------------------------------------------------------------------------ the pilot


def pilot_sizes(block: Mapping[str, Any]) -> dict[str, Any]:
    """The grid's counts for the pilot (`scripts/f13_pilot.py`'s `sizes`): its cells, its stop, the protocol's
    stride and offset, and the plateau's k on the grid -- every one read from the block."""
    g = check_grid(block[GRID], n=block["survey"]["n"], max_proposals=block["survey"]["max_proposals"],
                   method=block["survey"]["method"])
    p = block["protocol"]
    return {"grid_cells": g.n, "stop_after": g.stop_after, "deciding_stride": int(p.get("start_stride", 1)),
            "deciding_offset": int(p.get("start_offset", 0)), "k_tested": k_tested(g), "k_max_grid": k_max(g),
            "joint_cap": g.joint_cap}


__all__ = ["TASK", "GRID", "METHOD", "GRID_KEYS", "ORDER", "SEARCHED", "TIED", "STOP_AFTER", "SCREEN_STOP", "JOINT_CAP",
           "WHOLE", "K_TESTED_DECLARED", "K_BESIDE_DECLARED", "GridRefused", "Grid", "GridCell", "check_grid", "cells",
           "rule_value", "Plan", "enumerate_grid", "neighbours", "k_tested", "k_max", "pilot_sizes"]

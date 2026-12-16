"""Q-297b item 5 (E-410 (3)-(5), E-411 (2), E-413; the combined survey's draft, section 3 and section 6's grid): **the
combined survey's cells at exactly the declaration's levels** -- S3, the S2 archetype, A14 and the A15/A17 setting --
each cell's design keys on a base design, and the refusal of every other level.

    from extended import combined_space as CSP
    for cell in CSP.cells():              # 48: S3 x the archetype x A14 x the setting, in that order
        d = CSP.design_of(cell, base)     # the base design with the cell's keys
    CSP.check_cell(cell)                  # SpaceRefused off the declared levels

**The levels** (section 3's rows): S3 $1,000, $1,500, $2,000 (`S3_LEVELS`); S2's four archetypes `flat` 1/1/1,
`table`, `wide_eval` 2/3/1, `flat_open` 1.5/1/1 (the evaluation, the funded opening, after it) -- `table` read, never
typed: its evaluation w the registered `state_policy.fresh`'s `combine_rr` (`fv3_corrected_portfolio.yaml`) and its
funded w the R's of S4's rule on the registered table (`combined_funded.s4_rule`); A14 `off` and `elected` (the
draft's `off` is `dll_election`'s `none`, the base); the A15/A17 setting 1 (`longest_waiting`, `none`, P-16's own) and
setting 2 (`longest_waiting`, `floor_target`, E-413). **Each cell's keys** (`design_keys`): S2 the evaluation's w (the
route's one w), the per-phase w (`survey_parts.PHASE_W_KEY`), S3, S4 by S4's rule (`combined_funded.s4_design_keys`:
the opening's dollars, the after's, the paid accounts' table read), A14 (`survey_parts.DLL_KEY`), A15 and A17
(`survey_parts.ROUTING_KEY`, `STATE_KEY`) and A3 `one` (section 3: required by the per-phase w). **Each cell's job**
(`job`): `survey_runner.design_job` on the cell's design with the band rule `BAND` -- item 9 (E-413; section 4): one
stop band for every cell, the Combine row's from its cost floor to its wide edge (`survey_route.ONE_BAND`,
`lever_space.one_band()`; Q-298's checkpoint review: H4's gate band's narrow edge stood aside whole weeks),
and no risk bound (F-13 round 4's bound lives in `survey_parts.make_space`'s `stops`, which this family never calls:
its S3 levels are dollar figures on record, not coordinates of a span). Nothing here reads a bar, an outcome or a
result file.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from extended import combined_funded as CF
from extended import dll_election as DE
from extended import survey_parts as SP
from extended import survey_route as SR

TASK = "Q-297b"
ROOT = Path(__file__).resolve().parent.parent
PORTFOLIO_REL = "vendor/stage2/config/fv3_corrected_portfolio.yaml"

#: section 3's S3 row: the evaluation's asked risk, dollars at the stop
S3_LEVELS = (1000.0, 1500.0, 2000.0)
#: section 3's S2 row, the archetypes' order, and the three declared outright (`table` is read, `archetypes`)
ARCHETYPE_ORDER = ("flat", "table", "wide_eval", "flat_open")
DECLARED_ARCHETYPES = {"flat": (1.0, 1.0, 1.0), "wide_eval": (2.0, 3.0, 1.0), "flat_open": (1.5, 1.0, 1.0)}
#: section 3's A14 row (the draft's names) and the code's level for each
A14_LEVELS = ("off", "elected")
A14_CODE = {"off": DE.BASE, "elected": DE.ELECTED}
#: section 3's A15/A17 row: the two settings (E-410 (5), E-413)
SETTINGS = {1: ("longest_waiting", "none"), 2: ("longest_waiting", "floor_target")}
#: section 3's A3 row (Q-304 #7, E-422 (4)): `cap` -- the evaluation's D-313 consistency cap on, under the declared
#: margin (`combined_conventions.MARGIN`) -- at one trade an account a session (`survey_runner.policy_for`'s `cap_one`)
A3_FIXED = "cap"
A3_CAP_ONE = True
#: item 9: the family's band rule, one band for every cell
BAND = SR.ONE_BAND
N_CELLS = len(S3_LEVELS) * len(ARCHETYPE_ORDER) * len(A14_LEVELS) * len(SETTINGS)


class SpaceRefused(ValueError):
    """A level off the declaration's."""


@dataclass(frozen=True)
class Cell:
    s3: float
    archetype: str
    a14: str
    setting: int

    @property
    def name(self) -> str:
        return f"S3={self.s3:g}|S2={self.archetype}|A14={self.a14}|set={self.setting}"


def _fresh_combine_rr() -> float:
    import yaml

    return float(yaml.safe_load((ROOT / PORTFOLIO_REL).read_text(encoding="utf-8"))["state_policy"]["fresh"]
                 ["combine_rr"])


def archetypes(rule: CF.S4Rule | None = None) -> dict[str, tuple[float, float, float]]:
    """The four archetypes' (evaluation, funded opening, after) w, `table` read from the registered plan."""
    rule = CF.s4_rule() if rule is None else rule
    out = dict(DECLARED_ARCHETYPES)
    out["table"] = (_fresh_combine_rr(), float(rule.opening_rr), float(rule.after_rr))
    return {k: out[k] for k in ARCHETYPE_ORDER}


def cells() -> list[Cell]:
    """Section 6's 48 cells, S3 outermost, then the archetype, A14 and the setting."""
    return [Cell(s3, a, a14, st) for s3, a, a14, st in itertools.product(S3_LEVELS, ARCHETYPE_ORDER, A14_LEVELS,
                                                                         sorted(SETTINGS))]


def check_cell(cell: Any) -> Cell:
    if not isinstance(cell, Cell):
        raise SpaceRefused(f"REFUSED (Q-297b item 5): a cell is a combined_space.Cell, got {type(cell).__name__}")
    if float(cell.s3) not in S3_LEVELS:
        raise SpaceRefused(f"REFUSED (Q-297b item 5): S3 is one of {S3_LEVELS}, got {cell.s3!r}")
    if cell.archetype not in ARCHETYPE_ORDER:
        raise SpaceRefused(f"REFUSED (Q-297b item 5): S2 is one of {ARCHETYPE_ORDER}, got {cell.archetype!r}")
    if cell.a14 not in A14_LEVELS:
        raise SpaceRefused(f"REFUSED (Q-297b item 5): A14 is one of {A14_LEVELS}, got {cell.a14!r}")
    if cell.setting not in SETTINGS or isinstance(cell.setting, bool):
        raise SpaceRefused(f"REFUSED (Q-297b item 5): the A15/A17 setting is one of {sorted(SETTINGS)}, got "
                           f"{cell.setting!r}")
    return cell


def design_keys(cell: Cell, rule: CF.S4Rule | None = None) -> dict[str, Any]:
    """The cell's keys on a design (the module docstring)."""
    check_cell(cell)
    rule = CF.s4_rule() if rule is None else rule
    ev, op, af = archetypes(rule)[cell.archetype]
    a15, a17 = SETTINGS[cell.setting]
    return {"S2": float(ev), SP.PHASE_W_KEY: {"evaluation": float(ev), "funded_open": float(op),
                                              "funded_after": float(af)},
            "S3": float(cell.s3), **CF.s4_design_keys(rule), SP.DLL_KEY: A14_CODE[cell.a14],
            SP.ROUTING_KEY: a15, SP.STATE_KEY: a17, "A3": A3_FIXED}


def design_of(cell: Cell, base: Mapping[str, Any], rule: CF.S4Rule | None = None) -> dict[str, Any]:
    """The base design (every other lever at its fixed value) with the cell's keys; refused where the base already
    carries one of them at another value but the declared A3."""
    keys = design_keys(cell, rule)
    clash = sorted(k for k in keys if k in (SP.ROUTING_KEY, SP.STATE_KEY, SP.DLL_KEY, SP.FUNDED_AFTER_KEY,
                                           SP.PAID_KEY, SP.PHASE_W_KEY) and base.get(k) not in (None, keys[k]))
    if clash:
        raise SpaceRefused(f"REFUSED (Q-297b item 5): the base design carries the cell's keys {clash}")
    return {**dict(base), **keys}


def job(cell: Cell, base: Mapping[str, Any], rspace: Any, *, rule: CF.S4Rule | None = None, **kw: Any) -> Any:
    """The cell's job: `survey_runner.design_job` on `design_of(cell, base)` with the family's band rule (`BAND`);
    `kw` the runner's own (base, side_rules, source_params, trades_per_day)."""
    from extended import survey_runner as RN

    if "band" in kw:
        raise SpaceRefused("REFUSED (Q-297b item 9): the family's band rule is fixed (BAND), never passed")
    if "a3_cap_one" in kw:
        raise SpaceRefused("REFUSED (Q-304 #7): A3's one trade a session is the family's (A3_CAP_ONE), never passed")
    return RN.design_job(design_of(cell, base, rule), rspace, band=BAND, a3_cap_one=A3_CAP_ONE, **kw)


__all__ = ["TASK", "S3_LEVELS", "ARCHETYPE_ORDER", "DECLARED_ARCHETYPES", "A14_LEVELS", "A14_CODE", "SETTINGS",
           "A3_FIXED", "A3_CAP_ONE", "BAND", "N_CELLS", "SpaceRefused", "Cell", "archetypes", "cells", "check_cell", "design_keys",
           "design_of", "job"]

"""Q-234 (E-311; E-297 (2), (3)): the Topstep $50K survey's parts -- the build before F-13's pin, items 2, 7 and 11 of
the draft declaration's head list (`prereg/DRAFT_F-13_topstep_survey.md`, wt/wt-fs1 cf0de24, lines 39-114). The
survey-spec block names each part by its factory here (`extended.survey_parts:make_<part>`).

**The deciding bound's inputs (item 11; the draft's section 8 (i)).** `bound_inputs` maps W42-R2's composite -- the
weighted mean of the per-unit clipped z of `wave42.unit_scores`, as `wave42.composite_per_seed` computes it -- into
2.2 (a)'s McDiarmid bound (`three_way_stats.mcdiarmid` over `three_way_stats.Dimension`s): each dimension's per-unit
value is the raw x_d(u) at B* (`wave42.unit_values`), B-5 applied per unit first (a unit not passed by W takes the
upper cap on cost), a "lower" dimension entering as its reflection lo_d + hi_d - x_d(u), the whole clipped to the
pinned caps [lo_d, hi_d] by the dimension's definition (source `clip`); so a_d = lo_d and **r_d = hi_d - lo_d**, and
each unit's c_u is the sum over d of 1[u in E_{h_d}] 2 w_d / (J |E_{h_d}|) (`c_u_formula`). `bound_problems` is the
refusing check: the bound's estimate equals the `composite_per_seed` difference averaged over the J seeds, and its sum
of c_u^2 equals the formula; a planted r_d = 1 on a dollar dimension fails both.

**The space (item 2; the draft's section 3 and the survey-spec block's `space` part).** `make_space(slots=, sources=,
held=, design_wide=)` is `search_space.from_lever_space(slots=)` narrowed by the declaration, nothing retyped: T1's cells
per session to the declared sources (`p14` everywhere, `rl3` in NY AM: each a source with a playbook side,
`survey_route.SIDED`, and one the loader offers there); the levers held by the declaration (T7 at `off`, A1 and A2 at
`steady`) fixed at their declared cell and labelled in `Space.held`, never dimensions; and the reward-to-risk S2 one
design-wide dimension in place of one a slot, its range the loader's (the route's re-read m-4, option (b)). **S1 is
required** (item 6; section 3's S1 row, E-297 (3)): the space refuses (`PartsRefused`) unless S1's reading loads --
in a clean checkout without `results/s1_range.csv` as anywhere else -- never falling back to a space without S1; the
reading itself is `s1_range.load_range`'s, which refuses any file but the pinned one (`s1_range.PINNED_SHA256`).
**The resolution map** (Q-264, the lead's ruling): with `resolution={"result": <path>, "sha256": <its raw sha256>}` the
space is the map's (`resolution_range.load_map`, then `resolved_space`): each slot's S1 box the file's range (the caps'
k range, round 2), a session with no feasible k at any w held off, and the region drawn directly (round 3): the slots'
on/off first, then the design's w up to the least w_max of its on sessions, then each on slot's k up to k*(w) (dependent
bounds), the joint constraint k <= k*(w) a slot kept as a guard under the class `resolution` that never fires on a
drawn design; with `stops` (round 4) S3 and S4 drawn last, each under the risk the design's own stops carry
(`resolution_range.risk_bounded`: the classes `risk_room`, counted, and `risk_bound`, a guard); a sha256 not cited, a file not the map's clean run, or a line other
than the gate's refuses (`PartsRefused`). Without it the space is the box above (the tests' and the map's own).
`k_max(space)` is the plateau's largest axes neighbourhood on the built space, every lever's neighbours counted, the
categoricals' read beside included (section 13's bound on the plateau's cells: refused above `K_MAX_DECLARED`);
`k_stepped(space)` the largest **tested** neighbourhood -- continuous and integer levers only, the categoricals read
beside under F-13's rule (Q-246, E-339 (2); `plateau.PlateauRule.categoricals`) -- the k of the exact law's
tolerance (section 7: refused above `K_STEPPED_DECLARED`).

**The schedule builder (item 2).** The survey's design is mapped onto the route's space -- the same loader's
`from_lever_space(slots=)`, every on slot's S2 the design's one w, each held lever at its declared cell -- by
`to_route` (the survey space's check, then `expand`), and the route's own `space.check` must admit the result (a
refusal there is a defect of this module, `RouteRefused`, never a refused cell). `make_schedule()` (no declared
parameters) returns the builder: `expand` on the route's space of the design's own slots (`slots_of`); the route's
`route(...)` is called with the runner's declared side rules and source parameters (`route_point`).

**The gate (item 2; section 6's gates, the survey-spec block's `gate` part).** `make_gate(pair_cap=)` refuses a design
on its declared keys only (Q-223: its table keys first, `TABLE_KEYS`, then `realised_risk`, and `gate.table` the
table keys alone, read by the exact-bound screen before the campaign, `extended/survey_screen.py`), each an array over
the reading's units (start by seed) the runner reports: `supply` (the
fewest scheduled trades in any search year: none in some year refuses), `unresolved_share` (the largest of the overall
and every search year's share of trades the walk flattened -- any forced flatten, the 15:10 CT one or a closed or news
window's, Q-263 (3): above D-212's line as D-308 raised it, read by
`t7_forecast.admission_line` from Stage 2's vendored config, refuses), the path keys `realised_risk` (each unit's
share of booked trades whose realised risk is within `REALISED_TOL` of the allowance-capped intention) and
`realised_booked` (each unit's booked trades) -- **the reading's pooled share below `REALISED_SHARE` less
`REALISED_Z` start-clustered standard errors refuses**, the rule below; section 4's row, E-022 (1), E-032 --,
`stop_band` (the scheduled trades outside
the stop band: any refuses) and `pair_share` (the largest resting component's share of fills the pair rule settled:
above `pair_cap` refuses). The gate reads nothing else (F-10).

**The realised-risk gate: the reading's pooled share, start-clustered (Q-246; the operator's directive E-339 (2);
re-declared at the red team's B-1, the lead's remedy (a)).** History of the rule: the first refused a design when any
one unit fell below `REALISED_SHARE`, so its false refusal grew with the units read (towards one at the deciding and
re-read sizes); Q-246's next form counted units below, then starts below, against a line calibrated at the least
favourable trade count -- but the share of starts below has a null mean q(N, p0) that moves with the trades N a start
books, which the design's levers set, so the share it enforced was about 0.76 at N = 10 and 0.82 at N = 20, not 0.90
(the red team's B-1). Both are kept as mutants a test kills (`tests/test_realised_gate.py`). The rule now:
- *the statistic* -- **the reading's pooled realised share** P = sum W / sum B over every start and seed index, W a
  unit's booked trades within `REALISED_TOL` of their capped intention and B its booked trades (the keys
  `realised_risk` x `realised_booked` and `realised_booked`; `realised_start_counts` recovers W exactly and refuses a view
  where it is not a whole count); its expectation is the history's own share of trades within, at any trade count;
- *its standard error* -- **clustered at the start**, the unit of independence across the coin's draws (the coin key
  carries the start, `three_way_keys`' choice 3): the ratio estimator's sandwich variance over starts,
  se^2 = S / (S - 1) x sum_s (W_s - P B_s)^2 / (sum B)^2, W_s and B_s a start's sums over its seed indices
  (`realised_pooled`), so any dependence among one start's seed indices and trades is inside its cluster;
- *the gate* -- **refuse when P < `REALISED_SHARE` - `REALISED_Z` x se** (`realised_refuses`), one-sided, `REALISED_Z`
  the standard normal's 1 - `REALISED_ALPHA` quantile declared before any reading: a design at the contract's edge
  (P's expectation exactly 0.90) is refused at about `REALISED_ALPHA`, flat in the trades a start books and in the
  start count, and a design below the edge with probability rising to one as the starts grow; a reading that books no
  trade passes (supply gates an empty schedule); fewer than two starts refuse (no variance), and a Topstep run below
  `REALISED_STARTS_MIN` starts refuses at run time (`survey.gate_check`, the red team's m-5);
- `REALISED_STARTS_MIN`, the fewest starts a reading the gate decides on carries: E-326 (3)'s coarsest screen (every
  `survey_seeds.SCREEN_STRIDE`'s largest-th start of the pinned search calendar's sessions,
  `results/search_calendar.csv`, at the offset that leaves the fewest: `realised_starts`); the rate is checked from
  there to the deciding size;
- *the level and power, printed* -- `realised_calibration(n_starts, sizes)` gives, for each declared read size, its
  starts and units, the rate at the edge by a seeded simulation of the gate's own statistic
  (`realised_simulate`, `REALISED_SIM_SEED`, `REALISED_SIM_REPS`; each start's trades independent at p, the trades
  a start books `REALISED_POWER_TRADES`), the effective line at the edge's standard error by trade count
  (`realised_effective_line`) and the power by the normal approximation (`realised_power`) on `REALISED_POWER_P`;
  `scripts/f13_realised_line.py` prints it for the draft's declared sizes;
- *what it does not cover (the red team's m-1, disclosed)* -- the start-clustered variance is conditional on the
  history: it measures the coin's spread across starts, not the dependence the starts share through the history
  (overlapping starts read the same historical trades). The gate reads whether this history's trades were realised
  within the tolerance at the contract's share; its level is the coin's, never a statement over histories.

**The major-news floor (item 7; section 4's conduct row; wired into the reading at Q-246's follow-up).** No position at
the full maximum position size of its account's state open across a declared release minute: `load_news` builds the
minutes (BLS 08:30 ET days, scheduled FOMC statements, and BEA's GDP releases once `BEA_DECLARED`), `news_violations`
counts on a taken-trade log (`NEWS_LOG_KEYS`), refusing a day the calendars do not cover; the reading call builds each
path's log from the engine's ledger and the race's intervals and fills a report (`news_report`, `news_add`;
`survey_reading.design_arm`), and the survey refuses a design with any violation as conduct tier 1 before its gate
(`survey.news_check`), its reason recorded.

**The runner and the playbook (item 2; Q-234, E-317).** `make_runner(coin_role=, side_rules=, source_params=)` is
`survey_runner.DesignRunner` at its declared parameters (each design's job, its units, the stress arms;
`extended/survey_runner.py`); `make_playbook()` is `survey_playbook.write` (`extended/survey_playbook.py`).

**The reachability check (item 2; section 6's one rule for a `RouteRefused`).** `reachability(space, rspace, n, seed=,
side_rules=, source_params=)` draws `n` points of the declared space by `search_space.Sampler` (Sobol) on a ledger of
its own and routes each through `survey_route.route` (no bars); it returns the count and every refusal. The declared
check is 4096 points at the survey build's tests' seed (`survey_seeds`' `survey_topstep_tests`); none may refuse.
"""
from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from extended import lever_space as LS
from extended import search_space as SS
from extended import survey_route as SR
from extended import three_way_stats as ST
from extended import wave42 as W42

TASK = "Q-234"
#: the tolerance of the bound check: the estimate and the sum of c_u^2 against their references (float sums of
#: different orders; far below any composite difference that matters)
BOUND_TOL = 1e-12
#: the survey-spec block's space parameters this build supports (section 3): the held levers and their cells, and the
#: design-wide levers
HELD = {"T7": "off", "A1": "steady", "A2": "steady", "S5": "mixed"}   # S5 fixed at `mixed` (E-315 (2): the draw
#                                                                        prices fees by the mini-mix only, D-324)
DESIGN_WIDE = ("S2",)
HELD_LABEL = "held by the declaration (F-13 section 3): fixed at its declared cell, never a dimension"
#: section 13's declared bound on the plateau's largest axes neighbourhood, every lever's neighbours counted (the
#: categoricals' read beside included): `k_max` refuses a space above it
K_MAX_DECLARED = 75
#: Q-246: section 7's declared bound on the plateau's largest **tested** neighbourhood (continuous and integer levers;
#: the categoricals read beside): the k of the exact law's tolerance, `plateau.critical_value(0.05, K_STEPPED_DECLARED,
#: 64)`; `k_stepped` refuses a space above it
K_STEPPED_DECLARED = 44
#: section 4's realised-risk row (E-022 (1), E-032): within this share of the allowance-capped intention ...
REALISED_TOL = 0.10
#: ... on at least this share of trades (the reading's pooled realised share; the contract's edge)
REALISED_SHARE = 0.90
#: Q-246 (E-339 (2); re-declared at the red team's B-1): the pooled rule's one-sided level and its normal quantile,
#: declared before any reading -- a design at the contract's edge is refused about `REALISED_ALPHA` of the time
#: (the module docstring); `REALISED_Z` is the standard normal's 1 - `REALISED_ALPHA` quantile, recomputed by
#: `tests/test_realised_gate.py`
REALISED_ALPHA = 0.05
REALISED_Z = 1.6448536269514722
#: the fewest starts a reading the gate decides on carries (E-326 (3)'s coarsest screen on the pinned search calendar:
#: every largest-stride-th of its sessions); a Topstep run below it refuses (`survey.gate_check`, m-5)
REALISED_STARTS_MIN = 103
#: printed beside, never a line: the planted rates within the tolerance, the trades a start books, and the seeded
#: simulation of the rate at the edge (the brief's number as its seed; draws for the print and the tests only)
REALISED_POWER_P = (0.8, 0.85, 0.88)
REALISED_POWER_TRADES = (9, 10, 12, 16, 20, 30, 32, 160)
REALISED_SIM_SEED = 246
REALISED_SIM_REPS = 4000
#: the gate's keys, exactly the survey-spec block's (F-10)
GATE_KEYS = ("supply", "unresolved_share", "realised_risk", "realised_booked", "stop_band", "pair_share")
#: the reachability check's protocol: the search years, one seed index; the ledger is the check's own
_REACH_BLOCKS = (("2020-01-02", "2023-12-29"),)


class PartsRefused(RuntimeError):
    """A part, an input or a check this module cannot stand behind."""


# ------------------------------------------------------------------------------------------------ item 2: the space


def require_s1() -> None:
    """Item 6: S1 is searched in every run -- the space refuses unless S1's reading loads (never `NotComputed`)."""
    try:
        LS.bounds("S1")
    except LS.NotComputed as e:
        raise PartsRefused(f"REFUSED (item 6): S1's reading is absent ({e}); the survey's space is never built without "
                           "S1 -- a clean checkout is given results/s1_range.csv by run_clean.py --supply") from None


def _narrow(base: SS.Space, sources: Mapping[str, Sequence[str]], held: Mapping[str, str],
            design_wide: Sequence[str]) -> SS.Space:
    if dict(held) != HELD:
        raise PartsRefused(f"REFUSED: the held levers are exactly {HELD}, got {dict(held)}")
    if tuple(design_wide) != DESIGN_WIDE:
        raise PartsRefused(f"REFUSED: the design-wide levers are exactly {list(DESIGN_WIDE)}, got {list(design_wide)}")
    sessions = {sl.session for sl in base.slots}
    if set(sources) != sessions:
        raise PartsRefused(f"REFUSED: the sources name every slotted session {sorted(sessions)}, got {sorted(sources)}")
    s2 = [d for d in base.dims if d.lever == "S2"]
    if not s2 or any(d.slot is None for d in s2):
        raise PartsRefused("REFUSED: the loader's S2 is one dimension a slot; this build maps it to one design-wide")
    if len({(d.lo, d.hi) for d in s2}) != 1:
        raise PartsRefused("REFUSED: the slots' S2 ranges differ; one design-wide range cannot stand for them")
    wide = SS.Dim("S2", SS.REAL, lo=float(s2[0].lo), hi=float(s2[0].hi), lever="S2")
    fixed = dict(base.fixed)
    labels = dict(base.held)
    for lever, cell in held.items():
        if lever in base.names():
            d = base.dim(lever)
            if d.slot is not None or d.kind != SS.CAT or cell not in d.every_value():
                raise PartsRefused(f"REFUSED: {lever} cannot be held at {cell!r} (cells {d.every_value()})")
            fixed[lever] = (cell,)
            labels[lever] = HELD_LABEL
        elif lever not in base.refused:
            raise PartsRefused(f"REFUSED: {lever} is neither a dimension nor refused by the loader")
    dims: list[SS.Dim] = []
    placed = False
    for d in base.dims:
        if (d.lever in held and d.slot is None) or d.lever == "S2":
            continue
        if d.slot is not None and not placed:
            dims.append(wide)
            placed = True
        if d.name in CONDITIONAL and d.slot is None:          # E-321 (3): active only under its parent's cell
            if d.kind != SS.CAT or d.active_if is not None:
                raise PartsRefused(f"REFUSED: {d.name} is not an unconditional categorical the declaration can condition")
            import dataclasses

            d = dataclasses.replace(d, active_if=CONDITIONAL[d.name])
        if d.lever == "T1" and d.slot is not None:
            sess = next(sl.session for sl in base.slots if sl.name == d.slot)
            want = tuple(sources[sess])
            if not want or len(set(want)) != len(want) or any(x not in d.values or x not in SR.SIDED for x in want):
                raise PartsRefused(f"REFUSED: {d.slot}'s sources {list(want)} are not distinct sided sources the "
                                   f"loader offers there ({list(d.values)})")
            d = SS.Dim(d.name, d.kind, values=want, active_if=d.active_if, lever=d.lever, slot=d.slot)
        dims.append(d)
    if not placed:
        dims.append(wide)
    return SS.Space(tuple(dims), fixed=fixed, refused=dict(base.refused), slots=base.slots,
                    constraints=tuple(base.constraints) + (SS.Constraint(CROSS_NAME, "rule", uncrossed),),
                    lever_checks=base.lever_checks, firm=base.firm, starts=base.starts, days=base.days, held=labels)


#: E-321 (3): A18 `lock` with A5 `consistency` is one cell (`PPLock` overrides the Standard path's eligibility only), so
#: A18 is a dimension active only on the Standard payout path -- on a Consistency design it holds None, the space's
#: inactive value (one cell), the plateau never steps it (`plateau._stepped` reads active levers only) and `expand`
#: gives the route's space the cell that runs there (`A18_INACTIVE`: the vendored account, no lock)
CONDITIONAL: dict[str, tuple[str, Any]] = {"A18": ("A5", "standard")}
A18_INACTIVE = "elig"


#: E-315 (6): RD-03's crossing rule in the space (`levers_path.Levers`, levers_path.py 222-227: Back2Funded and house
#: money never together) -- A12 above zero only with A10 at `replace`, A10 at `house_stop` or `house_zero` only with
#: A12 at zero; refused by the space's check (class `rule`) before any run, never at the path
CROSS_NAME = "A10 x A12 uncrossed (E-315 (6))"
CROSS_FREE = "replace"


def uncrossed(design: Mapping[str, Any]) -> str | None:
    a10, a12 = design.get("A10", CROSS_FREE), design.get("A12", 0)
    if a10 is not None and a12 is not None and a10 != CROSS_FREE and int(a12) > 0:
        return f"A10 = {a10!r} with A12 = {a12!r}: house money and Back2Funded are never crossed (RD-03 2.5)"
    return None


def make_space(*, slots: Mapping[str, int], sources: Mapping[str, Sequence[str]], held: Mapping[str, str],
               design_wide: Sequence[str], resolution: Mapping[str, Any] | None = None,
               stops: Any = None) -> SS.Space:
    """The survey's space (the module docstring): the loader's, S1 required, narrowed by the declaration, and by the
    resolution map when one is cited (Q-264); with `stops` its S3 and S4 drawn under the risk the design's own stops
    carry (Q-264 round 4) -- cited as {result, sha256} (round 5: the map's clean run's `results/f13_stop_reference.csv`,
    `load_stops`), or a `resolution_range.StopReference` already built (the map's own diagnostic and the tests). Both
    cited: the map and the stop reference must be **one clean run's** (`resolution_range.check_one_run`: the same
    `git_commit` and run name in both manifests; Q-264 round 6, n-4), refused otherwise."""
    require_s1()
    space = _narrow(SS.from_lever_space(slots=dict(slots)), sources, held, design_wide)
    if resolution is None:
        if stops is not None:
            raise PartsRefused("REFUSED (Q-264 round 4): the risk bound is drawn inside a resolution map's region")
        return space
    from extended import resolution_range as RES
    from extended import t7_forecast as T7

    if not isinstance(resolution, Mapping) or set(resolution) != {"result", "sha256"}:
        raise PartsRefused(f"REFUSED (Q-264): the resolution map is cited as {{result, sha256}}, got {resolution!r}")
    line, _ = T7.admission_line()
    try:
        region = RES.load_map(Path(LS.ROOT) / str(resolution["result"]), sha256=str(resolution["sha256"]),
                              line=float(line))
        ref = stops
        if isinstance(stops, Mapping):
            ref = load_stops(stops)
            RES.check_one_run(Path(LS.ROOT) / str(resolution["result"]), Path(LS.ROOT) / str(stops["result"]))
        return RES.resolved_space(space, region, ref)
    except RES.RangeRefused as e:
        raise PartsRefused(str(e)) from None


def load_stops(cite: Mapping[str, Any]) -> Any:
    """Q-264 round 5: the pinned stop reference the space part cites, {result, sha256} (`StopReference.load`: the map's
    clean run, the search years only); refused (`PartsRefused`) while not cited or not the cited file."""
    from extended import resolution_range as RES

    if not isinstance(cite, Mapping) or set(cite) != {"result", "sha256"}:
        raise PartsRefused(f"REFUSED (Q-264 round 5): the stop reference is cited as {{result, sha256}}, got {cite!r}")
    try:
        return RES.StopReference.load(Path(LS.ROOT) / str(cite["result"]), sha256=str(cite["sha256"]))
    except RES.RangeRefused as e:
        raise PartsRefused(str(e)) from None


def route_space(slots: Mapping[str, int]) -> SS.Space:
    """The route's space: the same loader's, unnarrowed (its S2 one a slot; T7, A1 and A2 dimensions)."""
    return SS.from_lever_space(slots=dict(slots))


def to_route(space: SS.Space, rspace: SS.Space, design: Mapping[str, Any]) -> dict[str, Any]:
    """The survey's design on the route's space: every on slot's S2 the design's one w (an off slot's None), each held
    lever at its declared cell; refused unless the survey's space admits the design and the route's space the
    result."""
    why = space.check(design)
    if why is not None:
        raise SR.RouteRefused(f"REFUSED: a point the survey's space refuses ({why[0]}: {why[1]})")
    return expand(rspace, design)


def route_point(space: SS.Space, rspace: SS.Space, design: Mapping[str, Any], *, side_rules: Mapping[str, Any],
                source_params: Mapping[str, Mapping[str, Any]]) -> Any:
    """`survey_route.route` of the survey's design, through `to_route`."""
    return SR.route(rspace, to_route(space, rspace, design), side_rules=side_rules, source_params=source_params)


def slots_of(design: Mapping[str, Any]) -> dict[str, int]:
    """The slots a design names (its `<session>.<i>.on` keys): {session: count}."""
    out: dict[str, int] = {}
    for key in design:
        parts = str(key).split(".")
        if len(parts) == 3 and parts[2] == "on" and parts[1].isdigit():
            out[parts[0]] = max(out.get(parts[0], 0), int(parts[1]) + 1)
    if not out:
        raise PartsRefused("REFUSED: the design names no component slot")
    return out


#: Q-203c's red team m-1, Q-282: the design's job keys -- read by the runner (`survey_runner.design_job`), never by the
#: route -- carried in the design dict so every id and cache keyed on it (`search_space.design_id`) tells two designs
#: that differ only there apart: the per-phase w (a mapping of `survey_route.PHASE_NAMES`) and A14, the DLL election
PHASE_W_KEY = "phase_w"
DLL_KEY = "A14"
#: Q-297b item 3 (E-411 (2), E-412 (3)): the funded dollars by phase -- the asked risk after the funded opening (S4 is
#: the opening's) and a paid account's read of the registered state table (`survey_runner.PAID_TABLE`)
FUNDED_AFTER_KEY = "S4_after"
PAID_KEY = "S4_paid"
#: Q-297b item 5: A15 and A17, wired (Q-203b) but held by the space (`lever_space.HELD_UNTIL_WIRED`), carried as job
#: keys (the channel Q-297a's pilot named); a design without them is read at the held cells, as before
ROUTING_KEY = "A15"
STATE_KEY = "A17"
JOB_KEYS = (PHASE_W_KEY, DLL_KEY, FUNDED_AFTER_KEY, PAID_KEY, ROUTING_KEY, STATE_KEY)


def expand(rspace: SS.Space, design: Mapping[str, Any]) -> dict[str, Any]:
    """The survey's design on the route's space, without the survey space's own check (`to_route`'s second half):
    every on slot's S2 the design's one w, each held lever at its declared cell; the route's space must admit it. The
    job keys (`JOB_KEYS`) are the runner's, not the route's: dropped here."""
    out = {k: v for k, v in design.items() if k != "S2"}
    for k in JOB_KEYS:
        out.pop(k, None)
    if "A18" in design and design["A18"] is None and "A18" in rspace.names():
        if design.get(CONDITIONAL["A18"][0]) == CONDITIONAL["A18"][1]:
            raise SR.RouteRefused("REFUSED (a defect of survey_parts.expand): A18 is None on a Standard-path design")
        out["A18"] = A18_INACTIVE                        # E-321 (3): the one cell a Consistency design runs
    w = design.get("S2")
    for sl in rspace.slots:
        key = SS.slot_dim(sl.name, "S2")
        if key in rspace.names():
            out[key] = w if design.get(SS.slot_dim(sl.name, "on")) == SS.ON else None
    for lever, cell in HELD.items():
        if lever in rspace.names():
            out[lever] = cell
    why = rspace.check(out)
    if why is not None:
        raise SR.RouteRefused(f"REFUSED (a defect of survey_parts.expand): the route's space refuses the mapped "
                              f"design ({why[0]}: {why[1]})")
    return out


def make_schedule() -> Any:
    """The schedule builder (its declared parameters none): the survey's design and its route-space design
    (`expand`, on the route's space of the design's own slots, built once a slot set); the route itself is the
    runner's call, with its declared side rules and source parameters. The survey's sampler and rounds have already
    checked the design against the survey's space."""
    cache: dict[tuple, SS.Space] = {}

    def build(design: Mapping[str, Any]) -> dict[str, Any]:
        slots = slots_of(design)
        key = tuple(sorted(slots.items()))
        if key not in cache:
            cache[key] = route_space(slots)
        return {"design": dict(design), "slots": slots, "route_design": expand(cache[key], design)}

    return build


def _largest_cells(space: SS.Space, d: SS.Dim) -> int:
    src = SS.slot_dim(d.slot, "T1") if d.slot is not None else None
    if src is None or src not in space.names():
        return len(d.labels)
    return max(len(d.cells_of({src: x})) for x in space.dim(src).every_value())


def _neighbours_of(space: SS.Space, d: SS.Dim) -> int:
    if d.kind == SS.CAT:
        return (len(d.values) if d.cells is None else _largest_cells(space, d)) - 1
    return 2


def k_max(space: SS.Space) -> int:
    """The plateau's largest axes neighbourhood on the built space: each real or integer dimension two neighbours,
    each categorical one less than its cells (a dependent one at its largest cell set), a conditional dimension counted
    only under its parent's cell (E-321 (3)): for each parent the cell whose active children give the most, its
    children counted once; refused above `K_MAX_DECLARED` (section 7)."""
    total = 0
    groups: dict[str, dict[Any, int]] = {}
    for d in space.dims:
        if d.active_if is None:
            total += _neighbours_of(space, d)
        else:
            parent, cell = d.active_if
            groups.setdefault(parent, {})
            groups[parent][cell] = groups[parent].get(cell, 0) + _neighbours_of(space, d)
    total += sum(max(by.values()) for by in groups.values())
    if total > K_MAX_DECLARED:
        raise PartsRefused(f"REFUSED: the space's largest neighbourhood is {total}, above the declared "
                           f"{K_MAX_DECLARED}")
    return total


def k_stepped(space: SS.Space) -> int:
    """Q-246: the plateau's largest **tested** axes neighbourhood on the built space under F-13's rule
    (`categoricals="beside"`): each real or integer dimension two neighbours, a categorical none (read beside), a
    conditional dimension counted only under its parent's cell, as `k_max`; refused above `K_STEPPED_DECLARED`."""
    total = 0
    groups: dict[str, dict[Any, int]] = {}
    for d in space.dims:
        n = 0 if d.kind == SS.CAT else 2
        if d.active_if is None:
            total += n
        else:
            parent, cell = d.active_if
            groups.setdefault(parent, {})
            groups[parent][cell] = groups[parent].get(cell, 0) + n
    total += sum(max(by.values()) for by in groups.values())
    if total > K_STEPPED_DECLARED:
        raise PartsRefused(f"REFUSED: the space's largest tested neighbourhood is {total}, above the declared "
                           f"{K_STEPPED_DECLARED}")
    return total


#: section 7's plateau radius is one step: a real lever's step one sixteenth of its static loaded range
PLATEAU_DIVISIONS = 16


def plateau_steps(space: SS.Space) -> dict[str, Any]:
    """Section 7's declared steps on the built space: a real lever one sixteenth of its **static** loaded range (a
    dependent bound -- S1 under the resolution region, S3 and S4 under the risk bound -- never changes it: Q-264 round
    6, n-3), an integer lever its lattice step (or one), a categorical its cells (read beside)."""
    from extended import plateau as PL

    out: dict[str, Any] = {}
    for d in space.dims:
        if d.kind == SS.CAT:
            out[d.name] = PL.CELLS
        elif d.kind == SS.INT:
            out[d.name] = d.step or 1
        else:
            out[d.name] = (float(d.hi) - float(d.lo)) / PLATEAU_DIVISIONS
    return out


def plateau_rule(fields: Mapping[str, Any], space: SS.Space, n_seeds: int, *, margin: float = 0.0) -> Any:
    """Section 7's plateau rule on the built space: the block's concrete fields (`plateau.rule` less the steps, the
    tolerance and the margin, which are the build's), the steps `plateau_steps`, the tolerance
    `plateau.critical_value(0.05, K_STEPPED_DECLARED, n_seeds)`, the margin given (delta* in the survey; steppability
    does not depend on it)."""
    from extended import plateau as PL

    keep = {k: v for k, v in fields.items() if k not in ("steps", "tolerance_se", "margin")}
    return PL.PlateauRule(steps=plateau_steps(space), tolerance_se=PL.critical_value(0.05, K_STEPPED_DECLARED,
                                                                                     int(n_seeds)),
                          margin=float(margin), **keep)


def steppable_report(space: SS.Space, designs: Sequence[Mapping[str, Any]], rule: Any) -> list[dict[str, Any]]:
    """Q-264 round 6 (the fix check's n-3): for each candidate, in order, the levers steppable under the plateau rule
    by the space alone (`plateau.steppable`: {"steppable", "unsteppable": {lever: why}}) -- the pilot's report; the
    survey's and the power gate's verdicts carry the same as `PlateauVerdict.steppable` and `unsteppable_why`."""
    from extended import plateau as PL

    return [{"candidate": i, "design_id": SS.design_id(d), **PL.steppable(space, d, rule)}
            for i, d in enumerate(designs)]


def cells(space: SS.Space, levers: Sequence[str]) -> int:
    """The distinct cells of the design-wide categorical `levers` the space admits (each combination repaired by the
    space, conditional dimensions to None where inactive): E-321 (3)'s count of A5 x A18."""
    dims = [space.dim(x) for x in levers]
    if any(d.kind != SS.CAT or d.slot is not None for d in dims):
        raise PartsRefused(f"REFUSED: {list(levers)} are not design-wide categoricals")
    import itertools

    seen = set()
    for combo in itertools.product(*[d.values for d in dims]):
        part = {d.name: v for d, v in zip(dims, combo)}
        for d in dims:
            if not space.active(d, part):
                part[d.name] = None
        seen.add(tuple(part[d.name] for d in dims))
    return len(seen)


# ------------------------------------------------------------------------------------------------ item 2: the gate


#: Q-223: the gate's keys read on the schedule (the design's trade table, before any campaign: one value a design,
#: every unit's), checked first and in this order, then the path's (`survey_screen.TABLE_KEYS`, `PATH_KEYS`)
TABLE_KEYS = ("supply", "unresolved_share", "stop_band", "pair_share")
PATH_KEYS = ("realised_risk", "realised_booked")


def make_gate(*, pair_cap: float) -> Any:
    """The gate on the declared keys (the module docstring): None when the design passes, else the first reason.
    **Q-223:** the table keys are checked first (`TABLE_KEYS`, then `PATH_KEYS`), and `gate.table` is the same
    checks on the table keys alone -- the survey's exact-bound screen reads it on the design's trade table before
    the campaign (`survey_screen`): a table refusal is the full gate's first reason on every unit, since every unit
    carries the table's value of a table key (its proof, `survey_screen`'s docstring)."""
    from extended import t7_forecast as T7

    cap = float(pair_cap)
    if not 0.0 < cap < 1.0:
        raise PartsRefused(f"REFUSED: the pair cap is a share, got {pair_cap!r}")
    line, _ = T7.admission_line()

    def _first(view: Mapping[str, Any], keys: Sequence[str]) -> str | None:
        if set(view) != set(keys):
            raise PartsRefused(f"REFUSED: the gate reads exactly {list(keys)}, got {sorted(view)}")
        x = {k: np.asarray(view[k], float) for k in keys}
        for k, v in x.items():
            if v.size == 0 or not np.isfinite(v).all():
                raise PartsRefused(f"REFUSED: the gate key {k!r} is empty or not finite")
        if (x["supply"] <= 0).any():
            return "supply: a search year with no scheduled trade"
        if (x["unresolved_share"] > line).any():
            return f"unresolved_share above D-212's line {line} (overall or in a search year)"
        if (x["stop_band"] > 0).any():
            return "stop_band: a scheduled trade outside the stop band"
        if (x["pair_share"] > cap).any():
            return f"pair_share above the pair cap {cap}"
        if "realised_risk" in x:                            # the path keys: the full gate's only (Q-223)
            # Q-246 (B-1): the reading's pooled share against the edge less z start-clustered standard errors
            w_s, b_s = realised_start_counts(x["realised_risk"], x["realised_booked"])
            share, se = realised_pooled(w_s, b_s)
            if realised_refuses(share, se):
                return (f"realised_risk: the pooled share {share:.4g} of booked trades within {REALISED_TOL} of the "
                        f"intention is below {REALISED_SHARE} - {REALISED_Z:.4g} x its start-clustered standard error "
                        f"{se:.3g} (the largest start's share of booked trades {realised_top_share(b_s):.3g}, beside: "
                        "the Q-246 fix check's f-1, a few starts booking most trades raise the edge rate)")
        return None

    def gate(view: Mapping[str, Any]) -> str | None:
        return _first(view, GATE_KEYS)

    def table(view: Mapping[str, Any]) -> str | None:
        return _first(view, TABLE_KEYS)

    gate.keys = GATE_KEYS                                   # type: ignore[attr-defined]
    gate.line = line                                        # type: ignore[attr-defined]
    gate.table = table                                      # type: ignore[attr-defined]
    gate.table_keys = TABLE_KEYS                            # type: ignore[attr-defined]
    return gate


# ------------------------------------------------------------------------------------------------ Q-246: realised risk


def realised_start_counts(share: Any, booked: Any) -> tuple[np.ndarray, np.ndarray]:
    """(W_s, B_s) a start: the gate's start-by-seed views of each unit's realised share and booked trades summed over
    the start's seed indices, W a unit's share x its booked trades. A view that is not a finite start-by-seed matrix
    pair of one shape, a share outside [0, 1], or a booked count or a within count that is not whole, refuses."""
    r, b = np.asarray(share, float), np.asarray(booked, float)
    if r.ndim != 2 or r.shape != b.shape or r.size == 0 or not (np.isfinite(r).all() and np.isfinite(b).all()):
        raise PartsRefused(f"REFUSED: the realised-risk views are one finite start-by-seed shape, got {r.shape}, "
                           f"{b.shape}")
    if (r < 0).any() or (r > 1).any() or (b < 0).any() or not (b == np.round(b)).all():
        raise PartsRefused("REFUSED: a realised share outside [0, 1] or a booked count that is not whole")
    w = r * b
    if not (np.abs(w - np.round(w)) <= 1e-6 * np.maximum(1.0, b)).all():
        raise PartsRefused("REFUSED: a unit's share x its booked trades is not a whole count of trades within")
    return np.round(w).sum(axis=1), b.sum(axis=1)


def realised_pooled(w_s: Any, b_s: Any) -> tuple[float, float]:
    """(P, se): the pooled share sum W / sum B and its start-clustered standard error, the ratio estimator's sandwich
    variance S / (S - 1) sum_s (W_s - P B_s)^2 / (sum B)^2 (the module docstring). No booked trade: (1.0, 0.0). Fewer
    than two starts refuse."""
    w, b = np.asarray(w_s, float).ravel(), np.asarray(b_s, float).ravel()
    S = w.size
    if S < 2 or b.size != S:
        raise PartsRefused(f"REFUSED: the pooled share's start-clustered error needs two starts or more, got {S}")
    tot = float(b.sum())
    if tot == 0.0:
        return 1.0, 0.0
    p = float(w.sum()) / tot
    se = math.sqrt(S / (S - 1) * float(((w - p * b) ** 2).sum())) / tot
    return p, se


def realised_top_share(b_s: Any) -> float:
    """Q-247 item 7 (the Q-246 fix check's f-1): the largest start's share of the reading's booked trades, printed
    beside the realised-risk gate's reason (never deciding): near one, a few starts carry the pooled share and the
    gate's edge rate rises above its calibrated level, so an over-refusal is visible. No booked trade: 0.0."""
    b = np.asarray(b_s, float).ravel()
    tot = float(b.sum())
    return float(b.max()) / tot if b.size and tot > 0 else 0.0


def realised_refuses(share: float, se: float) -> bool:
    """The gate's comparison: the pooled share below the edge less `REALISED_Z` standard errors (one-sided)."""
    return float(share) < REALISED_SHARE - REALISED_Z * float(se)


def realised_effective_line(trades: int, starts: int) -> float:
    """The pooled share below which a reading is refused at the edge's standard error, each start booking `trades`
    independent trades: p0 - z sqrt(p0 (1 - p0) / (S N)) -- printed by trade count beside the power."""
    n = int(trades) * int(starts)
    if n < 1:
        raise PartsRefused(f"REFUSED: a read books at least one trade, got {trades} a start on {starts} starts")
    return REALISED_SHARE - REALISED_Z * math.sqrt(REALISED_SHARE * (1 - REALISED_SHARE) / n)


def realised_power(p: float, trades: int, starts: int) -> float:
    """The normal approximation's refusal chance of a design whose trades are each within the tolerance at `p`
    independently, `trades` a start on `starts` starts: Phi((p0 - p) / sigma - z), sigma^2 = p (1 - p) / (S N)."""
    from scipy.stats import norm

    p, n = float(p), int(trades) * int(starts)
    if not 0.0 < p < 1.0 or n < 1:
        raise PartsRefused(f"REFUSED: a power reads a rate in (0, 1) and at least one trade, got {p}, {n}")
    return float(norm.cdf((REALISED_SHARE - p) / math.sqrt(p * (1 - p) / n) - REALISED_Z))


def realised_simulate(p: float, trades: int, starts: int, *, seed: int, reps: int, seeds_a_start: int = 1,
                      block: bool = False) -> float:
    """The gate's refusal rate on `reps` seeded readings (`np.random.default_rng(seed)`): `starts` starts of
    `seeds_a_start` units, each unit booking `trades` trades within at `p` independently -- or, `block`, one start's
    `trades` historical trades read alike on every seed index (the dependence inside a cluster) -- through the gate's
    own `realised_start_counts`, `realised_pooled` and `realised_refuses` (vectorised over the readings, and equal to them
    reading by reading: `tests/test_realised_gate.py`)."""
    r = np.random.default_rng(int(seed))
    S, J, N = int(starts), int(seeds_a_start), int(trades)
    if block:
        w = J * r.binomial(N, p, size=(int(reps), S)).astype(float)
    else:
        w = r.binomial(N, p, size=(int(reps), S, J)).astype(float).sum(axis=2)
    b = np.full(w.shape, float(N * J))
    tot = b.sum(axis=1)
    share = w.sum(axis=1) / tot
    se = np.sqrt(S / (S - 1) * ((w - share[:, None] * b) ** 2).sum(axis=1)) / tot
    return float(np.mean(share < REALISED_SHARE - REALISED_Z * se))


def realised_starts(n_starts: int, stride: int) -> int:
    """The fewest starts a reading of every `stride`-th of `n_starts` calendar sessions carries, over every offset
    below the stride (`survey.load_spec`'s rule): floor(n_starts / stride), at least one."""
    n, st = int(n_starts), int(stride)
    if n < 1 or st < 1:
        raise PartsRefused(f"REFUSED: a read size needs sessions and a stride, got {n}, {st}")
    return max(1, n // st)


def realised_calibration(n_starts: int, sizes: Mapping[str, tuple[int, int]]) -> dict[str, Any]:
    """The calibration printed (the module docstring): the declared level and quantile with the quantile's
    recomputation, and for each read size {name: (seed indices, start stride)} on `n_starts` calendar sessions its
    starts and units, the simulated rate at the edge, the effective line and the power, by trades a start."""
    from scipy.stats import norm

    out: dict[str, Any] = {"p0": REALISED_SHARE, "tolerance": REALISED_TOL, "alpha": REALISED_ALPHA,
                           "z": REALISED_Z, "z_recomputed": float(norm.ppf(1.0 - REALISED_ALPHA)),
                           "starts_min": REALISED_STARTS_MIN, "sim_seed": REALISED_SIM_SEED,
                           "sim_reps": REALISED_SIM_REPS, "sizes": {}}
    for name, (seeds, stride) in sizes.items():
        st = realised_starts(n_starts, stride)
        out["sizes"][name] = {
            "starts": st, "units": int(seeds) * st,
            "rate_at_edge": {str(t): realised_simulate(REALISED_SHARE, t, st, seed=REALISED_SIM_SEED,
                                                       reps=REALISED_SIM_REPS) for t in REALISED_POWER_TRADES},
            "effective_line": {str(t): realised_effective_line(t, st) for t in REALISED_POWER_TRADES},
            "power": {str(p): {str(t): realised_power(p, t, st) for t in REALISED_POWER_TRADES}
                      for p in REALISED_POWER_P}}
    return out


# ------------------------------------------------------------------------------------------------ item 2: runner, playbook


def make_runner(*, coin_role: str, side_rules: Mapping[str, Any], source_params: Mapping[str, Mapping[str, Any]],
                evaluator: str = "replay", audit_spec: str | None = None, stops: Any = None) -> Any:
    """The runner part (F-13's survey-spec block, `parts.runner`): `survey_runner.DesignRunner` at its declared
    parameters (the coin role, the playbook side rules, RL3's kind and cutoff; Q-238: the stage-1 screen's evaluator,
    `replay` unless the declaration names `fast` with its audit spec; Q-264 round 6, n-4: `stops`, the space part's
    stop-reference cite, held to every world the runner loads -- `DesignRunner`'s docstring)."""
    from extended import survey_runner as RN

    return RN.DesignRunner(coin_role=coin_role, side_rules=side_rules, source_params=source_params,
                           evaluator=evaluator, audit_spec=audit_spec, stops=stops)


def make_playbook() -> Any:
    """The playbook part (its declared parameters none): `survey_playbook.write`, a design's playbook from its runner
    job, stating the evaluation's stop and size."""
    from extended import survey_playbook as PBW

    return PBW.write


# ------------------------------------------------------------------------------------------------ item 2: reachability


def reachability(space: SS.Space, rspace: SS.Space, n: int, *, seed: int, side_rules: Mapping[str, Any],
                 source_params: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """`n` points of the declared space (Sobol, `search_space.Sampler` at `seed`, on a ledger of its own), each routed
    through `survey_route.route` with no bars: {"points", "refused": [(design id, reason)], "designs"}."""
    proto = SS.Protocol("composite", _REACH_BLOCKS, (0,), 0)
    reread = tuple(range(1, 1 + SS.MIN_REREAD_SEEDS))
    designs = SS.Sampler(space, seed=int(seed), method="sobol").survey(
        int(n), ledger=SS.CellLedger(), protocol=proto, reread_seeds=reread,
        declaration_sha256=SS.protocol_sha256(proto, reread))
    refused = []
    for d in designs:
        try:
            route_point(space, rspace, d, side_rules=side_rules, source_params=source_params)
        except SR.RouteRefused as e:
            refused.append((SS.design_id(d), str(e)))
    return {"points": len(designs), "refused": refused, "designs": designs}


# ------------------------------------------------------------------------------------------------ item 11


def _scoring(values: Mapping[str, Any]) -> tuple[float, dict[str, tuple[float, float]], dict[str, float]]:
    B = float(values["budgets"]["primary"])
    caps = {d["name"]: (float(d["lo"]), float(d["hi"])) for d in values["dimensions"]}
    weights = {k: float(w) for k, w in values["weights"].items()}
    return B, caps, weights


def bound_dimensions(values: Mapping[str, Any]) -> tuple[ST.Dimension, ...]:
    """W42-R2's weighted dimensions as 2.2 (a)'s `Dimension`s: the mean of a per-unit value clipped to the pinned caps
    (source `clip`), a_d = lo_d, r_d = hi_d - lo_d, the composite's caps and weight."""
    _, caps, weights = _scoring(values)
    by = {d.name: d for d in W42.DIMENSIONS}
    out = []
    for name, w in weights.items():
        if name not in by:
            raise PartsRefused(f"REFUSED: the weight {name!r} names no dimension of W42-R1's {sorted(by)}")
        lo, hi = caps[name]
        out.append(ST.Dimension(name, "mean", by[name].horizon, a=lo, r=hi - lo, source="clip", lo=lo, hi=hi,
                                weight=w))
    return tuple(out)


def unit_inputs(values: Mapping[str, Any], arm: Mapping[str, Any]) -> dict[str, np.ndarray]:
    """{dimension: per-unit value} of one arm (start days by seeds): x_d(u) at B*, B-5 per unit (a unit not passed by
    W takes the upper cap on cost), a lower dimension reflected to lo + hi - x, before the dimension's clip."""
    B, caps, weights = _scoring(values)
    v = W42.unit_values(arm, B)
    by = {d.name: d for d in W42.DIMENSIONS}
    out: dict[str, np.ndarray] = {}
    for name in weights:
        d = by[name]
        lo, hi = caps[name]
        x = np.asarray(v[d.key], float)
        if name == "cost":
            x = np.where(np.asarray(v["first_pass_days"], float) <= W42.W, x, hi)
        out[name] = x if d.direction > 0 else lo + hi - x
    return out


def bound_inputs(values: Mapping[str, Any], arm_f: Mapping[str, Any], arm_b: Mapping[str, Any],
                 sessions_left: Sequence[int]) -> tuple[tuple[ST.Dimension, ...], dict, dict, dict[str, list[int]]]:
    """`three_way_stats.mcdiarmid`'s arguments for a finalist's arm against a baseline's, on one set of starts:
    (dims, Xf, Xb, starts), each dimension's rows its E_{h_d} (the starts with at least h_d sessions left)."""
    dims = bound_dimensions(values)
    sl = np.asarray(sessions_left)
    uf, ub = unit_inputs(values, arm_f), unit_inputs(values, arm_b)
    starts = {d.name: [int(i) for i in np.flatnonzero(sl >= d.horizon)] for d in dims}
    Xf = {d.name: uf[d.name][starts[d.name]] for d in dims}
    Xb = {d.name: ub[d.name][starts[d.name]] for d in dims}
    return dims, Xf, Xb, starts


def c_u_formula(values: Mapping[str, Any], sessions_left: Sequence[int], J: int) -> np.ndarray:
    """Section 8 (i)'s c_u for every unit (start by seed): the sum over the weighted dimensions of 1[u in E_{h_d}]
    2 w_d / (J |E_{h_d}|), computed from the weights and horizons alone (never from the bound)."""
    _, _, weights = _scoring(values)
    by = {d.name: d for d in W42.DIMENSIONS}
    sl = np.asarray(sessions_left)
    c = np.zeros(len(sl))
    for name, w in weights.items():
        inside = sl >= by[name].horizon
        if inside.any():
            c += np.where(inside, 2.0 * w / (int(J) * int(inside.sum())), 0.0)
    return np.repeat(c[:, None], int(J), axis=1)


def bound_problems(values: Mapping[str, Any], arm_f: Mapping[str, Any], arm_b: Mapping[str, Any],
                   sessions_left: Sequence[int], alpha: float, dims: Sequence[ST.Dimension] | None = None
                   ) -> list[str]:
    """Item 11's refusing check: the bound's estimate against the `composite_per_seed` difference averaged over the
    J seeds, and its sum of c_u^2 against `c_u_formula`. `dims` overrides the mapped dimensions (a planted defect)."""
    d0, Xf, Xb, starts = bound_inputs(values, arm_f, arm_b, sessions_left)
    dims = tuple(d0 if dims is None else dims)
    bnd = ST.mcdiarmid(dims, Xf, Xb, starts, alpha)
    J = int(np.asarray(next(iter(arm_f.values()))).shape[1])
    want = float(np.mean(np.asarray(W42.composite_per_seed(values, sessions_left, arm_f), float)
                         - np.asarray(W42.composite_per_seed(values, sessions_left, arm_b), float)))
    sum_c2 = float((c_u_formula(values, sessions_left, J) ** 2).sum())
    out = []
    if not abs(bnd.estimate - want) <= BOUND_TOL:
        out.append(f"the bound's estimate {bnd.estimate!r} is not the composite_per_seed difference {want!r}")
    if not abs(float(bnd.detail["sum_c2"]) - sum_c2) <= BOUND_TOL * max(1.0, sum_c2):
        out.append(f"the bound's sum of c_u^2 {bnd.detail['sum_c2']!r} is not section 8's formula {sum_c2!r}")
    return out


# ------------------------------------------------------------------------------------------------ item 7: major news


#: section 4's declared reading of "a scheduled major news event" (`prohibited_strategy_max_size_into_major_news`):
#: every BLS 08:30 ET release day at 08:30 ET, every scheduled FOMC statement at its statement minute (the files
#: `features.load_calendars` reads), and BEA's GDP releases -- whose derived calendar (`BEA_CALENDAR`, from the verified
#: `config/calendar_bea_gdp_releases.csv` by `scripts/bea_gdp_derive.py`) landed with F-16's build (the combined
#: survey, Q-297b fix round 1, the red team's m-5: the lead's ruling to land it in that round, not at the pin), which
#: flipped `BEA_DECLARED` with it (`load_news`); F-13, shelved (E-384 (1)), never landed it
BLS_FILES = ("data/release_days_0830_2009_2025.csv", "data/release_days_0830_2026.csv")
FOMC_FILES = ("config/sources/fomc_statements.csv", "config/sources/fomc_statements_2020_2024q1.csv",
              "config/sources/fomc_statements_2026q3.csv")
BEA_CALENDAR = "config/calendar_bea_gdp.csv"
#: Q-246 (the lead's follow-up): whether BEA's derived calendar is declared -- True since F-16's build (the combined
#: survey's, Q-297b fix round 1) landed the file and flipped this with it. `load_news` (no explicit file) refuses either
#: half alone: declared and absent, or present and undeclared; undeclared and absent, the floor reads BLS and FOMC and
#: its report says so (`news_report`)
BEA_DECLARED = True
#: the calendars the floor reads at each state (`news_check` in `extended/survey.py` refuses a report on others)
NEWS_SOURCES = ("bls", "fomc")
BLS_MINUTE = (8, 30)
NEWS_ZONE = "America/New_York"
#: the taken-trade log's fields the count reads, one row a taken trade (the runner's to report): its entry and exit
#: stamps (UTC epoch seconds), its contracts and its account state's full maximum position, both in micro-equivalents
NEWS_LOG_KEYS = ("entry_ts", "exit_ts", "contracts_me", "max_me")
_SPAN = re.compile(r"(\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2})")
_YEARS = re.compile(r"_((?:19|20)\d{2})(?:_((?:19|20)\d{2}))?\.csv$")
_RELEASE = re.compile(r"(\d{1,2}):(\d{2})\s*([ap])\.m\.\s*E[SD]T", re.IGNORECASE)
_NOT_SCHEDULED = ("unscheduled", "notation", "conference call")      # `features._NOT_SCHEDULED`'s words


class NewsRefused(PartsRefused):
    """The major-news floor: a day its calendars do not cover, a calendar absent, or a violation on the log."""


@dataclass(frozen=True)
class NewsCalendar:
    """The release minutes (UTC epoch seconds, sorted) and each source's covered days (inclusive date spans)."""

    minutes: tuple[int, ...]
    coverage: Mapping[str, tuple[tuple[date, date], ...]]

    def covers(self, d: date) -> bool:
        return all(any(a <= d <= b for a, b in spans) for spans in self.coverage.values())


def _epoch(d: date, hh: int, mm: int) -> int:
    from zoneinfo import ZoneInfo

    return int(datetime(d.year, d.month, d.day, hh, mm, tzinfo=ZoneInfo(NEWS_ZONE)).timestamp())


def _csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    head = [x for x in lines if x.startswith("#")]
    body = [x for x in lines if x and not x.startswith("#")]
    return head, list(csv.DictReader(body))


def bls_minutes(paths: Sequence[Path]) -> tuple[list[int], list[tuple[date, date]]]:
    """Every BLS 08:30 ET release day's 08:30 ET minute, and each file's covered years (from its name)."""
    mins, spans = [], []
    for p in paths:
        m = _YEARS.search(Path(p).name)
        if not m:
            raise NewsRefused(f"REFUSED: {p} does not name the years it covers")
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        spans.append((date(a, 1, 1), date(b, 12, 31)))
        for r in _csv_rows(Path(p))[1]:
            mins.append(_epoch(date.fromisoformat(r["date"]), *BLS_MINUTE))
    return mins, spans


def _cut(spans: Sequence[tuple[date, date]], holes: Sequence[date]) -> list[tuple[date, date]]:
    out = list(spans)
    for h in holes:
        out = [x for lo, hi in out for x in ((lo, min(hi, h - timedelta(days=1))),
                                             (max(lo, h + timedelta(days=1)), hi)) if x[0] <= x[1]]
    return out


def fomc_minutes(paths: Sequence[Path]) -> tuple[list[int], list[tuple[date, date]]]:
    """Every scheduled FOMC statement's minute (its page's printed release line), and each file's covered spans (its
    header's `dated A..B` and `and C..D`). A scheduled statement with no release line is a day not covered."""
    mins, spans, holes = [], [], []
    for p in paths:
        head, rows = _csv_rows(Path(p))
        got = [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in _SPAN.findall(" ".join(head))]
        if not got:
            raise NewsRefused(f"REFUSED: {p}: its header states no span it covers")
        spans += got
        for r in rows:
            if any(w in r["meeting"].lower() for w in _NOT_SCHEDULED):
                continue
            d = date.fromisoformat(r["date"])
            m = _RELEASE.search(r.get("release_line") or "")
            if not m:
                holes.append(d)
                continue
            hh = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
            mins.append(_epoch(d, hh, int(m.group(2))))
    return mins, _cut(spans, holes)


def bea_minutes(path: Path) -> tuple[list[int], list[tuple[date, date]]]:
    """BEA's calendar, once built: columns `date`, `time_et` (HH:MM), its header's `dated A..B` the span it covers."""
    head, rows = _csv_rows(Path(path))
    spans = [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in _SPAN.findall(" ".join(head))]
    if not spans:
        raise NewsRefused(f"REFUSED: {path}: its header states no span it covers")
    mins = []
    for r in rows:
        hh, mm = (int(x) for x in str(r["time_et"]).split(":"))
        mins.append(_epoch(date.fromisoformat(r["date"]), hh, mm))
    return mins, spans


def news_sources(declared: bool | None = None) -> tuple[str, ...]:
    """The calendars the floor reads: BLS and FOMC, and BEA once declared (`BEA_DECLARED`)."""
    return NEWS_SOURCES + (("bea",) if (BEA_DECLARED if declared is None else bool(declared)) else ())


def load_news(root: Path | None = None, bea: Path | None = None) -> NewsCalendar:
    """Section 4's calendar of major-news minutes from the vendored files and BEA's GDP calendar (item 7: built from
    BEA's published schedules, verified under its own row, never invented). **BEA's state** (Q-246, the lead's
    follow-up): with no explicit `bea` file, `BEA_DECLARED` governs the repository's `BEA_CALENDAR` -- declared and
    absent refuses (a declared calendar is never silently skipped), present and undeclared refuses (a calendar lands
    only with its declaration), undeclared and absent reads BLS and FOMC alone (the floor before F-16's build, its
    report naming the calendars read); an explicit `bea` file is read as declared (the tests' stand-ins)."""
    from extended import ROOT, VENDOR_STAGE2

    base = Path(root) if root is not None else VENDOR_STAGE2
    if bea is not None:
        bea_p: Path | None = Path(bea)
        if not bea_p.is_file():
            raise NewsRefused(f"REFUSED (item 7): the BEA GDP release calendar given ({bea_p}) does not exist")
    else:
        p = ROOT / BEA_CALENDAR
        if BEA_DECLARED and not p.is_file():
            raise NewsRefused(f"REFUSED (item 7): BEA's calendar is declared (BEA_DECLARED) but {BEA_CALENDAR} does not "
                              "exist: a declared calendar is never skipped")
        if p.is_file() and not BEA_DECLARED:
            raise NewsRefused(f"REFUSED (item 7): {BEA_CALENDAR} exists but is not declared (BEA_DECLARED is False): it "
                              "lands only with its declaration (BEA_DECLARED)")
        bea_p = p if BEA_DECLARED else None
    b_m, b_s = bls_minutes([base / x for x in BLS_FILES])
    f_m, f_s = fomc_minutes([base / x for x in FOMC_FILES])
    mins, cov = set(b_m) | set(f_m), {"bls": tuple(b_s), "fomc": tuple(f_s)}
    if bea_p is not None:
        g_m, g_s = bea_minutes(bea_p)
        mins |= set(g_m)
        cov["bea"] = tuple(g_s)
    return NewsCalendar(tuple(sorted(mins)), cov)


def _ny_date(ts: int) -> date:
    from zoneinfo import ZoneInfo

    return datetime.fromtimestamp(int(ts), tz=ZoneInfo(NEWS_ZONE)).date()


def news_violations(log: Sequence[Mapping[str, Any]], cal: NewsCalendar) -> list[dict[str, Any]]:
    """The taken trades open across a declared release minute (entry <= minute < exit) at the full maximum position
    size of their account's state (contracts at or above the maximum); refused (`NewsRefused`) when a trade's entry or
    exit day is one the calendars do not cover, or a row lacks a field."""
    mins = np.asarray(cal.minutes, dtype=np.int64)
    out = []
    for k, r in enumerate(log):
        if any(f not in r for f in NEWS_LOG_KEYS):
            raise NewsRefused(f"REFUSED: taken trade {k} lacks the fields {NEWS_LOG_KEYS}")
        a, b = int(r["entry_ts"]), int(r["exit_ts"])
        if b < a:
            raise NewsRefused(f"REFUSED: taken trade {k} exits before it enters")
        for d in sorted({_ny_date(a), _ny_date(b)}):
            if not cal.covers(d):
                raise NewsRefused(f"REFUSED: taken trade {k} is open on {d}, a day the major-news calendars do not "
                                  "cover")
        lo, hi = int(np.searchsorted(mins, a, "left")), int(np.searchsorted(mins, b, "left"))
        if hi > lo and float(r["contracts_me"]) >= float(r["max_me"]):
            out.append({"trade": k, "minutes": [int(x) for x in mins[lo:hi]], "contracts_me": float(r["contracts_me"]),
                        "max_me": float(r["max_me"])})
    return out


def news_report(cal: NewsCalendar) -> dict[str, Any]:
    """An empty report of the floor on one reading (`survey_reading.design_arm` fills it start by start, `news_add`):
    the calendars read, the trades checked, the violations counted and the first few kept."""
    return {"calendars": sorted(cal.coverage), "checked": 0, "violations": 0, "first": []}


#: the violations a report keeps in full (the count is every one)
NEWS_KEEP = 3


def news_add(report: dict[str, Any], log: Sequence[Mapping[str, Any]], cal: NewsCalendar, where: str) -> None:
    """Add one path's taken-trade log to the report: `news_violations` on it (refusing an uncovered day or a missing
    field), its trades counted, its violations counted and the first `NEWS_KEEP` kept with `where` and the row's
    reference."""
    bad = news_violations(log, cal)
    report["checked"] += len(log)
    report["violations"] += len(bad)
    for b in bad:
        if len(report["first"]) < NEWS_KEEP:
            report["first"].append({"path": where, "ref": log[b["trade"]].get("ref"), **b})


def check_news_floor(log: Sequence[Mapping[str, Any]], cal: NewsCalendar) -> int:
    """The refusing count (section 4's conduct row): zero violations, else `NewsRefused`. Returns the trades checked."""
    bad = news_violations(log, cal)
    if bad:
        raise NewsRefused(f"REFUSED (conduct tier 1): {len(bad)} taken trade(s) at the full maximum position size open "
                          f"across a major-news minute, first {bad[0]}")
    return len(log)


#: the declared reachability check's size and its draw (section 6; the survey build's tests' role, `survey_seeds`)
REACH_POINTS = 4096
REACH_ROLE = "survey_topstep_tests"


def declared_reachability(space: SS.Space, rspace: SS.Space, *, side_rules: Mapping[str, Any],
                          source_params: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The check as declared: `REACH_POINTS` Sobol points at the tests' role's seed (`survey_seeds.issue`)."""
    from extended import survey_seeds as SVS

    return reachability(space, rspace, REACH_POINTS, seed=int(SVS.issue(REACH_ROLE)), side_rules=side_rules,
                        source_params=source_params)

"""Q-297b part 2 (E-414 (2)): **the combined survey's driver** -- its run spec, read from the declaration's one
```survey-spec block, and section 6's procedure as written, step by step, over a reader of the readings.

    from extended import combined_survey as CV
    spec = CV.load_spec(declaration_bytes)              # the block, checked against the family's declared modules
    out = CV.run_procedure(reader, spec, go_row=row, pre_gate=pre)   # the grid, the gates' order, the promotion ...

**The spec** (`load_spec`): exactly the keys of `SPEC_KEYS`; every value equal to the declared one in this
repository's modules -- the grid (`combined_space`: S3, the archetypes with `table` read from the registered plan, A14,
the A15/A17 settings, the control cell), the sizes (`combined_seeds`: the screen's, the deciding size's and the
re-read's indices and strides, the plateau's first 16), the seeds by role name (`combined_seeds.ledger_label`, never a
literal), the one real block (`combined_reading.REAL_BLOCK`), the comparison sets, F1 and F2, the probes' order, **the
gate's pair cap** (`PAIR_CAP`, section 5's pair rule: "capped at 5 % of each resting component's fills",
`PAIR_CAP_PHRASE`, held to the prose by the test; `survey_parts.make_gate(pair_cap=)` reads it); anything else
refused. The build-bound values (hashes, rows, parts) are never in the block.

**The procedure** (section 6, in order; `run_procedure`): refused without a go row and on any start from 2024-01-02; (1)
**the screen**: every grid cell (48, in the declared order) and every baseline at the screen size; a cell refused by a
gate counted, never replaced; (2) **the named control's reproduction check** (`control_reproduces`: its job differs from
P-14's only in section 1's three named keys -- then it is never promoted); (3) **the baselines' deciding-size reading**,
equal to the pre-gate reading byte for byte (`readings_equal`, refused otherwise: section 6's recompute), and **E-015's
check before any promoted cell is read** (`best_baseline_check`: the best of the registered four by composite inside
every limit at its point estimate, else exit (B), no promoted cell read; P-14e's and P-16e's limits printed beside); (4)
**the promotion** (`promote`: the 8 best screen composites among the cells passing the floors at the screen --
`not_paid_within_B`, the do-nothing floor, and the no-harm floor unless F1 is in force -- ties by cell id, the
reproducing control excluded; none closes by `every-design-failed-a-gate`); (5) **the deciding size** and **the
candidates** (`candidates`: the floors, no-harm included, then the top 2, ties by id); (6) **the re-read and the keep
rule** (`keep`: the re-read composite above each baseline of the cell's comparison set at the point estimate -- the four
for A14 `off`, the six for `elected` -- the one-sided check at `wave42.RESOLVE_Z` beside; every limit inside; the floors
again; **the plateau** (`plateau`: S3 one level up and down, paired on the plateau's 16 indices, z = (d - delta*) / se
at most `plateau.critical_value(0.05, 2, 16)`, at least one neighbour read, refused as unreadable when every S3
neighbour is refused or inert); the categorical neighbours and **the equal-winning-day pairing**
(`equal_winning_day_pair`) beside, from the screen's readings); (7) **the probes** on each finalist (`adopt_probe`:
`rl3` first, then L = 3 against 5, then L = 2 against the adopted one; under F2 on the deciding size's indices; adopted
on the paired difference above delta* with its one-sided check above zero at `RESOLVE_Z`, every limit inside, the
floors, each baseline of the set beaten); at most 2 finalists; then **the flatten-at-window stress** on each finalist
(item 12, section 6 (b): `reader.flatten_stress`, read once at the deciding size, **beside only** -- recorded on the
finalist, never a refusal, a rank or a keep). **Fix round 1** (the red team's m-1, m-3, m-6, m-8): a refused probe is
not adopted, a refused re-read not kept and a refused plateau candidate not accepted -- each recorded with its reason,
never paired; a reading states its size, seed indices and starts (`Reading.size`, `seeds`, `starts`) and `paired`
refuses two that differ (the plateau against the re-read alone across sizes, `CROSS_PAIRED`); the `rl3` probe's fill
is stated beside it (`RL3_FILL_BESIDE`); `spec_problems` holds every key of `grid.fixed` (`combined_base.check_fixed`).
**Q-299:** before each step the procedure tells the reader what it reads next (`_ahead`): a reader that computes ahead
in workers (`combined_engine.CachedReader`) starts on it; any other ignores it; every read is still the procedure's
own call, in its order. Nothing here reads a bar or an outcome file: a reader hands it readings, and the tests' reader
is synthetic.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import combined_reading as CR
from extended import combined_seeds as CSS
from extended import combined_space as CSP

TASK = "Q-297b"
SPEC_FENCE = re.compile(rb"^```survey-spec[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
SPEC_KEYS = ("prereg_id", "survey", "grid", "screen", "rounds", "protocol", "objective", "gate", "baselines",
             "finalists", "no_harm", "plateau", "fallback", "probes")
#: section 5's pair rule (F-13 section 5's, unchanged): the touched pairs' share, a gate key, capped per resting
#: component's fills; the phrase the test holds the spec's value to
PAIR_CAP = 0.05
PAIR_CAP_PHRASE = "capped at 5 % of each resting component's fills"
REGISTERED = ("naive_coin", "p14", "p15", "p16")
MATCHED = ("p14e", "p16e")
BASELINES = REGISTERED + MATCHED
COMPARISON_SETS = {"off": REGISTERED, "elected": BASELINES}
#: section 1's three named keys a cell's job may differ from P-14's in and still reproduce it (the control's check)
CONTROL_KEYS = frozenset({"cap", "calendar", "M3"})
PROMOTE, CANDIDATES, MAX_FINALISTS = 8, 2, 2
PROBE_ORDER = ("rl3", "L3", "L2")
HELD_OUT_FROM = "2024-01-02"
NOT_PAID, DO_NOTHING, NO_HARM = "not_paid_within_B", "do_nothing", "no_harm"
EXIT_B = "exit (B): the best registered baseline sits outside a limit (E-015)"
EVERY_FAILED = "every-design-failed-a-gate"


class CombinedRefused(RuntimeError):
    """A refusal of the combined driver: a spec off the declaration, a held-out start, no go row, a defect."""


# ------------------------------------------------------------------------------------------------ the spec


@dataclass(frozen=True)
class CombinedSpec:
    raw: Mapping[str, Any]
    cells: tuple[CSP.Cell, ...]
    control: CSP.Cell
    sizes: Mapping[str, tuple[tuple[int, ...], int]]       # size: (seed indices, start stride)
    plateau_seeds: tuple[int, ...]
    ledger_seeds: Mapping[str, int]
    comparison_sets: Mapping[str, tuple[str, ...]]
    f1: bool
    f2: bool
    probes: tuple[str, ...]
    latencies: tuple[int, ...]
    blocks: tuple[tuple[str, str], ...]
    pair_cap: float = PAIR_CAP


def _block(raw: bytes | str) -> dict[str, Any]:
    b = raw.encode("utf-8") if isinstance(raw, str) else raw
    found = SPEC_FENCE.findall(b.replace(b"\r\n", b"\n"))
    if len(found) != 1:
        raise CombinedRefused(f"REFUSED: the declaration carries exactly one ```survey-spec block, found {len(found)}")
    try:
        out = json.loads(found[0].decode("utf-8"))
    except ValueError as e:
        raise CombinedRefused(f"REFUSED: the survey-spec block is not JSON: {e}") from e
    if not isinstance(out, dict):
        raise CombinedRefused("REFUSED: the survey-spec block is a JSON object")
    return out


def spec_problems(s: Mapping[str, Any]) -> list[str]:
    """Every value of the block against the family's declared modules (the module docstring); empty when all hold."""
    bad: list[str] = []
    if tuple(s) != SPEC_KEYS:
        return [f"the keys are exactly {SPEC_KEYS} in order, got {tuple(s)}"]
    g = s["grid"]
    arch = CSP.archetypes()
    want_grid = {"order": ["S3", "S2", "A14", "A15_A17"], "S3": [float(x) for x in CSP.S3_LEVELS],
                 "S2": [[k, [float(x) for x in arch[k]]] for k in CSP.ARCHETYPE_ORDER], "A14": list(CSP.A14_LEVELS),
                 "A15_A17": [[n, a, b] for n, (a, b) in sorted(CSP.SETTINGS.items())]}
    got_grid = {"order": g.get("order"), "S3": [float(x) for x in g.get("S3", [])],
                "S2": [[k, [float(x) for x in v]] for k, v in g.get("S2", [])], "A14": g.get("A14"),
                "A15_A17": g.get("A15_A17")}
    for k, v in want_grid.items():
        if got_grid[k] != v:
            bad.append(f"grid.{k} {got_grid[k]!r}, declared {v!r}")
    from extended import combined_base as CBS

    bad += [f"grid.fixed: {x}" for x in CBS.check_fixed(g.get("fixed", {}))]      # m-8: every key, section 3's value
    c = g.get("control", {})
    ctl = CSP.Cell(float(c.get("S3", 0)), c.get("S2"), c.get("A14"), c.get("A15_A17"))
    if ctl != CSP.Cell(2000.0, "table", "off", 1):
        bad.append(f"the control {ctl}")
    sv = s["survey"]
    if sv != {"n": CSP.N_CELLS, "method": "grid", "seed": "combined_grid", "max_proposals": CSP.N_CELLS}:
        bad.append(f"survey {sv!r}")
    sc = s["screen"]
    if (sc.get("seeds"), sc.get("start_stride"), sc.get("start_offset"), sc.get("roles"), sc.get("promote")) != \
            (list(CSS.index_range("screen")), CSS.START_STRIDE["screen"], 0, ["survey"], PROMOTE):
        bad.append(f"screen {sc!r}")
    if s["rounds"] != {"count": 0, "seed": "combined_surrogate"}:
        bad.append(f"rounds {s['rounds']!r}")
    pr = s["protocol"]
    if (pr.get("measure"), pr.get("blocks"), pr.get("seeds"), pr.get("horizon"), pr.get("start_stride"),
            pr.get("start_offset")) != ("composite", [list(CR.REAL_BLOCK)], list(CSS.index_range("deciding")), 0,
                                        CSS.START_STRIDE["deciding"], 0):
        bad.append(f"protocol {pr!r}")
    if s["objective"] != {"rule_id": "W42-R2"}:
        bad.append(f"objective {s['objective']!r}")
    gt = s["gate"]
    if not isinstance(gt, dict) or set(gt) != {"pair_cap"} or isinstance(gt.get("pair_cap"), bool) or \
            not isinstance(gt.get("pair_cap"), (int, float)) or float(gt["pair_cap"]) != PAIR_CAP:
        bad.append(f"gate {gt!r}, declared {{'pair_cap': {PAIR_CAP}}}")
    bl = s["baselines"]
    if bl.get("names") != list(BASELINES) or {k: tuple(v) for k, v in bl.get("comparison_sets", {}).items()} != \
            COMPARISON_SETS:
        bad.append(f"baselines {bl!r}")
    fi = s["finalists"]
    if (fi.get("candidates"), fi.get("reread_seeds"), fi.get("z")) != (CANDIDATES, list(CSS.index_range("reread")),
                                                                      "wave42.RESOLVE_Z"):
        bad.append(f"finalists {fi!r}")
    if s["no_harm"] != {"margin": "delta_star"}:
        bad.append(f"no_harm {s['no_harm']!r}")
    pl = s["plateau"]
    rule = pl.get("rule", {})
    if (rule.get("steps"), rule.get("radius"), rule.get("tolerance_se"), rule.get("margin"), rule.get("side"),
            rule.get("min_neighbours"), rule.get("min_per_lever"), rule.get("categoricals")) != \
            ("S3", 1, "plateau.critical_value(0.05, 2, 16)", "delta_star", "worse", 1, 1, "beside") or \
            pl.get("seed") != "combined_plateau" or pl.get("seeds") != list(CSS.plateau_range()):
        bad.append(f"plateau {pl!r}")
    if s["fallback"] != {"F1": True, "F2": True}:
        bad.append(f"fallback {s['fallback']!r}")
    if s["probes"] != {"order": list(PROBE_ORDER), "latencies": [3, 2]}:
        bad.append(f"probes {s['probes']!r}")
    if s["prereg_id"] != "F-XX" and not re.fullmatch(r"F-\d+", str(s["prereg_id"])):
        bad.append(f"prereg_id {s['prereg_id']!r}")
    return bad


def load_spec(raw: bytes | str) -> CombinedSpec:
    s = _block(raw)
    bad = spec_problems(s)
    if bad:
        raise CombinedRefused(f"REFUSED: the run spec is off the declaration: {bad}")
    sizes = {k: (CSS.index_range(k), int(CSS.START_STRIDE[k])) for k in ("screen", "deciding", "reread")}
    return CombinedSpec(raw=s, cells=tuple(CSP.cells()), control=CSP.Cell(2000.0, "table", "off", 1), sizes=sizes,
                        plateau_seeds=CSS.plateau_range(),
                        ledger_seeds={r: CSS.ledger_label(r) for r in CSS.LEDGER_LABELS},
                        comparison_sets=dict(COMPARISON_SETS), f1=True, f2=True, probes=PROBE_ORDER, latencies=(3, 2),
                        blocks=(CR.REAL_BLOCK,), pair_cap=float(s["gate"]["pair_cap"]))


# ------------------------------------------------------------------------------------------------ the readings


@dataclass
class Reading:
    """One arm's reading at one size: its composite per seed (higher better, paired by seed index with every other
    reading of the size), each limit's point estimate with its bound and direction, the floors' verdicts and a gate's
    refusal (None when it passes)."""

    id: str
    composite: np.ndarray
    limits: Mapping[str, tuple[float, float, str]] = field(default_factory=dict)
    floors: Mapping[str, bool] = field(default_factory=dict)
    refused: str | None = None
    #: the red team's m-3: what the reading was read on -- its size, its seed indices and its start dates (None: not
    #: stated, a synthetic reader's); `paired` refuses two readings whose stated ones differ
    size: str | None = None
    seeds: tuple[int, ...] | None = None
    starts: tuple[str, ...] | None = None

    @property
    def value(self) -> float:
        return float(np.mean(self.composite))


def _inside(v: float, b: float, d: str) -> bool:
    return v <= b if d == "<=" else v >= b


def limits_inside(r: Reading) -> tuple[bool, dict[str, bool]]:
    each = {k: _inside(*v) for k, v in r.limits.items()}
    return all(each.values()) and bool(each), each


def passes_floors(r: Reading, *, no_harm: bool) -> tuple[bool, str]:
    """The floors in their order (the no-harm floor when read, the `not_paid_within_B` limit, the do-nothing floor):
    (passes, the first failed)."""
    order = ((NO_HARM,) if no_harm else ()) + (NOT_PAID, DO_NOTHING)
    for name in order:
        if name == NOT_PAID:
            lim = r.limits.get(NOT_PAID)
            if lim is None or not _inside(*lim):
                return False, NOT_PAID
        elif not r.floors.get(name, False):
            return False, name
    return True, ""


#: the red team's m-6 (E-415 (2) accepts the fill as stated): stated beside the `rl3` probe's reading, never deciding
RL3_FILL_BESIDE = ("an rl3 ticket whose 09:00 CT live falls inside a news window starts working at the window's end "
                   "and fills at the open when the open is already beyond its level, never void "
                   "(triggers.post_window_fill); on a day with no window at 09:00 the same ticket is void when the "
                   "price at live is already through (walker.fill_order): whether a marketable ticket fills depends "
                   "on the day's calendar, a supply difference only under zero edge")
#: the one declared pairing across sizes (section 6): the plateau's indices are the re-read's first 16 on its starts
CROSS_PAIRED = frozenset({"plateau", "reread"})


def provenance_problem(a: Reading, b: Reading) -> str | None:
    """The red team's m-3: two readings' stated sizes, seed indices and starts against each other -- the same size
    (or the plateau against the re-read, `CROSS_PAIRED`), the same seed indices in order, the same starts; a reading
    stating them against one that does not refuses. None when they pair."""
    sa = (a.size, a.seeds, a.starts)
    sb = (b.size, b.seeds, b.starts)
    if sa == (None, None, None) and sb == (None, None, None):
        return None
    if None in sa or None in sb:
        return f"{a.id} states {sa[0]!r} and {b.id} {sb[0]!r}: one reading's provenance is missing"
    if a.size != b.size and {a.size, b.size} != CROSS_PAIRED:
        return f"{a.id} is read at {a.size!r} and {b.id} at {b.size!r}"
    if tuple(a.seeds) != tuple(b.seeds):
        return f"{a.id} and {b.id} are read on other seed indices ({tuple(a.seeds)[:3]}..., {tuple(b.seeds)[:3]}...)"
    if tuple(a.starts) != tuple(b.starts):
        return f"{a.id} and {b.id} are read on other starts"
    return None


def paired(a: Reading, b: Reading) -> tuple[float, float]:
    """(mean of a - b, its standard error) over the paired seeds; refused when they are not paired: their stated
    sizes, seed indices and starts (`provenance_problem`, m-3), and their shapes."""
    why = provenance_problem(a, b)
    if why is not None:
        raise CombinedRefused(f"REFUSED (m-3): {a.id} and {b.id} are not paired: {why}")
    x, y = np.asarray(a.composite, float), np.asarray(b.composite, float)
    if x.shape != y.shape or x.size < 2:
        raise CombinedRefused(f"REFUSED: {a.id} and {b.id} are not paired on the same seeds ({x.shape}, {y.shape})")
    d = x - y
    return float(d.mean()), float(d.std(ddof=1) / math.sqrt(d.size))


def cell_id(cell: CSP.Cell) -> str:
    return cell.name


def comparison_set(cell: CSP.Cell) -> tuple[str, ...]:
    return COMPARISON_SETS[CSP.check_cell(cell).a14]


def control_reproduces(diff_keys: Sequence[str]) -> bool:
    """The control's check: its job differs from P-14's registered job only in section 1's three named keys."""
    return set(diff_keys) <= CONTROL_KEYS


def best_baseline_check(base: Mapping[str, Reading]) -> tuple[bool, str, dict[str, Any]]:
    """E-015 before the promotion: the best of the registered four by its deciding-size composite (ties by name) must
    sit inside every limit at its point estimate; P-14e's and P-16e's limits beside."""
    missing = [b for b in BASELINES if b not in base]
    if missing:
        raise CombinedRefused(f"REFUSED: the baselines' deciding reading lacks {missing}")
    best = sorted(REGISTERED, key=lambda b: (-base[b].value, b))[0]
    ok, each = limits_inside(base[best])
    beside = {b: limits_inside(base[b])[1] for b in MATCHED}
    return ok, best, {"best": best, "limits": each, "matched_beside": beside}


def promote(screen: Mapping[CSP.Cell, Reading], *, control: CSP.Cell, control_reproduced: bool, f1: bool
            ) -> tuple[list[CSP.Cell], list[dict[str, Any]]]:
    """The 8 best screen composites among the cells passing the floors at the screen (the no-harm floor unless F1),
    ties by cell id, the reproducing control excluded; (promoted, floored)."""
    floored, passing = [], []
    for c, r in screen.items():
        if r.refused is not None:
            continue
        if control_reproduced and c == control:
            floored.append({"id": cell_id(c), "reason": "the control reproduces P-14 (never promoted)"})
            continue
        ok, first = passes_floors(r, no_harm=not f1)
        if ok:
            passing.append(c)
        else:
            floored.append({"id": cell_id(c), "reason": f"at the screen, fails {first}"})
    if not passing:
        raise CombinedRefused(f"REFUSED ({EVERY_FAILED}): no screened cell passes the floors; nothing is promoted")
    passing.sort(key=lambda c: (-screen[c].value, cell_id(c)))
    return passing[:PROMOTE], floored


def candidates(deciding: Mapping[CSP.Cell, Reading]) -> tuple[list[CSP.Cell], list[dict[str, Any]]]:
    """The floors (the no-harm floor included) on each promoted cell's deciding reading, then the top 2, ties by id."""
    floored, ok = [], []
    for c, r in deciding.items():
        if r.refused is not None:
            floored.append({"id": cell_id(c), "reason": f"refused at the deciding size: {r.refused}"})
            continue
        good, first = passes_floors(r, no_harm=True)
        (ok.append(c) if good else floored.append({"id": cell_id(c), "reason": f"fails {first}"}))
    if not ok and all(r.refused is not None for r in deciding.values()):
        raise CombinedRefused(f"REFUSED ({EVERY_FAILED}): every promoted cell is refused at the deciding size")
    ok.sort(key=lambda c: (-deciding[c].value, cell_id(c)))
    return ok[:CANDIDATES], floored


def beats(cand: Reading, base: Mapping[str, Reading], names: Sequence[str], z_check: float
          ) -> tuple[bool, dict[str, Any]]:
    """The keep rule at the point estimate: the candidate's composite above each named baseline's (paired), the
    one-sided check beside, never deciding."""
    out, ok = {}, True
    for b in names:
        d, se = paired(cand, base[b])
        z = d / se if se > 0 else (math.inf if d > 0 else -math.inf if d < 0 else 0.0)
        out[b] = {"gap": d, "se": se, "z": z, "resolved_beside": bool(z > z_check), "beaten": bool(d > 0)}
        ok = ok and d > 0
    return ok, out


def s3_neighbours(cell: CSP.Cell) -> list[CSP.Cell]:
    """The plateau's tested neighbours: the same cell one S3 level up and one down (an edge level has one)."""
    i = CSP.S3_LEVELS.index(float(cell.s3))
    return [CSP.Cell(CSP.S3_LEVELS[j], cell.archetype, cell.a14, cell.setting) for j in (i - 1, i + 1)
            if 0 <= j < len(CSP.S3_LEVELS)]


def categorical_neighbours(cell: CSP.Cell) -> list[CSP.Cell]:
    """The beside neighbours: the cell with one categorical lever moved (the archetype, A14, the setting)."""
    out = [CSP.Cell(cell.s3, a, cell.a14, cell.setting) for a in CSP.ARCHETYPE_ORDER if a != cell.archetype]
    out += [CSP.Cell(cell.s3, cell.archetype, a, cell.setting) for a in CSP.A14_LEVELS if a != cell.a14]
    out += [CSP.Cell(cell.s3, cell.archetype, cell.a14, s) for s in sorted(CSP.SETTINGS) if s != cell.setting]
    return out


def equal_winning_day_pair(cell: CSP.Cell, arch: Mapping[str, tuple[float, float, float]] | None = None
                           ) -> CSP.Cell | None:
    """The cell with the candidate's A14, setting and funded w's whose S3 x w_eval equals the candidate's; None
    where no such cell exists."""
    arch = CSP.archetypes() if arch is None else arch
    ev, op, af = arch[cell.archetype]
    want = float(cell.s3) * float(ev)
    for c in CSP.cells():
        e2, o2, a2 = arch[c.archetype]
        if c != cell and (c.a14, c.setting) == (cell.a14, cell.setting) and (o2, a2) == (op, af) \
                and math.isclose(float(c.s3) * float(e2), want):
            return c
    return None


def plateau(cand: Reading, neighbours: Mapping[CSP.Cell, Reading], *, delta_star: float, crit: float
            ) -> tuple[bool, str, dict[str, Any]]:
    """S3's plateau on the plateau's indices: each neighbour's z = (d - delta*) / se, d the candidate's re-read less
    the neighbour's (a worse neighbour counts against), holding at most `crit`; refused neighbours and inert ones
    (a paired se of zero with no difference) count for nothing; accepted when at least one is read and every read
    one holds, refused as unreadable when none is."""
    info, read = {}, 0
    if cand.refused is not None:                         # the red team's m-1: the candidate's own reading refused
        return False, f"the candidate's plateau reading is refused ({cand.refused})", {"candidate": cand.refused}
    for c, r in neighbours.items():
        if r.refused is not None:
            info[cell_id(c)] = {"refused": r.refused}
            return False, f"the neighbour {cell_id(c)} is refused ({r.refused})", info
        d, se = paired(cand, r)
        if se == 0 and d == 0:
            info[cell_id(c)] = {"inert": True}
            continue
        z = (d - delta_star) / se if se > 0 else (math.inf if d > delta_star else -math.inf)
        info[cell_id(c)] = {"d": d, "se": se, "z": z, "holds": bool(z <= crit)}
        read += 1
        if not z <= crit:
            return False, f"the neighbour {cell_id(c)} does not hold (z {z:.3f} > {crit:.3f})", info
    if read < 1:
        return False, "unreadable", info
    return True, "", info


def adopt_probe(ref: Reading, probe: Reading, base: Mapping[str, Reading], names: Sequence[str], *,
                delta_star: float, z_check: float) -> tuple[bool, dict[str, Any]]:
    """The probe adoption rule (i)-(iv): the paired composite difference above delta* with its one-sided check above
    zero at `z_check`; every limit inside; the floors; each baseline of the set beaten at the point estimate. A refused
    probe (condition (v): a gate's refusal, an engine-shaped reading with no composite) is not adopted, its reason
    recorded, never paired (the red team's m-1)."""
    if probe.refused is not None:
        return False, {"adopted": False, "refused": str(probe.refused)}
    d, se = paired(probe, ref)
    z = (d - 0.0) / se if se > 0 else (math.inf if d > 0 else -math.inf)
    lim_ok, _ = limits_inside(probe)
    fl_ok, first = passes_floors(probe, no_harm=True)
    b_ok, gaps = beats(probe, base, names, z_check)
    ok = bool(d > delta_star and z > z_check and lim_ok and fl_ok and b_ok and probe.refused is None)
    return ok, {"d": d, "se": se, "z": z, "limits": lim_ok, "floors": fl_ok or first, "beats": b_ok, "gaps": gaps}


# ------------------------------------------------------------------------------------------------ the run


def check_go(go_row: Any) -> str:
    if not (isinstance(go_row, str) and re.fullmatch(r"E-\d+", go_row)):
        raise CombinedRefused(f"REFUSED: the survey runs only under its go row E-NNN, got {go_row!r}")
    return go_row


def check_starts(starts: Sequence[str]) -> None:
    late = [s for s in starts if str(s) >= HELD_OUT_FROM]
    if late:
        raise CombinedRefused(f"REFUSED: a start from {HELD_OUT_FROM} on ({late[:3]}): the held-out years are sealed")
    early = [s for s in starts if str(s) < CR.REAL_BLOCK[0]]
    if early:
        raise CombinedRefused(f"REFUSED: a start before {CR.REAL_BLOCK[0]} ({early[:3]})")


class Reader:
    """What the procedure reads, one call an arm and a size (the tests' reader is synthetic):
    `starts(size)` the start dates; `cell(cell, size)` and `baselines(size)` readings; `plateau(cell)` the candidate's
    and a neighbour's readings on the plateau's indices; `probe(cell, kind, size)`; `control_diff()` the control's job
    diff keys against P-14's; `delta_star()`, `z_check()`."""

    def starts(self, size: str) -> Sequence[str]: ...  # pragma: no cover
    def cell(self, cell: CSP.Cell, size: str) -> Reading: ...  # pragma: no cover
    def baselines(self, size: str) -> Mapping[str, Reading]: ...  # pragma: no cover
    def plateau(self, cell: CSP.Cell) -> Reading: ...  # pragma: no cover
    def probe(self, cell: CSP.Cell, kind: str, size: str, base_kind: str | None) -> Reading: ...  # pragma: no cover
    def control_diff(self) -> Sequence[str]: ...  # pragma: no cover
    def delta_star(self) -> float: ...  # pragma: no cover
    def z_check(self) -> float: ...  # pragma: no cover


@dataclass
class Outcome:
    finalists: list[dict[str, Any]]
    exit: str | None
    log: list[tuple[str, Any]]
    counts: dict[str, int]
    beside: dict[str, Any]


def readings_equal(a: Mapping[str, Reading], b: Mapping[str, Reading]) -> dict[str, Any]:
    """Section 6's recompute: two baseline readings equal -- the same baselines, each composite byte for byte and each
    limit's (value, bound, direction) the same."""
    each = {}
    first = None
    for name in sorted(set(a) | set(b)):
        x, y = a.get(name), b.get(name)
        ok = x is not None and y is not None
        if ok:
            cx, cy = np.asarray(x.composite), np.asarray(y.composite)
            ok = cx.shape == cy.shape and cx.dtype == cy.dtype and cx.tobytes() == cy.tobytes() \
                and dict(x.limits) == dict(y.limits)
        each[name] = ok
        if not ok and first is None:
            first = name
    return {"equal": bool(each) and all(each.values()), "baselines": each, "first_difference": first}


def _ahead(reader: Any, batches: Sequence[Sequence[tuple[str, tuple]]]) -> None:
    """Q-299: the reader told what the procedure reads next, when it computes ahead (`combined_engine.CachedReader.
    prefetch`, in workers): batches of (call, arguments), each batch one worker's in order. **Changes no reading**:
    every read is still the procedure's own call, in its order (a value never asked for is dropped); a reader without
    `prefetch` (a synthetic one, the serial run's) ignores it."""
    fn = getattr(reader, "prefetch", None)
    if callable(fn):
        fn([list(b) for b in batches])


def run_procedure(reader: Any, spec: CombinedSpec, *, go_row: str, pre_gate: Mapping[str, Reading],
                  crit: float | None = None) -> Outcome:
    """Section 6's procedure (the module docstring); every read through `reader`, logged in order. `pre_gate` the
    pre-gate baseline reading's readings (section 9, `combined_pregate`), which the survey's own deciding-size
    baseline reading must equal."""
    check_go(go_row)
    if not pre_gate:
        raise CombinedRefused("REFUSED (section 9): the survey runs only on a pre-gate baseline reading")
    log: list[tuple[str, Any]] = []
    counts = {"cells": 0, "refused": 0, "promoted": 0, "candidates": 0, "finalists": 0}
    beside: dict[str, Any] = {}
    for size in ("screen", "deciding", "reread"):
        check_starts(reader.starts(size))
    if crit is None:
        from extended import plateau as PL

        crit = float(PL.critical_value(0.05, 2, len(spec.plateau_seeds)))
    ds, zc = float(reader.delta_star()), float(reader.z_check())
    # (1) the screen
    _ahead(reader, [[("baselines", ("screen",)), ("baselines", ("deciding",))]] +
           [[("cell", (c, "screen"))] for c in spec.cells])
    screen: dict[CSP.Cell, Reading] = {}
    for c in spec.cells:
        r = reader.cell(c, "screen")
        screen[c] = r
        counts["cells"] += 1
        counts["refused"] += int(r.refused is not None)
        log.append(("screen", cell_id(c)))
    base_screen = reader.baselines("screen")
    log.append(("baselines", "screen"))
    # (2) the control's reproduction check
    diff = list(reader.control_diff())
    reproduced = control_reproduces(diff)
    beside["control"] = {"diff": diff, "reproduces": reproduced,
                         "paired_with_p14": paired(screen[spec.control], base_screen["p14"])
                         if screen[spec.control].refused is None else None}
    # (3) the baselines' deciding reading and E-015's check
    base_dec = reader.baselines("deciding")
    log.append(("baselines", "deciding"))
    eq = readings_equal(pre_gate, base_dec)
    beside["recompute"] = eq
    if not eq["equal"]:
        raise CombinedRefused(f"REFUSED (section 6): the survey's deciding-size baseline reading differs from the "
                              f"pre-gate reading at {eq['first_difference']}")
    ok, best, info = best_baseline_check(base_dec)
    beside["e015"] = info
    if not ok:
        return Outcome([], EXIT_B, log, counts, beside)
    # (4) the promotion
    promoted, floored = promote(screen, control=spec.control, control_reproduced=reproduced, f1=spec.f1)
    counts["promoted"] = len(promoted)
    beside["floored_at_screen"] = floored
    # (5) the deciding size and the candidates
    _ahead(reader, [[("cell", (c, "deciding"))] for c in promoted])
    deciding = {}
    for c in promoted:
        deciding[c] = reader.cell(c, "deciding")
        log.append(("deciding", cell_id(c)))
    cands, floored_d = candidates(deciding)
    counts["candidates"] = len(cands)
    beside["floored_at_deciding"] = floored_d
    # (6) the re-read and the keep rule
    _ahead(reader, [[("baselines", ("reread",))]] + [[("cell", (c, "reread"))] for c in cands] +
           [[("plateau", (c,))] for c in cands] + [[("cell", (n, "plateau"))] for c in cands for n in s3_neighbours(c)])
    base_re = reader.baselines("reread")
    log.append(("baselines", "reread"))
    finalists = []
    for c in cands:
        rr = reader.cell(c, "reread")
        log.append(("reread", cell_id(c)))
        names = comparison_set(c)
        if rr.refused is not None:                       # the red team's m-1: not kept, recorded, never paired
            beside.setdefault("not_kept", []).append({"id": cell_id(c), "set": names,
                                                      "refused": f"at the re-read: {rr.refused}"})
            continue
        b_ok, gaps = beats(rr, base_re, names, zc)
        l_ok, each = limits_inside(rr)
        f_ok, first = passes_floors(rr, no_harm=True)
        base_p = reader.plateau(c)
        nb = {n: reader.cell(n, "plateau") for n in s3_neighbours(c)}
        log.append(("plateau", cell_id(c), [cell_id(n) for n in nb]))
        p_ok, why, p_info = plateau(base_p, nb, delta_star=ds, crit=crit)
        cats = {}
        for n in categorical_neighbours(c):
            if screen[n].refused is None and screen[c].refused is None:
                d, se = paired(screen[c], screen[n])
                cats[cell_id(n)] = {"d": d, "se": se, "z": d / se if se > 0 else 0.0}
        pair = equal_winning_day_pair(c)
        pair_r = None
        if pair is not None and screen[pair].refused is None:
            d, se = paired(screen[c], screen[pair])
            pair_r = {"cell": cell_id(pair), "d": d, "se": se, "z": d / se if se > 0 else 0.0}
        row = {"id": cell_id(c), "set": names, "beats": b_ok, "gaps": gaps, "limits": each, "floors": f_ok or first,
               "plateau": p_ok or why, "plateau_info": p_info, "categoricals_beside": cats,
               "equal_winning_day_beside": pair_r or "none"}
        if b_ok and l_ok and f_ok and p_ok:
            finalists.append({"cell": c, **row})
        else:
            beside.setdefault("not_kept", []).append(row)
    finalists = finalists[:MAX_FINALISTS]
    # (7) the probes, in order, on each finalist
    psize = "deciding" if spec.f2 else "reread"
    base_p = base_dec if spec.f2 else base_re
    _ahead(reader, [[("probe", (f["cell"], "rl3", psize, None))] for f in finalists] +
           [[("flatten_stress", (f["cell"],)) for f in finalists]])
    for f in finalists:
        c = f["cell"]
        ref = deciding[c] if spec.f2 else reader.cell(c, "reread")
        adopted_t1, adopted_l = "p14", 5
        pr = reader.probe(c, "rl3", psize, None)
        log.append(("probe", cell_id(c), "rl3"))
        ok_rl3, inf = adopt_probe(ref, pr, base_p, comparison_set(c), delta_star=ds, z_check=zc)
        f["probe_rl3"] = {**inf, "fill_beside": RL3_FILL_BESIDE}        # the red team's m-6, beside the probe
        if ok_rl3:
            adopted_t1, ref = "rl3", pr
        for kind, lat in (("L3", 3), ("L2", 2)):
            p = reader.probe(c, kind, psize, adopted_t1)
            log.append(("probe", cell_id(c), kind))
            ok_l, inf = adopt_probe(ref, p, base_p, comparison_set(c), delta_star=ds, z_check=zc)
            f[f"probe_{kind}"] = inf
            if ok_l:                                   # L = 3 against 5, then L = 2 against the adopted one
                adopted_l, ref = lat, p
        f["carries"] = {"T1_ny_am": adopted_t1, "L": adopted_l}
    # (b) the flatten-at-window stress on each finalist: beside only (section 6 (b), item 12)
    for f in finalists:
        c = f["cell"]
        fs = getattr(reader, "flatten_stress", None)
        if fs is None:
            f["flatten_stress"] = "not read: the reader has no flatten stress"
        else:
            f["flatten_stress"] = fs(c)
            log.append(("flatten_stress", cell_id(c)))
        f["cell"] = cell_id(c)
    counts["finalists"] = len(finalists)
    return Outcome(finalists, None, log, counts, beside)


__all__ = ["TASK", "SPEC_KEYS", "PAIR_CAP", "PAIR_CAP_PHRASE", "REGISTERED", "MATCHED", "BASELINES",
           "COMPARISON_SETS", "CONTROL_KEYS", "PROMOTE", "CANDIDATES", "MAX_FINALISTS", "PROBE_ORDER", "HELD_OUT_FROM",
           "EXIT_B", "EVERY_FAILED",
           "CombinedRefused", "CombinedSpec", "spec_problems", "load_spec", "Reading", "limits_inside",
           "passes_floors", "RL3_FILL_BESIDE", "CROSS_PAIRED", "provenance_problem", "paired", "cell_id", "comparison_set", "control_reproduces", "best_baseline_check",
           "promote", "candidates", "beats", "s3_neighbours", "categorical_neighbours", "equal_winning_day_pair",
           "plateau", "adopt_probe", "check_go", "check_starts", "Reader", "Outcome", "readings_equal",
           "run_procedure"]

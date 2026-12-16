"""Q-297b fix round 1 (the red team's B-2 and m-8; the lead's fix): **the base design, built in code** -- every lever
but the grid's four at its declared value, from the run spec's `grid.fixed` and S1's stops from the re-run map's result,
never a file handed over at run time.

    from extended import combined_base as CBS
    CBS.check_fixed(spec.raw["grid"]["fixed"])      # every key of grid.fixed, each at section 3's value (m-8)
    region = CBS.load_region(path, sha256)          # the re-run map's result, verified and cited by its raw sha256
    space = CBS.survey_space()                      # the lever table's space on T2's five sessions, one slot each
    base = CBS.build_base(fixed, region, space)     # the base design (the rules below)
    CBS.check_base(base, fixed, region, space)      # every fixed key slot by slot and S1's stops: [] when it holds

**The declared values** (`DECLARED_FIXED`; section 3's lever table, row by row, and section 6's spec block): T1 `p14`,
T2 all five sessions, T4 5, T5 `market`, A3 `one`, A4 and A5 `standard`, A6 and A7 5, A8 `off`, A9 `exp_none`, A10
`replace`, A11 20, A12 0, A18 `elig`, S5 `mixed`, the band `one`. `check_fixed` holds the spec block's `grid.fixed` to
them key for key (no key missing, none extra, no boolean for a number), and each to the code that reads it: A3 to
`combined_space.A3_FIXED`, S5 to `survey_parts.HELD`, A9 to `survey_replay.levers_of`'s reading, the band to
`combined_space.BAND`; `tests/test_combined_base.py` holds each to section 3's prose.

**The base** (`build_base`): on the survey's space of T2's sessions (`survey_space`: one slot a session, every source
`p14`, the held levers `survey_parts.HELD`), each design-wide fixed lever at its value; the cell's own keys (S2, S3, S4
and the job keys) left to `combined_space.design_of`; any other design-wide dimension refused (a lever the declaration
does not fix is never given a value here). Each session's slot: on, T1 `p14`, T4 5, T5 `market`, its window the re-run
map's reference cell's (`resolution_range.reference_design`: its earliest admissible first offset and its latest last
-- "each session's whole window as the re-run map reads it", section 3's T3 row), and **S1's stop** (section 3's S1
row): k_s at the unit coordinate 3/6 (`S1_COORD`) of [the box's low end, min(the box's high end, k*_s(w_ref,s))],
w_ref,s = min(3, w_max,s) (`W_REF_TOP`, the largest w any archetype asks; a test holds it to `combined_space.
archetypes`), the box and k* and w_max the region's (`resolution_range.Region`); a session with no feasible k at any w
held off. **The check** (`check_base`): a base against the one built here, key by key, each difference named (a
planted T4 = 3, a dropped session, another S1). The run (`scripts/combined_survey_run.py`) and the pre-gate
(`scripts/combined_pregate.py`) build it and refuse on any problem; the run holds its base's sha256 (`base_sha256`)
equal to the pre-gate's record, and the go row names the map's sha256. Light: the map's result, the lever table and
`results/s1_range.csv`; no bar, no outcome.

**Q-306c, the stop-width dial (E-419 (2)).** `DIAL_COORDS` maps each dial setting to its unit coordinate: setting 1 is
3/6 (`S1_COORD`, the draft's, the default everywhere: the base, its sha256 and every stop unchanged), setting 2 the wide
end 6/6. `s1_stop`, `build_base`, `check_base` and `declared_base` take the setting (`dial`); any other value refused
(`check_dial`). The arithmetic is `q300_fill.k_at`'s, the probe's at each coordinate, so setting 2's k is the probe's
6/6 k exactly. The B-I identities' door refuses the dial's key (`DIAL_KEY` in `survey_reading.IDENTITY_OFF_KEYS`).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

TASK = "Q-297b"
#: section 3's lever table (and section 6's `grid.fixed`), row by row: the value each fixed lever holds in every cell
DECLARED_FIXED: dict[str, Any] = {
    "T1": "p14", "T2": ("evening", "asia", "london", "ny_am", "ny_pm"), "T4": 5, "T5": "market", "A3": "cap",
    "A4": "standard", "A5": "standard", "A6": 5, "A7": 5, "A8": "off", "A9": "exp_none", "A10": "replace", "A11": 20,
    "A12": 0, "A18": "elig", "S5": "mixed", "band": "one"}
#: the fixed levers each slot carries
SLOT_FIXED = ("T1", "T4", "T5")
#: the fixed levers that are design-wide dimensions of the space
DESIGN_WIDE_FIXED = ("A3", "A4", "A5", "A6", "A7", "A8", "A10", "A11", "A12", "A18")
#: the design-wide dimensions the cell sets (`combined_space.design_keys`), never the base
CELL_DIMS = ("S2", "S3", "S4")
#: section 3's S1 row: the unit coordinate 3/6 of the session's feasible span (F-13's central level)
S1_COORD = 3 / 6
#: Q-306c, E-419 (2): the stop-width dial -- each setting's unit coordinate of the session's feasible span, k_s's place
#: on it: setting 1 the draft's central level (`S1_COORD`), setting 2 the wide end (read from Q-300's probe at each
#: coordinate j/6, `q300_fill.COORDS`, whose `k_at` is this arithmetic). Any other setting is refused (`check_dial`).
DIAL_COORDS = {1: 3 / 6, 2: 6 / 6}
#: the dial's default setting: every existing output (the base, its sha256, every stop) is setting 1's
DIAL_DEFAULT = 1
#: the dial's key, refused by the B-I identities' door (`survey_reading.IDENTITY_OFF_KEYS`): the identities stay at the
#: registered convention (the dial reaches a design only through the base's S1 values; no job carries the key today)
DIAL_KEY = "stop_dial"
#: section 3's S1 row: w_ref,s = min(3, w_max,s), 3 the largest w any archetype asks
W_REF_TOP = 3.0


class BaseRefused(RuntimeError):
    """The base design cannot be built as declared, or a base differs from the declared one."""


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(a) == float(b)
    return a == b


def code_problems() -> list[str]:
    """Each declared value against the code that reads it."""
    import inspect

    from extended import combined_space as CSP
    from extended import survey_parts as SP
    from extended import survey_replay as SRP

    out = []
    if DECLARED_FIXED["A3"] != CSP.A3_FIXED:
        out.append(f"A3 {DECLARED_FIXED['A3']!r} is not combined_space.A3_FIXED {CSP.A3_FIXED!r}")
    if DECLARED_FIXED["S5"] != SP.HELD.get("S5"):
        out.append(f"S5 {DECLARED_FIXED['S5']!r} is not survey_parts.HELD's {SP.HELD.get('S5')!r}")
    a9 = inspect.signature(SRP.levers_of).parameters["a9"].default
    if DECLARED_FIXED["A9"] != a9:
        out.append(f"A9 {DECLARED_FIXED['A9']!r} is not survey_replay.levers_of's reading {a9!r}")
    if DECLARED_FIXED["band"] != CSP.BAND:
        out.append(f"the band {DECLARED_FIXED['band']!r} is not combined_space.BAND {CSP.BAND!r}")
    return out


def check_fixed(fixed: Mapping[str, Any]) -> list[str]:
    """`grid.fixed` against `DECLARED_FIXED` key for key (m-8), and the declared values against the code: [] holds."""
    if not isinstance(fixed, Mapping):
        return [f"grid.fixed is not a mapping: {fixed!r}"]
    out = []
    missing, extra = sorted(set(DECLARED_FIXED) - set(fixed)), sorted(set(fixed) - set(DECLARED_FIXED))
    if missing or extra:
        out.append(f"grid.fixed's keys: missing {missing}, extra {extra}")
    for k in sorted(set(fixed) & set(DECLARED_FIXED)):
        if not _same(fixed[k], DECLARED_FIXED[k]):
            out.append(f"grid.fixed {k} = {fixed[k]!r}, section 3's {DECLARED_FIXED[k]!r}")
    return out + code_problems()


def slots(fixed: Mapping[str, Any] | None = None) -> dict[str, int]:
    """T2's sessions, one slot each."""
    return {str(s): 1 for s in (DECLARED_FIXED if fixed is None else fixed)["T2"]}


def survey_space(fixed: Mapping[str, Any] | None = None) -> Any:
    """The survey's space on T2's sessions (the module docstring); needs `results/s1_range.csv` (S1 required). The
    loader's space narrowed by the declaration (`survey_parts._narrow`, S1 required by `require_s1`) -- `survey_parts`'
    space with no resolution map and no risk bound, built without its entry point, which can carry one (item 9: this
    family draws no risk bound; `tests/test_combined_build.py` scans for it; `tests/test_combined_base.py` holds the two
    spaces equal)."""
    from extended import search_space as SS
    from extended import survey_parts as SP

    sl = slots(fixed)
    SP.require_s1()
    return SP._narrow(SS.from_lever_space(slots=dict(sl)), {s: ["p14"] for s in sl}, SP.HELD, list(SP.DESIGN_WIDE))


def load_region(path: Path | str, sha256: str) -> Any:
    """The re-run map's region from its result file (`resolution_range.load_map`: the cited raw sha256, the map's clean
    run's manifest, the gate's line), refused (`BaseRefused`) otherwise."""
    from extended import resolution_range as RES
    from extended import t7_forecast as T7

    line, _ = T7.admission_line()
    try:
        return RES.load_map(path, sha256=str(sha256), line=float(line))
    except RES.RangeRefused as e:
        raise BaseRefused(f"REFUSED (B-2): the re-run map's result: {e}") from None


def check_dial(dial: Any) -> int:
    """Q-306c: the dial setting, one of `DIAL_COORDS` (a whole number, never a bool), or refused (`BaseRefused`)."""
    import numbers

    if isinstance(dial, bool) or not isinstance(dial, numbers.Integral) or int(dial) not in DIAL_COORDS:
        raise BaseRefused(f"REFUSED (Q-306c, E-419 (2)): the stop-width dial's setting is one of {sorted(DIAL_COORDS)}, "
                          f"got {dial!r}")
    return int(dial)


def s1_stop(region: Any, session: str, dial: int = DIAL_DEFAULT) -> float | None:
    """Section 3's S1 row: k_s at the dial setting's coordinate (`DIAL_COORDS`; setting 1 `S1_COORD`) of
    [lo, min(hi, k*_s(w_ref,s))], w_ref,s = min(`W_REF_TOP`, w_max,s); None for a session with no feasible k at any w
    (held off). Any setting but the dial's two refused."""
    coord = DIAL_COORDS[check_dial(dial)]
    wmax = region.w_max(session)
    if wmax is None:
        return None
    w_ref = min(W_REF_TOP, float(wmax))
    lo, hi = region.boxes[session]
    c = region.ceiling(session, w_ref)
    if c is None:
        raise BaseRefused(f"REFUSED (B-2): {session}'s k*(w) is not defined at w_ref {w_ref:g}")
    top = min(float(hi), float(c))
    return float(lo) + coord * (top - float(lo))


def _probe_base(d: Mapping[str, Any], space: Any) -> dict[str, Any]:
    """`d` with the control cell's S2, S3 and S4 (only for the space's check of a window)."""
    from extended import combined_space as CSP

    keys = CSP.design_keys(CSP.Cell(2000.0, "table", "off", 1))
    return {**dict(d), **{k: keys[k] for k in CELL_DIMS if k in space.names()}}


def build_base(fixed: Mapping[str, Any], region: Any, space: Any, dial: int = DIAL_DEFAULT) -> dict[str, Any]:
    """The base design (the module docstring); Q-306c: S1's stops at the dial setting's coordinate (`s1_stop`; the
    default setting 1, the draft's), each session's window the map's reference cell's at that stop."""
    from extended import resolution_range as RES
    from extended import search_space as SS

    dial = check_dial(dial)
    bad = check_fixed(fixed)
    if bad:
        raise BaseRefused(f"REFUSED (B-2, m-8): {bad}")
    want = slots(fixed)
    got: dict[str, int] = {}
    for sl in space.slots:
        got[sl.session] = got.get(sl.session, 0) + 1
    if got != want:
        raise BaseRefused(f"REFUSED (B-2): the space's slots {got} are not T2's sessions one each {want}")
    d: dict[str, Any] = {}
    for dim in space.dims:
        if dim.slot is not None:
            d[dim.name] = SS.OFF if dim.name.endswith(".on") else None
        elif dim.name in DESIGN_WIDE_FIXED:
            d[dim.name] = fixed[dim.name]
        elif dim.name not in CELL_DIMS:
            raise BaseRefused(f"REFUSED (B-2): the space's design-wide lever {dim.name} is neither fixed by the "
                              "declaration nor the cell's")
    missing = [k for k in DESIGN_WIDE_FIXED if k not in d]
    if missing:
        raise BaseRefused(f"REFUSED (B-2): the space has no dimension for the fixed levers {missing}")
    for s in fixed["T2"]:
        k = s1_stop(region, s, dial)
        if k is None:
            continue                                     # no feasible k at any w: held off (section 3's S1 row)
        ref = RES.reference_design(space, _probe_base(d, space), s, k, min(W_REF_TOP, float(region.w_max(s))))
        name = f"{s}.0"
        vals = {"T1": ref[SS.slot_dim(name, "T1")], "T4": ref[SS.slot_dim(name, "T4")],
                "T5": ref[SS.slot_dim(name, "T5")]}
        if not all(_same(vals[x], fixed[x]) for x in SLOT_FIXED):
            raise BaseRefused(f"REFUSED (B-2): the map's reference cell for {s} is {vals}, not grid.fixed's")
        d.update({SS.slot_dim(name, "on"): SS.ON, SS.slot_dim(name, "T1"): fixed["T1"],
                  SS.slot_dim(name, "T4"): int(fixed["T4"]), SS.slot_dim(name, "T5"): fixed["T5"],
                  SS.slot_dim(name, "first"): int(ref[SS.slot_dim(name, "first")]),
                  SS.slot_dim(name, "last"): int(ref[SS.slot_dim(name, "last")]), SS.slot_dim(name, "S1"): float(k)})
    if not any(d.get(SS.slot_dim(f"{s}.0", "on")) == SS.ON for s in fixed["T2"]):
        raise BaseRefused("REFUSED (B-2): no session has a feasible stop: the base trades nothing")
    why = space.check(_probe_base(d, space))
    if why is not None:
        raise BaseRefused(f"REFUSED (B-2): the survey's space refuses the base ({why[0]}: {why[1]})")
    return d


def base_problems(base: Mapping[str, Any], want: Mapping[str, Any]) -> list[str]:
    """Every key where `base` differs from the declared base `want`, named."""
    out = []
    for k in sorted(set(base) | set(want), key=str):
        if k not in base:
            out.append(f"{k} is missing (the declaration's {want[k]!r})")
        elif k not in want:
            out.append(f"{k} = {base[k]!r} is not a lever of the declared base")
        elif not _same(base[k], want[k]):
            out.append(f"{k} = {base[k]!r}, the declaration's {want[k]!r}")
    return out


def check_base(base: Mapping[str, Any], fixed: Mapping[str, Any], region: Any, space: Any,
               dial: int = DIAL_DEFAULT) -> list[str]:
    """`base` against the one built from `fixed` and the region (`build_base`, at the dial setting): every fixed key
    slot by slot and S1's stops; [] when it holds."""
    try:
        want = build_base(fixed, region, space, dial)
    except BaseRefused as e:
        return [str(e)]
    return base_problems(base, want)


def declared_base(fixed: Mapping[str, Any], map_path: Path | str, map_sha256: str, *, space: Any = None,
                  dial: int = DIAL_DEFAULT) -> tuple[dict[str, Any] | None, list[str]]:
    """The scripts' one call: the region from the cited map, the survey's space (or `space`), the base built and
    checked at the dial setting (Q-306c; default setting 1) -- (base, []) when it holds, (None or the base, the
    problems) otherwise; never raises a refusal."""
    from extended import survey_parts as SP

    try:
        check_dial(dial)
        region = load_region(map_path, map_sha256)
        sp = survey_space(fixed) if space is None else space
        base = build_base(fixed, region, sp, dial)
    except (BaseRefused, SP.PartsRefused) as e:
        return None, [str(e)]
    return base, check_base(base, fixed, region, sp, dial)


def base_sha256(base: Mapping[str, Any]) -> str:
    """The base's identity: the sha256 of its canonical JSON (sorted keys, no spaces)."""
    raw = json.dumps({str(k): base[k] for k in base}, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


__all__ = ["TASK", "DECLARED_FIXED", "SLOT_FIXED", "DESIGN_WIDE_FIXED", "CELL_DIMS", "S1_COORD", "DIAL_COORDS",
           "DIAL_DEFAULT", "DIAL_KEY", "W_REF_TOP", "BaseRefused", "check_dial", "code_problems", "check_fixed", "slots", "survey_space", "load_region", "s1_stop",
           "build_base", "base_problems", "check_base", "declared_base", "base_sha256"]

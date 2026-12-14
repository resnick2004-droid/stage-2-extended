"""Q-297a (E-410 (10), E-333, E-384 (6) (a)): the combined survey's per-unit cost pilot -- **built, not run** (heavy: the
search years' bars; the lead's, once, under `run.lock` (job `q297-pilot`), from a clean checkout).

    python scripts/q297_pilot.py --preflight [--result q297_pilot_cost_<run>]   # refusals that need no bars read; light
    python scripts/q297_pilot.py [--stride 64] [--cells a,b,...] [--result q297_pilot_cost_<run>]   # the measurement
    python scripts/q297_pilot.py --s1-at-survey-k --cells control,phase_w,control_end --result q297_pilot_cost_r3

**`--s1-at-survey-k` (Q-300 item 4, E-418):** every on slot's S1 in every cell -- the control included, so each cell
still differs from it only in its declared keys -- set to the combined survey's declared k (`combined_base.s1_stop`:
3/6 of the session's feasible span on the re-run map, `results/combined_resolution_map.csv` at its manifest's raw
sha256, `--map` to name another), in place of the midpoint of S1's range; a slot whose session the map holds off
refused. The parameters record the rule and the map (`s1`). It measures the per-phase cell's per-unit rate at the
survey's stops, the rate `extended/combined_cost.py` takes as `phase_rate` in place of the stand-in.

**A sibling of `scripts/f13_pilot.py`, which it imports and does not change** (the choice the brief left open: the
Q-247/Q-275 pilot's own tests, plan line and closed row list stay r10's, byte for byte; this script reuses its timers,
`timed_call`, the memory sampler and the worker-count rows). It times **one cell each** of the combined survey's new
levers on the replay path (the evaluator default), at the **screen size** and on **the same strided starts as r10**
(`results/f13_pilot_cost_r10.csv`, E-368: every 64th session of the search years from the first: 17 starts, 16 seeds a
start, the draft's screen seeds under the pilot's own coin role), beside **r10's pilot design re-timed in the same run**
(the control, read from r10's manifest, its `design_id` checked):

| cell | what differs from the control | brief's letter |
|---|---|---|
| `control` | r10's design (asia, evening and london on, `p14`; A3 `cap`) | the control |
| `a3one` | A3 `one` alone | reference (A3 `one` is a per-phase design's own requirement, `policy_for`) |
| `phase_w` | A3 `one`, S2 = 1.5, `phase_w` evaluation 1.5, funded opening 3, funded after 1 (Q-203c, E-402) | (a) |
| `dll` | A14 `elected` (the $1,000 daily loss limit on, Q-282, E-405) | (b) |
| `a17` | A17 `floor_target` (E-374) | (c) |
| `rl3` | `ny_am` alone on, trigger `rl3` (F-13's central: level `pd`, fade, cutoff 14:30 CT) in place of `p14` | (d) |
| `ny_p14` | `ny_am` alone on, `p14` (the `rl3` cell's twin) | reference |
| `five` | the control's three sessions and `ny_am`, `ny_pm` (all five sessions, `p14`) | (e) |
| `control_end` | the control again, last | drift and ordering reference |

Every added session is at F-13's central settings (the draft's grid: T3 `whole` -- the earliest first mark the space admits, last the slot's greatest;
`p14` T4 5 and T5 `market`; `rl3` T5 `ticket`; S1 at the midpoint of the slot's range). Cost depends little on which
S1; no cell is chosen for its outcome (none is read). **The control's own keys are untouched in every cell but the
declared differences** (`CHANGES`, held by a test).

**A17 (a finding the lead should know).** The survey's space holds A15 and A17 at their bases (`lever_space.
HELD_UNTIL_WIRED`), so a design dict carrying `A17` is refused by `survey_parts.expand`. The pilot carries it the way
`tests/q282_child.py` does: `PilotRunner.job` strips `A17` from the design for the route, builds the job, and re-runs
`survey_runner.job_args` with `A17` on the firm levers; the design dict kept in the schedule still carries it, so every
id and cache keyed on it (`search_space.design_id`) tells the cell from the control. The survey's declaration for the
combined family will need the same channel (a one-key addition to `survey_parts.JOB_KEYS` or the space's held list):
not built here (the library is out of this item's scope).

**What it writes** (and nothing else): the closed list `ROWS_ALLOWED` -- r10's call metrics (`CALL_METRICS`: wall,
the six parts, units, per-unit seconds, peak and in-call commit) a call, for `world`, each cell's `table:<cell>`,
`design:screen:<cell>` (the zero-edge arm) and `real:screen:<cell>` (the real path), and `baselines:screen` **once**
(the baselines do not depend on the design); the worker-count and memory rows of the f13 pilot at the measured sizes,
and the run's wall. **No outcome statistic of any run** (no composite, no lift, no pass rate; no table key is written
or printed), held on the result's rows, the log's `pilot-call:` lines and the parameters' keys. The caches are dropped
between cells (`runner._prepared`, `runner._tables`), so each cell's peak is that of one design, as a survey worker
holds. **Not built**: the f13 pilot's m-2 wrapped-path check and its record sizes (the cells' design arms are not
journalled here; the survey's declaration re-checks the wrapped path at its own pin).

The pilot's **plan line** (`pilot-plan:`) prints each cell's units, and the wall expected at r10's measured rates
(`expected_wall`, read from r10's result file, never typed) -- in the pre-flight (no bar read: the starts are the search
calendar's) and again from the world's own dates before the first call.
"""
from __future__ import annotations

import argparse
import dataclasses
import gc
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import f13_pilot as FP  # noqa: E402  (the Q-247 pilot's machinery, imported, never changed)

TASK = "Q-297a"
RESULT = "q297_pilot_cost"
RESULT_NAME = re.compile(re.escape(RESULT) + r"(_[a-z0-9]+)?")
#: r10's result and manifest: the control design and the per-unit rates the plan's expected wall reads (E-368)
R10 = "results/f13_pilot_cost_r10.csv"
R10_MANIFEST = R10 + ".manifest.json"
#: the stop reference the f13 pilot holds the world to (the draft's space part cites it)
STOP_REFERENCE = "results/f13_stop_reference.csv"
BARS_REL = "vendor/stage2/data/bars"
#: r10's start stride (its screen thinned and its deciding stride: 64 on both) -- the same strided starts
STRIDE = 64
#: the wall the brief bounds the pilot at (one worker): 3 hours
WALL_LIMIT_S = 3 * 3600.0
PHASE_W = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}
A17_KEY = "A17"
A17_LEVEL = "floor_target"
DLL_LEVEL = "elected"
CELLS = ("control", "a3one", "phase_w", "dll", "a17", "rl3", "ny_p14", "five", "control_end")
#: what each cell changes in the control's design dict (a test holds the diff to exactly this)
CHANGES: dict[str, str] = {
    "control": "nothing (r10's design)",
    "a3one": "A3 one",
    "phase_w": "A3 one; S2 1.5; phase_w 1.5 / 3 / 1 (evaluation / funded opening / funded after)",
    "dll": "A14 elected",
    "a17": f"A17 {A17_LEVEL}",
    "rl3": "asia, evening, london off; ny_am on, T1 rl3 (pd, fade, 14:30 CT)",
    "ny_p14": "asia, evening, london off; ny_am on, T1 p14",
    "five": "ny_am and ny_pm on, T1 p14",
    "control_end": "nothing (the control again, last)",
}
SLOTS = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
SLOT_KEYS = ("on", "T1", "T4", "T5", "first", "last", "S1")
#: F-13's central latency and entry for a `p14` slot (E-410 (2), (6)); `rl3`'s are the space's one cell each
P14_LATENCY = 5
P14_ENTRY = "market"
RL3_ENTRY = "ticket"


class PilotRefused(RuntimeError):
    """The pilot cannot measure what it declares (exit 1, nothing written)."""


# ------------------------------------------------------------------------------------------------ the cells


def control_design(root: Path = ROOT) -> dict[str, Any]:
    """r10's pilot design, read from r10's committed manifest; refused unless its `design_id` is the manifest's."""
    from extended import search_space as SS

    path = Path(root) / R10_MANIFEST
    man = json.loads(path.read_text(encoding="utf-8"))
    d = dict(man["parameters"]["design"])
    if SS.design_id(d) != man["parameters"]["design_id"]:
        raise PilotRefused(f"REFUSED: r10's manifest design does not carry its design_id ({R10_MANIFEST})")
    return d


def _slot_off(design: dict[str, Any], session: str) -> None:
    for k in SLOT_KEYS:
        design[f"{session}.0.{k}"] = None
    design[f"{session}.0.on"] = "off"


def _slot_on(design: dict[str, Any], rspace: Any, session: str, source: str) -> None:
    """A session on at F-13's central settings: the whole window (first 0, last the slot's greatest), the midpoint of
    S1's range, the source's latency and entry (the module docstring)."""
    s1, last = rspace.dim(f"{session}.0.S1"), rspace.dim(f"{session}.0.last")
    design[f"{session}.0.on"] = "on"
    design[f"{session}.0.T1"] = source
    design[f"{session}.0.T4"] = P14_LATENCY if source == "p14" else None
    design[f"{session}.0.T5"] = P14_ENTRY if source == "p14" else RL3_ENTRY
    design[f"{session}.0.first"] = 0
    design[f"{session}.0.last"] = int(last.hi)
    design[f"{session}.0.S1"] = float(s1.lo) + 0.5 * (float(s1.hi) - float(s1.lo))


def _open_first(design: dict[str, Any], rspace: Any, session: str) -> None:
    """The whole window of an added session is its earliest first mark the space admits (the closed window 08:30-08:59
    CT refuses a first mark inside it; an RL3 window must hold its 09:00 live slot): the least `first` for which the
    space admits the design, searched upward from 0; refused when none does."""
    from extended import survey_parts as SP

    hi = int(rspace.dim(f"{session}.0.first").hi)
    for f in range(0, hi + 1):
        design[f"{session}.0.first"] = f
        try:
            SP.expand(rspace, design)
        except Exception:                                    # noqa: BLE001 -- the route's refusal of this first mark
            continue
        return
    raise PilotRefused(f"REFUSED: no first mark of {session} is admitted by the route's space for this cell")


def cell_designs(control: Mapping[str, Any], rspace: Any, cells: Sequence[str] = CELLS) -> dict[str, dict[str, Any]]:
    """Each cell's design dict (the module docstring's table) on the route's space of the five sessions."""
    out: dict[str, dict[str, Any]] = {}
    for name in cells:
        if name not in CELLS:
            raise PilotRefused(f"REFUSED: no cell {name!r}; the cells are {CELLS}")
        d = dict(control)
        if name in ("control", "control_end"):
            pass
        elif name == "a3one":
            d["A3"] = "one"
        elif name == "phase_w":
            d.update(A3="one", S2=PHASE_W["evaluation"], phase_w=dict(PHASE_W))
        elif name == "dll":
            d["A14"] = DLL_LEVEL
        elif name == "a17":
            d[A17_KEY] = A17_LEVEL
        elif name in ("rl3", "ny_p14"):
            for s in ("asia", "evening", "london", "ny_pm"):
                _slot_off(d, s)
            _slot_on(d, rspace, "ny_am", "rl3" if name == "rl3" else "p14")
            _open_first(d, rspace, "ny_am")
        elif name == "five":
            _slot_on(d, rspace, "ny_am", "p14")
            _slot_on(d, rspace, "ny_pm", "p14")
            for s in ("ny_am", "ny_pm"):
                _open_first(d, rspace, s)
        out[name] = d
    return out


#: Q-300 item 4: the re-run map the survey's k is read from (`--s1-at-survey-k`)
SURVEY_MAP = "results/combined_resolution_map.csv"
S1_SURVEY_RULE = "combined_base.s1_stop: 3/6 of the session's feasible span on the re-run map"
S1_SURVEY_CHANGE = "every on slot's S1 at the survey's k"


def survey_region(root: Path = ROOT, map_rel: str = SURVEY_MAP) -> tuple[Any, dict[str, str]]:
    """The re-run map's region (`combined_base.load_region`, at the raw sha256 its own manifest records) and its
    citation."""
    from extended import combined_base as CBS

    p = Path(root) / map_rel
    sha = str(json.loads(Path(str(p) + ".manifest.json").read_text(encoding="utf-8"))["sha256"])
    return CBS.load_region(p, sha), {"rule": S1_SURVEY_RULE, "map": map_rel, "map_sha256": sha}


def at_survey_k(designs: Mapping[str, Mapping[str, Any]], region: Any) -> dict[str, dict[str, Any]]:
    """Every design with each on slot's S1 at the survey's k (`combined_base.s1_stop`); refused where the map holds an
    on slot's session off."""
    from extended import combined_base as CBS

    out = {}
    for name, d in designs.items():
        e = dict(d)
        for s in SLOTS:
            if e.get(f"{s}.0.on") != "on":
                continue
            k = CBS.s1_stop(region, s)
            if k is None:
                raise PilotRefused(f"REFUSED: cell {name} has {s} on, which the re-run map holds off (no feasible k)")
            e[f"{s}.0.S1"] = float(k)
        out[name] = e
    return out


def differences(control: Mapping[str, Any], design: Mapping[str, Any]) -> list[str]:
    """The keys where `design` is not the control (added, dropped or changed), sorted."""
    keys = set(control) | set(design)
    return sorted(k for k in keys if control.get(k, "<absent>") != design.get(k, "<absent>"))


def strip_a17(design: Mapping[str, Any]) -> tuple[dict[str, Any], Any]:
    """(the design without `A17`, its A17 level or None): the route's space holds A17 at its base."""
    d = dict(design)
    return d, d.pop(A17_KEY, None)


def job_for(design: Mapping[str, Any], base: Any, *, side_rules: Mapping[str, Any],
            source_params: Mapping[str, Mapping[str, Any]]) -> Any:
    """The cell's `DesignJob` on `base`: `survey_runner.design_job` on the design without `A17` (the route's space of
    the design's own slots), and, for an A17 level, the job's arguments rebuilt with it on the firm levers
    (`tests/q282_child.py`'s channel; the module docstring)."""
    from extended import survey_parts as SP
    from extended import survey_runner as RN

    stripped, a17 = strip_a17(design)
    rspace = SP.route_space(SP.slots_of(stripped))
    job = RN.design_job(stripped, rspace, base=base, side_rules=side_rules, source_params=source_params)
    if a17 is not None and a17 != RN.HELD_CELLS[A17_KEY]:
        lv = {**job.route.firm_levers, "S2": stripped["S2"], A17_KEY: a17}
        args, levers, prov = RN.job_args(lv, base, trades_per_day=1, phase_w=job.route.phase_w,
                                         dll=stripped.get(SP.DLL_KEY))
        job = dataclasses.replace(job, args=args, levers=levers, provenance=prov)
    return job


def lever_problems(name: str, job: Any) -> list[str]:
    """The cell's lever is in its job, and only its own: `phase_w`, the election, A17's state rule, the slots' sources.
    A check on the built job (no bar); [] when it holds."""
    out = []
    got_pw = getattr(job.route, "phase_w", None) is not None
    got_dll = job.args.get("dll_election") is not None
    got_a17 = job.args.get("state_sizing") is not None
    sources = sorted({sl.source for sl in job.route.slots})
    sessions = sorted({sl.session for sl in job.route.slots})
    want_pw, want_dll, want_a17 = name == "phase_w", name == "dll", name == "a17"
    if got_pw != want_pw:
        out.append(f"{name}: per-phase w {'present' if got_pw else 'absent'}")
    if got_dll != want_dll:
        out.append(f"{name}: the DLL election {'present' if got_dll else 'absent'}")
    if got_a17 != want_a17:
        out.append(f"{name}: A17's state rule {'present' if got_a17 else 'absent'}")
    want_sessions = {"rl3": ["ny_am"], "ny_p14": ["ny_am"], "five": ["asia", "evening", "london", "ny_am", "ny_pm"]}.get(
        name, ["asia", "evening", "london"])
    if sessions != want_sessions:
        out.append(f"{name}: sessions {sessions}, want {want_sessions}")
    want_sources = ["rl3"] if name == "rl3" else ["p14"]
    if sources != want_sources:
        out.append(f"{name}: sources {sources}, want {want_sources}")
    return out


def pilot_runner_class() -> type:
    """`DesignRunner` with `job` carrying A17 (`job_for`); made on first use, so importing this script loads no engine."""
    from extended import survey_runner as RN

    class PilotRunner(RN.DesignRunner):
        def job(self, schedule: Mapping[str, Any], base: Any) -> Any:
            return job_for(schedule["design"], base, side_rules=self.side_rules, source_params=self.source_params)

    return PilotRunner


# ------------------------------------------------------------------------------------------------ the plan


def r10_rates(root: Path = ROOT) -> dict[str, float]:
    """r10's measured rates (E-368), read from its result file: per-unit seconds of the design arm, the real path and
    the baselines at the screen size, the world's load and the table's wall."""
    import csv

    want = {("design:screen", "per_unit_s"): "design", ("real:screen", "per_unit_s"): "real",
            ("baselines:screen", "per_unit_s"): "baselines", ("world", "wall_s"): "world",
            ("table:design", "wall_s"): "table"}
    got: dict[str, float] = {}
    with open(Path(root) / R10, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r["label"], r["metric"])
            if r["kind"] == "call" and k in want:
                got[want[k]] = float(r["value"])
    if set(got) != set(want.values()):
        raise PilotRefused(f"REFUSED: r10's result lacks the rates {sorted(set(want.values()) - set(got))}")
    return got


def expected_wall(rates: Mapping[str, float], units: int, n_cells: int) -> float:
    """Seconds at r10's rates, one worker: the world, each cell's table, design arm and real path, the baselines once."""
    return (rates["world"] + n_cells * (rates["table"] + units * (rates["design"] + rates["real"]))
            + units * rates["baselines"])


def protocol(b: Mapping[str, Any], stride: int) -> Any:
    """The screen protocol at the pilot's stride: the draft's measure, blocks, screen seeds and horizon, every
    `stride`-th start from the draft's screen offset (r10's starts at the default stride)."""
    from extended import search_space as SS

    if int(stride) < 1:
        raise PilotRefused(f"the stride is at least 1, got {stride}")
    p, scr = b["protocol"], b["screen"]
    blocks = tuple(tuple(str(x) for x in bl) for bl in p["blocks"])
    return SS.Protocol(p["measure"], blocks, tuple(int(s) for s in scr["seeds"]), int(p["horizon"]),
                       start_stride=int(stride), start_offset=int(scr["start_offset"]))


def plan(prot: Any, n_starts: int, cells: Sequence[str], rates: Mapping[str, float] | None) -> dict[str, Any]:
    """The `pilot-plan:` line's body: each cell's seeds, starts and units, the baselines' once, and (with `rates`)
    the wall expected at r10's rates on one worker and its bound -- counts and seconds only."""
    seeds = len(prot.seeds)
    units = int(n_starts) * seeds
    out: dict[str, Any] = {"cells": {c: {"seeds": seeds, "starts": int(n_starts), "units": units} for c in cells},
                           "baselines": {"seeds": seeds, "starts": int(n_starts), "units": units},
                           "start_stride": int(getattr(prot, "start_stride", 1)),
                           "units": units * (len(cells) + 1)}
    if rates is not None:
        out["expected_wall_s"] = expected_wall(rates, units, len(cells))
        out["wall_limit_s"] = WALL_LIMIT_S
    return out


# ------------------------------------------------------------------------------------------------ the closed lists

_CELL = "|".join(CELLS)
_X = FP.EXPLORATORY
_M = FP.MEASURED
ROWS_ALLOWED: tuple[tuple[str, str, frozenset[str]], ...] = (
    ("call", rf"world|table:({_CELL})|(design|real):screen:({_CELL})|baselines:screen", FP.CALL_METRICS),
    ("machine", rf"peak:{_M}", frozenset({"peak_gb_a_worker"})),
    ("machine", rf"e320_4:{_M}|e320_4_less_main:{_M}", frozenset({"workers"})),
    ("machine", r"cores", frozenset({"count"})),
    ("machine", r"available", frozenset({"gb"})),
    ("machine", rf"{_X}/steady|{_X}/in_call_peak:({_CELL}|all):{_M}", frozenset({"private_gb_a_worker"})),
    ("machine", rf"{_X}/peak", frozenset({"gb_a_worker"})),
    ("machine", rf"{_X}/staggered", frozenset({"workers"})),
    ("run", r"pilot", frozenset({"wall_s"})),
)
PLAN_KEYS = frozenset({"cells", "baselines", "start_stride", "units", "expected_wall_s", "wall_limit_s"})
PLAN_SIZE_KEYS = frozenset({"seeds", "starts", "units"})
PARAMS_ALLOWED = frozenset({"task", "draft", "control_source", "control_design_id", "cells", "stride", "result", "plan",
                            "timers", "timers_missing", "s1"})


def row_problems(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Every row outside `ROWS_ALLOWED` (kind, label matched whole, metric), as text; [] when all are on the list."""
    out = []
    for r in rows:
        k, lab, met = str(r.get("kind")), str(r.get("label")), str(r.get("metric"))
        if not any(k == kind and re.fullmatch(pat, lab) and met in mets for kind, pat, mets in ROWS_ALLOWED):
            out.append(f"{k} {lab!r} {met!r}")
    return out


def param_problems(params: Mapping[str, Any]) -> list[str]:
    """Every parameter key outside `PARAMS_ALLOWED`, and the plan's keys outside its lists. The values under an allowed
    key (the cells' designs' ids and change texts) are design facts, reviewed not guarded."""
    out = [f"parameter {k!r}" for k in params if k not in PARAMS_ALLOWED]
    p = params.get("plan") or {}
    out += [f"plan key {k!r}" for k in p if k not in PLAN_KEYS]
    for part in [*(dict(p.get("cells", {})).values()), *([p["baselines"]] if "baselines" in p else [])]:
        out += [f"plan size key {k!r}" for k in part if k not in PLAN_SIZE_KEYS]
    return out


def call_line(rows: Sequence[Mapping[str, Any]]) -> str:
    """One call's rows as a `pilot-call:` log line (f13's format), held to this script's closed list."""
    labels = {str(r["label"]) for r in rows}
    if len(labels) != 1:
        raise PilotRefused(f"a call line reads one call's rows, got the labels {sorted(labels)}")
    bad = row_problems(rows)
    if bad:
        raise PilotRefused(f"REFUSED: a log line of rows outside the closed list: {bad[:5]}")
    return FP.CALL_LINE + json.dumps({"label": labels.pop(), **{str(r["metric"]): float(r["value"]) for r in rows}},
                                     sort_keys=True)


# ------------------------------------------------------------------------------------------------ the measurement


def drop_caches(runner: Any) -> None:
    """Between cells: the runner's kept preparations and tables are dropped, so a cell's peak is one design's."""
    from extended import survey_reading as RD

    runner._prepared, runner._tables = RD.Prepared(), RD.Prepared()
    gc.collect()


def measure(runner: Any, build: Any, designs: Mapping[str, Mapping[str, Any]], prot: Any, *,
            starts_of: Any, peak: Any, timers: Any, now: Any = None, now_peak: Any = None,
            rates: Mapping[str, float] | None = None, emit: Any = FP.print_line,
            stop_identity: Any = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The calls, in order: the world; then, cell by cell in `designs`' order, `table:<cell>`, `design:screen:<cell>`,
    `real:screen:<cell>` (caches dropped before each cell), the baselines once after the first cell. Each call's rows
    are printed as it ends; the rows are checked against the closed list before they are returned."""
    rows: list[dict[str, Any]] = []

    def run(fn: Any, label: str, units: int, seeds: int, starts: int) -> Any:
        v, r = FP.timed_call(timers, fn, label=label, units=units, seeds=seeds, starts=starts, peak=peak, now=now,
                             now_peak=now_peak, emit=None)
        bad = row_problems(r)
        if bad:
            raise PilotRefused(f"REFUSED: rows outside the closed list: {bad[:5]}")
        rows.extend(r)
        if emit is not None:
            emit(call_line(r))
        return v

    run(lambda: runner.world, "world", 0, 0, 0)
    if stop_identity is not None:
        try:
            stop_identity(runner.world)
        except ValueError as e:
            raise PilotRefused(str(e)) from None
    n_st, n_se = int(starts_of(prot)), len(prot.seeds)
    info = plan(prot, n_st, tuple(designs), rates)
    if emit is not None:
        emit(FP.PLAN_LINE + json.dumps(info, sort_keys=True))
    baselines_done = False
    for name, design in designs.items():
        drop_caches(runner)
        sch = build(dict(design))
        sch["design"] = dict(design)                          # the A17 key stays in the design the caches key on
        run(lambda: runner.table_keys(sch, prot), f"table:{name}", 0, 0, n_st)
        got = run(lambda: runner.design_run(sch, prot), f"design:screen:{name}", n_st * n_se, n_se, n_st)
        run(lambda: runner.real_path(sch, prot, got.trades_hash), f"real:screen:{name}", n_st * n_se, n_se, n_st)
        del got
        if not baselines_done:
            run(lambda: runner.baseline_arms(prot), "baselines:screen", n_st * n_se, n_se, n_st)
            baselines_done = True
    return rows, info


def build_schedule(design: Mapping[str, Any]) -> dict[str, Any]:
    """`survey_parts.make_schedule`'s output for a cell: its route design from the design without `A17`, the design
    dict whole (the caches' key) put back."""
    from extended import survey_parts as SP

    stripped, _ = strip_a17(design)
    sch = SP.make_schedule()(stripped)
    sch["design"] = dict(design)
    return sch


def machine_rows(rows: Sequence[Mapping[str, Any]], m: Mapping[str, Any], worker_count: Any,
                 worker_count_staggered: Any, cells: Sequence[str]) -> list[dict[str, Any]]:
    """The peak a worker and E-320 (4)'s count (labelled `MEASURED`, the f13 pilot's rows), the exploratory steady and
    in-call rows, and each cell's in-call peak (the largest `call_peak_private_mb` over its calls)."""
    peak_gb = max(float(r["value"]) for r in rows if r["metric"] == "peak_mb") / 1024.0
    w_e = int(worker_count(peak_gb, m.get("available_gb"), m.get("cores")))
    st = FP.steady_gb(rows)
    commit = [float(r["value"]) / 1024.0 for r in rows if r["kind"] == "call" and r["metric"] == "private_peak_mb"
              and math.isfinite(float(r["value"]))]
    peak_x = max([peak_gb] + commit)
    out = [dict(kind="machine", label=f"peak:{_M}", metric="peak_gb_a_worker", value=float(peak_gb)),
           dict(kind="machine", label=f"e320_4:{_M}", metric="workers", value=float(w_e)),
           dict(kind="machine", label=f"e320_4_less_main:{_M}", metric="workers", value=float(max(1, w_e - 1))),
           dict(kind="machine", label="cores", metric="count", value=float(m.get("cores") or float("nan"))),
           dict(kind="machine", label="available", metric="gb", value=float(m.get("available_gb") or float("nan")))]
    if st is not None:
        w_x = None
        try:
            w_x = int(worker_count_staggered(peak_x, st, m.get("available_gb"), m.get("cores")))
        except Exception as e:                               # noqa: BLE001 -- the transient bound's refusal, reported
            FP.print_line(json.dumps({"refused": "the staggered worker count (exploratory)", "why": str(e)}))
        out += [dict(kind="machine", label=f"{_X}/steady", metric="private_gb_a_worker", value=float(st)),
                dict(kind="machine", label=f"{_X}/peak", metric="gb_a_worker", value=float(peak_x)),
                dict(kind="machine", label=f"{_X}/staggered", metric="workers",
                     value=float("nan") if w_x is None else float(w_x))]
    allp = []
    for c in cells:
        got = [float(r["value"]) / 1024.0 for r in rows if r["kind"] == "call" and r["metric"] == "call_peak_private_mb"
               and math.isfinite(float(r["value"])) and str(r["label"]).split(":")[-1] == c]
        if got:
            allp += got
            out.append(dict(kind="machine", label=f"{_X}/in_call_peak:{c}:{_M}", metric="private_gb_a_worker",
                            value=max(got)))
    if allp:
        out.append(dict(kind="machine", label=f"{_X}/in_call_peak:all:{_M}", metric="private_gb_a_worker",
                        value=max(allp)))
    return out


# ------------------------------------------------------------------------------------------------ the pre-flight


def result_paths(name: str, results_dir: Path | None = None) -> tuple[Path, Path]:
    """The result file a run named `name` writes and its manifest (`extended.results.write_result` never overwrites)."""
    from extended import RESULTS_DIR

    if not isinstance(name, str) or RESULT_NAME.fullmatch(name) is None:
        raise PilotRefused(f"REFUSED: the result is named {RESULT!r} or {RESULT!r}_<suffix> (lower case and digits), "
                           f"got {name!r}")
    csv = Path(results_dir if results_dir is not None else RESULTS_DIR) / f"{name}.csv"
    return csv, csv.with_name(csv.name + ".manifest.json")


def bars_problem(root: Path = ROOT) -> str | None:
    """The licensed bars are linked and not empty (listed, never read); the text of the refusal, or None."""
    p = Path(root) / BARS_REL
    try:
        if not p.is_dir() or not any(p.iterdir()):
            return f"REFUSED: the bars are absent or empty at {BARS_REL} (the clean run links them as a junction)"
    except OSError as e:
        return f"REFUSED: the bars at {BARS_REL} cannot be listed ({type(e).__name__}: {e})"
    return None


def calendar_dates(root: Path = ROOT) -> list[str]:
    """The search calendar's sessions (`results/search_calendar.csv`: the world's dates, held equal by its loader)."""
    import csv

    with open(Path(root) / "results" / "search_calendar.csv", newline="", encoding="utf-8") as fh:
        return [r["date"] for r in csv.DictReader(fh)]


def preflight(root: Path = ROOT, result: str = RESULT, stride: int = STRIDE, cells: Sequence[str] = CELLS,
              s1_at_survey_k: bool = False) -> dict[str, Any]:
    """Every refusal that needs no bar read, in order: the result not yet written, the bars linked, the draft's block,
    every timed part present, S1 supplied, the stop reference present, r10's manifest and rates, each cell's design on
    the route's space with its job built and its lever in it (`lever_problems`), the inputs on disk. Prints nothing;
    returns `{"preflight": TASK, "holds": bool, "why": [...], "plan": ...}`."""
    from extended import lever_space as LS
    from extended import survey_parts as SP
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    t0 = time.perf_counter()
    out: dict[str, Any] = {"preflight": TASK, "holds": False, "why": []}

    def done() -> dict[str, Any]:
        out.update(holds=not out["why"], seconds=round(time.perf_counter() - t0, 1))
        return out

    try:
        written = [str(x) for x in result_paths(result) if x.exists()]
    except PilotRefused as e:
        out["why"].append(str(e))
        return done()
    if written:
        out["why"].append(f"REFUSED: the result {result!r} exists ({written}): a result is never overwritten; give "
                          "this run its own name (--result)")
        return done()
    why = bars_problem(root)
    if why:
        out["why"].append(why)
        return done()
    try:
        b = FP.block(root)
        prot = protocol(b, stride)
    except Exception as e:                                   # noqa: BLE001 -- a refusal is reported, never passed
        out["why"].append(f"REFUSED: the draft's survey-spec block: {type(e).__name__}: {e}")
        return done()
    tm = FP.Timers()
    tm.wrap_named()
    tm.undo()
    if tm.missing:
        out["why"].append(f"REFUSED: the timers' parts not found in the code: {tm.missing}")
        return done()
    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        out["why"].append(f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); results/s1_range.csv "
                          "is git-ignored: run_clean.py --supply puts S1's reading in place")
        return done()
    missing = [rel for rel in (*FP.INPUTS, STOP_REFERENCE, R10, R10_MANIFEST) if not (Path(root) / rel).is_file()]
    if missing:
        out["why"].append(f"REFUSED: inputs missing in this checkout: {missing}")
        return done()
    try:
        rates = r10_rates(root)
        control = control_design(root)
        rspace = SP.route_space(SLOTS)
        designs = cell_designs(control, rspace, cells)
        if s1_at_survey_k:
            designs = at_survey_k(designs, survey_region(root)[0])
        parts = b["parts"]
        side_rules = dict(parts["runner"]["params"]["side_rules"])
        params = {"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}}
        base = RN.base_job(seed=int(SVS.pilot_coin()[0]), bankroll=1e6)
        bad = RN.window_check(base)
        if bad:
            raise PilotRefused(f"the base job's draws on the replay's synthetic windows: {bad}")
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the cells' inputs: {type(e).__name__}: {e}"[:600])
        return done()
    for name, d in designs.items():
        try:
            job = job_for(d, base, side_rules=side_rules, source_params=params)
            out["why"] += lever_problems(name, job)
            stripped, _ = strip_a17(d)
            SP.make_schedule()(stripped)
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: cell {name}: {type(e).__name__}: {e}"[:400])
    try:
        n_st = len(RD.starts_of(calendar_dates(root), prot))
        out["plan"] = plan(prot, n_st, tuple(designs), rates)
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the plan: {type(e).__name__}: {e}"[:400])
        return done()
    if out["plan"]["expected_wall_s"] >= WALL_LIMIT_S:
        out["why"].append(f"REFUSED: the expected wall at r10's rates ({out['plan']['expected_wall_s']:.0f} s) is not "
                          f"under {WALL_LIMIT_S:.0f} s at one worker: raise --stride")
    out.update(role=SVS.PILOT_ROLE, cells=list(designs))
    return done()


# ------------------------------------------------------------------------------------------------ main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--preflight", action="store_true", help="the refusals that need no bar read, then exit (light)")
    ap.add_argument("--result", default=RESULT, help=f"this run's result name, {RESULT} or {RESULT}_<suffix>")
    ap.add_argument("--stride", type=int, default=STRIDE,
                    help="every S-th start of the search years (64, r10's strided starts; a larger one only to bound "
                         "the pilot's own time)")
    ap.add_argument("--cells", default=",".join(CELLS), help="the cells to time, in order (default all)")
    ap.add_argument("--s1-at-survey-k", action="store_true",
                    help="every on slot's S1 at the combined survey's declared k (Q-300 item 4; the module docstring)")
    a = ap.parse_args(argv)
    if a.stride < 1:
        ap.error("--stride is at least 1")
    cells = tuple(c for c in a.cells.split(",") if c)
    pf = preflight(result=a.result, stride=a.stride, cells=cells, s1_at_survey_k=a.s1_at_survey_k)
    print(json.dumps(pf, sort_keys=True, default=str), flush=True)
    if a.preflight or not pf["holds"]:
        return 0 if pf["holds"] else 1

    import pandas as pd

    from extended import procmem
    from extended import results as RES
    from extended import survey_parallel as SPL
    from extended import search_space as SS
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    b = FP.block()
    prot = protocol(b, a.stride)
    rates = r10_rates()
    control = control_design()
    from extended import survey_parts as SP

    designs = cell_designs(control, SP.route_space(SLOTS), cells)
    s1_cite = None
    if a.s1_at_survey_k:
        region, s1_cite = survey_region()
        designs = at_survey_k(designs, region)
    runner = pilot_runner_class()(coin_role=SVS.PILOT_ROLE, side_rules=dict(b["parts"]["runner"]["params"]["side_rules"]),
                                  source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    seed, _ = SVS.pilot_coin()
    stop_identity = None
    cite = b["parts"]["space"]["params"].get("stops")
    if cite is not None:
        from extended import resolution_range as RNG
        from extended import survey_route as SR

        ref = SP.load_stops(cite)

        def stop_identity(w: Any) -> None:
            RNG.check_stop_identity(ref, w.hist.days, SR.trailing(w.hist, day_kinds=w.day_kinds, cal=w.cal))
            print(json.dumps({"stop_identity": "holds", "days": len(ref.days)}), flush=True)
    timers = FP.Timers()
    timers.wrap_named()
    t0 = time.perf_counter()
    try:
        rows, info = measure(runner, build_schedule, designs, prot,
                             starts_of=lambda p: len(RD.starts_of(runner.world.dates, p)),
                             peak=lambda: procmem.working_set_mb(peak=True), timers=timers,
                             now=lambda: procmem.private_mb(), now_peak=lambda: procmem.private_mb(peak=True),
                             rates=rates, stop_identity=stop_identity)
    except PilotRefused as e:
        print(json.dumps({"refused": str(e)}), flush=True)
        return 1
    finally:
        timers.undo()
    if info["cells"] and info["baselines"]["starts"] != pf["plan"]["baselines"]["starts"]:
        print(json.dumps({"refused": "the world's starts are not the search calendar's",
                          "world": info["baselines"]["starts"], "calendar": pf["plan"]["baselines"]["starts"]}),
              flush=True)
        return 1
    rows += machine_rows(rows, FP.machine(), SPL.worker_count, SPL.worker_count_staggered, tuple(designs))
    for line in (call_line(g) for g in _by_label(rows, ("machine",))):
        FP.print_line(line)
    rows.append(dict(kind="run", label="pilot", metric="wall_s", value=float(time.perf_counter() - t0)))
    bad = row_problems(rows)
    if bad:
        print(json.dumps({"refused": "REFUSED: rows outside the closed list", "rows": bad[:20]}), flush=True)
        return 1
    params = {"task": TASK, "draft": FP.DRAFT, "control_source": R10_MANIFEST,
              "control_design_id": SS.design_id(control),
              "cells": {c: {"design_id": SS.design_id(d),
                            "changes": CHANGES[c] + (f"; {S1_SURVEY_CHANGE}" if s1_cite else "")}
                        for c, d in designs.items()},
              "stride": int(a.stride), "result": a.result, "plan": info, "timers": timers.wrapped,
              "timers_missing": timers.missing}
    if s1_cite is not None:
        params["s1"] = s1_cite
    bad = param_problems(params)
    if bad:
        print(json.dumps({"refused": "REFUSED: parameters outside the closed list", "keys": bad[:20]}), flush=True)
        return 1
    df = pd.DataFrame(rows, columns=["kind", "label", "metric", "value"])
    RES.write_result(df, a.result, script="scripts/q297_pilot.py", seed=int(seed), parameters=params,
                     description="Q-297a: the combined survey's per-unit cost pilot (one cell each of per-phase w, the "
                                 "daily loss limit, A17, rl3 and a five-session schedule beside r10's design); "
                                 "cost rows only, no outcome read")
    print(json.dumps({"written": a.result, "rows": len(df)}), flush=True)
    return 0


def _by_label(rows: Sequence[Mapping[str, Any]], kinds: Sequence[str]) -> list[list[Mapping[str, Any]]]:
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for r in rows:
        if r["kind"] in kinds:
            groups.setdefault(str(r["label"]), []).append(r)
    return list(groups.values())


if __name__ == "__main__":
    sys.exit(main())

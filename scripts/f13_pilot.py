"""Q-247 item 1 (E-339 (4), E-333, E-326): F-13's runtime pilot -- **built by Q-247, not run by it** (heavy: the
search years' bars and the race; the lead's, under `run.lock`, through `scripts/pc_chain.py`, from a clean checkout).

    python scripts/f13_pilot.py --preflight                 # the refusals that need no bars, then exit (light)
    python scripts/f13_pilot.py [--deciding-stride 1] [--screen-thin 1] [--result f13_pilot_cost_<run>]
                                                            # the measurement (heavy; a clean run only)

**The pilot's own time** (Q-275, the re-read's n-4): since Q-273 part 2 the deciding-size part (the design arm, its
real path and the baselines) runs again at the **re-read size**, the finalists' re-read seeds a start against the
deciding size's (`reread_multiplier_text`: the multiplier read from the block, in `--help`'s epilog, read for `--help` only), on the same strided
starts -- so that part costs about that multiple of the deciding part's seconds. `--deciding-stride S` divides both
by about S (every S-th start); the memory rows read at a strided re-read say so (`MEASURED`). Before the first
measured run the pilot prints one `pilot-plan:` line (`plan`): each size's seeds, starts and units at this run's
stride and thinning, and `reread_over_deciding`; the result's parameters keep it. **The rows written** are a closed
list (`ROWS_ALLOWED`, Q-275 n-6): seconds, counts, memory and the screen run's bytes, **no outcome statistic of any run** (Q-276 r-5: a call's wall
seconds and in-call memory, the re-read size's among them, depend weakly on its trade counts and on how long its accounts
survive, which the coin draws set; they are written as a cost, never read as an outcome, and rank no design). The
limit covers the result's rows, the log's `pilot-call:` lines (`call_line`) and the plan's and the parameters' keys
(`param_problems`); other values are reviewed, not guarded.

**Reported as it goes** (Q-264 round 9 (1)): every timed call prints its rows as one JSON line (`pilot-call:`,
`call_line`) the moment it ends -- its wall, parts, units, seeds, starts, per-unit seconds and the process's peak
memory -- in the order the calls are measured, so a pilot stopped part-way leaves every finished call's cost in its
log. The result file's rows are the same rows, written at the end (the red team's m-1 relabelled those read at the
measured sizes, below); its parameters record `screen_thin` beside `deciding_stride`.

**Bounding the pilot's own time** (Q-264 round 9 (4); fixed here before any run, never chosen after a reading):
`--deciding-stride S` reads the deciding size on every S-th start, and `--screen-thin K` the screen on every K-th of
the declared screen's starts (its stride times K, its offset kept); both 1 by default, the declared sizes. Each
reads the same per-unit cost on fewer starts (a uniform stride over the block keeps the horizons' mix), and the
projection (`project`) still multiplies it by **the declared sizes' units** (`protocols(b, 1, 1)`). The peak memory is
then read at the thinned sizes: a design run's retained bytes grow with its units (its positions, `sizes_of_run`), so
a full-size worker's peak is the thinned one plus that growth. **So labelled** (Q-264 round 9, the red team's m-1):
the rows read at the measured sizes -- the peak a worker, E-320 (4)'s worker count `w_e` and the one less, and the
record bytes -- carry `MEASURED` in their labels, in the result file and in their `pilot-call:` lines (printed once
the projection is made, `summary_lines`); and the projection always reports T at 1 and 2 workers beside `w_e`
(`REPORTED_WORKERS`), the counts that hold whatever a full-size worker's peak is.

**The stop reference** (Q-264 round 5): the space part cites the map's clean run's `results/f13_stop_reference.csv`
(`stops`, beside `resolution`); the preflight reads it from that file and no bar; the measurement, right after its
world's load, holds it equal to the route's trailing ranges on the bars day for day
(`resolution_range.check_stop_identity`) and refuses (exit 1, nothing written) on any difference.

**The plateau's steppable levers** (Q-264 round 6, the fix check's n-3): the preflight reports, for each candidate
drawn, which tested levers the declared plateau rule can step on the resolved space by the space alone
(`survey_parts.steppable_report`, `plateau.steppable`: section 7's steps, one sixteenth of a real lever's static range;
S1 is expected `ALL_REFUSED` throughout, section 7), printed in its JSON line and kept in the result's parameters --
a design fact, no reading.

**What it measures** (and nothing else): the wall-clock cost of F-13's reading call on **one declared design**, at the
**screen size** and at the **deciding size** of the draft's survey-spec block (read from
`prereg/DRAFT_F-13_topstep_survey.md`, never typed here), by part --

- `load`: the design's route table and its preparation (`survey_route.build`, `survey_runner.prepare`);
- `draw`: the per-trade coin draws of the race (`survey_route.AccountingDraw.__call__`, the vendored `TierSizedDraw`
  under the route's accounting);
- `walk`: the race's walk of the accounts (`survey_runner.run_unit`, `survey_route.route_simulate`,
  `survey_replay.simulate`), the draws excluded;
- `book`: the journey's books beside the reading (`survey_reading.positions_of`, `news_log`, `realised_counts`,
  `survey_parts.news_add`);
- `read`: the per-unit rows and matrices (`survey_reading.unit_rows`, `matrices`);
- `setup` (Q-273 (2)): each replay lane's own setup -- the vendored `SharedDayDraws` built over its window with its
  checks (`survey_replay.draws_for_window`) and the declared out-of-room cache filled (`causal_offered`); before
  Q-273 inside `walk`;
- `other`: the call's wall less the six (the timers are exclusive: a nested part's time is its own, never its
  caller's) --

for the design arm (`design_run`), its real path (`real_path`, forced), the four baselines (`baseline_arms`) -- at
the screen, the deciding and (Q-273 part 2) the re-read size (`SIZES`) -- the table report (`table_keys`) and the
prune's report (`prune_report`); the world's load apart (`world`); **the peak memory of the process**
(`procmem.working_set_mb(peak=True)`: a survey worker is one such process, its own world loaded); the pickled and
compressed size of one design run, with and without its positions (the checkpoint journal's record); and **the
projected wall-clock T** (`project`) of the screen, the deciding reads, the re-reads, the plateau and the finalists'
stress arms at 1 and 2 workers, at E-320 (4)'s count (`survey_parallel.worker_count`, **the count of record**) and at
that count less one (the survey's own process holds a world too). **Q-273 (3), part 2 (the red team's B-1)**: the
process's private commit after each call and its peak (`private_mb`, `private_peak_mb`; `procmem.private_mb`), the
steady memory a worker the largest commit after every call (`steady_gb`), and the count read on it with the world
loads staggered (`survey_parallel.worker_count_staggered`) printed beside the count of record, labelled
`EXPLORATORY` -- not E-320 (4)'s, no T at it -- until a decision row adopts it. **Q-273 (4), part 2 (B-2)**: the
plateau's design reads a candidate counted from the declared space (`plateau_counts`, the pre-flight's, no bar); the
projection's plateau term at the space's bound (`space_bound`), so T stays an upper bound, and T at the Sobol
designs' mean beside, labelled `ESTIMATE`. It reads no outcome: no composite, no lift, no pass rate, no limit --
only seconds, bytes and counts. **It checks the wrapped path first**
(the red team's m-2, `wrapped_identity`): under a pin every survey run goes through `survey_parallel.CachedRunner`
and its journal, so on the declared design at the screen size the inner deferral forced, the stripped run's pickle,
the wrapped run and its deferral, and the same replayed from a journal (in a temporary folder) must equal the inner
runner's values byte for byte; any difference refuses (exit 1, nothing written). It writes
`results/f13_pilot_cost.csv` (or the run's own name, `--result`, Q-273 part 2: m-1, a rerun's result never the one
before, refused by the pre-flight when it exists) with its manifest (`extended.results.write_result`, which refuses
outside a clean run) and **no survey result**.

**The declared design** (fixed here, before any run): the first, in order, of the Sobol points of F-13's declared
space (the block's `parts.space.params`) drawn by `search_space.Sampler` at the pilot's own seed
(`survey_seeds.pilot_coin`, role `survey_topstep_pilot`, part SV-P, its value in `survey_seeds.ROLES`) on a ledger of
its own, whose table report passes the declared gate's table check (`survey_parts.make_gate` at the block's pair cap)
-- a design the survey would read, not one it drops at the table. **The candidate list grows by one declared rule**
(Q-263 (5)): `PILOT_DESIGNS_MAX` points are drawn at once and read in their order, in blocks of `PILOT_DESIGNS`, the
next block read only when no point of the earlier ones passes, the first passing point the design; nothing else adds
or skips a candidate. Each point read is timed (the screen's per-design table cost) and **its table refusal printed
and recorded** (`table_reasons`: the gate's reason text, which carries counts and shares only, or None when it
passes): one JSON line a candidate in the log (`pilot-table:`), and the list in the result's parameters. None of the
`PILOT_DESIGNS_MAX` passing: the pilot refuses (exit 1), writing nothing, its refusal counting the reasons.

**The m-2 check runs after every timed call** (the Q-247 fix check's f-6): the process's peak memory is a high-water
mark, so a check run between the timed calls would raise every later call's reported peak (and E-320 (4)'s worker
count read from it); it runs once all are timed, before anything is written, its own peak before and after recorded
beside (`check`, `wrapped_identity`, `peak_mb_before` / `peak_mb_after`), never in a `peak_mb` row. **It also checks the
journal record's classes** (f-5): every class the stripped run's pickle names must import by its module name in a
fresh interpreter with the vendored tree on its path (as a resumed survey unpickles a record before its world loads),
and none may live in a script loaded by its path (`_s2x_*`, `_survey_*`).

**Its draws** are the pilot role's (`survey_seeds.pilot_coin`): never the survey's coin role, never a held-out year;
the protocol's seed indices are the block's (the screen's and the deciding size's), read under the pilot's seed.
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import os
import pickle
import re
import sys
import time
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-247"
#: Q-264 round 9 (m-1): the label suffix of a row read at the measured (possibly thinned or strided) sizes
MEASURED = "at_measured_sizes"
#: Q-264 round 9 (m-1): the worker counts the projection always reports, beside E-320 (4)'s `w_e`
REPORTED_WORKERS = (1, 2)
RESULT = "f13_pilot_cost"
#: Q-273 part 2 (m-1): a pilot run's result name -- `RESULT`, or `RESULT` and a suffix of its own for a rerun
RESULT_NAME = re.compile(re.escape(RESULT) + r"(_[a-z0-9]+)?")
DRAFT = "prereg/DRAFT_F-13_topstep_survey.md"
#: the declared design's candidates (the module docstring): read in blocks of `PILOT_DESIGNS`, in Sobol order, at
#: most `PILOT_DESIGNS_MAX` in all (Q-263 (5)); the first passing the table gate is the design
PILOT_DESIGNS = 8
PILOT_DESIGNS_MAX = 64
#: f-5: module names of scripts loaded by their path -- never importable by name in a fresh interpreter
BYPATH_PREFIXES = ("_s2x_", "_survey_")
#: the inputs the run reads (no bar is opened by the pre-flight; the licensed data's junctions are run_clean's)
INPUTS = ("results/h2_overnight_flags.csv", "config/calendar_early_closes.csv", "results/search_calendar.csv",
          "results/h4_registered_constants.csv", "vendor/stage2/results/stop_band.csv", DRAFT)
#: the parts the timers wrap: (module, attribute, part); a class attribute as "Class.attr"
STAGES = (("extended.survey_route", "build", "load"), ("extended.survey_runner", "prepare", "load"),
          ("extended.survey_route", "AccountingDraw.__call__", "draw"),
          ("extended.survey_runner", "run_unit", "walk"), ("extended.survey_route", "route_simulate", "walk"),
          ("extended.survey_replay", "simulate", "walk"),
          ("extended.survey_reading", "positions_of", "book"), ("extended.survey_reading", "news_log", "book"),
          ("extended.survey_reading", "realised_counts", "book"), ("extended.survey_parts", "news_add", "book"),
          ("extended.survey_reading", "unit_rows", "read"), ("extended.survey_reading", "matrices", "read"),
          # Q-273 (2): each replay lane's own setup -- the vendored `SharedDayDraws` built over its window and checked,
          # and the declared out-of-room cache filled -- timed apart (it sat inside `walk`): the ceiling of what any
          # sharing of the day draws across a start's lanes could save
          ("extended.survey_replay", "draws_for_window", "setup"),
          ("extended.survey_replay", "causal_offered", "setup"))
PARTS = ("load", "draw", "walk", "book", "read", "setup")


class PilotRefused(RuntimeError):
    """The pilot cannot measure what it declares (exit 1, nothing written)."""


# ------------------------------------------------------------------------------------------------ the timers


class Timers:
    """Exclusive timers on module functions (the module docstring): `wrap` replaces an attribute by a timed one,
    `undo` restores every one; a nested timed call's seconds are its own part's, never its caller's."""

    def __init__(self, clock: Callable[[], float] = time.perf_counter) -> None:
        self.clock = clock
        self.secs: dict[str, float] = defaultdict(float)
        self.calls: dict[str, int] = defaultdict(int)
        self.wrapped: list[str] = []
        self.missing: list[str] = []
        self._stack: list[list[Any]] = []
        self._undo: list[tuple[Any, str, Any]] = []

    def wrap(self, owner: Any, attr: str, part: str, name: str | None = None) -> None:
        orig = getattr(owner, attr)
        timers = self

        @functools.wraps(orig)
        def timed(*a: Any, **k: Any) -> Any:
            return timers._run(part, orig, a, k)

        setattr(owner, attr, timed)
        self._undo.append((owner, attr, orig))
        self.wrapped.append(f"{name or attr}:{part}")

    def wrap_named(self, stages: Sequence[tuple[str, str, str]] = STAGES) -> None:
        import importlib

        for mod, attr, part in stages:
            try:
                owner: Any = importlib.import_module(mod)
                *path, last = attr.split(".")
                for p in path:
                    owner = getattr(owner, p)
                getattr(owner, last)
            except (ImportError, AttributeError):
                self.missing.append(f"{mod}.{attr}")
                continue
            self.wrap(owner, last, part, f"{mod}.{attr}")

    def _run(self, part: str, fn: Callable[..., Any], a: tuple, k: dict) -> Any:
        t0 = self.clock()
        self._stack.append([part, 0.0])
        try:
            return fn(*a, **k)
        finally:
            _, child = self._stack.pop()
            el = self.clock() - t0
            self.secs[part] += el - child
            self.calls[part] += 1
            if self._stack:
                self._stack[-1][1] += el

    def reset(self) -> None:
        self.secs.clear()
        self.calls.clear()

    def undo(self) -> None:
        while self._undo:
            owner, attr, orig = self._undo.pop()
            setattr(owner, attr, orig)


#: Q-264 round 9 (1): the prefix of the line each timed call prints the moment it ends (`call_line`)
CALL_LINE = "pilot-call: "


def call_line(rows: Sequence[Mapping[str, Any]]) -> str:
    """Q-264 round 9 (1): one timed call's rows as one log line -- `CALL_LINE` and a JSON object of the call's label
    and every metric of its rows (its wall, parts, units, seeds, starts, per-unit seconds and the process's peak
    memory), the very values its rows carry into the result file."""
    labels = {str(r["label"]) for r in rows}
    if len(labels) != 1:
        raise PilotRefused(f"a call line reads one call's rows, got the labels {sorted(labels)}")
    bad = row_problems(rows)                                 # Q-276 (r-4): the log is held to the result's closed list
    if bad:
        raise PilotRefused(f"REFUSED (Q-276, r-4): a log line of rows outside the closed list: {bad[:5]}")
    body = {"label": labels.pop(), **{str(r["metric"]): float(r["value"]) for r in rows}}
    return CALL_LINE + json.dumps(body, sort_keys=True)


def print_line(line: str) -> None:
    """The log's writer: one line, flushed at once (a pilot stopped part-way keeps every line printed before)."""
    print(line, flush=True)


#: Q-275 (the re-read's n-3): the in-call commit sampler's interval, seconds (fixed here, before any run): one reading
#: of the process's counters (`procmem.private_mb`, microseconds) every interval, beside a call of seconds to minutes
SAMPLE_S = 0.05


class CommitSampler:
    """Q-275 (n-3): the process's private commit **sampled during a call** (`read`, every `interval` seconds, on a
    thread of its own, and once more on leaving), its largest reading kept (`peak`) and the readings counted
    (`samples`) -- the call's in-call high-water mark, which a reading after the call misses when the call frees its
    temporaries before it returns. A lower bound of the true in-call peak (a spike between two readings is missed);
    `timed_call` makes it exact when the process's own high-water mark rose inside the call."""

    def __init__(self, read: Callable[[], float], interval: float = SAMPLE_S) -> None:
        import threading

        if not (isinstance(interval, (int, float)) and math.isfinite(interval) and interval > 0):
            raise PilotRefused(f"the sampler's interval is a positive number of seconds, got {interval!r}")
        self.read, self.interval = read, float(interval)
        self.peak, self.samples = float("-inf"), 0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="f13-pilot-commit-sampler", daemon=True)

    def _take(self) -> None:
        try:                                                 # a failed reading is a missing one (NaN), never a crash
            v = float(self.read())
        except Exception:                                    # noqa: BLE001
            v = float("nan")
        if math.isfinite(v):
            self.peak = max(self.peak, v)
        self.samples += 1

    def _run(self) -> None:
        while True:
            self._take()
            if self._stop.wait(self.interval):
                return

    def __enter__(self) -> "CommitSampler":
        self._thread.start()
        return self

    def __exit__(self, *exc: Any) -> None:
        self._stop.set()
        self._thread.join()
        self._take()


def timed_call(timers: Timers, fn: Callable[[], Any], *, label: str, units: int, seeds: int, starts: int,
               peak: Callable[[], float], emit: Callable[[str], None] | None = print_line,
               now: Callable[[], float] | None = None, now_peak: Callable[[], float] | None = None,
               sample_s: float | None = SAMPLE_S) -> tuple[Any, list[dict[str, Any]]]:
    """One measured call: its wall, each part's exclusive seconds, `other` the rest, per unit where units > 0, the
    process's peak memory after it (`peak_mb`, the working set's high-water mark: E-320 (4)'s reading) and, with `now`
    (Q-273 (3); part 2, the red team's B-1), the process's **private commit** after it (`private_mb`,
    `procmem.private_mb`: what the process has committed once the call is done, resident or not -- a working set is
    trimmed under memory pressure, the commit is not) and with `now_peak` the commit's high-water mark
    (`private_peak_mb`) -- as (value, rows), each row (kind, label, metric, value). **Reported as it goes** (Q-264
    round 9 (1)): the rows are handed to `emit` as one line (`call_line`) the moment the call ends, before `timed_call`
    returns, so a pilot stopped part-way leaves every finished call's cost in its log, in the order the calls were
    measured; `emit=None` prints nothing.

    **The in-call peak** (Q-275, the re-read's n-3): with `now`, the private commit is also sampled **during** the call
    (`CommitSampler`, every `sample_s` seconds; `sample_s=None` samples nothing) and the call's in-call peak written
    (`call_peak_private_mb`): the largest of the samples and the reading after the call; and, when `now_peak` (the
    process's commit high-water mark, monotone) **rose inside the call**, that mark itself -- then exactly the call's
    own peak (`call_peak_exact` 1), else the samples' lower bound (0); `call_peak_samples` the readings taken."""
    timers.reset()
    hw0 = float(now_peak()) if (now is not None and now_peak is not None) else float("nan")
    sampler = CommitSampler(now, sample_s) if (now is not None and sample_s is not None) else None
    if sampler is not None:
        sampler.__enter__()
    try:
        t0 = timers.clock()
        value = fn()
        wall = timers.clock() - t0
    finally:
        if sampler is not None:
            sampler.__exit__(None, None, None)
    parts = {p: float(timers.secs.get(p, 0.0)) for p in PARTS}
    rows = [("call", label, "wall_s", wall), ("call", label, "units", units), ("call", label, "seeds", seeds),
            ("call", label, "starts", starts)]
    rows += [("call", label, f"{p}_s", s) for p, s in parts.items()]
    rows.append(("call", label, "other_s", max(0.0, wall - sum(parts.values()))))
    if units > 0:
        rows.append(("call", label, "per_unit_s", wall / units))
    rows.append(("call", label, "peak_mb", float(peak())))
    after = float(now()) if now is not None else float("nan")
    hw1 = float(now_peak()) if now_peak is not None else float("nan")
    if now is not None:
        rows.append(("call", label, "private_mb", after))
    if now_peak is not None:
        rows.append(("call", label, "private_peak_mb", hw1))
    if now is not None:                                      # Q-275 (n-3): the call's own in-call peak
        got = [x for x in (after, sampler.peak if sampler is not None else float("nan")) if math.isfinite(x)]
        exact = math.isfinite(hw0) and math.isfinite(hw1) and hw1 > hw0
        in_call = max(got + ([hw1] if exact else [])) if (got or exact) else float("nan")
        rows += [("call", label, "call_peak_private_mb", in_call),
                 ("call", label, "call_peak_exact", 1.0 if exact else 0.0),
                 ("call", label, "call_peak_samples", float(sampler.samples if sampler is not None else 0))]
    out = [dict(kind=k, label=lb, metric=m, value=float(v)) for k, lb, m, v in rows]
    if emit is not None:
        emit(call_line(out))
    return value, out


# ------------------------------------------------------------------------------------------------ the declaration


def block(root: Path = ROOT) -> dict[str, Any]:
    """The draft's survey-spec block (`survey._block`), the sizes' and parts' one source."""
    from extended import survey as SV

    return SV._block((Path(root) / DRAFT).read_bytes())


def sizes(b: Mapping[str, Any]) -> dict[str, Any]:
    """The survey's declared sizes from the block (never typed here): the counts `project` multiplies."""
    from extended import survey_parts as SP

    rounds, scr = b["rounds"], b["screen"]
    screen_rounds = sum(1 for r in scr["roles"] if str(r).startswith("round-"))
    out = {"survey": int(b["survey"]["n"]), "rounds": int(rounds["count"]), "batch": int(rounds.get("batch", 0)),
           "screen_rounds": screen_rounds, "promote": int(scr["promote"]),
           "screen_seeds": len(scr["seeds"]), "screen_stride": int(scr["start_stride"]),
           "deciding_seeds": len(b["protocol"]["seeds"]), "candidates": int(b["finalists"]["candidates"]),
           "twins": int(b["finalists"]["candidates"]), "reread_seeds": len(b["finalists"]["reread_seeds"]),
           "plateau_seeds": len(b["plateau"]["seeds"]), "k_max": int(SP.K_MAX_DECLARED), "stop_after": None,
           "deciding_stride": 1, "deciding_offset": 0}
    if "grid" in b:                     # Q-290 (text 3's head item 14): the grid's cells, its stop, the protocol stride
        from extended import survey_grid as SG

        g = SG.pilot_sizes(b)
        if g["grid_cells"] != out["survey"]:
            raise PilotRefused(f"the grid's {g['grid_cells']} cells are not the survey's n {out['survey']}")
        out.update(stop_after=g["stop_after"], deciding_stride=g["deciding_stride"],
                   deciding_offset=g["deciding_offset"], k_max=g["k_max_grid"])
    return out


def protocols(b: Mapping[str, Any], deciding_stride: int = 1, screen_thin: int = 1) -> dict[str, Any]:
    """The screen's, the deciding size's and **the re-read size's** (Q-273 part 2, the red team's B-1: the finalists'
    re-read seeds, every call size measured) protocols of the block (the measure and blocks the block's). `screen_thin`
    K (Q-264 round 9 (4)) reads every K-th of the declared screen's starts (its stride times K, its offset), and
    `deciding_stride` the deciding and re-read sizes' stride -- each only to bound the pilot's own time (the module
    docstring); 1 and 1 are the declared sizes."""
    from extended import search_space as SS

    if int(deciding_stride) < 1 or int(screen_thin) < 1:
        raise PilotRefused(f"the deciding stride and the screen thinning are at least 1, got {deciding_stride}, "
                           f"{screen_thin}")
    p = b["protocol"]
    blocks = tuple(tuple(str(x) for x in bl) for bl in p["blocks"])
    scr = b["screen"]
    base = int(p.get("start_stride", 1))                 # Q-290: text 3's declared stride, the pilot's on top of it
    off = int(p.get("start_offset", 0))
    return {"screen": SS.Protocol(p["measure"], blocks, tuple(int(s) for s in scr["seeds"]), int(p["horizon"]),
                                  start_stride=int(scr["start_stride"]) * int(screen_thin),
                                  start_offset=int(scr["start_offset"])),
            "deciding": SS.Protocol(p["measure"], blocks, tuple(int(s) for s in p["seeds"]), int(p["horizon"]),
                                    start_stride=base * int(deciding_stride), start_offset=off),
            "reread": SS.Protocol(p["measure"], blocks, tuple(int(s) for s in b["finalists"]["reread_seeds"]),
                                  int(p["horizon"]), start_stride=base * int(deciding_stride), start_offset=off)}


#: Q-275 (n-4): the prefix of the line stating the pilot's own units by size, printed before the first measured run
PLAN_LINE = "pilot-plan: "


def reread_multiplier_text(b: Mapping[str, Any] | None = None) -> str:
    """Q-275 (the re-read's n-4): the `--deciding-stride` help's sentence on the re-read size -- the multiplier read
    from the draft's block (the finalists' re-read seeds against the deciding size's, never typed here), or, where the
    block does not read, the same sentence without the numbers."""
    try:
        sz = sizes(block() if b is None else b)
        r, d = int(sz["reread_seeds"]), int(sz["deciding_seeds"])
        n = f"{r} seeds a start against the deciding size's {d}: {r / d:g} times its units"
    except Exception:                                        # noqa: BLE001 -- the help never fails on the block
        n = "the finalists' re-read seeds a start against the deciding size's"
    return (f"the pilot's re-read-size calls (design, real path, baselines; Q-273 part 2) read {n}, on the deciding "
            "size's starts; this stride S reads every S-th start for both, so it divides both parts' units, and "
            "their seconds, by about S (the pilot's own time only: the projection counts the declared sizes' units)")


def plan(prot: Mapping[str, Any], starts_of: Callable[[Any], int]) -> dict[str, Any]:
    """Q-275 (the re-read's n-4): the pilot's own measured units by size (`SIZES`: seeds times starts at the run's
    stride and thinning, `starts_of` the world's) and the re-read part's multiplier over the deciding part's
    (`reread_over_deciding`, its units over the deciding size's; both on the same strided starts, so the ratio is the
    seeds'). Printed as one `pilot-plan:` line before the first measured run and kept in the result's parameters."""
    by = {}
    for size in SIZES:
        n_st, n_se = int(starts_of(prot[size])), len(prot[size].seeds)
        by[size] = {"starts": n_st, "seeds": n_se, "units": n_st * n_se,
                    "start_stride": int(getattr(prot[size], "starts", (1, 0))[0])}
    dec = by["deciding"]["units"]
    return {"sizes": by, "units": sum(v["units"] for v in by.values()),
            "reread_over_deciding": (by["reread"]["units"] / dec) if dec else float("nan")}


def designs(space: Any, seed: int, n: int = PILOT_DESIGNS) -> list[dict[str, Any]]:
    """The declared design's candidates (the module docstring), in order."""
    sys.path.insert(0, str(ROOT / "identity"))
    import screen_identity as SI

    return list(SI.sample_designs(space, int(n), int(seed)))


def result_paths(name: str, results_dir: Path | None = None) -> tuple[Path, Path]:
    """Q-273 part 2 (the red team's m-1): the result file a run named `name` writes and its manifest -- the paths
    `extended.results.write_result` refuses to overwrite (`<results>/<name>.csv`, `<...>.csv.manifest.json`). The name
    is `RESULT` or `RESULT_<suffix>` (`RESULT_NAME`), a rerun's own (each committed manifest is then declared by its
    exact path in `tests/test_f13_draft.py`'s `MANIFEST_USES`, under its decision row, never by a pattern)."""
    from extended import RESULTS_DIR

    if not isinstance(name, str) or RESULT_NAME.fullmatch(name) is None:
        raise PilotRefused(f"REFUSED: a pilot's result is named {RESULT!r} or {RESULT!r}_<suffix> (lower case and "
                           f"digits), got {name!r}")
    csv = Path(results_dir if results_dir is not None else RESULTS_DIR) / f"{name}.csv"
    return csv, csv.with_name(csv.name + ".manifest.json")


def route_spaces(designs: Sequence[Mapping[str, Any]], build: Callable[[Mapping[str, int]], Any] | None = None
                 ) -> list[Any]:
    """Q-273 part 2: each design's route space (`survey_parts.route_space` of its slots, `slots_of`), **built once a
    slot set** (`slots_key`) and shared by every design naming that set, as the survey's own schedule builder shares it
    (`survey_parts.make_schedule`). Exact: `route_space` is a function of its slots and of the tables it reads, which
    nothing changes inside one pre-flight; the key is the slots **in their order** (`from_lever_space` makes its slot
    dimensions in that order), so a build is served only to a design whose call would have been the same call. Until
    Q-273 part 2 the pre-flight built it once a design (64 builds of one space: most of its CPU seconds, E-365)."""
    from extended import survey_parts as SP

    build = SP.route_space if build is None else build
    cache: dict[Any, Any] = {}
    out = []
    for d in designs:
        slots = SP.slots_of(d)
        key = slots_key(slots)
        if key not in cache:
            cache[key] = build(slots)
        out.append(cache[key])
    return out


def slots_key(slots: Mapping[str, Any]) -> tuple[tuple[Any, Any], ...]:
    """A slot set's key for `route_spaces`: every session with its count, **in the slots' order**, the values as given
    (no conversion) -- two keys equal only when `route_space` would be called with equal arguments, order included."""
    return tuple((k, v) for k, v in dict(slots).items())


def preflight(root: Path = ROOT, result: str = RESULT) -> dict[str, Any]:
    """Every refusal that needs no bars (Q-245 (d)), in order: **the run's result not yet written** (Q-273 part 2, the
    red team's m-1: `result_paths(result)`, refused in seconds rather than by `write_result` after the heavy run), the
    draft's block, every timed part present, S1 supplied,
    the base job's draws through the replay's construction on a synthetic window with no trade and on a timed one
    (`survey_runner.window_check`, Q-264 round 8), the space at the block's
    parameters, the gate at its pair cap, the schedule builder, the runner at the pilot's role and the block's side
    rules, the pilot's seed, the candidates drawn and each one's job built, the inputs on disk. `{"preflight": "Q-247",
    "holds": bool, "why": [...]}`."""
    from extended import lever_space as LS
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    t0, c0 = time.perf_counter(), time.process_time()
    out: dict[str, Any] = {"preflight": TASK, "holds": False, "why": []}

    def done() -> dict[str, Any]:                            # Q-273 (6): the process's CPU seconds beside the wall's
        out.update(holds=not out["why"], seconds=round(time.perf_counter() - t0, 1),
                   cpu_seconds=round(time.process_time() - c0, 1))
        return out

    try:                                                     # Q-273 part 2 (m-1): never a heavy run to a refused write
        written = [str(x) for x in result_paths(result) if x.exists()]
    except PilotRefused as e:
        out["why"].append(str(e))
        return done()
    if written:
        out["why"].append(f"REFUSED (Q-273 part 2, m-1): the result {result!r} exists ({written}): a result is never "
                          "overwritten; give this run its own name (--result)")
        return done()
    try:
        b = block(root)
        out["sizes"] = sizes(b)
        protocols(b)
    except Exception as e:                                   # noqa: BLE001 -- a refusal is reported, never passed
        out["why"].append(f"REFUSED: the draft's survey-spec block: {type(e).__name__}: {e}")
        return done()
    tm = Timers()
    tm.wrap_named()
    tm.undo()
    if tm.missing:                                           # a renamed function would leave its part at zero
        out["why"].append(f"REFUSED: the timers' parts not found in the code: {tm.missing}")
        return done()
    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        out["why"].append(f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); results/s1_range.csv "
                          "is git-ignored (E-245): run_clean.py --supply puts S1's reading in place")
        return done()
    try:                                                     # Q-264 round 8: the replay's draws on a window with no
        bad = RN.window_check(RN.base_job(seed=int(SVS.pilot_coin()[0]), bankroll=1e6))   # trade, and a timed one
    except Exception as e:                                   # noqa: BLE001
        bad = [f"{type(e).__name__}: {e}"]
    if bad:
        out["why"].append(f"REFUSED (Q-264 round 8): the base job's draws on the replay's synthetic windows: {bad}"[:600])
        return done()
    parts = b["parts"]
    side_rules = dict(parts["runner"]["params"]["side_rules"])
    params = {"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}}
    try:
        space = SP.make_space(**parts["space"]["params"])
        SP.make_gate(pair_cap=float(parts["gate"]["params"]["pair_cap"]))
        SP.make_schedule()
        SP.make_runner(coin_role=SVS.PILOT_ROLE, side_rules=side_rules, source_params=params)
        seed, _ = SVS.pilot_coin()
        cands = designs(space, int(seed), PILOT_DESIGNS_MAX)
        base = RN.base_job(seed=int(seed), bankroll=1e6)
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the space, the gate, the runner, the seed or the designs: {type(e).__name__}: {e}")
        return done()
    try:                                                     # Q-273 part 2: one route space a slot set
        rspaces = route_spaces(cands)
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the candidates' route spaces: {type(e).__name__}: {e}"[:400])
        return done()
    for i, (d, rspace) in enumerate(zip(cands, rspaces)):
        try:
            RN.design_job(dict(d), rspace, base=base, side_rules=side_rules, source_params=params)
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: candidate {i}: {type(e).__name__}: {e}"[:400])
    rule = None
    try:                                                     # Q-264 round 6 (n-3): each candidate's steppable levers
        rule = SP.plateau_rule(b["plateau"]["rule"], space, len(b["plateau"]["seeds"]))
        out["steppable"] = SP.steppable_report(space, cands, rule)
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the plateau's steppable levers: {type(e).__name__}: {e}"[:400])
    if rule is not None:
        try:                                                 # Q-273 (4); part 2 (m-2): its own block and label
            out["plateau_counts"] = plateau_counts(space, cands, rule, twins=int(out["sizes"]["twins"]))
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: the plateau's counts (Q-273 (4)): {type(e).__name__}: {e}"[:400])
    missing = [rel for rel in INPUTS if not (Path(root) / rel).is_file()]
    if missing:
        out["why"].append(f"REFUSED: inputs missing in this checkout: {missing}")
    out.update(seed=int(seed), role=SVS.PILOT_ROLE, candidates=len(cands))
    return done()


def plateau_counts(space: Any, designs: Sequence[Mapping[str, Any]], rule: Any, *, twins: int) -> dict[str, Any]:
    """Q-273 (4): the plateau's design reads a candidate can have, from the declared space and the draft's rule only
    (no bar, no reading): for each design, the runs `survey.plateau_step` asks on the plateau's seeds -- the centre,
    its tested neighbours (`plateau.neighbours`) and its categoricals read beside (`plateau.beside_neighbours`), each
    admitted by the space (`space.check`), as `plateau_step` prefetches them -- before the table gate, which can only
    leave fewer (`survey.plateau_gate_first`). `reads_max` and `reads_mean` are over `designs`, the pilot's Sobol
    candidates (a sample of the declared space at the pilot's own seed); the survey's candidates are chosen by their
    readings, so a count over them would be an outcome and is not made. `space_bound`: one plus
    `survey_parts.k_max(space)`, the most any design of the space can have; `declared_bound` one plus the declared
    k_max. **The twins**: at most `twins` (the draft's count, section 6); how many are read depends on which designs
    become candidates -- an outcome -- so no mean is given (and `extended/survey.py` reads none as built)."""
    from extended import plateau as PL
    from extended import survey_parts as SP

    tested, beside = [], []
    for d in designs:
        nbs, _, _ = PL.neighbours(space, dict(d), rule)
        side = PL.beside_neighbours(space, dict(d), rule)
        tested.append(sum(1 for nb, _, _ in nbs if space.check(nb) is None))
        beside.append(sum(1 for nb, _, _ in side if space.check(nb) is None))
    if not tested:
        raise PilotRefused("the plateau's counts read at least one design")
    reads = [1 + a + b for a, b in zip(tested, beside)]
    out = {"designs": len(reads), "reads_max": max(reads), "reads_mean": sum(reads) / len(reads),
           "tested_max": max(tested), "tested_mean": sum(tested) / len(tested), "beside_max": max(beside),
           "beside_mean": sum(beside) / len(beside), "space_bound": 1 + int(SP.k_max(space)),
           "declared_bound": 1 + int(SP.K_MAX_DECLARED), "twins_max": int(twins), "twins_mean": None}
    out["rows"] = {"plateau_reads": {k: float(out[k]) for k in ("designs", "reads_max", "reads_mean", "tested_mean",
                                                                 "beside_mean", "space_bound", "declared_bound")},
                   "twins": {"max": float(twins)}}
    return out


def machine() -> dict[str, Any]:
    """The machine's cores and available memory (`scripts/run_lock.py`'s own reading), None where unreadable -- read
    here, never by the survey's modules (which load no script by path)."""
    from extended import survey_reading as RD

    avail = None
    try:                    # registered before it runs (RD.load_script; the Q-247 fix round)
        rl = RD.load_script(ROOT / "scripts" / "run_lock.py", "_s2x_f13_pilot_run_lock")
        avail = rl.available_gb()
    except Exception:                                       # noqa: BLE001 -- unreadable memory: one worker
        avail = None
    return {"cores": os.cpu_count(), "available_gb": avail}


# ------------------------------------------------------------------------------------------------ the projection


def _get(rows: Sequence[Mapping[str, Any]], label: str, metric: str) -> float:
    for r in rows:
        if r["label"] == label and r["metric"] == metric:
            return float(r["value"])
    raise PilotRefused(f"no measurement {label!r} {metric!r}")


def project(rows: Sequence[Mapping[str, Any]], sz: Mapping[str, Any], *, screen_starts: int, all_starts: int,
            stress_arms: int, workers: Sequence[int], plateau_reads: float | None = None) -> list[dict[str, Any]]:
    """The projected wall-clock T by phase and worker count (section 6's T = c U / w, by part): every survey design
    read at the screen (the survey and the screen rounds) with its table and prune reports; the promotion and the
    deciding rounds at the deciding size; the candidates and their twins re-read on the re-read seeds; the plateau's
    reads on the plateau's seeds, a candidate's count `plateau_reads` (Q-273 (4), part 2: `summary` passes the space's
    bound, `plateau_counts`' `space_bound`; None, the declared bound **1 + k_max**, the centre and its k_max
    neighbours: Q-275, the re-read's n-5), **each its design arm and table only**
    (Q-273 (1): the plateau never reads the real path, `survey.NO_FLOOR_ROLES`, so none is computed for it); the
    stress arms of the candidates at the deciding size; the baselines once a protocol; the world once a worker,
    **staggered** (Q-273 (3): one load at a time, worker k ready after k loads) **and the survey process's own load
    behind the same lock** (Q-275, the re-read's n-5: it can take the lock once, between two workers' loads, making
    every later worker ready one load later), so the work S ends by S / w + W (w + 1) / 2 + W = S / w + W (w + 3) /
    2. Per-unit costs are the pilot's own (the design arm and its real path at the size they were measured; the
    stress arm at the design arm's deciding cost a unit). An upper bound **when `plateau_reads` is a bound** (the
    space's or the declared; never a mean over sampled designs, which `summary` labels an estimate): a design the table
    gate or the prune refuses costs its table only in the survey."""
    d_s = _get(rows, "design:screen", "wall_s") / max(1.0, _get(rows, "design:screen", "units"))
    r_s = _get(rows, "real:screen", "wall_s") / max(1.0, _get(rows, "real:screen", "units"))
    b_s = _get(rows, "baselines:screen", "wall_s") / max(1.0, _get(rows, "baselines:screen", "units"))
    d_d = _get(rows, "design:deciding", "wall_s") / max(1.0, _get(rows, "design:deciding", "units"))
    r_d = _get(rows, "real:deciding", "wall_s") / max(1.0, _get(rows, "real:deciding", "units"))
    b_d = _get(rows, "baselines:deciding", "wall_s") / max(1.0, _get(rows, "baselines:deciding", "units"))
    table = _get(rows, "table:design", "wall_s") + _get(rows, "prune:screen", "wall_s")
    world = _get(rows, "world", "wall_s")
    u_screen = sz["screen_seeds"] * screen_starts
    u_dec = sz["deciding_seeds"] * all_starts
    u_re = sz["reread_seeds"] * all_starts
    u_pl = sz["plateau_seeds"] * all_starts
    per_cand = 1.0 + float(sz["k_max"]) if plateau_reads is None else float(plateau_reads)   # n-5: the centre too
    if not (math.isfinite(per_cand) and per_cand >= 0):
        raise PilotRefused(f"the plateau's reads a candidate are a finite count, got {plateau_reads!r}")
    n_pl = sz["candidates"] * per_cand
    n_screen = sz["survey"] + sz["screen_rounds"] * sz["batch"]
    n_dec_new = (sz["rounds"] - sz["screen_rounds"]) * sz["batch"]
    phases = {                                            # (parallel seconds, readings)
        "screen": (n_screen * (table + u_screen * (d_s + r_s)) + u_screen * b_s, n_screen),
        "deciding": ((sz["promote"] + n_dec_new) * u_dec * (d_d + r_d) + n_dec_new * table + u_dec * b_d,
                     sz["promote"] + n_dec_new),
        "reread": ((sz["candidates"] + sz["twins"]) * u_re * (d_d + r_d) + u_re * b_d, sz["candidates"] + sz["twins"]),
        "plateau": (n_pl * (table + u_pl * d_d) + u_pl * b_d, n_pl),          # Q-273 (1): no real path
        "stress": (sz["candidates"] * stress_arms * u_dec * d_d, sz["candidates"]),
    }
    if sz.get("stop_after") == "screen":                # Q-290 (text 3): the screen stage only -- every later phase 0
        phases = {ph: ((v if ph == "screen" else (0.0, 0))) for ph, v in phases.items()}
    if any(int(w) < 1 for w in workers):
        raise PilotRefused(f"a worker count is at least 1, got {list(workers)}")
    out = []
    for w in sorted({*REPORTED_WORKERS, *(int(w) for w in workers)}):   # m-1: 1 and 2 always, beside w_e
        total = 0.0
        for ph, (secs, n) in phases.items():
            t = secs / max(1, int(w))
            total += t
            out += [dict(kind="projection", label=f"{ph}:w{int(w)}", metric="seconds", value=float(t)),
                    dict(kind="projection", label=f"{ph}:w{int(w)}", metric="readings", value=float(n))]
        total += world * (int(w) + 3) / 2.0                 # Q-273 (3), Q-275 (n-5): staggered, the survey's own load
        #                                                     behind the same lock, worker k ready by (k + 1) W
        out += [dict(kind="projection", label=f"total:w{int(w)}", metric="seconds", value=float(total)),
                dict(kind="projection", label=f"total:w{int(w)}", metric="hours", value=float(total / 3600.0))]
    return out


def sizes_of_run(out: Any) -> list[dict[str, Any]]:
    """One design run's journal record size (`survey_parallel._strip`'s value), pickled and compressed, with and
    without its positions -- at the measured screen size (labelled `MEASURED`, m-1: its positions grow with units)."""
    import dataclasses

    from extended import survey_parallel as SPL

    v = SPL._strip("design_run", out)
    bare = dataclasses.replace(v, positions={})
    rows = []
    for lab, x in ((f"with_positions:{MEASURED}", v), (f"without_positions:{MEASURED}", bare)):
        raw = pickle.dumps(x, protocol=pickle.HIGHEST_PROTOCOL)
        rows += [dict(kind="bytes", label=lab, metric="pickled", value=float(len(raw))),
                 dict(kind="bytes", label=lab, metric="zlib", value=float(len(zlib.compress(raw, 6))))]
    return rows


#: Q-273 part 2 (the red team's B-1): every call size the pilot reads -- the screen, the deciding size and the
#: finalists' re-read -- so the steady memory is read over every size a survey worker runs
SIZES = ("screen", "deciding", "reread")
#: the label prefix of the exploratory rows (B-1): **not** E-320 (4)'s count and not `MEASURED` -- printed beside the
#: count of record until a decision row adopts a staggered count; no T is projected at it
EXPLORATORY = "exploratory_not_e320_4"
#: the label prefix of the plateau's estimate (B-2): T with the plateau's reads at the pilot's Sobol designs' mean --
#: an estimate, not a bound (the survey's candidates are chosen by their readings)
ESTIMATE = "estimate_sobol_mean_not_a_bound"


def steady_gb(rows: Sequence[Mapping[str, Any]]) -> float | None:
    """Q-273 (3), part 2 (the red team's B-1): the steady memory a worker, in GB -- the **largest private commit**
    (`private_mb`, `procmem.private_mb`) after **every** timed call (the world's load is the first: every call is
    after it), at every call size (`SIZES`); None when the rows carry no reading. Never the working set (trimmed under
    memory pressure) and never a subset of the calls (a later, larger call would be missed)."""
    got = [float(r["value"]) for r in rows if r["kind"] == "call" and r["metric"] == "private_mb"]
    got = [x for x in got if math.isfinite(x)]
    return max(got) / 1024.0 if got else None


def in_call_peaks(rows: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    """Q-275 (the re-read's n-3): each call size's in-call peak commit in GB -- the largest `call_peak_private_mb` of
    the calls whose label ends in the size (`SIZES`) -- and `all`, over every call; a size with no finite reading is
    left out (none at all: {})."""
    by: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if r["kind"] != "call" or r["metric"] != "call_peak_private_mb" or not math.isfinite(float(r["value"])):
            continue
        v = float(r["value"]) / 1024.0
        by["all"].append(v)
        size = str(r["label"]).rsplit(":", 1)[-1]
        if size in SIZES:
            by[size].append(v)
    return {k: max(by[k]) for k in (*SIZES, "all") if by.get(k)}


def summary(rows: Sequence[Mapping[str, Any]], sz: Mapping[str, Any], m: Mapping[str, Any], *, screen_starts: int,
            all_starts: int, stress_arms: int, worker_count: Callable[..., int],
            worker_count_staggered: Callable[..., int] | None = None,
            counts: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
    """The projection and the machine's rows (Q-264 round 9, m-1). The peak a worker is the largest call's, read at
    the measured sizes, and so is E-320 (4)'s `w_e = worker_count(peak, available, cores)`: both labelled `MEASURED`,
    **the count of record**. The projection reports T at `REPORTED_WORKERS` (1 and 2), at `w_e` and at one less --
    only there.

    **Q-273 (3), part 2 (the red team's B-1)**: the steady memory a worker (`steady_gb`: the largest private commit
    after every call) and the count read on it with the world loads staggered, `worker_count_staggered(peak, steady,
    available, cores)` with the peak the larger of the working set's and the commit's -- printed beside the count of
    record, labelled `EXPLORATORY` (not E-320 (4)'s, not `MEASURED`), **no T projected at it**, until a decision row
    adopts it. Its transient bound stays a refusal: a refused count is printed and its row NaN.

    **Q-273 (4), part 2 (the red team's B-2)**: the projection's plateau term is read at **the space's bound**
    (`counts["space_bound"]`: one plus `survey_parts.k_max(space)`, the most reads any design of the space can have;
    without `counts`, one plus the declared k_max), so the T rows stay an upper bound; the plateau and the total at the
    Sobol designs' mean (`reads_mean`) are written beside, labelled `ESTIMATE` (an estimate: the survey's candidates are
    chosen by their readings, never a random sample). `counts`' figures are written as `count` rows.

    **Q-275 (the re-read's n-3)**: each call size's in-call peak (`in_call_peak`: the largest `call_peak_private_mb` of
    the calls at that size -- the design arm, its real path, the baselines, and the screen's prune -- and `all`, every
    call's, the world's and the tables' included), in GB, written beside the staggered count under `EXPLORATORY` and
    `MEASURED` (read at the measured, possibly strided, sizes: the re-read's n-4); no count is read on them."""
    peak_gb = max(float(r["value"]) for r in rows if r["metric"] == "peak_mb") / 1024.0
    w_e = int(worker_count(peak_gb, m.get("available_gb"), m.get("cores")))
    ws = {w_e, max(1, w_e - 1)}
    st = steady_gb(rows)
    commit_peaks = [float(r["value"]) for r in rows if r["kind"] == "call" and r["metric"] == "private_peak_mb"]
    commit_peaks = [x for x in commit_peaks if math.isfinite(x)]
    peak_x = max([peak_gb] + [x / 1024.0 for x in commit_peaks])
    w_x = None
    if worker_count_staggered is not None and st is not None:
        try:
            w_x = int(worker_count_staggered(peak_x, st, m.get("available_gb"), m.get("cores")))
        except Exception as e:                               # noqa: BLE001 -- the transient bound's refusal, reported
            print_line(json.dumps({"refused": "the staggered worker count (exploratory)", "why": str(e)}))
    bound = None if counts is None else counts.get("space_bound")
    out = project(rows, sz, screen_starts=screen_starts, all_starts=all_starts, stress_arms=stress_arms,
                  workers=sorted(ws), plateau_reads=bound)
    mean = None if counts is None else counts.get("reads_mean")
    if mean is not None:
        est = project(rows, sz, screen_starts=screen_starts, all_starts=all_starts, stress_arms=stress_arms,
                      workers=sorted(ws), plateau_reads=mean)
        out += [dict(r, label=f"{ESTIMATE}/{r['label']}") for r in est
                if str(r["label"]).startswith(("plateau:", "total:"))]
    out += [dict(kind="machine", label=f"peak:{MEASURED}", metric="peak_gb_a_worker", value=float(peak_gb)),
            dict(kind="machine", label=f"e320_4:{MEASURED}", metric="workers", value=float(w_e)),
            dict(kind="machine", label=f"e320_4_less_main:{MEASURED}", metric="workers",
                 value=float(max(1, w_e - 1))),
            dict(kind="machine", label="cores", metric="count", value=float(m.get("cores") or float("nan"))),
            dict(kind="machine", label="available", metric="gb", value=float(m.get("available_gb") or float("nan")))]
    if st is not None:
        out += [dict(kind="machine", label=f"{EXPLORATORY}/steady", metric="private_gb_a_worker", value=float(st)),
                dict(kind="machine", label=f"{EXPLORATORY}/peak", metric="gb_a_worker", value=float(peak_x)),
                dict(kind="machine", label=f"{EXPLORATORY}/staggered", metric="workers",
                     value=float("nan") if w_x is None else float(w_x))]
    out += [dict(kind="machine", label=f"{EXPLORATORY}/in_call_peak:{size}:{MEASURED}", metric="private_gb_a_worker",
                 value=float(v)) for size, v in in_call_peaks(rows).items()]
    for label, metrics in (dict(counts or {}).get("rows") or {}).items():
        out += [dict(kind="count", label=str(label), metric=str(k), value=float(v)) for k, v in metrics.items()]
    return out


def summary_lines(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """m-1: the rows the lead reads beside the calls' -- the record bytes, the machine's rows and each worker count's
    total T -- as `pilot-call:` lines, one a label (`call_line`), in their rows' order."""
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for r in rows:
        if r["kind"] in ("bytes", "machine", "count") or (r["kind"] == "projection" and str(r["label"]).startswith(
                ("total:", f"{ESTIMATE}/total:"))):
            groups.setdefault(str(r["label"]), []).append(r)
    return [call_line(g) for g in groups.values()]


#: Q-275 (the re-read's n-6): **the closed list of the result's rows** -- (kind, the label's full pattern, the metrics
#: allowed). The pilot writes seconds, counts, memory and bytes only: no outcome statistic of any run but **the screen run's
#: byte size** (`sizes_of_run`, the screen size's design run: `measure`); a call row is a call's cost, never its value.
#: A row outside the list refuses the write (`main`), so a later change that wrote a run's statistic -- at the re-read
#: size above all, whose seed indices the survey keeps fresh for its finalists and plateau -- is caught before a file
#: exists.
_SZ = "|".join(SIZES)
_PH = "screen|deciding|reread|plateau|stress|total"
CALL_METRICS = frozenset({"wall_s", "units", "seeds", "starts", *(f"{p}_s" for p in PARTS), "other_s", "per_unit_s",
                          "peak_mb", "private_mb", "private_peak_mb", "call_peak_private_mb", "call_peak_exact",
                          "call_peak_samples"})
ROWS_ALLOWED: tuple[tuple[str, str, frozenset[str]], ...] = (
    ("call", rf"world|table:\d+|table:design|prune:screen|(design|real|baselines):({_SZ})", CALL_METRICS),
    ("check", r"wrapped_identity", frozenset({"holds", "peak_mb_before", "peak_mb_after"})),
    ("bytes", rf"(with|without)_positions:{MEASURED}", frozenset({"pickled", "zlib"})),
    ("projection", rf"({_PH}):w\d+|{ESTIMATE}/(plateau|total):w\d+", frozenset({"seconds", "readings", "hours"})),
    ("machine", rf"peak:{MEASURED}", frozenset({"peak_gb_a_worker"})),
    ("machine", rf"e320_4:{MEASURED}|e320_4_less_main:{MEASURED}", frozenset({"workers"})),
    ("machine", r"cores", frozenset({"count"})),
    ("machine", r"available", frozenset({"gb"})),
    ("machine", rf"{EXPLORATORY}/steady|{EXPLORATORY}/in_call_peak:({_SZ}|all):{MEASURED}",
     frozenset({"private_gb_a_worker"})),
    ("machine", rf"{EXPLORATORY}/peak", frozenset({"gb_a_worker"})),
    ("machine", rf"{EXPLORATORY}/staggered", frozenset({"workers"})),
    ("count", r"plateau_reads", frozenset({"designs", "reads_max", "reads_mean", "tested_mean", "beside_mean",
                                           "space_bound", "declared_bound"})),
    ("count", r"twins", frozenset({"max"})),
    ("run", r"pilot", frozenset({"wall_s"})),
)


def row_problems(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Q-275 (n-6): every row outside `ROWS_ALLOWED` (its kind, its label matched whole, its metric), as text; [] when
    every row is on the list."""
    out = []
    for r in rows:
        k, lab, met = str(r.get("kind")), str(r.get("label")), str(r.get("metric"))
        if not any(k == kind and re.fullmatch(pat, lab) and met in mets for kind, pat, mets in ROWS_ALLOWED):
            out.append(f"{k} {lab!r} {met!r}")
    return out


#: Q-276 (r-4): the closed shape of the `pilot-plan:` line and of the result's parameters. The plan holds each size's
#: starts, seeds, units and stride, the pilot's units and the re-read's multiple of the deciding size's: counts only.
PLAN_SIZE_KEYS = frozenset({"starts", "seeds", "units", "start_stride"})
PLAN_KEYS = frozenset({"sizes", "units", "reread_over_deciding"})
#: the manifest's parameters: exactly the keys `main` writes (a statistic of a run is a new key and is refused)
PARAMS_ALLOWED = frozenset({"task", "draft", "design_index", "design_id", "design", "role", "pilot_designs",
                            "deciding_stride", "screen_thin", "result", "sizes", "screen_starts", "all_starts",
                            "timers", "timers_missing", "pilot_designs_max", "table_reasons", "steppable", "plan",
                            "plateau_counts"})


def plan_problems(p: Mapping[str, Any]) -> list[str]:
    """Q-276 (r-4): the keys of a plan outside `PLAN_KEYS` / `PLAN_SIZE_KEYS` (an empty plan, the stubs', is none)."""
    if not p:
        return []
    out = [f"plan key {k!r}" for k in p if k not in PLAN_KEYS]
    for size, v in dict(p.get("sizes", {})).items():
        out += [f"plan size {size!r} key {k!r}" for k in v if k not in PLAN_SIZE_KEYS]
    return out


def param_problems(params: Mapping[str, Any]) -> list[str]:
    """Q-276 (r-4): every parameter key outside `PARAMS_ALLOWED`, and the plan's keys outside its own list. **The limit,
    stated:** the closed lists guard the result's rows, the log's `pilot-call:` lines and the plan's and the
    parameters' *keys*; the values under an allowed key (the design, the table's reasons and keys at the screen size,
    the steppable levers) and the `pilot-table:` lines are space- and screen-size quantities, reviewed, not guarded."""
    return [f"parameter {k!r}" for k in params if k not in PARAMS_ALLOWED] + plan_problems(params.get("plan") or {})


# ------------------------------------------------------------------------------------------------ m-2: the wrapped path


def diff(a: Any, b: Any, where: str = "") -> list[str]:
    """Where `a` and `b` differ, byte for byte: arrays by dtype, shape and bytes; mappings by keys; dataclasses by
    fields; sequences by items; floats equal or both NaN; anything else by equality."""
    import dataclasses

    import numpy as np

    if dataclasses.is_dataclass(a) and not isinstance(a, type):
        if type(a) is not type(b):
            return [f"{where}: {type(a).__name__} against {type(b).__name__}"]
        out = []
        for fl in dataclasses.fields(a):
            out += diff(getattr(a, fl.name), getattr(b, fl.name), f"{where}.{fl.name}")
        return out
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        a2, b2 = np.asarray(a), np.asarray(b)
        same = a2.dtype == b2.dtype and a2.shape == b2.shape and a2.tobytes() == b2.tobytes()
        return [] if same else [f"{where}: arrays differ"]
    if isinstance(a, Mapping) and isinstance(b, Mapping):
        if set(a) != set(b):
            return [f"{where}: keys {sorted(map(str, set(a) ^ set(b)))[:5]} on one side only"]
        out = []
        for k in a:
            out += diff(a[k], b[k], f"{where}[{k!r}]")
        return out
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if type(a) is not type(b) or len(a) != len(b):
            return [f"{where}: {type(a).__name__}[{len(a)}] against {type(b).__name__}[{len(b)}]"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f"{where}[{i}]")
        return out
    if isinstance(a, float) and isinstance(b, float):
        return [] if (a == b or (math.isnan(a) and math.isnan(b))) else [f"{where}: {a!r} against {b!r}"]
    try:
        return [] if (type(a) is type(b) and a == b) else [f"{where}: {a!r:.80} against {b!r:.80}"]
    except Exception as e:                                   # noqa: BLE001 -- an incomparable value is a difference
        return [f"{where}: not comparable ({type(e).__name__})"]


def pickle_globals(raw: bytes) -> set[tuple[str, str]]:
    """Every (module, name) a pickle names (`find_class`, which sees GLOBAL and STACK_GLOBAL alike), read by loading
    it in this process."""
    import io

    seen: set[tuple[str, str]] = set()

    class Seeing(pickle.Unpickler):
        def find_class(self, module: str, name: str) -> Any:
            seen.add((module, name))
            return super().find_class(module, name)

    Seeing(io.BytesIO(raw)).load()
    return seen


FRESH = r"""
import importlib, json, sys
sys.path.insert(0, sys.argv[1])
from extended import use_vendored_stage2
use_vendored_stage2()
sys.path.extend(json.loads(sys.argv[3]))
bad = []
for m in json.loads(sys.argv[2]):
    try:
        importlib.import_module(m)
    except Exception as e:
        bad.append(f"{m}: {type(e).__name__}: {e}")
print(json.dumps(bad))
"""


def pickle_module_problems(raw: bytes, root: Path = ROOT, extra_paths: Sequence[str] = ()) -> list[str]:
    """f-5: every module a record's pickle names must import by name in a fresh interpreter (this checkout and the
    vendored tree on its path, as a resumed survey's process before its world loads); one of a script loaded by its
    path (`BYPATH_PREFIXES`) never does. `extra_paths` (a test's own folder) are appended to its path. Empty when
    all hold."""
    import subprocess

    mods = sorted({m for m, _ in pickle_globals(raw)})
    out = [f"{m}: a script loaded by its path" for m in mods if m.startswith(BYPATH_PREFIXES)]
    rest = [m for m in mods if not m.startswith(BYPATH_PREFIXES)]
    if rest:
        p = subprocess.run([sys.executable, "-c", FRESH, str(root), json.dumps(rest), json.dumps(list(extra_paths))],
                           capture_output=True, text=True, timeout=600, cwd=str(root))
        if p.returncode != 0:
            out.append(f"the fresh interpreter failed: {p.stderr.strip()[-500:]}")
        else:
            out += json.loads(p.stdout.strip().splitlines()[-1])
    return [f"the stripped run's pickle names {x}" for x in out]


def wrapped_identity(runner: Any, sch: Any, p: Any, got: Any, direct: Any, folder: Path,
                     fresh_paths: Sequence[str] = ()) -> list[str]:
    """The red team's m-2, on the pilot's real design: under a pin every run is wrapped (`survey_parallel.
    CachedRunner`, its journal), so the wrapped path must give the inner runner's values byte for byte -- the inner
    deferral forced against `runner.real_path`; the stripped run against its pickle; the wrapped run and its deferral
    against the inner ones; and the same once more replayed from the journal. Every difference is listed (none: [])."""
    import pickle as _p

    from extended import survey_parallel as SPL
    from extended import survey_screen as SCR

    out: list[str] = []
    inner_real = got.real_path.thunk() if isinstance(got.real_path, SCR.Deferred) else got.real_path
    out += diff(inner_real, direct, "the inner deferral against runner.real_path")
    stripped = SPL._strip("design_run", got)
    raw = _p.dumps(stripped, protocol=_p.HIGHEST_PROTOCOL)
    out += diff(_p.loads(raw), stripped, "the stripped run's pickle")
    out += pickle_module_problems(raw, extra_paths=fresh_paths)      # f-5: the record unpickles in a fresh process
    j = SPL.Journal.create(folder, {"pilot": TASK})
    try:
        w = SPL.CachedRunner(runner, workers=1, journal=j, checkpointed=True)
        wout = w.design_run(sch, p)
        wreal = wout.real_path.thunk()
    finally:
        j.close()
    out += diff(SPL._strip("design_run", wout), stripped, "the wrapped run")
    out += diff(wreal, direct, "the wrapped deferral")
    j = SPL.Journal.open(folder)
    try:
        w = SPL.CachedRunner(runner, workers=1, journal=j, checkpointed=True)
        rout = w.design_run(sch, p)
        rreal = rout.real_path.thunk()
        replayed = w.counts["replayed"]
    finally:
        j.close()
    out += diff(SPL._strip("design_run", rout), stripped, "the replayed run")
    out += diff(rreal, direct, "the replayed deferral")
    if replayed != 2:
        out.append(f"the replay served {replayed} calls from the journal, not 2")
    return out


# ------------------------------------------------------------------------------------------------ the measurement


def measure(runner: Any, build: Callable[[Mapping[str, Any]], Any], cands: Sequence[Mapping[str, Any]], gate: Any,
            prot: Mapping[str, Any], *, starts_of: Callable[[Any], int], peak: Callable[[], float],
            timers: Timers, scratch: Path | None = None, fresh_paths: Sequence[str] = (),
            stop_identity: Callable[[Any], None] | None = None, now: Callable[[], float] | None = None,
            now_peak: Callable[[], float] | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The measured calls (the module docstring) on one runner, in a fixed order: the world, each candidate's table
    report, in order and at most `PILOT_DESIGNS_MAX`, until one passes the gate's table check (the declared design;
    each one's reason printed and kept), its prune report, its design arm and real path and the baselines at the
    screen size, then the same at the deciding size and at the re-read size (Q-273 part 2, B-1: `SIZES`); the m-2
    check after every timed call (f-6), its peak before and after beside; the run's record size. `fresh_paths` are
    added to the f-5 check's fresh interpreter (a test's
    folder). `stop_identity(world)` (Q-264 round 5), right after the world's load: the pinned stop reference against
    the route's trailing ranges on its bars, refusing (`PilotRefused`) on any difference. `now` and `now_peak` (Q-273
    (3); part 2, the red team's B-1): the process's private commit and its peak, read after every timed call
    (`timed_call`'s `private_mb`, `private_peak_mb`) -- the largest commit over them all, at every size (`SIZES`), the
    steady memory `summary` reads."""
    import numpy as np

    from extended import search_space as SS

    rows: list[dict[str, Any]] = []
    _, r = timed_call(timers, lambda: runner.world, label="world", units=0, seeds=0, starts=0, peak=peak, now=now,
                      now_peak=now_peak)
    rows += r
    if stop_identity is not None:
        try:
            stop_identity(runner.world)
        except ValueError as e:                              # resolution_range.RangeRefused
            raise PilotRefused(str(e)) from None
    units_plan = plan(prot, starts_of)                       # Q-275 (n-4): the pilot's own units, before any run
    if plan_problems(units_plan):
        raise PilotRefused(f"REFUSED (Q-276, r-4): the plan holds {plan_problems(units_plan)}")
    print_line(PLAN_LINE + json.dumps(units_plan, sort_keys=True))
    chosen = None
    reasons: list[dict[str, Any]] = []
    for i, d in enumerate(list(cands)[:PILOT_DESIGNS_MAX]):     # Q-263 (5): in order, blocks of PILOT_DESIGNS
        sch = build(dict(d))
        rep, r = timed_call(timers, lambda: runner.table_keys(sch, prot["screen"]), label=f"table:{i}", units=0,
                            seeds=0, starts=0, peak=peak, now=now, now_peak=now_peak)
        rows += r
        why = gate.table({k: np.array([float(rep.keys[k])]) for k in gate.table_keys})
        reasons.append({"candidate": i, "block": i // PILOT_DESIGNS, "table": why or None})
        print("pilot-table: " + json.dumps({"candidate": i, "block": i // PILOT_DESIGNS, "table": why or None,
                                             "keys": {k: float(v) for k, v in dict(rep.keys).items()}},
                                            sort_keys=True), flush=True)
        if not why:
            chosen = (i, d, sch)
            rows += [dict(row, label="table:design") for row in r]
            break
    if chosen is None:
        tally: dict[str, int] = {}
        for x in reasons:
            tally[str(x["table"])] = tally.get(str(x["table"]), 0) + 1
        raise PilotRefused(f"REFUSED: none of the {len(reasons)} declared candidates passes the table gate "
                           f"(the reasons, counted: {json.dumps(tally, sort_keys=True)})")
    i, d, sch = chosen
    info = {"design_index": i, "design_id": SS.design_id(dict(d)),
            "design": json.loads(json.dumps(dict(d), sort_keys=True, default=str)), "table_reasons": reasons,
            "plan": units_plan}
    out = None
    check = None
    for size in SIZES:
        p = prot[size]
        n_st, n_se = int(starts_of(p)), len(p.seeds)
        if size == "screen":
            _, r = timed_call(timers, lambda: runner.prune_report(sch, p), label="prune:screen", units=0, seeds=0,
                              starts=n_st, peak=peak, now=now, now_peak=now_peak)
            rows += r
        got, r = timed_call(timers, lambda: runner.design_run(sch, p), label=f"design:{size}", units=n_st * n_se,
                            seeds=n_se, starts=n_st, peak=peak, now=now, now_peak=now_peak)
        rows += r
        direct, r = timed_call(timers, lambda: runner.real_path(sch, p, got.trades_hash), label=f"real:{size}",
                               units=n_st * n_se, seeds=n_se, starts=n_st, peak=peak, now=now, now_peak=now_peak)
        rows += r
        if size == "screen":
            check = (p, got, direct)                        # m-2's inputs, checked after every timed call (f-6)
        else:                                               # Q-264 round 9 (2): the deciding (and re-read) run is
            got = direct = None                             # read by nothing after its real path; a survey worker's
        #                                                     baseline call holds no design run beside it
        _, r = timed_call(timers, lambda: runner.baseline_arms(p), label=f"baselines:{size}", units=n_st * n_se,
                          seeds=n_se, starts=n_st, peak=peak, now=now, now_peak=now_peak)
        rows += r
        if size == "screen":
            out = got
    import tempfile

    p, got, direct = check                                  # m-2: the wrapped path, before any figure is written
    base = Path(scratch) if scratch is not None else Path(tempfile.mkdtemp(prefix="s2x_f13_pilot_"))
    rows.append(dict(kind="check", label="wrapped_identity", metric="peak_mb_before", value=float(peak())))
    bad = wrapped_identity(runner, sch, p, got, direct, base / "wrapped_check", fresh_paths)
    if bad:
        raise PilotRefused(f"REFUSED (m-2): the wrapped runner is not the inner runner on the real design: {bad[:10]}")
    rows.append(dict(kind="check", label="wrapped_identity", metric="holds", value=1.0))
    rows.append(dict(kind="check", label="wrapped_identity", metric="peak_mb_after", value=float(peak())))
    rows += sizes_of_run(out)
    return rows, info


def main(argv: list[str] | None = None) -> int:
    wants_help = any(x in ("-h", "--help") for x in (sys.argv[1:] if argv is None else argv))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],     # Q-276 (r-3): the block is read for `--help` only
                                 epilog=reread_multiplier_text() if wants_help else None)
    ap.add_argument("--preflight", action="store_true", help="the refusals that need no bars, then exit (light)")
    ap.add_argument("--deciding-stride", type=int, default=1,
                    help="the deciding size's start stride for the measurement (1, the declared size; a larger one "
                         "only to bound the pilot's own time, its per-unit cost then read on fewer starts). Q-275 "
                         "(n-4): the re-read-size calls' multiplier is in the epilog below")
    ap.add_argument("--result", default=RESULT,
                    help="Q-273 part 2 (m-1): this run's result name, RESULT or RESULT_<suffix> -- a rerun's own; the "
                         "pre-flight refuses one already written")
    ap.add_argument("--screen-thin", type=int, default=1,
                    help="Q-264 round 9 (4): read every K-th of the declared screen's starts (1, the declared screen; "
                         "a larger one only to bound the pilot's own time, its per-unit cost then read on fewer "
                         "starts; the projection still counts the declared screen's units)")
    a = ap.parse_args(argv)
    if a.deciding_stride < 1:
        ap.error("--deciding-stride is at least 1")
    if a.screen_thin < 1:
        ap.error("--screen-thin is at least 1")
    pf = preflight(result=a.result)                          # Q-245 (d): before the bars, every run
    print(json.dumps(pf, sort_keys=True, default=str), flush=True)
    if a.preflight or not pf["holds"]:
        return 0 if pf["holds"] else 1

    import pandas as pd

    from extended import procmem
    from extended import results as RES
    from extended import survey_parallel as SPL
    from extended import survey_parts as SP
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    b = block()
    sz = sizes(b)
    prot = protocols(b, a.deciding_stride, a.screen_thin)
    parts = b["parts"]
    space = SP.make_space(**parts["space"]["params"])
    gate = SP.make_gate(pair_cap=float(parts["gate"]["params"]["pair_cap"]))
    build = SP.make_schedule()
    runner = SP.make_runner(coin_role=SVS.PILOT_ROLE, side_rules=dict(parts["runner"]["params"]["side_rules"]),
                            source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    seed, _ = SVS.pilot_coin()
    cands = designs(space, int(seed), PILOT_DESIGNS_MAX)
    stop_identity = None
    if parts["space"]["params"].get("stops") is not None:     # Q-264 round 5: the pinned file against the bars
        from extended import resolution_range as RNG
        from extended import survey_route as SR

        ref = SP.load_stops(parts["space"]["params"]["stops"])

        def stop_identity(w: Any) -> None:
            RNG.check_stop_identity(ref, w.hist.days, SR.trailing(w.hist, day_kinds=w.day_kinds, cal=w.cal))
            print(json.dumps({"stop_identity": "holds", "days": len(ref.days)}), flush=True)
    timers = Timers()
    timers.wrap_named()
    t0 = time.perf_counter()
    try:
        rows, info = measure(runner, build, cands, gate, prot,
                             starts_of=lambda p: len(RD.starts_of(runner.world.dates, p)),
                             peak=lambda: procmem.working_set_mb(peak=True), timers=timers,
                             stop_identity=stop_identity, now=lambda: procmem.private_mb(),
                             now_peak=lambda: procmem.private_mb(peak=True))
    except PilotRefused as e:
        print(json.dumps({"refused": str(e)}), flush=True)
        return 1
    finally:
        timers.undo()
    dates = runner.world.dates
    declared = protocols(b, 1, 1)                           # the projection counts the declared sizes' units
    screen_starts = len(RD.starts_of(dates, declared["screen"]))
    all_starts = len(RD.starts_of(dates, declared["deciding"]))
    stress_arms = sum(1 for k in RN.ARMS if k != RN.POINT)
    rows += summary(rows, sz, machine(), screen_starts=screen_starts, all_starts=all_starts, stress_arms=stress_arms,
                    worker_count=SPL.worker_count, worker_count_staggered=SPL.worker_count_staggered,
                    counts=pf.get("plateau_counts"))
    for line in summary_lines(rows):                         # m-1: the measured sizes' rows and each T, in the log
        print_line(line)
    rows += [dict(kind="run", label="pilot", metric="wall_s", value=float(time.perf_counter() - t0))]
    bad = row_problems(rows)                                 # Q-275 (n-6): the closed list, before any file exists
    if bad:
        print(json.dumps({"refused": "REFUSED (Q-275, n-6): rows outside the closed list", "rows": bad[:20]}),
              flush=True)
        return 1
    df = pd.DataFrame(rows, columns=["kind", "label", "metric", "value"])
    params = {"task": TASK, "draft": DRAFT, "design_index": info["design_index"], "design_id": info["design_id"],
              "design": info["design"], "role": SVS.PILOT_ROLE, "pilot_designs": PILOT_DESIGNS,
              "deciding_stride": int(a.deciding_stride), "screen_thin": int(a.screen_thin), "result": a.result,
              "sizes": {**sz, "stress_arms": stress_arms},
              "screen_starts": screen_starts, "all_starts": all_starts, "timers": timers.wrapped,
              "timers_missing": timers.missing, "pilot_designs_max": PILOT_DESIGNS_MAX,
              "table_reasons": info["table_reasons"], "steppable": pf.get("steppable"), "plan": info["plan"],
              "plateau_counts": {k: v for k, v in dict(pf.get("plateau_counts") or {}).items() if k != "rows"}}
    bad = param_problems(params)                             # Q-276 (r-4): the parameters' keys, before any file exists
    if bad:
        print(json.dumps({"refused": "REFUSED (Q-276, r-4): parameters outside the closed list", "keys": bad[:20]}),
              flush=True)
        return 1
    RES.write_result(df, a.result, script="scripts/f13_pilot.py", seed=int(seed), parameters=params,
                     description="F-13's runtime pilot (Q-247 item 1): seconds by part, peak memory, record bytes and "
                                 "the projected T; no outcome read")
    print(json.dumps({"written": a.result, "design_id": info["design_id"], "rows": len(df)}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

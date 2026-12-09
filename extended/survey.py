"""Wave 5 (the restart plan, Waves 5-6; CHARTER 3.3, 3.5, 3.6, 3.8, 3.9; the design-search template's sections 6, 7
and 14): the survey runner -- the end-to-end driver of one declared design search, on the search years only.

    python scripts/survey_run.py prereg/F-NN_<name>.md          # under a pin: the one entry, inside a clean run
    SV.run_survey(path, results_dir=..., name=..., pin_fixture=SV.fixture_pin(path), ...)   # a test's fixture pin

**Nothing is injected** (F-2): the declaration names every part -- the lever space, the gate, the schedule builder,
the three-way runner, the playbook writer -- by a factory id (`module:function`), its parameters and every data file
it reads (each by sha256); the survey builds each part itself (`build_part`). A part is **bound** by the sha256 of its
id, parameters, gate keys, data and code (its module and every `extended` module it imports, transitively); the
space's built digest is compared too, and the engine (Wave 3.4 with Q-192, `search_space`, `surrogate`, `proposer`,
`plateau`) and the objective's code are bound the same way: `objective.code_sha256` covers `extended.wave42_r2`,
`extended.wave42` and `extended.search_calendar`, **the driver itself** (`extended.survey`'s closure), the entry
script `scripts/survey_run.py` and W42-R2's application script, each compared, never only recorded (Q-186 m-4). **Under a
pin** the process is the entry script inside a clean run, invoked as exactly `python scripts/survey_run.py
prereg/F-NN_<name>.md` -- no `-c`, `-m`, `-i`, `-X` or any other flag, not interactive, no `PYTHONSTARTUP`,
`PYTHONINSPECT` or `PYTHONPATH` (`invocation_problems`, so a `runpy` wrapper refuses) -- the tree clean counting
untracked files (only git-ignored ones allowed), every bound module a tracked file of this repository, the results
folder `ROOT/results`, and the commit and the entry script's sha256 recorded (M-4).

**Data** (Q-186 M-1): a declared data file is a path inside the repository by its **unresolved** path (normalised
lexically, `os.path.abspath`), and the only links it may pass through are the two junctions every clean checkout makes
to the licensed data, `scripts/worktrees.py`'s `STORES` (`vendor/stage2/data/bars`, `vendor/stage2/data/atlas`;
Q-186b F-1); a symlink or junction anywhere else refuses, and so does a `:` anywhere in the path (an NTFS stream, n-a).
The runner's reported `data` equals the runner's declared data key for key (a missing key refuses, an extra key
refuses). It is still the runner's own report: its own identity must cover its data report (a runner that declares
and reports nothing passes `{} == {}`; Q-186b n-b).

**One objective, W42-R2's** (C-1; E-296, E-299: W42-R2 is the setting rule applied to H4, W42-R1 is never applied):
the rule the survey calls (`_wave42()`, an `ObjectiveRule`) is W42-R2's module for its tables and limits
(`W42_R2_NAMES`: `wave42_r2.RULE_ID`, `OUTPUT_NAME`, `LIMITS`, `REQUIRED`, `HORIZONS`, `limit_estimate`,
`limit_check`, ... -- the headroom-corrected limits and the floor on the median `net_month_12`) and, for every other
name, W42-R1's module, whose code W42-R2 runs unchanged (the composite, the do-nothing journey and floor, delta*, the
calendars). The survey reads `results/` + `wave42_r2.OUTPUT_NAME` (its `key` / `value_json` rows) by name, checks its
sidecar (its file sha256, `scripts/wave42_r2_apply.py`, the rule id, the values' digest, the rule module's raw-bytes
sha256 -- `extended/wave42_r2.py`'s -- equal to this tree's) and, under a pin, the decision row that pins its sha256.
The composite and every limit are the rule's own public functions (`composite_per_seed`, W42-R2's `limit_estimate`),
never re-implemented here; the do-nothing floor is `null_journeys.floor`, self-checked at load against the public
composite of `wave42.null_journeys(...)["do_nothing"]`, and decided by W42-R1's own comparator `wave42.above_floor`,
which W42-R2 carries (Q-186 m-1); the one-sided check beside each limit is W42-R2's `limit_check` (normal z, B-10's
form; Q-186 n-1). Every limit W42-R2 declares must be `set` (m-2); its `inactivity_guards` and each limit's vacuous
flag are written beside the candidates. **Under a pin the values file's provenance is checked** (Q-186 m-3, Q-186b
F-2): its `parameters.pinned_commit` is 40 hex and equals this checkout's pin (`wave42_r2_apply.pinned_commit(ROOT)`,
`config/w42_r2_pin.json`), its `git_commit` is 40 hex and clean (no `-dirty`), names a commit of this repository
(`git cat-file -e`) that is an ancestor of the run's HEAD, and `wave42_r2_apply.commit_problem(ROOT, pinned_commit,
head=git_commit)` is None (the pinned commit, or a descendant touching none of W42-R2's imported files, W42-R1's
among them); and `extended.results.verify_result` passes. (That import puts the vendored
tree at the front of `sys.path` for the rest of the process: from then on a bare import in any part resolves to the
vendored scripts first; every import of the survey's own is qualified `extended.`.) A malformed sidecar refuses as
`SpecRefused` (n-5). The no-harm margin is the declaration's (`no_harm: {margin, margin_row}`): under a pin its row
exists, comes before the declaration's pin row, names the no-harm margin, and the **first number after that name**
(directly, or after `is`, `of`, `at`, `=` or `:`) is the margin itself -- a plain decimal, no sign, exponent or
percent, equal as a float (Q-186 m-2, Q-186b F-3); the values' row names `W42-R2` (not `W42-R20`) and
`w42_r2_values.csv` as a whole word and carries the file's sha256 as a whole 64-hex word.

**The calendar** (M-3): the runner reports each start's date; the survey checks every one against the pinned search
calendar (Q-197's `results/search_calendar.csv` through `extended.search_calendar.load_search_calendar`, its sha256
`wave42.SEARCH_CALENDAR_SHA256`, its dates the ones W42-R2 was set on) and the protocol's blocks, and computes each
start's sessions left itself, on W42-R1's definition (the calendar's sessions from the start to 2023-12-29, the start
counted): a start whose horizon needs a session after 2023-12-29 is incomplete. The runner's values are checked as
W42-R1 checks the baselines' (m-3): finite and inside W42-R2's `REQUIRED` (`wave42_r2.REQUIRED`, W42-R1's keys and
`net_month_12`) ranges on each key's complete starts, and no unit paid before its first pass.

**The loop** (each step a function, so a test can mutate it): `draw_survey` (the survey's `begin` checks the
protocol against the declaration's protocol sha256, Q-192); `read_design` (held-out first, F-4; then the report, the
book per path, the major-news floor (`news_check`, Q-246) and the gate on its declared keys before any measure; the
composite and limits through the door);
`run_rounds`; `choose_finalists` -- **the floors before ranking** (V-4, in order: the no-harm floor, the
`not_paid_within_B` limit, the do-nothing floor; a cell failing one is recorded, never ranked), the first `candidates`
by selection reading, each re-read on the fresh seeds and kept only if its re-read point estimate beats each baseline's
on the composite (Q-234 item 4, F-13's keep rule: the point estimate governs, the one-sided check at `RESOLVE_Z` beside),
every limit's re-read point estimate inside (F-3), the no-harm and do-nothing floors hold again, and the plateau
accepts it; `emit` (the readings, the candidates, the finalists' list, then the variants rows). **Two reading sizes**
(Q-234 item 3; F-13 section 6): with the survey-spec block's optional `screen` key, the survey and the first rounds
(its `roles`) are read at the screen's own seeds on every `start_stride`-th start (`search_space.Screen`, bound in the
protocol's sha256; the ledger's `current` protocol), each screen round proposed from screen readings only; then
`promote` switches the ledger to the deciding size once and re-reads the best `promote` screened cells passing the
floors on their screen reading; every later round, the selection reading of every cell (`_keep`: the deciding reading
governs) and the finalist order read the deciding size only; `check_starts` holds each size to one start set, the
screen's the deciding size's every k-th; the memo is keyed by the design, the seeds and the starts read. **The
do-nothing floor is strict and not passed by rounding** (M-2): the composite (the float mean over seeds) must exceed
the floor by more than W42-R1's `DO_NOTHING_EPS` (1e-9, far above one rounding unit), decided by `above_floor` itself,
so the screen and the held-out verdict apply one comparator. A refusal after the first cell writes the variants rows
and then the failure record, each attempted (F-6).

**The exact-bound screen** (Q-223, E-294 (3), E-326 (3); `extended/survey_screen.py`, its proofs there): with
`SAVINGS` and parts that offer it, a design whose trade table the gate's table stage refuses is never run (the same
refused row and verdict as the full gate's, on every unit); a candidate whose plateau neighbour's table is refused is
refused there before any neighbour runs; the real path runs on first use and each protocol's baseline arms once. The
readings, the ledger and the survivors are the same with and without it (the identity, `tests/test_survey_screen.py`);
the counts are `Outcome.screen`, beside.

**Q-247** (E-339 (4), E-333; F-13 section 6): **the plateau's own seeds** -- the survey-spec block's optional
`plateau.seeds` (a subset of the re-read seeds, bound in the protocol's sha256): the plateau's candidate and every
neighbour read on them (`ledger.plateau`), the finalist's limits still on every re-read seed; **the zero-edge ceiling
prune** (`survey_prune`, its exact bound there; `PRUNE`, `prunes`): in the survey and the rounds only, a design whose
runner reports that no start complete at W can reach the Combine's target within W is refused before its campaign
(`prune: <reason>`, a refused cell, counted), and every design run on those roles is audited against the bound
(`prune_audit`: a unit paid within W where the bound says none can be refuses the run as a defect); **parallel rounds
and the checkpoint** (`survey_parallel`): the runner part wrapped, its calls computed ahead in workers and journaled in
the survey's own order, so a parallel or resumed run gives the serial run's bytes; under a pin the worker count and a
resume come from the environment (`survey_parallel.WORKERS_ENV`, `RESUME_ENV`), the invocation unchanged.

**Once** (F-5, m-1, Q-186 m-5, Q-186b F-4): a second run of one declaration is refused -- by the outputs and the
variants ledger of its folder, by the decision log, and, under a pin, by a record **outside every checkout**: an
exclusive marker `%LOCALAPPDATA%/stage2-extended-runs/survey_once/<sha256>.json`, created with `O_CREAT | O_EXCL`
(atomic: of two runs started together exactly one creates it), and beside it the append-only log `survey_once.jsonl`
(`ONCE_FILE`), one line per run. Both are checked before the first refusal that reads the objective; the marker is
created and the line appended just before the first cell, and the line is printed at once, flushed, as
`survey-once: <line>` (so the clean run's log holds it even when the run then refuses or crashes; the lead's row quotes
it: a deleted record cannot be prevented, only made visible). Under a pin the runs folder is the Windows known folder (the
`LOCALAPPDATA` variable must equal `SHGetKnownFolderPath(FOLDERID_LocalAppData)`) and `run.lock` is held by this run
(`S2X_LOCK_HOLDER` equal to the lock's job). `run_clean.py --discard` and `--remove` touch only a checkout, never the
record. **A fixture-pinned run prints no finalists' token** (Q-186 m-6): its token is `survey-fixture-finalists: ...`,
which no held-out rule reads; and **a fixture pin builds no `extended.` part** (Q-186b F-5): a preview of a real
search on real parts is refused, so every real cell is counted by a pinned run.

**Requirements on the parts' builds** (the survey cannot enforce them; their own reviews must, Q-186 n-2, n-3):
- n-2, held-out reads: the survey sees the runner's tag, blocks, horizon, starts and `data` report, never its reads.
  The three-way runner reads bars only through `extended.reader.read_bars(start, end, ...)` with `end` at most
  2023-12-29 (a start late in 2023 walked 252 sessions must stop there, not read 2024), should report a per-start
  `reach` (the last bar date read) that the survey can refuse past `SEARCH_LAST`, and may, under a pin, install
  `sys.addaudithook` on `open` refusing any file outside the declared data and code.
- n-3, the baselines: nothing here ties the runner's naive-coin, P-14, P-15 and P-16 arms to H4's readings; the
  runner's own identity (CLAUDE.md: every new runner has its own identity) covers every baseline arm path for path,
  since every gap is measured against them.
- n-7: `wave42.SEARCH_CALENDAR_SHA256` (W42-R1's constant, read by W42-R2) is filled at W42-R1's pin; until then a
  real-pin run refuses at `load_calendar`, by design.
"""
from __future__ import annotations

import ast
import hashlib
import importlib
import importlib.util
import inspect
import json
import math
import os
import re
import subprocess
import sys
import types
import dataclasses
from dataclasses import asdict, dataclass, field, fields, is_dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import CLEAN_RUN_ENV, ROOT, RUN_ID_ENV, RUNS_DIR
from extended import reader as R
from extended import survey_screen as SCR

TASK = "Wave 5"
ENGINE_COMMIT = "3452952"                               # Wave 3.4 with Q-192, Q-192b and rm3-b (1024 midpoints)
#: E-323 m2-10: what the engine carries since 3452952 -- Q-234's screen (`search_space.Screen`, `Protocol.start_stride`,
#: `CellLedger.promote`, 94f4d40) and the plateau's inert neighbours (E-323 m2-4); the label only, `engine_sha` binds
ENGINE_LABEL = f"wave34+q192@{ENGINE_COMMIT}+q234-screen@94f4d40+e323-inert-neighbours+q223-exact-screen"
W42_RULE = "W42-R2"                                     # E-296, E-299: the rule applied to H4; W42-R1 never is
W42_SCRIPT = "scripts/wave42_r2_apply.py"                # W42-R2's application (pinned at 5ae351d, E-299)
ENTRY_SCRIPT = "scripts/survey_run.py"
DESIGN_ARM = "design"
BASELINE_ROLE = "baseline"
BASELINES = ("naive_coin", "p14", "p15", "p16")       # CHARTER 2, 3.8 (b): Topstep's baseline set (E-221)
AS_TRADED, REFLECTED = "as_traded", "reflected"
TRIGGER = "trigger"
SEARCH_TAG = "search"
SEARCH_LAST = "2023-12-29"
DELTA_STAR = "delta_star"
NOT_PAID = "not_paid_within_B"
DO_NOTHING = "do_nothing"
FLOOR_SELF_CHECK = 1e-12                                 # C-1: the floor against the public composite of do_nothing
W42_PUBLIC = ("composite_per_seed", "limit_estimate", "limit_check", "null_journeys", "do_nothing_floor",
              "above_floor", "values_from_rows", "calendar_digest")
SPEC_FENCE = re.compile(rb"^```survey-spec[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
FIXTURE_PREFIX = "survey-fixture-pin:"
FIXTURE_TOKEN = "survey-fixture-finalists:"            # m-6: a fixture run's token, which no held-out rule reads
REAL_TOKEN = "heldout-finalists:"                      # Q-158's form, emitted under a pin only
#: M-1: the only links a declared data file may pass through -- the clean checkout's junctions to the licensed data
DATA_LINKS = ("vendor/stage2/data/bars", "vendor/stage2/data/atlas")    # = scripts/worktrees.py STORES (F-1)
#: m-5: the append-only once-record, outside every checkout (a module attribute, so a test points it elsewhere)
ONCE_FILE = Path(RUNS_DIR) / "survey_once.jsonl"
#: m-4: the environment a pinned invocation runs without
INVOCATION_ENV = ("PYTHONSTARTUP", "PYTHONINSPECT", "PYTHONPATH")
_HERE = Path(__file__).resolve().parents[1]           # the driver's own tree: the entry script's binding (m-4)
FIXTURE_ROW = "fixture"
SEARCH_DECLARATION = re.compile(r"prereg/F-\d+_[^/`]*\.md")
PART_NAMES = ("space", "gate", "schedule_builder", "runner", "playbook")
OUTPUTS = ("readings", "candidates", "finalists", "failure")
_HELD_OUT_WORDS = ("heldout", "judged", "holdout", "confirm")
_HELD_OUT_LABEL = re.compile(r"held[-_ ]?out|judged|confirmation", re.IGNORECASE)
_ISO = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_ROW_ID = re.compile(r"E-(\d+)")

ROUND_KEYS = ("batch", "pool", "acquisition", "kappa", "xi", "centres", "local", "local_scale", "restarts",
              "p_feasible")
SPEC_KEYS: dict[str, tuple[str, ...] | None] = {
    "prereg_id": None,
    "survey": ("n", "method", "seed", "max_proposals"),
    "rounds": ("count", "seed") + ROUND_KEYS,
    "protocol": ("measure", "blocks", "seeds", "horizon", "sha256"),
    "objective": ("rule_id", "values_row", "code_sha256"),
    "baselines": ("names", "seed"),
    "finalists": ("candidates", "reread_seeds", "z"),
    "no_harm": ("margin", "margin_row"),
    "plateau": ("rule", "seed", "box_seed"),
    "parts": PART_NAMES + ("engine",),
}
#: Q-247 item 2 (E-339 (4)): the plateau's optional key -- its own seeds, a subset of the re-read seeds (the plateau's
#: candidate and neighbours read at the deciding size's count, the finalist's limits still on every re-read seed)
PLATEAU_OPTIONAL = ("seeds",)
#: Q-234 item 3 (F-13 section 6, the two reading sizes): the survey-spec block's optional `screen` key -- the screen's
#: seeds and start stride and offset, the roles read at it (the survey and the first rounds), and the promotion's count
SCREEN_KEYS = ("seeds", "start_stride", "start_offset", "roles", "promote")
#: Q-290 (F-13 text 3's head item 14): the survey-spec block's optional `grid` key (`survey_grid`), read when the
#: survey's method is `grid` -- and only then; under it the rounds hold their count (zero) and seed only, and the
#: protocol may carry the deciding size's `start_stride` and `start_offset` (`PROTOCOL_STRIDE`)
GRID = "grid"
PROTOCOL_STRIDE = ("start_stride", "start_offset")
SCREEN = "screen"
DECIDING = "deciding"
#: the Topstep survey's runner part (F-13): a declaration naming it is held to `survey_seeds`' block at load -- its
#: roles' seeds, its fixed index ranges and its screen's size inside E-326 (3)'s band (`check_spec_seeds`)
TOPSTEP_RUNNER = "extended.survey_parts:make_runner"
#: Q-223 (E-294 (3), E-326 (3)): the exact-bound screen's savings, each taken only when the parts offer it
#: (`survey_screen`): the gate's table keys read before the campaign, the plateau gated first, the real path run on
#: first use and the baseline arms once a protocol. Off, every design runs as before (the identity's reference arm).
SAVINGS = True
#: Q-247 item 3 (E-339 (4)): the zero-edge ceiling prune (`survey_prune`), taken only when the runner offers its
#: `prune_report` and the objective a `not_paid_within_B` ceiling below one, on `PRUNE_ROLES` only. A declared rule of
#: the search (a pruned design is a refused cell, never in the surrogate), not an identity-preserving saving.
PRUNE = True
PRUNE_ROLES = re.compile(r"survey|round-\d+")
#: Q-273 (1), E-365's lever 1: the roles whose readings never reach the no-harm floor, so a prefetch for them computes
#: no real path ahead (`_prefetch`, `survey_parallel.CachedRunner.prefetch(real_ahead=False)`). The plateau's: its
#: centre and neighbours are read on the plateau's seeds by `plateau_step`, which reads the design arm's composite and
#: limits only; `no_harm`, the one reader of the real path, is called from `passes_floors` (the promotion and the
#: finalist order) and `choose_finalists` (the re-read) alone. Exact: the real path is a pure function of (the
#: schedule, the protocol, the trades hash) and stays a deferral; were one forced on these roles after all, the
#: survey's process would compute it (`CachedRunner._call`) -- a slowdown, never another value.
NO_FLOOR_ROLES = frozenset({"plateau"})


class SurveyRefused(RuntimeError):
    """A survey this module cannot stand behind."""


class NotPinned(SurveyRefused):
    """The declaration is not pinned by a row of this repository's decision log (nor a test's fixture)."""


class SpecRefused(SurveyRefused):
    """The declaration's survey-spec block, or W42-R2's result, is missing, malformed or off its form."""


class PartRefused(SurveyRefused):
    """A part whose binding differs from the declaration's, or a part, engine or process the runner never accepts."""


class RunRepeated(SurveyRefused):
    """A second run of one declaration (F-5, m-1): results are never overwritten and a survey is run once."""


class HeldOutRow(SurveyRefused):
    """A variants row naming the held-out years or a held-out tag (CHARTER 3.3 (f))."""


class LimitDisagrees(SurveyRefused):
    """W42-R2's own `limit_check` reads a limit otherwise than the survey's reading (Q-186 n-1): not one limit."""


class _Refused(Exception):
    """A design refused at its read, before any measure (the book or the gate): its cell stays counted."""

    def __init__(self, cls: str, reason: str):
        super().__init__(f"{cls}: {reason}")
        self.cls, self.reason = cls, reason


# ------------------------------------------------------------------------------------------------ what a run reports


@dataclass(frozen=True)
class RunOutput:
    """The three-way runner's report for one design on one protocol: `starts` each start's date (ISO, on the search
    calendar, increasing); `arms[arm][key]` a start-by-seed matrix for `DESIGN_ARM` and each baseline, every key
    W42-R2's `REQUIRED` (`wave42_r2.REQUIRED`) names and the gate's keys; `real_path[AS_TRADED | REFLECTED][key]`
    the design's real-path readings -- `AS_TRADED` its trigger's own sides, `REFLECTED` the coin side on the as-walked
    (reflected) path, same
    fills, same seeds (CHARTER 3.8's exception) -- never the deciding reading; `side_source` where the playbook's sides
    come from (`TRIGGER`); `positions[path]` every `components.Position` of one (start, seed) path, across the user's
    accounts and firms; `data` the sha256 of every data file the run read (path relative to the repository); the
    seeds, blocks and horizon it ran; its tag. Sessions left are never the runner's: the survey computes them."""

    starts: tuple[str, ...]
    arms: Mapping[str, Mapping[str, Any]]
    real_path: Mapping[str, Mapping[str, Any]]
    side_source: str
    positions: Mapping[str, Sequence[Any]]
    data: Mapping[str, str]
    seeds: tuple[int, ...]
    blocks: tuple[tuple[str, str], ...]
    horizon: int
    tag: str = SEARCH_TAG
    #: Q-223 S-I1: the sha256 of the trade table the run read (`survey_screen.table_hash`), when the runner reports it
    trades_hash: str | None = None
    #: Q-234 (the red team's m-8): each start's horizon in sessions the runner read, when it reports them -- checked
    #: against min(the rule's longest horizon, the survey's own sessions left on the pinned calendar)
    horizons: tuple[int, ...] | None = None
    #: Q-246 (the lead's follow-up): the major-news floor's count on every path of the design's arm
    #: (`survey_parts.news_report`: the calendars read, the trades checked, the violations and the first few) -- the
    #: Topstep runner must report it (`news_check`)
    news: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class Engine:
    """Wave 3.4's engine modules: `search_space`, `proposer` (with its `surrogate`), `plateau`."""

    SS: Any
    P: Any
    PL: Any

    @classmethod
    def default(cls) -> "Engine":
        from extended import plateau, proposer, search_space
        return cls(search_space, proposer, plateau)

    def modules(self) -> dict[str, Any]:
        return {"search_space": self.SS, "surrogate": self.P.SG, "proposer": self.P, "plateau": self.PL}

    def check(self) -> None:
        """Refuse an engine without Q-192's API: the survey's `begin` checks the declaration's protocol sha256 and
        returns the role's pen; the doors take the ledger's protocol."""
        SS, PL = self.SS, self.PL
        for fn, names in ((SS.Sampler.survey, ("protocol", "reread_seeds", "measures", "declaration_sha256")),
                          (SS.admit_one, ("measure", "reread")),
                          (SS.CellLedger.begin, ("protocol", "reread_seeds", "measures", "declaration_sha256"))):
            if not all(n in inspect.signature(fn).parameters for n in names):
                raise PartRefused(f"the engine's {fn.__qualname__} lacks {names}: not Q-192's engine ({ENGINE_COMMIT})")
        if not all(hasattr(SS, n) for n in ("protocol_sha256", "RolePen")) or \
                "protocol" in inspect.signature(PL.check).parameters or \
                "reads_through" in {f.name for f in fields(SS.Reading)}:
            raise PartRefused(f"the engine is not Q-192's ({ENGINE_COMMIT}): no protocol sha256 or role pens, or the "
                              "doors take a caller's protocol")


# ------------------------------------------------------------------------------------------------ bindings


def _lf_sha(p: Any) -> str:
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _raw_sha(p: Any) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _digest(obj: Any) -> str:
    if is_dataclass(obj) and not isinstance(obj, type):
        obj = asdict(obj)
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _origin(name: str) -> str | None:
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError):
        return None
    return spec.origin if spec is not None and spec.origin and spec.origin.endswith(".py") else None


def _imports(path: str, name: str) -> set[str]:
    """The `extended` modules a file imports (absolute or relative), as module names."""
    tree = ast.parse(Path(path).read_bytes())
    pkg = name if path.endswith("__init__.py") else name.rsplit(".", 1)[0]
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names if a.name.split(".")[0] == "extended"}
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = pkg.split(".")
                base = ".".join(parts[:len(parts) - node.level + 1] + ([node.module] if node.module else []))
            if base.split(".")[0] != "extended":
                continue
            out.add(base)
            out |= {f"{base}.{a.name}" for a in node.names if _origin(f"{base}.{a.name}")}
    return out


def closure_files(module: str) -> dict[str, str]:
    """{module: its source file} for `module` and every `extended` module it imports, transitively."""
    seen: dict[str, str] = {}
    todo = [module]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        src = _origin(name)
        if src is None:
            raise PartRefused(f"the module {name!r} has no source file to bind")
        seen[name] = src
        todo += sorted(_imports(src, name) - set(seen))
    return dict(sorted(seen.items()))


def code_closure(module: str) -> dict[str, str]:
    """{module: LF sha256 of its file} over `closure_files(module)`."""
    return {k: _lf_sha(v) for k, v in closure_files(module).items()}


def _canon(x: Any) -> Any:
    if isinstance(x, Mapping):
        return {str(k): _canon(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (set, frozenset)):
        return sorted(_canon(v) for v in x)
    if isinstance(x, (list, tuple)):
        return [_canon(v) for v in x]
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    raise PartRefused(f"a part's parameter is plain data (numbers, text, lists, maps), not {type(x).__name__}")


def part_sha(part: Mapping[str, Any]) -> str:
    """A part's binding: its factory id, canonical parameters, gate keys, declared data files (each by sha256), its
    space digest when declared, and its code closure."""
    pid = str(part["id"])
    return _digest({"id": pid, "params": _canon(part.get("params", {})), "keys": _canon(part.get("keys", [])),
                    "data": _canon(part.get("data", {})), "digest": part.get("digest"),
                    "code": code_closure(pid.partition(":")[0])})


def engine_sha(E: Engine) -> str:
    return _digest({m.__name__: code_closure(m.__name__) for m in E.modules().values()})


OBJECTIVE_MODULES = ("extended.wave42_r2", "extended.wave42", "extended.search_calendar")
DRIVER_MODULE = "extended.survey"


def driver_tree() -> Path:
    """The tree `extended.survey` was imported from (under a pin it must be the checkout: `check_process`)."""
    return _HERE


def entry_file() -> Path:
    """The entry script of the driver's own tree."""
    return _HERE / ENTRY_SCRIPT


def w42_script_file() -> Path:
    return _HERE / W42_SCRIPT


def objective_code() -> dict[str, Any]:
    """What `objective.code_sha256` binds (m-4): the objective's modules, the driver's own closure, the entry script
    and W42-R2's application script, each file by its LF sha256 (the application script `None` while it is not in the
    tree; a real pin then refuses at the values' provenance, which loads it)."""
    def lf(p: Path) -> str | None:
        return _lf_sha(p) if p.is_file() else None
    return {"objective": {m: code_closure(m) for m in OBJECTIVE_MODULES}, "driver": code_closure(DRIVER_MODULE),
            ENTRY_SCRIPT: lf(entry_file()), W42_SCRIPT: lf(w42_script_file())}


def objective_code_sha() -> str:
    return _digest(objective_code())


def build_part(part: Mapping[str, Any], *, fixture: bool) -> Any:
    """The part its factory builds from its declared parameters (F-2): `module:function(**params)`."""
    pid = str(part["id"])
    mod, _, attr = pid.partition(":")
    if not attr:
        raise PartRefused(f"a part's id is module:function, got {pid!r}")
    if not fixture and not mod.startswith("extended."):
        raise PartRefused(f"under a pin a part is this repository's own (extended.), not {mod!r}")
    factory = getattr(importlib.import_module(mod), attr)
    return factory(**dict(part.get("params", {})))


def _lexically_inside(p: Path | str, d: Path | str) -> bool:
    """`p` inside `d` by their unresolved paths, normalised lexically (`reader._under`'s convention): no link is
    followed, so a clean checkout's junctions to the licensed data stay inside it (Q-186 M-1)."""
    a, b = os.path.normcase(os.path.abspath(p)), os.path.normcase(os.path.abspath(d))
    return a.startswith(b.rstrip("\\/") + os.sep)


def _is_link(p: Path) -> bool:
    return os.path.islink(p) or bool(getattr(os.path, "isjunction", lambda _p: False)(p))


def data_path_problem(rel: Any, root: Path | None = None) -> str | None:
    """Q-186 M-1: None when `rel` (a relative path, `/`-separated) names a path inside `root` by its unresolved path,
    every link on the way one of `DATA_LINKS` where it stands; else what is wrong."""
    root = Path(ROOT if root is None else root)
    if not isinstance(rel, str) or not rel or "\\" in rel or os.path.isabs(rel) or Path(rel).drive:
        return "not a relative /-separated path"
    if ":" in rel:
        return "a ':' in the path (a drive or an NTFS stream)"
    parts = rel.split("/")
    if any(x in ("", ".", "..") for x in parts):
        return "an empty, '.' or '..' component"
    if not _lexically_inside(root / rel, root):
        return "outside the repository"
    for i in range(len(parts)):
        sub = "/".join(parts[:i + 1])
        if _is_link(root / sub) and sub not in DATA_LINKS:
            return f"passes through the link {sub} (only {list(DATA_LINKS)} may be links)"
    return None


def check_data(spec: "Spec") -> None:
    """Every data file a part declares is inside the repository by its unresolved path, passes through no link but
    the licensed data's two junctions (`data_path_problem`), exists and hashes (raw bytes) to its declared sha256."""
    for k in PART_NAMES:
        for rel, sha in spec.parts[k].get("data", {}).items():
            why = data_path_problem(rel)
            p = ROOT / str(rel)
            if why is None and not p.is_file():
                why = "missing"
            if why is None and _raw_sha(p) != sha:
                why = "not its declared sha256"
            if why is not None:
                raise PartRefused(f"REFUSED: the part {k}'s data file {rel}: {why} (M-4, Q-186 M-1)")


def check_bindings(spec: "Spec", E: Engine) -> dict[str, Any]:
    """Every binding recomputed and compared with the declaration's: the parts, the engine and the objective's code."""
    got = {k: part_sha(spec.parts[k]) for k in PART_NAMES}
    got["engine"] = engine_sha(E)
    got["objective_code"] = objective_code_sha()
    want = {k: spec.parts[k]["sha256"] for k in PART_NAMES}
    want["engine"] = spec.parts["engine"]["sha256"]
    want["objective_code"] = spec.raw["objective"]["code_sha256"]
    off = [k for k in got if got[k] != want[k]]
    if off:
        raise PartRefused(f"REFUSED: the binding(s) {off} differ from the declaration's (F-2): "
                          + "; ".join(f"{k} declared {want[k][:12]}, here {got[k][:12]}" for k in off))
    return got


def searched_levers() -> frozenset[str]:
    """The allowlist (F-8): the searched lever ids of the lever table. The side itself is a declared rule, never a
    lever; T1 (signal source) and T5 (entry type) choose the trigger and so its own side relative to a level -- the
    trigger's side, held by the no-harm floor -- which the declaration's red team reads (n-2)."""
    from extended import lever_space as LS
    return frozenset(k for k, v in LS.LEVERS.items() if v.cls == LS.SEARCHED)


def check_levers(space: Any) -> None:
    allowed = searched_levers()
    bad = [d.name for d in space.dims if str(getattr(d, "lever", "")) not in allowed]
    if bad:
        raise PartRefused(f"REFUSED: the dimension(s) {bad} are not searched levers of the lever table (an allowlist, "
                          "F-8)")


def _space_canon(x: Any) -> Any:
    if callable(x):
        return f"{getattr(x, '__module__', '')}:{getattr(x, '__qualname__', type(x).__name__)}"
    if is_dataclass(x) and not isinstance(x, type):
        return {f.name: _space_canon(getattr(x, f.name)) for f in fields(x)}
    if isinstance(x, Mapping):
        return {str(k): _space_canon(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (set, frozenset)):
        return sorted(str(_space_canon(v)) for v in x)
    if isinstance(x, (list, tuple)):
        return [_space_canon(v) for v in x]
    return x if isinstance(x, (int, float, str, bool)) or x is None else str(x)


def space_digest(space: Any) -> str:
    """The built space's canonical digest (sets sorted: no hash-seed dependence), compared with the declared one."""
    return _digest(_space_canon(space))


# ------------------------------------------------------------------------------------------------ under a pin


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def tree_problems() -> list[str]:
    """M-4: every change in the tree, untracked files counted (only git-ignored files are allowed)."""
    r = _git("status", "--porcelain", "--untracked-files=all")
    if r.returncode:
        return [f"git status failed: {r.stderr.strip()[:200]}"]
    return [line[3:] for line in r.stdout.splitlines() if len(line) > 3]


def untracked_modules(modules: Sequence[str]) -> list[str]:
    """M-4: each bound module's file a tracked file of this repository (inside `ROOT`, in git's index)."""
    bad = []
    for m in modules:
        for name, src in closure_files(m).items():
            p = Path(src)
            if not _inside(p, ROOT):
                bad.append(f"{name} ({src}: outside the repository)")
                continue
            rel = p.resolve().relative_to(ROOT.resolve()).as_posix()
            if _git("ls-files", "--error-unmatch", rel).returncode:
                bad.append(f"{name} ({rel}: not tracked)")
    return bad


def invocation_problems(root: Path, declaration: Path, *, argv: Sequence[str] | None = None, flags: Any = None,
                        env: Mapping[str, str] | None = None) -> list[str]:
    """Q-186 m-4: what is wrong with the process's own invocation for a pinned survey (empty when nothing is):
    `sys.orig_argv` is exactly `[python, scripts/survey_run.py, <the declaration>]` (each normalised: the script
    against `root`'s entry script, the declaration as the entry script reads it, `root / arg`), so `-c` (a `runpy`
    wrapper), `-m`, `-i`, `-X` and every other flag refuse; not interactive or inspecting; no `PYTHONSTARTUP`,
    `PYTHONINSPECT` or `PYTHONPATH` in the environment."""
    argv = list(sys.orig_argv if argv is None else argv)
    flags = sys.flags if flags is None else flags
    env = os.environ if env is None else env
    out = []

    def same(a: Path | str, b: Path | str) -> bool:
        return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
    bad_argv = len(argv) != 3 or argv[1].startswith("-") or argv[2].startswith("-") or \
        not same(argv[1], Path(root) / ENTRY_SCRIPT) or not same(Path(root) / argv[2], declaration)
    if bad_argv:
        out.append(f"the process was invoked as {argv[1:]!r}, not exactly [{ENTRY_SCRIPT!r}, <the declaration>] "
                   "(no -c, -m, -i, -X or other flag)")
    for f in ("interactive", "inspect"):
        if getattr(flags, f, 0):
            out.append(f"the interpreter's {f} flag is set")
    out += [f"{k} is set" for k in INVOCATION_ENV if env.get(k)]
    return out


def check_process(results_dir: Path, modules: Sequence[str], declaration: Path) -> dict[str, str]:
    """M-4: under a pin, the process is the entry script, invoked exactly (`invocation_problems`), inside a clean run
    of a clean tree, every bound module tracked, the results folder `ROOT/results`. Returns the commit and the entry
    script's sha256."""
    main = R._main_script()
    if main is None or main != (ROOT / ENTRY_SCRIPT).resolve():
        raise PartRefused(f"REFUSED: a pinned survey runs only as {ENTRY_SCRIPT} (its __main__ is {main}): no "
                          "in-process call, so no step can be patched (M-4)")
    inv = invocation_problems(ROOT, Path(declaration))
    if inv:
        raise PartRefused(f"REFUSED: a pinned survey is invoked as `python {ENTRY_SCRIPT} prereg/F-NN_<name>.md` "
                          f"and nothing else (Q-186 m-4): {inv}")
    try:
        R._clean_run(ROOT, "a pinned survey")
    except R.ReadRefused as e:
        raise PartRefused(f"REFUSED: a pinned survey runs inside a clean run: {e}") from e
    held = lock_problem()
    if held:
        raise PartRefused(f"REFUSED: a pinned survey runs under run.lock, held by this run (Q-186b F-4): {held}")
    where = localappdata_problem()
    if where:
        raise PartRefused(f"REFUSED: the runs folder is the Windows known folder's (Q-186b F-4): {where}")
    dirty = tree_problems()
    if dirty:
        raise PartRefused(f"REFUSED: under a pin the tree is clean, untracked files counted: {dirty[:5]}")
    bad = untracked_modules(modules)
    if bad:
        raise PartRefused(f"REFUSED: under a pin every bound module is a tracked file of this repository: {bad[:5]}")
    if results_dir.resolve() != (ROOT / "results").resolve():
        raise PartRefused(f"REFUSED: a pinned survey writes only under {ROOT / 'results'}, not {results_dir}")
    if os.path.normcase(str(driver_tree())) != os.path.normcase(str(ROOT.resolve())):
        raise PartRefused(f"REFUSED: the driver's tree {driver_tree()} is not the checkout {ROOT}: the bound entry "
                          f"script and {W42_RULE}'s script are the checkout's own (m-4)")
    return {"commit": R._commit(ROOT, "a pinned survey"), "entry_sha256": _raw_sha(main)}


# ------------------------------------------------------------------------------------------------ the declaration


def _int(x: Any, what: str) -> int:
    if not isinstance(x, int) or isinstance(x, bool):
        raise SpecRefused(f"{what} is an explicit integer, got {x!r}")
    return int(x)


def _ints(xs: Any, what: str) -> tuple[int, ...]:
    if not isinstance(xs, list) or not xs:
        raise SpecRefused(f"{what} is a list of integers")
    return tuple(_int(x, what) for x in xs)


def _num(x: Any, what: str) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise SpecRefused(f"{what} is a finite number, got {x!r}")
    return float(x)


@dataclass(frozen=True)
class Spec:
    """The declaration's survey-spec block, checked."""

    raw: Mapping[str, Any]
    prereg_id: str
    survey_n: int
    method: str
    survey_seed: int
    max_proposals: int
    rounds: int
    round_seed: int
    round_kw: Mapping[str, Any]
    measure: str
    blocks: tuple[tuple[str, str], ...]
    seeds: tuple[int, ...]
    horizon: int
    protocol_sha256: str
    baselines: tuple[str, ...]
    baseline_seed: int
    candidates: int
    reread_seeds: tuple[int, ...]
    z: float
    no_harm_margin: float
    margin_row: str
    values_row: str
    plateau_rule: Mapping[str, Any]
    plateau_seed: int
    plateau_box_seed: int | None
    parts: Mapping[str, Any]
    #: Q-234 item 3: the screen's declared size (`SCREEN_KEYS`), or None (one size: every read the deciding one)
    screen: Mapping[str, Any] | None = None
    #: Q-247 item 2: the plateau's own seeds (a subset of the re-read seeds), or None (the plateau reads the re-read's)
    plateau_seeds: tuple[int, ...] | None = None
    #: Q-290 (text 3): the grid (`survey_grid.Grid`) under the method `grid`, else None; the deciding size's start
    #: stride and offset (1 and 0, every start, unless the protocol declares them)
    grid: Any = None
    start_stride: int = 1
    start_offset: int = 0

    @property
    def stop_after(self) -> str | None:
        """Q-290: the stage the run ends after (`survey_grid.STOP_AFTER`), or None (the whole pipeline)."""
        return None if self.grid is None else self.grid.stop_after


def _block(raw: bytes) -> dict[str, Any]:
    found = SPEC_FENCE.findall(raw.replace(b"\r\n", b"\n"))
    if len(found) != 1:
        raise SpecRefused(f"a search declaration carries exactly one ```survey-spec block, found {len(found)}")
    try:
        out = json.loads(found[0].decode("utf-8"))
    except ValueError as e:
        raise SpecRefused(f"the survey-spec block is not JSON (a template placeholder left in?): {e}") from e
    if not isinstance(out, dict):
        raise SpecRefused("the survey-spec block is a JSON object")
    return out


def load_spec(raw: bytes | str) -> Spec:
    """The one survey-spec block of a declaration's bytes (the module docstring), or `SpecRefused`."""
    s = _block(raw.encode("utf-8") if isinstance(raw, str) else raw)
    if set(s) - {SCREEN, GRID} != set(SPEC_KEYS) or not set(SPEC_KEYS) <= set(s):
        raise SpecRefused(f"the survey-spec keys are exactly {sorted(SPEC_KEYS)}, with the optional {SCREEN!r} (Q-234) "
                          f"and {GRID!r} (Q-290), got {sorted(s)}")
    gridded = isinstance(s.get("survey"), dict) and s["survey"].get("method") == GRID
    if gridded != (GRID in s):                      # Q-290: the grid key under the method `grid`, and only there
        raise SpecRefused(f"the survey's method is {GRID!r} exactly when the block carries its {GRID!r} key (Q-290), "
                          f"got the method {s.get('survey', {}).get('method')!r} with the key "
                          f"{'present' if GRID in s else 'absent'}")
    for k, want in SPEC_KEYS.items():
        opt = set(PLATEAU_OPTIONAL) if k == "plateau" else set(PROTOCOL_STRIDE) if k == "protocol" else set()
        need = set(want or ())
        if k == "rounds" and gridded:               # Q-290: a grid proposes nothing -- its count and seed only
            need = {"count", "seed"}
        if want is not None and (not isinstance(s[k], dict) or not need <= set(s[k]) <= need | opt):
            got = sorted(s[k]) if isinstance(s[k], dict) else type(s[k]).__name__
            raise SpecRefused(f"survey-spec {k} holds exactly {sorted(need)}, got {got}")
    pid = s["prereg_id"]
    if not isinstance(pid, str) or not re.fullmatch(r"F-\d+", pid):
        raise SpecRefused(f"a search is declared as a family F-NN, got {pid!r}")
    sv, rd, pr, bl, fi, pl, parts, nh, ob = (s[k] for k in ("survey", "rounds", "protocol", "baselines", "finalists",
                                                            "plateau", "parts", "no_harm", "objective"))
    if not isinstance(bl["names"], list) or tuple(bl["names"]) != BASELINES:
        raise SpecRefused(f"the baselines are exactly {BASELINES} (CHARTER 3.8 (b)), got {bl['names']!r}")
    seeds, reread = _ints(pr["seeds"], "a protocol seed"), _ints(fi["reread_seeds"], "a re-read seed")
    if len(set(reread)) != len(reread) or set(seeds) & set(reread):
        raise SpecRefused("the re-read seeds are distinct and fresh: disjoint from the selection seeds")
    plateau_seeds = None
    if "seeds" in pl:                                   # Q-247 item 2: the plateau's own seeds, among the re-read's
        plateau_seeds = _ints(pl["seeds"], "a plateau seed")
        if len(set(plateau_seeds)) != len(plateau_seeds) or not set(plateau_seeds) <= set(reread):
            raise SpecRefused("the plateau's seeds are distinct re-read seeds (fresh: disjoint from the selection and "
                              "screen seeds by the re-read seeds' own rule)")
    z = _num(fi["z"], "the finalists' z")
    if not z > 0:
        raise SpecRefused(f"the finalists' z is above zero, got {z!r}")
    if not isinstance(pr["sha256"], str) or not _HEX64.fullmatch(pr["sha256"]):
        raise SpecRefused("the protocol states its sha256 (Q-192's protocol_sha256)")
    margin = _num(nh["margin"], "the no-harm margin")
    if margin < 0 or not isinstance(nh["margin_row"], str) or not (nh["margin_row"] == FIXTURE_ROW or
                                                                 re.fullmatch(r"E-\d+", nh["margin_row"])):
        raise SpecRefused("the no-harm margin is a non-negative number with its decision row E-NNN")
    if ob["rule_id"] != W42_RULE or not isinstance(ob["values_row"], str) or \
            not (ob["values_row"] == FIXTURE_ROW or re.fullmatch(r"E-\d+", ob["values_row"])) or \
            not isinstance(ob["code_sha256"], str) or not _HEX64.fullmatch(ob["code_sha256"]):
        raise SpecRefused(f"the objective is {W42_RULE}'s, named by the row pinning its values file and its code's "
                          "sha256")
    rule = pl["rule"]
    if not isinstance(rule, dict) or rule.get("margin") != DELTA_STAR or rule.get("side") != "worse":
        raise SpecRefused("the plateau rule's margin is the word 'delta_star' (the rule's, never typed) and its side "
                          "'worse' (n-c)")
    for k in PART_NAMES:
        b = parts[k]
        keys = {"id", "params", "data", "sha256"} | ({"keys"} if k == "gate" else set()) | \
            ({"digest"} if k == "space" else set())
        if not isinstance(b, dict) or set(b) != keys or not isinstance(b["params"], dict) or \
                not isinstance(b["data"], dict) or not _HEX64.fullmatch(str(b["sha256"])) or \
                not all(isinstance(v, str) and _HEX64.fullmatch(v) for v in b["data"].values()):
            raise SpecRefused(f"the part {k} is {{{', '.join(sorted(keys))}}} (its data by sha256), got {b!r}")
    if not isinstance(parts["gate"]["keys"], list) or not parts["gate"]["keys"]:
        raise SpecRefused("the gate declares the keys it reads (F-10)")
    if parts["runner"]["id"] == TOPSTEP_RUNNER:       # the red team's m-2: F-13's seed block and screen size, at load
        from extended import survey_seeds as SVS

        try:
            SVS.check_spec_seeds(s)
        except SVS.ProvenanceRefused as e:
            raise SpecRefused(f"the Topstep survey's seeds or screen size are off its declared block (E-313, "
                              f"E-326 (3)): {e}") from e
    if not _HEX64.fullmatch(str(parts["space"]["digest"])):
        raise SpecRefused("the space declares its built digest (M-4)")
    if not isinstance(parts["engine"], dict) or set(parts["engine"]) != {"id", "sha256"}:
        raise SpecRefused("the engine is bound by {id, sha256}")
    grid, stride, offset = None, 1, 0
    if gridded:                                     # Q-290 (text 3's head item 14): the grid, its zero rounds, the stride
        from extended import survey_grid as SG

        try:
            grid = SG.check_grid(s[GRID], n=sv["n"], max_proposals=sv["max_proposals"], method=sv["method"])
        except SG.GridRefused as e:
            raise SpecRefused(f"the survey's grid is off its declared form (Q-290): {e}") from e
        if _int(rd["count"], "the rounds' count") != 0:
            raise SpecRefused(f"a grid runs no rounds: the rounds' count is 0, got {rd['count']!r}")
        if grid.stop_after == SG.SCREEN_STOP and s.get(SCREEN) is None:
            raise SpecRefused("a grid that stops after the screen declares its screen")
    if any(k in pr for k in PROTOCOL_STRIDE):
        if not all(k in pr for k in PROTOCOL_STRIDE):
            raise SpecRefused(f"the protocol declares both {list(PROTOCOL_STRIDE)} or neither")
        stride = _int(pr["start_stride"], "the protocol's start stride")
        offset = _int(pr["start_offset"], "the protocol's start offset")
        if stride < 1 or not 0 <= offset < stride:
            raise SpecRefused(f"the protocol's start stride is at least one and its offset below it, got {stride}, "
                              f"{offset}")
        if not gridded:
            raise SpecRefused("a protocol stride is declared by a grid's text only (Q-290); Q-234's deciding size "
                              "reads every start")
    out = Spec(raw=s, prereg_id=pid, survey_n=_int(sv["n"], "the survey size"), method=str(sv["method"]),
               survey_seed=_int(sv["seed"], "the survey seed"),
               max_proposals=_int(sv["max_proposals"], "max_proposals"),
               rounds=_int(rd["count"], "the rounds' count"), round_seed=_int(rd["seed"], "the rounds' seed"),
               round_kw={k: rd.get(k) for k in ROUND_KEYS} if not gridded else {}, measure=str(pr["measure"]),
               blocks=tuple((str(b[0]), str(b[1])) for b in pr["blocks"]), seeds=seeds,
               horizon=_int(pr["horizon"], "the horizon"), protocol_sha256=pr["sha256"], baselines=BASELINES,
               baseline_seed=_int(bl["seed"], "the baselines' seed"),
               candidates=_int(fi["candidates"], "the candidates' count"), reread_seeds=reread, z=z,
               no_harm_margin=margin, margin_row=nh["margin_row"], values_row=ob["values_row"],
               plateau_rule=dict(rule), plateau_seed=_int(pl["seed"], "the plateau seed"), plateau_seeds=plateau_seeds,
               plateau_box_seed=None if pl["box_seed"] is None else _int(pl["box_seed"], "the box seed"),
               parts=dict(parts), screen=_screen_spec(s.get(SCREEN), seeds, reread, _int(rd["count"], "the rounds"),
                                                      stop_after=None if grid is None else grid.stop_after),
               grid=grid, start_stride=stride, start_offset=offset)
    if out.rounds < 0 or out.candidates < 1 or out.survey_n < 1:
        raise SpecRefused("the rounds a count, the survey and the candidates at least one")
    return out


def _screen_spec(sc: Any, seeds: Sequence[int], reread: Sequence[int], rounds: int, *,
                 stop_after: str | None = None) -> Mapping[str, Any] | None:
    """Q-234 item 3: the screen key checked -- its own seeds (disjoint from the deciding and the re-read seeds), a
    start stride of at least one and an offset below it, its roles the survey and the first rounds in order (fewer
    than every round, so a deciding round follows), and at least one cell promoted. **Q-290** (text 3): a grid that
    stops after the screen (`stop_after` `screen`) reads the survey alone at it with zero rounds -- its roles exactly
    `["survey"]` -- and nothing follows."""
    if sc is None:
        return None
    if not isinstance(sc, dict) or set(sc) != set(SCREEN_KEYS):
        raise SpecRefused(f"survey-spec {SCREEN} holds exactly {sorted(SCREEN_KEYS)}, got {sc!r}")
    ss = _ints(sc["seeds"], "a screen seed")
    if len(set(ss)) != len(ss) or set(ss) & (set(seeds) | set(reread)):
        raise SpecRefused("the screen's seeds are distinct and its own: disjoint from the deciding and re-read seeds")
    stride, offset = _int(sc["start_stride"], "the screen's start stride"), _int(sc["start_offset"], "its offset")
    if stride < 1 or not 0 <= offset < stride:
        raise SpecRefused(f"the screen's start stride is at least one and its offset below it, got {stride}, {offset}")
    roles = sc["roles"]
    if stop_after is not None:                          # Q-290: the screen is the run's last stage
        if roles != ["survey"] or rounds != 0:
            raise SpecRefused(f"a grid that stops after the {stop_after} reads the survey alone at it with zero rounds: "
                              f"its roles ['survey'], got {roles!r} with {rounds} rounds")
        promote = _int(sc["promote"], "the promotion's count")
        if promote < 1:
            raise SpecRefused("the promotion re-reads at least one cell")
        return MappingProxyType({"seeds": ss, "start_stride": stride, "start_offset": offset, "roles": tuple(roles),
                                 "promote": promote})
    want = ["survey"] + [f"round-{i}" for i in range(1, len(roles) if isinstance(roles, list) else 0)]
    if not isinstance(roles, list) or roles != want or len(roles) - 1 >= rounds:
        raise SpecRefused(f"the screen's roles are the survey and the first rounds in order, fewer than every round "
                          f"({rounds}), got {roles!r}")
    promote = _int(sc["promote"], "the promotion's count")
    if promote < 1:
        raise SpecRefused("the promotion re-reads at least one cell")
    return MappingProxyType({"seeds": ss, "start_stride": stride, "start_offset": offset, "roles": tuple(roles),
                             "promote": promote})


def fixture_pin(path: Path | str) -> str:
    """A test's stand-in for a pin: honoured only outside `prereg/` and outside any `results/` folder."""
    return FIXTURE_PREFIX + _lf_sha(path)


def _inside(p: Path, d: Path) -> bool:
    try:
        Path(p).resolve().relative_to(Path(d).resolve())
        return True
    except ValueError:
        return False


def _decisions() -> str:
    dec = ROOT / "DECISIONS.md"
    return dec.read_text(encoding="utf-8") if dec.is_file() else ""


def _head_decisions() -> str:
    """The decision log as the checkout's commit holds it (m-1); empty outside git."""
    r = _git("show", "HEAD:DECISIONS.md")
    return r.stdout if r.returncode == 0 else ""


def _row(text: str, row_id: str) -> str | None:
    for line in text.splitlines():
        m = R.ROW.match(line)
        if m and m.group(1) == row_id:
            return line
    return None


def check_pinned(path: Path, sha: str, spec: Spec, *, results_dir: Path, pin_fixture: str | None) -> str:
    """The pin's decision row (`FIXTURE_ROW` under a fixture pin), else `NotPinned`; this repository's log only."""
    if pin_fixture is not None:
        if _inside(path, ROOT / "prereg"):
            raise NotPinned("REFUSED: a fixture pin never stands for a declaration under prereg/ (pin it by its row)")
        if "results" in {x.lower() for x in results_dir.resolve().parts}:
            raise NotPinned("REFUSED: a fixture-pinned survey writes outside any results/ folder")
        if pin_fixture != FIXTURE_PREFIX + sha:
            raise NotPinned(f"REFUSED: the fixture pin does not match the declaration's LF sha256 {sha[:12]}")
        return FIXTURE_ROW
    try:
        rel = path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError as e:
        raise NotPinned(f"REFUSED: {path} is not a file of this repository ({ROOT})") from e
    if not SEARCH_DECLARATION.fullmatch(rel) or not rel.startswith(f"prereg/{spec.prereg_id}_"):
        raise NotPinned(f"REFUSED: a search's declaration is prereg/{spec.prereg_id}_<name>.md, not {rel}")
    text = _decisions()
    pinned = R.pins(text).get(rel)
    if not pinned:
        raise NotPinned(f"REFUSED: {rel} is not pinned: no decision row carries its sha256")
    if pinned != {sha}:
        raise NotPinned(f"REFUSED: {rel} hashes to {sha[:12]}, its pin is {sorted(h[:12] for h in pinned)}: a change "
                        "is a new declaration")
    for line in text.splitlines():
        m = R.ROW.match(line)
        if m and f"`{rel}` sha256 `{sha}`" in line:
            return m.group(1)
    raise NotPinned(f"REFUSED: {rel}'s pin is in no decision row")


def _num_literal(x: float) -> str:
    return json.dumps(x)


VALUES_NAME = "w42_r2_values.csv"                        # W42-R2's OUTPUT_NAME, which the values' row names
_MARGIN_NAME = r"no[-_ ]harm[-_ ]margin"


#: the first numeric token after the margin's name, matched in full (sign, exponent and percent included, so each can
#: be refused)
_NUM_TOKEN = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?%?", re.ASCII)
#: Q-186c: an operator or a unit after the number, after optional whitespace -- the number is not the margin then
_AFTER_OPERATOR = re.compile(r"\s*(?:[/*^\u00d7\-\u2013\u2212:%\u2030]|per\s*cent\b|percent\b|bp\b)",
                             re.IGNORECASE)
#: Q-186c: all that may follow the number -- the end of the line, whitespace then a letter or `(`, or closing
#: punctuation (`` ` ``, `)`, `|`, `;` after optional whitespace; `.` or `,` before whitespace or the end)
_AFTER_ALLOWED = re.compile(r"\s*$|\s+[A-Za-z(]|\s*[`)|;]|[.,](?:\s|$)", re.ASCII)
#: what may stand between the margin's name and its number: spaces, backticks or asterisks, and one `is`, `of`, `at`,
#: `=` or `:`
_MARGIN_GAP = re.compile(r"[\s`*]*(?:(?:is|of|at|=|:)[\s`*]*)?", re.IGNORECASE)


def margin_row_carries(line: str, margin: float) -> bool:
    """Q-186 m-2, Q-186b F-3: the row names the no-harm margin, and the first number after that name (directly, or
    after `is`, `of`, `at`, `=` or `:`) is the margin: a plain ASCII decimal -- no sign, exponent or percent, not run on
    into another number (`0.0.5`, `0.0,05`) or a word, followed by no operator or unit (`/ * ^ x - : % per cent bp`,
    whitespace allowed before them) and by nothing but the end, whitespace then a letter or `(`, or closing
    punctuation -- whose float equals it exactly; and the name occurs once in the row. So 0.0055, 0.0051, 10.005,
    -0.005, 0.005e-3, 0.005 %, 0.005/2, 0.005-0.01, "not 0.005" and "0.01 replaced: ... now 0.005" never stand for
    0.005 (Q-186c)."""
    names = list(re.finditer(_MARGIN_NAME, line, re.IGNORECASE))
    if len(names) != 1:                                     # Q-186c: named twice ("0.01 replaced: ... now 0.005")
        return False
    name = names[0]
    tok = _NUM_TOKEN.search(line, name.end())
    if tok is None or not _MARGIN_GAP.fullmatch(line[name.end():tok.start()]):
        return False
    t = tok.group(0)
    if t[0] in "+-":
        return False
    if t.endswith("%"):
        return False
    if "e" in t.lower():
        return False
    rest = line[tok.end():]                                 # a run-on (0.0.5, 0.0,05, 0.005x) fails _AFTER_ALLOWED
    if _AFTER_OPERATOR.match(rest):
        return False
    if not _AFTER_ALLOWED.match(rest):
        return False
    return float(t) == float(margin)


def values_row_carries(line: str, values_sha: str, values_name: str = VALUES_NAME) -> bool:
    """Q-186 m-2, Q-186b F-3: the row names `W42-R2` (never `W42-R20`), its values file as a whole word (never
    `old_w42_r2_values.csv.bak`) and carries the file's sha256 as a whole 64-hex word."""
    return re.search(re.escape(W42_RULE) + r"(?!\d)", line) is not None and \
        re.search(r"(?<![\w.])" + re.escape(values_name) + r"(?![\w.])", line) is not None and \
        re.search(r"(?<![0-9a-f])" + re.escape(values_sha) + r"(?![0-9a-f])", line) is not None


def check_rows(spec: Spec, pin_row: str, values_sha: str, fixture: bool, values_name: str = VALUES_NAME) -> None:
    """The margin's row and the values' row: each a row of this repository's log before the declaration's pin row, the
    margin's naming the no-harm margin and carrying its number (`margin_row_carries`), the values' naming W42-R2 and
    its file and carrying the file's sha256 (`values_row_carries`). Under a fixture pin a row may be `FIXTURE_ROW`;
    any other row is checked as under a pin."""
    text = _decisions()
    pin_n = None if pin_row == FIXTURE_ROW else int(pin_row[2:])
    for what, rid, carries, must in (
            ("the no-harm margin's", spec.margin_row, lambda ln: margin_row_carries(ln, spec.no_harm_margin),
             f"the no-harm margin {_num_literal(spec.no_harm_margin)}"),
            (f"{W42_RULE}'s values'", spec.values_row, lambda ln: values_row_carries(ln, values_sha, values_name),
             f"{W42_RULE}, {values_name} and sha256 {values_sha}")):
        if rid == FIXTURE_ROW:
            if not fixture:
                raise NotPinned(f"REFUSED: {what} row is a decision row under a pin, not {FIXTURE_ROW!r}")
            continue
        line = _row(text, rid)
        if line is None:
            raise NotPinned(f"REFUSED: {what} row {rid} is not a row of DECISIONS.md")
        if pin_n is not None and int(rid[2:]) >= pin_n:
            raise NotPinned(f"REFUSED: {what} row {rid} does not come before the declaration's pin row {pin_row}")
        if not carries(line):
            raise NotPinned(f"REFUSED: {what} row {rid} does not carry {must!r}")


def check_once(sha: str, results_dir: Path, name: str) -> None:
    """F-5, m-1: no output of this run's names in the folder, no variants row of this declaration, and no finalists'
    token or row naming this run's outputs in the decision log -- as the tree holds it and as its commit does."""
    there = [f"{name}_{o}.csv" for o in OUTPUTS if (results_dir / f"{name}_{o}.csv").exists()]
    if there:
        raise RunRepeated(f"REFUSED: {there} exist in {results_dir}: a result is never overwritten")
    if any(r.get("params", {}).get("_declaration_sha256") == sha for r in _existing_rows(results_dir / "variants.jsonl")):
        raise RunRepeated(f"REFUSED: the variants ledger in {results_dir} already counts a run of this declaration "
                          f"({sha[:12]}): a survey is run once")
    for text in (_decisions(), _head_decisions()):
        if any(t.get("sha") == sha for t in R.heldout_tokens(text, "finalists")):
            raise RunRepeated(f"REFUSED: a finalists' token for this declaration ({sha[:12]}) is in the log")
        hit = [f"{name}_{o}" for o in OUTPUTS if f"{name}_{o}" in text]
        if hit:
            raise RunRepeated(f"REFUSED: the decision log already records this run ({hit[0]}): a survey is run once")


def _once_records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError as e:
            raise RunRepeated(f"REFUSED: the once-record {path} line {i} is not JSON ({e}): it is append-only and "
                              "read whole, so a damaged record refuses every run") from e
        if not isinstance(rec, dict) or not isinstance(rec.get("declaration_sha256"), str):
            raise RunRepeated(f"REFUSED: the once-record {path} line {i} names no declaration_sha256")
        out.append(rec)
    return out


def once_location_problem(path: Path, root: Path | None = None) -> str | None:
    """Q-186 m-5, Q-186c n-3: the once-record lies outside the checkout (by its unresolved and its resolved path), and
    its markers' folder beside it is neither a link nor a git checkout (a clean run of that name), so no
    `run_clean.py --discard` or `--remove` of a checkout can reach either."""
    root = Path(ROOT if root is None else root)
    if _lexically_inside(path, root) or _inside(path, root):
        return f"the once-record {path} lies inside the checkout {root}"
    markers = Path(path).parent / Path(path).stem           # beside the log: only a link or a checkout moves it
    if _is_link(markers):
        return f"the once-markers' folder {markers} is a link (a junction could lead it into a checkout)"
    if os.path.lexists(markers / ".git"):
        return f"the once-markers' folder {markers} is a git checkout (a clean run of that name): --remove would drop it"
    return None


def once_marker(path: Path, sha: str) -> Path:
    """Q-186b F-4: the declaration's exclusive marker beside the log: `<log's folder>/<log's stem>/<sha256>.json`."""
    path = Path(path)
    return path.parent / path.stem / f"{sha}.json"


def check_once_record(sha: str, path: Path) -> None:
    """Q-186 m-5, Q-186b F-4: no earlier run of this declaration (its LF sha256): no marker, and no line in the
    append-only log."""
    marker = once_marker(path, sha)
    if os.path.lexists(marker):
        raise RunRepeated(f"REFUSED: the once-marker {marker} exists: this declaration ({sha[:12]}) has run (a survey is "
                          "run once, from any checkout)")
    seen = [r for r in _once_records(Path(path)) if r["declaration_sha256"] == sha]
    if seen:
        raise RunRepeated(f"REFUSED: the once-record {path} already holds a run of this declaration ({sha[:12]}: run "
                          f"{seen[0].get('run_id')!r}, commit {str(seen[0].get('commit'))[:12]!r}): a survey is run "
                          "once, from any checkout")


def record_once(sha: str, path: Path, record: Mapping[str, Any]) -> str:
    """Q-186 m-5, Q-186b F-4, before the first cell: checked again; the marker created exclusively (`O_CREAT |
    O_EXCL`: of two runs that both passed the check, exactly one creates it, the other refuses); then one line
    appended to the log (never rewritten). Returns the line, which the entry script prints."""
    path = Path(path)
    check_once_record(sha, path)
    marker = once_marker(path, sha)
    marker.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps({**dict(record), "declaration_sha256": sha}, sort_keys=True, default=str)
    try:
        fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0))
    except FileExistsError as e:
        raise RunRepeated(f"REFUSED: another run of this declaration ({sha[:12]}) created the once-marker {marker} "
                          "first: a survey is run once") from e
    with os.fdopen(fd, "wb") as fh:
        fh.write((line + "\n").encode("utf-8"))
        fh.flush()
        os.fsync(fh.fileno())
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return line


FOLDERID_LOCAL_APP_DATA = "F1B32785-6FBA-4FCF-9D55-7B8E7F157091"
_UNSET: Any = object()


def known_local_appdata() -> Path | None:
    """The Windows known folder LocalAppData (`SHGetKnownFolderPath`, through ctypes), None where it cannot be read."""
    if os.name != "nt":
        return None
    import ctypes
    import uuid
    guid = (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(FOLDERID_LOCAL_APP_DATA).bytes_le)
    out = ctypes.c_wchar_p()
    hr = ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(out))
    try:
        return Path(out.value) if hr == 0 and out.value else None
    finally:
        ctypes.windll.ole32.CoTaskMemFree(out)


def localappdata_problem(env: Mapping[str, str] | None = None, known: Any = _UNSET,
                         runs_dir: Path | None = None) -> str | None:
    """Q-186b F-4, under a pin: the `LOCALAPPDATA` variable (from which `RUNS_DIR`, the clean checkouts and the
    once-record are placed) is the Windows known folder, and `RUNS_DIR` lies in it; else what differs."""
    env = os.environ if env is None else env
    k = known_local_appdata() if known is _UNSET else known
    v = env.get("LOCALAPPDATA")
    runs = Path(RUNS_DIR if runs_dir is None else runs_dir)

    def norm(x: Any) -> str:
        return os.path.normcase(os.path.abspath(x))
    if k is None:
        return "the Windows known folder LocalAppData cannot be read"
    if not v or norm(v) != norm(k):
        return f"LOCALAPPDATA is {v!r}, not the Windows known folder {k}"
    if norm(runs) != norm(Path(k) / "stage2-extended-runs"):
        return f"the runs folder {runs} is not the known folder's {Path(k) / 'stage2-extended-runs'}"
    return None


def lock_problem(start: Path | None = None, env: Mapping[str, str] | None = None) -> str | None:
    """Q-186b F-4, Q-186c, under a pin: `run.lock` at the main repository's root is held, and by this run -- the
    lock's job equal to `S2X_LOCK_HOLDER` and to this clean run's name (`S2X_CLEAN_RUN`), as `run_clean.py --hours
    --mem-gb` sets both to its `--name` (no pid is checked: `set-pid` follows the launch); else what is wrong."""
    from extended import lock_guard as LG
    env = os.environ if env is None else env
    root = LG.main_root(ROOT if start is None else start)
    if root is None:
        return "the main repository's root cannot be found, so run.lock cannot be checked"
    lock = root / LG.LOCK_NAME
    if not lock.exists():
        return f"run.lock is not held at {root}: a pinned survey runs under it (run_clean.py --hours --mem-gb)"
    shown, job = LG._job(lock)
    holder = env.get(LG.LOCK_HOLDER_ENV)
    if job is None or holder != job:
        return f"run.lock is held by {shown}, and this run's {LG.LOCK_HOLDER_ENV} is {holder!r}"
    if env.get(CLEAN_RUN_ENV) != job:                       # Q-186c: run_clean takes the lock under its own --name
        return (f"run.lock is held by {shown}, and this clean run is {env.get(CLEAN_RUN_ENV)!r}: a holder name typed "
                "by hand is not this run's lock")
    return None


# ------------------------------------------------------------------------------------------------ the objective


@dataclass(frozen=True)
class Objective:
    """W42-R2's pinned values as the survey reads them (the module docstring)."""

    values: Mapping[str, Any]
    values_sha256: str
    delta: float
    limits: tuple[Mapping[str, Any], ...]                      # name, direction <= / >=, bound, vacuous
    check_level: float
    floor: float
    fee_unit: float
    guards: Mapping[str, Any]


#: the names the survey reads from W42-R2's module: its tables and its limits (the headroom-corrected values and the
#: floor on the median `net_month_12`, E-296), and the public scoring path it re-exports; every other name the survey
#: reads (the composite's tables, the null journeys, delta*'s constants, the calendars) is W42-R1's, whose code W42-R2
#: runs unchanged (`wave42_r2`'s docstring: "one code path")
W42_R2_NAMES = ("RULE_ID", "OUTPUT_NAME", "APPLY_SCRIPT", "LIMITS", "REQUIRED", "HORIZONS", "CONSTANTS",
                "limit_estimate", "limit_check", "limit_per_seed_sd", "composite_per_seed", "null_composites",
                "do_nothing_floor", "above_floor", "values_from_rows")


class ObjectiveRule(types.ModuleType):
    """W42-R2 as the survey calls it (the module docstring): `W42_R2_NAMES` from `extended.wave42_r2`, every other
    name looked up on `extended.wave42` at call time (so a value set there -- a pinned calendar sha -- is the one read).
    Its `__file__` is W42-R2's module, whose raw sha256 the values' sidecar records."""

    def __init__(self, r2: Any, r1: Any) -> None:
        super().__init__("extended.survey.objective_rule", "W42-R2 over W42-R1's code (E-296, E-299)")
        self.__file__ = r2.__file__
        self._r2, self._r1 = r2, r1
        for n in W42_R2_NAMES:
            setattr(self, n, getattr(r2, n))

    def __getattr__(self, name: str) -> Any:
        if name.startswith("__") or name in ("_r1", "_r2") or name in W42_R2_NAMES:
            raise AttributeError(f"{name}: a W42-R2 name never falls back to W42-R1's" if name in W42_R2_NAMES
                                 else name)
        return getattr(self._r1, name)


_RULE: list[Any] = []


def _wave42() -> Any:
    """The objective's rule, W42-R2 (`ObjectiveRule`), one object a process."""
    if not _RULE:
        from extended import wave42, wave42_r2
        if wave42_r2.PARENT_RULE_ID != wave42.RULE_ID or wave42_r2.RULE_ID != W42_RULE:
            raise PartRefused(f"REFUSED: extended.wave42_r2 is not {W42_RULE} over {wave42.RULE_ID}")
        _RULE.append(ObjectiveRule(wave42_r2, wave42))
    return _RULE[0]


def read_values(path: Path, W: Any | None = None) -> dict[str, Any]:
    """W42-R2's output, `key` / `value_json` rows (W42-R1's section 9.1 row schema, which W42-R2 keeps), into its
    values dict by the rule's own `values_from_rows`."""
    import csv as _csv
    import io

    W = W or _wave42()
    rows = list(_csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8"))))
    if not rows or set(rows[0]) != {"key", "value_json"}:
        raise SpecRefused(f"REFUSED: {path.name} is not {W42_RULE}'s output: its columns are key and value_json")
    try:
        return W.values_from_rows(rows)
    except ValueError as e:
        raise SpecRefused(f"REFUSED: {path.name}: {e}") from e


def _sidecar(side: Path) -> dict[str, Any]:
    """A sidecar manifest as a JSON object, or `SpecRefused` (Q-186 n-5: a malformed sidecar refuses as the spec's)."""
    try:
        man = json.loads(side.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        raise SpecRefused(f"REFUSED: the sidecar {side.name} is not JSON: {e}") from e
    if not isinstance(man, dict):
        raise SpecRefused(f"REFUSED: the sidecar {side.name} is not a JSON object")
    return man


def _w42_apply() -> Any:
    """W42-R2's application script, loaded by its path in this checkout, for its own `commit_problem` (m-3)."""
    p = ROOT / W42_SCRIPT
    if not p.is_file():
        raise PartRefused(f"REFUSED: {W42_SCRIPT} is not in this checkout: the values' provenance is checked by its "
                          "own commit rule")
    from extended import survey_reading as RD

    try:                    # Q-247 fix round: registered before it runs (its dataclasses read sys.modules)
        return RD.load_script(p, "_survey_wave42_r2_apply")
    except RD.ReadingRefused as e:
        raise PartRefused(str(e)) from e


def _verify_result(p: Path) -> tuple[bool, str]:
    """`extended.results.verify_result` (it puts the vendored tree on sys.path: a pinned survey's own process)."""
    from extended.results import verify_result
    try:
        return verify_result(p)
    except Exception as e:                                   # a manifest off the vendored form fails closed
        return False, f"{type(e).__name__}: {e}"


_SHA40 = re.compile(r"[0-9a-f]{40}")
W42_PIN_FILE = "config/w42_r2_pin.json"                 # wave42_r2_apply.PIN_FILE: the checkout's W42-R2 pin


def _git_in(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def head_pinned_commit(repo: Path) -> str | None:
    """Q-186c n-1: W42-R2's pinned commit as the run's commit holds it (`git show HEAD:config/w42_r2_pin.json`, never
    the working tree, which `--skip-worktree` could hide from `git status`); None when HEAD has no pin file;
    `SpecRefused` when it is malformed (not JSON, not an object, its `commit` not 40 hex)."""
    r = _git_in(Path(repo), "show", f"HEAD:{W42_PIN_FILE}")
    if r.returncode:
        return None
    try:
        got = json.loads(r.stdout)
    except ValueError as e:
        raise SpecRefused(f"REFUSED: HEAD's {W42_PIN_FILE} is not JSON: {e}") from e
    c = got.get("commit") if isinstance(got, dict) else None
    if not (isinstance(c, str) and _SHA40.fullmatch(c)):
        raise SpecRefused(f"REFUSED: HEAD's {W42_PIN_FILE} names no commit (40 hex): {r.stdout[:120]!r}")
    return c


def values_provenance_problems(man: Mapping[str, Any], csv_path: Path, *, repo: Path | None = None,
                               apply: Any = None, verify: Callable[[Path], tuple[bool, str]] | None = None
                               ) -> list[str]:
    """Q-186 m-3, Q-186b F-2, under a pin: W42-R2's values file is a pinned application -- `parameters.pinned_commit`
    40 hex and equal to the run's commit's pin (`head_pinned_commit`: HEAD's `config/w42_r2_pin.json`); the
    manifest's `git_commit` 40 hex and clean (no `-dirty`), a commit of this repository (`git cat-file -e`) and an
    ancestor of the run's HEAD (`git merge-base --is-ancestor`); `wave42_r2_apply.commit_problem(repo, pinned_commit,
    head=git_commit)` None (the pinned commit itself, or a descendant touching none of W42-R2's imported files, W42-R1's
    among them: the rule's own test) -- and `extended.results.verify_result` passes. Empty when all hold."""
    params = man.get("parameters") if isinstance(man.get("parameters"), Mapping) else {}
    pin, head = params.get("pinned_commit"), man.get("git_commit")
    out = []
    if not (isinstance(pin, str) and _SHA40.fullmatch(pin)):
        out.append(f"its parameters.pinned_commit is {pin!r}, not 40 hex: not a pinned application")
    if not isinstance(head, str) or not _SHA40.fullmatch(head.removesuffix("-dirty")):
        out.append(f"its git_commit is {head!r}, not 40 hex")
    elif head.endswith("-dirty"):
        out.append(f"its git_commit {head!r} is -dirty: written from an uncommitted tree")
    if not out:
        repo_ = Path(ROOT if repo is None else repo)
        A = apply or _w42_apply()
        mine = head_pinned_commit(repo_)
        if pin != mine:
            out.append(f"its pinned_commit {str(pin)[:12]} is not this checkout's pin ({W42_PIN_FILE}: {mine!r})")
        elif _git_in(repo_, "cat-file", "-e", f"{head}^{{commit}}").returncode:
            out.append(f"its git_commit {str(head)[:12]} is no commit of this repository")
        elif _git_in(repo_, "merge-base", "--is-ancestor", head, "HEAD").returncode:
            out.append(f"its git_commit {str(head)[:12]} is not an ancestor of this run's HEAD")
        else:
            why = A.commit_problem(repo_, pin, head=head)
            if why is not None:
                out.append(f"{W42_RULE}'s commit rule refuses it: {why}")
    ok, msg = (verify or _verify_result)(Path(csv_path))
    if not ok:
        out.append(f"verify_result: {msg}")
    return out


def load_objective(W: Any) -> Objective:
    """W42-R2's result file by name, its sidecar checked (C-1), its public functions required, its floor self-checked,
    every limit set (m-2)."""
    missing = [n for n in W42_PUBLIC if not callable(getattr(W, n, None))]
    eps = getattr(W, "DO_NOTHING_EPS", None)
    if isinstance(eps, bool) or not isinstance(eps, (int, float)) or not (math.isfinite(eps) and eps > 0):
        missing.append("DO_NOTHING_EPS")
    if missing:
        raise PartRefused(f"REFUSED: {W42_RULE}'s public functions {missing} are not on this commit (the survey calls the "
                          "rule's own code, never a copy of it)")
    p = ROOT / "results" / W.OUTPUT_NAME
    side = Path(f"{p}.manifest.json")
    if not p.is_file() or not side.is_file():
        raise SpecRefused(f"REFUSED: {W42_RULE}'s output {p.name} and its sidecar are both required")
    man = _sidecar(side)
    params = man.get("parameters") or {}
    if not isinstance(params, dict):
        raise SpecRefused(f"REFUSED: {W42_RULE}'s sidecar {side.name}: its parameters are not a JSON object")
    values = read_values(p, W)
    rule_sha = _raw_sha(inspect.getsourcefile(W))
    for what, got, want in (("its file's sha256", man.get("sha256"), _raw_sha(p)),
                            ("its script", man.get("script"), W42_SCRIPT),
                            ("its rule id", params.get("rule_id"), W42_RULE),
                            ("the rule module's sha256 (raw bytes)", params.get("rule_module_sha256"), rule_sha),
                            ("its values' digest", params.get("values_sha256"), W.Wave42Values(values).digest())):
        if got != want:
            raise SpecRefused(f"REFUSED: {W42_RULE}'s output: {what} is {str(got)[:16]!r}, not {str(want)[:16]!r}")
    if values.get("rule_id") != W42_RULE or W.RULE_ID != W42_RULE:
        raise SpecRefused(f"REFUSED: the values are not {W42_RULE}'s")
    try:
        names = {lim.name for lim in W.LIMITS}
        lims = {x["name"]: x for x in values["limits"]["values"]}
        unset = sorted(n for n in names if n not in lims or lims[n].get("status") != "set")
        if unset:
            raise SpecRefused(f"REFUSED: {W42_RULE}'s limits {unset} are not set: a limit is never dropped (m-2)")
        limits = tuple({"name": n, "direction": "<=" if lims[n]["direction"] == "ceiling" else ">=",
                        "bound": float(lims[n]["value"]), "vacuous": bool(lims[n].get("vacuous")),
                        "vacuous_reason": lims[n].get("vacuous_reason")}
                       for n in [lim.name for lim in W.LIMITS])
        nj = values["null_journeys"]
        if nj["floor"]["name"] != DO_NOTHING:
            raise SpecRefused(f"REFUSED: {W42_RULE}'s floor is not the do-nothing journey's")
        ob = Objective(values, W.Wave42Values(values).digest(), float(values["delta_star"]["value"]), limits,
                       float(values["limits"]["check_level"]), float(nj["floor"]["value"]),
                       float(values["budgets"]["fee_unit"]), dict(values.get("inactivity_guards", {})))
    except (KeyError, TypeError, ValueError) as e:
        raise SpecRefused(f"REFUSED: {W42_RULE}'s values lack {e}") from e
    if not ob.delta > 0:
        raise SpecRefused(f"REFUSED: {W42_RULE}'s delta* is above zero")
    horizon = max(W.HORIZONS)
    arm = {k: np.asarray([[float(x)]]) for k, x in W.null_journeys(ob.fee_unit)[DO_NOTHING].items()}
    for k in W.REQUIRED:
        arm.setdefault(k, np.zeros((1, 1)))
    got = float(np.asarray(W.composite_per_seed(values, [horizon], arm)).ravel()[0])
    rule = float(W.do_nothing_floor(values, ob.fee_unit))
    if abs(got - ob.floor) > FLOOR_SELF_CHECK or abs(rule - ob.floor) > FLOOR_SELF_CHECK:
        raise SpecRefused(f"REFUSED: the public composite of the do-nothing journey is {got!r} (the rule's own "
                          f"do_nothing_floor {rule!r}), the values' floor {ob.floor!r}: the composite is not the "
                          "one the values were set with (C-1)")
    return ob


def load_calendar(W: Any, values: Mapping[str, Any]) -> Any:
    """The pinned search calendar (Q-197), through its loader, by `wave42.SEARCH_CALENDAR_SHA256` (W42-R1's constant,
    which W42-R2 reads), its dates the ones W42-R2 was set on (M-3)."""
    try:
        loader = importlib.import_module("extended.search_calendar").load_search_calendar
    except (ImportError, AttributeError) as e:
        raise PartRefused(f"REFUSED: the search calendar's loader (Q-197) is not on this commit: {e}") from e
    if W.SEARCH_CALENDAR_SHA256 is None:
        raise PartRefused("REFUSED: wave42.SEARCH_CALENDAR_SHA256 is not pinned yet (Q-197's result)")
    cal = loader(ROOT / "results" / W.SEARCH_CALENDAR)
    if cal.file_sha256 != W.SEARCH_CALENDAR_SHA256:
        raise SpecRefused(f"REFUSED: {W.SEARCH_CALENDAR}'s sha256 is not the pinned one")
    dates = tuple(str(d) for d in cal.dates)
    if W.calendar_digest(dates) != values["h4"]["calendar_sha256"]:
        raise SpecRefused(f"REFUSED: the search calendar is not the one {W42_RULE}'s values were set on")
    if not dates or dates[-1] != SEARCH_LAST:
        raise SpecRefused(f"REFUSED: the search calendar ends on {SEARCH_LAST}")
    if [int(cal.sessions_left(d)) for d in dates[:1] + dates[-1:]] != [len(dates), 1]:
        raise SpecRefused("REFUSED: the calendar's sessions left are not the rule's (len - position, the start "
                          "counted)")
    return cal


def composite(ctx: "Context", arm: Mapping[str, Any], sl: Sequence[int]) -> np.ndarray:
    """The rule's composite per seed (higher better), by its own public function (W42-R1's, which W42-R2 keeps)."""
    return np.asarray(ctx.W.composite_per_seed(ctx.obj.values, list(sl), arm), float).ravel()


def limit_value(ctx: "Context", arm: Mapping[str, Any], sl: Sequence[int], lim: Mapping[str, Any]
                ) -> tuple[float, np.ndarray]:
    """A limit's point estimate (W42-R2's `limit_estimate`: its declared statistic over its complete starts, pooled
    over seeds) and the same estimate seed by seed (each seed's column)."""
    W, v, name = ctx.W, ctx.obj.values, lim["name"]
    point = float(W.limit_estimate(v, list(sl), arm, name))
    J = np.asarray(next(iter(arm.values()))).shape[1]
    per = np.array([float(W.limit_estimate(v, list(sl), {k: np.asarray(x)[:, c:c + 1] for k, x in arm.items()}, name))
                    for c in range(J)])
    return point, per


# ------------------------------------------------------------------------------------------------ the context


@dataclass
class Context:
    spec: Spec
    E: Engine
    W: Any
    obj: Objective
    calendar: tuple[str, ...]
    cal: Any
    space: Any
    gate: Callable[[Mapping[str, Any]], str | None]
    gate_keys: tuple[str, ...]
    build_schedule: Callable[[Mapping[str, Any]], Any]
    runner: Callable[[Any, Any], RunOutput]
    playbook: Callable[[Mapping[str, Any]], str]
    ledger: Any
    protocol: Any
    limits: tuple[Any, ...]
    sha: str
    writer: Callable[..., Any] | None = None
    variants_writer: Callable[..., Path] | None = None
    fixture: bool = False
    rows: list[dict[str, Any]] = field(default_factory=list)
    readings: list[Any] = field(default_factory=list)
    limit_readings: dict[str, list[Any]] = field(default_factory=dict)
    selection: dict[str, dict[str, Any]] = field(default_factory=dict)
    rounds: list[Any] = field(default_factory=list)
    records: list[dict[str, Any]] = field(default_factory=list)
    floored: list[dict[str, Any]] = field(default_factory=list)
    memo: dict[tuple[str, tuple[int, ...], tuple[int, int]], dict[str, Any]] = field(default_factory=dict)
    _pos: dict[str, int] = field(default_factory=dict)
    #: Q-234 item 3: the engine's `Screen` (None: one size), the screen's readings, limit readings and selection kept
    #: apart from the deciding size's (`readings`, `limit_readings`, `selection`), the cells promoted, and the starts
    #: each size's runs reported
    screen_obj: Any = None
    screen_readings: list[Any] = field(default_factory=list)
    screen_limit_readings: dict[str, list[Any]] = field(default_factory=dict)
    screen_selection: dict[str, dict[str, Any]] = field(default_factory=dict)
    promoted: list[dict[str, Any]] = field(default_factory=list)
    size_starts: dict[tuple[int, int], tuple[str, ...]] = field(default_factory=dict)
    #: Q-223: the screen's counts, the table reports by (design, blocks), the baseline arms by protocol
    stats: Any = field(default_factory=lambda: SCR.ScreenStats())
    tables: dict[tuple[str, tuple], Any] = field(default_factory=dict)
    baselines: Any = field(default_factory=lambda: SCR.BaselineCache())
    #: Q-247 item 3: the prune's reports by (design, blocks, starts), and every pruned cell (role, id, reason)
    prune_reports: dict[tuple, Any] = field(default_factory=dict)
    pruned: list[dict[str, Any]] = field(default_factory=list)

    @property
    def limit_names(self) -> tuple[str, ...]:
        return tuple(lim["name"] for lim in self.obj.limits)


def new_ledger(E: Engine) -> Any:
    """The run's one cell ledger: the engine's own, whose survey role declares the protocol."""
    return E.SS.CellLedger()


def _held_out_first(ctx: Context, out: RunOutput) -> None:
    """F-4: a held-out tag, block, horizon or start refuses the whole run, before anything else is read of it."""
    SS = ctx.E.SS
    tag = str(out.tag)
    low = tag.lower().replace("-", "").replace("_", "").replace(" ", "")
    if any(w in low for w in _HELD_OUT_WORDS) or tag != SEARCH_TAG:
        raise SS.HeldOutInput(f"REFUSED: the runner labels a run {tag!r}: a search reads the search years only "
                              "(CHARTER 3.6 (a); E-208, E-221 O-1)")
    for b in out.blocks:
        try:
            got = R.blocks_of(b[0], b[1])
        except (R.ReadRefused, ValueError, TypeError) as e:
            raise SS.HeldOutInput(f"REFUSED: the runner reports block {b!r}: {e}") from e
        if got != ("choice",):
            raise SS.HeldOutInput(f"REFUSED: the runner reports block {b!r}, touching the held-out years ({got})")
    SS._check_through(tuple(tuple(b) for b in out.blocks), out.horizon)
    late = [d for d in out.starts if str(d) > SEARCH_LAST]
    if late:
        raise SS.HeldOutInput(f"REFUSED: the runner reports a start on {late[0]}, after the search years")


def sessions_left(ctx: Context, starts: Sequence[str]) -> np.ndarray:
    """M-3: each start on the pinned search calendar and inside a protocol block, strictly increasing; its sessions
    left on W42-R1's definition (`len(calendar) - position`, the start session counted), computed here."""
    if not ctx._pos:
        ctx._pos.update({d: i for i, d in enumerate(ctx.calendar)})
    s = [str(d) for d in starts]
    if not s or s != sorted(set(s)):
        raise SurveyRefused("the runner's starts are strictly increasing dates")
    off = [d for d in s if d not in ctx._pos]
    if off:
        raise SurveyRefused(f"the runner's start {off[0]} is not a session of the pinned search calendar (M-3)")
    out = [d for d in s if not any(b0 <= d <= b1 for b0, b1 in ctx.protocol.blocks)]
    if out:
        raise SurveyRefused(f"the runner's start {out[0]} lies outside the protocol's blocks")
    return np.array([int(ctx.cal.sessions_left(d)) for d in s])                    # Q-197's own definition


def _check_real_path(out: RunOutput, keys: set[str]) -> None:
    _real_keys(out.real_path, keys)


def _real_keys(real: Mapping[str, Mapping[str, Any]], keys: set[str]) -> None:
    if set(real) != {AS_TRADED, REFLECTED} or any(not keys <= set(v) for v in real.values()):
        raise SurveyRefused(f"the runner reports exactly the real path's {AS_TRADED} and {REFLECTED} readings, each on "
                            f"every key {W42_RULE} reads; got {sorted(real)}")


def _deferred(out: RunOutput) -> bool:
    """Q-223: a real path not yet run (`survey_screen.LazyArms`), checked when it runs (`_real_check`)."""
    return isinstance(out.real_path, SCR.LazyArms) and not out.real_path.computed


def real_sl(ctx: "Context", starts: Sequence[str]) -> np.ndarray:
    """The real path's sessions left on its starts: the run's own under texts 1 and 2; **Q-290 (F-13 text 3's head item
    14 (iii))** under a grid, the starts on or before 2021-12-31 counted to that block's end on the pinned calendar
    (`survey_text3.real_sessions_left`) -- the real path's own protocol, never the design arm's."""
    if getattr(ctx.spec, "grid", None) is None:
        return sessions_left(ctx, starts)
    from extended import survey_text3 as T3

    return T3.real_sessions_left(ctx.calendar, T3.real_starts(starts))


def _real_check(ctx: "Context", out: RunOutput, protocol: Any) -> Callable[[Mapping[str, Any]], None]:
    """Q-223: the checks `_check_output` makes of an eager real path, made of a lazy one when it runs: both readings,
    every key, one start-by-seed matrix each on the run's starts and seeds, every value valid. Holds the run's starts
    only (Q-247: never the run, whose positions the memo drops once the book has read them)."""
    starts = tuple(out.starts)

    def check(real: Mapping[str, Mapping[str, Any]]) -> None:
        sl = real_sl(ctx, starts)
        _real_keys(real, set(ctx.W.REQUIRED))
        shapes = {np.asarray(x).shape for arm in real.values() for x in arm.values()}
        if shapes != {(len(sl), len(protocol.seeds))}:
            raise SurveyRefused(f"the real path on the same {len(sl)} starts and one column a seed (paired), got "
                                f"{sorted(shapes)}")
        for k, v in real.items():
            validate_values(ctx, f"real path {k}", v, sl)
    return check


def validate_values(ctx: Context, name: str, arm: Mapping[str, Any], sl: np.ndarray) -> None:
    """m-3: as the rule checks the baselines': each key finite and inside `REQUIRED`'s range on its complete starts, and
    no unit paid before its first pass. A NaN refuses under its own label."""
    W = ctx.W
    for key, (h, lo, hi) in W.REQUIRED.items():
        x = np.asarray(arm[key], float)
        rows = sl >= h
        if not rows.any():
            raise SurveyRefused(f"no start of the run has {h} sessions left (E_{h} is empty for {key!r})")
        xe = x[rows]
        if not np.isfinite(xe).all():
            raise SurveyRefused(f"the runner's {name} {key!r} is not finite (a NaN or an infinity) on E_{h} (m-3)")
        if (xe < lo).any() or (xe > hi).any():
            raise SurveyRefused(f"the runner's {name} {key!r} lies outside {W42_RULE}'s range [{lo}, {hi}] (m-3)")
    rW = sl >= W.W
    payout, first = np.asarray(arm["first_payout_days"], float)[rW], np.asarray(arm["first_pass_days"], float)[rW]
    paid = payout <= W.W
    if (first[paid] > payout[paid]).any():
        raise SurveyRefused(f"the runner's {name} has a unit paid before its first pass (m-3)")


def _check_output(ctx: Context, out: Any, protocol: Any) -> np.ndarray:
    """The run's report: held-out first (F-4); then on the protocol given, its starts on the calendar (sessions left
    computed here), every arm and key, paired, one column a seed, the data it read declared, every value valid.
    Returns the sessions left."""
    if type(out) is not RunOutput:
        raise SurveyRefused(f"the runner reports a RunOutput, got {type(out).__name__}")
    _held_out_first(ctx, out)
    if tuple(out.seeds) != tuple(protocol.seeds) or tuple(tuple(b) for b in out.blocks) != tuple(protocol.blocks) \
            or out.horizon != protocol.horizon:
        raise SurveyRefused("the runner ran off the protocol it was given (seeds, blocks or horizon)")
    sl = sessions_left(ctx, out.starts)
    check_starts(ctx, protocol, out.starts)
    check_horizons(ctx, out, sl)
    need = set(ctx.W.REQUIRED)
    missing = [a for a in (DESIGN_ARM,) + ctx.spec.baselines if a not in out.arms or not need <= set(out.arms[a])]
    if missing or not set(ctx.gate_keys) <= set(out.arms.get(DESIGN_ARM, {})):
        raise SurveyRefused(f"the runner reports the design's and every baseline's arm on every key {W42_RULE} reads "
                            f"and the gate's keys; incomplete: {missing or 'the gate keys'}")
    lazy = _deferred(out)                       # Q-223: a lazy real path is checked when it runs (`_real_check`)
    if not lazy:
        _check_real_path(out, need)
    real = [] if lazy else list(out.real_path.values())
    own = getattr(ctx.spec, "grid", None) is not None              # Q-290 (iii): text 3's real path on its own starts
    shapes = {np.asarray(x).shape for arm in list(out.arms.values()) + ([] if own else real)
              for x in arm.values()}
    if shapes != {(len(sl), len(protocol.seeds))}:
        raise SurveyRefused(f"every arm on the same {len(sl)} starts and one column a seed (paired), got "
                            f"{sorted(shapes)}")
    if own and real:
        rsl = real_sl(ctx, out.starts)
        if {np.asarray(x).shape for arm in real for x in arm.values()} != {(len(rsl), len(protocol.seeds))}:
            raise SurveyRefused(f"the real path on its own {len(rsl)} starts to 2021-12-31 and one column a seed "
                                "(F-13 text 3's head item 14 (iii))")
    declared, got = dict(ctx.spec.parts["runner"]["data"]), dict(out.data)
    if got != declared:                                     # Q-186 M-1: equal key for key, both ways
        extra = sorted(k for k in got if k not in declared or declared[k] != got[k])
        missing = sorted(k for k in declared if k not in got)
        raise SurveyRefused(f"the runner's data report is not the declared data (M-4, Q-186 M-1): it read data the "
                            f"declaration does not bind {extra[:3]}; it did not report declared data {missing[:3]}")
    if not isinstance(out.positions, Mapping):
        raise SurveyRefused("the positions are reported per (start, seed) path (n-a)")
    for name, arm in [(a, out.arms[a]) for a in (DESIGN_ARM,) + ctx.spec.baselines]:
        validate_values(ctx, name, arm, sl)
    if not lazy:
        rsl = real_sl(ctx, out.starts) if own else sl
        for k, v in out.real_path.items():
            validate_values(ctx, f"real path {k}", v, rsl)
    return sl


def check_horizons(ctx: Context, out: RunOutput, sl: np.ndarray) -> None:
    """Q-234 (the red team's m-8): a runner that reports its horizons read each start to min(the rule's longest
    horizon, the start's sessions left on the survey's pinned calendar) -- so no start counted complete in `E_h` was
    read on a shorter path, and none past the protocol's end. The survey's own sessions left govern."""
    if out.horizons is None:
        return
    cap = int(max(ctx.W.HORIZONS))
    want = tuple(min(cap, int(x)) for x in sl)
    got = tuple(int(h) for h in out.horizons)
    if got != want:
        off = [i for i in range(max(len(got), len(want))) if i >= len(got) or i >= len(want) or got[i] != want[i]]
        raise SurveyRefused(f"the runner's horizons are not min({cap}, the sessions left) on the pinned calendar: "
                            f"{len(off)} of {len(want)} starts differ, first {off[0]} (m-8)")


def check_starts(ctx: Context, protocol: Any, starts: Sequence[str]) -> None:
    """Q-234 item 3: every run of one size reports the same starts, and the screen's are the deciding size's every
    `start_stride`-th from `start_offset` (in calendar order) -- else the run refuses."""
    key = tuple(getattr(protocol, "starts", (1, 0)))
    got = tuple(str(x) for x in starts)
    seen = ctx.size_starts.setdefault(key, got)
    if seen != got:
        raise SurveyRefused(f"the runner read other starts at one size ({key}): a size reads one start set")
    full = ctx.size_starts.get((1, 0))
    for (stride, offset), sub in ctx.size_starts.items():
        if full is not None and (stride, offset) != (1, 0) and tuple(full[offset::stride]) != sub:
            raise SurveyRefused(f"the screen's starts are not every {stride}th of the deciding size's from {offset}")


def book_check(out: RunOutput) -> None:
    """One user's book per (start, seed) path (`components.UserBook`): opposite positions at once across the user's
    accounts or firms are conduct tier 1, two at once an undefined overlap: `_Refused` either way."""
    from extended import components as C

    for path, ps in sorted(out.positions.items()):
        try:
            C.UserBook().extend(ps)
        except C.TierOneRefused as e:
            raise _Refused("tier1", f"path {path}: {e}") from e
        except C.OverlapRefused as e:
            raise _Refused("overlap", f"path {path}: {e}") from e


def _topstep(ctx: Context) -> bool:
    return ((getattr(ctx.spec, "parts", None) or {}).get("runner") or {}).get("id") == TOPSTEP_RUNNER


def gate_check(ctx: Context, out: RunOutput) -> None:
    """The declared gate on only its declared keys of the design's arm (F-10). Q-246 (the red team's m-5): a Topstep
    run on fewer starts than the realised-risk gate's declared fewest (`survey_parts.REALISED_STARTS_MIN`, where its
    level is checked) refuses as a defect before the gate is read; the tests' worlds are exempt."""
    if _topstep(ctx):
        from extended import survey_parts as SP

        if len(out.starts) < SP.REALISED_STARTS_MIN:
            raise SurveyRefused(f"the Topstep run read {len(out.starts)} starts, fewer than the realised-risk gate's "
                                f"declared fewest {SP.REALISED_STARTS_MIN} (m-5)")
    view = MappingProxyType({k: np.asarray(out.arms[DESIGN_ARM][k]) for k in ctx.gate_keys})
    why = ctx.gate(view)
    if why:
        raise _Refused("gate", str(why))


def check_bea_declared(ctx: Context) -> None:
    """The red team's m-2, at the run's start (`run_survey`, before any reading and before the once record): a Topstep
    run refuses while BEA's GDP calendar is undeclared (`survey_parts.BEA_DECLARED` False; F-13's pin row lands it);
    `_news_one` repeats the check on every count. Another runner (the tests' worlds) is exempt."""
    from extended import survey_parts as SP

    if _topstep(ctx) and not SP.BEA_DECLARED:
        raise SurveyRefused("a Topstep run reads only once BEA's GDP calendar is declared (survey_parts.BEA_DECLARED, "
                            "landed by F-13's pin row): the major-news floor cannot fire without it (m-2)")


def news_check(ctx: Context, out: RunOutput) -> None:
    """Q-246 (the lead's follow-up): F-13 section 4's major-news floor (conduct tier 1: no position at the full maximum
    position size of its account's state open across a declared release minute), on the runner's count over every
    path of the design's arm (`survey_reading.design_arm`, `survey_parts.news_report`). A violation refuses the design
    (`_Refused("tier1", ...)`, its reason recorded); the Topstep runner reporting no count, or a count on other
    calendars than the floor reads at BEA's declared state (`survey_parts.news_sources`), is a defect that refuses the
    run -- the floor is never skipped. Another runner (the tests' worlds) may report none. **The red team's m-2:** a
    Topstep run refuses while BEA's GDP calendar is undeclared (`survey_parts.BEA_DECLARED` False) -- on BLS and FOMC
    days the void calendar keeps every position out of the release minute, so BEA's is the minute the floor exists
    for, and F-13's pin row must land it."""
    _news_one(ctx, out.news, "")


def news_check_arms(ctx: Context, reports: Mapping[str, Any]) -> None:
    """The red team's m-4: the floor on the stress arms' reports (`survey_reading.stress_news`, read on finalists),
    each as `news_check` reads the deciding arm's; a violation in any arm refuses as conduct tier 1."""
    if not isinstance(reports, Mapping) or not reports:
        raise SurveyRefused(f"the stress arms' major-news reports are a mapping by arm, got {reports!r}")
    for arm, rep in sorted(reports.items()):
        _news_one(ctx, rep, f" (stress arm {arm})")


def _news_one(ctx: Context, rep: Any, where: str) -> None:
    from extended import survey_parts as SP

    topstep = _topstep(ctx)
    if rep is None:
        if topstep:
            raise SurveyRefused(f"the Topstep runner reports no major-news count{where} (section 4's conduct floor): "
                                "refused, never skipped")
        return
    if not isinstance(rep, Mapping) or not {"calendars", "checked", "violations", "first"} <= set(rep):
        raise SurveyRefused(f"the runner's major-news count{where} is not survey_parts.news_report's: {rep!r}")
    if topstep and not SP.BEA_DECLARED:
        raise SurveyRefused("a Topstep run reads only once BEA's GDP calendar is declared (survey_parts.BEA_DECLARED, "
                            "landed by F-13's pin row): the major-news floor cannot fire without it (m-2)")
    if topstep and tuple(sorted(rep["calendars"])) != tuple(sorted(SP.news_sources())):
        raise SurveyRefused(f"the major-news count{where} read the calendars {sorted(rep['calendars'])}, not the "
                            f"declared {sorted(SP.news_sources())} (BEA_DECLARED {SP.BEA_DECLARED})")
    if int(rep["violations"]) > 0:
        raise _Refused("tier1", f"major news{where}: {int(rep['violations'])} of {int(rep['checked'])} taken trades "
                                f"at the full maximum position size open across a release minute, first "
                                f"{rep['first'][:1]}")


def screen(ctx: Context, out: RunOutput) -> None:
    """Before any measure is read: the user's book (conduct tier 1), the major-news floor (conduct tier 1,
    `news_check`), then the gate."""
    book_check(out)
    news_check(ctx, out)
    gate_check(ctx, out)


def _reading(ctx: Context, design: Mapping[str, Any], per: Any, value: float | None, out: RunOutput, measure: str,
             reread: bool, roles: Callable[[str], bool], plateau: bool = False) -> Any:
    SS = ctx.E.SS
    per = np.asarray(per, float).ravel()
    se = float(per.std(ddof=1) / math.sqrt(len(per))) if len(per) > 1 else 0.0
    r = SS.Reading(dict(design), float(per.mean()) if value is None else float(value), tuple(out.blocks),
                   tuple(out.seeds), str(out.tag), measure, out.horizon, se, tuple(per))
    if plateau:                                         # Q-247 item 2: admitted on the plateau's own protocol
        return SS.admit_one(r, ledger=ctx.ledger, measure=measure, plateau=True, roles=roles)
    return SS.admit_one(r, ledger=ctx.ledger, measure=measure, reread=reread, roles=roles)


def _row_of(ctx: Context, role: str, design: Mapping[str, Any], measure: str, r: Any, refused: str = "") -> None:
    ctx.rows.append({"role": role, "id": ctx.E.SS.design_id(design), "measure": measure,
                     "value": None if r is None else float(r.value), "se": None if r is None else float(r.se),
                     "per_seed": "" if r is None else json.dumps(list(r.per_seed)), "refused": refused,
                     "design": json.dumps(dict(design), sort_keys=True, default=str)})


def _roles(ctx: Context, role: str) -> Callable[[str], bool]:
    if role == "plateau":
        if ctx.spec.plateau_seeds is not None:          # Q-247 item 2: the finalist's own base read on the plateau's
            searched = ctx.E.SS.searched                # seeds (a searched cell; plateau.check re-checks each
            return lambda r: r.startswith("plateau:") or searched(r)     # neighbour in its own role)
        return lambda r: r.startswith("plateau:")
    return ctx.E.SS.searched


def _rows_of(ctx: Context, role: str, design: Mapping[str, Any], got: Mapping[str, Any]) -> None:
    for k, r in got.items():
        if k == BASELINE_ROLE:
            for b, rb in r.items():
                _row_of(ctx, f"{role}:{BASELINE_ROLE}", {"baseline": b}, ctx.spec.measure, rb)
        elif k not in ("out", "sl"):
            _row_of(ctx, role, design, k, r)


def memo_key(ctx: Context, design: Mapping[str, Any], protocol: Any) -> tuple:
    """A reading's memo key: the design, the seeds and the starts read (Q-234 item 3)."""
    return (ctx.E.SS.design_id(design), tuple(protocol.seeds), tuple(getattr(protocol, "starts", (1, 0))))


def _same(a: Any, b: Any) -> bool:
    x, y = np.asarray(a), np.asarray(b)
    if x.shape != y.shape:
        return False
    if x.dtype.kind in "fc" and y.dtype.kind in "fc":
        return bool(np.array_equal(x, y, equal_nan=True))
    return bool(np.array_equal(x, y))


def same_journey(ctx: Context, design: Mapping[str, Any], centre: Mapping[str, Any], protocol: Any) -> bool:
    """E-323 m2-4: whether `design`'s journey equals `centre`'s on every replay of `protocol` -- the run's design arm,
    every key, start by seed, equal (both read already: refused otherwise, never read here)."""
    got = []
    for d in (design, centre):
        k = memo_key(ctx, d, protocol)
        if k not in ctx.memo:
            raise SurveyRefused(f"the plateau's inert check reads a design not read on the re-read protocol ({k[0]})")
        got.append(ctx.memo[k]["out"].arms[DESIGN_ARM])
    a, b = got
    return set(a) == set(b) and all(_same(a[k], b[k]) for k in a)


# ------------------------------------------------------------------------------------------------ Q-223: the screen


def saves(ctx: Context, what: str) -> bool:
    """Q-223: whether the survey takes a saving (`SAVINGS`, and the parts offer it): `"table"` the gate's table keys
    before the campaign (the runner's `table_keys`, the gate's `table` on keys it declares), `"split"` the design's
    run alone with its real path deferred and the baseline arms once a protocol (the runner's `design_run` and
    `baseline_arms`). A saving is a capability the parts offer: a context whose parts lack one -- a gate, a runner or
    their methods, a test's stub context included -- takes no saving and runs the reference path, whose own checks
    (the book and the gate on every unit) are unchanged."""
    if what not in ("table", "split"):
        raise ValueError(what)
    if not SAVINGS:
        return False
    runner = getattr(ctx, "runner", None)
    if what == "table":
        gate = getattr(ctx, "gate", None)
        tk = getattr(gate, "table_keys", None)
        return callable(getattr(runner, "table_keys", None)) and callable(getattr(gate, "table", None)) \
            and tk is not None and set(tk) <= set(getattr(ctx, "gate_keys", ()))
    return callable(getattr(runner, "design_run", None)) and callable(getattr(runner, "baseline_arms", None))


def table_report(ctx: Context, design: Mapping[str, Any], protocol: Any) -> Any:
    """Q-223: the design's table keys on the protocol's years (`runner.table_keys`, once a design and blocks), held-out
    first: its tag the search's and its blocks the protocol's, else the run refuses."""
    key = (ctx.E.SS.design_id(design), tuple(tuple(b) for b in protocol.blocks))
    if key in ctx.tables:
        return ctx.tables[key]
    rep = ctx.runner.table_keys(ctx.build_schedule(dict(design)), protocol)
    if type(rep) is not SCR.TableReport:
        raise SurveyRefused(f"the runner's table keys are a survey_screen.TableReport, got {type(rep).__name__}")
    tag = str(rep.tag)
    if any(w in tag.lower().replace("-", "").replace("_", "").replace(" ", "") for w in _HELD_OUT_WORDS) \
            or tag != SEARCH_TAG:
        raise ctx.E.SS.HeldOutInput(f"REFUSED: the runner labels a table {tag!r}: a search reads the search years only")
    if tuple(tuple(b) for b in rep.blocks) != tuple(tuple(b) for b in protocol.blocks):
        raise SurveyRefused(f"the runner's table read blocks {rep.blocks!r}, not the protocol's {protocol.blocks!r}")
    ctx.tables[key] = rep
    ctx.stats.table_reports += 1
    return rep


def table_refusal(ctx: Context, design: Mapping[str, Any], protocol: Any) -> str | None:
    """Q-223 saving 1: the gate's refusal of the design's table keys (`gate.table`), or None."""
    rep = table_report(ctx, design, protocol)
    why = ctx.gate.table(MappingProxyType(SCR.table_view(rep, tuple(ctx.gate.table_keys))))
    return str(why) if why else None


def _split_run(ctx: Context, schedule: Any, protocol: Any) -> RunOutput:
    """Q-223 saving 3: the design's arm alone (`runner.design_run`), the protocol's baseline arms once
    (`BaselineCache`), the real path run on first use (`LazyArms`, checked then)."""
    out = ctx.runner.design_run(schedule, protocol)
    if type(out) is not RunOutput:
        raise SurveyRefused(f"the runner reports a RunOutput, got {type(out).__name__}")
    if set(out.arms) != {DESIGN_ARM}:
        raise SurveyRefused(f"a design's own run reports its arm alone (the baselines are the protocol's), got "
                            f"{sorted(out.arms)}")
    starts, base = ctx.baselines.get(protocol, ctx.runner.baseline_arms, ctx.stats)
    if tuple(str(x) for x in out.starts) != starts:
        raise SurveyRefused("the protocol's baseline arms were read on other starts than the design's (paired)")
    if DESIGN_ARM in base:
        raise SurveyRefused("the baseline arms name the design's arm")
    real = out.real_path
    if isinstance(real, SCR.Deferred):
        ctx.stats.real_deferred += 1

        def counted(v: Mapping[str, Any]) -> None:
            ctx.stats.real_computed += 1
            ctx.stats.real_units += SCR.units_of(v)

        real = SCR.LazyArms(real, _real_check(ctx, out, protocol), counted)
    else:
        ctx.stats.real_computed += 1
        ctx.stats.real_units += SCR.units_of(real)
    ctx.stats.design_runs += 1
    ctx.stats.design_units += SCR.units_of(out.arms)
    return dataclasses.replace(out, arms={DESIGN_ARM: out.arms[DESIGN_ARM], **base}, real_path=real)


def _not_paid_limit(ctx: Context) -> Mapping[str, Any] | None:
    return next((x for x in ctx.obj.limits if x["name"] == NOT_PAID), None)


def prunes(ctx: Context, role: str) -> bool:
    """Q-247 item 3: whether the prune applies to a read of `role` -- `PRUNE`, a role of `PRUNE_ROLES` (the survey and
    the rounds; never the promotion, the re-read or the plateau), the runner's `prune_report`, and the objective's
    `not_paid_within_B` ceiling."""
    if not PRUNE or not PRUNE_ROLES.fullmatch(str(role)):
        return False
    lim = _not_paid_limit(ctx) if getattr(ctx, "obj", None) is not None else None
    return callable(getattr(getattr(ctx, "runner", None), "prune_report", None)) and lim is not None


def prune_report(ctx: Context, design: Mapping[str, Any], protocol: Any) -> Any:
    """The runner's prune report for the design on the protocol's starts (once a design, blocks and starts), checked
    (`survey_prune.check_report`) and on the run's own start set (refused otherwise, a defect)."""
    from extended import survey_prune as PR

    key = (ctx.E.SS.design_id(design), tuple(tuple(b) for b in protocol.blocks),
           tuple(getattr(protocol, "starts", (1, 0))))
    if key in ctx.prune_reports:
        return ctx.prune_reports[key]
    rep = ctx.runner.prune_report(ctx.build_schedule(dict(design)), protocol)
    try:
        PR.check_report(rep, int(ctx.W.W))
    except PR.PruneRefused as e:
        raise SurveyRefused(f"the runner's prune report is refused (Q-247): {e}") from e
    ctx.prune_reports[key] = rep
    return rep


def prune_why(ctx: Context, rep: Any) -> str | None:
    """`survey_prune.prune_reason` on the report, the survey's own sessions left and the objective's ceiling."""
    from extended import survey_prune as PR

    lim = _not_paid_limit(ctx)
    return PR.prune_reason(rep, float(lim["bound"]), list(sessions_left(ctx, rep.starts)), lim["direction"])


def prune_audit(ctx: Context, design: Mapping[str, Any], protocol: Any, out: RunOutput) -> None:
    """Q-247 item 3, the bound audited on every design the prune let through: at each start whose reach the report
    proves short of the target, no unit of the design's arm is paid within W (`first_payout_days` at most W) --
    else the bound is broken and the run refuses (a defect: a pruned design could have passed)."""
    from extended import survey_prune as PR

    key = (ctx.E.SS.design_id(design), tuple(tuple(b) for b in protocol.blocks),
           tuple(getattr(protocol, "starts", (1, 0))))
    rep = ctx.prune_reports.get(key)
    if rep is None:
        return
    if tuple(rep.starts) != tuple(str(x) for x in out.starts):
        raise SurveyRefused("the prune report's starts are not the run's (Q-247): the bound is read on the run's starts")
    fp = np.asarray(out.arms[DESIGN_ARM]["first_payout_days"], float)
    short = [k for k, x in enumerate(rep.reach) if x < float(rep.target) - PR.MARGIN]
    bad = [rep.starts[k] for k in short if bool(np.any(fp[k] <= int(ctx.W.W)))]
    if bad:
        raise SurveyRefused(f"REFUSED: the prune's bound is broken (Q-247): the design {ctx.E.SS.design_id(design)} is "
                            f"paid within {ctx.W.W} sessions from {bad[:3]}, where the bound proves no pass possible")


def _run(ctx: Context, design: Mapping[str, Any], protocol: Any, role: str) -> tuple[RunOutput, Any]:
    """The design's run, and its table report (None without saving 1). **Saving 1**: a design whose table the gate
    refuses is never run -- its refused row written exactly as the full gate's (`gate: <reason>`) and `_Refused`
    raised, the same verdict on every unit (`survey_screen`'s proof). **The prune** (Q-247 item 3, `prunes`): on the
    survey and the rounds, a design the zero-edge bound proves cannot be paid within W from any complete start is
    never run -- its refused row `prune: <reason>`, `_Refused` raised, the cell counted."""
    rep = None
    if saves(ctx, "table"):
        why = table_refusal(ctx, design, protocol)
        rep = table_report(ctx, design, protocol)
        if why:
            ctx.stats.dropped.append({"role": role, "id": ctx.E.SS.design_id(design), "reason": why})
            _row_of(ctx, role, design, "", None, f"gate: {why}")
            raise _Refused("gate", why)
    if prunes(ctx, role):
        why = prune_why(ctx, prune_report(ctx, design, protocol))
        if why:
            ctx.pruned.append({"role": role, "id": ctx.E.SS.design_id(design), "reason": why})
            _row_of(ctx, role, design, "", None, f"prune: {why}")
            raise _Refused("prune", why)
    schedule = ctx.build_schedule(dict(design))
    if saves(ctx, "split"):
        return _split_run(ctx, schedule, protocol), rep
    out = ctx.runner(schedule, protocol)
    _count_reference(ctx, out)
    return out, rep


def _count_reference(ctx: Context, out: Any) -> None:
    """The reference arm's counts (every arm run with the design, eagerly): beside only, never a check -- a report a
    check later refuses is counted as far as it can be, and nothing here raises."""
    try:
        if type(out) is not RunOutput:
            return
        ctx.stats.design_runs += 1
        ctx.stats.design_units += SCR.units_of({DESIGN_ARM: out.arms.get(DESIGN_ARM, {})})
        ctx.stats.baseline_units += SCR.units_of({b: a for b, a in out.arms.items() if b != DESIGN_ARM})
        if not _deferred(out) and isinstance(out.real_path, Mapping):
            ctx.stats.real_computed += 1
            ctx.stats.real_units += SCR.units_of(out.real_path)
    except Exception:                                       # noqa: BLE001 -- a count never stands for a check
        return


def _check_table(ctx: Context, out: RunOutput, rep: Any) -> None:
    """Q-223 S-I1 and S-I2, on every design run with a table report: the run's table is the report's (its sha256,
    which a runner offering `table_keys` must report: none refuses, the red team's m-3) and every unit's table key is
    the report's, exactly -- else a defect refuses the run."""
    if rep is None:
        return
    if out.trades_hash is None:
        raise SurveyRefused("S-I1: the runner offers the table keys but reports no sha256 of the table its run read "
                            "(Q-223: a run whose table cannot be compared is refused, never passed)")
    if out.trades_hash != rep.trades_hash:
        raise SurveyRefused(f"S-I1: the run read the table {out.trades_hash}, the screen {rep.trades_hash} (Q-223)")
    bad = SCR.table_problems(rep, out.arms[DESIGN_ARM], tuple(ctx.gate.table_keys))
    if bad:
        raise SurveyRefused(f"S-I2: the run's table keys are not the screen's on every unit (Q-223): {bad}")


def read_design(ctx: Context, design: Mapping[str, Any], protocol: Any, role: str) -> dict[str, Any]:
    """Steps 3-5 (the module docstring): {measure: Reading} for the design and each limit, `BASELINE_ROLE`:
    {baseline: Reading}, `"out"`: the run, `"sl"`: its sessions left; `_Refused` when the book or the gate refuses
    (Q-223: the gate's table keys before the run, `_run`)."""
    reread = tuple(protocol.seeds) == tuple(ctx.spec.reread_seeds)
    plateau = not reread and ctx.spec.plateau_seeds is not None and \
        tuple(protocol.seeds) == tuple(ctx.spec.plateau_seeds)                 # Q-247 item 2: the plateau's own seeds
    key = memo_key(ctx, design, protocol)
    if key in ctx.memo:
        got = ctx.memo[key]
        _rows_of(ctx, f"{role}(memo)", design, got)                        # n-d: every read reported
        return got
    out, rep = _run(ctx, design, protocol, role)
    sl = _check_output(ctx, out, protocol)
    _check_table(ctx, out, rep)
    prune_audit(ctx, design, protocol, out)
    try:
        screen(ctx, out)
    except _Refused as g:
        _row_of(ctx, role, design, "", None, f"{g.cls}: {g.reason}")
        raise
    out = dataclasses.replace(out, positions=MappingProxyType({}))    # Q-247: read by the book only, now done
    m, roles = ctx.spec.measure, _roles(ctx, role)
    got: dict[str, Any] = {m: _reading(ctx, design, -composite(ctx, out.arms[DESIGN_ARM], sl), None, out, m, reread,
                                       roles, plateau)}
    for lim in ctx.obj.limits:                                  # every read: a neighbour may later be a candidate
        v, per = limit_value(ctx, out.arms[DESIGN_ARM], sl, lim)
        got[lim["name"]] = _reading(ctx, design, per, v, out, lim["name"], reread, roles, plateau)
    got[BASELINE_ROLE] = {b: _reading(ctx, {"baseline": b}, -composite(ctx, out.arms[b], sl), None, out, m, reread,
                                      lambda r: r == BASELINE_ROLE, plateau) for b in ctx.spec.baselines}
    got["out"], got["sl"] = out, sl
    _rows_of(ctx, role, design, got)
    ctx.memo[key] = got
    return got


def _keep(ctx: Context, got: Mapping[str, Any], size: str = DECIDING) -> None:
    """A reading kept at its size (Q-234 item 3): the screen's apart, never governing; at the deciding size the
    deciding reading is the cell's selection reading (assigned, so a cell's screen reading never stands for it)."""
    r = got[ctx.spec.measure]
    if size == SCREEN:
        ctx.screen_readings.append(r)
        ctx.screen_selection.setdefault(r.id, dict(got))
        for name in ctx.limit_names:
            ctx.screen_limit_readings.setdefault(name, []).append(got[name])
        return
    ctx.readings.append(r)
    ctx.selection[r.id] = dict(got)
    for name in ctx.limit_names:
        ctx.limit_readings.setdefault(name, []).append(got[name])


def _skips(fn: Callable[[], Any]) -> Any:
    """A prefetch gate's verdict, an exception counted as a refusal (the design is then not prefetched: the survey's own
    call raises it where the serial run does)."""
    try:
        return fn()
    except Exception:                                       # noqa: BLE001 -- a prefetch decides nothing
        return True


def _prefetch(ctx: Context, designs: Sequence[Mapping[str, Any]], protocol: Any, role: str) -> None:
    """Q-247 item 4: the runner part computes ahead what these reads will ask for (`survey_parallel.CachedRunner.
    prefetch`, when the part is wrapped), gated as the reads gate them -- the gate's table refusal and, on the prune's
    roles, the prune -- so a design either refuses is not run ahead. Changes no reading: every call is still the
    survey's, in its order. **Role-aware** (Q-273 (1)): on a role of `NO_FLOOR_ROLES` the real path is not computed
    ahead (no reading of the role forces it)."""
    rn = getattr(ctx, "runner", None)
    if not callable(getattr(rn, "prefetch", None)):
        return
    todo, seen = [], set()
    for d in designs:
        k = memo_key(ctx, d, protocol)
        if k in ctx.memo or k in seen:
            continue
        seen.add(k)
        todo.append(d)
    if not todo:
        return
    tg = pg = None
    if saves(ctx, "table"):
        keys = tuple(ctx.gate.table_keys)
        tg = lambda rep: _skips(lambda: ctx.gate.table(MappingProxyType(SCR.table_view(rep, keys))))   # noqa: E731
    if prunes(ctx, role):
        pg = lambda rep: _skips(lambda: prune_why(ctx, rep))                                          # noqa: E731
    rn.prefetch([ctx.build_schedule(dict(d)) for d in todo], protocol, table_gate=tg, prune_gate=pg,
                split=saves(ctx, "split"), real_ahead=str(role) not in NO_FLOOR_ROLES)


def _checkpoint(ctx: Context, label: str) -> None:
    """Q-247 item 5: a round's end -- the runner part's journal synced (`survey_parallel.CachedRunner.checkpoint`)."""
    rn = getattr(ctx, "runner", None)
    if callable(getattr(rn, "checkpoint", None)):
        rn.checkpoint(label)


def read_all(ctx: Context, designs: Sequence[Mapping[str, Any]], role: str) -> None:
    """Every design read at the ledger's current size (the screen's until the promotion, Q-234)."""
    size, protocol = ctx.ledger.size, ctx.ledger.current
    _prefetch(ctx, designs, protocol, role)
    for d in designs:
        try:
            _keep(ctx, read_design(ctx, d, protocol, role), size)
        except _Refused:
            continue


def draw_survey(ctx: Context) -> list[dict[str, Any]]:
    """Step 2: the space-filling survey, every cell counted under ``survey``, whose `begin` checks the protocol, the
    re-read seeds and the limit measures against the declaration's protocol sha256 (Q-192). **Q-290** (text 3): under
    a grid, its cells in the declared order (`survey_grid.enumerate_grid`), each checked by `Space.check` and recorded
    through the survey role's pen -- a refused cell recorded and never replaced -- the declared protocol's stride
    admitted (`CellLedger.begin`'s `strided`)."""
    s = ctx.spec
    kw = {"screen": ctx.screen_obj} if ctx.screen_obj is not None else {}
    if s.grid is not None:
        from extended import survey_grid as SG

        pen = ctx.ledger.begin("survey", s.survey_seed, protocol=ctx.protocol, reread_seeds=s.reread_seeds,
                               measures=ctx.limit_names, declaration_sha256=s.protocol_sha256, strided=True, **kw,
                               **({"plateau_seeds": s.plateau_seeds} if s.plateau_seeds is not None else {}))
        try:
            got = SG.enumerate_grid(ctx.space, s.grid, pen)
        except SG.GridRefused as e:
            raise PartRefused(f"REFUSED: the grid cannot be placed on the built space (Q-290): {e}") from e
        finally:
            pen.close()
        return [d for _, d in got]
    return ctx.E.SS.Sampler(ctx.space, seed=s.survey_seed, method=s.method).survey(
        s.survey_n, ledger=ctx.ledger, protocol=ctx.protocol, reread_seeds=s.reread_seeds,
        measures=ctx.limit_names, declaration_sha256=s.protocol_sha256, max_proposals=s.max_proposals, **kw,
        **({"plateau_seeds": s.plateau_seeds} if s.plateau_seeds is not None else {}))


def screen_end(ctx: Context, params: dict[str, Any], journal: Any = None) -> None:
    """Q-290 (F-13 text 3, the screen stage only; sections 10 (b), (b'), (c)): after the grid's and the baselines'
    screen readings, the map -- every screen reading's zero-edge composite and its real-path composite, the real path
    on its own protocol (block to 2021-12-31, `survey_text3.real_protocol`) and its own starts (`real_sl`) -- in the
    declared order (`survey_text3.map_order`); the baselines' real path read once on that protocol
    (`survey_text3.baseline_real_output`, which refuses until the runner offers it); then the report scan over the map
    and the checkpoint journal's records (`survey_text3.scan_report`, `scan_journal`), before anything is written."""
    from extended import survey_text3 as T3

    rp = T3.real_protocol(ctx.ledger.current)
    base_real = T3.baseline_real_output(ctx.runner, rp)
    rows = []
    for cid, got in ctx.screen_selection.items():
        out, sl = got["out"], got["sl"]
        rsl = real_sl(ctx, out.starts)
        rows.append({"id": cid, "composite": float(np.mean(composite(ctx, out.arms[DESIGN_ARM], sl))),
                     "real_composite": float(np.mean(composite(ctx, out.real_path[AS_TRADED], rsl))),
                     "real_starts": int(len(rsl))})
    ordered = T3.map_order(rows)
    T3.scan_report(ordered, "the map")
    if journal is not None:
        T3.scan_journal(T3.journal_records(journal.folder))
    ctx.screen_map = ordered
    params["screen_map"] = {"cells": len(ordered), "order": [r["id"] for r in ordered],
                            "baselines_real": sorted(base_real) if isinstance(base_real, Mapping) else None}


def check_engine_rereads(ctx: Context) -> None:
    """Q-192b: the engine reads the declared limit measures on the re-read seeds (F-3), or the run refuses here, after
    the survey's cells and before any read."""
    for name in ctx.limit_names:
        try:
            ctx.ledger.protocol_for(name, reread=True)
        except ctx.E.SS.OffProtocol as e:
            raise PartRefused(f"REFUSED: the engine does not read the limit {name!r} on the re-read seeds (Q-192b; "
                              f"F-3): {e}") from e


def record_baselines(ctx: Context) -> None:
    """The baselines as cells of their own role, recorded through the role's pen and closed (Q-192)."""
    pen = ctx.ledger.begin(BASELINE_ROLE, ctx.spec.baseline_seed)
    for b in ctx.spec.baselines:
        pen.record(ctx.space, {"baseline": b}, refusal=None)
    pen.close()


def run_rounds(ctx: Context) -> None:
    """Step 6: exactly the declared rounds, each proposed from the surrogate and read. **Two sizes** (Q-234 item 3;
    F-13 section 6): a round of the screen's roles is proposed from the screen's readings only and read at the
    screen's size; before the first round past them, the promotion (`promote`); every later round is proposed from the
    deciding size's readings only (never mixed)."""
    P = ctx.E.P
    spec = P.RoundSpec(**ctx.spec.round_kw)
    screen_roles = set(ctx.spec.screen["roles"]) if ctx.spec.screen is not None else set()
    for i in range(1, ctx.spec.rounds + 1):
        role = f"round-{i}"
        at_screen = role in screen_roles
        if not at_screen and ctx.ledger.size == SCREEN:
            promote(ctx)
        readings = ctx.screen_readings if at_screen else ctx.readings
        limit_readings = ctx.screen_limit_readings if at_screen else ctx.limit_readings
        rnd = P.propose(ctx.space, readings, spec=spec, round_index=i, seed=ctx.spec.round_seed,
                        ledger=ctx.ledger, limits=ctx.limits,
                        limit_readings=dict(limit_readings) if ctx.limits else None)
        ctx.rounds.append(rnd)
        read_all(ctx, rnd.designs, role)
        _checkpoint(ctx, role)
    if ctx.ledger.size == SCREEN:
        promote(ctx)


def promote(ctx: Context) -> None:
    """Q-234 item 3 (F-13 section 6, the promotion): the ledger switched to the deciding size once; the screened cells
    passing the floors on their screen reading, by screen composite (best first, ties by id), the first `promote` of
    them re-read at the deciding size -- readings of counted cells, never new designs. None passing closes the search
    (`every-design-failed-a-gate`), and so does every promoted cell refused by the book or a gate at the deciding size
    (E-325 (3) m-1: the rounds 5 to 8 surrogate needs one deciding-size reading)."""
    ctx.ledger.promote()
    seen: dict[str, Any] = {}
    for r in ctx.screen_readings:
        seen.setdefault(r.id, r)
    passing = []
    for r in sorted(seen.values(), key=lambda r: (float(r.value), r.id)):
        ok, first, info = passes_floors(ctx, ctx.screen_selection[r.id])
        if ok:
            passing.append(r)
        else:
            ctx.floored.append({"id": r.id, "selection_value": float(r.value), "design": dict(r.design),
                                "reason": f"at the screen, fails {first} (not promoted)", **info})
    if not passing:
        raise SurveyRefused("REFUSED (every-design-failed-a-gate): no screened cell passes the floors on its screen "
                            "reading; nothing is promoted")
    kept = 0
    _prefetch(ctx, [r.design for r in passing[:int(ctx.spec.screen["promote"])]], ctx.protocol, "promotion")
    for r in passing[:int(ctx.spec.screen["promote"])]:
        ctx.promoted.append({"id": r.id, "screen_value": float(r.value)})
        try:
            _keep(ctx, read_design(ctx, r.design, ctx.protocol, "promotion"), DECIDING)
        except _Refused:
            continue
        kept += 1
    if not kept:                        # E-325 (3) m-1: the rounds 5 to 8 surrogate would have no deciding reading
        raise SurveyRefused("REFUSED (every-design-failed-a-gate): every promoted cell is refused by the book or a "
                            "gate at the deciding size; no deciding-size reading exists")
    _checkpoint(ctx, "promotion")


def beats_baselines(ctx: Context, got: Mapping[str, Any]) -> tuple[bool, dict[str, Any]]:
    """**The keep rule at the point estimate** (Q-234 item 4; F-13's section 7, CHARTER 2's convention, E-221, the
    lead's O-5 ruling): on the re-read, a candidate beats a baseline when its re-read composite's point estimate is
    above the baseline's -- each baseline's paired gap (baseline - candidate, in the minimised units, so the composite
    difference) above zero, every baseline at once. **Beside, never deciding:** the gap's coin-noise standard error,
    its z, and whether it resolves at `wave42.RESOLVE_Z` (W42-R1's one-sided check, carried by W42-R2); no margin, no
    t law, no delta* (the held-out test, not the search, bounds coin luck)."""
    mine = np.asarray(got[ctx.spec.measure].per_seed, float)
    zc = float(ctx.W.RESOLVE_Z)
    gaps, ok = {}, True
    for b in ctx.spec.baselines:
        diff = np.asarray(got[BASELINE_ROLE][b].per_seed, float) - mine
        d = float(diff.mean())
        se = float(diff.std(ddof=1) / math.sqrt(len(diff))) if len(diff) > 1 else 0.0
        z = d / se if se > 0 else (math.inf if d > 0 else (-math.inf if d < 0 else 0.0))
        gaps[b] = {"gap": d, "se": se, "z": z, "check_z": zc, "resolved_beside": bool(z > zc), "beaten": bool(d > 0)}
        ok = ok and gaps[b]["beaten"]
    return ok, {"gaps": gaps}


def limits_inside(ctx: Context, reread: Mapping[str, Any], selection: Mapping[str, Any]) -> tuple[bool, dict]:
    """F-3, E-230: each limit's **re-read** point estimate inside its bound decides; beside it, never deciding, the
    selection reading, W42-R2's vacuous flag and the one-sided check of crossing -- W42-R2's own `limit_check` (normal
    z_(1 - level) at the values' `check_level`, B-10's form; Q-186 n-1) on the re-read run, whose estimate and inside
    verdict must equal the survey's exactly."""
    out, ok = {}, True
    arm, sl = reread["out"].arms[DESIGN_ARM], reread["sl"]
    for lim in ctx.obj.limits:
        r, s = reread[lim["name"]], selection.get(lim["name"])
        v, b = float(r.value), float(lim["bound"])
        inside = v <= b if lim["direction"] == "<=" else v >= b
        chk = ctx.W.limit_check(ctx.obj.values, list(sl), arm, lim["name"], b, ctx.obj.check_level)
        if float(chk["estimate"]) != v or bool(chk["inside"]) != inside:
            raise LimitDisagrees(f"{W42_RULE}'s limit_check reads {lim['name']} as {chk['estimate']!r} (inside "
                                f"{chk['inside']}), the survey {v!r} (inside {inside}): not one limit")
        out[lim["name"]] = {"value": v, "bound": b, "direction": lim["direction"], "inside": inside,
                            "selection_value": None if s is None else float(s.value),
                            "check_beyond": float(chk["beyond"]), "check_se": float(chk["se"]),
                            "check_z": float(chk["check_z"]), "check_level": float(chk["level"]),
                            "crossing_shown": bool(chk["crossed_at_level"]),
                            "vacuous": lim["vacuous"], "vacuous_reason": lim["vacuous_reason"]}
        ok = ok and inside
    return ok, {"limits": out}


def no_harm(ctx: Context, out: RunOutput, sl: np.ndarray) -> tuple[bool, dict[str, Any]]:
    """O-4's floor: the trigger's own sides, and the as-traded composite no worse than the coin-side as-walked
    (`REFLECTED`) composite by more than the declaration's no-harm margin (point estimates, CHARTER 3.8 (c)). Q-290:
    under a grid (text 3) both sides on the real path's own starts (`real_sl`, section 10 (b'))."""
    if getattr(ctx.spec, "grid", None) is not None:
        sl = real_sl(ctx, out.starts)
    d = float(np.mean(composite(ctx, out.real_path[AS_TRADED], sl) - composite(ctx, out.real_path[REFLECTED], sl)))
    held = out.side_source == TRIGGER and d >= -ctx.spec.no_harm_margin
    return held, {"no_harm": {"side_source": out.side_source, "as_traded_minus_reflected": d,
                              "margin": ctx.spec.no_harm_margin, "margin_row": ctx.spec.margin_row,
                              "held": bool(held)}}


def do_nothing_floor(ctx: Context, r: Any) -> tuple[bool, dict[str, Any]]:
    """V-4, M-2, Q-186 m-1: the composite (the reading's value negated: the float mean over seeds, negation exact)
    above W42-R1's do-nothing floor by more than `DO_NOTHING_EPS`, decided by W42-R1's own `above_floor` -- the one
    comparator of the screen and the held-out verdict, never passed by rounding (1e-9 is far above one ulp)."""
    c = -float(r.value)
    ok = bool(ctx.W.above_floor(c, ctx.obj.floor))
    return ok, {"do_nothing": {"composite": c, "floor": ctx.obj.floor, "eps": float(ctx.W.DO_NOTHING_EPS),
                               "held": ok}}


def not_paid_floor(ctx: Context, got: Mapping[str, Any]) -> tuple[bool, dict[str, Any]]:
    """V-4: the `not_paid_within_B` limit's point estimate inside its bound (W42-R1 always sets it: m-2)."""
    lim = next(x for x in ctx.obj.limits if x["name"] == NOT_PAID)
    v = float(got[NOT_PAID].value)
    ok = v <= lim["bound"] if lim["direction"] == "<=" else v >= lim["bound"]
    return ok, {"not_paid": {"value": v, "bound": lim["bound"], "vacuous": lim["vacuous"], "held": bool(ok)}}


def passes_floors(ctx: Context, got: Mapping[str, Any]) -> tuple[bool, str, dict[str, Any]]:
    """V-4's floors, in their order -- the no-harm floor, the `not_paid_within_B` limit, the do-nothing floor: (passes,
    the first floor failed, every floor's reading)."""
    info: dict[str, Any] = {}
    first = ""
    for name, (ok, part) in (("the no-harm floor", no_harm(ctx, got["out"], got["sl"])),
                             ("the not_paid_within_B limit", not_paid_floor(ctx, got)),
                             ("the do-nothing floor", do_nothing_floor(ctx, got[ctx.spec.measure]))):
        info.update(part)
        if not ok and not first:
            first = name
    return not first, first, info


def finalist_candidates(ctx: Context) -> list[Any]:
    """The finalist order rule: **the floors first** (V-4: `passes_floors` on each cell's selection run; a cell that
    fails one is recorded, never ranked), then the cells left by selection reading, lowest first (ties by id), the
    first `candidates`."""
    seen: dict[str, Any] = {}
    for r in ctx.readings:
        seen.setdefault(r.id, r)
    kept = []
    for r in sorted(seen.values(), key=lambda r: (float(r.value), r.id)):
        ok, first, info = passes_floors(ctx, ctx.selection[r.id])
        if ok:
            kept.append(r)
        else:
            ctx.floored.append({"id": r.id, "selection_value": float(r.value), "design": dict(r.design),
                                "reason": f"before ranking, fails {first}", **info})
    return kept[:ctx.spec.candidates]


def plateau_gate_first(ctx: Context, finalist: Any, rule: Any) -> tuple[int, str, list[str]] | None:
    """Q-223 saving 2: the plateau's neighbours the space admits, in `plateau.neighbours`' order (the arguments
    `plateau.check` passes it), each gated on its table before any is read: (position of the first refused, its
    reason, the ids up to it), or None (none refused, or no table saving)."""
    if not saves(ctx, "table"):
        return None
    nbs, _, _ = ctx.E.PL.neighbours(ctx.space, dict(finalist.design), rule, seed=ctx.spec.plateau_box_seed)
    admitted = [nb for nb, _, _ in nbs if ctx.space.check(nb) is None]
    got = SCR.first_refused(admitted, lambda nb: table_refusal(ctx, nb, ctx.ledger.plateau))
    if got is None:
        return None
    pos, why = got
    ids = [ctx.E.SS.design_id(nb) for nb in admitted[:pos + 1]]
    ctx.stats.plateau_gate_first.append({"candidate": finalist.id, "neighbour": ids[-1], "position": pos,
                                         "admitted": len(admitted), "not_read": pos, "reason": why})
    return pos, why, ids


def plateau_step(ctx: Context, finalist: Any) -> Any:
    """`plateau.check` on the ledger's re-read seeds, its margin delta*; a neighbour refused by the book or the gate
    refuses the candidate (raised as `_Refused`). **Q-223 saving 2, the gate first** (`plateau_gate_first`): when a
    neighbour's table is refused, the check runs as before up to that neighbour -- the role begun, every neighbour up
    to it recorded, the finalist's re-read and limits read -- but each admitted neighbour before it is not run: a
    stand-in reading (the finalist's re-read under the neighbour's design) is handed to the check, which refuses the
    candidate at the refused neighbour, so no stand-in reaches a verdict (a verdict returned after one refuses the run
    as a defect). Without a refused table, every neighbour is read as before. **Q-246:** under the rule's
    `categoricals="beside"` only the tested neighbours (`plateau.neighbours`: continuous and integer levers) are gated
    and can refuse the candidate; the categorical neighbours are read after the verdict is fixed, a book or gate
    refusal of one (`_Refused`) recorded beside it (`PlateauVerdict.beside`), never the candidate's."""
    PL, SS = ctx.E.PL, ctx.E.SS
    rule = PL.PlateauRule(**dict(ctx.spec.plateau_rule, margin=ctx.obj.delta))
    if callable(getattr(getattr(ctx, "runner", None), "prefetch", None)):           # Q-247 item 4: ahead, in workers
        nbs, _, _ = PL.neighbours(ctx.space, dict(finalist.design), rule, seed=ctx.spec.plateau_box_seed)
        side = PL.beside_neighbours(ctx.space, dict(finalist.design), rule)
        _prefetch(ctx, [dict(finalist.design)] + [nb for nb, _, _ in list(nbs) + list(side)
                                                  if ctx.space.check(nb) is None], ctx.ledger.plateau, "plateau")
    first = plateau_gate_first(ctx, finalist, rule)
    ahead = 1 + len(ctx.ledger.measures)                # the finalist's re-read and its limits, read first
    seen: dict[str, Any] = {"n": 0, "base": None}
    stand: set[str] = set()

    def evaluate(design: Mapping[str, Any], *, protocol: Any) -> Any:
        i = seen["n"]
        seen["n"] += 1
        if first is not None and i >= ahead:
            pos, _, ids = first
            k = i - ahead
            if k >= len(ids) or SS.design_id(design) != ids[k]:
                raise SurveyRefused("the plateau's neighbours are not in the order the screen gated them (Q-223)")
            if k < pos:
                stand.add(ids[k])
                ctx.stats.stand_ins += 1
                b = seen["base"]
                return SS.Reading(dict(design), b.value, b.blocks, b.seeds, b.tag, b.measure, b.horizon, b.se,
                                  b.per_seed)
        elif first is not None and SS.design_id(design) != finalist.id:
            raise SurveyRefused("the plateau read a neighbour before the finalist's re-read and limits (Q-223)")
        r = read_design(ctx, design, protocol, "plateau")[protocol.measure]      # the composite or a limit
        if i == 0:
            seen["base"] = r
        return r

    def inert(design: Mapping[str, Any], centre: Mapping[str, Any]) -> bool:   # E-323 m2-4
        if SS.design_id(design) in stand:
            return False
        return same_journey(ctx, design, centre, ctx.ledger.plateau)       # Q-247 item 2: the plateau's seeds

    v = PL.check(finalist, ctx.space, rule, evaluate, ledger=ctx.ledger, ledger_seed=ctx.spec.plateau_seed,
                 seed=ctx.spec.plateau_box_seed, inert=inert, beside_refused=(_Refused,))
    if first is not None:
        raise SurveyRefused("the plateau returned a verdict past a neighbour whose table the gate refused (Q-223)")
    return v


def choose_finalists(ctx: Context) -> list[dict[str, Any]]:
    """Step 7 (the module docstring): the finalists in order; every candidate's record in `ctx.records`."""
    SS = ctx.E.SS
    finalists = []
    cands = finalist_candidates(ctx)
    _prefetch(ctx, [c.design for c in cands], ctx.ledger.reread, "reread")
    for rank, cand in enumerate(cands, 1):
        rec: dict[str, Any] = {"rank": rank, "id": cand.id, "selection_value": float(cand.value),
                               "design": dict(cand.design)}
        ctx.records.append(rec)
        try:
            got = read_design(ctx, cand.design, ctx.ledger.reread, "reread")
        except _Refused as g:
            rec.update(kept=False, reason=f"refused on the re-read ({g.cls}): {g.reason}")
            continue
        rec["reread_value"] = float(got[ctx.spec.measure].value)
        steps = (("beats each baseline", beats_baselines(ctx, got)),
                 ("every limit inside", limits_inside(ctx, got, ctx.selection.get(cand.id, {}))),
                 ("the no-harm floor", no_harm(ctx, got["out"], got["sl"])),
                 ("the do-nothing floor", do_nothing_floor(ctx, got[ctx.spec.measure])))
        for _, (_, info) in steps:
            rec.update(info)
        failed = [name for name, (ok, _) in steps if not ok]
        if failed:
            rec.update(kept=False, reason="fails: " + "; ".join(failed))
            continue
        try:
            v = plateau_step(ctx, SS.admit_one(cand, ledger=ctx.ledger, roles=SS.searched))
        except _Refused as g:
            rec.update(kept=False, reason=f"a plateau neighbour is refused ({g.cls}): {g.reason}")
            continue
        if v.protocol_sha256 != ctx.spec.protocol_sha256:
            raise SurveyRefused("the plateau's verdict is on another protocol than the declaration's (rb2-a)")
        off = [m for m, x in v.reread_limits.items() if abs(x["value"] - float(got[m].value)) > 0.0]
        if off or set(v.reread_limits) != set(ctx.limit_names):
            raise SurveyRefused(f"the plateau's re-read limits are not the survey's ({off or 'another set'})")
        rec.update(plateau={"accepted": bool(v.accepted), "reason": v.reason, "rule": v.rule,
                            "evaluated": v.evaluated, "held": v.held, "protocol_sha256": v.protocol_sha256,
                            "reread_limits": v.reread_limits, "size_at": v.size_at, "size_bound": v.size_bound,
                            "size_label": v.size_label,
                            "unsteppable": dict(v.unsteppable_why),           # E-325 (3): beside the verdict
                            "categoricals": v.categoricals, "beside": list(v.beside)},   # Q-246: beside, never kept
                   kept=bool(v.accepted), reason=v.reason)
        if v.accepted:
            finalists.append(rec)
        _checkpoint(ctx, f"finalist-{rank}")
    return finalists


# ------------------------------------------------------------------------------------------------ the emission


def heldout_problems(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Each variants row naming the held-out years (a date from 2024-01-02 in its params or label) or a held-out tag
    in its label or prereg id -- tags and dates, never substrings of design keys, never the row's timestamp (n-4,
    n-5)."""
    out = []
    for i, row in enumerate(rows):
        tags = " ".join(str(row.get(k, "")) for k in ("label", "prereg_id"))
        scanned = json.dumps({"params": row.get("params", {}), "label": row.get("label", "")}, sort_keys=True,
                             default=str)
        late = [d for d in _ISO.findall(scanned) if d >= str(R.JUDGED_START)]
        tag = _HELD_OUT_LABEL.search(tags)
        if tag or late:
            out.append(f"row {i}: names {tag.group(0) if tag else late[0]!r}")
    return out


def _existing_rows(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def vendored_variants_writer(rows: Sequence[Mapping[str, Any]], results_dir: Path) -> Path:
    """Every row through the vendored `VariantCounter` into `results_dir/variants.jsonl`; a `results/` folder of this
    repository only inside a clean run (`extended.results`' rule)."""
    from extended import results as XR                                   # puts the vendored tree on sys.path

    if XR.protected(results_dir):
        bad = XR.clean_run_problem()
        if bad:
            raise XR.CleanRunRequired(f"REFUSED: the variants ledger in {results_dir} is written only by a clean run "
                                      f"-- {bad}")
    from propedge.backtest.harness import VariantCounter

    counter = VariantCounter(path=Path(results_dir) / "variants.jsonl")
    for r in rows:
        counter.record(prereg_id=r["prereg_id"], params=dict(r["params"]), seed=int(r["seed"]), label=r["label"])
    return counter.path


def _writers(ctx: Context) -> tuple[Callable[..., Any], Callable[..., Path]]:
    if ctx.writer is not None:
        w = ctx.writer
    else:
        from extended.results import write_result as w
    return w, (ctx.variants_writer or vendored_variants_writer)


def variant_rows(ctx: Context) -> list[dict[str, Any]]:
    """The ledger's rows (each carrying the engine's protocol and its sha256), with the declaration's sha256 added,
    checked held-out free."""
    rows = [dict(r, params=dict(r["params"], _declaration_sha256=ctx.sha))
            for r in ctx.ledger.variant_rows(ctx.spec.prereg_id)]
    bad = heldout_problems(rows)
    if bad:
        raise HeldOutRow(f"REFUSED: a variants row names the held-out years: {bad[:3]}")
    return rows


def _common(ctx: Context, params: Mapping[str, Any], results_dir: Path) -> dict[str, Any]:
    return dict(script="extended/survey.py", seed=ctx.spec.survey_seed, parameters=dict(params),
                results_dir=results_dir, prereg_id=ctx.spec.prereg_id, variant_count=int(ctx.ledger.counts()["cells"]))


def _records_frame(ctx: Context) -> Any:
    import pandas as pd

    cols = ["rank", "id", "kept", "reason", "selection_value", "reread_value", "design", "detail"]
    guards = {"inactivity_guards": ctx.obj.guards,
              "vacuous_limits": {lim["name"]: lim["vacuous_reason"] for lim in ctx.obj.limits if lim["vacuous"]}}
    rows = [{"rank": r["rank"], "id": r["id"], "kept": bool(r.get("kept", False)), "reason": r.get("reason", ""),
             "selection_value": r["selection_value"], "reread_value": r.get("reread_value"),
             "design": json.dumps(r["design"], sort_keys=True, default=str),
             "detail": json.dumps({**{k: r[k] for k in ("gaps", "limits", "no_harm", "do_nothing", "plateau")
                                      if k in r}, **guards}, sort_keys=True, default=str)} for r in ctx.records]
    rows += [{"rank": 0, "id": r["id"], "kept": False, "reason": r["reason"], "selection_value": r["selection_value"],
              "reread_value": None, "design": json.dumps(r["design"], sort_keys=True, default=str),
              "detail": json.dumps({**{k: r[k] for k in ("no_harm", "not_paid", "do_nothing") if k in r}, **guards},
                                   sort_keys=True, default=str)} for r in ctx.floored]
    return pd.DataFrame(rows, columns=cols)


def finalists_token(prereg_id: str, sha: str, list_sha: str, *, fixture: bool) -> str:
    """The finalists' token: Q-158's form (`heldout-finalists: F-NN @ <sha> list <sha>`, which `reader` rule 1 reads)
    under a pin only; under a fixture pin a visibly distinct form that no held-out rule reads (Q-186 m-6)."""
    if fixture:
        return f"{FIXTURE_TOKEN} {prereg_id} @ {sha} list {list_sha} (a fixture run: it authorises no held-out read)"
    return f"{REAL_TOKEN} {prereg_id} @ {sha} list {list_sha}"


def emit(ctx: Context, finalists: Sequence[Mapping[str, Any]], *, params: Mapping[str, Any], results_dir: Path,
         name: str) -> dict[str, Any]:
    """Step 8: the readings, the candidates' records and the finalists' list, then the variants (the module
    docstring)."""
    import pandas as pd

    rows = variant_rows(ctx)
    write, vwrite = _writers(ctx)
    fits = [_digest(r.fit) for r in ctx.rounds] + [_digest(f) for r in ctx.rounds for f in r.limit_fits.values()]
    common = _common(ctx, dict(params, fit_sha256=fits, counts=ctx.ledger.counts()), results_dir)
    rd = pd.DataFrame(ctx.rows, columns=["role", "id", "measure", "value", "se", "per_seed", "refused", "design"])
    if ctx.spec.grid is not None:                           # Q-290 (v): every report scanned before it is written
        from extended import survey_text3 as T3

        T3.scan_report(rd.to_dict("records"), "the readings")
        T3.scan_report(_records_frame(ctx).to_dict("records"), "the candidates")
        T3.scan_report(rows, "the variants rows")
    rpath, _ = write(rd, f"{name}_readings", description=f"{ctx.spec.prereg_id}: every reading of the survey, its "
                     "rounds, the re-reads, the baselines and the plateau checks (search years only)", **common)
    cpath, _ = write(_records_frame(ctx), f"{name}_candidates", description=f"{ctx.spec.prereg_id}: every "
                     "candidate of the finalist order rule, kept or refused and why; the floored cells as rank 0; "
                     f"{W42_RULE}'s inactivity guards and vacuous limits beside", **common)
    out = []
    for i, f in enumerate(finalists, 1):
        text = str(ctx.playbook(dict(f["design"]))).replace("\r\n", "\n")
        out.append({"order": i, "id": f["id"], "design": json.dumps(f["design"], sort_keys=True, default=str),
                    "selection_value": f["selection_value"], "reread_value": f["reread_value"],
                    "gaps": json.dumps(f["gaps"], sort_keys=True), "limits": json.dumps(f["limits"], sort_keys=True),
                    "no_harm": json.dumps(f["no_harm"], sort_keys=True),
                    "do_nothing": json.dumps(f["do_nothing"], sort_keys=True), "plateau_rule": f["plateau"]["rule"],
                    "plateau_reason": f["plateau"]["reason"], "playbook": text,
                    "playbook_sha256": hashlib.sha256(text.encode()).hexdigest(), "fit_sha256": json.dumps(fits)})
    cols = ["order", "id", "design", "selection_value", "reread_value", "gaps", "limits", "no_harm", "do_nothing",
            "plateau_rule", "plateau_reason", "playbook", "playbook_sha256", "fit_sha256"]
    lpath, _ = write(pd.DataFrame(out, columns=cols), f"{name}_finalists",
                     description=f"{ctx.spec.prereg_id}: the finalists' list in the declared order (the finalist "
                     "order rule; empty when none)", **common)
    lsha = _lf_sha(lpath)
    vpath = vwrite(rows, results_dir)                       # last: no counted rows without their results
    token = finalists_token(ctx.spec.prereg_id, ctx.sha, lsha, fixture=ctx.fixture) if out else None
    return {"variants": Path(vpath), "readings": Path(rpath), "candidates": Path(cpath), "list": Path(lpath),
            "list_sha256": lsha, "token": token, "fit_sha256": fits}


def emit_failure(ctx: Context, exc: BaseException, *, params: Mapping[str, Any], results_dir: Path,
                 name: str) -> None:
    """m-4, F-6: a refusal after the survey's first cell -- the variants rows, then the failure record, each attempted
    whatever the other does; a failure of either is noted on the refusal."""
    import pandas as pd

    write, vwrite = _writers(ctx)
    try:
        vwrite(variant_rows(ctx), results_dir)
    except Exception as e:
        exc.add_note(f"the variants rows could not be written: {type(e).__name__}: {e}")
    try:
        common = _common(ctx, dict(params, counts=ctx.ledger.counts(), failed=type(exc).__name__), results_dir)
        df = pd.DataFrame([{"exception": type(exc).__name__, "message": str(exc)[:2000],
                            "counts": json.dumps(ctx.ledger.counts(), sort_keys=True),
                            "candidates": _records_frame(ctx).to_json(orient="records")}])
        write(df, f"{name}_failure", description=f"{ctx.spec.prereg_id}: the survey refused after its first cell; "
              "its record and the counts (its variants rows written before it)", **common)
    except Exception as e:
        exc.add_note(f"the failure record could not be written: {type(e).__name__}: {e}")


# ------------------------------------------------------------------------------------------------ the driver


@dataclass
class Outcome:
    declaration_sha256: str
    pin_row: str
    finalists: list[dict[str, Any]]
    candidates: list[dict[str, Any]]
    floored: list[dict[str, Any]]
    token: str | None
    list_path: Path
    list_sha256: str
    readings_path: Path
    candidates_path: Path
    variants_path: Path
    counts: dict[str, Any]
    ledger: Any
    rounds: list[Any]
    bindings: dict[str, Any]
    once_line: str | None = None                            # Q-186b F-4: printed by the entry script
    screen: dict[str, Any] = field(default_factory=dict)    # Q-223: the screen's counts (`ScreenStats`), beside


def checkpoint_header(sha: str, spec: Spec, process: Mapping[str, Any], bound: Mapping[str, Any], name: str,
                      out_dir: Path, fixture: bool, once_line: str | None) -> dict[str, Any]:
    """Q-247 item 5: what binds a checkpoint to its run (`survey_parallel.resume_problems` refuses any change): the
    declaration, the commit and entry script, the spec (every seed in it, named apart too), the protocol, the parts'
    and engine's bindings, the run's name and folder (under a pin, the checkout's `results`), the once-line."""
    from extended import survey_parallel as SPL

    seeds = {"survey": spec.survey_seed, "rounds": spec.round_seed, "baselines": spec.baseline_seed,
             "plateau": spec.plateau_seed, "plateau_box": spec.plateau_box_seed, "protocol": list(spec.seeds),
             "reread": list(spec.reread_seeds), "plateau_seeds": None if spec.plateau_seeds is None else
             list(spec.plateau_seeds), "screen": None if spec.screen is None else list(spec.screen["seeds"])}
    return SPL.header_of(declaration_sha256=sha, commit=process["commit"], entry_sha256=process["entry_sha256"],
                         spec_digest=_digest(spec.raw), seeds=seeds, protocol_sha256=spec.protocol_sha256,
                         bindings=dict(bound), name=name, fixture=bool(fixture),
                         results_dir="<checkout>/results" if not fixture else str(out_dir), once_line=once_line)


def resume_once_problems(saved_line: Any, once: Path | None, sha: str) -> list[str]:
    """Q-247 item 5: a resume's once-record -- the marker exists and holds the checkpoint's once-line exactly (the run
    resumed is the run recorded)."""
    if once is None:
        return [] if saved_line is None else ["the checkpoint names a once-line, the run none"]
    marker = once_marker(once, sha)
    if not marker.is_file():
        return [f"no once-marker {marker}: nothing to resume (a run never recorded begins afresh)"]
    if marker.read_text(encoding="utf-8").strip() != str(saved_line):
        return ["the once-marker is not the checkpoint's once-line: another run's checkpoint"]
    return []


def _journal_sha(journal: Any) -> str | None:
    try:
        return journal.sha256()
    except Exception:                                       # noqa: BLE001 -- beside, never a check
        return None


def _mark(ckpt: Path, fname: str, body: Mapping[str, Any]) -> None:
    fd = os.open(ckpt / fname, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0))
    with os.fdopen(fd, "wb") as fh:
        fh.write(json.dumps(dict(body), sort_keys=True).encode("utf-8"))
        fh.flush()
        os.fsync(fh.fileno())


def _ended(ckpt: Path | None, journal: Any, how: str, exc: BaseException | None) -> None:
    """Q-247 item 5: the checkpoint marked ended (`ended.json`, exclusive) -- a run that finished or raised is never
    resumed; only a run killed (no end written) can be. The final journal's sha256 beside (the red team's m-3)."""
    if ckpt is None or journal is None:
        return
    _mark(ckpt, "ended.json", {"how": how, "exception": None if exc is None else type(exc).__name__,
                               "message": None if exc is None else str(exc)[:500],
                               "journal_sha256": _journal_sha(journal)})


def _emitting(ckpt: Path | None, journal: Any, params: dict[str, Any]) -> None:
    """The red team's m-5: before the outputs are written, the journal's sha256 and record count put into the
    result's parameters (m-3) and the checkpoint marked `survey_parallel.EMITTING` (exclusive) -- a run killed between
    its emit and its end is never resumed into a second emission (an emit begun is spent)."""
    from extended import survey_parallel as SPL

    if ckpt is None or journal is None:
        return
    params["journal"] = {"sha256": _journal_sha(journal), "records": int(journal._at + journal.appended),
                         "replayed_prefix_sha256": journal.prefix_sha256}
    _mark(ckpt, SPL.EMITTING, params["journal"])


def open_checkpoint(ckpt: Path) -> Any:
    """A resume's checkpoint opened (`survey_parallel.Journal.open`, its hold taken) and **its marks read again under
    the hold** (Q-263, the Q-247 fix check's f-3): the run being resumed may have ended or begun its emit between the
    first read of the marks and the hold -- either refuses here (`RunRepeated`), the hold released, nothing replayed
    and no failure record written."""
    from extended import survey_parallel as SPL

    try:
        journal = SPL.Journal.open(ckpt)
    except SPL.CheckpointHeld as e:                         # the red team's m-4: one run on a checkpoint
        raise RunRepeated(str(e)) from e
    for mark in ("ended.json", SPL.EMITTING):
        if os.path.lexists(Path(ckpt) / mark):
            journal.close()
            raise RunRepeated(f"REFUSED: the checkpoint {ckpt} records an ended run or an emit begun ({mark}), read "
                              "again under the hold: only a killed run resumes")
    return journal


def run_survey(declaration: Path | str, *, results_dir: Path | str, name: str, pin_fixture: str | None = None,
               engine: Engine | None = None, writer: Callable[..., Any] | None = None,
               variants_writer: Callable[..., Path] | None = None, once_file: Path | str | None = None,
               workers: int | None = None, checkpoint_dir: Path | str | None = None, resume: bool = False) -> Outcome:
    """The whole loop (the module docstring): refusals first, then steps 2-8. `engine`, the writers and `once_file`
    are honoured only under a fixture pin (and the engine is still bound); under a pin the once-record is `ONCE_FILE`,
    outside the checkout. **Q-247**: `workers`, `checkpoint_dir` and `resume` likewise under a fixture pin only; under
    a pin the checkpoint is `RUNS_DIR/survey_checkpoints/<sha256>/` (always), the worker count
    `survey_parallel.WORKERS_ENV` (default one) and a resume `survey_parallel.RESUME_ENV` set to the declaration's
    sha256."""
    from extended import survey_parallel as SPL

    path, out_dir = Path(declaration), Path(results_dir)
    if not path.is_file():
        raise NotPinned(f"REFUSED: the declaration {path} does not exist")
    raw = path.read_bytes()                                                # read once: hashed and parsed (n-3)
    sha = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    spec = load_spec(raw)
    pin_row = check_pinned(path, sha, spec, results_dir=out_dir, pin_fixture=pin_fixture)
    fixture = pin_fixture is not None
    own = [k for k in PART_NAMES if str(spec.parts[k]["id"]).startswith("extended.")]
    if fixture and own:
        raise PartRefused(f"REFUSED: a fixture pin builds no extended. part ({own}; Q-186b F-5): a preview of a real "
                          "search on real parts would be counted nowhere -- pin the declaration and run it once")
    if not fixture and (any(x is not None for x in (engine, writer, variants_writer, once_file, workers,
                                                     checkpoint_dir)) or resume):
        raise PartRefused("REFUSED: under a pin the engine, the writers, the once-record, the worker count and the "
                          "checkpoint are this repository's own; an injected one is honoured only under a fixture pin")
    if fixture:
        nworkers, resuming = int(workers or 1), bool(resume)
        ckpt = None if checkpoint_dir is None else Path(checkpoint_dir)
    else:
        nworkers = SPL.workers_from_env()
        want = os.environ.get(SPL.RESUME_ENV)
        if want is not None and want != sha:
            raise PartRefused(f"REFUSED: {SPL.RESUME_ENV} names {want[:12]!r}, not this declaration ({sha[:12]}): a "
                              "resume names its own run")
        resuming = want == sha
        ckpt = Path(RUNS_DIR) / SPL.CHECKPOINTS / sha
    if nworkers < 1:
        raise PartRefused(f"REFUSED: at least one worker, got {nworkers}")
    if resuming and ckpt is None:
        raise PartRefused("REFUSED: a resume reads its checkpoint: none named")
    for mark in ("ended.json", SPL.EMITTING):                # Q-247 item 5, m-5: only a run killed before its emit
        if resuming and os.path.lexists(ckpt / mark):
            raise RunRepeated(f"REFUSED: the checkpoint {ckpt} records an ended run or an emit begun ({mark}: "
                              f"{(ckpt / mark).read_text(encoding='utf-8')[:200]}): only a killed run resumes")
    E = engine or Engine.default()
    E.check()
    bound = check_bindings(spec, E)
    process = {"commit": FIXTURE_ROW, "entry_sha256": FIXTURE_ROW}
    if not fixture:
        mods = [spec.parts[k]["id"].partition(":")[0] for k in PART_NAMES] + \
            [m.__name__ for m in E.modules().values()] + list(OBJECTIVE_MODULES) + [DRIVER_MODULE]
        process = check_process(out_dir, mods, path)
    once = Path(ONCE_FILE) if not fixture else (Path(once_file) if once_file is not None else None)
    if once is not None:
        where = once_location_problem(once)
        if where:
            raise PartRefused(f"REFUSED: {where} (Q-186 m-5)")
        if not resuming:
            check_once_record(sha, once)
    check_data(spec)
    W = _wave42()
    obj = load_objective(W)
    values_path = ROOT / "results" / W.OUTPUT_NAME
    if not fixture:
        bad = values_provenance_problems(_sidecar(Path(f"{values_path}.manifest.json")), values_path)
        if bad:
            raise SpecRefused(f"REFUSED: {W42_RULE}'s values file is not a pinned application (Q-186 m-3): {bad}")
    check_rows(spec, pin_row, _raw_sha(values_path), fixture, values_name=W.OUTPUT_NAME)
    cal = load_calendar(W, obj.values)
    parts = {k: build_part(spec.parts[k], fixture=fixture) for k in PART_NAMES}
    if space_digest(parts["space"]) != spec.parts["space"]["digest"]:
        raise PartRefused("REFUSED: the built space's digest is not the declared one (M-4)")
    check_levers(parts["space"])
    protocol = E.SS.Protocol(spec.measure, spec.blocks, spec.seeds, spec.horizon,        # refuses held-out blocks
                             **({"start_stride": spec.start_stride, "start_offset": spec.start_offset}
                                if spec.grid is not None else {}))                         # Q-290: text 3's stride
    limit_names = tuple(lim["name"] for lim in obj.limits)
    screen_obj = None if spec.screen is None else E.SS.Screen(**dict(spec.screen))     # Q-234 item 3
    if E.SS.protocol_sha256(protocol, spec.reread_seeds, limit_names,
                            **({"screen": screen_obj} if screen_obj is not None else {}),
                            **({"plateau_seeds": spec.plateau_seeds} if spec.plateau_seeds is not None else {})
                            ) != spec.protocol_sha256:
        raise SpecRefused("REFUSED: the declared protocol sha256 is not the protocol's (Q-192's protocol_sha256 of the "
                          f"measure, blocks, seeds, horizon, re-read seeds, {W42_RULE}'s limits, the screen and "
                          "the plateau's seeds)")
    bad = heldout_problems(_existing_rows(out_dir / "variants.jsonl"))
    if bad:
        raise HeldOutRow(f"REFUSED: the variants ledger in {out_dir} already holds a held-out row: {bad[:3]}")
    check_once(sha, out_dir, name)
    limits = tuple(E.P.Limit(lim["name"], lim["bound"], lim["direction"]) for lim in obj.limits)
    journal, saved = None, None
    if resuming:                                            # Q-247 item 5: every binding the same, or refused
        journal = open_checkpoint(ckpt)
        saved = journal.header.get("once_line")
        bad = SPL.resume_problems(journal.header, checkpoint_header(sha, spec, process, bound, name, out_dir, fixture,
                                                                    saved)) + resume_once_problems(saved, once, sha)
        if bad:
            journal.close()
            raise RunRepeated(f"REFUSED: the run differs from its checkpoint (Q-247: a resume changes no commit, spec "
                              f"or seed): {bad}")
    runner = parts["runner"]
    if ckpt is not None or nworkers > 1:
        runner = SPL.CachedRunner(parts["runner"], part=spec.parts["runner"], fixture=fixture, workers=nworkers,
                                  journal=journal, checkpointed=ckpt is not None)
    ctx = Context(spec, E, W, obj, tuple(str(d) for d in cal.dates), cal, parts["space"], parts["gate"], tuple(spec.parts["gate"]["keys"]),
                  parts["schedule_builder"], runner, parts["playbook"], new_ledger(E), protocol, limits, sha,
                  writer, variants_writer, fixture)
    ctx.screen_obj = screen_obj
    check_bea_declared(ctx)                                 # the red team's m-2: before any reading or once record
    if spec.grid is not None and not fixture:               # Q-290 (ix): the ledger gate, before the once record
        from extended import survey_text3 as T3

        params_gate = T3.check_ledger_gate(_decisions(), spec.prereg_id, sha)
        print(f"survey-ledger-gate: the round's start row cites {params_gate}", flush=True)
    params = {"declaration_sha256": sha, "pin_row": pin_row, **process, "protocol_sha256": spec.protocol_sha256,
              "spec": spec.raw, "bindings": bound, "space_digest": spec.parts["space"]["digest"],
              "objective": {"values_sha256": obj.values_sha256, "values_row": spec.values_row,
                            "inactivity_guards": obj.guards},
              "no_harm": {"margin": spec.no_harm_margin, "margin_row": spec.margin_row},
              "round_spec": asdict(E.P.RoundSpec(**spec.round_kw)) if spec.grid is None else None, "task": TASK}
    if spec.grid is not None:                               # Q-290: the grid and its stop, in the result's parameters
        params["grid"] = {"cells": spec.grid.n, "stop_after": spec.grid.stop_after, "joint_cap": spec.grid.joint_cap}
    once_line = None
    from datetime import datetime, timezone
    if resuming:                                            # Q-247 item 5: the run recorded once, resumed
        once_line = saved
        if once is not None:
            params["once_record"] = str(once)
            with open(once, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps({"declaration_sha256": sha, "resume": True, "run_id": os.environ.get(RUN_ID_ENV),
                                     "replay_records": journal.records, "replay_sha256": journal.prefix_sha256,
                                     "when": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                                    sort_keys=True) + "\n")
        params["resume"] = {"replay_records": journal.records, "replay_sha256": journal.prefix_sha256}   # m-3
        print(f"survey-resume: {once_line} (checkpoint {ckpt}, {journal.records} calls replayed first, their sha256 "
              f"{journal.prefix_sha256})", flush=True)
    elif once is not None:                                  # m-5: recorded before the first cell, never rewritten
        once_line = record_once(sha, once, {"prereg_id": spec.prereg_id, "declaration": path.as_posix(), "pin_row": pin_row,
                                "commit": process["commit"], "run_id": os.environ.get(RUN_ID_ENV),
                                "results_dir": str(out_dir), "name": name,
                                "when": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        params["once_record"] = str(once)
        print(f"survey-once: {once_line}", flush=True)       # Q-186c: in the clean run's log, whatever follows
    if ckpt is not None and journal is None:                # Q-247 item 5: begun before the first cell
        try:
            journal = SPL.Journal.create(ckpt, checkpoint_header(sha, spec, process, bound, name, out_dir, fixture,
                                                                 once_line))
        except SPL.CheckpointHeld as e:
            raise RunRepeated(str(e)) from e
        runner.journal = journal
    if nworkers > 1:
        print(f"survey-parallel: {nworkers} workers (E-320 (4); the count changes no byte)", flush=True)
    try:
        designs = draw_survey(ctx)
        if ctx.ledger.protocol_sha256 != spec.protocol_sha256:
            raise SurveyRefused("the ledger's protocol is not the pinned declaration's (rb2-a)")
        params["ledger"] = {"protocol_sha256": ctx.ledger.protocol_sha256,
                            "declared": json.loads(json.dumps(E.SS.thaw(ctx.ledger.declared), default=str))}
        check_engine_rereads(ctx)
        record_baselines(ctx)
        read_all(ctx, designs, "survey")
        _checkpoint(ctx, "survey")
        if spec.stop_after is not None:                     # Q-290 (text 3): the screen stage only -- no rounds, no
            finalists = []                                  # promotion, no candidate, no finalist
            screen_end(ctx, params, journal)
        else:
            run_rounds(ctx)
            finalists = choose_finalists(ctx)
        _emitting(ckpt, journal, params)                    # m-5: an emit begun is never resumed
        em = emit(ctx, finalists, params=params, results_dir=out_dir, name=name)
    except SPL.WorkerCrashed as exc:                        # Q-247 fix round, the lead's ruling: a dead worker is a
        print(f"survey-crashed: {exc}", flush=True)         # crash -- no ended marker, no failure record, resumable
        raise
    except Exception as exc:
        try:
            _ended(ckpt, journal, "refused", exc)                # a run that raised is spent: never resumed
        finally:
            if ctx.ledger.rows:
                emit_failure(ctx, exc, params=params, results_dir=out_dir, name=name)
        raise
    finally:
        if isinstance(runner, SPL.CachedRunner):
            runner.close()
            print(f"survey-parallel-counts: {json.dumps(runner.counts, sort_keys=True)}", flush=True)
    _ended(ckpt, journal, "done", None)
    return Outcome(sha, pin_row, finalists, list(ctx.records), list(ctx.floored), em["token"], em["list"],
                   em["list_sha256"], em["readings"], em["candidates"], em["variants"], ctx.ledger.counts(),
                   ctx.ledger, ctx.rounds, bound, once_line, ctx.stats.as_dict())


def declare_parts(parts: Mapping[str, Mapping[str, Any]], engine: Engine | None = None) -> dict[str, Any]:
    """The `parts` block of a declaration for these factory ids, parameters and data, each with its binding, the
    space with its built digest (a drafting aid: the declaration's author runs it; the red team reads the result)."""
    out = {}
    for k, v in parts.items():
        v = dict(v)
        v.setdefault("data", {})
        if k == "space":
            v["digest"] = space_digest(build_part(v, fixture=True))
        out[k] = dict(v, sha256=part_sha(v))
    out["engine"] = {"id": ENGINE_LABEL, "sha256": engine_sha(engine or Engine.default())}
    return out


__all__ = ["TASK", "ENGINE_COMMIT", "ENGINE_LABEL", "GRID", "PROTOCOL_STRIDE", "real_sl", "screen_end", "SAVINGS", "saves", "table_report", "table_refusal",
           "PRUNE", "PRUNE_ROLES", "NO_FLOOR_ROLES", "PLATEAU_OPTIONAL", "prunes", "prune_report", "prune_why", "prune_audit",
           "checkpoint_header", "resume_once_problems",
           "plateau_gate_first", "memo_key", "same_journey", "SCREEN_KEYS", "SCREEN", "DECIDING", "TOPSTEP_RUNNER", "check_starts", "check_horizons", "news_check", "news_check_arms", "check_bea_declared", "promote", "W42_RULE", "W42_SCRIPT", "W42_R2_NAMES", "ObjectiveRule", "ENTRY_SCRIPT", "DESIGN_ARM", "BASELINE_ROLE",
           "BASELINES", "AS_TRADED", "REFLECTED", "TRIGGER", "SEARCH_TAG", "SEARCH_LAST", "DELTA_STAR", "NOT_PAID",
           "DO_NOTHING", "W42_PUBLIC", "FIXTURE_PREFIX", "FIXTURE_ROW", "FIXTURE_TOKEN", "REAL_TOKEN", "DATA_LINKS",
           "ONCE_FILE", "INVOCATION_ENV", "VALUES_NAME", "DRIVER_MODULE", "PART_NAMES",
           "OBJECTIVE_MODULES", "SurveyRefused", "NotPinned", "SpecRefused", "PartRefused", "RunRepeated",
           "HeldOutRow", "LimitDisagrees", "RunOutput", "Engine", "Objective", "Spec", "Context", "Outcome", "closure_files",
           "code_closure", "part_sha", "engine_sha", "objective_code", "objective_code_sha", "driver_tree", "entry_file",
           "w42_script_file", "build_part", "data_path_problem", "check_data",
           "check_bindings", "searched_levers", "check_levers", "space_digest", "tree_problems",
           "untracked_modules", "invocation_problems", "check_process", "load_spec", "fixture_pin", "check_pinned",
           "margin_row_carries", "values_row_carries", "check_rows", "check_once", "once_location_problem",
           "head_pinned_commit", "once_marker", "check_once_record", "record_once", "known_local_appdata",
           "localappdata_problem", "lock_problem", "read_values", "values_provenance_problems", "load_objective",
           "load_calendar", "composite", "limit_value", "new_ledger", "sessions_left", "validate_values", "book_check", "gate_check", "screen",
           "read_design", "read_all", "draw_survey", "check_engine_rereads", "record_baselines", "run_rounds",
           "beats_baselines", "limits_inside", "no_harm", "do_nothing_floor", "not_paid_floor", "passes_floors",
           "finalist_candidates", "plateau_step", "choose_finalists", "heldout_problems",
           "vendored_variants_writer", "variant_rows", "finalists_token", "emit", "emit_failure", "open_checkpoint", "run_survey", "declare_parts"]

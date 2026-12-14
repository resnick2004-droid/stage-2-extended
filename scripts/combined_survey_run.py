"""Q-297b part 2b (the combined survey's draft, sections 6, 9, 11 and 14): **the combined survey's run** -- section 6's
procedure in order (`combined_survey.run_procedure`) over the engine reader (`combined_engine.EngineReader`), once,
from a clean checkout of a committed commit under `run.lock`, after the pin, the pre-gate reading and the go row.
**Heavy** (the search years' bars); never run by a test.

    python scripts/combined_survey_run.py --declaration prereg/F-NN_combined_survey.md --go-row E-NNN \\
        --pre-gate results/combined_pregate.csv --map results/combined_resolution_map.csv --map-sha256 <its raw sha256> \\
        --preflight                                                                                     # light only
    python scripts/combined_survey_run.py --mem-plan            # the lock's --mem-gb at the worker count (light)
    python scripts/run_clean.py --name combined-survey --new --task Q-297b --hours <section 6's row> \\
        --mem-gb <the figure --mem-plan prints> -- \\
        python scripts/combined_survey_run.py --declaration ... --go-row ... --pre-gate ... --map ... --map-sha256 ...

**The worker count and the resume** (Q-299; F-13's switches, the invocation unchanged): the worker count from
`survey_parallel.WORKERS_ENV` (default one, the serial run; any count gives the serial run's bytes), a resume from
`survey_parallel.RESUME_ENV` set to the declaration's sha256 -- the same command again after the machine killed the run.
**The memory** (Q-299 (5); the readiness review of 2026-12-14, its figures cited, none typed): the lock's `--mem-gb`
is `mem_gb` on the measured peak a worker -- the larger of Q-297a's re-run's E-320 (4) row (`MEM_COST`, kind
`machine`, `peak:at_measured_sizes` `peak_gb_a_worker`) and its world load's private commit peak (kind `call`, `world`
`private_peak_mb`) -- one process at it serially, the survey's own process and each worker with workers (the survey's
process holds a world too: the starts, the control's diff, the pages); `--mem-plan` prints it from the file. Each call
computed prints a `combined-survey-rss:` line (the survey's process's private commit and peak, and the worker's) to
the run's log.

**The preflight** (`preflight`, light, no bar read; refusing): the declaration is a pinned family file
(`prereg/F-<n>_combined_survey.md`, never the draft, its LF sha256 the one decision row pins, `reader.pins`) and its
run spec loads (`combined_survey.load_spec`); the go row exists in the decision log and names that sha256; the
pre-gate result exists, matches its manifest (`results.verify_result`), names this declaration and held (its verdict
`holds`, section 9); **the base design is built in code** (fix round 1, the red team's B-2: `combined_base.
declared_base` -- every lever but the grid's four at the spec's `grid.fixed`, S1's stops from the re-run map's result,
`--map`, verified against its cited raw sha256 `--map-sha256` and its clean run's manifest; never a file handed over),
the go row names the map's sha256 too, and the pre-gate's record names the same map and the same base
(`combined_base.base_sha256`); **the major-news floor can read** (`survey_parts.BEA_DECLARED`: under the Topstep runner -- the reader's context, so the floor
is never skipped -- `survey._news_one` refuses every count while BEA's calendar is undeclared; Q-297b item 7, the
lead's ruling); `run.lock` is held by this clean run and the tree is clean (`survey.lock_problem`,
`survey.tree_problems`); no output of this run's names exists; the once-record outside the checkout holds no run of
this declaration (`survey.check_once_record`), and no earlier combined run, under any declaration, is open
(Q-299 fix round 1, m-2, `open_run_problems`: a once-line with neither a closing row nor its checkpoint's end mark --
a run killed or interrupted and never resumed to its end; the resume of that same run is allowed).

**The run** (`main`, then `run`): **every construction first** (Q-299 (2): the reader, `combined_engine.real_reader` --
the news rule, M3, the runner, W42-R2's rule, objective and calendar --, the pre-gate rows), then **the flatten smoke**
(Q-299 (3), `combined_engine.flatten_smoke`: the flatten rule's bundles built and the stress's code read on one start,
nothing kept), and only then -- the checkpoint folder refused if it already exists (m-4) -- the once-record, just
before the procedure (`survey.record_once`, its line printed), so a construction's failure spends nothing; the checkpoint begun with it (`survey_parallel.Journal` at
`RUNS_DIR/survey_checkpoints/<sha256>/`, its header binding the declaration, the commit, the entry script, the spec, the
coin seed, the go row, the pre-gate's and the map's sha256, the base, the reader's part, the name and the once-line);
every reader call journaled in the procedure's order through `combined_engine.CachedReader`; one BLAS thread forced
in the survey's process and its workers and bound in the header (m-9). A run killed by the machine
(or a worker's death, `survey_parallel.WorkerCrashed`; or an interrupt) writes no failure and no end mark: it is
**resumed**, not spent -- the resume binds to its once-record (`survey.resume_once_problems`) and to every header field
(`survey_parallel.resume_problems`), refusing any difference, replays the journal and computes on. A run that raised (a
refusal, a defect) is spent: its end mark, its failure record, its closing row in the once-record (m-2; a run that
held closes it too). The read-ledger lines beside the result are counted by the run's ids across its resumes (m-3). The runner under the deciding news rule and M3
(`combined_news`); W42-R2's scoring on the pinned calendar; the gate on its declared keys at the spec's pair cap
(`survey_parts.make_gate(pair_cap=spec.pair_cap)`, section 5); the no-harm floor from the design's real path (O-4's
form: the as-traded composite less the reflected one, not below -delta*); the pre-gate reading read back from its rows
(`combined_pregate.from_rows`, the CSV parsed round-trip exact) for section 6's recompute; every reading recorded by
role (`Recorder`). **The emit** (`emit`, each with its sidecar through `results.write_result`): `<name>_readings` (every
reading: role, cell, size, composite per seed, limits, floors, refusal, and what is beside it: the major-news report
with M3's count, the D-429 count, the supply), `<name>_finalists` (the finalists in order with their probes, carried
design, flatten stress and playbook page and its sha256), `<name>_outcome` (the exit, the counts, the log in order, the
procedure's beside -- the control, the recompute, E-015 -- and each size's baseline reports); then the variants rows
(`results/variants.jsonl`, every grid cell, probe, plateau neighbour and baseline once by role, each under its role's
ledger label, `combined_seeds.ledger_label` -- labels that key no draw; held-out free, `survey.heldout_problems`), last,
after the checkpoint's emit mark (`survey_parallel.EMITTING`: an emit begun is never resumed). A refusal after the
once-record writes the variants rows, **the readings read so far** (`<name>_readings`, Q-299 (4)) and a failure record
(`<name>_failure`) before it re-raises (F-13's m-4 form).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

if __name__ == "__main__":                               # Q-299 fix round 1 (m-9): forced, before numpy loads
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[_k] = "1"

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-297b"
NAME = "combined_survey"
OUTPUTS = ("readings", "finalists", "outcome", "failure")
ONCE_NAME = "combined_survey_once.jsonl"
ENTRY = "scripts/combined_survey_run.py"
DECLARATION = re.compile(r"prereg/F-\d+_combined_survey\.md")
EXIT_DONE, EXIT_REFUSED, EXIT_B = 0, 1, 3
#: each ledger role's label (`combined_seeds.ledger_label`, a role drawn by nothing): the grid's cells, the plateau's
#: neighbours, and -- the role section 12 names no seed for (Q-297b item 6, the lead's: "use ledger_label") -- the
#: baselines and the probes under the grid's label, the enumeration they are read beside
ROLE_LABEL = {"grid": "combined_grid", "plateau": "combined_plateau", "probe": "combined_grid",
              "baseline": "combined_grid"}


class RunRefused(RuntimeError):
    """The run script's own refusal (a variants row naming the held-out years)."""


def _sha_lf(raw: bytes) -> str:
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def once_path() -> Path:
    from extended import RUNS_DIR

    return Path(RUNS_DIR) / ONCE_NAME


ENV_RESUME_HINT = "survey_parallel.RESUME_ENV set to its sha256"


def checkpoints_path() -> Path:
    from extended import RUNS_DIR
    from extended import survey_parallel as SPL

    return Path(RUNS_DIR) / SPL.CHECKPOINTS


def closing_row(once: Path, sha: str, how: str) -> str:
    """Q-299 fix round 1 (m-2): the once-record's closing row of a run of this declaration (`how`: "done", "refused", or
    a decision row's id when the lead closes an abandoned run by hand), appended, never rewritten."""
    from datetime import datetime, timezone

    from extended import survey as SV

    line = json.dumps({"declaration_sha256": sha, "closed": str(how), "run_id": os.environ.get(SV.RUN_ID_ENV),
                       "when": datetime.now(timezone.utc).isoformat(timespec="seconds")}, sort_keys=True)
    with open(once, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return line


def open_runs(once: Path, checkpoints: Path) -> list[str]:
    """Q-299 fix round 1 (m-2): the declarations (sha256) whose run the once-record opened and nothing closed -- no
    closing row in the log (`closing_row`) and no end mark in its checkpoint (`ended.json`) -- in the log's order. A
    run killed or interrupted (an interrupt leaves a run resumable, as a kill does) stays open until it is resumed to
    its end or closed by hand."""
    from extended import survey as SV

    recs = SV._once_records(Path(once)) if Path(once).is_file() else []
    closed = {r["declaration_sha256"] for r in recs if "closed" in r}
    out: list[str] = []
    for r in recs:
        s_ = r["declaration_sha256"]
        if "closed" in r or r.get("resume") or s_ in closed or s_ in out:
            continue
        if not os.path.lexists(Path(checkpoints) / s_ / "ended.json"):
            out.append(s_)
    return out


def open_run_problems(once: Path, checkpoints: Path, sha: str | None, resuming: bool) -> list[str]:
    """m-2's refusal: no new combined run, under any declaration, while an earlier run is open; the resume of that same
    run (its own declaration, `resuming`) still allowed."""
    left = [s_ for s_ in open_runs(once, checkpoints) if not (resuming and s_ == sha)]
    return [f"the once-record {once} holds a combined run never ended (declaration {s_[:12]}: no closing row, no end "
            f"mark in {Path(checkpoints) / s_}): resume it ({ENV_RESUME_HINT}) or close it under a decision row (a "
            f"closing row, `closing_row`) before any other combined run (Q-299 fix round 1, m-2)" for s_ in left]



def preflight(declaration: Path, go_row: str, pre_gate: Path, map_path: Path, map_sha256: str, *, lock: bool = True,
              decisions_text: str | None = None, results_dir: Path | None = None, once: Path | None = None,
              space: Any = None, resuming: bool = False, checkpoints: Path | None = None) -> dict:
    """The light refusals (the module docstring): {"holds", "problems", "sha", "base", "base_sha256"}; `space` a
    test's survey space (default `combined_base.survey_space`). `resuming` (Q-299): the once-record holds the killed
    run's line by design, so its check is the resume's binding (`run`: `survey.resume_once_problems`), not this one."""
    from extended import combined_base as CBS
    from extended import combined_survey as CV
    from extended import reader as R
    from extended import results as XR
    from extended import survey as SV
    from extended import survey_parts as SP

    problems: list[str] = []
    p, out_dir = Path(declaration), Path(results_dir or ROOT / "results")
    if not p.is_file():
        return {"holds": False, "problems": [f"no declaration at {p}"], "sha": None, "base": None, "base_sha256": None}
    raw = p.read_bytes()
    sha = _sha_lf(raw)
    spec = None
    try:
        spec = CV.load_spec(raw)
    except CV.CombinedRefused as e:
        problems.append(str(e))
    base, bsha = None, None
    if spec is not None:                                 # the red team's B-2: the base built in code, checked
        base, bad = CBS.declared_base(spec.raw["grid"]["fixed"], map_path, str(map_sha256), space=space)
        problems += [f"the base design: {x}" for x in bad]
        base = None if bad else base
        bsha = None if base is None else CBS.base_sha256(base)
    try:
        rel = p.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        rel = p.as_posix()
    text = SV._decisions() if decisions_text is None else decisions_text
    if not DECLARATION.fullmatch(rel):
        problems.append(f"{rel} is not a pinned family file prereg/F-<n>_combined_survey.md (the draft never runs)")
    elif R.pins(text).get(rel) != {sha}:
        problems.append(f"{rel} (LF sha256 {sha[:12]}) is not pinned by one decision row")
    try:
        CV.check_go(go_row)
        rows = [ln for ln in text.splitlines() if R.ROW.match(ln) and R.ROW.match(ln).group(1) == go_row]
        if not rows or not any(sha in ln for ln in rows):
            problems.append(f"the go row {go_row} is not in the decision log naming the declaration's sha256")
        elif not any(str(map_sha256) in ln for ln in rows if sha in ln):
            problems.append(f"the go row {go_row} does not name the re-run map's sha256 {str(map_sha256)[:12]}")
    except CV.CombinedRefused as e:
        problems.append(str(e))
    pg = Path(pre_gate)
    if not pg.is_file():
        problems.append(f"no pre-gate result at {pg} (section 9: the survey runs only on it)")
    else:
        ok, why = XR.verify_result(pg)
        man = XR._vendored.manifest_path_for(pg)
        params = json.loads(man.read_text(encoding="utf-8")).get("parameters", {}) if man.is_file() else {}
        if not ok:
            problems.append(f"the pre-gate result does not match its manifest: {why}")
        if not Path(str(params.get("declaration", ""))).as_posix().endswith(rel) or params.get("verdict") != "holds":
            problems.append(f"the pre-gate result names {params.get('declaration')!r} with verdict "
                            f"{params.get('verdict')!r}, not this declaration holding")
        if params.get("map_sha256") != str(map_sha256) or (bsha is not None and params.get("base_sha256") != bsha):
            problems.append(f"the pre-gate result was read on the map {str(params.get('map_sha256'))[:12]} and the base "
                            f"{str(params.get('base_sha256'))[:12]}, not this run's ({str(map_sha256)[:12]}, "
                            f"{str(bsha)[:12]})")
    if not SP.BEA_DECLARED:                              # Q-297b item 7: the floor refuses under the Topstep runner
        problems.append("the major-news floor's check refuses every count under the Topstep runner while BEA's "
                        "calendar is undeclared (survey._news_one, survey_parts.BEA_DECLARED False): the lead's ruling "
                        "(Q-297b item 7)")
    if lock:
        why = SV.lock_problem()
        if why:
            problems.append(why)
        problems += [f"the tree is not clean: {x}" for x in SV.tree_problems()]
    there = [f"{NAME}_{o}.csv" for o in OUTPUTS if (out_dir / f"{NAME}_{o}.csv").exists()]
    if there:
        problems.append(f"{there} exist: a result is never overwritten")
    o = once_path() if once is None else Path(once)
    where = SV.once_location_problem(o)
    if where:
        problems.append(where)
    try:
        if not resuming:
            SV.check_once_record(sha, o)
    except SV.RunRepeated as e:
        problems.append(str(e))
    try:                                                 # m-2: no new combined run while an earlier one is open
        problems += open_run_problems(o, checkpoints_path() if checkpoints is None else Path(checkpoints), sha,
                                      resuming)
    except SV.RunRepeated as e:
        problems.append(str(e))
    return {"holds": not problems, "problems": problems, "sha": sha, "base": base, "base_sha256": bsha}


class Recorder:
    """The reader, every reading recorded in order with its role (`grid`, `plateau`, `probe`, `baseline`) and size;
    every other attribute the reader's own."""

    def __init__(self, reader: Any):
        self.reader = reader
        self.rows: list[dict[str, Any]] = []

    def __getattr__(self, name: str) -> Any:
        return getattr(self.reader, name)

    def _add(self, role: str, rid: str, size: str, r: Any) -> Any:
        self.rows.append({"role": role, "id": rid, "size": size, "reading": r})
        return r

    def cell(self, c: Any, size: str) -> Any:
        from extended import combined_survey as CV

        return self._add("plateau" if size == "plateau" else "grid", CV.cell_id(c), size, self.reader.cell(c, size))

    def plateau(self, c: Any) -> Any:
        from extended import combined_survey as CV

        return self._add("plateau", CV.cell_id(c), "plateau", self.reader.plateau(c))

    def probe(self, c: Any, kind: str, size: str, base_kind: str | None) -> Any:
        from extended import combined_survey as CV

        return self._add("probe", f"{CV.cell_id(c)}|probe={kind}", size, self.reader.probe(c, kind, size, base_kind))

    def baselines(self, size: str) -> Mapping[str, Any]:
        got = self.reader.baselines(size)
        if not any(r["role"] == "baseline" and r["size"] == size for r in self.rows):
            for b, x in got.items():
                self._add("baseline", b, size, x)
        return got


def _jsonable(x: Any) -> Any:
    import numpy as np

    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.integer, np.floating, np.bool_)):
        return x.item()
    if hasattr(x, "composite") and hasattr(x, "limits"):            # a Reading
        return {"id": x.id, "composite_mean": float(np.mean(x.composite)) if len(x.composite) else None,
                "limits": _jsonable(dict(x.limits)), "floors": _jsonable(dict(x.floors)), "refused": x.refused}
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    return repr(x)


def _dumps(x: Any) -> str:
    return json.dumps(_jsonable(x), sort_keys=True, default=str)


# TODO(m-8, the Q-299 red team's; the lead records it): `beside` is keyed by a reading's id only, so a cell read at
# several sizes carries its last read's news, D-429 count and supply on every row -- beside only; key by (id, size).
def readings_frame(rec: Recorder, beside: Mapping[str, Mapping[str, Any]]) -> Any:
    """`<name>_readings`: one row a reading, in the order read."""
    import pandas as pd

    rows = []
    for i, r in enumerate(rec.rows):
        x = r["reading"]
        rows.append({"order": i, "role": r["role"], "id": r["id"], "size": r["size"],
                     "composite_per_seed": json.dumps([float(v) for v in x.composite]),
                     "limits": _dumps(dict(x.limits)), "floors": _dumps(dict(x.floors)),
                     "refused": "" if x.refused is None else str(x.refused),
                     "beside": _dumps(beside.get(r["id"], {}))})
    return pd.DataFrame(rows, columns=["order", "role", "id", "size", "composite_per_seed", "limits", "floors",
                                       "refused", "beside"])


def variant_rows(rec: Recorder, prereg_id: str, sha: str) -> list[dict[str, Any]]:
    """Every grid cell, probe, plateau neighbour and baseline once by role, under its role's ledger label (the module
    docstring), held-out free."""
    from extended import combined_seeds as CSS
    from extended import survey as SV

    seen: dict[tuple[str, str], dict[str, Any]] = {}
    for r in rec.rows:
        key = (r["role"], r["id"])
        row = seen.setdefault(key, {"prereg_id": prereg_id, "seed": CSS.ledger_label(ROLE_LABEL[r["role"]]),
                                    "params": {"role": r["role"], "id": r["id"], "sizes": [],
                                               "_declaration_sha256": sha, "_task": TASK},
                                    "label": f"{r['role']}:read"})
        row["params"]["sizes"].append(r["size"])
        if r["reading"].refused is not None:
            row["label"] = f"{r['role']}:refused"
    rows = list(seen.values())
    bad = SV.heldout_problems(rows)
    if bad:
        raise RunRefused(f"REFUSED: a variants row names the held-out years: {bad[:3]}")
    return rows


def emit(out: Any, rec: Recorder, *, spec: Any, sha: str, params: Mapping[str, Any], pages: Mapping[str, str],
         carried: Mapping[str, Any], writer: Callable[..., Any], variants_writer: Callable[..., Any],
         results_dir: Path, seed: int) -> dict[str, Any]:
    """The run's results (the module docstring), the variants rows last."""
    import pandas as pd

    pid = str(spec.raw["prereg_id"])
    common = dict(script=ENTRY, seed=int(seed), parameters=dict(params), results_dir=results_dir, prereg_id=pid,
                  variant_count=len({(r["role"], r["id"]) for r in rec.rows}))
    rpath, _ = writer(readings_frame(rec, getattr(rec.reader, "beside", {})), f"{NAME}_readings",
                      description=f"{pid}: every reading of the combined survey in the order read, by role and size, "
                                  "with the major-news report, M3's count, the D-429 count and the supply beside "
                                  "(search years only)", **common)
    frows = []
    for i, f in enumerate(out.finalists, 1):
        text = str(pages[f["cell"]]).replace("\r\n", "\n")
        frows.append({"order": i, "id": f["cell"], "set": json.dumps(list(f["set"])), "carries": _dumps(f["carries"]),
                      "design": _dumps(carried[f["cell"]]), "gaps": _dumps(f["gaps"]), "limits": _dumps(f["limits"]),
                      "probes": _dumps({k: f.get(k) for k in ("probe_rl3", "probe_L3", "probe_L2")}),
                      "flatten_stress": _dumps(f.get("flatten_stress")), "plateau": _dumps(f.get("plateau_info")),
                      "playbook": text, "playbook_sha256": hashlib.sha256(text.encode()).hexdigest()})
    lpath, _ = writer(pd.DataFrame(frows, columns=["order", "id", "set", "carries", "design", "gaps", "limits", "probes",
                                                   "flatten_stress", "plateau", "playbook", "playbook_sha256"]),
                      f"{NAME}_finalists", description=f"{pid}: the finalists in the declared order with their probes, "
                      "carried design, flatten stress (beside) and playbook page (empty when none)", **common)
    orow = {"exit": out.exit or "", "counts": _dumps(out.counts), "log": _dumps(out.log), "beside": _dumps(out.beside),
            "baseline_beside": _dumps(getattr(rec.reader, "baseline_beside", {}))}
    opath, _ = writer(pd.DataFrame([orow], columns=list(orow)), f"{NAME}_outcome",
                      description=f"{pid}: the procedure's exit, counts and log, the control, the recompute and "
                                  "E-015's check, each size's baseline reports", **common)
    vpath = variants_writer(variant_rows(rec, pid, sha), results_dir)
    return {"readings": rpath, "finalists": lpath, "outcome": opath, "variants": vpath}


def emit_failure(exc: BaseException, rec: Recorder, *, spec: Any, sha: str, params: Mapping[str, Any],
                 writer: Callable[..., Any], variants_writer: Callable[..., Any], results_dir: Path, seed: int) -> None:
    """A refusal after the once-record: the variants rows, the readings read so far (Q-299 (4): a late refusal keeps
    what was read; unless the emit wrote them already), then the failure record, each attempted whatever the others
    do; a failure of any is noted on the refusal."""
    import pandas as pd

    pid = str(spec.raw["prereg_id"])
    try:
        variants_writer(variant_rows(rec, pid, sha), results_dir)
    except Exception as e:                               # noqa: BLE001 -- noted on the refusal, never swallowed
        exc.add_note(f"the variants rows could not be written: {type(e).__name__}: {e}")
    try:
        if not (Path(results_dir) / f"{NAME}_readings.csv").exists():
            writer(readings_frame(rec, getattr(rec.reader, "beside", {})), f"{NAME}_readings", script=ENTRY,
                   seed=int(seed), parameters=dict(params, failed=type(exc).__name__), results_dir=results_dir,
                   prereg_id=pid, variant_count=len({(r["role"], r["id"]) for r in rec.rows}),
                   description=f"{pid}: the readings the combined survey read before it refused, in the order read, "
                               "by role and size, with what is beside each (search years only); its failure record "
                               "beside")
    except Exception as e:                               # noqa: BLE001
        exc.add_note(f"the readings could not be written: {type(e).__name__}: {e}")
    try:
        df = pd.DataFrame([{"exception": type(exc).__name__, "message": str(exc)[:2000], "readings": len(rec.rows)}])
        writer(df, f"{NAME}_failure", script=ENTRY, seed=int(seed), parameters=dict(params, failed=type(exc).__name__),
               results_dir=results_dir, prereg_id=pid,
               description=f"{pid}: the combined survey refused after its once-record; its variants rows before it")
    except Exception as e:                               # noqa: BLE001
        exc.add_note(f"the failure record could not be written: {type(e).__name__}: {e}")


def carried_design(cell: Any, base: Mapping[str, Any], carries: Mapping[str, Any]) -> dict[str, Any]:
    """A finalist's design as carried: the cell on the base, `rl3` where its probe was adopted, L where L = 3 or 2
    was."""
    from extended import combined_engine as CE
    from extended import combined_probe as CP
    from extended import combined_space as CSP

    d = CSP.design_of(cell, base)
    if carries.get("T1_ny_am") == "rl3":
        d = CP.rl3_probe(d)
    if int(carries.get("L", 5)) != 5:
        d = CE.latency_probe(d, int(carries["L"]))
    return d


#: Q-299 (5): the cost file the lock's `--mem-gb` is read from (Q-297a's re-run, E-411) and its rows -- (kind, label,
#: metric, the factor to GB): E-320 (4)'s measured peak a worker, and the world load's private commit peak
MEM_COST = "results/q297_pilot_cost_r2.csv"
MEM_ROWS = (("machine", "peak:at_measured_sizes", "peak_gb_a_worker", 1.0),
            ("call", "world", "private_peak_mb", 1.0 / 1024.0))


def mem_gb(workers: int, peak_gb: float) -> int:
    """The lock's `--mem-gb` (the module docstring): the measured peak a worker for the one process of a serial run;
    with workers, for the survey's own process and each worker -- rounded up to a whole GB."""
    import math

    if not (math.isfinite(float(peak_gb)) and float(peak_gb) > 0):
        raise RunRefused(f"REFUSED: a measured peak is a positive number of GB, got {peak_gb!r}")
    n = 1 if int(workers) <= 1 else int(workers) + 1
    return int(math.ceil(n * float(peak_gb)))


def mem_plan(cost: Path, workers: int) -> dict[str, Any]:
    """`mem_gb` from the cost file's `MEM_ROWS` (each present once, finite), the larger peak read."""
    import csv
    import math

    got: dict[tuple[str, str, str], list[float]] = {}
    with open(cost, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = (r.get("kind"), r.get("label"), r.get("metric"))
            if any(k == m[:3] for m in MEM_ROWS):
                got.setdefault(k, []).append(float(r["value"]) if str(r.get("value", "")).strip() else math.nan)
    peaks = {}
    for kind, label, metric, f in MEM_ROWS:
        v = got.get((kind, label, metric), [])
        if len(v) != 1 or not math.isfinite(v[0]):
            raise RunRefused(f"REFUSED: {cost} holds {len(v)} row(s) {kind},{label},{metric} (one finite wanted)")
        peaks[f"{kind}:{label}:{metric}"] = v[0] * f
    peak = max(peaks.values())
    return {"workers": int(workers), "peak_gb_a_worker": peak, "peaks_gb": peaks, "mem_gb": mem_gb(workers, peak),
            "source": str(cost)}


def run_ids(once: Path, sha: str) -> list[Any]:
    """Q-299 fix round 1 (m-3): the run ids of this declaration's run in the once-record -- its opening line's and each
    resume's -- in the log's order (None where a line names none: a run outside `scripts/run_clean.py`)."""
    from extended import survey as SV

    recs = SV._once_records(Path(once)) if Path(once).is_file() else []
    return [r.get("run_id") for r in recs if r["declaration_sha256"] == sha and "closed" not in r]


def ledger_count(ledger: Path, ids: Sequence[Any], at_start: int) -> dict[str, Any]:
    """m-3: the read ledger's lines this run wrote -- by its run ids across every resume when each of its once-lines
    names one (every process of the run, its constructions and the smoke included, the killed segments too); else
    (a run outside a clean checkout) the lines since this process's first act, `at_start`. Beside, deciding nothing."""
    from extended import combined_reading as CR

    if ids and all(isinstance(i, str) and i for i in ids):
        want, n = set(ids), 0
        p = Path(ledger)
        if p.is_file():
            for ln in p.read_text(encoding="utf-8").splitlines():
                try:
                    rec = json.loads(ln) if ln.strip() else None
                except ValueError:
                    continue
                if isinstance(rec, dict) and (rec.get("who") or {}).get("run_id") in want:
                    n += 1
        return {"read_ledger_lines": n, "read_ledger_basis": {"run_ids": sorted(want)}}
    return {"read_ledger_lines": CR.ledger_lines(ledger) - int(at_start),
            "read_ledger_basis": "this process's lines since its first act (no run id)"}


def _finish(inner: Any, out: Any, spec: Any, base: Mapping[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
    """Each finalist's carried design and its playbook page (on the survey's own reader: its runner's job and world)."""
    from extended import combined_survey as CV
    from extended import survey_playbook as PBW

    pages, carried = {}, {}
    cells = {CV.cell_id(c): c for c in spec.cells}
    for f in out.finalists:
        d = carried_design(cells[f["cell"]], base, f["carries"])
        carried[f["cell"]] = d
        pages[f["cell"]] = PBW.render(PBW.write(inner.rn.job(inner.schedule_of(d), inner.rn.world.base)))
    return pages, carried


def run(pf: Mapping[str, Any], *, declaration: Path | str, go_row: str, pre_gate: Path | str, map_path: Path | str,
        map_sha256: str, workers: int = 1, resume: str | None = None, part: Mapping[str, Any] | None = None,
        writer: Callable[..., Any] | None = None, variants_writer: Callable[..., Any] | None = None,
        results_dir: Path | None = None, once: Path | None = None, checkpoints: Path | None = None,
        process: Mapping[str, str] | None = None, smoke: Callable[[Any], Any] | None = None,
        finish: Callable[..., Any] | None = None, log: Callable[[str], None] | None = None,
        ledger: Path | None = None) -> int:
    """The run after a preflight that held (the module docstring): `workers` and `resume` the environment's
    (`main`). The keyword pieces after them default to the run's own (the real reader's part, the results writer, the
    checkout's `results`, the once-record and checkpoints outside the checkout, the commit and entry script, the
    flatten smoke, the playbook pages); a test passes stand-ins and temporary folders."""
    from datetime import datetime, timezone

    import pandas as pd

    from extended import RUNS_DIR
    from extended import combined_engine as CE
    from extended import combined_pregate as PG
    from extended import combined_reading as CR
    from extended import combined_seeds as CSS
    from extended import combined_survey as CV
    from extended import reader as RDR
    from extended import survey as SV
    from extended import survey_parallel as SPL

    ledger = ROOT / RDR.LEDGER_REL if ledger is None else Path(ledger)
    at_start = CR.ledger_lines(ledger)                   # m-3: the first act, before any construction reads
    threads = CE.force_one_thread()                      # m-9: forced (the entry forced it before numpy), bound below
    sha, decl = str(pf["sha"]), Path(declaration)
    if resume is not None and resume != sha:
        raise RunRefused(f"REFUSED: {SPL.RESUME_ENV} names {str(resume)[:12]!r}, not this declaration ({sha[:12]}): a "
                         "resume names its own run")
    resuming = resume == sha
    say = log or (lambda s: print(s, flush=True))
    spec = CV.load_spec(decl.read_bytes())
    base = dict(pf["base"])                              # the red team's B-2: built in code, checked by the preflight
    part = CE.real_part(decl.as_posix(), base) if part is None else dict(part)
    if writer is None:
        from extended import results as RES

        writer = RES.write_result
    variants_writer = SV.vendored_variants_writer if variants_writer is None else variants_writer
    out_dir = ROOT / "results" if results_dir is None else Path(results_dir)
    once = once_path() if once is None else Path(once)
    ckpt = (Path(RUNS_DIR) / SPL.CHECKPOINTS if checkpoints is None else Path(checkpoints)) / sha
    if process is None:
        process = {"commit": RDR._commit(ROOT, "the combined survey"), "entry_sha256": SPL.file_sha256(ROOT / ENTRY)}
    # Q-299 (2): every construction before the once-record -- a failure here spends nothing
    inner = CE.build_reader(part)
    pre = PG.from_rows(pd.read_csv(pre_gate, float_precision="round_trip").to_dict("records"))
    smoked = (CE.flatten_smoke if smoke is None else smoke)(inner)          # Q-299 (3): before the once-record
    say(f"combined-survey-smoke: {json.dumps(smoked, sort_keys=True, default=str)}")
    seed, coin_part = CSS.coin(CSS.COIN_ROLE)

    def header(once_line: Any) -> dict[str, Any]:
        return SPL.header_of(declaration_sha256=sha, commit=process["commit"], entry_sha256=process["entry_sha256"],
                             spec_digest=SV._digest(dict(spec.raw)),
                             seeds={"coin_role": CSS.COIN_ROLE, "coin": int(seed), "coin_part": coin_part},
                             go_row=go_row, pre_gate_sha256=SPL.file_sha256(Path(pre_gate)),
                             map_sha256=str(map_sha256), base_sha256=pf.get("base_sha256"), part=part, name=NAME,
                             results_dir="<checkout>/results" if results_dir is None else str(out_dir),
                             blas_threads=threads, once_line=once_line)

    params = {"task": TASK, "declaration": decl.as_posix(), "declaration_sha256": sha, "go_row": go_row,
              "pre_gate": str(pre_gate), "map": str(map_path), "map_sha256": str(map_sha256),
              "base_design": json.loads(json.dumps(base, default=str)), "base_sha256": pf.get("base_sha256"),
              **CE.reader_params(inner),
              "baselines": "build_rule_bundle(name, news_rule=rule) (Q-297b part 3b)", "pair_cap": spec.pair_cap,
              "coin_role": CSS.COIN_ROLE, "blas_threads": threads}
    if resuming:                                         # Q-299 (1): the run recorded once, resumed
        for mark in ("ended.json", SPL.EMITTING):
            if os.path.lexists(ckpt / mark):
                raise SV.RunRepeated(f"REFUSED: the checkpoint {ckpt} records an ended run or an emit begun ({mark}): "
                                     "only a killed run resumes")
        try:
            journal = SV.open_checkpoint(ckpt)
        except SPL.ParallelRefused as e:
            raise RunRefused(str(e)) from e
        saved = journal.header.get("once_line")
        bad = SPL.resume_problems(journal.header, header(saved)) + SV.resume_once_problems(saved, once, sha)
        if bad:
            journal.close()
            raise RunRefused(f"REFUSED: the run differs from its checkpoint (a resume changes no declaration, commit, "
                             f"spec, seed, input or once-line): {bad}")
        once_line = saved
        with open(once, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"declaration_sha256": sha, "resume": True, "run_id": os.environ.get(SV.RUN_ID_ENV),
                                 "replay_records": journal.records, "replay_sha256": journal.prefix_sha256,
                                 "when": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                                sort_keys=True) + "\n")
        params["resume"] = {"replay_records": journal.records, "replay_sha256": journal.prefix_sha256}
        say(f"combined-survey-resume: {once_line} (checkpoint {ckpt}, {journal.records} calls replayed first, their "
            f"sha256 {journal.prefix_sha256})")
    else:                                                # Q-299 (2): just before the procedure, nothing left to build
        if os.path.lexists(ckpt):                        # m-4: refused before the once-record, never after it
            raise RunRefused(f"REFUSED (Q-299 fix round 1, m-4): the checkpoint folder {ckpt} exists before this "
                             "fresh run's once-record (a stale checkpoint, or a resume launched without "
                             f"{SPL.RESUME_ENV}): nothing recorded; the lead looks")
        once_line = SV.record_once(sha, once, {"prereg_id": spec.raw["prereg_id"], "declaration": decl.as_posix(),
                                               "go_row": go_row, "entry": ENTRY, "name": NAME,
                                               "commit": process["commit"], "run_id": os.environ.get(SV.RUN_ID_ENV),
                                               "when": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        say(f"combined-survey-once: {once_line}")
        try:
            journal = SPL.Journal.create(ckpt, header(once_line))
        except SPL.ParallelRefused as e:
            raise RunRefused(str(e)) from e
    params["once_record"] = once_line
    if workers > 1:
        say(f"combined-survey-parallel: {workers} workers (E-320 (4); the count changes no byte)")
    cached = CE.CachedReader(inner, part=part, workers=workers, journal=journal, log=say)
    rec = Recorder(cached)
    try:
        out = CV.run_procedure(rec, spec, go_row=go_row, pre_gate=pre)
        pages, carried = (_finish if finish is None else finish)(inner, out, spec, base)
        params.update(ledger_count(ledger, run_ids(once, sha), at_start))     # m-3: counted last, before the write
        SV._emitting(ckpt, journal, params)              # an emit begun is never resumed (m-5's form)
        got = emit(out, rec, spec=spec, sha=sha, params=params, pages=pages, carried=carried, writer=writer,
                   variants_writer=variants_writer, results_dir=out_dir, seed=int(seed))
    except SPL.WorkerCrashed as exc:                     # a dead worker is a crash: no end mark, no failure, resumable
        say(f"combined-survey-crashed: {exc}")
        raise
    except Exception as e:                               # a refusal or a defect: the run is spent; an interrupt
        try:                                             # (BaseException) is not caught: resumable, as a kill is
            SV._ended(ckpt, journal, "refused", e)
        finally:
            try:
                emit_failure(e, rec, spec=spec, sha=sha, params=params, writer=writer,
                             variants_writer=variants_writer, results_dir=out_dir, seed=int(seed))
            finally:
                closing_row(once, sha, "refused")        # m-2: the once-record closed
        raise
    finally:
        cached.close()
        say(f"combined-survey-counts: {json.dumps(cached.counts, sort_keys=True)}")
    SV._ended(ckpt, journal, "done", None)
    closing_row(once, sha, "done")                       # m-2: the once-record closed
    say(json.dumps({"written": {k: str(v) for k, v in got.items()}, "exit": out.exit, "counts": out.counts},
                   default=str))
    return EXIT_B if out.exit else EXIT_DONE


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--declaration")
    ap.add_argument("--go-row")
    ap.add_argument("--pre-gate")
    ap.add_argument("--map", help="the re-run map's result (results/combined_resolution_map.csv)")
    ap.add_argument("--map-sha256", help="its raw sha256, as the go row names it")
    ap.add_argument("--preflight", action="store_true", help="the light refusals only, then exit")
    ap.add_argument("--mem-plan", action="store_true",
                    help=f"the lock's --mem-gb at the environment's worker count, from {MEM_COST}, then exit")
    a = ap.parse_args(argv)
    from extended import survey_parallel as SPL

    try:
        workers = SPL.workers_from_env()
    except SPL.ParallelRefused as e:
        print(json.dumps({"holds": False, "problems": [str(e)]}, sort_keys=True), flush=True)
        return EXIT_REFUSED
    if a.mem_plan:
        print(json.dumps(mem_plan(ROOT / MEM_COST, workers), sort_keys=True), flush=True)
        return EXIT_DONE
    need = [f"--{k.replace('_', '-')}" for k in ("declaration", "go_row", "pre_gate", "map", "map_sha256")
            if getattr(a, k) is None]
    if need:
        ap.error(f"the arguments {need} are required")
    resume = os.environ.get(SPL.RESUME_ENV)
    pf = preflight(Path(a.declaration), a.go_row, Path(a.pre_gate), Path(a.map), a.map_sha256,
                   resuming=resume is not None)
    if resume is not None and pf["sha"] is not None and resume != pf["sha"]:
        pf["problems"].append(f"{SPL.RESUME_ENV} names {resume[:12]!r}, not this declaration ({pf['sha'][:12]})")
        pf["holds"] = False
    print(json.dumps({k: pf[k] for k in ("holds", "problems")}, sort_keys=True), flush=True)
    if a.preflight or not pf["holds"]:
        return EXIT_DONE if pf["holds"] else EXIT_REFUSED
    return run(pf, declaration=a.declaration, go_row=a.go_row, pre_gate=Path(a.pre_gate), map_path=Path(a.map),
               map_sha256=a.map_sha256, workers=workers, resume=resume)


if __name__ == "__main__":
    sys.exit(main())

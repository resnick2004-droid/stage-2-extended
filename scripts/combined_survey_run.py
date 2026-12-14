"""Q-297b part 2b (the combined survey's draft, sections 6, 9, 11 and 14): **the combined survey's run** -- section 6's
procedure in order (`combined_survey.run_procedure`) over the engine reader (`combined_engine.EngineReader`), once,
from a clean checkout of a committed commit under `run.lock`, after the pin, the pre-gate reading and the go row.
**Heavy** (the search years' bars); never run by a test.

    python scripts/combined_survey_run.py --declaration prereg/F-NN_combined_survey.md --go-row E-NNN \\
        --pre-gate results/combined_pregate.csv --map results/combined_resolution_map.csv --map-sha256 <its raw sha256> \\
        --preflight                                                                                     # light only
    python scripts/run_clean.py --name combined-survey --new --task Q-297b --hours <section 6's row> --mem-gb 3 -- \\
        python scripts/combined_survey_run.py --declaration ... --go-row ... --pre-gate ... --map ... --map-sha256 ...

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
this declaration (`survey.check_once_record`).

**The run** (`main`): the once-record written before the first cell (`survey.record_once`, its line printed); the
runner under the deciding news rule and M3 (`combined_news`); W42-R2's scoring on the pinned calendar; the gate on its
declared keys at the spec's pair cap (`survey_parts.make_gate(pair_cap=spec.pair_cap)`, section 5); the no-harm floor
from the design's real path (O-4's form: the as-traded composite less the reflected one, not below -delta*); the
pre-gate reading read back from its rows (`combined_pregate.from_rows`, the CSV parsed round-trip exact) for section
6's recompute; every reading recorded by role (`Recorder`). **The emit** (`emit`, each with its sidecar through
`results.write_result`): `<name>_readings` (every reading: role, cell, size, composite per seed, limits, floors,
refusal, and what is beside it: the major-news report with M3's count, the D-429 count, the supply), `<name>_finalists`
(the finalists in order with their probes, carried design, flatten stress and playbook page and its sha256),
`<name>_outcome` (the exit, the counts, the log in order, the procedure's beside -- the control, the recompute, E-015
-- and each size's baseline reports); then the variants rows (`results/variants.jsonl`, every grid cell, probe,
plateau neighbour and baseline once by role, each under its role's ledger label, `combined_seeds.ledger_label` --
labels that key no draw; held-out free, `survey.heldout_problems`), last. A refusal after the once-record writes the
variants rows and a failure record (`<name>_failure`) before it re-raises (F-13's m-4 form).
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

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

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


def preflight(declaration: Path, go_row: str, pre_gate: Path, map_path: Path, map_sha256: str, *, lock: bool = True,
              decisions_text: str | None = None, results_dir: Path | None = None, once: Path | None = None,
              space: Any = None) -> dict:
    """The light refusals (the module docstring): {"holds", "problems", "sha", "base", "base_sha256"}; `space` a
    test's survey space (default `combined_base.survey_space`)."""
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
        SV.check_once_record(sha, o)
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
    """A refusal after the once-record: the variants rows, then the failure record, each attempted whatever the other
    does; a failure of either is noted on the refusal."""
    import pandas as pd

    pid = str(spec.raw["prereg_id"])
    try:
        variants_writer(variant_rows(rec, pid, sha), results_dir)
    except Exception as e:                               # noqa: BLE001 -- noted on the refusal, never swallowed
        exc.add_note(f"the variants rows could not be written: {type(e).__name__}: {e}")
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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--declaration", required=True)
    ap.add_argument("--go-row", required=True)
    ap.add_argument("--pre-gate", required=True)
    ap.add_argument("--map", required=True, help="the re-run map's result (results/combined_resolution_map.csv)")
    ap.add_argument("--map-sha256", required=True, help="its raw sha256, as the go row names it")
    ap.add_argument("--preflight", action="store_true", help="the light refusals only, then exit")
    a = ap.parse_args(argv)
    pf = preflight(Path(a.declaration), a.go_row, Path(a.pre_gate), Path(a.map), a.map_sha256)
    print(json.dumps({k: pf[k] for k in ("holds", "problems")}, sort_keys=True), flush=True)
    if a.preflight or not pf["holds"]:
        return EXIT_DONE if pf["holds"] else EXIT_REFUSED

    from datetime import datetime, timezone

    import numpy as np
    import pandas as pd

    from extended import combined_engine as CE
    from extended import combined_floor as CFL
    from extended import combined_news as CN
    from extended import combined_pregate as PG
    from extended import combined_reading as CR
    from extended import combined_seeds as CSS
    from extended import combined_space as CSP
    from extended import combined_survey as CV
    from extended import reader as RDR
    from extended import results as RES
    from extended import survey as SV
    from extended import survey_parts as SP
    from extended import survey_playbook as PBW
    from extended import survey_runner as RN
    from extended import survey_screen as SCR
    from extended import walker as W

    sha, decl = pf["sha"], Path(a.declaration)
    spec = CV.load_spec(decl.read_bytes())
    base = dict(pf["base"])                              # the red team's B-2: built in code, checked by the preflight
    ledger = ROOT / RDR.LEDGER_REL
    at_start = CR.ledger_lines(ledger)
    once_line = SV.record_once(sha, once_path(), {"prereg_id": spec.raw["prereg_id"], "declaration": decl.as_posix(),
                                                  "go_row": a.go_row, "entry": ENTRY, "name": NAME,
                                                  "run_id": os.environ.get(SV.RUN_ID_ENV),
                                                  "when": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    print(f"combined-survey-once: {once_line}", flush=True)
    rule, m3 = CN.NewsRule.load(CN.HOLD), CFL.m3_spec()       # fix round 1: Tier 1 counted
    rn = CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                           source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}},
                           news_rule=rule, m3=m3)
    Wr = SV._wave42()
    obj = SV.load_objective(Wr)
    cal = SV.load_calendar(Wr, obj.values)

    def sessions_left(st: Sequence[str]) -> list[int]:
        return [int(cal.sessions_left(d)) for d in st]

    def comp(arm: Mapping[str, Any], st: Sequence[str]) -> Any:
        return np.asarray(Wr.composite_per_seed(obj.values, sessions_left(st), arm), float).ravel()

    def no_harm(out: Any) -> bool:                       # O-4's form, on the design's real path (beside the deciding)
        rp = out.real_path.thunk() if isinstance(out.real_path, SCR.Deferred) else out.real_path
        d = float(np.mean(comp(rp[SV.AS_TRADED], out.starts) - comp(rp[SV.REFLECTED], out.starts)))
        return out.side_source == SV.TRIGGER and d >= -float(obj.delta)

    scorer = CE.Scorer(Wr, obj, sessions_left)
    reader = CE.EngineReader(rn, spec, scorer, base_design=base, gate=SP.make_gate(pair_cap=spec.pair_cap),
                             gate_keys=SP.GATE_KEYS, no_harm=no_harm)
    rec = Recorder(reader)
    pre = PG.from_rows(pd.read_csv(a.pre_gate, float_precision="round_trip").to_dict("records"))
    seed, _part = CSS.coin(CSS.COIN_ROLE)
    params = {"task": TASK, "declaration": decl.as_posix(), "declaration_sha256": sha, "go_row": a.go_row,
              "pre_gate": str(a.pre_gate), "map": str(a.map), "map_sha256": str(a.map_sha256),
              "base_design": json.loads(json.dumps(base, default=str)), "base_sha256": pf["base_sha256"],
              "news_rule": dict(rule.key), "m3_calendars": list(m3.calendars),
              "baselines": "build_rule_bundle(name, news_rule=rule) (Q-297b part 3b)", "pair_cap": spec.pair_cap,
              "coin_role": CSS.COIN_ROLE, "objective_values_sha256": obj.values_sha256, "once_record": once_line}
    out_dir = ROOT / "results"
    try:
        out = CV.run_procedure(rec, spec, go_row=a.go_row, pre_gate=pre)
        pages, carried = {}, {}
        cells = {CV.cell_id(c): c for c in spec.cells}
        for f in out.finalists:
            d = carried_design(cells[f["cell"]], base, f["carries"])
            carried[f["cell"]] = d
            pages[f["cell"]] = PBW.render(PBW.write(rn.job(reader.schedule_of(d), rn.world.base)))
        params["read_ledger_lines"] = CR.ledger_lines(ledger) - at_start          # counted last, before the write
        got = emit(out, rec, spec=spec, sha=sha, params=params, pages=pages, carried=carried,
                   writer=RES.write_result, variants_writer=SV.vendored_variants_writer, results_dir=out_dir,
                   seed=int(seed))
    except BaseException as e:
        emit_failure(e, rec, spec=spec, sha=sha, params=params, writer=RES.write_result,
                     variants_writer=SV.vendored_variants_writer, results_dir=out_dir, seed=int(seed))
        raise
    print(json.dumps({"written": {k: str(v) for k, v in got.items()}, "exit": out.exit, "counts": out.counts},
                     default=str), flush=True)
    return EXIT_B if out.exit else EXIT_DONE


if __name__ == "__main__":
    sys.exit(main())

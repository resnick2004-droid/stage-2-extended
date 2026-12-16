"""Q-298 (E-418): the combined survey's checkpoint -- ONE grid design (the first in the declared order) through the
survey's engine reader at one size, **exploratory** (deciding nothing, spending no k, never the once-record), with
its sample journeys for the Campaign Studio and a per-signal outcome table (`extended/combined_checkpoint.py`).
**Heavy** (the search years' world): the lead's, under `run.lock`, from a clean checkout:

    python scripts/combined_checkpoint.py --preflight --out <folder>      # light: the inputs, the dates, the folder
    python scripts/combined_checkpoint.py --cell "S3=1500|S2=flat|A14=off|set=1" --preflight --out <folder>
    python scripts/run_clean.py --name q298-checkpoint --task Q-298 --hours 2 --mem-gb 4 \\
        --supply <s1_range's commit>=<the main tree's results/s1_range.csv> -- \\
        python scripts/combined_checkpoint.py --out %LOCALAPPDATA%/stage2-extended-checkpoint/q298

**The design** is the grid's first cell in the declared order, or the one `--cell` names (Q-298b: a grid cell id,
`combined_survey.cell_id`; an id not in the draft's grid is refused in the preflight); its files are named by
`combined_checkpoint.export_name` of its id. After the run, `scripts/checkpoint_audit.py <folder>` audits the export.
**Reads** the draft declaration's run spec (`prereg/DRAFT_F-XX_combined_survey.md`: its grid, sizes and pair cap; the
draft is read, never pinned or recorded), the re-run map (the base design, `combined_base.declared_base`), the
search years' world through `survey_reading.load_world` under the checkpoint's coin role. **Every date is checked
before anything is read**: `--last` (default 2023-12-29) and the spec's blocks refuse any day from 2024-01-02 on.
**Writes** (1) the Studio folder `--out` (`studio_export.guard_out_dir`: never `results/`, OneDrive or a git tree --
the logs carry real opens), three journeys' trade logs and day sets, and the per-signal table `signals.csv` (one row a
signal, no price column; it sits there, not under `results/`, because it puts clock times beside each stop's ticks,
which the licence guard's timestamp rule refuses in a results file); (2) `results/combined_checkpoint_reading` (the
reading's composite per seed, each limit's point estimate, the floors, or its refusal), exploratory, with the
checkpoint's coin seed in its manifest.

**Q-306c (E-437): the stop-width dial and the signals-only mode.** `--dial {1,2}` (default 1) builds the base at the
dial setting's S1 coordinate (`combined_base.DIAL_COORDS`, E-419 (2): 1 the draft's 3/6, 2 the wide end 6/6); at
setting 1 every output is unchanged. `--signals-only` writes only the signals file (`combined_checkpoint.SIGNAL_COLUMNS`,
`signals.csv`) to `--out` with `signals_manifest.json` beside it (the commit, the cell, the dial setting, the span, the
file's sha256) -- the state solve's input build reads it (`state_solve_inputs.read_signals`) -- and nothing else: no
reading, no journey, no export, no result file (so an existing `results/combined_checkpoint_reading.csv` does not refuse
it). Still heavy (the search years' world), the lead's, under `run.lock`:

    python scripts/combined_checkpoint.py --signals-only --dial 2 --out %LOCALAPPDATA%/stage2-extended-signals/dial2
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-298"
SCRIPT = "scripts/combined_checkpoint.py"
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
MAP = ROOT / "results" / "combined_resolution_map.csv"
NAMES = ("combined_checkpoint_reading",)
SIGNALS = "signals.csv"
LABEL = "EXPLORATORY (Q-298 checkpoint): one grid design before the pin; decides nothing, cited for no verdict"


def refused(msg: str) -> str:
    return msg if msg.startswith("REFUSED") else f"REFUSED ({TASK}): {msg}"


def preflight(a: argparse.Namespace) -> dict:
    """The light refusals: the dates, the folder, the results' names (not in the signals-only mode, which writes no
    result), the seed block, the spec, the base at the dial setting, the cell."""
    from extended import checkpoint_seeds as CKS
    from extended import combined_base as CBS
    from extended import combined_checkpoint as CK
    from extended import results as XR
    from extended import studio_export as SE

    dial = CBS.check_dial(getattr(a, "dial", CBS.DIAL_DEFAULT))
    signals_only = bool(getattr(a, "signals_only", False))
    CK.check_dates([a.last], "--last")
    if str(a.last) > CK.SEARCH_LAST:
        raise CK.CheckpointRefused(f"REFUSED: --last {a.last} is after the search years' last day {CK.SEARCH_LAST}")
    SE.guard_out_dir(a.out)
    target = Path(a.results_dir) if a.results_dir else XR.RESULTS_DIR
    there = [n for n in NAMES if (target / f"{n}.csv").exists()]
    if there and not signals_only:
        raise CK.CheckpointRefused(f"REFUSED: {there} exist in {target}; a result is never overwritten")
    CKS.check_disjoint()
    from extended import combined_base as CBS
    from extended import combined_survey as CV

    spec = CV.load_spec(Path(a.declaration).read_bytes())
    CK.check_dates([d for b in spec.blocks for d in b], "the spec's blocks")
    if a.size not in CK.SIZES or a.size not in spec.sizes:
        raise CK.CheckpointRefused(f"REFUSED: --size is one of {CK.SIZES}, got {a.size!r}")
    cell = CK.pick_cell(spec, a.cell)                       # Q-298b: --cell, or the grid's first
    # Q-298 fix round 1: every export name the run can write, checked before the world loads (seconds, not minutes)
    b0, b1 = (str(x) for x in spec.blocks[0])
    days = [d for d in _calendar_days() if b0 <= d <= b1] or [b0, b1]
    names = ([SIGNALS, CK.SIGNALS_MANIFEST] if signals_only else
             CK.export_names(CK.export_name(CV.cell_id(cell)), days, spec.sizes[a.size][0]))
    CK.check_export_names(names)
    sha = json.loads(Path(str(a.map) + ".manifest.json").read_text(encoding="utf-8"))["sha256"]
    base, bad = CBS.declared_base(spec.raw["grid"]["fixed"], a.map, sha, dial=dial)
    if bad or base is None:
        raise CK.CheckpointRefused(f"REFUSED: the base design: {bad}")
    return {"spec": spec, "base": base, "map_sha256": sha, "base_sha256": CBS.base_sha256(base),
            "cell": cell, "target": target, "dial": dial, "signals_only": signals_only}


def _calendar_days() -> list[str]:
    """The search calendar's days (light: the pinned calendar file), for the export names' start dates."""
    try:
        from extended import h4_audit as HA

        import pandas as pd

        return [str(d)[:10] for d in pd.read_csv(ROOT / HA.H4_SEARCH_CALENDAR_REL)["date"]]
    except Exception:                                        # noqa: BLE001 -- the block's ends stand in
        return []


def make_runner():
    """The checkpoint's runner (the deciding news rule, M3, the checkpoint's coin role) -- the full run's and the
    signals-only mode's one construction."""
    from extended import checkpoint_seeds as CKS
    from extended import combined_checkpoint as CK
    from extended import combined_floor as CFL
    from extended import combined_news as CN
    from extended import survey_runner as RN
    from extended import walker as W

    rule, m3 = CN.NewsRule.load(CN.HOLD), CFL.m3_spec()
    return CK.CheckpointRunner(coin_role=CKS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                               source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}},
                               news_rule=rule, m3=m3)


def signals_only_run(a: argparse.Namespace, pf: dict) -> int:
    """Q-306c: the signals file alone (the module docstring): the world, the cell's schedule (the reader's own
    builder, `survey_parts.make_schedule`), `combined_checkpoint.signals_only`, written with its JSON into `--out`."""
    from extended import clean_stamp as CST
    from extended import combined_base as CBS
    from extended import combined_checkpoint as CK
    from extended import combined_space as CSP
    from extended import combined_survey as CV
    from extended import results as XR
    from extended import state_solve_inputs as SI
    from extended import studio_export as SE
    from extended import survey_parts as SP
    from extended.procmem import working_set_mb

    t0 = time.time()
    rn = make_runner()
    CK.check_dates(rn.world.dates, "the world")
    print(f"  world {len(rn.world.dates)} days, {time.time() - t0:.0f} s, peak {working_set_mb(peak=True):.0f} MB",
          flush=True)
    sched = SP.make_schedule()(CSP.design_of(pf["cell"], pf["base"]))
    table = CK.signals_only(rn, sched)
    text = CK.signals_text(table)
    man = CK.signals_manifest(text, commit=CST.head(ROOT), clean_problem=XR.clean_run_problem(),
                              cell_id=CV.cell_id(pf["cell"]), dial=pf["dial"], coord=CBS.DIAL_COORDS[pf["dial"]],
                              base_sha256=pf["base_sha256"], map_sha256=pf["map_sha256"], last=a.last, file=SIGNALS)
    folder = SE.write_export(a.out, {SIGNALS: text, CK.SIGNALS_MANIFEST: man})
    want, got = json.loads(man)["sha256"], SI.sha256_file(folder / SIGNALS)
    if got != want:
        print(refused(f"{SIGNALS} hashes {got} on disk, its manifest names {want}"), flush=True)
        return 2
    print(json.dumps({"written": [SIGNALS, CK.SIGNALS_MANIFEST], "folder": str(folder), "signals": len(table),
                      "dial": pf["dial"], "sha256": got, "seconds": round(time.time() - t0),
                      "peak_mb": round(working_set_mb(peak=True))}), flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    from extended import combined_base as CBS

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--declaration", default=str(DRAFT))
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--size", default="screen")
    ap.add_argument("--cell", default=None, help="a grid cell id of the draft (default: the grid's first cell)")
    ap.add_argument("--last", default="2023-12-29")
    ap.add_argument("--out", required=True, help="the Studio folder (outside every git tree and OneDrive)")
    ap.add_argument("--results-dir", default=None)
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--dial", type=int, choices=sorted(CBS.DIAL_COORDS), default=CBS.DIAL_DEFAULT,
                    help="the stop-width dial's setting (E-419 (2); default 1, the draft's 3/6)")
    ap.add_argument("--signals-only", action="store_true",
                    help="write only the signals file and its JSON to --out (Q-306c): no reading, journey or result")
    a = ap.parse_args(argv)
    try:
        pf = preflight(a)
    except Exception as e:                                   # noqa: BLE001 -- a refusal: nothing read, nothing written
        print(refused(f"{type(e).__name__}: {e}"), flush=True)
        return 2
    from extended import combined_checkpoint as CK
    from extended import combined_space as CSP
    from extended import combined_survey as CV

    cell, spec = pf["cell"], pf["spec"]
    shown = {"preflight": "holds", "cell": CV.cell_id(cell), "size": a.size, "base_sha256": pf["base_sha256"]}
    if a.dial != CBS.DIAL_DEFAULT or a.signals_only:          # Q-306c: setting 1's full run prints as before
        shown.update({"dial": a.dial, "signals_only": bool(a.signals_only)})
    print(json.dumps(shown), flush=True)
    if a.preflight:
        return 0
    if a.signals_only:
        return signals_only_run(a, pf)
    from extended import results as XR

    if XR.protected(pf["target"]):
        why = XR.clean_run_problem()
        if why:
            print(refused(f"{pf['target']} is written only from a clean checkout -- {why}"), flush=True)
            return 2
    import numpy as np
    import pandas as pd

    from extended import checkpoint_seeds as CKS
    from extended import combined_engine as CE
    from extended import studio_export as SE
    from extended import survey as SV
    from extended import survey_parts as SP
    from extended import survey_reading as RD
    from extended.procmem import working_set_mb

    t0 = time.time()
    rn = make_runner()
    CK.check_dates(rn.world.dates, "the world")
    print(f"  world {len(rn.world.dates)} days, {time.time() - t0:.0f} s, peak {working_set_mb(peak=True):.0f} MB",
          flush=True)
    Wr = SV._wave42()
    obj = SV.load_objective(Wr)
    cal = SV.load_calendar(Wr, obj.values)
    scorer = CE.Scorer(Wr, obj, lambda st: [int(cal.sessions_left(d)) for d in st])
    reader = CE.EngineReader(rn, spec, scorer, base_design=pf["base"], gate=SP.make_gate(pair_cap=spec.pair_cap),
                             gate_keys=SP.GATE_KEYS)
    rid = CV.cell_id(cell)
    reading = reader.cell(cell, a.size)
    print(f"  reading {rid}: {time.time() - t0:.0f} s, peak {working_set_mb(peak=True):.0f} MB", flush=True)
    sched = reader.schedule_of(CSP.design_of(cell, pf["base"]))
    table = CK.signal_table(rn, sched)
    prot = CE.size_protocol(spec, a.size)
    starts = RD.starts_of(rn.world.dates, prot)
    keys = [(int(s.index), int(c)) for s in starts for c in prot.seeds]
    name = CK.export_name(rid)                                # file-safe; the real cell id in README and manifest
    files, journeys = CK.journey_files(rn, sched, CK.draw(keys, name), starts, name)
    full = CK.taken_columns(table, journeys)
    which = "the grid's first cell" if a.cell is None else "the grid cell named by --cell"
    files["README.txt"] = (f"{LABEL}\nDesign {rid} ({which}; its files are named {name}), size {a.size}; three journeys drawn by the "
                           f"checkpoint's draw salt from the starts with at least {CK.FULL_YEAR_SESSIONS} sessions left "
                           f"(a full year, Q-305). Upload each trade log with its day set to the Campaign Studio. "
                           f"Each trade log carries every trade's uncut outcome and exit at each w of "
                           f"{list(CK.W_GRID)} (r_net_, mae_r_, t_out_, exit_kind_ columns); each journey's "
                           f"*{CK.STAND_ASIDES_SUFFIX} lists the signals its accounts stood aside from, with the "
                           f"reason (never a trade). "
                           f"{SIGNALS}: one row a signal of the design, walked at w {list(CK.W_GRID)}.\n")
    if a.dial != CBS.DIAL_DEFAULT:                            # Q-306c: setting 1's README as before
        files["README.txt"] += (f"Stop-width dial setting {a.dial} (E-419 (2)): each session's S1 at the unit "
                                f"coordinate {CBS.DIAL_COORDS[a.dial]:g} of its feasible span.\n")
    prep = RD.prepared(rn, sched)
    regime = prep.args.get(CK.REGIME_KEY) is not None
    conventions = prep.args.get(CK.Q304_KEY) is not None
    if regime:                                                # Q-305b (E-430): the export under the regime scale
        files["README.txt"] += ("Under Q-304's regime scale (#13) each trade's dollars a tick a contract are a micro's "
                                "times its session's scale (h4_regime_scale, h4_contract_tick_value; each day set's "
                                "regime_scale column): 'contracts' are the engine's reference contracts and every "
                                "dollar is the engine's as booked; the Studio sizes from dollars_risked / contracts.\n")
    files[SIGNALS] = full.to_csv(index=False, lineterminator="\n")
    files[CK.EXPORT_MANIFEST] = CK.export_manifest(rid, name, a.size, files, journeys, regime=regime,
                                                   conventions=conventions)
    folder = SE.write_export(a.out, files)
    rows = [{"section": "reading", "measure": "refused", "key": "", "value": float(bool(reading.refused))}]
    comp = np.asarray(getattr(reading, "composite", np.zeros(0)), float).ravel()
    rows += [{"section": "composite", "measure": "per_seed", "key": str(k), "value": float(v)}
             for k, v in enumerate(comp)]
    for nm, (v, bound, direction) in dict(getattr(reading, "limits", {}) or {}).items():
        rows += [{"section": "limit", "measure": nm, "key": "estimate", "value": float(v)},
                 {"section": "limit", "measure": nm, "key": f"bound_{direction}", "value": float(bound)}]
    rows += [{"section": "floor", "measure": str(k), "key": "", "value": float(bool(v))}
             for k, v in dict(getattr(reading, "floors", {}) or {}).items()]
    seed = int(CKS.issue(CKS.COIN_ROLE))
    params = {"task": TASK, "label": LABEL, "declaration": Path(a.declaration).as_posix(), "cell": rid, "export_name": name,
              "cell_chosen": "first" if a.cell is None else "--cell",
              "size": a.size, "map_sha256": pf["map_sha256"], "base_sha256": pf["base_sha256"],
              "coin_role": CKS.COIN_ROLE, "draw_role": CKS.DRAW_ROLE, "w_grid": list(CK.W_GRID),
              "full_year_sessions": CK.FULL_YEAR_SESSIONS, "per_r_grid": list(CK.W_GRID),
              "stand_asides": [int(len(j["stand_asides"])) for j in journeys],
              "regime_scale": {"on": regime, "column": "h4_regime_scale" if conventions else None,
                               "journeys_trade_scale_min_max": [j.get("regime_scale") for j in journeys]},
              "q304_conventions": conventions, "export_manifest": CK.EXPORT_MANIFEST,
              "refused": reading.refused, "starts": len(starts), "seeds": list(prot.seeds),
              "journeys": [{k: j[k] for k in ("start", "start_date", "seed_index")} for j in journeys],
              "studio_folder": str(folder)}
    if a.dial != CBS.DIAL_DEFAULT:                            # Q-306c: setting 1's manifest as before
        params["dial_setting"] = {"setting": a.dial, "coordinate": CBS.DIAL_COORDS[a.dial]}
    params["signals"] = {"file": SIGNALS, "rows": len(full), "sha256": __import__("hashlib").sha256(
        (folder / SIGNALS).read_bytes()).hexdigest()}
    XR.write_result(pd.DataFrame(rows, columns=["section", "measure", "key", "value"]), NAMES[0], script=SCRIPT,
                    seed=seed, parameters=params, results_dir=pf["target"], exploratory=True,
                    description="Q-298 checkpoint (exploratory): the grid's first design's reading at one size")
    print(json.dumps({"written": list(NAMES), "studio": str(folder), "signals": len(full),
                      "seconds": round(time.time() - t0), "peak_mb": round(working_set_mb(peak=True))}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

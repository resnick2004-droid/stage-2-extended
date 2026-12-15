"""Q-300 items 1, 2 and 4 (E-418): the stop-width dial's fill-in measurements from committed result files alone --
**light** (no bar, no atlas, no outcome, no seed), exploratory, deciding nothing but the dial's settings (Q-301). Run
from a clean checkout so its results carry a clean manifest (`extended/q300_fill.py`, `extended/combined_cost.py`):

    python scripts/q300_fill.py --preflight                  # the inputs verified, nothing written
    python scripts/run_clean.py --name q300-fill --task Q-300 --hours 0.1 --mem-gb 0.5 -- python scripts/q300_fill.py

**Reads** the re-run map `results/combined_resolution_map.csv` and its stop reference
`results/combined_stop_reference.csv` (E-417, each at the raw sha256 its own manifest records, verified by the loaders
`combined_base.load_region` and `resolution_range.StopReference.load`), `vendor/stage2/results/stop_band.csv` and the
registered configuration (the sizing, the state table), r10's and Q-297a's cost files. **Writes**, each through
`results.write_result` with `exploratory` set: `q300_stand_asides` (item 1), `q300_realised_risk` (item 2),
`q300_cost` (item 4: G = 48, 96 and 144 at r10's rates, the filled rates and the filled rates on one lane). Prints the
row counts only -- no measure.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-300"
SCRIPT = "scripts/q300_fill.py"
NAMES = ("q300_stand_asides", "q300_realised_risk", "q300_cost")
MAP = ROOT / "results" / "combined_resolution_map.csv"
STOPS = ROOT / "results" / "combined_stop_reference.csv"
GS = (48, 96, 144)


def _manifest_sha(p: Path) -> str:
    return str(json.loads(Path(str(p) + ".manifest.json").read_text(encoding="utf-8"))["sha256"])


def inputs(map_path: Path, map_sha: str, stops_path: Path, stops_sha: str) -> dict:
    """The verified inputs (refusing): the region, the stop reference, the survey's limits, the registered sizing."""
    from extended import combined_base as CBS
    from extended import q300_fill as QF
    from extended import resolution_range as RES

    region = CBS.load_region(map_path, map_sha)
    ref = RES.StopReference.load(stops_path, sha256=stops_sha)
    m1 = json.loads(Path(str(map_path) + ".manifest.json").read_text(encoding="utf-8"))
    m2 = json.loads(Path(str(stops_path) + ".manifest.json").read_text(encoding="utf-8"))
    if (m1.get("git_commit"), (m1.get("provenance") or {}).get("clean_run")) != \
            (m2.get("git_commit"), (m2.get("provenance") or {}).get("clean_run")):
        raise QF.FillRefused("REFUSED: the map and the stop reference are not one clean run's")
    return {"region": region, "ref": ref, "caps": QF.one_band_caps(), "sizing": QF.registered()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--map-sha256", default=None, help="default: its manifest's")
    ap.add_argument("--stops", default=str(STOPS))
    ap.add_argument("--stops-sha256", default=None, help="default: its manifest's")
    ap.add_argument("--results-dir", default=None, help="default: results/ (only from a clean checkout)")
    ap.add_argument("--preflight", action="store_true")
    a = ap.parse_args(argv)
    import pandas as pd

    from extended import combined_cost as CC
    from extended import q300_fill as QF
    from extended import results as XR

    mp, sp = Path(a.map), Path(a.stops)
    try:
        got = inputs(mp, a.map_sha256 or _manifest_sha(mp), sp, a.stops_sha256 or _manifest_sha(sp))
    except Exception as e:                                       # noqa: BLE001 -- a refused input: nothing written
        print(f"REFUSED ({TASK}): {type(e).__name__}: {e}", flush=True)
        return 2
    target = Path(a.results_dir) if a.results_dir else XR.RESULTS_DIR
    there = [n for n in NAMES if (target / f"{n}.csv").exists()]
    if there:
        print(f"REFUSED ({TASK}): {there} exist in {target}; a result is never overwritten", flush=True)
        return 2
    if XR.protected(target):
        why = XR.clean_run_problem()
        if why and not a.preflight:
            print(f"REFUSED ({TASK}): {target} is written only from a clean checkout -- {why}", flush=True)
            return 2
    if a.preflight:
        print(json.dumps({"preflight": "holds", "sessions": list(QF.SESSIONS), "coordinates": len(QF.COORDS)}),
              flush=True)
        return 0
    region, ref, caps, sz = got["region"], got["ref"], got["caps"], got["sizing"]
    common = {"task": TASK, "map": mp.as_posix(), "map_sha256": a.map_sha256 or _manifest_sha(mp),
              "stops": sp.as_posix(), "stops_sha256": a.stops_sha256 or _manifest_sha(sp),
              "caps": {k: caps[k] for k in ("floor_ticks", "cap_ticks", "band_lo_ticks", "band_hi_ticks")},
              "band_source": caps["band_source"], "band_sha256": caps["band_sha256"],
              "coordinates": [QF.coord_label(c) for c in QF.COORDS], "declared_coordinate": QF.coord_label(QF.DECLARED),
              "days": len(ref.days), "span": [ref.days[0], ref.days[-1]]}
    r1 = pd.DataFrame(QF.stand_asides(ref, region, caps),
                      columns=["section", "session", "coordinate", "k", "w_ref", "measure", "unit", "value"])
    r2 = pd.DataFrame(QF.realised(ref, region, caps, sz),
                      columns=["section", "session", "coordinate", "k", "phase", "level", "measure", "unit", "value"])
    r3 = pd.DataFrame(CC.rows_for(GS), columns=["section", "G", "rates", "quantity", "unit", "value"])
    sizing = {"rule": json.loads(json.dumps(sz.rule.as_dict(), default=str)), "tick_value": sz.tick_value,
              "combine_room": sz.combine_room, "s3_levels": list(sz.s3_levels), "s4_opening": sz.opening,
              "s4_opening_rr": sz.opening_rr, "s4_after": sz.after, "p16_stop_ticks": sz.p16_stop,
              "p16_opening": sz.p16_opening}
    out = []
    for df, name, desc, extra in (
            (r1, NAMES[0], "Q-300 item 1 (exploratory, deciding nothing but the dial's settings): per session and "
                           "coordinate of S1's feasible span, the search-year days stood aside by reason under the "
                           "survey's one stop band, and the stops' quantiles; from the map and its stop reference only",
             {}),
            (r2, NAMES[1], "Q-300 item 2 (exploratory): realised dollars at risk per session, phase and coordinate "
                           "under the registered sizing, day-weighted over the days with a stop; P-16's registered "
                           "funded opening beside", {"sizing": sizing}),
            (r3, NAMES[2], "Q-300 item 4 (exploratory): the draft's section 6 cost formulas at G = 48, 96, 144",
             {"G": list(GS), "cost_file": "results/f13_pilot_cost_r10.csv",
              "fill_file": "results/q297_pilot_cost_r2.csv"})):
        p, _ = XR.write_result(df, name, script=SCRIPT, seed=None, require_seed=False, exploratory=True,
                               parameters={**common, **extra}, results_dir=target, description=desc)
        out.append({"written": p.name, "rows": len(df)})
    print(json.dumps(out), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Q-300 item 3 (E-418): the supply probe at the combined survey's conditions on the search years
(`extended/supply_probe_survey.py` holds what is the survey's and what is not). Exploratory, deciding nothing but the
stop-width dial's settings; no seed (nothing is drawn: every side is the trigger's own). **Heavy** (the search years'
bars): the lead's, once, under `run.lock`, from a clean checkout:

    python scripts/supply_probe_survey.py --preflight        # the inputs verified, the configurations printed; no bar
    python scripts/run_clean.py --name q300-supply-probe --task Q-300 --hours 1 --mem-gb 2 \\
        --supply <s1_range's commit>=<the main tree's results/s1_range.csv> -- python scripts/supply_probe_survey.py

**Reads**, through `extended.reader` only, inside the search years (a choice-block read under the purpose
`q300_supply_probe_search_years`, never ledgered): the bars 2020-01-02 to 2023-12-29 (`ts`, `day`, OHLC) and A1's
`days` table (`date`, `day_kind`: the trailing range's walked kinds). Beside them: the re-run map and its stop reference
(`results/combined_resolution_map.csv`, `results/combined_stop_reference.csv`, each at its manifest's raw sha256,
verified by their loaders; the stop reference holds the route's trailing range, checked equal to the one recomputed
from the bars on every day), the survey's space and declared base (`combined_base`: needs `results/s1_range.csv`,
supplied), the void calendar, the survey's news rule (`combined_news.NewsRule.load(HOLD)`) and M3's release minutes
(`combined_news.M3Spec.load`). **The span is checked before anything is read.**

**Writes** `results/q300_supply_probe.csv` (long format: section, coordinate, bracket, news_rule, period, measure, unit,
value; the `k` section the k each session reads at each coordinate) with its manifest, exploratory, no seed. Prints
the row count, the timing and the peak working set -- no measure.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import pandas as pd  # noqa: E402

from extended import supply_probe as SP  # noqa: E402
from extended import supply_probe_survey as SPS  # noqa: E402

TASK, RESULT, SCRIPT = SPS.TASK, SPS.RESULT, SPS.SCRIPT
PURPOSE = "q300_supply_probe_search_years"
BAR_COLUMNS = ["ts", "day", "contract", "open", "high", "low", "close", "volume"]
DAYS_FAMILY, DAYS_TABLE = "A1", "days"
MAP = ROOT / "results" / "combined_resolution_map.csv"
STOPS = ROOT / "results" / "combined_stop_reference.csv"
RUN_COMMAND = (f"python scripts/run_clean.py --name q300-supply-probe --task {TASK} --hours 1 --mem-gb 2 --supply "
               f"<s1_range's commit>=<results/s1_range.csv> -- python {SCRIPT}")


def refused(msg: str) -> str:
    return msg if msg.startswith("REFUSED") else f"REFUSED ({TASK}): {msg}"


def _manifest_sha(p: Path) -> str:
    return str(json.loads(Path(str(p) + ".manifest.json").read_text(encoding="utf-8"))["sha256"])


def inputs(map_path: Path, map_sha: str, stops_path: Path, stops_sha: str) -> dict:
    """The verified light inputs (refusing): the region, the stop reference, the survey's space and base, the k
    table, the limits."""
    from extended import combined_base as CBS
    from extended import q300_fill as QF
    from extended import resolution_range as RES

    region = CBS.load_region(map_path, map_sha)
    ref = RES.StopReference.load(stops_path, sha256=stops_sha)
    space = CBS.survey_space()
    base, problems = CBS.declared_base(CBS.DECLARED_FIXED, map_path, map_sha, space=space)
    if problems or base is None:
        raise SPS.SurveyProbeRefused(f"REFUSED: the declared base: {problems}")
    design = CBS._probe_base(base, space)                     # the control cell's S2, S3, S4: the windows read no cell
    return {"region": region, "ref": ref, "space": space, "base": base, "design": design,
            "base_sha256": CBS.base_sha256(base), "ks": SPS.k_table(region), "caps": QF.one_band_caps()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--start", default=SP.SEARCH_START.isoformat())
    ap.add_argument("--end", default=SP.SEARCH_END.isoformat())
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--stops", default=str(STOPS))
    ap.add_argument("--results-dir", default=None, help="default: results/ (only from a clean checkout)")
    ap.add_argument("--preflight", action="store_true", help="verify the inputs and print the plan; no bar read")
    a = ap.parse_args(argv)
    try:
        start, end = SP.check_span(a.start, a.end)                   # before anything is read
    except (SP.SupplyRefused, ValueError) as exc:
        print(refused(str(exc)), flush=True)
        return 2
    from extended import results as XR

    target = Path(a.results_dir) if a.results_dir else XR.RESULTS_DIR
    out_csv = target / f"{RESULT}.csv"
    if out_csv.exists() or XR.manifest_path_for(out_csv).exists():
        print(refused(f"{out_csv} exists; a result file is never overwritten"), flush=True)
        return 2
    if XR.protected(target) and not a.preflight:
        why = XR.clean_run_problem()
        if why:
            print(refused(f"{target} is written only from a clean checkout -- {why}. {RUN_COMMAND}"), flush=True)
            return 2
    mp, sp = Path(a.map), Path(a.stops)
    try:
        got = inputs(mp, _manifest_sha(mp), sp, _manifest_sha(sp))
    except Exception as exc:                                          # noqa: BLE001 -- a refused input: nothing read
        print(refused(f"{type(exc).__name__}: {exc}"), flush=True)
        return 4
    cfgs = SPS.configs(got["ks"])
    if a.preflight:
        print(json.dumps({"preflight": "holds", "configurations": len(cfgs), "coordinates": list(got["ks"]),
                          "w": list(SPS.W_SURVEY), "held_off": sorted({s for by in got["ks"].values()
                                                                       for s, k in by.items() if k is None}),
                          "base_sha256": got["base_sha256"]}), flush=True)
        return 0

    from extended import combined_news as CN
    from extended import day_calendar as DC
    from extended import reader
    from extended import survey_route as SR
    from extended import triggers as T
    from extended.procmem import working_set_mb

    t0 = time.time()
    cal = DC.load_sources()
    rule = CN.NewsRule.load(CN.HOLD)
    m3 = CN.M3Spec.load()
    bars = reader.read_bars(start, end, purpose=PURPOSE, columns=BAR_COLUMNS,
                            what=f"{TASK}: the search years' bars for the supply probe at the survey's conditions")
    SP.check_days(bars["day"].astype(str).unique())
    hist = T.History.from_bars(bars)
    del bars
    SP.check_days(hist.days)
    days = reader.read_walks(DAYS_FAMILY, DAYS_TABLE, start, end, purpose=PURPOSE, columns=["date", "day_kind"],
                             what=f"{TASK}: A1's day kinds for the trailing range")
    kinds = dict(zip(days["date"].astype(str), days["day_kind"].astype(str)))
    missing = [d for d in hist.days if d not in kinds]
    if missing:
        print(refused(f"{len(missing)} days of the bars have no A1 day kind (first {missing[0]})"), flush=True)
        return 4
    print(f"  read {len(hist)} days in {time.time() - t0:.0f} s; peak working set {working_set_mb(peak=True):.0f} MB",
          flush=True)
    try:
        trail = SR.trailing(hist, day_kinds=kinds, cal=cal)
        n_checked = SPS.check_trail(trail, got["ref"], list(hist.days))
    except Exception as exc:                                          # noqa: BLE001
        print(refused(f"{type(exc).__name__}: {exc}"), flush=True)
        return 4
    news = rule.for_days(hist.days)

    def contexts_of(i: int, trig) -> T.DayContext:
        return SR._context(trig, cal, hist, i, news)

    def day_context_of(i: int) -> T.DayContext:
        return SR._context(None, cal, hist, i, news)

    def progress(i: int, d: str) -> None:
        if i % 100 == 0:
            print(f"  day {i}/{len(hist)} {d}: {time.time() - t0:.0f} s, peak {working_set_mb(peak=True):.0f} MB",
                  flush=True)

    rows, checks = SPS.probe(hist, windows_of=SPS.windows_fn(got["space"], got["design"], hist.days),
                             contexts_of=contexts_of, day_context_of=day_context_of, trail=trail, ks=got["ks"],
                             caps=got["caps"], m3=m3, progress=progress)
    frame = pd.DataFrame(SPS.k_rows(got["ks"]) + rows, columns=list(SPS.COLUMNS))
    caps = got["caps"]
    params = {
        "task": TASK, "span": [start.isoformat(), end.isoformat()], "accounts": SP.ACCOUNTS,
        "gap_minutes": SP.GAP_MINUTES, "map": mp.as_posix(), "map_sha256": _manifest_sha(mp), "stops": sp.as_posix(),
        "stops_sha256": _manifest_sha(sp), "base_sha256": got["base_sha256"], "declared": SPS.declared(),
        "side_rule": SPS.SIDE_RULE, "w": list(SPS.W_SURVEY), "coordinates": list(got["ks"]), "k": got["ks"],
        "caps": {k: caps[k] for k in ("floor_ticks", "cap_ticks", "band_lo_ticks", "band_hi_ticks")},
        "band_source": caps.get("band_source"), "news_rule": {"mode": CN.HOLD, "key": rule.key},
        "m3_calendars": list(m3.calendars), "routing": "longest_waiting", "walk": "triggers.JOURNEY",
        "executor": "triggers.execute (the hold rule read from the context)", "idle_rule": "supply_probe.idle_split",
        "trail_days_checked": n_checked, **checks,
    }
    paths = XR.write_result(frame, RESULT, script=SCRIPT, seed=None, require_seed=False, parameters=params,
                            results_dir=target, exploratory=True, variant_count=len(cfgs),
                            description=("Q-300 item 3 (exploratory, deciding nothing but the stop-width dial's "
                                         "settings; no seed): the supply probe at the combined survey's conditions -- "
                                         "S1 at each coordinate of its span, the one band, w 1/1.5/2/3, the survey's "
                                         "news rule (hold), all five sessions, P-14 -- search years only"))
    print(f"  rows {len(frame)}; wrote {paths[0].name}; total {time.time() - t0:.0f} s, peak working set "
          f"{working_set_mb(peak=True):.0f} MB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

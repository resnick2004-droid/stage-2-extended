"""Q-257: the H4-B baselines' sample journeys written for the operator's Campaign Studio (`extended/studio_export.py`
holds the rules; this is the run). Exploratory: a report to look at, decides nothing, cited nowhere (E-289's hold).

    python scripts/studio_export.py --baseline p14 --trades <h4_trades csv> [...] --readings <h4_readings csv> [...]
                                    [--out <folder>] [--preflight]

* `--trades`: H4-B's trades files of the baseline (a merged `h4_trades_<b>.csv`, or its part files -- never both),
  each read only with its sidecar manifest, its bytes the manifest's sha256; every file's `schedules_sha256` one.
* `--readings`: H4-B's readings files for the plain-words summary (a merged file is the full journey set; a part file
  is labelled a part); optional.
* `--out`: default `%LOCALAPPDATA%/stage2-extended-studio-export/<baseline>`; refused under `results/`, on OneDrive,
  inside a git work tree, or when it exists and is not empty.
* `--preflight`: everything that needs no bars, then stops -- the manifests and hashes, the deciding arm's units, the
  declared draw, the drawn journeys' rows (the deciding arm, a known law, the calendar's dates, the journey's window,
  whole micro-equivalents), the readings' manifests. Reads the trades files streamed, the pinned search calendar and
  Stage 2's instrument specs; writes nothing.

Without `--preflight` the run is HEAVY (the lead's, under `run.lock`): it rebuilds the baseline's bundle with H4-B's own
builder (`scripts/h4_rebaseline.py::build_bundle`, the search years' bars through `search_cut`), checks the rebuilt
schedule's hash against the one every trades file's manifest records, reads the journeys' days' opens through the
search cut, builds each log, reconciles it with its H4-B rows (re-read from the written text, exactly), validates it
with Stage 2's validator (strict) and session blocks on its day set, and only then writes the folder. The logs carry
licensed NQ prices: they go only to that folder; nothing prints a price.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from extended import search_calendar as SCAL  # noqa: E402
from extended import studio_export as SE  # noqa: E402

TASK = "Q-257"
BASELINES = ("naive_coin", "p14", "p15", "p16")
#: H4-B's journey length: min(YEAR, sessions left) sessions from the start (`extended/journey_measures.py` YEAR)
YEAR = 252
INSTRUMENTS = ROOT / "vendor" / "stage2" / "config" / "instruments.yaml"


def default_out(baseline: str) -> Path:
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "stage2-extended-studio-export" / baseline


def _say(msg: str) -> None:
    print(f"[{TASK}] {msg}", flush=True)


def micro_spec() -> tuple[float, float]:
    """MNQ's (tick size, tick value) from Stage 2's instrument specs, read as text (the pre-flight imports no engine)."""
    import yaml

    spec = yaml.safe_load(INSTRUMENTS.read_text(encoding="utf-8"))
    m = spec.get("instruments", spec)[SE.SYMBOL]
    return float(m["tick_size"]), float(m["tick_value"])


def _commit() -> dict[str, Any]:
    def git(*a: str) -> str:
        return subprocess.run(["git", *a], cwd=str(ROOT), capture_output=True, text=True, timeout=60).stdout.strip()

    return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain", "--untracked-files=no"))}


def _manifests(paths: Sequence[str], baseline: str, what: str) -> list[dict[str, Any]]:
    out = []
    for p in paths:
        man = SE.verify_result_file(p)
        b = (man.get("parameters") or {}).get("baseline")
        if b != baseline:
            raise SE.ExportRefused(f"REFUSED: {Path(p).name} is H4-B's {what} file for {b!r}, not {baseline!r}")
        out.append({"path": str(Path(p).resolve()), "manifest": man})
    return out


def plan(args: argparse.Namespace) -> dict[str, Any]:
    """Everything that needs no bars (the pre-flight)."""
    baseline = args.baseline
    out = SE.guard_out_dir(Path(args.out) if args.out else default_out(baseline))
    trades = _manifests(args.trades, baseline, "trades")
    sched = {(t["manifest"].get("parameters") or {}).get("schedules_sha256") for t in trades}
    if len(sched) != 1 or None in sched:
        raise SE.ExportRefused(f"REFUSED: the trades files record schedules {sorted(map(str, sched))}, not one")
    readings = _manifests(args.readings or [], baseline, "readings")
    cal = SCAL.load_search_calendar(ROOT / "results" / SCAL.RESULT_NAME)
    dates = list(cal.dates)
    tick, micro = micro_spec()
    keys, start_dates = SE.scan_keys(args.trades, baseline=baseline)
    picks = SE.draw_journeys(keys, baseline=baseline)
    rows = SE.gather_rows(args.trades, picks, baseline=baseline)
    for k in picks:
        SE.check_rows_light(rows[k], dates, horizon=YEAR, micro_tick_value=micro)
    _say(f"{baseline}: {len(trades)} trades file(s), {len(keys)} deciding-arm units present; drawn (seed "
         f"{SE.DRAW_SEED}): " + ", ".join(f"start {s} ({start_dates[s]}) seed {c}: {len(rows[(s, c)])} trades"
                                         for s, c in picks))
    _say(f"output folder {out}")
    return {"baseline": baseline, "out": out, "trades": trades, "readings": readings, "schedule": sched.pop(),
            "calendar": cal, "dates": dates, "tick": tick, "micro": micro, "keys": keys, "start_dates": start_dates,
            "picks": picks, "rows": rows}


def run(P: dict[str, Any]) -> Path:
    """The heavy part: the bundle, the opens, the logs, every check, then the folder."""
    from scripts import h4_rebaseline as H4R

    from extended import VENDOR_STAGE2
    from extended import procmem as PM
    from extended import search_cut as SC

    baseline, dates = P["baseline"], P["dates"]
    t0 = time.time()
    bundle = H4R.build_bundle(baseline)
    _say(f"bundle built in {time.time() - t0:.0f} s")
    if bundle.trades_sha256 != P["schedule"]:
        raise SE.ExportRefused(f"REFUSED: the rebuilt schedule {bundle.trades_sha256} is not H4-B's {P['schedule']}")
    for t in P["trades"]:
        prm = t["manifest"].get("parameters") or {}
        kept = prm.get("kept_schedule_sha256") or (prm.get("bundle_meta") or {}).get("kept_trades_sha256")
        if kept and kept != bundle.meta.get("kept_trades_sha256"):
            raise SE.ExportRefused(f"REFUSED: the rebuilt kept schedule is not {Path(t['path']).name}'s")
    if list(bundle.dates) != dates:
        raise SE.ExportRefused("REFUSED: the bundle's sessions are not the pinned search calendar's")
    from propedge.execution.instruments import load_instruments
    from propedge.outcomes.distribution import day_blocks
    from propedge.outcomes.tradelog import validate_tradelog

    inst = load_instruments()[SE.SYMBOL]
    if not inst.verified or (float(inst.tick_size), float(inst.tick_value)) != (P["tick"], P["micro"]):
        raise SE.ExportRefused("REFUSED: Stage 2's MNQ spec is unverified or differs from its file")
    if {float(f.tick_value) for f in bundle.facts.values()} != {P["micro"]}:
        raise SE.ExportRefused("REFUSED: the bundle sizes in another unit than a micro's tick value")
    sources = SE.sources_from_bundle(bundle.trades, bundle.facts, bundle.dates)

    days = sorted({str(d) for k in P["picks"] for d in P["rows"][k]["trade_date"]})
    SC.check_dates(days)
    SC.authorise(purpose="h4_search_years", declaration="E-287", bars=True, root=VENDOR_STAGE2,
                 what=f"{TASK} studio export: the {baseline} sample journeys' fill-bar opens ({len(days)} sessions)")
    with SC.cut(last=SC.LAST_DAY, root=VENDOR_STAGE2) as cut_log:
        import atlas_a3 as A

        arr = A.bar_arrays({"market": SE.MARKET}, days)
        opens = {d: arr(d)[0] for d in days}
    probs = cut_log.problems()
    if probs:
        raise SE.ExportRefused(f"REFUSED (search_cut): {probs}")

    def open_at(day: str, bar: int) -> float:
        o = opens[str(day)]
        return float(o[int(bar)]) if 0 <= int(bar) < len(o) else float("nan")

    files: dict[str, str] = {}
    journeys = []
    for s, c in P["picks"]:
        rows = P["rows"][(s, c)]
        name = SE.log_name(baseline, P["start_dates"][s], c)
        log = SE.build_log(rows, sources, open_at, tick_size=P["tick"], micro_tick_value=P["micro"])
        text = SE.to_csv_text(log)
        back = SE.read_log_text(text)
        n = SE.reconcile(back, rows, sources, open_at, tick_size=P["tick"], micro_tick_value=P["micro"])
        jdays = SE.journey_days(dates, s, YEAR)
        rep = validate_tradelog(back, strict=True)
        if rep.warnings:
            raise SE.ExportRefused(f"REFUSED: Stage 2's validator warns on {name}: {rep.warnings}")
        day_blocks(back, sessions=jdays)
        files[f"{name}.csv"] = text
        files[f"{name}_days.csv"] = SE.day_set_text(jdays)
        journeys.append({"name": name, "start": s, "start_date": P["start_dates"][s], "seed_index": c, "trades": n,
                         "accounts": int(log["h4_acct"].nunique()), "sessions": len(jdays)})
        _say(f"{name}: {n} trades reconciled with H4-B's rows; Stage 2's validator and session blocks hold")
    files[f"search_days_{SE.SEARCH_FIRST}_to_{SE.SEARCH_LAST}.csv"] = SE.day_set_text(dates)
    files[f"settings_{baseline}.txt"] = SE.settings_note(baseline, bundle.args, journeys)
    items = []
    for r in P["readings"]:
        df = pd.read_csv(r["path"])
        if set(df["baseline"].astype(str)) != {baseline}:
            raise SE.ExportRefused(f"REFUSED: {Path(r['path']).name} holds other baselines' readings")
        items.append((Path(r["path"]).name, df, r["manifest"]))
    files[f"summary_{baseline}.txt"] = (SE.readings_summary(baseline, items) if items else
                                        f"{baseline}: no readings file was given to this export.\n")
    files["export_manifest.json"] = json.dumps({
        "task": TASK, "baseline": baseline, "exploratory": True,
        "note": "licensed NQ prices (each trade's fill-bar open and the levels from it): never commit, never copy into "
                "a repository, results/, a document or OneDrive",
        "written": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code": _commit(),
        "draw": {"seed": SE.DRAW_SEED, "n": SE.N_JOURNEYS, "arm": SE.ARM,
                 "rule": "units of the deciding arm present in the trades files, ranked by sha256 of "
                         "'seed|baseline|start|seed index' (hex, ascending), the first n",
                 "units_present": len(P["keys"]), "drawn": [list(k) for k in P["picks"]]},
        "inputs": {"trades": [{"path": t["path"], "sha256": t["manifest"].get("sha256"),
                               "git_commit": t["manifest"].get("git_commit"), "rows": t["manifest"].get("rows")}
                              for t in P["trades"]],
                   "readings": [{"path": r["path"], "sha256": r["manifest"].get("sha256"),
                                 "git_commit": r["manifest"].get("git_commit")} for r in P["readings"]],
                   "search_calendar_sha256": P["calendar"].file_sha256,
                   "schedules_sha256": bundle.trades_sha256,
                   "kept_trades_sha256": bundle.meta.get("kept_trades_sha256")},
        "journeys": journeys, "columns": list(SE.COLUMNS),
    }, indent=1) + "\n"
    out = SE.write_export(P["out"], files)
    _say(f"wrote {len(files)} files to {out}; {time.time() - t0:.0f} s; peak working set "
         f"{PM.working_set_mb(peak=True):.0f} MB")
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--baseline", required=True, choices=BASELINES)
    ap.add_argument("--trades", nargs="+", required=True)
    ap.add_argument("--readings", nargs="*", default=[])
    ap.add_argument("--out", default=None)
    ap.add_argument("--preflight", action="store_true")
    args = ap.parse_args(list(argv) if argv is not None else None)
    P = plan(args)
    if args.preflight:
        _say("pre-flight holds; no bars read, nothing written")
        return 0
    run(P)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SE.ExportRefused as exc:
        print(str(exc), file=sys.stderr, flush=True)
        raise SystemExit(2)

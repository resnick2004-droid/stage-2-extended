"""Q-281: the supply probe on the search years -- how many trades a day five accounts get under the operator's rules,
and how often an account sits idle, and why (`extended/supply_probe.py` holds the rules, the packing and the rows).
Exploratory, deciding nothing; no seed (nothing is drawn: every side is the trigger's own, no redraw).

    python scripts/run_clean.py --name q281-supply-probe --task Q-281 --hours 1 --mem-gb 1.5 \\
        --supply <s1_range's commit>=<the main tree's results/s1_range.csv> -- python scripts/supply_probe.py

**The reads**, through `extended.reader` only, each inside the search years (a choice-block read under the purpose
`supply_probe_search_years`, never ledgered): the bars 2020-01-02 to 2023-12-29 (`ts`, `day`, OHLC) and Stage 2's A1
`days` table (`date`, `day_kind`, for the trailing range's walked kinds). Beside them: S1's range
(`results/s1_range.csv`, through `s1_range.load_range`, which refuses any file but the pinned one), the void calendar
(`day_calendar.load_sources`), and the release calendars (BLS 08:30 ET days, BEA's GDP releases, the FOMC minutes).
**The span is checked before anything is read**: an `--end` (or `--start`) from 2024-01-02 on is refused, and every
day the bars return is checked again (`supply_probe.check_days`).

**Writes** `results/supply_probe.csv` (long format: section, schedule, bracket, sources, period, measure, unit, value)
with its manifest through `extended.results` (exploratory; no seed; 24 configurations: 3 schedules x 2 brackets x 2
source mixes x 2 news readings, the operator's ruling first and the library's beside). Prints the row count, the timing and the peak working set -- no measure.
"""
from __future__ import annotations

import argparse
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

TASK = SP.TASK
RESULT = SP.RESULT
SCRIPT = SP.SCRIPT
PURPOSE = "supply_probe_search_years"
BAR_COLUMNS = ["ts", "day", "contract", "open", "high", "low", "close", "volume"]
DAYS_FAMILY, DAYS_TABLE = "A1", "days"
RUN_COMMAND = (f"python scripts/run_clean.py --name q281-supply-probe --task {TASK} --hours 1 --mem-gb 1.5 --supply "
               f"<s1_range's commit>=<results/s1_range.csv> -- python {SCRIPT}")


def refused(msg: str) -> str:
    return msg if msg.startswith("REFUSED") else f"REFUSED ({TASK}): {msg}"


def build(hist, *, kinds, cal, s1_path: Path, news, operator_news=None) -> tuple[dict, dict, dict]:
    """(the probe's inputs as callables, the k per S1 session, the manifest's extra parameters) from the history and
    the files: S1's k at its range's midpoint, the trailing range (`survey_route.trailing`, earlier days only), the
    stops at the caps alone, each day's contexts with its news windows (the library reading's `news`; the operator
    reading's `operator_news`, its windows only), the sessions."""
    from extended import components as C
    from extended import lever_space as LS
    from extended import s1_range as S1R
    from extended import survey_route as SR
    from extended import triggers as T

    caps = LS.stop_caps()
    s1 = S1R.load_range(s1_path, caps=caps)
    k = SP.k_reference(s1["by_session"])
    capsa = SP.caps_alone(caps)
    trail = SR.trailing(hist, day_kinds=kinds, cal=cal)
    trigs = SP.triggers()

    def stops_of(i: int) -> dict:
        return {lev: SR.stop_on(k[s1s], float(trail[s1s][i]), capsa) for lev, s1s in SP.S1_SESSION.items()}

    def contexts_of(i: int):
        d = date.fromisoformat(hist.days[i])
        wins = news.windows_on(d)
        base = T.context_for(None, cal, d, i, wins, market="NQ")
        return base, {s: T.context_for(t, cal, d, i, wins, market="NQ") for s, t in trigs.items()}

    def sessions_of(i: int) -> dict:
        return C.session_windows_of(date.fromisoformat(hist.days[i]))

    def operator_windows_of(i: int):
        return operator_news.windows_on(date.fromisoformat(hist.days[i]))

    fns = {"trigs": trigs, "contexts_of": contexts_of, "sessions_of": sessions_of, "stops_of": stops_of,
           "operator_windows_of": operator_windows_of if operator_news is not None else None}
    extra = {"s1_sha256": s1["sha256"], "s1_git_commit": s1["git_commit"], "s1_share": s1["share"],
             "caps": {"floor_ticks": int(caps["floor_ticks"]), "cap_ticks": int(caps["cap_ticks"])}}
    return fns, k, extra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--start", default=SP.SEARCH_START.isoformat())
    ap.add_argument("--end", default=SP.SEARCH_END.isoformat())
    ap.add_argument("--s1", default=None, help="S1's range file (default: results/s1_range.csv, the supplied copy)")
    ap.add_argument("--results-dir", default=None, help="default: results/ (only from a clean checkout)")
    a = ap.parse_args(argv)
    try:
        start, end = SP.check_span(a.start, a.end)                   # before anything is read
    except (SP.SupplyRefused, ValueError) as exc:
        print(refused(str(exc)), flush=True)
        return 2
    from extended import results as XR

    target = Path(a.results_dir) if a.results_dir else XR.RESULTS_DIR
    if XR.protected(target):
        why = XR.clean_run_problem()
        if why:
            print(refused(f"{target} is written only from a clean checkout -- {why}. {RUN_COMMAND}"), flush=True)
            return 2
    out_csv = target / f"{RESULT}.csv"
    if out_csv.exists() or XR.manifest_path_for(out_csv).exists():
        print(refused(f"{out_csv} exists; a result file is never overwritten"), flush=True)
        return 2
    s1_path = Path(a.s1) if a.s1 else ROOT / "results" / "s1_range.csv"

    from extended import calendar_bea_gdp as GDP
    from extended import calendar_fomc_minutes as FM
    from extended import day_calendar as DC
    from extended import reader
    from extended import triggers as T
    from extended.procmem import working_set_mb

    t0 = time.time()
    cal = DC.load_sources()
    news = SP.news_calendar(bls=cal.bls, gdp=GDP.read_calendar(), minutes=FM.read_calendar())
    tier1 = SP.tier1_bounds()
    operator_news = SP.operator_calendar(bls=cal.bls, gdp=GDP.read_calendar(), minutes=FM.read_calendar(),
                                         fomc=cal.fomc, tier1=tier1)
    bars = reader.read_bars(start, end, purpose=PURPOSE, columns=BAR_COLUMNS,
                            what=f"{TASK}: the search years' bars for the supply probe")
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
    t_read = time.time() - t0
    print(f"  read {len(hist)} days in {t_read:.0f} s; peak working set {working_set_mb(peak=True):.0f} MB", flush=True)
    try:
        fns, k, extra = build(hist, kinds=kinds, cal=cal, s1_path=s1_path, news=news, operator_news=operator_news)
    except Exception as exc:                                          # a refused S1 file, a refused route input
        print(refused(f"{type(exc).__name__}: {exc}"), flush=True)
        return 4

    def progress(i: int, d: str) -> None:
        if i % 100 == 0:
            print(f"  day {i}/{len(hist)} {d}: {time.time() - t0:.0f} s, peak {working_set_mb(peak=True):.0f} MB",
                  flush=True)

    rows, checks = SP.probe(hist, progress=progress, **fns)
    frame = pd.DataFrame(rows, columns=list(SP.COLUMNS))
    params = {
        "task": TASK, "span": [start.isoformat(), end.isoformat()], "accounts": SP.ACCOUNTS,
        "gap_minutes": SP.GAP_MINUTES, "news_before_min": SP.NEWS_BEFORE, "news_after_min": SP.NEWS_AFTER,
        "news_sources": ["bls_0830 (day_calendar.Sources.bls)", "bea_gdp (config/calendar_bea_gdp_releases.csv)",
                         "fomc_minutes (config/calendar_fomc_minutes.csv)"],
        "news_days": len(news.releases), "news_readings": list(SP.READINGS),
        "operator_news": {"rule": "E-372 (6) / E-374 (4): no entry in a Tier 1 window or within +-5 minutes of a "
                                  "scheduled release (BLS 08:30 ET, BEA GDP, FOMC statement, FOMC minutes); no BLS-day or "
                                  "closed window; no FOMC day out whole; positions held through a window",
                          "tier1": tier1, "days": len(operator_news.releases)},
        "library_only_measures": list(SP.LIBRARY_ONLY), "schedules": {s: list(v) for s, v in SP.SCHEDULES.items()},
        "mixes": {m: list(v) for m, v in SP.MIXES.items()}, "rl3": {"kind": SP.RL3_KIND, "cutoff_slot": SP.RL3_CUTOFF,
                                                                    "sessions": list(SP.RL3_SESSIONS)},
        "p14": {"latency": T.REFERENCE_L, "entry": T.MARKET}, "side_rules": SP.SIDE_RULES,
        "w_readings": list(SP.W_READINGS), "k_rule": "midpoint of S1's range [k_lo, k_hi] at its declared share",
        "k_by_s1_session": k, "band": "the caps alone (no design band: the probe sets no dollar risk)",
        "routing": "longest_waiting", "walk": "triggers.JOURNEY", "idle_rule": "supply_probe.idle_split",
        "configurations": len(SP.configs()), **extra, **checks,
    }
    paths = XR.write_result(frame, RESULT, script=SCRIPT, seed=None, require_seed=False, parameters=params,
                            results_dir=target, exploratory=True, variant_count=len(SP.configs()),
                            description=("Q-281 supply probe (exploratory, deciding nothing; no seed: nothing drawn, "
                                         "sides the triggers' own): trades a day and idle account-days by reason for "
                                         "five accounts under the operator's rules, the news rule read two ways "
                                         "(news_rule: operator, the primary, E-372 (6); library, for comparison), "
                                         "search years 2020-01-02 to 2023-12-29 only"))
    print(f"  rows {len(frame)}; wrote {paths[0].name}; total {time.time() - t0:.0f} s, peak working set "
          f"{working_set_mb(peak=True):.0f} MB", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Q-234's search years' stop-column check (E-324 (3); E-323 (4) m2-3), heavy, built and not run by Q-234: the stop
column every arm of F-13's survey reads agrees with the declared rule that sets it on 2020-01-02 to 2023-12-29
(`extended/stop_columns.py`, its two checks).

    python scripts/run_clean.py --name q234-stop-columns --hours 2 --mem-gb 4 --task Q-234 -- python identity/stop_column_check.py
    python identity/stop_column_check.py --preflight        # the refusals that need no bars, then exit (light)

**The pre-flight first** (Q-245 (d), E-339 (1), E-325 (5)): every refusal that needs no bars runs before any baseline
work -- `preflight`: S1 supplied (`lever_space.bounds("S1")`, the reading `run_clean.py --supply` puts in place; the
first run of this check, `q234-stop-columns`, built all four baselines and only then refused for it, E-337 (2)); the
survey's space built (`survey_parts.make_space`, which calls `survey_parts.require_s1`); the declared designs drawn
and every one routed (`survey_route.route`, its declared side rules and RL3's parameters: options buildable, no bars);
the inputs on disk (`INPUTS`); and H4's runner loadable with the four baselines it builds. A refusal prints one JSON
line and exits 1 within seconds; with `--preflight` the check stops there either way (exit 0 when nothing refuses),
reading no bar.

**The baselines** (`stop_columns.baseline_problems`): each of the four registered baselines built exactly as H4
builds it (`scripts/h4_rebaseline.py` `build_bundle`, inside its own search cut, I-1's sub-hash verified), one at a
time and freed before the next; its trades' stop column and its facts' stops against `survey_runner.arm_stops`.

**The designs** (`stop_columns.route_problems`): `SAMPLE` points of F-13's declared space (`survey_parts.make_space` at
the draft's space parameters, `SPACE_PARAMS`) drawn by `search_space.Sampler` (Sobol) at the real-bar identities'
seed (`survey_seeds`' `survey_topstep_identity`, `identity_coin`, on a ledger of its own; the red team's m-5), and two
edge designs from the first of them
(`edge_variants`: every on slot's S1 at its lower end, and at its upper end), declared here before any run. Each
design's route table is built from the walker arrays (`atlas_a3.bar_arrays` inside `extended.search_cut`, as
`identity/screen_identity.py` reads them) and checked against S1's rule recomputed from Q-171's own table
(`s1_range.day_table` of the raw bars read through `extended.reader`, year by year, as `scripts/s1_range.py` reads
them, and `s1_range.add_trailing`).

Prints one JSON line; exits 0 when every arm holds, 1 otherwise. Writes no file. Draws no randomness beyond the
sample's Sobol scramble at the identities' seed.
"""
from __future__ import annotations

import argparse
import gc
import importlib.util
import json
import os
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any, Mapping

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

LAST = "2023-12-29"
FIRST = "2020-01-02"
BLOCKS = ((FIRST, LAST),)
#: F-13's draft space parameters (its survey-spec block's `parts.space.params`)
SPACE_PARAMS = {"slots": {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1},
                "sources": {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"],
                            "ny_pm": ["p14"]},
                "held": {"T7": "off", "A1": "steady", "A2": "steady", "S5": "mixed"}, "design_wide": ["S2"]}
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
SAMPLE = 16
#: the inputs the design part reads, checked present by the pre-flight (no bar is opened; the licensed data's
#: junctions are run_clean's to link)
INPUTS = ("results/h2_overnight_flags.csv", "config/calendar_early_closes.csv", "results/search_calendar.csv",
          "scripts/s1_range.py", "scripts/h4_rebaseline.py", "identity/screen_identity.py")


def _module(name: str, rel: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def edge_variants(space: Any, design: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Every on slot's S1 at its lower end, and at its upper end, from `design`, each repaired by the space."""
    from extended import search_space as SS

    out = {}
    for name, end in (("s1_lo", "lo"), ("s1_hi", "hi")):
        d = dict(design)
        for dim in space.dims:
            if dim.lever == "S1" and dim.slot is not None and design.get(SS.slot_dim(dim.slot, "on")) == SS.ON:
                d[dim.name] = float(getattr(dim, end))
        out[name] = space.repair(d, [k for k in d if d[k] != design.get(k)])
    return out


def declared_designs(space: Any) -> dict[str, dict[str, Any]]:
    """The declared designs (the module docstring): `SAMPLE` Sobol points at the identities' seed and the two edge
    variants of the first. No bars."""
    from extended import survey_seeds as SVS

    seed, _ = SVS.identity_coin()                          # m-5: the real-bar identities' role
    screen_identity = _module("screen_identity_for_stop_columns", "identity/screen_identity.py")
    designs = {f"sample_{i}": d for i, d in enumerate(screen_identity.sample_designs(space, SAMPLE, int(seed)))}
    designs.update(edge_variants(space, designs["sample_0"]))
    return designs


def route_params() -> dict[str, dict[str, Any]]:
    from extended import survey_runner as RN
    from extended import walker as W

    return {"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}}


def preflight(root: Path = ROOT, side_rules: Mapping[str, Any] = SIDE_RULES) -> dict[str, Any]:
    """Every refusal that needs no bars (the module docstring), in order; `{"preflight": "Q-234 stop columns",
    "holds": bool, "why": [...], ...}`. Stops at S1 (nothing else can be built without it)."""
    from extended import lever_space as LS
    from extended import survey as SV
    from extended import survey_parts as SP
    from extended import survey_route as SR

    t0 = time.perf_counter()
    out: dict[str, Any] = {"preflight": "Q-234 stop columns", "holds": False, "why": []}
    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        out["why"].append(f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); results/s1_range.csv "
                          "is git-ignored (E-245): run_clean.py --supply puts S1's reading in place")
        out["seconds"] = round(time.perf_counter() - t0, 1)
        return out
    try:
        space = SP.make_space(**SPACE_PARAMS)               # survey_parts.require_s1, then the declared narrowing
        designs = declared_designs(space)
    except Exception as e:                                  # noqa: BLE001 -- a refusal is reported, never passed
        out["why"].append(f"REFUSED: the declared space or designs: {type(e).__name__}: {e}")
        out["seconds"] = round(time.perf_counter() - t0, 1)
        return out
    params = route_params()
    for name, d in designs.items():
        try:
            rspace = SP.route_space(SP.slots_of(d))
            SR.route(rspace, SP.expand(rspace, d), side_rules=side_rules, source_params=params)
        except Exception as e:                              # noqa: BLE001
            out["why"].append(f"REFUSED: design {name} does not route: {type(e).__name__}: {e}")
    missing = [rel for rel in INPUTS if not (Path(root) / rel).is_file()]
    if missing:
        out["why"].append(f"REFUSED: inputs missing in this checkout: {missing}")
    try:
        h4 = _module("h4_rebaseline_for_stop_columns_preflight", "scripts/h4_rebaseline.py")
        if not callable(getattr(h4, "build_bundle", None)) or tuple(h4.BASELINES) != tuple(SV.BASELINES):
            out["why"].append(f"REFUSED: H4's runner does not build the survey's baselines {list(SV.BASELINES)}")
    except Exception as e:                                  # noqa: BLE001
        out["why"].append(f"REFUSED: H4's runner does not load: {type(e).__name__}: {e}")
    out.update(holds=not out["why"], designs=len(designs), seconds=round(time.perf_counter() - t0, 1))
    return out


def baselines_part(h4: Any) -> dict[str, list[str]]:
    from extended import stop_columns as SCOL
    from extended import survey as SV

    out = {}
    for b in SV.BASELINES:
        t0 = time.perf_counter()
        bd = h4.build_bundle(b, last_day=LAST, root=ROOT)
        out[b] = SCOL.baseline_problems(b, bd.trades, bd.facts, dates=bd.dates)
        print(f"  {b}: {len(bd.trades)} trades, {len(out[b])} problems, {time.perf_counter() - t0:.0f} s",
              flush=True)
        del bd
        gc.collect()
    return out


def designs_part() -> tuple[dict[str, list[str]], dict[str, int]]:
    import pandas as pd

    from extended import VENDOR_STAGE2, use_vendored_stage2
    from extended import day_calendar as DC
    from extended import design_trades as DT
    from extended import h4_audit as HA
    from extended import reader
    from extended import s1_range as S1R
    from extended import search_cut as SC
    from extended import stop_columns as SCOL
    from extended import survey_parts as SP
    from extended import survey_route as SR
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import three_way_firm as TF
    from extended import walker as W

    use_vendored_stage2()
    import atlas_a3 as A
    import rc_screen as RS

    s1s = _module("s1_range_script_for_stop_columns", "scripts/s1_range.py")
    src = s1s.load_sources()
    fomc, bls, _ = s1s.release_days()
    parts = []
    for ys, ye in s1s.year_spans(date.fromisoformat(FIRST), date.fromisoformat(LAST)):
        bars = reader.read_bars(ys, ye, purpose="stop_column_check", declaration=None, columns=s1s.BAR_COLUMNS,
                                what=f"Q-234 stop-column check: S1's reference trailing range ({ys.year})")
        parts.append(S1R.day_table(bars, fomc=fomc, bls=bls, src=src))
        del bars
    trail = SCOL.reference_trail(pd.concat(parts, ignore_index=True))
    del parts
    cal = DC.load_sources(flags=ROOT / "results" / "h2_overnight_flags.csv", manifest=TF.MANIFEST,
                          calendar=ROOT / "config" / "calendar_early_closes.csv")
    SC.authorise(purpose="stop_column_check", declaration=None,
                 what="Q-234: the search years' stop-column check, the design route's table", last=LAST, bars=True,
                 root=VENDOR_STAGE2)
    with SC.cut(last=LAST, root=VENDOR_STAGE2) as cut_log:
        L = RS.inputs()["L"]
        cfg, fcfg, tv = L["cfg"], L["fcfg"], float(L["tv"])
        days_df = L["days"].copy()
        days_df["date"] = days_df["date"].astype(str)
        days_df = days_df.sort_values("date", kind="stable").reset_index(drop=True)
        days = days_df["date"].tolist()
        SC.check_calendar(days, calendar_path=ROOT / HA.H4_SEARCH_CALENDAR_REL, last=LAST)
        kinds = dict(zip(days_df["date"], days_df["day_kind"].astype(str)))
        arr_fn = A.bar_arrays(dict(cfg), list(days))
        arrays = {str(d): arr_fn(str(d)) for d in days}
        problems = cut_log.problems()
    if problems:
        raise SystemExit(json.dumps({"check": "Q-234 stop columns", "holds": False, "why": f"search_cut: {problems}"}))
    hist = DT.history_from_arrays(days, arrays)
    del arrays
    space = SP.make_space(**SPACE_PARAMS)
    designs = declared_designs(space)                      # the pre-flight's own designs, drawn the same way
    fees: dict[int, float] = {}

    def fee(s: int) -> float:
        if s not in fees:
            fees[s] = float(A.fee_by_stop(fcfg, (int(s),), tv)[int(s)])
        return fees[s]

    out, rows = {}, {}
    params = route_params()
    for name, d in designs.items():
        rspace = SP.route_space(SP.slots_of(d))
        rt = SR.route(rspace, SP.expand(rspace, d), side_rules=SIDE_RULES, source_params=params)
        table = SR.build(rt, hist, cal=cal, day_kinds=kinds, news_windows=lambda i: (), fee_for_stop=fee,
                         tick_value=tv, market_entry_ticks=float(cfg["slip_ticks"]))
        facts = SR.facts(table, list(hist.days), tick_value=tv) if len(table.trades) else None
        out[name] = SCOL.route_problems(rt, table, trail, facts=facts, dates=list(hist.days))
        rows[name] = int(len(table.trades))
    return out, rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--preflight", action="store_true", help="the refusals that need no bars, then exit (light)")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    pf = preflight()                                       # Q-245 (d): before any baseline work, every run
    print(json.dumps(pf, sort_keys=True, default=str), flush=True)
    if a.preflight or not pf["holds"]:
        return 0 if pf["holds"] else 1
    from extended import stop_columns as SCOL

    h4 = _module("h4_rebaseline_for_stop_columns", "scripts/h4_rebaseline.py")
    base = baselines_part(h4)
    des, rows = designs_part()
    v = SCOL.summary({**{f"baseline:{k}": p for k, p in base.items()}, **{f"design:{k}": p for k, p in des.items()}})
    print(json.dumps({"check": "Q-234 search years' stop columns", **v, "design_trades": rows,
                      "seconds": round(time.perf_counter() - t0, 1)}, sort_keys=True, default=str))
    return 0 if v["holds"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

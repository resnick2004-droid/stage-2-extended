"""Q-238's real-bar identity (HEAVY; the lead runs it under `run.lock`, never a worker): the vectorised Topstep path
widened to F-13's design options, on F-13's own design jobs built from the search years' bars, against F-13's replay
(`extended/survey_replay.simulate`: TB with RD-03's lever path and the declared causal out-of-room threshold), every
lane at tolerance zero.

    python scripts/run_clean.py --name q238-levers-identity --hours 3 --mem-gb 3 --task Q-238 -- python identity/topstep_fast_levers_identity.py
    python identity/topstep_fast_levers_identity.py --preflight     # the refusals that need no bars, then exit (light)

**The pre-flight first** (Q-245 (d), E-325 (5)): `preflight` runs every refusal that needs no bars before the bars are
read -- the seed indices outside the survey's ranges (`check_seeds`), the audit spec declared at share one, S1
supplied, the survey's space, the base point and every variant built and admitted by the space, each variant's job
built by F-13's runner (`survey_runner.design_job` on the base job: its route, its firm levers mapped), and the inputs
on disk (`INPUTS`). A refusal prints one JSON line and exits 1 within seconds; `--preflight` stops there either way.

**What runs.** One F-13 design point on the real lever space (`survey_parts.make_space`, S1 required: `ny_am.0` on,
`rl3` at the runner's declared kind, cutoff and side rule, its window the offsets of 09:00 to 30 minutes after, S1 and
S2 at their ranges' midpoints, the other design-wide levers at `BASE`), and its variants (`VARIANTS`: every lever off;
A10's `house_stop` and `house_zero`; A12 at one and two; A3 `cap`; A8 `on`; A5 `consistency`), each through F-13's
runner as the survey builds it (`survey_runner.design_job`, `prepare`: the route's table on the bars, its facts and
blocks, the registered sizing with the room cap and stand-aside, `able` routing, the causal threshold). Each is run by
F-13's stage-1 fast evaluator (`survey_fast.run_units(evaluator="fast")`) through the standing audit at the declared
spec `q238_levers_identity` -- its share one, so **every lane run on the fast path is re-run on F-13's replay and
compared field for field, trade for trade** (`topstep_audit.compare_lanes`): an identity, not a sample. The arms:
`off` for every variant, and H4's stress arms `worse_1` and `missed_0.1` (`survey_runner.ARMS`) on `off` and `A12_1`.

**The units**: the first session of each search year, the window to the year's end (`journey_measures.YEAR`
sessions, or the history's end), `IDENTITY_SEEDS` seed indices at history 0 of **the real-bar identities' own role**
(`survey_seeds.identity_coin()`: `survey_topstep_identity`, part SV-I, never a survey reading; the red team's m-4) --
and the indices outside every range the survey reads besides (`survey_seeds.INDEX_RANGES`, and the screen's
`screen_range` at its widest count), checked before anything runs.

**The levers act** (the red team's m-3): each variant's line prints the fast path's branch counts (counts only, from
the audited runs), and HOLDS requires each variant's own lever to have acted (`REQUIRED`): the room cap binding in
every variant; A10 house money triggered and withholding; A12 an eligible loss and a reactivation; A3 `cap` the
evaluation's consistency allowance stopping a day; A8 `on` a purchase while a pass waits; A5 `consistency` a payout on
the Consistency path. A variant whose lever never acted is reported VACUOUS and the verdict is not HOLDS.

**Reads nothing**: no journey measure, no rate figure for a document; it prints, per variant and arm, the lanes
compared and the lanes differing (counts only, no value: the audit's message names where), then one verdict line:
HOLDS only when no job refused and every variant x arm compared lanes with none differing. Exits 0 when it holds.
Writes no file. Draws no randomness of its own (the coin field's draws are the race's, keyed as the survey keys them).

**Needs**: the search years' bars inside `extended.search_cut` after `search_cut.authorise` (as
`identity/survey_route_identity.py` reads them), and S1 (`results/s1_range.csv`, git-ignored, E-245; `run_clean.py`
supplies it in place) -- a checkout without it refuses by name. Expected: peak near 3 GB (the bars' walker arrays and
one design's tables at a time), a few hours at most on one worker (TB is the cost: every lane runs twice).
"""
from __future__ import annotations

import argparse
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

TASK = "Q-238"
LAST = "2023-12-29"
SLOT = "ny_am.0"
SLOTS = {"ny_am": 1}
SOURCES = {"ny_am": ["rl3"]}
#: the audit spec (extended/topstep_seeds.AUDIT_SPECS): share one, every lane compared
AUDIT_SPEC = "q238_levers_identity"
#: the identity's seed indices of F-13's coin role: outside `survey_seeds.INDEX_RANGES` (checked at run time)
IDENTITY_SEEDS = tuple(range(900, 916))
#: the design-wide levers of the base point (the identity's choice: every lever's path reachable, nothing read)
BASE: dict[str, Any] = {"A3": "all", "A4": "standard", "A5": "standard", "A6": 5, "A7": 3, "A8": "off",
                        "A10": "replace", "A11": 20, "A12": 0, "A18": "elig"}
#: the variants, each one lever moved from BASE
VARIANTS: dict[str, dict[str, Any]] = {
    "off": {}, "A10_stop": {"A10": "house_stop"}, "A10_zero": {"A10": "house_zero"}, "A12_1": {"A12": 1},
    "A12_2": {"A12": 2}, "A3_cap": {"A3": "cap"}, "A8_on": {"A8": "on"}, "A5_consistency": {"A5": "consistency"}}
#: the arms per variant: H4's stress arms on the lever-free point and on Back2Funded
STRESS = ("off", "A12_1")
#: the bankroll of the base job (the identity's choice: small enough that rebills, house money and reactivations bind)
BANKROLL = 3000.0
#: the inputs the run reads, checked present by the pre-flight (no bar is opened; the licensed data's junctions are
#: run_clean's to link)
INPUTS = ("results/h2_overnight_flags.csv", "config/calendar_early_closes.csv", "results/search_calendar.csv")


def no_news(i: int) -> tuple:
    """F-13's declared news windows: none reaches Topstep's accounts (F-13 section 4, as the runner's tests read it)."""
    return ()


#: m-3: each variant's lever, required to have acted (the fast path's branch counts, summed over its audited runs):
#: a variant passes when, for every group, at least one of its branches counted more than zero
REQUIRED: dict[str, tuple[tuple[str, ...], ...]] = {
    "off": (("combine room capped",),),
    "A10_stop": (("combine room capped",), ("house money triggered",),
                 ("house money withholds a purchase day", "house money withholds a rebill",
                  "house money withholds an activation")),
    "A10_zero": (("combine room capped",), ("house money triggered",),
                 ("house money withholds a purchase day", "house money withholds a rebill",
                  "house money withholds an activation")),
    "A12_1": (("combine room capped",), ("reactivation: an eligible loss",), ("reactivation",)),
    "A12_2": (("combine room capped",), ("reactivation: an eligible loss",), ("reactivation",)),
    "A3_cap": (("combine room capped",), ("combine consistency allowance used (stop)",
                                          "combine consistency allowance used (no trade)")),
    "A8_on": (("combine room capped",), ("purchase while a pass waits",)),
    "A5_consistency": (("combine room capped",), ("funded payout",)),
}


def coin() -> tuple[Any, int]:
    """(seed, part) of the real-bar identities' own role (m-4)."""
    from extended import survey_seeds as SVS

    return SVS.identity_coin()


def check_seeds() -> None:
    """The identity's indices outside every range the survey reads: the fixed sizes and the screen's at its widest."""
    from extended import survey_seeds as SVS

    ranges = dict(SVS.INDEX_RANGES)
    scr = tuple(SVS.screen_range(int(SVS.SCREEN_SEED_COUNT[1])))
    ranges["screen"] = (min(scr), max(scr))
    for name, (lo, hi) in ranges.items():
        bad = [c for c in IDENTITY_SEEDS if lo <= c <= hi]
        if bad:
            raise SystemExit(f"REFUSED: the identity's seed indices {bad} lie in the survey's {name} range")


def acted(name: str, branches: Mapping[str, int]) -> list[str]:
    """The required groups of `name` none of whose branches counted (m-3); empty when the variant's levers acted."""
    return [" or ".join(g) for g in REQUIRED[name] if not any(int(branches.get(b, 0)) > 0 for b in g)]


def design_point(sp: Any) -> dict[str, Any]:
    """The base point on the survey's space: every slot off but `ny_am.0` (RL3 at 09:00), S1 and S2 at their ranges'
    midpoints (computed from the loaded space, never typed), the design-wide levers at BASE."""
    from extended import search_space as SS
    from extended import triggers as T

    d: dict[str, Any] = {}
    for dim in sp.dims:
        if dim.slot is not None:
            d[dim.name] = SS.OFF if dim.name == SS.slot_dim(dim.slot, "on") else None
        elif dim.kind == SS.CAT:
            d[dim.name] = dim.values[0]
        else:
            d[dim.name] = int(dim.lo) if dim.kind == SS.INT else float(dim.lo)
    starts = sorted({int(sp.starts(day)["ny_am"]) for day in sp.days})
    live = sorted({int(T.LIVE_0900) - a for a in starts})
    s1, s2 = sp.dim(SS.slot_dim(SLOT, "S1")), sp.dim("S2")
    step = int(sp.dim(SS.slot_dim(SLOT, "first")).step)
    d.update({SS.slot_dim(SLOT, "on"): SS.ON, SS.slot_dim(SLOT, "T1"): "rl3", SS.slot_dim(SLOT, "T4"): None,
              SS.slot_dim(SLOT, "T5"): SS.TICKET, SS.slot_dim(SLOT, "first"): live[0],
              SS.slot_dim(SLOT, "last"): live[-1] + 6 * step,
              SS.slot_dim(SLOT, "S1"): 0.5 * (float(s1.lo) + float(s1.hi)), "S2": 0.5 * (float(s2.lo) + float(s2.hi)),
              "S3": 0.5 * (float(sp.dim("S3").lo) + float(sp.dim("S3").hi)),
              "S4": 0.5 * (float(sp.dim("S4").lo) + float(sp.dim("S4").hi))})
    d.update(BASE)
    for n in sp.names():
        d.setdefault(n, None)
    return d


def variant(sp: Any, base: Mapping[str, Any], over: Mapping[str, Any]) -> dict[str, Any]:
    d = sp.repair({**base, **over}, list(over))
    why = sp.check(d)
    if why is not None:
        raise ValueError(f"the variant {dict(over)} is refused by the survey's space: {why}")
    return d


def run_variant(name: str, d: Mapping[str, Any], rsp: Any, hist: Any, kinds: Mapping[str, str], cal: Any,
                fee: Any, tv: float, entry_ticks: float) -> list[dict[str, Any]]:
    from extended import journey_measures as JM
    from extended import survey_fast as SF
    from extended import survey_runner as RN
    from extended import topstep_audit as TA
    from extended import walker as W

    out = []
    seed, part = coin()
    base = RN.base_job(seed=int(seed), bankroll=BANKROLL)
    job = RN.design_job(d, rsp, base=base, side_rules=RN.SIDE_RULES,
                        source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    prep = RN.prepare(job, hist, cal=cal, day_kinds=kinds, news_windows=no_news, fee_for_stop=fee, tick_value=tv,
                      market_entry_ticks=entry_ticks)
    dates = list(prep.dates)
    calendar = frozenset(date.fromisoformat(x) for x in dates)
    firsts, seen = [], set()
    for i, x in enumerate(dates):
        if x[:4] not in seen:
            seen.add(x[:4])
            firsts.append(i)
    units = [(s, IDENTITY_SEEDS, min(JM.YEAR, len(dates) - s)) for s in firsts if len(dates) - s > 1]
    for arm in (RN.ARMS if name in STRESS else (RN.POINT,)):
        t0 = time.perf_counter()
        rec: dict[str, Any] = {"variant": name, "arm": arm, "units": len(units), "lanes_a_unit": len(IDENTITY_SEEDS),
                               "tolerance": 0}
        try:
            fu = SF.run_units(prep, units, evaluator="fast", audit_spec=AUDIT_SPEC, kernel="numba", arm=arm,
                              seed=int(seed), part=int(part), history=0, calendar=calendar)
            lanes = int(fu.n_lanes)
            idle = acted(name, fu.branches)
            want = sorted({b for g in REQUIRED[name] for b in g})
            rec.update(compared_lanes=int(fu.audit["audited"]), lanes=lanes, differing_lanes=0,
                       taken_checked=int(fu.taken_checked), lever_counts={b: int(fu.branches.get(b, 0)) for b in want},
                       vacuous=idle, holds=int(fu.audit["audited"]) == lanes and lanes > 0 and not idle,
                       fast_s=fu.audit["fast_seconds"], tb_s=fu.audit["tb_seconds"])
        except TA.AuditRefused as e:
            msg = str(e)
            rec.update(holds=False, differing_lanes=1 if "differs from TB" in msg else 0, refused=msg[:300])
        except Exception as e:                                   # noqa: BLE001 -- a refusal is recorded, never a pass
            rec.update(holds=False, refused=f"{type(e).__name__}: {e}"[:300])
        rec["seconds"] = round(time.perf_counter() - t0, 1)
        print(json.dumps(rec, sort_keys=True, default=str), flush=True)
        out.append(rec)
    return out


def preflight(root: Path = ROOT) -> dict[str, Any]:
    """Every refusal that needs no bars (the module docstring), in order; `{"preflight": TASK, "holds": bool, "why":
    [...], ...}`. Stops at the first refusal that leaves nothing to build."""
    from extended import lever_space as LS
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import topstep_seeds as TS
    from extended import walker as W

    t0 = time.perf_counter()
    out: dict[str, Any] = {"preflight": TASK, "holds": False, "why": []}

    def done() -> dict[str, Any]:
        out.update(holds=not out["why"], seconds=round(time.perf_counter() - t0, 1))
        return out

    try:
        check_seeds()
        sp = TS.declared(TS.spec(AUDIT_SPEC))
        if sp.share != 1.0 or sp.tests_only:
            out["why"].append(f"REFUSED: the audit spec {AUDIT_SPEC} is not share one for runs ({sp})")
    except (SystemExit, Exception) as e:                     # noqa: BLE001 -- a refusal is reported, never passed
        out["why"].append(f"REFUSED: {type(e).__name__}: {e}")
        return done()
    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        out["why"].append(f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); results/s1_range.csv "
                          "is git-ignored (E-245): run_clean.py --supply puts S1's reading in place")
        return done()
    try:
        space = SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=SP.DESIGN_WIDE)
        rsp = SP.route_space(SLOTS)
        base_point = design_point(space)
        seed, _ = coin()
        base = RN.base_job(seed=int(seed), bankroll=BANKROLL)
    except Exception as e:                                   # noqa: BLE001
        out["why"].append(f"REFUSED: the space, the base point or the base job: {type(e).__name__}: {e}")
        return done()
    for name, over in VARIANTS.items():
        try:
            d = variant(space, base_point, over)
            RN.design_job(d, rsp, base=base, side_rules=RN.SIDE_RULES,
                          source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: variant {name}: {type(e).__name__}: {e}"[:400])
    missing = [rel for rel in INPUTS if not (Path(root) / rel).is_file()]
    if missing:
        out["why"].append(f"REFUSED: inputs missing in this checkout: {missing}")
    out["variants"] = len(VARIANTS)
    return done()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--preflight", action="store_true", help="the refusals that need no bars, then exit (light)")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    pf = preflight()                                         # Q-245 (d): before the bars, every run
    print(json.dumps(pf, sort_keys=True, default=str), flush=True)
    if a.preflight or not pf["holds"]:
        return 0 if pf["holds"] else 1
    check_seeds()
    from extended import VENDOR_STAGE2, use_vendored_stage2
    from extended import day_calendar as DC
    from extended import design_trades as DT
    from extended import h4_audit as HA
    from extended import lever_space as LS
    from extended import search_cut as SC
    from extended import survey_parts as SP
    from extended import three_way_firm as TF

    use_vendored_stage2()
    import atlas_a3 as A
    import rc_screen as RS

    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        print(json.dumps({"identity": TASK, "holds": False, "why": f"REFUSED: S1 does not load in this checkout "
                          f"({type(e).__name__}: {e}); results/s1_range.csv is git-ignored (E-245)"}))
        return 1
    cal = DC.load_sources(flags=ROOT / "results" / "h2_overnight_flags.csv", manifest=TF.MANIFEST,
                          calendar=ROOT / "config" / "calendar_early_closes.csv")
    SC.authorise(purpose="q238_levers_identity", declaration=None,
                 what="Q-238 identity: the widened fast Topstep path on F-13's design jobs against F-13's replay",
                 last=LAST, bars=True, root=VENDOR_STAGE2)
    with SC.cut(last=LAST, root=VENDOR_STAGE2) as cut_log:
        I_in = RS.inputs()
        L = I_in["L"]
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
        print(json.dumps({"identity": TASK, "holds": False, "why": f"search_cut problems: {problems}"}))
        return 1
    hist = DT.history_from_arrays(days, arrays)
    del arrays
    fees: dict[int, float] = {}

    def fee(s: int) -> float:
        if s not in fees:
            fees[s] = float(A.fee_by_stop(fcfg, (int(s),), tv)[int(s)])
        return fees[s]

    sp = SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=SP.DESIGN_WIDE)
    rsp = SP.route_space(SLOTS)
    base = design_point(sp)
    results: list[dict[str, Any]] = []
    for name, over in VARIANTS.items():
        try:
            d = variant(sp, base, over)
        except Exception as e:                                   # noqa: BLE001
            r = {"variant": name, "holds": False, "refused": f"{type(e).__name__}: {e}"[:300]}
            print(json.dumps(r, sort_keys=True), flush=True)
            results.append(r)
            continue
        results.extend(run_variant(name, d, rsp, hist, kinds, cal, fee, tv, float(cfg["slip_ticks"])))
    holds = bool(results) and all(r.get("holds") for r in results)
    vac = sorted({r["variant"] for r in results if r.get("vacuous")})
    verdict = "HOLDS" if holds else ("VACUOUS" if vac and not any(r.get("differing_lanes") or r.get("refused")
                                                                   for r in results) else "DIFFERS")
    print(json.dumps({"identity": "Q-238 widened fast path", "holds": holds, "verdict": verdict, "vacuous": vac,
                      "jobs": len(results), "compared_lanes": sum(int(r.get("compared_lanes", 0)) for r in results),
                      "seconds": round(time.perf_counter() - t0, 1)}, sort_keys=True), flush=True)
    return 0 if holds else 1


if __name__ == "__main__":
    raise SystemExit(main())

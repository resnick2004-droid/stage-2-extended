"""Q-223's real-bar identity (heavy; the lead runs it under `run.lock`, built and not run by Q-223): F-13's exact-bound
screen (`extended/survey_screen.py`) on the search years' bars, S-I1 and S-I3's real-bar part.

    python scripts/run_clean.py --name q223-screen-identity --hours 6 --mem-gb 3 --task Q-223 -- python identity/screen_identity.py
    python identity/screen_identity.py --preflight     # the refusals that need no bars, then exit (light)

**The pre-flight first** (Q-245 (d), E-325 (5)): `preflight` runs every refusal that needs no bars before the bars are
read -- S1 supplied, the survey's space, the declared designs drawn and each one's job built by F-13's runner
(`survey_runner.design_job`: its route, its firm levers mapped), the gate at the declared pair cap, the stop band read,
and the inputs on disk (`INPUTS`). A refusal prints one JSON line and exits 1 within seconds; `--preflight` stops
there either way.

**The designs** (declared here, before any run): `SAMPLE` points of F-13's declared space (`survey_parts.make_space`
at the draft's space parameters, `SPACE_PARAMS`) drawn by `search_space.Sampler` (Sobol) at the real-bar identities'
seed (`survey_seeds`' `survey_topstep_identity`, on a ledger of its own), and two **built to fire** from the first of them
(`fired_variants`): `wide_stops` (every on slot's S1 at its upper end: the widest stops, which since Q-264 (1) stand
aside above the stop band rather than trade outside it) and
`far_targets` (S2 at its upper end: targets far, trades reaching the 15:10 CT flatten). Nothing is chosen after a look.

**Per design** (`design_identity`), tolerance zero:
- **S-I1, the inputs hash-equal**: the screen's table (`survey_route.build` of the design's route, as a runner's
  `table_keys` reads it, `survey_screen.route_report`) and the runner's own (`survey_runner.prepare`'s table, the
  campaign's input) have one sha256 (`survey_screen.table_hash`); a design whose route gives no trade is a supply-0
  table on the screen's side, recorded with the runner's refusal (`prepare` refuses an empty table);
- the table keys on the search years and the gate's table verdict (`survey_parts.make_gate`'s `table`, the declared
  pair cap);
- **S-I3, where the screen drops** (`gate.table` refuses), the full route on every unit at the screen's size
  (`STRIDE`-th start, the seed indices `SEED_INDICES`, each start read at min(252, its sessions left) as the reading
  call reads it, `survey_runner.run_unit`'s race): every trade the unit
  takes is a row of that table (`taken_in_table`: the schedule bounds every unit, which is why a table key is every
  unit's), and on a supply-0 year none is taken. The per-unit gate keys themselves are the runner's survey call's to
  report (Q-234's reading call, `survey_reading.design_arm`); the survey refuses any run whose reported table keys
  differ from the screen's on one unit (S-I2, `survey._check_table`).
**The size** (the red team's m-6): E-326 (3)'s screen band, read from `survey_seeds` and never typed here -- its
coarsest screen, the fewest seed indices (`SCREEN_SEED_COUNT`'s low end, the coin role's screen indices
`screen_range`) at the widest stride (`SCREEN_STRIDE`'s high end), until F-13's pin fixes its own; S-I1's and S-I3's
verdicts are structural (a hash, a membership), so the size bounds only how many units are walked.
`holds` needs S-I1 on every design, at least one design dropped (else the check is vacuous and says so), at least one
design not dropped (a near miss read), and every unit of every dropped design inside its table.

Heavy: it reads the search years' bars inside `extended.search_cut`, after `search_cut.authorise`, and runs the race
on the dropped designs' units. Prints one JSON line; exits 0 when it holds, 1 otherwise. Writes no file. Its draws are
the real-bar identities' role's (`survey_seeds.identity_coin`: role and part SV-I checked before any draw; the red
team's m-5).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

LAST = "2023-12-29"
BLOCKS = (("2020-01-02", LAST),)
#: F-13's draft space parameters -- exactly its survey-spec block's `parts.space.params`, the resolution map and the stop
#: reference cited (the Q-264 red team's m-4; `tests/test_survey_screen.py` binds the two): so the identity draws from
#: the declared, bounded space, and refuses while the map's clean run is not cited
SPACE_PARAMS = {"slots": {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1},
                "sources": {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"],
                            "ny_pm": ["p14"]},
                "held": {"T7": "off", "A1": "steady", "A2": "steady", "S5": "mixed"}, "design_wide": ["S2"],
                "resolution": {"result": "results/f13_resolution_map.csv", "sha256": "7006e351e5145e34cfc82a7ce784e5193ed4a75bcabecf34f36e98be4d979d72"},
                "stops": {"result": "results/f13_stop_reference.csv", "sha256": "b26aeeac4bd87f12a81e34c66d9587148d5cef50807485fe2c706d316fa3838a"}}
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
PAIR_CAP = 0.05                                       # the draft's gate part parameter
SAMPLE = 16
from extended import survey_seeds as _SVS  # noqa: E402

#: the screen band's coarsest size (the module docstring, m-6), read from `survey_seeds`
STRIDE = int(_SVS.SCREEN_STRIDE[1])
SEED_INDICES = _SVS.screen_range(_SVS.SCREEN_SEED_COUNT[0])
#: each start's longest horizon, the reading call's (`survey_reading.YEAR`, H4-B's min(252, sessions left))
YEAR = 252
#: the inputs the run reads, checked present by the pre-flight (no bar is opened; the licensed data's junctions are
#: run_clean's to link)
INPUTS = ("results/h2_overnight_flags.csv", "config/calendar_early_closes.csv", "results/search_calendar.csv",
          "vendor/stage2/results/stop_band.csv")


def stop_band(root: Path) -> tuple[float, float]:
    """The Combine stop band (`vendor/stage2/results/stop_band.csv`, NQ, state combine: narrow and wide ticks), as
    H4's runner reads it (`scripts/h4_rebaseline.py` `_load_nq_stop_band`)."""
    import pandas as pd

    sb = pd.read_csv(root / "vendor" / "stage2" / "results" / "stop_band.csv")
    nq = sb[(sb["market"].astype(str) == "NQ") & (sb["state"].astype(str) == "combine")]
    if nq.empty:
        raise ValueError("stop_band.csv has no NQ combine row")
    return float(nq.iloc[0]["narrow_ticks"]), float(nq.iloc[0]["wide_ticks"])


def fired_variants(space: Any, design: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """The two designs built to fire (the module docstring), from `design`, each repaired by the space."""
    from extended import search_space as SS

    wide = dict(design)
    for d in space.dims:
        if d.lever == "S1" and d.slot is not None and design.get(SS.slot_dim(d.slot, "on")) == SS.ON:
            wide[d.name] = float(d.hi)
    far = dict(design)
    far["S2"] = float(space.dim("S2").hi)
    return {"wide_stops": space.repair(wide, [k for k in wide if wide[k] != design.get(k)]),
            "far_targets": space.repair(far, ["S2"])}


def taken_in_table(taken: Sequence[Mapping[str, Any]], table_keys: set[tuple[int, int]], start: int = 0
                   ) -> list[tuple[int, int]]:
    """The taken trades of one unit's log that are not rows of the table (by (day, index within the day), the facts'
    key; a log's `historical_day` counts from the unit's `start`, as `h4_audit` reads it); empty when the schedule
    bounds the unit."""
    out = []
    for r in taken:
        k = (int(start) + int(r["historical_day"]), int(r["trade_index"]))
        if k not in table_keys:
            out.append(k)
    return out


def design_identity(name: str, design: Mapping[str, Any], *, rspace: Any, hist: Any, cal: Any,
                    kinds: Mapping[str, str], news_windows: Callable[[int], Sequence[Any]],
                    fee_for_stop: Callable[[int], float], tick_value: float, market_entry_ticks: float,
                    base: Any, gate: Any, band: tuple[float, float] | None, blocks: Sequence[Sequence[str]] = BLOCKS,
                    source_params: Mapping[str, Mapping[str, Any]], side_rules: Mapping[str, Any] = SIDE_RULES,
                    stride: int = STRIDE, seed_indices: Sequence[int] = SEED_INDICES, horizon: int | None = None,
                    seed: int, part: int, screen_route: Callable[..., Any] | None = None) -> dict[str, Any]:
    """S-I1 and S-I3 on one design (the module docstring). `screen_route` stands in for the screen's route (a light
    test's planted defect); the runner's side is always `survey_runner`'s own."""
    import numpy as np

    from extended import survey_parts as SP
    from extended import survey_route as SR
    from extended import survey_runner as RN
    from extended import survey_screen as SCR

    rt = (screen_route or SR.route)(rspace, SP.expand(rspace, design), side_rules=side_rules,
                                    source_params=source_params)
    table = SR.build(rt, hist, cal=cal, day_kinds=kinds, news_windows=news_windows, fee_for_stop=fee_for_stop,
                     tick_value=tick_value, market_entry_ticks=market_entry_ticks)
    from extended import survey_reading as RD

    own = RD.table_band(table, rt) if band is None else band      # None: the design's own, checked apart (Q-264 m-3)
    rep = SCR.route_report(table, blocks, band=own)
    why = gate.table({k: np.array([float(rep.keys[k])]) for k in gate.table_keys})
    out: dict[str, Any] = {"design": name, "keys": dict(rep.keys), "dropped": bool(why), "reason": why or "",
                           "screen_trades": int(len(table.trades))}
    job = RN.design_job(dict(design), rspace, base=base, side_rules=side_rules, source_params=source_params)
    try:
        prep = RN.prepare(job, hist, cal=cal, day_kinds=kinds, news_windows=news_windows, fee_for_stop=fee_for_stop,
                          tick_value=tick_value, market_entry_ticks=market_entry_ticks)
    except RN.RunnerRefused as e:
        empty = not len(table.trades)
        out.update(s_i1=empty, runner_refused=str(e), s_i3=bool(empty and why), units=0, outside=[])
        return out
    runner_hash = SCR.table_hash(prep.table)
    out.update(s_i1=runner_hash == rep.trades_hash, screen_hash=rep.trades_hash, runner_hash=runner_hash)
    if not why:
        out.update(s_i3=None, units=0, outside=[])
        return out
    keys = set(prep.facts)
    years = {str(d)[:4] for d in prep.dates}
    empty_years = sorted(y for y in years if y not in {str(d)[:4] for d in prep.table.trades["date"].astype(str)})
    dates = list(prep.dates)
    cal_set = frozenset(date.fromisoformat(x) for x in dates)
    outside: list[Any] = []
    units = 0
    for start in range(0, len(dates), int(stride)):
        h = min(YEAR if horizon is None else int(horizon), len(dates) - start)
        if h <= 0:
            continue
        run = RN.run_unit(prep, start, list(seed_indices), h, seed=int(seed), part=int(part), history=0,
                          calendar=cal_set)
        units += len(seed_indices)
        bad = taken_in_table(run.taken, keys, start)
        bad += [(start + int(r["historical_day"]), int(r["trade_index"])) for r in run.taken
                if dates[start + int(r["historical_day"])][:4] in empty_years]
        if bad:
            outside.append({"start": start, "outside": bad[:5]})
    out.update(s_i3=not outside, units=units, outside=outside[:10], empty_years=empty_years)
    return out


def sample_designs(space: Any, n: int, seed: int, *, ledger: Any = None) -> list[dict[str, Any]]:
    """`n` Sobol points of the declared space at `seed`, on a ledger of their own (`survey_parts.reachability`'s
    draw); `ledger` a fresh `CellLedger` the caller keeps to count the draw's refusals (the same draw)."""
    from extended import search_space as SS

    proto = SS.Protocol("composite", BLOCKS, (0,), 0)
    reread = tuple(range(1, 1 + SS.MIN_REREAD_SEEDS))
    return SS.Sampler(space, seed=int(seed), method="sobol").survey(
        int(n), ledger=SS.CellLedger() if ledger is None else ledger, protocol=proto, reread_seeds=reread,
        declaration_sha256=SS.protocol_sha256(proto, reread))


def verdict(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """`holds` (the module docstring) and why not."""
    why = []
    if not all(r.get("s_i1") for r in rows):
        why.append("S-I1: a design's screen table is not the runner's")
    dropped = [r for r in rows if r.get("dropped")]
    if not dropped:
        why.append("vacuous: no declared design is dropped by the screen")
    if not any(not r.get("dropped") for r in rows):
        why.append("no declared design passes the screen (no near miss read)")
    if not all(r.get("s_i3") for r in dropped):
        why.append("S-I3: a unit of a dropped design took a trade outside its table")
    return {"holds": not why, "why": why}


def declared_designs(space: Any, seed: int) -> dict[str, dict[str, Any]]:
    """The declared designs (the module docstring): `SAMPLE` Sobol points at `seed` and the two built to fire."""
    designs = {f"sample_{i}": d for i, d in enumerate(sample_designs(space, SAMPLE, int(seed)))}
    designs.update(fired_variants(space, designs["sample_0"]))
    return designs


def preflight(root: Path = ROOT, side_rules: Mapping[str, Any] = SIDE_RULES) -> dict[str, Any]:
    """Every refusal that needs no bars (the module docstring), in order; `{"preflight": "Q-223", "holds": bool,
    "why": [...], ...}`."""
    from extended import lever_space as LS
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    t0 = time.perf_counter()
    out: dict[str, Any] = {"preflight": "Q-223", "holds": False, "why": []}

    def done() -> dict[str, Any]:
        out.update(holds=not out["why"], seconds=round(time.perf_counter() - t0, 1))
        return out

    try:
        LS.bounds("S1")
    except LS.LeverRefused as e:
        out["why"].append(f"REFUSED: S1 does not load in this checkout ({type(e).__name__}: {e}); results/s1_range.csv "
                          "is git-ignored (E-245): run_clean.py --supply puts S1's reading in place")
        return done()
    try:
        space = SP.make_space(**SPACE_PARAMS)
        seed, _ = SVS.identity_coin()
        designs = declared_designs(space, int(seed))
        base = RN.base_job(seed=int(seed), bankroll=1e6)
        SP.make_gate(pair_cap=PAIR_CAP)
    except Exception as e:                                   # noqa: BLE001 -- a refusal is reported, never passed
        out["why"].append(f"REFUSED: the space, the designs, the base job or the gate: {type(e).__name__}: {e}")
        return done()
    params = {"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}}
    for name, d in designs.items():
        try:
            RN.design_job(dict(d), SP.route_space(SP.slots_of(d)), base=base, side_rules=side_rules,
                          source_params=params)
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: design {name}: {type(e).__name__}: {e}"[:400])
    missing = [rel for rel in INPUTS if not (Path(root) / rel).is_file()]
    if missing:
        out["why"].append(f"REFUSED: inputs missing in this checkout: {missing}")
    else:
        try:
            stop_band(Path(root))
        except Exception as e:                               # noqa: BLE001
            out["why"].append(f"REFUSED: the stop band: {type(e).__name__}: {e}")
    out["designs"] = len(designs)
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
    from extended import VENDOR_STAGE2, use_vendored_stage2
    from extended import day_calendar as DC
    from extended import design_trades as DT
    from extended import h4_audit as HA
    from extended import search_cut as SC
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import three_way_firm as TF
    from extended import walker as W

    use_vendored_stage2()
    import atlas_a3 as A
    import rc_screen as RS

    cal = DC.load_sources(flags=ROOT / "results" / "h2_overnight_flags.csv", manifest=TF.MANIFEST,
                          calendar=ROOT / "config" / "calendar_early_closes.csv")
    SC.authorise(purpose="screen_identity", declaration=None,
                 what="Q-223 identity: the exact-bound screen's table against the runner's on the search years",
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
        print(json.dumps({"identity": "Q-223", "holds": False, "why": f"search_cut problems: {problems}"}))
        return 1
    hist = DT.history_from_arrays(days, arrays)
    del arrays
    space = SP.make_space(**SPACE_PARAMS)
    seed, part = SVS.identity_coin()                       # m-5: the real-bar identities' role, part SV-I
    designs = declared_designs(space, int(seed))           # the pre-flight's own designs, drawn the same way
    fees: dict[int, float] = {}

    def fee(s: int) -> float:
        if s not in fees:
            fees[s] = float(A.fee_by_stop(fcfg, (int(s),), tv)[int(s)])
        return fees[s]

    base = RN.base_job(seed=int(seed), bankroll=1e6)
    gate = SP.make_gate(pair_cap=PAIR_CAP)
    band = None                                             # each design's own band (Q-264 round 2)
    rows = []
    for name, d in designs.items():
        rspace = SP.route_space(SP.slots_of(d))
        rows.append(design_identity(name, d, rspace=rspace, hist=hist, cal=cal, kinds=kinds,
                                    news_windows=lambda i: (), fee_for_stop=fee, tick_value=tv,
                                    market_entry_ticks=float(cfg["slip_ticks"]), base=base, gate=gate, band=band,
                                    source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}},
                                    seed=int(seed), part=int(part)))
    v = verdict(rows)
    print(json.dumps({"identity": "Q-223 exact-bound screen", **v, "designs": rows,
                      "band": "each design's own (Q-264 round 2)",
                      "seconds": round(time.perf_counter() - t0, 1), "tolerance": 0}, sort_keys=True, default=str))
    return 0 if v["holds"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

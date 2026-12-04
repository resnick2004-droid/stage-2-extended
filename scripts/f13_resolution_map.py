"""Q-264 (the lead's ruling, E-row of the merge): F-13's resolution map -- the joint region k <= k*(w) per session --
on the **search years only** (2020-01-02 to 2023-12-29), from the route's own table, no coin, no account, no
evaluation outcome. The rule is `extended/resolution_range.py`'s (its Q-264 block), fixed before any run.

    python scripts/run_clean.py --name q264-resolution-map --new --task Q-264 --hours 1.5 --mem-gb 3 \
        --supply <s1_range's commit>=<the main tree>/results/s1_range.csv -- python scripts/f13_resolution_map.py
    python scripts/f13_resolution_map.py --results-dir <a folder outside results/>     # a diagnostic: no clean run
    python scripts/f13_resolution_map.py --results-dir D --gate 64 --diag-out D [--s1 F] [--budget-s S]
                                                               # and the region's diagnostics, within S seconds
    python scripts/f13_resolution_map.py --gate 64 --diag-out D --region-from M [--s1 F] [--budget-s S]
                                                               # the diagnostics on a map already computed (M)

**Heavy** (the search years' bars through `survey_reading.load_world`): under the run lock, one at a time, one BLAS
thread. **The inputs**: the draft's survey-spec block (its `space` part's parameters, the `resolution` key set aside:
the map is read on the box the map narrows; the runner's side rules and RL3's parameters), S1's reading
(`results/s1_range.csv` through `s1_range.load_range`, its pinned sha256), the stop caps (`lever_space.stop_caps`: the
map reads the reference cell's route at the caps alone, `survey_route.at_caps` -- Q-264 round 2, each design's band is
its own and binds through its own stand-asides), the gate's line (`t7_forecast.admission_line`). The reference cell's other levers are the
first Sobol point of the box at the pilot's seed (`f13_pilot.designs`; they do not reach the route's table) and the
world's coin role the pilot's (no coin is drawn).

**Identities, each refusing (exit 4, nothing written)**: the caps' k range on the route's population of days is the
loaded S1 range, every S1 session (`resolution_range.caps_ranges`); every reference cell is one P-14 component; the
written frame reads back as the region computed (`resolution_range.region_of`).

**Writes two results** (Q-264 round 5), each with its manifest through `extended.results` (no seed: nothing is
drawn): `results/f13_stop_reference.csv` (`resolution_range.StopReference.frame`: per S1 session and search-year day,
the route's trailing range T(d) in ticks, blank where undefined -- the pinned input of the risk bound, read back and
held equal to what was computed before it is reported written) and `results/f13_resolution_map.csv` (sections `caps_k`, `range_k`, `grid`, `ceiling`: k, w, counts of trades
and of flattened trades, the gate's unresolved share, the ceilings and their envelope -- no price, no outcome) with
its manifest through `extended.results` (no seed: nothing is drawn). Prints the stages and, per session, whether it
is feasible; the ceilings themselves are in the file. The declaration then cites the file's raw sha256 in the space
part's `resolution` parameter (`survey_parts.make_space`).

**`--gate N`** (a diagnostic, Q-264's bounded probe; never with the registered run): the region's space
(`resolution_range.resolved_space`), the share of the box's first `KEPT_N` Sobol points (at the pilot's seed, no bars)
it admits, and the declared gate's table verdict (`survey_parts.make_gate`'s `table`, the block's pair cap) on the
region's first N Sobol points at the pilot's seed, each design's table built as the runner builds it and read against
its own band (`survey_route.RouteTrades.band`) -- into
`q264_gate.json` under `--diag-out` (refused under a results folder). Table keys and reasons only. Round 3: the region
is drawn directly (the resolved space's dependent bounds), and the draw's own ledger is kept -- every cell proposed,
its refusal class counted (`sampling`), the `resolution` guard's count beside (it must be 0) -- and each design's
table-gate reason. **`--region-from M`** (a diagnostic only) reads the region from a map file already written by this
script (`resolution_range.region_of` recomputes its ceilings and refuses a frame that disagrees; its raw sha256 is
logged and recorded) instead of computing it again, and writes no map. Round 4: the region's space carries the risk
bound (`resolution_range.StopReference` of the world's search-year trailing ranges); each design records its S3, S4
and s_ref, the guard `risk_bound`'s count is recorded beside, and `above_band` stand-asides are counted apart.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (ROOT, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

TASK = "Q-264"
NAME = "f13_resolution_map"
STOPS_NAME = "f13_stop_reference"
KEPT_N = 1024


def _log(**kw) -> None:
    print(json.dumps(kw, sort_keys=True, default=str), flush=True)


def setup() -> dict:
    """The box (the space part's parameters without `resolution`), the runner and schedule builder at the pilot's
    role, the gate's line, S1's reading -- everything that needs no bar."""
    import f13_pilot as FP
    from extended import lever_space as LS
    from extended import s1_range as S1R
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import t7_forecast as T7
    from extended import walker as W

    b = FP.block()
    parts = b["parts"]
    params = {k: v for k, v in parts["space"]["params"].items() if k not in ("resolution", "stops")}
    space = SP.make_space(**params)
    runner = SP.make_runner(coin_role=SVS.PILOT_ROLE, side_rules=dict(parts["runner"]["params"]["side_rules"]),
                            source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    seed, _ = SVS.pilot_coin()
    got = S1R.load_range(LS.S1_PATH, caps=LS.stop_caps())
    line, _ = T7.admission_line()
    return {"block": b, "space": space, "params": params, "runner": runner, "build": SP.make_schedule(),
            "seed": int(seed), "s1": got, "line": float(line), "share": float(S1R.SHARE),
            "base": FP.designs(space, int(seed), 1)[0], "protocol": FP.protocols(b, 8)["screen"]}


def load(env: dict) -> None:
    from extended import survey_reading as RD
    from extended import survey_route as SR
    from extended import survey_seeds as SVS

    if env.get("world") is not None:
        return
    t0 = time.perf_counter()
    w = RD.load_world(coin_role=SVS.PILOT_ROLE)
    env["runner"].world = w
    env["world"] = w
    env["trail"] = SR.trailing(w.hist, day_kinds=w.day_kinds, cal=w.cal)
    _log(stage="world", seconds=round(time.perf_counter() - t0, 1), days=len(w.hist))


def route_of(env: dict):
    w, rn = env["world"], env["runner"]

    def fn(design):
        return rn.job(env["build"](dict(design)), w.base).route
    return fn


def compute(env: dict):
    """(frame, region): `resolution_range.compute_map` on the world, the box and the runner's route."""
    from extended import resolution_range as RES
    from extended import survey_screen as SCR

    load(env)
    w = env["world"]
    years = SCR.search_years(env["protocol"].blocks)
    t0 = time.perf_counter()
    frame, region = RES.compute_map(
        env["space"], route_of=route_of(env), base=env["base"], hist=w.hist, cal=w.cal, day_kinds=w.day_kinds,
        news_windows=w.news_windows, fee_for_stop=w.fee_for_stop, tick_value=w.tick_value,
        market_entry_ticks=w.market_entry_ticks, trail=env["trail"], file_ranges=env["s1"]["by_session"],
        share=env["share"], line=env["line"], years=years, log=_log)
    again = RES.region_of(frame, env["line"])
    if again != region:
        raise RES.RangeRefused("REFUSED: the frame does not read back as the region computed")
    _log(stage="map", seconds=round(time.perf_counter() - t0, 1),
         feasible={s: region.feasible(s) for s in region.boxes})
    return frame, region


def parameters(env: dict) -> dict:
    from extended import lever_space as LS
    from extended import resolution_range as RES

    return {"task": TASK, "line": env["line"], "share": env["share"], "w_points": RES.W_POINTS,
            "k_points": RES.MAP_K_POINTS, "cell": [RES.MAP_SOURCE, RES.MAP_ENTRY, RES.MAP_LATENCY],
            "space_params": env["params"], "s1_sha256": env["s1"]["sha256"],
            "band": "the caps alone (survey_route.at_caps; Q-264 round 2: each design's band is its own)",
            "caps": {k: LS.stop_caps()[k] for k in ("floor_ticks", "cap_ticks")}, "seed_role": "survey_topstep_pilot",
            "years": list(env["protocol"].blocks)}


def gate(env: dict, region, n: int, out: Path, deadline: float | None = None) -> dict:
    """The diagnostic (the module docstring's `--gate`); with `deadline` (a `time.perf_counter` value) it stops drawing
    designs once the deadline is passed and records how many it read (`read`), never more than `n`."""
    from collections import Counter

    import numpy as np

    import f13_pilot as FP
    from extended import resolution_range as RES
    from extended import search_space as SS
    from extended import survey_parts as SP
    from extended import survey_route as SR
    from extended import survey_screen as SCR

    w, rn = env["world"], env["runner"]
    ref = RES.StopReference(w.hist.days, env["trail"])                     # round 4: the search years' trailing ranges
    old, nar = env["space"], RES.resolved_space(env["space"], region, ref)
    kept, of = RES.kept_share(old, nar, FP.designs(old, env["seed"], KEPT_N))
    _log(stage="kept", kept=kept, of=of)
    g = SP.make_gate(pair_cap=float(env["block"]["parts"]["gate"]["params"]["pair_cap"]))
    years = SCR.search_years(env["protocol"].blocks)
    rec, tally = [], Counter()
    sys.path.insert(0, str(ROOT / "identity"))
    import screen_identity as SI

    led = SS.CellLedger()
    try:
        cands = SI.sample_designs(nar, n, env["seed"], ledger=led)        # f13_pilot.designs' draw, its ledger kept
        err = None
    except SS.SpaceRefused as e:
        cands, err = [], str(e)
    sampling = led.counts()
    sampling = {k: sampling[k] for k in ("cells", "proposed", "refused", "by_class")}
    _log(stage="sampling", **sampling)
    stopped = False
    for i, d in enumerate(cands):
        if deadline is not None and time.perf_counter() > deadline:
            stopped = True
            break
        t0 = time.perf_counter()
        job = rn.job(env["build"](dict(d)), w.base)
        rt = SR.build(job.route, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                      fee_for_stop=w.fee_for_stop, tick_value=w.tick_value, market_entry_ticks=w.market_entry_ticks,
                      trail=env["trail"])
        from extended import survey_reading as RD

        keys = SCR.route_table_keys(rt, years=years, band=RD.table_band(rt, job.route))     # checked apart (m-3)
        why = g.table({k: np.array([float(keys[k])]) for k in g.table_keys})
        tally[(why or "PASS").split(":")[0].split(" ")[0]] += 1
        rec.append({"i": i, "design_id": SS.design_id(dict(d)), "keys": keys, "why": why, "band": list(rt.band),
                    "w": d.get("S2"), "S3": d.get("S3"), "S4": d.get("S4"),
                    "s_ref": ref.s_ref(RES._components(
                        [(SS.slot_dim(sl.name, "on"), sl.session, SS.slot_dim(sl.name, "S1")) for sl in nar.slots],
                        d)),
                    "on": [sl.session for sl in nar.slots if d.get(SS.slot_dim(sl.name, "on")) == SS.ON],
                    "aside": {r: sum(c["stand_aside"][r] for c in rt.counts.values()) for r in SR.STAND_ASIDE},
                    "build_s": round(time.perf_counter() - t0, 1)})
        _log(stage="gate", i=i, why=why, keys=keys, band=list(rt.band))
    res = {"task": TASK, "kept": kept, "kept_of": of, "gate_n": n, "read": len(rec), "stopped_at_deadline": stopped,
           "sampling_error": err, "sampling": sampling,
           "resolution_fired": int(sampling["by_class"].get(RES.REFUSAL_CLASS, 0)),
           "risk_bound_fired": int(sampling["by_class"].get(RES.BOUND_CLASS, 0)), "tally": dict(tally),
           "above_band": {"days": sum(r["aside"].get("above_band", 0) for r in rec),
                          "designs": sum(r["aside"].get("above_band", 0) > 0 for r in rec)},
           "passed": int(tally.get("PASS", 0)), "gate": rec,
           "feasible": {s: region.feasible(s) for s in region.boxes}}
    (out / "q264_gate.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    _log(stage="gate-done", kept=kept, kept_of=of, tally=dict(tally), sampling_error=err)
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results-dir", type=Path, default=None, help="default: this tree's results/ (a clean run only)")
    ap.add_argument("--gate", type=int, default=0, help="the diagnostic's Sobol points (0: none)")
    ap.add_argument("--diag-out", type=Path, default=None, help="the diagnostic's folder, outside every results/")
    ap.add_argument("--s1", type=Path, default=None, help="a diagnostic only: S1's verified file read in place")
    ap.add_argument("--budget-s", type=float, default=None,
                    help="the diagnostic's wall-clock budget from the start (the gate stops drawing past it)")
    ap.add_argument("--region-from", type=Path, default=None,
                    help="a diagnostic only: the region from a map file this script wrote (no map computed or written)")
    a = ap.parse_args(argv)
    if a.region_from is not None and (not a.gate or a.diag_out is None or a.results_dir is not None):
        ap.error("--region-from is for the gate's diagnostic: --gate and --diag-out, and no --results-dir")
    if a.s1 is not None:
        if a.results_dir is None and a.region_from is None:
            ap.error("--s1 is for a diagnostic: the registered run reads its supplied results/s1_range.csv")
        from extended import lever_space as LS

        LS.S1_PATH = Path(a.s1)
    if a.gate and (a.diag_out is None or "results" in a.diag_out.resolve().parts
                   or (a.results_dir is None and a.region_from is None)):
        ap.error("--gate is a diagnostic: it needs --diag-out and --results-dir outside every results folder")
    from extended import results as XR
    from extended import resolution_range as RES
    from extended import s1_range as S1R

    t0 = time.perf_counter()
    if a.region_from is not None:
        import hashlib
        import io

        import pandas as pd

        try:
            env = setup()
            raw = Path(a.region_from).read_bytes()
            region = RES.region_of(pd.read_csv(io.BytesIO(raw)), env["line"])
        except (RES.RangeRefused, S1R.RangeRefused, S1R.NotRead) as e:
            print(f"REFUSED: {e}", flush=True)
            return 4
        _log(stage="region-from", path=str(a.region_from), sha256=hashlib.sha256(raw).hexdigest(),
             feasible={s: region.feasible(s) for s in region.boxes},
             w_max={s: region.w_max(s) for s in region.boxes})
        load(env)
        a.diag_out.mkdir(parents=True, exist_ok=True)
        gate(env, region, int(a.gate), a.diag_out, deadline=None if a.budget_s is None else t0 + float(a.budget_s))
        return 0
    try:
        env = setup()
        frame, _ = compute(env)
    except (RES.RangeRefused, S1R.RangeRefused, S1R.NotRead) as e:
        print(f"REFUSED: {e}", flush=True)
        return 4
    import hashlib

    w = env["world"]
    ref = RES.StopReference(w.hist.days, env["trail"])
    spaths = XR.write_result(ref.frame(), STOPS_NAME, script=RES.SCRIPT, seed=None, require_seed=False,
                             parameters={**parameters(env), "unit": "ticks", "days": len(ref.days),
                                         "sessions": list(ref.trail)},
                             results_dir=a.results_dir, exploratory=False, variant_count=1,
                             description=("Q-264 round 5: F-13's stop reference -- per S1 session and search-year day, "
                                          "the route's trailing range T(d) in ticks (survey_route.trailing), blank "
                                          "where undefined; the risk bound's pinned input; no price level, but a licensed "
                                          "derivative (E-245): kept local, git-ignored, cited by sha256"))
    raw = Path(spaths[0]).read_bytes()
    try:
        RES.check_stop_identity(RES.StopReference.from_csv(raw), w.hist.days, env["trail"])
    except RES.RangeRefused as e:
        print(f"REFUSED: the written stop reference does not read back: {e}", flush=True)
        return 4
    _log(stage="written", path=str(spaths[0]), sha256=hashlib.sha256(raw).hexdigest(),
         seconds=round(time.perf_counter() - t0, 1))
    paths = XR.write_result(frame, NAME, script=RES.SCRIPT, seed=None, require_seed=False, parameters=parameters(env),
                            results_dir=a.results_dir, exploratory=False, variant_count=1,
                            description=("Q-264: F-13's resolution map -- per session the S1 box (the file's range, the "
                                         "caps' k range), the reference cell's unresolved share at the caps alone on "
                                         "a k x w grid on the search years, the ceilings and their envelope k*(w); "
                                         "counts, shares and k only"))
    _log(stage="written", path=str(paths[0]), seconds=round(time.perf_counter() - t0, 1))
    if a.gate:
        a.diag_out.mkdir(parents=True, exist_ok=True)
        gate(env, RES.region_of(frame, env["line"]), int(a.gate), a.diag_out,
             deadline=None if a.budget_s is None else t0 + float(a.budget_s))
    return 0


if __name__ == "__main__":
    sys.exit(main())

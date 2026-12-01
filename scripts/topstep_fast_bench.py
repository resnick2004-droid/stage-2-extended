"""Q-237 step (a): the vectorised Topstep prototype's rate against TB's on the synthetic Topstep fixtures
(`tests/topstep_fast_fixture.py`), with the lane-for-lane comparison on the same lanes. Synthetic only: no bar, no
result file; prints one JSON line a measurement (the hand-back reads them). Heavy by its length: run under the run
lock (skill `run-lock`), one BLAS thread.

    python scripts/topstep_fast_bench.py [--lanes 300] [--scale 1000]

Measured per (variant, horizon): TB's and the prototype's wall seconds on the same lanes, in microseconds a
lane-session (lanes x horizon) and a lane-trade (the trades the race booked or refused, TB's log rows), the
prototype's time by stage, and the comparison's differing lanes by branch. `--scale`: the prototype alone at more
lanes (its rate as the lane count grows; TB's is linear in lanes, SPEED_PROFILE Part 1).

**A named exemption, limited to synthetic fixtures** (E-323, the lead's ruling on B-1's open point;
`extended/topstep_audit.py`'s `bench_admits`): the fast path runs here outside an `Audit` only on the fixtures'
jobs -- the coin field the tests' issued role in the tests' part, and no module that builds a job from bars imported in
the process. Any other job is refused at run time.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))

import topstep_fast_checks as CK  # noqa: E402  (puts the vendored engine on the path)
import topstep_fast_fixture as FX  # noqa: E402
from extended import topstep_fast as TF2  # noqa: E402


def _peak_mb() -> float | None:
    try:
        from extended import procmem

        return round(float(procmem.working_set_mb(peak=True)), 1)
    except Exception:                                             # noqa: BLE001 -- a measurement beside, never deciding
        return None


def measured(r: dict) -> dict:
    ls, lt = r["lane_sessions"], max(1, r["lane_trades_tb"])
    return {"variant": r["variant"], "horizon": r["horizon"], "lanes": r["lanes"], "diff_lanes": r["diff_lanes"],
            "diff_by_branch": r["diff_by_branch"], "examples": r["examples"][:2],
            "tb_s": r["tb_seconds"], "fast_s": r["fast_seconds"],
            "tb_us_lane_session": round(r["tb_seconds"] / ls * 1e6, 2),
            "fast_us_lane_session": round(r["fast_seconds"] / ls * 1e6, 2),
            "tb_us_lane_trade": round(r["tb_seconds"] / lt * 1e6, 2),
            "fast_us_lane_trade": round(r["fast_seconds"] / lt * 1e6, 2),
            "trades_per_lane_session": round(lt / ls, 3), "speedup": round(r["tb_seconds"] / r["fast_seconds"], 2),
            "fast_stages_s": r["timers_fast"], "branches_tb": r["branches_tb"], "peak_mb": _peak_mb()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", type=int, default=300)
    ap.add_argument("--scale", type=int, default=1000)
    ap.add_argument("--variants", default="base,race,table")
    ap.add_argument("--kernel", default="numpy", choices=("numpy", "numba"))
    ap.add_argument("--fast-only", action="store_true", help="the prototype alone (its own process's peak memory)")
    ap.add_argument("--horizons", default="63,252", help="the horizons, in sessions")
    a = ap.parse_args()
    hs = tuple(int(x) for x in a.horizons.split(",") if x)
    t0 = time.perf_counter()
    if a.kernel == "numba":                       # compile before any timing (one small run of every variant)
        for v in a.variants.split(","):
            b_, a_, f_ = FX.job(v)
            TF2.simulate(b_, a_, f_, 0, range(2), 5, seed=FX.SEED, part=FX.PART, history=0, kernel="numba")
        print(json.dumps({"warmup_s": round(time.perf_counter() - t0, 2), "peak_mb": _peak_mb()}), flush=True)
    if not a.fast_only:
        for v in a.variants.split(","):
            for h in hs:
                r = measured(CK.compare(v, 0, h, a.lanes, kernel=a.kernel))
                r["kernel"] = a.kernel
                print(json.dumps(r), flush=True)
    for v in (a.variants.split(",") if a.fast_only else (["base"] if a.scale else [])):
        blocks, args, facts = FX.job(v)
        for lanes, h in [(n_, h_) for n_ in (a.lanes, a.scale) for h_ in hs]:
            t = time.perf_counter()
            r = TF2.simulate(blocks, args, facts, 0, range(lanes), h, seed=FX.SEED, part=FX.PART, history=0,
                             kernel=a.kernel)
            s = time.perf_counter() - t
            print(json.dumps({"variant": v, "kernel": a.kernel, "scale_lanes": lanes, "horizon": h,
                              "fast_s": round(s, 3),
                              "fast_us_lane_session": round(s / (lanes * h) * 1e6, 2),
                              "fast_us_lane_trade": round(s / max(1, r.lane_trades) * 1e6, 2),
                              "lane_trades": r.lane_trades, "stages_s": {k: round(x, 3) for k, x in r.timers.items()},
                              "peak_mb": _peak_mb()}), flush=True)
    print(json.dumps({"EXIT": 0, "wall_s": round(time.perf_counter() - t0, 1)}), flush=True)


if __name__ == "__main__":
    main()

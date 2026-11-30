"""Q-237 step (b) item 4 (E-319 (2)(b), E-320 (3), (5)): the vectorised Topstep path's identity to TB **on the
registered jobs**, path for path at tolerance zero, and the real mix's price. Heavy (it builds H4's registered jobs
from the search years' bars): run under the run lock, one BLAS thread a process, watched to its exit. Writes no
result file: one JSON line a measurement on stdout (the log); nothing under `results/`.

    python scripts/topstep_fast_identity.py [--baselines p14,p15,p16,naive_coin] [--kernel numba] [--workers 1]

**The jobs** are H4-B's (`scripts/h4_rebaseline.py`'s `build_bundle`: P-14, P-15, P-16 and the naive coin, each its
registered job's blocks, arguments and trade facts, cut at the search years' last day `W42.SEARCH_LAST`), read on
H4-B's own coin field (role `h4b_coins`, part H4-B, history 0) with H4-B's keywords (`block_sessions`, `dates`, the
search calendar), every race arm of `ARM_SPECS` (`off`, `worse_1`, `missed_0.1`). H4-B's `off_as_walked` arm is the
as-walked reading, which the fast path refuses by name (`tb.outcome`): it is listed, not run.

**The sample** (declared here, before the run): the starts are the first session of each calendar month of the job's
dates; at each, the seed indices c in 0 .. `h4_audit.H4_J` - 1 whose H4 audit-sample uniform
(`h4_audit.sample_uniform(start, c)`: role `h4_sample`, part H4-U, history 0 -- H4's own audit-sample draw, its 1 %
units at these starts among them) lies below `SHARE` -- a declared role's own declared draw: no new literal seed, and
neither H3's nor H3-D's roles. (The 1 % sample over every start was costed first: about one unit a start, so the fast path's
per-call cost -- each trade's key derivation, which amortises only across lanes -- made it several hours a job; a
month's first start with an eighth of the seeds keeps the calendar's span and H4's units, at a fraction of the calls.)
Every sampled unit is run on TB and on the fast path at the start's horizon `min(JM.YEAR, sessions left)`, all its
sampled seed indices in one call of each, and compared lane for lane at tolerance zero
(`topstep_audit.first_difference`: every trade, every account's record, the path's totals, the trades a day and the
cash series).

**The real mix's price** (a worktree measurement, labelled so in every line): the trades' laws among the sampled
units (the share of race, walk and move trades -- the mix, never an outcome), TB's seconds a lane-session and a
lane-trade on them, and the fast path's at H4-B's width (`H4_J` lanes) on the first start of each search year, arm
`off` -- its rate a lane-session and a lane-trade at that width, the trades' laws there too. Peak working set by
process (`extended.procmem`), each worker's own (E-320 (4)).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

LABEL = "worktree measurement (Q-237 step (b), not a result; re-measured from a clean run before any figure is cited)"
BASELINES = ("p14", "p15", "p16", "naive_coin")
#: the declared share of seed indices at each sampled start (H4's audit-sample uniform below it)
SHARE = 0.125


def _peak_mb() -> float | None:
    try:
        from extended import procmem

        return round(float(procmem.working_set_mb(peak=True)), 1)
    except Exception:                                             # noqa: BLE001 -- a measurement beside, never deciding
        return None


def _emit(d: dict) -> None:
    print(json.dumps({"label": LABEL, "pid": os.getpid(), **d}, default=str), flush=True)


def _law_counts(lanes: list) -> dict:
    out: dict = {}
    for ln in lanes:
        for r in ln["trades"]:
            out[r[6]] = out.get(r[6], 0) + 1
    return out


def run_baseline(name: str, kernel: str, arms_wanted: tuple[str, ...], *, bundle=None, coin_role: str = "h4b_coins",
                 coin_part: str = "H4-B", dated: bool = True, max_starts: int | None = None) -> dict:
    """One registered job: its identity on H4's audit sample, then the fast path's rate at H4-B's width. `bundle`,
    `coin_role`, `coin_part`, `dated` and `max_starts` are the light test's hooks only (a synthetic bundle under the
    tests' role, undated, a few starts); the run itself takes none of them."""
    import h4_rebaseline as H4R

    from extended import h4_audit as HA
    from extended import journey_measures as JM
    from extended import three_way_baseline as TB
    from extended import three_way_seeds as S
    from extended import topstep_audit as TA
    from extended import topstep_fast as TF2

    t_all = time.perf_counter()
    arms = {a[0]: a[3] for a in H4R.ARM_SPECS if a[2] == "race" and a[0] in arms_wanted}
    not_run = [a[0] for a in H4R.ARM_SPECS if a[2] != "race"]
    t0 = time.perf_counter()
    bundle = H4R.build_bundle(name) if bundle is None else bundle
    build_s = time.perf_counter() - t0
    dates = tuple(bundle.dates)
    n_sess = len(dates)
    cal = frozenset(date.fromisoformat(d) for d in dates)
    coin, part = S.issue(coin_role), S.PARTS[coin_part]
    smp, smp_part = S.issue("h4_sample"), S.PARTS["H4-U"]
    _emit({"baseline": name, "stage": "built", "sessions": n_sess, "build_s": round(build_s, 1), "peak_mb": _peak_mb(),
           "arms": sorted(arms), "arms_refused_by_name": not_run, "kernel": kernel})
    kw = dict(seed=coin, part=part, history=0, block_sessions=n_sess, dates=dates if dated else None,
              calendar=cal if dated else None)
    # the coverage on the real job: the fast path refuses anything outside it, by name, before it runs
    try:
        TF2.simulate(bundle.blocks, bundle.args, bundle.facts, 0, [0], 1, kernel=kernel, **kw)
    except TF2.Refused as e:
        _emit({"baseline": name, "stage": "REFUSED", "detail": str(e)})
        return {"baseline": name, "refused": str(e)}
    n_starts = n_sess if max_starts is None else min(n_sess, int(max_starts))
    month_firsts, seen_m = [], set()
    for i, d in enumerate(dates[:n_starts]):
        if d[:7] not in seen_m:
            seen_m.add(d[:7])
            month_firsts.append(i)
    units = {s: [c for c in range(HA.H4_J) if HA.sample_uniform(s, c, seed=smp, part=smp_part) < SHARE]
             for s in month_firsts}
    n_units = sum(len(v) for v in units.values())
    _emit({"baseline": name, "stage": "sample", "units": n_units, "starts_with_units": sum(1 for v in units.values() if v)})
    tot = {"compared": 0, "differ": 0, "tb_s": 0.0, "fast_s": 0.0, "lane_sessions": 0, "lane_trades": 0}
    by_branch: dict = {}
    examples: list = []
    laws: dict = {}
    for k_s, (s, seeds) in enumerate(units.items()):
        if not seeds:
            continue
        obs = min(JM.YEAR, n_sess - s)
        for arm_name, spec in arms.items():
            t0 = time.perf_counter()
            rec = TB.simulate(bundle.blocks, bundle.args, bundle.facts, s, seeds, obs, arm=spec, outcome="race",
                              keep_paths=True, log=True, **kw)
            tb_s = time.perf_counter() - t0
            t0 = time.perf_counter()
            fast = TF2.simulate(bundle.blocks, bundle.args, bundle.facts, s, seeds, obs, arm=spec, log=True,
                                kernel=kernel, **kw)
            fast_s = time.perf_counter() - t0
            theirs = [TA.tb_lane(p, lg) for p, lg in zip(rec.paths, rec.logs)]
            for j, (m, t) in enumerate(zip(fast.lanes, theirs)):
                d = TA.first_difference(m, t)
                tot["compared"] += 1
                if d is not None:
                    tot["differ"] += 1
                    by_branch[d[0]] = by_branch.get(d[0], 0) + 1
                    if len(examples) < 5:
                        examples.append({"start": s, "seed": seeds[j], "arm": arm_name, "branch": d[0],
                                         "detail": d[1][:300]})
            for k, v in _law_counts(theirs).items():
                laws[k] = laws.get(k, 0) + v
            tot["tb_s"] += tb_s
            tot["fast_s"] += fast_s
            tot["lane_sessions"] += len(seeds) * obs
            tot["lane_trades"] += sum(len(t["trades"]) for t in theirs)
        if k_s % 6 == 0:
            _emit({"baseline": name, "stage": "progress", "start": s, "of": n_sess, **{k: (round(v, 1)
                   if isinstance(v, float) else v) for k, v in tot.items()}, "peak_mb": _peak_mb()})
    booked = sum(v for k, v in laws.items() if k in ("race", "walk", "move"))
    identity = {"baseline": name, "stage": "identity", "compared_lanes": tot["compared"], "differing_lanes": tot["differ"],
                "diff_by_branch": by_branch, "examples": examples, "tolerance": 0,
                "laws_sampled": laws,
                "share_move": round(laws.get("move", 0) / booked, 4) if booked else None,
                "share_walk": round(laws.get("walk", 0) / booked, 4) if booked else None,
                "share_race": round(laws.get("race", 0) / booked, 4) if booked else None,
                "tb_us_lane_session": round(tot["tb_s"] / max(1, tot["lane_sessions"]) * 1e6, 1),
                "tb_us_lane_trade": round(tot["tb_s"] / max(1, tot["lane_trades"]) * 1e6, 1),
                "trades_per_lane_session": round(tot["lane_trades"] / max(1, tot["lane_sessions"]), 4),
                "fast_s_on_sample": round(tot["fast_s"], 1), "tb_s_on_sample": round(tot["tb_s"], 1),
                "peak_mb": _peak_mb()}
    _emit(identity)
    # the fast path's rate at H4-B's width: every seed index, the first start of each search year, arm off
    firsts, seen = [], set()
    for i, d in enumerate(dates):
        if d[:4] not in seen:
            seen.add(d[:4])
            firsts.append(i)
    rate = {"lane_sessions": 0, "lane_trades": 0, "fast_s": 0.0}
    laws_w: dict = {}
    off = dict((a[0], a[3]) for a in H4R.ARM_SPECS)["off"]
    for s in firsts[:len(firsts) if max_starts is None else 1]:
        obs = min(JM.YEAR, n_sess - s)
        t0 = time.perf_counter()
        fast = TF2.simulate(bundle.blocks, bundle.args, bundle.facts, s, range(HA.H4_J), obs, arm=off, log=True,
                            kernel=kernel, **kw)
        rate["fast_s"] += time.perf_counter() - t0
        rate["lane_sessions"] += HA.H4_J * obs
        rate["lane_trades"] += fast.lane_trades
        for k, v in _law_counts(fast.lanes).items():
            laws_w[k] = laws_w.get(k, 0) + v
    booked_w = sum(v for k, v in laws_w.items() if k in ("race", "walk", "move"))
    price = {"baseline": name, "stage": "rate", "lanes": HA.H4_J, "starts": firsts, "kernel": kernel,
             "fast_us_lane_session": round(rate["fast_s"] / max(1, rate["lane_sessions"]) * 1e6, 2),
             "fast_us_lane_trade": round(rate["fast_s"] / max(1, rate["lane_trades"]) * 1e6, 2),
             "trades_per_lane_session": round(rate["lane_trades"] / max(1, rate["lane_sessions"]), 4),
             "share_move": round(laws_w.get("move", 0) / booked_w, 4) if booked_w else None,
             "share_walk": round(laws_w.get("walk", 0) / booked_w, 4) if booked_w else None,
             "share_race": round(laws_w.get("race", 0) / booked_w, 4) if booked_w else None,
             "fast_s": round(rate["fast_s"], 1), "peak_mb": _peak_mb()}
    _emit(price)
    return {"baseline": name, "identity": identity, "rate": price, "wall_s": round(time.perf_counter() - t_all, 1),
            "peak_mb": _peak_mb(), "pid": os.getpid()}


def _worker(names: list[str], kernel: str, arms: tuple[str, ...]) -> list[dict]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    if kernel == "numba":
        from extended import topstep_kernel as KN

        KN.require()
    return [run_baseline(n, kernel, arms) for n in names]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baselines", default=",".join(BASELINES))
    ap.add_argument("--kernel", default="numba", choices=("numpy", "numba"))
    ap.add_argument("--arms", default="off,worse_1,missed_0.1")
    ap.add_argument("--workers", type=int, default=1, help="processes, each a share of the baselines (E-320 (4))")
    a = ap.parse_args()
    names = [b for b in a.baselines.split(",") if b]
    bad = [b for b in names if b not in BASELINES]
    if bad:
        raise SystemExit(f"unknown baselines {bad}")
    arms = tuple(x for x in a.arms.split(",") if x)
    t0 = time.perf_counter()
    w = max(1, min(int(a.workers), len(names)))
    parts = [names[i::w] for i in range(w)]
    out: list[dict] = []
    if w == 1:
        out = _worker(names, a.kernel, arms)
    else:
        with cf.ProcessPoolExecutor(max_workers=w) as ex:
            for r in ex.map(_worker, parts, [a.kernel] * w, [arms] * w):
                out.extend(r)
    total = sum(int(r.get("identity", {}).get("compared_lanes", 0)) for r in out)
    differ = sum(int(r.get("identity", {}).get("differing_lanes", 0)) for r in out)
    refused = [r["baseline"] for r in out if "refused" in r]
    _emit({"stage": "summary", "compared_lanes": total, "differing_lanes": differ, "refused": refused,
           "worker_peaks_mb": {str(r.get("pid")): r.get("peak_mb") for r in out}, "parent_peak_mb": _peak_mb(),
           "wall_s": round(time.perf_counter() - t0, 1)})
    verdict = "HOLDS" if (total > 0 and differ == 0 and not refused) else ("DIFFERS" if differ else "REFUSED")
    _emit({"stage": "EXIT", "identity": verdict})
    return 0 if verdict == "HOLDS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

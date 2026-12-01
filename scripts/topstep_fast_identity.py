"""Q-237 step (b) item 4 (E-319 (2)(b), E-320 (3), (5); E-323 (3) F-1, m-2, m-3): the vectorised Topstep path's
identity to TB **on the registered jobs**, path for path at tolerance zero, and then the real mix's price. Heavy (it
builds H4's registered jobs from the search years' bars): run under the run lock, one BLAS thread a process, watched to
its exit. Writes no result file: one JSON line a measurement on stdout (the log); nothing under `results/`.

    python scripts/topstep_fast_identity.py [--baselines p14,p15,p16,naive_coin] [--kernel numba] [--workers 1]
                                            [--arms off,worse_1,missed_0.1]

**The order** (each step refusing; nothing after a refusal runs):
1. **The arms and baselines named** -- an arm that is not one of H4-B's race arms (`ARM_SPECS` with the race reading),
   or an unknown baseline, is refused before anything else (m-2). H4-B's `off_as_walked` arm is the as-walked reading,
   which the fast path refuses by name (`tb.outcome`): it is listed, never run.
2. **The coverage pre-flight** (F-1): every job's option set, built **without bars** exactly as its registered builder
   builds it (`job_options`: FV3-C's config through `atlas_a3.gate_kwargs` -- `rc_dev_test.rc_campaign`'s and
   `customer_slices.p13_campaign`'s call -- then `customer_slices.engine_args` at the point arm with the baseline's
   table and budget, `user_journey._single_jobs`' and `customer_journey.replay_jobs`' call), held to the fast path's
   option checks (`topstep_coverage.check_job`) under every requested arm, before any job is built. One refusal stops
   the run.
3. **The identity** (`identity_baseline`): the jobs are H4-B's (`scripts/h4_rebaseline.py`'s `build_bundle`: P-14,
   P-15, P-16 and the naive coin, each its registered job's blocks, arguments and trade facts, cut at the search
   years' last day `W42.SEARCH_LAST`), read on H4-B's own coin field (role `h4b_coins`, part H4-B, history 0) with
   H4-B's keywords (`block_sessions`, `dates`, the search calendar). **The sample** (declared here, before the run):
   the starts are the first session of each calendar month of the job's dates; at each, the seed indices c in 0 ..
   `h4_audit.H4_J` - 1 whose H4 audit-sample uniform (`h4_audit.sample_uniform(start, c)`: role `h4_sample`, part H4-U,
   history 0 -- H4's own audit-sample draw, E-322 (2)(c)) lies below `SHARE`. Every sampled unit runs on TB and on the
   fast path at the start's horizon `min(JM.YEAR, sessions left)`, all its sampled seed indices in one call of each,
   compared lane for lane at tolerance zero after a length check (`topstep_audit.compare_lanes`: every trade, every
   account's record, the path's totals, the trades a day, the funded accounts held a day and the cash series -- the
   fields `topstep_audit`'s tables mark compared; the fast path emits no sizing or risk totals). **A difference prints
   its branch, its field, its start, its seed index and its arm -- never a value** (m-3).
4. **The verdict** (m-2): HOLDS only when no job refused and every requested baseline x arm compared more than zero
   lanes, none differing; else DIFFERS (some lane differs) or REFUSED.
5. **The real mix's price** (`rate_baseline`, m-3), **only after the identity HOLDS in this run**: each job rebuilt,
   the fast path at H4-B's width (`H4_J` lanes) on the first start of each search year, arm `off`, **through the
   standing audit** (`topstep_audit.Audit("q237_identity_rate")`, its role, share and least count declared in
   `extended/topstep_seeds.py`): the fast path's seconds a lane-session and a lane-trade at that width (a worktree
   measurement, labelled so in every line), and the trades' laws -- the mix -- **read from the audited lanes' TB side
   only**, beside the identity sample's TB-side mix. Peak working set by process (`extended.procmem`), each worker's
   own (E-320 (4)).

This script is one of the fast path's named exemptions (`topstep_audit.EXEMPTIONS`: it compares every lane it runs in
step 3 with TB; step 5 runs through the audit).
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
#: the rate pass's audit spec (extended/topstep_seeds.AUDIT_SPECS)
RATE_AUDIT = "q237_identity_rate"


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


def _shares(laws: dict) -> dict:
    booked = sum(v for k, v in laws.items() if k in ("race", "walk", "move"))
    return {f"share_{k}": (round(laws.get(k, 0) / booked, 4) if booked else None) for k in ("move", "walk", "race")}


def race_arms(wanted) -> dict:
    """{name: ArmSpec} of the requested arms; refused (m-2) for any name that is not one of H4-B's race arms."""
    import h4_rebaseline as H4R

    race = {a[0]: a[3] for a in H4R.ARM_SPECS if a[2] == "race"}
    wanted = tuple(wanted)
    bad = [a for a in wanted if a not in race]
    if bad or not wanted:
        listed = [a[0] for a in H4R.ARM_SPECS if a[2] != "race"]
        raise SystemExit(f"REFUSED (E-323 m-2): arms {bad or '(none)'} are not H4-B's race arms {sorted(race)} "
                         f"(the as-walked arms {listed} are refused by name: never run)")
    return {a: race[a] for a in wanted}


# ------------------------------------------------------------------------------------------------ the pre-flight (F-1)


def job_options(name: str) -> dict:
    """The registered job's option set (`{"draws", "path", "seed"}`), built without bars as its builder builds it:
    FV3-C's config (`atlas_a3.config` / `fv3_config`, files of the vendored tree) through `atlas_a3.gate_kwargs` --
    P-15, P-16 and the naive coin by `rc_dev_test.rc_campaign`'s call (their spec's seed, the strict gap of
    `a3_brk30_cb20`), P-14 by `customer_slices.p13_campaign`'s (P-13's seed and strict gap) -- then
    `customer_slices.engine_args` at the point arm with the no-closure table and the baseline's budget
    (`user_journey._single_jobs`; `customer_journey.replay_jobs` for P-14, whose replay seed is P-14's). The blocks are
    empty: they reach the options only through the default settlement, which the config names, and the capacity, which
    only raises the protocol's slots (checked against the blocks when the job runs)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    import a3_brk30 as B
    import a3_brk30_cb20 as C
    import atlas_a3 as A
    import customer_slices as cs
    import rc150_dev_test as R150
    import rc_dev_test as D
    from propedge import RESULTS_DIR

    if name not in BASELINES:
        raise SystemExit(f"unknown baseline {name!r}")
    cfg = A.config(B.FAMILY)
    fcfg = A.fv3_config(cfg)
    plan = C.noclose_plan(RESULTS_DIR)
    fr = float(fcfg["state_policy"]["fresh"]["funded_rr"])
    zero = {fr: 0.0}
    horizon = int(fcfg["gate"]["campaign"]["horizon_days"])
    if name == "p14":
        import customer_journey as CJ

        c = next(x for x in CJ.CONFIGS if x["config"] == "p14")
        seed, gap, budget = int(B.SEED), float(B.STRICT_GAP), c["budget"]
    else:
        sp = D.P15 if name == "p15" else R150.SPEC
        seed, gap, budget = int(sp.seed), float(C.STRICT_GAP), C.BUDGET
    kw = A.gate_kwargs([], fcfg, float(A.TICK_VALUE), plan, zero, zero, None, seed=seed, n_paths=1, horizon=horizon,
                       capacity=None, levels=(0.0,), rtp=False, one_at_a_time=gap)
    for k in ("blocks", "path_hook", "n_paths"):
        kw.pop(k)
    args = cs.engine_args(kw, "point", [], risk_policy=plan, purchase_budget=budget)
    if name == "p14":
        args = {**args, "seed": int(c["seed"])}
    return args


def preflight(names, arms: dict, coin_role: str = "h4b_coins") -> dict:
    """{baseline: "admitted" or the refusal}: each job's options (`job_options`) against the fast path's option
    checks (`topstep_coverage.check_job`) under every requested arm, with the identity's own keywords and coin field."""
    from extended import three_way_seeds as S
    from extended import topstep_coverage as COV

    coin = S.issue(coin_role)
    tb_kw = {"block_sessions": 1, "dates": None, "calendar": None, "budget": None, "guard": None, "outcome": "race",
             "log": True}
    out = {}
    for name in names:
        try:
            args = job_options(name)
            for spec in arms.values():
                COV.check_job(args, tb_kw, spec, coin)
            out[name] = "admitted"
        except COV.Refused as e:
            out[name] = f"REFUSED: {e}"
    return out


def option_values(args: dict) -> dict:
    """The options the fast path's branches read, as values (the pre-flight's record)."""
    dr, pk = args["draws"], args["path"]
    proto, sz = dr["protocol"], dr["sizing"]
    return {"draws": {k: v for k, v in dr.items() if k not in ("protocol", "sizing")},
            "params": dict(proto.params or {}), "room_cap": tuple(sz.room_cap or ()),
            "stand_aside": tuple(sz.stand_aside or ()),
            "path": {k: v for k, v in pk.items() if k not in ("rules", "risk_policy", "conduct")}}


# ------------------------------------------------------------------------------------------------ the identity


def _coin(coin_role: str, coin_part: str):
    from extended import three_way_seeds as S

    return S.issue(coin_role), S.PARTS[coin_part]


def identity_baseline(name: str, kernel: str, arms_wanted: tuple[str, ...], *, bundle=None, coin_role: str = "h4b_coins",
                      coin_part: str = "H4-B", dated: bool = True, max_starts: int | None = None) -> dict:
    """One registered job's identity on H4's audit sample, every requested arm. `bundle`, `coin_role`, `coin_part`,
    `dated` and `max_starts` are the light test's hooks only (a synthetic bundle under the tests' role, undated, a few
    starts); the run takes none of them."""
    import h4_rebaseline as H4R

    from extended import h4_audit as HA
    from extended import journey_measures as JM
    from extended import three_way_baseline as TB
    from extended import three_way_seeds as S
    from extended import topstep_audit as TA
    from extended import topstep_fast as TF2

    arms = race_arms(arms_wanted)
    t0 = time.perf_counter()
    bundle = H4R.build_bundle(name) if bundle is None else bundle
    build_s = time.perf_counter() - t0
    dates = tuple(bundle.dates)
    n_sess = len(dates)
    cal = frozenset(date.fromisoformat(d) for d in dates)
    coin, part = _coin(coin_role, coin_part)
    smp, smp_part = S.issue("h4_sample"), S.PARTS["H4-U"]
    _emit({"baseline": name, "stage": "built", "sessions": n_sess, "build_s": round(build_s, 1), "peak_mb": _peak_mb(),
           "arms": sorted(arms), "kernel": kernel})
    kw = dict(seed=coin, part=part, history=0, block_sessions=n_sess, dates=dates if dated else None,
              calendar=cal if dated else None)
    # the coverage on the real job (its blocks too): the fast path refuses anything outside it, by name, before it runs
    try:
        for spec in arms.values():
            TF2.simulate(bundle.blocks, bundle.args, bundle.facts, 0, [0], 1, kernel=kernel, arm=spec, **kw)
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
    per_arm = {a: {"compared": 0, "differ": 0} for a in arms}
    tot = {"tb_s": 0.0, "fast_s": 0.0, "lane_sessions": 0, "lane_trades": 0}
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
            for j, d in enumerate(TA.compare_lanes(fast.lanes, theirs, values=False)):     # m-7, m-3
                per_arm[arm_name]["compared"] += 1
                if d is not None:
                    per_arm[arm_name]["differ"] += 1
                    by_branch[d[0]] = by_branch.get(d[0], 0) + 1
                    if len(examples) < 5:
                        examples.append({"start": s, "seed": seeds[j], "arm": arm_name, "branch": d[0],
                                         "where": d[1]})
            for kk, v in _law_counts(theirs).items():
                laws[kk] = laws.get(kk, 0) + v
            tot["tb_s"] += tb_s
            tot["fast_s"] += fast_s
            tot["lane_sessions"] += len(seeds) * obs
            tot["lane_trades"] += sum(len(t["trades"]) for t in theirs)
        if k_s % 6 == 0:
            _emit({"baseline": name, "stage": "progress", "start": s, "of": n_sess,
                   "compared": sum(v["compared"] for v in per_arm.values()),
                   "differ": sum(v["differ"] for v in per_arm.values()), "peak_mb": _peak_mb()})
    identity = {"baseline": name, "stage": "identity", "per_arm": per_arm,
                "compared_lanes": sum(v["compared"] for v in per_arm.values()),
                "differing_lanes": sum(v["differ"] for v in per_arm.values()),
                "diff_by_branch": by_branch, "examples": examples, "tolerance": 0,
                "laws_sampled_tb": laws, **_shares(laws),
                "tb_us_lane_session": round(tot["tb_s"] / max(1, tot["lane_sessions"]) * 1e6, 1),
                "tb_us_lane_trade": round(tot["tb_s"] / max(1, tot["lane_trades"]) * 1e6, 1),
                "trades_per_lane_session_tb": round(tot["lane_trades"] / max(1, tot["lane_sessions"]), 4),
                "fast_s_on_sample": round(tot["fast_s"], 1), "tb_s_on_sample": round(tot["tb_s"], 1),
                "peak_mb": _peak_mb()}
    _emit(identity)
    return {"baseline": name, "identity": identity, "peak_mb": _peak_mb(), "pid": os.getpid()}


def verdict(results: list[dict], names, arms) -> str:
    """m-2: HOLDS only when no job refused and every requested baseline x arm compared more than zero lanes, none
    differing."""
    by = {r["baseline"]: r for r in results}
    if any("refused" in r for r in results) or set(by) != set(names):
        return "REFUSED"
    if any(by[n]["identity"]["per_arm"].get(a, {}).get("differ", 0) for n in names for a in arms):
        return "DIFFERS"
    if any(by[n]["identity"]["per_arm"].get(a, {}).get("compared", 0) <= 0 for n in names for a in arms):
        return "REFUSED"
    return "HOLDS"


# ------------------------------------------------------------------------------------------------ the rate (m-3)


def rate_baseline(name: str, kernel: str, *, bundle=None, coin_role: str = "h4b_coins", coin_part: str = "H4-B",
                  dated: bool = True, max_starts: int | None = None, history: int = 0) -> dict:
    """The fast path's rate at H4-B's width (every seed index, the first start of each search year, arm `off`) through
    the standing audit (`RATE_AUDIT`); the mix from the audited lanes' TB side. Run only after the identity HOLDS. The
    fast results are read from `au.results`, handed out only after the audit's block closed clean (E-328 B2-1).
    `history` is the light test's hook only (E-328 m2-2: the tests read a history the run never reads); the run reads
    H4-B's history 0."""
    import h4_rebaseline as H4R

    from extended import h4_audit as HA
    from extended import journey_measures as JM
    from extended import topstep_audit as TA

    t0 = time.perf_counter()
    bundle = H4R.build_bundle(name) if bundle is None else bundle
    build_s = time.perf_counter() - t0
    dates = tuple(bundle.dates)
    n_sess = len(dates)
    cal = frozenset(date.fromisoformat(d) for d in dates)
    coin, part = _coin(coin_role, coin_part)
    kw = dict(seed=coin, part=part, history=int(history), block_sessions=n_sess, dates=dates if dated else None,
              calendar=cal if dated else None)
    firsts, seen = [], set()
    for i, d in enumerate(dates):
        if d[:4] not in seen:
            seen.add(d[:4])
            firsts.append(i)
    off = race_arms(("off",))["off"]
    lane_sessions = 0
    with TA.Audit(RATE_AUDIT) as au:
        for s in firsts[:len(firsts) if max_starts is None else 1]:
            obs = min(JM.YEAR, n_sess - s)
            au.run(bundle.blocks, bundle.args, bundle.facts, s, range(HA.H4_J), obs, arm=off, kernel=kernel, **kw)
            lane_sessions += HA.H4_J * obs
    lane_trades = sum(int(r.lane_trades) for r in au.results)          # handed out only now (E-328 B2-1)
    res = au.result
    price = {"baseline": name, "stage": "rate", "lanes": HA.H4_J, "starts": firsts, "kernel": kernel,
             "build_s": round(build_s, 1), "audit": {k: res[k] for k in ("spec", "audited", "calls")},
             "fast_us_lane_session": round(au.fast_seconds / max(1, lane_sessions) * 1e6, 2),
             "fast_us_lane_trade": round(au.fast_seconds / max(1, lane_trades) * 1e6, 2),
             "fast_s": round(au.fast_seconds, 1), "tb_s_audit": round(au.tb_seconds, 1),
             "laws_audited_tb": res["tb_laws"], **_shares(res["tb_laws"]),
             "trades_per_lane_session_audited_tb": round(sum(res["tb_laws"].values()) / max(1, au.tb_lane_sessions), 4),
             "peak_mb": _peak_mb()}
    _emit(price)
    return {"baseline": name, "rate": price, "peak_mb": _peak_mb(), "pid": os.getpid()}


def run_baseline(name: str, kernel: str, arms_wanted: tuple[str, ...], *, rate_history: int = 0, **hooks) -> dict:
    """The light test's one-job loop (`tests/topstep_identity_smoke.py`): the identity, then -- only if it holds on
    every arm -- the rate through the audit (at `rate_history`, the light test's hook: E-328 m2-2)."""
    r = identity_baseline(name, kernel, arms_wanted, **hooks)
    if verdict([r], [name], race_arms(arms_wanted)) == "HOLDS":
        r["rate"] = rate_baseline(name, kernel, history=rate_history, **hooks)["rate"]
    return r


# ------------------------------------------------------------------------------------------------ the run


def _worker_identity(names: list[str], kernel: str, arms: tuple[str, ...]) -> list[dict]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    if kernel == "numba":
        from extended import topstep_kernel as KN

        KN.require()
    return [identity_baseline(n, kernel, arms) for n in names]


def _worker_rate(names: list[str], kernel: str) -> list[dict]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from extended import topstep_audit as TA

    out = []
    for n in names:
        try:
            out.append(rate_baseline(n, kernel))
        except TA.AuditRefused as e:
            _emit({"baseline": n, "stage": "RATE REFUSED", "detail": str(e)})
            out.append({"baseline": n, "rate_refused": str(e)})
    return out


def _pool(fn, parts, *rest) -> list[dict]:
    out: list[dict] = []
    if len(parts) == 1:
        return fn(parts[0], *rest)
    with cf.ProcessPoolExecutor(max_workers=len(parts)) as ex:
        for r in ex.map(fn, parts, *[[x] * len(parts) for x in rest]):
            out.extend(r)
    return out


def main() -> int:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    ap = argparse.ArgumentParser()
    ap.add_argument("--baselines", default=",".join(BASELINES))
    ap.add_argument("--kernel", default="numba", choices=("numpy", "numba"))
    ap.add_argument("--arms", default="off,worse_1,missed_0.1")
    ap.add_argument("--workers", type=int, default=1, help="processes, each a share of the baselines (E-320 (4))")
    a = ap.parse_args()
    names = [b for b in a.baselines.split(",") if b]
    bad = [b for b in names if b not in BASELINES]
    if bad or not names:
        raise SystemExit(f"REFUSED: unknown baselines {bad or '(none)'}")
    arm_names = tuple(x for x in a.arms.split(",") if x)
    arms = race_arms(arm_names)                                        # m-2: refused before anything runs
    t0 = time.perf_counter()
    pf = preflight(names, arms)                                        # F-1: before any build
    for n in names:
        _emit({"baseline": n, "stage": "preflight", "result": pf[n], "options": option_values(job_options(n))})
    if any(v != "admitted" for v in pf.values()):
        _emit({"stage": "EXIT", "identity": "REFUSED", "at": "preflight"})
        return 1
    w = max(1, min(int(a.workers), len(names)))
    parts = [names[i::w] for i in range(w)]
    results = _pool(_worker_identity, parts, a.kernel, arm_names)
    v = verdict(results, names, arms)
    _emit({"stage": "summary", "identity": v,
           "compared_lanes": sum(int(r.get("identity", {}).get("compared_lanes", 0)) for r in results),
           "differing_lanes": sum(int(r.get("identity", {}).get("differing_lanes", 0)) for r in results),
           "refused": [r["baseline"] for r in results if "refused" in r],
           "worker_peaks_mb": {str(r.get("pid")): r.get("peak_mb") for r in results}, "parent_peak_mb": _peak_mb(),
           "wall_s": round(time.perf_counter() - t0, 1)})
    if v != "HOLDS":
        _emit({"stage": "EXIT", "identity": v, "rate": "not run"})
        return 1
    rates = _pool(_worker_rate, parts, a.kernel)                       # m-3: only after the identity holds
    rate_ok = all("rate_refused" not in r for r in rates) and len(rates) == len(names)
    _emit({"stage": "EXIT", "identity": v, "rate": "done" if rate_ok else "REFUSED",
           "wall_s": round(time.perf_counter() - t0, 1)})
    return 0 if rate_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

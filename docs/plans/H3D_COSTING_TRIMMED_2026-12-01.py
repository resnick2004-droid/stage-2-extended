r"""H3-D's trimmed design priced against the operator's 48-hour wall-clock cap (Q-235, text 4's costing; the operator's
directive of 2026-12-01, to be recorded as E-326). Arithmetic only: no run, no bar, no outcome, no seed.

**The trimmed deciding set** (the directive's ruling 1): the S2 P3 power line, E-015's clause on S2 (its arm the equal
design), the reduced-form pipeline (its pass outcome D3 S2 history w's own P3 indicator, V-1 (a)), and D1, the size
check. Each D3 S2 history runs **6 arms** of J seeds at every complete start of the held-out structure: the four
baselines (`wave42.BASELINES`, the intersection-union against each), the equal design (E-015's seeds) and P3 at delta\*.
P3's epsilon is pooled by a split-sample calibration (E-319 (3)(a)) on `CALIB_HISTORIES` histories of `CALIB_ARMS`
arms (the feasibility study's planning values, `docs/research/H3D_FEASIBILITY_2026-11-29.md` sections 2.1 and 8: the
best baseline, the plant at one trial epsilon, a confirmation run). D1 is text 3's (`h3d_seeds`: its histories, its
M seeds and the antithetic twin). The pipeline's stage readings run the best baseline on each world's search-shaped
history at up to `h3d_seeds.PIPE_STRIDE` seed indices (an upper bound on F-13's, R-8).

**The size** follows E-319 (3)(d)'s margin rule (0.10, 0.08 or 0.05 by W42-R2's `power.conjoint_lower`, a run-time
read) and E-316 (3)(f)'s joint rule on the dependence-free union bound (E-318 (3) v-1), now over the trimmed set's
**2 power lines**, floor 200, held to twice the size. Each line is printed at the bound 0.95 (E-316 (3)(a)) and at
0.96 (0.95 less the calibration's 0.01, so that a plant overshooting delta\* adds no false pass).

**The price:** wall hours = lane-sessions x c / (W x 3.6e9), c the fast path's microseconds a lane-session and W the
workers by E-320 (4) (the least of the physical cores less two and the free memory less 2 GB over the measured peak
per worker). The deciding parts are planned inside `PLAN_FRACTION` of the cap (the rest for the S1 fit, the D-probe,
the standing TB audit and the rate's error). With `--rate-log`, c and the peak are read **by key** from Q-237's
identity log (`scripts/topstep_fast_identity.py`: the `stage: "rate"` lines' `fast_us_lane_session` and `peak_mb`,
the largest over the baselines, and the summary's `worker_peaks_mb`), refused unless the log's last EXIT line reads
`identity: HOLDS` and `rate: done` (m-3). Without it, c runs over a grid of hypothetical rates; no measured rate is
typed here.

    python docs/plans/H3D_COSTING_TRIMMED_2026-12-01.py [--rate-log LOG --free-gb F]

**The held-out structure's N** is R-6's at run time; here the weekday count of the held-out years, an upper bound on
their sessions (H3's Appendix A's form: "the held-out weekday bound"), from the dates alone -- no file of the held-out
years is read. The search-shaped history's N likewise is the search years' weekday count.
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import family_stats  # noqa: E402
from extended import h3d_seeds as D  # noqa: E402
from extended import three_way_stats as TS  # noqa: E402
from extended import wave42  # noqa: E402

PI = family_stats.MDL_POWER
J = wave42.TEST_SEEDS
CAP_HOURS = 48                               # the operator's hard wall-clock cap (the directive's ruling 2)
PLAN_FRACTION = 0.8                          # the deciding parts' planned share of the cap
MARGINS = (0.10, 0.08, 0.05)                 # E-319 (3)(d)'s margin rule
FINEST = 0.03                                # text 3's finest margin, printed beside as the size's upper reference
POWER_LINES = 2                              # the S2 P3 line and the pipeline
CONFS = (0.95, 0.96)
FLOOR, HOLD, PROB = 200, 2, 0.8              # E-316 (3)(f)
S2_ARMS = len(wave42.BASELINES) + 1 + 1      # the four baselines, the equal design, P3 at delta*
CALIB_HISTORIES, CALIB_ARMS = 250, 3         # the feasibility study's planning values (sections 2.1, 8)
D1_SEED_RUNS = 2 * D.D1_R_CLASS * D.D1_M * 2  # two classes x histories x M seeds x (the base and its twin)
PIPE_SEEDS = D.PIPE_STRIDE                   # the pipeline's stage readings a world: an upper bound on F-13's indices
CORES_RESERVED, MEM_MARGIN_GB = 2, 2.0       # E-320 (4)
RATE_GRID = (2.0, 5.0, 10.0, 20.0, 50.0)     # hypothetical microseconds a lane-session, never a measurement
HELD_OUT = ("2024-01-02", "2026-07-17")      # [first, end): the held-out years' dates, the weekday bound only
SEARCH = ("2020-01-02", "2023-12-30")


class CostingRefused(RuntimeError):
    """A rate log that is not a completed, holding Q-237 identity run."""


def weekdays(span: tuple[str, str]) -> int:
    return int(np.busday_count(span[0], span[1]))


def lane_sessions_per_seed(n: int, horizons=wave42.HORIZONS, gate: int | None = TS.H_GATE) -> int:
    """One seed on one history of n sessions: each complete start runs to the largest horizon it is complete at; with
    the long-run gate, the starts complete at H_g run on to H_g."""
    hs = sorted(horizons) + ([gate] if gate else [])
    total, prev = 0, 0
    for h in hs:
        total += max(0, n - h + 1) * (h - prev)
        prev = h
    return total


def cp_lower(x: int, n: int, conf: float) -> float:
    return 0.0 if x <= 0 else float(stats.beta.ppf(1.0 - conf, x, n - x + 1))


@functools.lru_cache(maxsize=None)
def smallest_passing(n: int, conf: float) -> int:
    if cp_lower(n, n, conf) < PI:
        return n + 1
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if cp_lower(mid, n, conf) >= PI:
            hi = mid
        else:
            lo = mid + 1
    return lo


def line_pass_prob(n: int, p: float, conf: float) -> float:
    c = smallest_passing(n, conf)
    return 0.0 if c > n else float(stats.binom.sf(c - 1, n, p))


def joint_union(n: int, p: float, conf: float, lines: int = POWER_LINES) -> float:
    """The lines passing together, bounded below with no assumption on their dependence (E-318 (3) v-1)."""
    return max(0.0, 1.0 - lines * (1.0 - line_pass_prob(n, p, conf)))


def least_histories(margin: float, conf: float, lines: int = POWER_LINES, cap: int = 100_000) -> int:
    p, n = PI + margin, FLOOR
    while n <= cap:
        bad = next((m for m in range(n, HOLD * n + 1) if joint_union(m, p, conf, lines) < PROB), None)
        if bad is None:
            return n
        n = bad + 1
    raise ValueError("no size up to the cap meets the rule")


def true_power_at(n: int, conf: float, prob: float) -> float:
    """The true power at which one line of n histories passes with probability `prob`."""
    c = smallest_passing(n, conf)
    if c > n:
        return float("nan")
    return float(optimize.brentq(lambda r: float(stats.binom.sf(c - 1, n, r)) - prob, 1e-12, 1 - 1e-12))


def parts(n: int, su: int, ss: int) -> dict[str, float]:
    """The deciding parts' lane-sessions at n histories (the pipeline's worlds the same n)."""
    return {"D3 S2 arms": S2_ARMS * n * J * su, "P3 calibration": CALIB_HISTORIES * CALIB_ARMS * J * su,
            "D1": D1_SEED_RUNS * su, "pipeline stage readings": n * PIPE_SEEDS * ss}


def wall_hours(lane_sessions: float, c_us: float, workers: int) -> float:
    return lane_sessions * c_us / (workers * 3.6e9)


def affordable(c_us: float, workers: int, su: int, ss: int) -> int:
    """The most histories whose deciding parts fit PLAN_FRACTION of the cap (negative: the fixed parts alone do not)."""
    budget = PLAN_FRACTION * CAP_HOURS * workers * 3.6e9 / c_us
    fixed = sum(v for k, v in parts(0, su, ss).items())
    per = S2_ARMS * J * su + PIPE_SEEDS * ss
    return int(math.floor((budget - fixed) / per))


def break_even_rate(n: int, workers: int, su: int, ss: int) -> float:
    """The largest microseconds a lane-session at which n histories fit PLAN_FRACTION of the cap."""
    return PLAN_FRACTION * CAP_HOURS * workers * 3.6e9 / sum(parts(n, su, ss).values())


def workers_by_e320(free_gb: float, peak_mb: float, physical_cores: int) -> int:
    """E-320 (4): the least of the physical cores less two and the free memory less 2 GB over the measured peak."""
    by_mem = int(math.floor((free_gb - MEM_MARGIN_GB) * 1024.0 / peak_mb)) if peak_mb > 0 else 0
    return max(0, min(physical_cores - CORES_RESERVED, by_mem))


def read_rate_log(lines: list[str]) -> dict[str, float]:
    """c (the largest `fast_us_lane_session` over the rate lines) and the peak (the largest `peak_mb` over the rate
    lines and the summary's `worker_peaks_mb`), by key; refused unless the run ended HOLDS with its rate done."""
    recs = []
    for ln in lines:
        ln = ln.strip()
        if ln.startswith("{"):
            try:
                recs.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
    exits = [r for r in recs if r.get("stage") == "EXIT"]
    if not exits or exits[-1].get("identity") != "HOLDS" or exits[-1].get("rate") != "done":
        raise CostingRefused("REFUSED: the log's last EXIT is not 'identity: HOLDS, rate: done' (m-3)")
    rates = [r for r in recs if r.get("stage") == "rate"]
    if not rates or any("fast_us_lane_session" not in r for r in rates):
        raise CostingRefused("REFUSED: no rate line with `fast_us_lane_session`")
    peaks = [float(r["peak_mb"]) for r in rates if r.get("peak_mb") is not None]
    for r in recs:
        if r.get("stage") == "summary":
            peaks += [float(v) for v in (r.get("worker_peaks_mb") or {}).values() if v is not None]
    if not peaks:
        raise CostingRefused("REFUSED: no measured peak memory")
    return {"c_us": max(float(r["fast_us_lane_session"]) for r in rates), "peak_mb": max(peaks),
            "baselines": sorted(str(r.get("baseline")) for r in rates)}


def report(rates: tuple[float, ...] = RATE_GRID, workers: tuple[int, ...] = (2, 6, 10)) -> str:
    nh, ns = weekdays(HELD_OUT), weekdays(SEARCH)
    su, ss = lane_sessions_per_seed(nh), lane_sessions_per_seed(ns, gate=None)
    out = [f"H3-D trimmed costing (arithmetic; cap {CAP_HOURS} h wall-clock, planned {PLAN_FRACTION:g} of it)",
           f"held-out weekday bound N = {nh} (R-6 at run time); search weekday bound {ns}; horizons "
           f"{tuple(wave42.HORIZONS)} and H_g {TS.H_GATE}",
           f"lane-sessions a seed and history: held-out-shaped {su}; search-shaped {ss}; one history-arm (J = {J}) "
           f"{J * su:.3e}",
           f"deciding arms a D3 S2 history: {S2_ARMS}; P3 calibration {CALIB_HISTORIES} histories x {CALIB_ARMS} arms; "
           f"D1 {D1_SEED_RUNS} seed-runs; pipeline stage readings {PIPE_SEEDS} search-shaped seeds a world"]
    out.append(f"The size ({POWER_LINES} power lines, union bound, floor {FLOOR}, held to {HOLD} n):")
    sizes = {}
    for conf in CONFS:
        for m in MARGINS + (FINEST,):
            n = least_histories(m, conf)
            sizes[(conf, m)] = n
            out.append(f"  bound {conf}: margin {m}: n = {n}; a line passes with probability 0.5 at true power "
                       f"{true_power_at(n, conf, 0.5):.4f}, 0.8 at {true_power_at(n, conf, 0.8):.4f}; "
                       f"lines together at pi* + margin >= {joint_union(n, PI + m, conf):.4f}")
    n0 = sizes[(0.96, MARGINS[0])]
    out.append(f"The parts at n = {n0} (the margin-{MARGINS[0]} size), lane-sessions and wall hours at W workers:")
    for k, v in parts(n0, su, ss).items():
        out.append(f"  {k:<26} {v:.3e} | " + " | ".join(
            f"c={c:g}: " + "/".join(f"{wall_hours(v, c, w):.0f}" for w in workers) for c in rates) + f"  (W = {workers})")
    tot = sum(parts(n0, su, ss).values())
    out.append(f"  {'total':<26} {tot:.3e} | " + " | ".join(
        f"c={c:g}: " + "/".join(f"{wall_hours(tot, c, w):.0f}" for w in workers) for c in rates))
    out.append("The break-even rate (microseconds a lane-session) at which each size fits the planned cap:")
    for (conf, m), n in sorted(sizes.items()):
        if conf == 0.96:
            out.append(f"  margin {m}: n = {n}: " + ", ".join(f"W={w}: {break_even_rate(n, w, su, ss):.2f}"
                                                            for w in workers))
    out.append("The histories the planned cap affords (negative: the calibration and D1 alone exceed it), and a line's "
               "true power for a pass with probability 0.8 there (bound 0.96):")
    for w in workers:
        cells = []
        for c in rates:
            n = affordable(c, w, su, ss)
            cells.append(f"c={c:g}: n={n}" + (f" ({true_power_at(n, 0.96, 0.8):.3f})" if n >= 30 else ""))
        out.append(f"  W={w}: " + "; ".join(cells))
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate-log", type=Path, help="Q-237's identity log (the identity script's output, read by key)")
    ap.add_argument("--free-gb", type=float, help="free memory at the run's start (E-320 (4))")
    ap.add_argument("--cores", type=int, default=12, help="physical cores (E-320 (4); this machine's 12)")
    a = ap.parse_args(argv)
    if a.rate_log is None:
        print(report())
        return 0
    got = read_rate_log(a.rate_log.read_text(encoding="utf-8", errors="replace").splitlines())
    if a.free_gb is None:
        raise SystemExit("REFUSED: --free-gb is required with --rate-log (E-320 (4))")
    w = workers_by_e320(a.free_gb, got["peak_mb"], a.cores)
    if w < 1:
        raise SystemExit("REFUSED: E-320 (4) admits no worker at this free memory")
    print(report(rates=(got["c_us"],), workers=(w,)))
    print(f"read by key from {a.rate_log.name}: baselines {got['baselines']}; W = {w} by E-320 (4)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

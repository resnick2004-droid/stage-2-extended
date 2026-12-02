r"""H3-D's redesign priced against the operator's 48-hour cap (Q-235, text 4's plan; E-326 (1)-(2), E-329 (1), E-330
(3)-(4)); the plan is `docs/plans/H3D_REDESIGN_2026-12-01.md`. Arithmetic and exact normal integrals only: no run, no
bar, no outcome, no draw, no seed. A sibling of `H3D_COSTING_TRIMMED_2026-12-01.py`, whose constants and functions it
imports unchanged (the trimmed deciding set, the size rule, the rate log read by key, E-320 (4)'s workers).

**What it prices.**
- **R0, the exact economies** (no deciding statistic changes): E-015's clause read on the best baseline's own J seeds
  (no separate arm); the 504-session gate tail run only on the arms the gate judges; P3's calibration, D1 and the
  pipeline's stage readings on the composite's horizons only; D1 at a start stride (its bound recomputed on the strided
  set, valid at any set); the calibration at `J_CALIB` seeds; the pipeline's readings at `J_PIPE` seeds and a stride.
- **R1, per-history curtailment** (the brief's candidate 1, modified): every D3 S2 history runs J1 seeds of every arm
  first; a history whose full-J decision is already settled to within a declared per-history error (`EPS_PASS`,
  `EPS_FAIL`) is recorded at its pilot; the rest are extended to J, at most `n_x` of them (the rest scored a fail,
  never a pass); the line's bound is read at pi\* + `EPS_PASS`. Its undecided share, its errors and the line's pass
  probability are exact normal integrals under the CLT on a history's units (`curtail_*`), over a grid of the ratio
  v = (history spread of the gap) / (the full-J statistic's coin sd), which no run has measured.
- **The rate at more lanes a call** (candidate 4): c(L) = c_inf + o / L, fitted by key from bench lines
  (`scripts/topstep_fast_bench.py --fast-only`: `scale_lanes`, `fast_us_lane_session`, `peak_mb`) and anchored at the
  identity log's measured rate at its own `lanes`; without a bench log, over a grid of the overhead's share at the
  measured lane count (hypothetical, never a measurement). The peak per worker at L lanes is fitted the same way when
  the bench gives it; otherwise the measured peak is used and the report says so.
- **The Mac** (candidate 6): W = W_pc + `--mac-workers` x `--mac-speed` (both the operator's machine facts; zero by
  default, as nothing on the Mac has measured the fast path).

    python docs/plans/H3D_REDESIGN_COSTING_2026-12-01.py --rate-log LOG --free-gb F [--bench-log B ...]
"""
from __future__ import annotations

import argparse
import functools
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("h3d_costing_trimmed_for_redesign",
                                               HERE / "H3D_COSTING_TRIMMED_2026-12-01.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)                     # the trimmed costing: its constants and functions, unchanged

D, TS, wave42 = T.D, T.TS, T.wave42
J, PI = T.J, T.PI

# ---------------------------------------------------------------------------------------------- declared plan values
#: the arms of a D3 S2 history after R0: P3 at delta* and the best baseline run to H_g (the gate judges the design;
#: the best arm carries E-015's clause, whose limits are read on it -- priced with the gate, the conservative case);
#: the other baselines to the composite's largest horizon only
ARMS_GATED = 2
ARMS_UNGATED = len(wave42.BASELINES) - 1
J_CALIB = 125                     # the calibration's seeds a history-arm (CRN-paired; its SE enters the 0.99 limit)
D1_STRIDE = 21                    # D1's start stride (the bound recomputed on the strided set; the theorem holds at any)
D1_M_PLAN, D1_JPRIME_PLAN = 1000, 25  # D1's seeds a history and a test's seeds: the tests a history, and so every
                                  # pooled count's n, unchanged (M / J' as the draft's D1_M / J_PRIME)
J_PIPE, PIPE_START_STRIDE = 32, 5  # the pipeline's stage readings: seeds and start stride (mean and sd only)
J1_GRID = (64, 125, 250, 500)     # R1's pilot seeds a history-arm
EPS_PASS, EPS_FAIL = 0.0025, 0.01  # R1's per-history curtailment errors (a pass recorded that full J fails; and back)
N_CHECK = 10                      # R1's validation histories: the first N_CHECK of the range always run to full J
V_GRID = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0)   # history spread / full-J coin sd (unmeasured: a grid)
LANES_GRID = (128, 512, 1024, 2048, 4096)
OVERHEAD_SHARE_GRID = (0.0, 0.5, 0.75, 0.9)  # hypothetical: the per-call share of c at the measured lane count
MARGIN = T.MARGINS[0]             # the size rule's margin at which R1's power is printed (E-319 (3)(d)'s first)
#: R2, the formula reading's S2 check: the four baselines (no plant, no gate) on R2_HISTORIES histories at R2_SEEDS
#: seeds and a start stride -- the cross-history spread of the gaps and limits and the per-unit sd, nothing decided
#: by a count
R2_HISTORIES, R2_SEEDS, R2_STRIDE = 200, 16, 5


class BenchRefused(RuntimeError):
    """A bench log without the keys the rate model reads."""


# ---------------------------------------------------------------------------------------------- lane-sessions
def lane_sessions_strided(n: int, stride: int = 1, horizons=wave42.HORIZONS, gate: int | None = TS.H_GATE) -> int:
    """One seed on one history of n sessions, every `stride`-th start from the first: each complete start runs to the
    largest horizon it is complete at (to H_g where complete at H_g)."""
    hs = sorted(horizons)
    total = 0
    for s in range(0, n, int(stride)):
        left = n - s
        done = [h for h in hs if h <= left]
        if not done:
            continue
        total += gate if (gate and gate <= left) else max(done)
    return total


def shapes() -> dict[str, int]:
    nh, ns = T.weekdays(T.HELD_OUT), T.weekdays(T.SEARCH)
    return {"N_held": nh, "N_search": ns,
            "su_g": T.lane_sessions_per_seed(nh), "su_ng": T.lane_sessions_per_seed(nh, gate=None),
            "su_d1": lane_sessions_strided(nh, D1_STRIDE, gate=None),
            "su_r2": lane_sessions_strided(nh, R2_STRIDE, gate=None),
            "ss_pipe": lane_sessions_strided(ns, PIPE_START_STRIDE, gate=None)}


def full_j_history(sh: dict[str, int]) -> float:
    """R0's lane-sessions of one D3 S2 history at full J (the arms after E-015's arm is folded into the best's)."""
    return J * (ARMS_GATED * sh["su_g"] + ARMS_UNGATED * sh["su_ng"])


def parts_r0(n: int, sh: dict[str, int]) -> dict[str, float]:
    return {"D3 S2 arms (R0)": n * full_j_history(sh),
            "P3 calibration (R0)": T.CALIB_HISTORIES * T.CALIB_ARMS * J_CALIB * sh["su_ng"],
            "D1 (R0)": d1_lane_sessions(sh),
            "pipeline stage readings (R0)": n * J_PIPE * sh["ss_pipe"]}


def d1_lane_sessions(sh: dict[str, int]) -> float:
    """D1 by construction: two classes x D1_R_CLASS histories x D1_M_PLAN seeds x (the base and its twin), strided."""
    return 2 * D.D1_R_CLASS * D1_M_PLAN * 2 * sh["su_d1"]


def d1_tests_per_history() -> tuple[int, int]:
    """(antithetic, disjoint) D1 tests a history: floor(M / J') and floor(M / 2 / J')."""
    return D1_M_PLAN // D1_JPRIME_PLAN, D1_M_PLAN // 2 // D1_JPRIME_PLAN


def parts_r2(sh: dict[str, int]) -> dict[str, float]:
    """R2, the formula reading: D1 by construction, the S2 check on the baselines, the pipeline's stage readings."""
    return {"D1 (R0)": d1_lane_sessions(sh),
            "S2 baseline check (R2)": R2_HISTORIES * R2_SEEDS * len(wave42.BASELINES) * sh["su_r2"],
            "pipeline stage readings (R0)": R2_HISTORIES * J_PIPE * sh["ss_pipe"]}


def parts_r1(n: int, j1: int, n_x: int, sh: dict[str, int]) -> dict[str, float]:
    p = parts_r0(n, sh)
    fj = full_j_history(sh)
    p.pop("D3 S2 arms (R0)")
    return {"D3 S2 pilot (R1)": n * fj * j1 / J, "D3 S2 extensions (R1)": n_x * fj * (J - j1) / J, **p}


def affordable_extensions(n: int, j1: int, sh: dict[str, int], c_us: float, workers: float) -> int:
    """The most histories R1 can extend to J inside PLAN_FRACTION of the cap (negative: the pilot and the fixed parts
    alone exceed it)."""
    budget = T.PLAN_FRACTION * T.CAP_HOURS * workers * 3.6e9 / c_us
    fixed = sum(parts_r1(n, j1, 0, sh).values())
    return int(math.floor((budget - fixed) / (full_j_history(sh) * (J - j1) / J)))


def missing_factor(lane_sessions: float, c_us: float, workers: float) -> float:
    """How many times faster the machine must be for these lane-sessions to fit PLAN_FRACTION of the cap."""
    return T.wall_hours(lane_sessions, c_us, workers) / (T.PLAN_FRACTION * T.CAP_HOURS)


# ---------------------------------------------------------------------------------------------- the rate model
def fit_rate(points: list[tuple[float, float]]) -> tuple[float, float]:
    """Least squares of c = c_inf + o / L over (L, c) points (two or more lane counts); (c_inf, o), each at least 0."""
    L = np.array([p[0] for p in points], float)
    c = np.array([p[1] for p in points], float)
    if len(set(L.tolist())) < 2:
        raise BenchRefused("REFUSED: the rate model needs two or more lane counts")
    X = np.column_stack([np.ones_like(L), 1.0 / L])
    (ci, o), *_ = np.linalg.lstsq(X, c, rcond=None)
    return max(0.0, float(ci)), max(0.0, float(o))


def overhead_share(c_inf: float, o: float, lanes: float) -> float:
    """The per-call share of c at `lanes` under the fitted model."""
    tot = c_inf + o / lanes
    return 0.0 if tot <= 0 else (o / lanes) / tot


def rate_at(c_meas: float, lanes_meas: float, share: float, lanes: float) -> float:
    """c(L) anchored at the measured rate: c_meas x ((1 - share) + share x lanes_meas / L), `share` the per-call share
    at the measured lane count."""
    return c_meas * ((1.0 - share) + share * lanes_meas / lanes)


def read_bench(lines: list[str]) -> dict:
    """The bench's `--fast-only` scale lines, by key: (lanes, us a lane-session) and (lanes, peak MB) where given."""
    rate, peak = [], []
    for ln in lines:
        ln = ln.strip()
        if not ln.startswith("{"):
            continue
        try:
            r = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if "scale_lanes" in r and "fast_us_lane_session" in r:
            rate.append((float(r["scale_lanes"]), float(r["fast_us_lane_session"])))
            if r.get("peak_mb") is not None:
                peak.append((float(r["scale_lanes"]), float(r["peak_mb"])))
    if len({p[0] for p in rate}) < 2:
        raise BenchRefused("REFUSED: the bench log holds fewer than two lane counts with `fast_us_lane_session`")
    return {"rate": rate, "peak": peak}


def peak_at(peak_pts: list[tuple[float, float]], peak_meas: float, lanes_meas: float, lanes: float) -> float:
    """The peak a worker at L lanes: the measured peak plus the bench's fitted slope in lanes (none: the measured
    peak, which the report labels unmeasured at L)."""
    if len({p[0] for p in peak_pts}) < 2:
        return peak_meas
    slope = float(np.polyfit([p[0] for p in peak_pts], [p[1] for p in peak_pts], 1)[0])
    return peak_meas + max(0.0, slope) * (lanes - lanes_meas)


# ---------------------------------------------------------------------------------------------- R1: curtailment
# Units: one clause of one history, its full-J statistic minus its threshold, in units of its full-J coin sd. Given the
# history, z = (mu - w) / u; the pilot's statistic A ~ N(z, 1 / f) (f = J1 / J), the full one T ~ N(z, 1), and
# cov(A, T) = 1 (T = f A + (1 - f) B, B the later seeds' mean, independent of A given the history: every coin key
# carries its start and seed). Across histories z ~ N(m, v^2). Stop for a pass when A >= t_p, for a fail when
# A <= -t_f; t = k sqrt((1 - f) / f), the flat-prior predictive's scale.
def _bvn(x: float, y: float, var_x: float, var_y: float, cov: float) -> float:
    return float(stats.multivariate_normal(mean=[0.0, 0.0], cov=[[var_x, cov], [cov, var_y]]).cdf([x, y]))


def _scale(f: float) -> float:
    return math.sqrt((1.0 - f) / f)


def pass_error(z: float, f: float, k: float) -> float:
    """P(A >= t_p and T < 0 | z): a pass recorded at the pilot that full J would fail."""
    t = k * _scale(f)
    return max(0.0, float(stats.norm.cdf(-z)) - _bvn(t - z, -z, 1.0 / f, 1.0, 1.0))


def fail_error(z: float, f: float, k: float) -> float:
    """P(A <= -t_f and T >= 0 | z): a fail recorded at the pilot that full J would pass."""
    t = k * _scale(f)
    return max(0.0, float(stats.norm.cdf((-t - z) * math.sqrt(f))) - _bvn(-t - z, -z, 1.0 / f, 1.0, 1.0))


Z_GRID = np.linspace(-6.0, 6.0, 241)


def worst_error(err, f: float, k: float) -> float:
    """The largest per-history error over the history's z (a grid fine enough for the smooth maximum)."""
    return max(err(float(z), f, k) for z in Z_GRID)


@functools.lru_cache(maxsize=None)
def threshold(f: float, eps: float, side: str) -> float:
    """The least k whose worst per-history error is at most eps (the error falls in k)."""
    err = pass_error if side == "pass" else fail_error
    return float(optimize.brentq(lambda k: worst_error(err, f, k) - eps, 0.0, 12.0, xtol=1e-6))


def curtail_population(m: float, v: float, f: float, k_p: float, k_f: float) -> dict[str, float]:
    """Across histories (z ~ N(m, v^2)): a recorded pass at the pilot (a), a recorded fail (b), undecided (q), the
    full-J pass rate among the undecided (r), the true rate p and the curtailed rate's expectation (a + q r)."""
    va, vt, cv = v * v + 1.0 / f, v * v + 1.0, v * v + 1.0
    tp, tf = k_p * _scale(f), k_f * _scale(f)
    Fa = lambda x: float(stats.norm.cdf((x - m) / math.sqrt(va)))          # noqa: E731
    p = float(stats.norm.cdf(m / math.sqrt(vt)))
    a, b = 1.0 - Fa(tp), Fa(-tf)
    q = max(0.0, 1.0 - a - b)
    both_lo = _bvn(tp - m, -m, va, vt, cv)                                  # A < t_p and T < 0
    t_ge0_a_ge = 1.0 - Fa(tp) - float(stats.norm.cdf(-m / math.sqrt(vt))) + both_lo
    t_ge0_a_le = Fa(-tf) - _bvn(-tf - m, -m, va, vt, cv)
    r = (p - t_ge0_a_ge - t_ge0_a_le) / q if q > 1e-15 else 0.0
    return {"a": a, "b": b, "q": q, "r": min(1.0, max(0.0, r)), "p": p, "curtailed": a + q * min(1.0, max(0.0, r))}


def m_for_power(p: float, v: float) -> float:
    """The mean z giving true power p at spread v: p = Phi(m / sqrt(1 + v^2))."""
    return float(stats.norm.ppf(p)) * math.sqrt(1.0 + v * v)


@functools.lru_cache(maxsize=None)
def passing_count(n: int, target: float, conf: float = T.CONFS[0]) -> int:
    """The least count whose one-sided Clopper-Pearson lower bound at `conf` reaches `target` (n + 1: none)."""
    for x in range(n + 1):
        if T.cp_lower(x, n, conf) >= target:
            return x
    return n + 1


def line_pass_prob_r1(n: int, n_x: int, pop: dict[str, float], target: float) -> float:
    """P(the curtailed line passes): U ~ Bin(n, q) undecided; min(U, n_x) extended, each a full-J pass with r; the
    rest of the undecided scored a fail; the decided a pass with a / (a + b); the bound at `target`."""
    c = passing_count(n, target)
    if c > n:
        return 0.0
    a, b, q, r = pop["a"], pop["b"], pop["q"], pop["r"]
    s = a / (a + b) if a + b > 0 else 0.0
    total = 0.0
    for u in range(n + 1):
        pu = float(stats.binom.pmf(u, n, q))
        if pu < 1e-14:
            continue
        dpm = stats.binom.pmf(np.arange(n - u + 1), n - u, s)
        e = min(u, max(0, n_x))
        epm = stats.binom.pmf(np.arange(e + 1), e, r)
        conv = np.convolve(dpm, epm)
        total += pu * float(conv[c:].sum())
    return total


# ---------------------------------------------------------------------------------------------- the report
def report(c_meas: float, lanes_meas: float, peak_mb: float, free_gb: float, cores: int, bench: dict | None,
           mac_workers: int = 0, mac_speed: float = 0.0) -> str:
    sh = shapes()
    n = T.least_histories(MARGIN, T.CONFS[0])
    w_meas = T.workers_by_e320(free_gb, peak_mb, cores)
    out = [f"H3-D redesign costing (arithmetic; cap {T.CAP_HOURS} h, planned {T.PLAN_FRACTION:g} of it; n = {n} "
           f"histories, the margin-{MARGIN} size; J = {J})",
           f"lane-sessions a seed: held-out-shaped with H_g {sh['su_g']}, without {sh['su_ng']}; D1 at stride "
           f"{D1_STRIDE} without H_g {sh['su_d1']}; the pipeline's search-shaped at stride {PIPE_START_STRIDE} "
           f"{sh['ss_pipe']}",
           f"one D3 S2 history at full J after R0 ({ARMS_GATED} arms to H_g, {ARMS_UNGATED} without): "
           f"{full_j_history(sh):.3e} lane-sessions"]
    # the rate at more lanes
    if bench:
        ci, o = fit_rate(bench["rate"])
        share = overhead_share(ci, o, lanes_meas)
        shares = (share,)
        out.append(f"rate model fitted by key from the bench (a worktree measurement on synthetic fixtures): the "
                   f"per-call share at {lanes_meas:g} lanes {share:.3f}")
    else:
        shares = OVERHEAD_SHARE_GRID
        out.append("no bench log: c(L) over a HYPOTHETICAL grid of the per-call share at the measured lane count "
                   f"{shares} (never a measurement)")
    mac = mac_workers * mac_speed
    out.append(f"workers: E-320 (4) at the measured peak {w_meas}" + (f"; the Mac adds {mac:g} PC-worker equivalents"
                                                                       if mac else "; the Mac not counted"))
    base = sum(T.parts(n, sh["su_g"], T.lane_sessions_per_seed(sh["N_search"], gate=None)).values())
    r0 = parts_r0(n, sh)
    out.append("The trimmed design and R0 at the measured rate and lane count (wall hours; the factor still missing "
               "to fit):")
    wm = w_meas + mac
    out.append(f"  trimmed (E-330's price)      {base:.3e} | {T.wall_hours(base, c_meas, wm):.0f} h | x"
               f"{missing_factor(base, c_meas, wm):.1f}")
    for k_, v_ in r0.items():
        out.append(f"  {k_:<28} {v_:.3e} | {T.wall_hours(v_, c_meas, wm):.0f} h")
    tot0 = sum(r0.values())
    out.append(f"  {'R0 total':<28} {tot0:.3e} | {T.wall_hours(tot0, c_meas, wm):.0f} h | x"
               f"{missing_factor(tot0, c_meas, wm):.1f}")
    out.append("R0 total at L lanes a call (h; W by E-320 (4) at the peak at L):")
    for sh_ in shares:
        cells = []
        for L in LANES_GRID:
            c_L = rate_at(c_meas, lanes_meas, sh_, L)
            pk = peak_at(bench["peak"] if bench else [], peak_mb, lanes_meas, L)
            wL = T.workers_by_e320(free_gb, pk, cores) + mac
            cells.append(f"L={L}: {T.wall_hours(tot0, c_L, wL):.0f} (W={wL:g}, x{missing_factor(tot0, c_L, wL):.1f})"
                         if wL > 0 else f"L={L}: no worker")
        out.append(f"  share {sh_:g}: " + "; ".join(cells))
    # R1
    out.append(f"R1, per-history curtailment (EPS_PASS {EPS_PASS}, EPS_FAIL {EPS_FAIL}; the line's bound at pi* + "
               f"EPS_PASS): thresholds k and the undecided share q at true power pi* + {MARGIN} by v:")
    for j1 in J1_GRID:
        f = j1 / J
        kp, kf = threshold(f, EPS_PASS, "pass"), threshold(f, EPS_FAIL, "fail")
        qs = []
        for v in V_GRID:
            pop = curtail_population(m_for_power(PI + MARGIN, v), v, f, kp, kf)
            qs.append(f"v={v:g}: {pop['q']:.3f}")
        out.append(f"  J1={j1}: k_p {kp:.3f}, k_f {kf:.3f}; " + "; ".join(qs))
    best_share = max(shares)
    c_best = rate_at(c_meas, lanes_meas, best_share, LANES_GRID[-1])
    w_best = T.workers_by_e320(free_gb, peak_at(bench["peak"] if bench else [], peak_mb, lanes_meas, LANES_GRID[-1]),
                               cores) + mac
    out.append(f"R1's extensions affordable (n_x) at the measured rate and W {wm:g}, and at L = {LANES_GRID[-1]} with "
               f"share {best_share:g} (c {c_best:.1f} us, W {w_best:g}); the line's pass probability at pi* + {MARGIN} "
               f"and at pi* there, by v:")
    for j1 in J1_GRID:
        f = j1 / J
        kp, kf = threshold(f, EPS_PASS, "pass"), threshold(f, EPS_FAIL, "fail")
        nx_m = affordable_extensions(n, j1, sh, c_meas, wm) if wm > 0 else -1
        nx_b = affordable_extensions(n, j1, sh, c_best, w_best) if w_best > 0 else -1
        cells = []
        for v in V_GRID:
            hi = curtail_population(m_for_power(PI + MARGIN, v), v, f, kp, kf)
            lo = curtail_population(m_for_power(PI, v), v, f, kp, kf)
            if nx_b >= N_CHECK:
                cells.append(f"v={v:g}: {line_pass_prob_r1(n, nx_b, hi, PI + EPS_PASS):.3f}/"
                             f"{line_pass_prob_r1(n, nx_b, lo, PI + EPS_PASS):.3f}")
        out.append(f"  J1={j1}: n_x {nx_m} (measured) / {nx_b} (L={LANES_GRID[-1]})"
                   + ("; " + "; ".join(cells) if cells else "; below the validation's N_CHECK: does not fit"))
    out.append("The break-even rate (us a lane-session) at which R0 (R1's worst case, every history extended), and R1's "
               "pilot and fixed parts with no extension, fit the planned cap at W:")
    for w in sorted({wm, w_best}):
        if w > 0:
            out.append(f"  W={w:g}: R0 {T.PLAN_FRACTION * T.CAP_HOURS * w * 3.6e9 / tot0:.2f}; R1 pilot alone at "
                       f"J1={J1_GRID[0]} " + f"{T.PLAN_FRACTION * T.CAP_HOURS * w * 3.6e9 / sum(parts_r1(n, J1_GRID[0], 0, sh).values()):.2f}")
    r2 = parts_r2(sh)
    out.append("R2, the formula reading (W42-R2's conjoint power at delta*, the S2 check beside it), at the measured "
               "rate and W:")
    for k_, v_ in r2.items():
        out.append(f"  {k_:<28} {v_:.3e} | {T.wall_hours(v_, c_meas, wm):.1f} h")
    tot2 = sum(r2.values())
    out.append(f"  {'R2 total':<28} {tot2:.3e} | {T.wall_hours(tot2, c_meas, wm):.1f} h | fits: "
               f"{T.wall_hours(tot2, c_meas, wm) <= T.PLAN_FRACTION * T.CAP_HOURS}")
    out.append(f"The floor's cost: the size rule without the floor at margin {MARGIN} gives n = "
               f"{least_histories_unfloored(MARGIN, T.CONFS[0])} (the floor {T.FLOOR} binds; E-319 (3)(d) keeps it)")
    return "\n".join(out)


def least_histories_unfloored(margin: float, conf: float, lines: int = T.POWER_LINES, cap: int = 5000) -> int:
    """E-316 (3)(f)'s rule with no floor: the least n from which every size to twice it holds the union rule."""
    p = PI + margin
    for n in range(1, cap):
        if all(T.joint_union(m, p, conf, lines) >= T.PROB for m in range(n, T.HOLD * n + 1)):
            return n
    raise ValueError("no size up to the cap meets the rule")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate-log", type=Path, required=True, help="Q-237's identity log (the measured rate, by key)")
    ap.add_argument("--free-gb", type=float, required=True, help="free memory at the run's start (E-320 (4))")
    ap.add_argument("--cores", type=int, default=12)
    ap.add_argument("--bench-log", type=Path, action="append", default=[],
                    help="the fast-path bench's --fast-only output(s), at two or more lane counts")
    ap.add_argument("--mac-workers", type=int, default=0)
    ap.add_argument("--mac-speed", type=float, default=0.0, help="the Mac's lane-sessions a second over the PC's, a worker")
    a = ap.parse_args(argv)
    lines = a.rate_log.read_text(encoding="utf-8", errors="replace").splitlines()
    got = T.read_rate_log(lines)
    lanes_meas = max(float(json.loads(ln)["lanes"]) for ln in lines
                     if ln.strip().startswith("{") and '"stage": "rate"' in ln)
    bench = None
    if a.bench_log:
        bl: list[str] = []
        for p in a.bench_log:
            bl += p.read_text(encoding="utf-8", errors="replace").splitlines()
        bench = read_bench(bl)
    print(report(got["c_us"], lanes_meas, got["peak_mb"], a.free_gb, a.cores, bench, a.mac_workers, a.mac_speed))
    print(f"read by key from {a.rate_log.name}: c {got['c_us']} us at {lanes_meas:g} lanes (the slowest baseline), "
          f"peak {got['peak_mb']} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""H3-D's run-plan arithmetic (Q-235; the red team's B-2 and B-3 on the draft): what each deciding count can show at
the sizes `extended/h3d_seeds.py` declares, before the pin. Prints from declared constants only -- no bar, no
outcome, no draw. `tests/test_h3d_draft.py` holds the draft's Appendix A equal to this script's output line for line.

    python docs/plans/scripts/three_way/h3d_plan.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import family_stats  # noqa: E402
from extended import h3d_seeds as D  # noqa: E402
from extended import three_way_h3a as H  # noqa: E402

K = 13
ALPHA = 0.05 / (K * (K + 1))
PI = family_stats.MDL_POWER
D1_COUNTS = 2 * 2 * 1 * 1 * len(H.LEVELS)            # null classes x classes x form x bound x levels
D3_DECIDING = (1 + 1 + len(H.P4_A)) * 2 + 2 + 1       # (P1, P3, P4 at each a) x classes, E-015 x classes, pipeline
SIZE_CONTROLS = 2                                     # the plant at 0, a class each


def cp_lower(x: int, n: int, conf: float) -> float:
    return 0.0 if x == 0 else float(stats.beta.ppf(1.0 - conf, x, n - x + 1))


def cp_upper(x: int, n: int, conf: float) -> float:
    return 1.0 if x == n else float(stats.beta.ppf(conf, x + 1, n - x))


def smallest_flagged(n: int, level: float, conf: float) -> int:
    """The fewest rejections whose one-sided lower bound at `conf` lies above `level`."""
    return next(x for x in range(n + 1) if cp_lower(x, n, conf) > level)


def rate_at(n: int, c: int, prob: float) -> float:
    """The true rate at which a count of at least c out of n occurs with probability `prob`."""
    return float(optimize.brentq(lambda r: stats.binom.sf(c - 1, n, r) - prob, 1e-12, 1 - 1e-12))


def report() -> str:
    out = ["H3-D's plan arithmetic (declared constants only; k = 13, alpha = 0.05 / (13 x 14))"]
    a_n = D.D1_R_CLASS * (D.D1_M // D.J_PRIME)
    d_n = D.D1_R_CLASS * ((D.D1_M // 2) // D.J_PRIME)
    out.append(f"D1: J' = {D.J_PRIME}, M = {D.D1_M} a history, {D.D1_R_CLASS} histories a class; pooled n: antithetic "
               f"{a_n}, disjoint {d_n}; floor {D.D1_N_MIN}; the stop at confidence 1 - 0.05/{D1_COUNTS}")
    conf = 1 - 0.05 / D1_COUNTS
    for cls, n in (("antithetic", a_n), ("disjoint", d_n)):
        for lv in H.LEVELS:
            c = smallest_flagged(n, lv, conf)
            half = rate_at(n, c, 0.5)
            lax = stats.binom.sf(c - 1, n, min(D.LAX_FACTOR * lv, 1.0))
            out.append(f"  {cls:<10} n={n:<4} level={lv:<6} smallest flagged count={c:<3} rate flagged half the time="
                       f"{half / lv:.2f} x level; the lax control (rate {D.LAX_FACTOR:g} x level) flagged with "
                       f"probability {lax:.4f}")
    n3 = D.D3_R_CLASS * D.D3_REPS
    conf3 = 1 - 0.05 / D3_DECIDING
    c3 = next(x for x in range(n3 + 1) if cp_lower(x, n3, conf3) >= PI)
    out.append(f"D3: {D3_DECIDING} deciding power rates, each n={n3} draws (floor {D.D3_N_MIN}), passing when the "
               f"one-sided lower bound at 1 - 0.05/{D3_DECIDING} is at least pi*={PI}: smallest passing count={c3}; "
               f"a rate passes with probability 0.5 at true power {rate_at(n3, c3, 0.5):.4f} and 0.8 at "
               f"{rate_at(n3, c3, 0.8):.4f}")
    np_ = D.PIPE_R
    cp = next(x for x in range(np_ + 1) if cp_lower(x, np_, conf3) >= PI)
    out.append(f"  the pipeline: n={np_} worlds (floor {D.PIPE_N_MIN}), smallest passing count={cp}")
    conf0 = 1 - 0.05 / SIZE_CONTROLS
    c0 = smallest_flagged(n3, ALPHA, conf0)
    out.append(f"  the size control (plant 0): n={n3} a class, a laxity when the lower bound at 1 - 0.05/"
               f"{SIZE_CONTROLS} exceeds alpha: smallest flagged count={c0}")
    nf = D.FULLJ_R * D.FULLJ_REPS
    out.append(f"  the full-J check: n={nf} draws (floor {D.FULLJ_N_MIN}); the formula's power must lie inside the "
               f"two-sided 99 % interval: at {int(0.8 * nf)} of {nf} that is [{cp_lower(int(0.8 * nf), nf, 0.995):.4f},"
               f" {cp_upper(int(0.8 * nf), nf, 0.995):.4f}]")
    out.append(f"S2: mean block {D.D_MEAN_BLOCK} sessions; J = {D.J} (wave42.TEST_SEEDS); D2: {D.D2_R_CLASS} histories "
               f"a class, M = {D.D2_M}, the shortcut on the first {D.D2_SHORTCUT}; D3: {D.D3_R_CLASS} histories a "
               f"class, {D.D3_REPS} seed sets of J; P3's pool {D.P3_POOL_SETS} x J; the grid {D.SIZE_MULTIPLES} x delta*")
    out.append("H3-D's seed uses (extended/h3d_seeds.USES): name | role | kind | part | field ranges [lo, hi)")
    for u in D.USES:
        rng = ", ".join(f"{f} [{lo}, {hi})" for f, (lo, hi) in u.ranges.items())
        out.append(f"  {u.name} | {u.role} | {u.kind} | {u.part} | {rng}")
    return "\n".join(out)


if __name__ == "__main__":
    print(report())

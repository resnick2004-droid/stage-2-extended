r"""H3-D's deciding rules as declared arithmetic (Q-235, text 3; E-316 (3)(a), (b)): each clause's rule on its counts,
and its operating characteristic -- what a clause passes with at a declared truth. Exact binomial arithmetic only: no
draw, no bar, no outcome. `docs/plans/scripts/three_way/h3d_plan.py` prints from it (the draft's Appendix A), and
H3-D's runner decides with it.

- **A power line** (P1, P3, P4 at each a, on each class; the pipeline) passes when the one-sided Clopper-Pearson lower
  bound of its pass rate at confidence `POWER_CONF` (0.95, no split: the gate passes only when every line passes, so
  each line's own level bounds the gate's false pass -- the intersection-union principle, CHARTER 3.8 (b)) is at least
  pi\*. **Its n counts histories** (or worlds), one replicate each: the history is the replicate (N-2), so for a
  history law H the pass indicators are i.i.d. Bernoulli(the power averaged over H) and the bound is exact whatever
  the spread of power between histories.
- **E-015's clause** passes at its point estimate: the equal design's joint-limit pass rate at least pi\*; the
  one-sided bound is printed beside, never deciding (F-13 cf0de24 l.865-866; CHARTER 2, O-5).
- **A size control** (the plant at zero) is lax when its one-sided lower bound at `SIZE_CONF` is above alpha.
- **D1's stop** is lax when a pooled count's one-sided lower bound at `D1_CONF` is above its level (pooled over seed
  sets and histories, valid by stochastic dominance when the rule is conditionally valid on every history).
"""
from __future__ import annotations

import functools
import math
from typing import Sequence

from scipy import optimize, stats

from extended import family_stats

PI = family_stats.MDL_POWER
K = 13
ALPHA = 0.05 / (K * (K + 1))
POWER_CONF = 0.95
SIZE_CONF = 1 - 0.05 / 2
D1_CONF = 1 - 0.05 / 12
FULLJ_CONF = 0.99                     # two-sided


def cp_lower(x: int, n: int, conf: float) -> float:
    """The one-sided Clopper-Pearson lower bound of x successes in n at confidence `conf`."""
    return 0.0 if x <= 0 else float(stats.beta.ppf(1.0 - conf, x, n - x + 1))


def cp_upper(x: int, n: int, conf: float) -> float:
    return 1.0 if x >= n else float(stats.beta.ppf(conf, x + 1, n - x))


def power_line_passes(x: int, n: int) -> bool:
    return cp_lower(x, n, POWER_CONF) >= PI


def smallest_passing(n: int, conf: float = POWER_CONF, target: float = PI) -> int:
    """The fewest passes of n whose lower bound reaches `target` (the bound rises with the count: bisection); n + 1
    when none does."""
    if cp_lower(n, n, conf) < target:
        return n + 1
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if cp_lower(mid, n, conf) >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


#: E-316 (3)(f), as amended: D3's histories a class are the least size at which **all the gate's power lines pass
#: together** with probability at least SIZE_PROB when every line's true power is pi* + SIZE_MARGIN -- holding at every
#: larger size up to SIZE_HOLD times it (a line's pass probability is not monotone in n, by the count's discreteness)
#: -- never below SIZE_FLOOR. The lines are taken as independent: their joint pass is then the product of their pass
#: probabilities. That is the conservative case for lines that rise together: each line's pass is an increasing event
#: of the histories' coin fields, and increasing events of independent coordinates are positively correlated (Harris's
#: inequality, the FKG inequality on a product measure), so their joint probability is at least the product.
SIZE_MARGIN = 0.03
#: the fallback margin, declared now: read by the same rule when the D-probe prices SIZE_MARGIN's size beyond the
#: budget -- chosen by price alone, before any D3 outcome; beyond it the probe reports and the lead rules under a new row
SIZE_MARGIN_FALLBACK = 0.05
SIZE_PROB = 0.8
SIZE_FLOOR = 200
SIZE_HOLD = 2
#: the gate's power lines: P1, P3 and P4 at each of three values of a, on each of two classes, and the pipeline
GATE_POWER_LINES = (1 + 1 + 3) * 2 + 1


@functools.lru_cache(maxsize=None)
def _passing(n: int) -> int:
    return smallest_passing(n)


def line_pass_prob(n: int, p: float) -> float:
    """A power line's pass probability at n histories and true power p."""
    c = _passing(n)
    return 0.0 if c > n else pass_prob(n, c, p)


def joint_pass_prob(n: int, p: float, lines: int = GATE_POWER_LINES) -> float:
    """The gate's power lines passing together at n histories each, every line at true power p, taken as independent
    (the conservative case, above)."""
    return line_pass_prob(n, p) ** lines


def least_histories(margin: float = SIZE_MARGIN, prob: float = SIZE_PROB, floor: int = SIZE_FLOOR,
                    hold: int = SIZE_HOLD, cap: int = 100_000, lines: int = GATE_POWER_LINES) -> int:
    """The declared size rule of E-316 (3)(f), by exact arithmetic: the least n >= floor with
    joint_pass_prob(n', pi* + margin, lines) >= prob for every n' in [n, hold n]; refused when no n up to the cap
    meets it."""
    p = PI + margin
    n = floor
    while n <= cap:
        top = hold * n
        bad = next((m for m in range(n, top + 1) if joint_pass_prob(m, p, lines) < prob), None)
        if bad is None:
            return n
        n = bad + 1                                      # no size at or below a failing one can hold
    raise ValueError("no size up to the cap meets the rule")


def e015_passes(x: int, n: int) -> bool:
    """At its point estimate (E-316 (3)(a))."""
    return x >= PI * n


def size_control_lax(x: int, n: int, level: float = ALPHA) -> bool:
    return cp_lower(x, n, SIZE_CONF) > level


def smallest_flagged(n: int, level: float, conf: float) -> int:
    return next(x for x in range(n + 1) if cp_lower(x, n, conf) > level)


def pass_prob(n: int, c: int, p: float) -> float:
    """P(Binomial(n, p) >= c)."""
    return float(stats.binom.sf(c - 1, n, p))


def rate_at(n: int, c: int, prob: float) -> float:
    """The true rate at which a count of at least c of n occurs with probability `prob`."""
    return float(optimize.brentq(lambda r: pass_prob(n, c, r) - prob, 1e-12, 1 - 1e-12))


def e015_pass_prob(n: int, q: float) -> float:
    return pass_prob(n, math.ceil(PI * n - 1e-12), q)


def clustered_pass_prob(histories: int, sets: int, law: Sequence[tuple[float, float]], c: int) -> float:
    """The planted control (N-2): P(the pooled count over `histories` histories of `sets` seed sets each reaches c),
    each history's power drawn from the discrete law [(probability, power), ...] -- the exact convolution."""
    one = [0.0] * (sets + 1)
    for w, p in law:
        for k in range(sets + 1):
            one[k] += w * float(stats.binom.pmf(k, sets, p))
    dist = [1.0]
    for _ in range(histories):
        nxt = [0.0] * (len(dist) + sets)
        for i, a in enumerate(dist):
            if a:
                for k, b in enumerate(one):
                    nxt[i + k] += a * b
        dist = nxt
    return float(sum(dist[c:]))


def law_mean(law: Sequence[tuple[float, float]]) -> float:
    return sum(w * p for w, p in law)


#: the planted control's law: power varying by history, its average below pi* (the draft's section 10)
CONTROL_LAW: tuple[tuple[float, float], ...] = ((0.5, 0.95), (0.5, 0.61))

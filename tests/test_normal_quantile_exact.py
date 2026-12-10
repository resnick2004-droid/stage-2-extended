"""Q-266 (E-376 (3)): `survey_parts.REALISED_Z` held to the exact normal quantile, computed without scipy.

The Mac's first parity run failed `tests/test_realised_gate.py::test_the_declared_quantile_is_its_recomputation` (and
the two checks that compare the same pair): scipy 1.18.1's `norm.ppf(1 - REALISED_ALPHA)` returned the double one
below the declared constant on darwin/arm64, and the declared constant on win32/AMD64 -- the same scipy and numpy on
both. Which one is right is a question of arithmetic, not of platform: this test computes the quantile of the double
`1 - REALISED_ALPHA` to sixty significant digits in `decimal` (Phi by its everywhere-convergent series, Newton's
steps), and holds the declared constant to the double nearest it. Neither scipy nor the platform's libm is used, so it
gives one answer everywhere. The existing exact-equality tests are left as they are: whether they keep scipy as the
oracle is the lead's ruling (the hand-back's proposal).
"""
from __future__ import annotations

import math
from decimal import Decimal, localcontext

from extended import survey_parts as SP

PREC = 60


def _pi() -> Decimal:
    """pi to the context's precision (the `decimal` documentation's recipe)."""
    with localcontext() as ctx:
        ctx.prec += 2
        three = Decimal(3)
        lasts, t, s, n, na, d, da = 0, three, three, 1, 0, 0, 24
        while s != lasts:
            lasts = s
            n, na = n + na, na + 8
            d, da = d + da, da + 32
            t = (t * n) / d
            s += t
    return +s


def _density(x: Decimal, pi: Decimal) -> Decimal:
    return (-(x * x) / 2).exp() / (2 * pi).sqrt()


def _cdf(x: Decimal, pi: Decimal) -> Decimal:
    """Phi(x) = 1/2 + phi(x) (x + x^3/3 + x^5/(3*5) + ...), convergent for every x."""
    term = s = x
    k = 1
    eps = Decimal(10) ** -(PREC - 2)
    while True:
        k += 2
        term = term * x * x / k
        if abs(term) < eps:
            break
        s += term
    return Decimal(1) / 2 + _density(x, pi) * s


def exact_quantile(p: Decimal, start: float) -> Decimal:
    """The standard normal's p quantile to about `PREC` digits, by Newton's steps from `start`."""
    with localcontext() as ctx:
        ctx.prec = PREC
        pi = _pi()
        x = Decimal(start)
        for _ in range(8):
            x = x - (_cdf(x, pi) - p) / _density(x, pi)
        return +x


def nearest_double(x: Decimal) -> float:
    """The double nearest `x` (Python's Decimal-to-float conversion rounds correctly)."""
    return float(x)


def test_the_declared_quantile_is_the_double_nearest_the_exact_one():
    p = Decimal(1.0 - SP.REALISED_ALPHA)            # the double the code hands norm.ppf, exactly
    q = exact_quantile(p, SP.REALISED_Z)
    assert nearest_double(q) == SP.REALISED_Z
    # the neighbours are farther from the exact quantile: the declared double is the one correctly rounded
    lo, hi = math.nextafter(SP.REALISED_Z, 0.0), math.nextafter(SP.REALISED_Z, 2.0)
    d = abs(Decimal(SP.REALISED_Z) - q)
    assert d < abs(Decimal(lo) - q) and d < abs(Decimal(hi) - q)


def test_the_oracle_tells_one_double_from_the_next():
    """The positive controls: the double below (the Mac's scipy value) is refused, and the exact quantile of the real
    number 0.95 -- not the double the code uses -- rounds to another double, so the oracle reads its input exactly."""
    lo = math.nextafter(SP.REALISED_Z, 0.0)
    q = exact_quantile(Decimal(1.0 - SP.REALISED_ALPHA), SP.REALISED_Z)
    assert nearest_double(q) != lo
    q_real = exact_quantile(Decimal(1) - Decimal(str(SP.REALISED_ALPHA)), SP.REALISED_Z)
    assert nearest_double(q_real) != SP.REALISED_Z and q_real > q
    # Phi at the declared double is within one double's step of 1 - alpha (a check on Phi itself)
    with localcontext() as ctx:
        ctx.prec = PREC
        pi = _pi()
        step = Decimal(math.ulp(SP.REALISED_Z)) * _density(Decimal(SP.REALISED_Z), pi)
        assert abs(_cdf(Decimal(SP.REALISED_Z), pi) - Decimal(1.0 - SP.REALISED_ALPHA)) < step

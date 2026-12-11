"""Q-294, Q-296: the trigger screen's statistic, its kill lines, the choice rule and the ranking rule (F-15 sections 9
and 11; F-14's pooled form kept beside) -- closed-form, nothing drawn.

    from extended import ts_stats as ST
    b = ST.balanced(excess, sides, years, sessions, weeks, Y=("2020", "2021"))   # e_bal, e_bal_y, SE_s, SE_w, n_eff
    s = ST.clustered(excess, sessions, weeks)          # the pooled e_bar with F-14's ratio-form SE (beside)
    ST.lb(b, n_list=4)                                 # e_bal - t* SE, t* Student's t at 1 - 0.025 / N_list, G - 1 df
    ST.k_lines(trades, years)                          # K1 (with its per-side line) to K3, overall and by year
    picks = ST.choose(rows)                            # stage B: one pick a category, on e_bal
    short = ST.rank(rows)                              # stage C: the short list (at most N_list, the six new ones)

**The deciding statistic, e_bal** (section 9 (f), the lead's ruling on the red team's B-1): for a variant on a half's
years Y, e_bal,y = (e_bar_L,y + e_bar_S,y) / 2, e_bar_s,y the mean excess of its side-s trades in year y, and **e_bal =
the mean of e_bal,y over Y**; it is undefined (NaN) when a (side, year) of Y holds no trade -- K1's per-side line
kills such a variant. **Its SE is the clustered linearisation**: session d's influence value
u_d = (1 / |Y|) x sum over the sides s of (E_s,d - e_bar_s,y n_s,d) / (2 N_s,y), y = y(d), and SE_s^2 = D / (D - 1) x
sum u_d^2 over the D sessions holding a trade; SE_w the same with the ISO weeks of the sessions' trading dates as
clusters (U_g the sum of u_d over week g); **SE is the larger**, G its clusters' count. n_eff = s^2 / SE^2, s^2 the
variance of the excesses about their own (side, year) means -- an interpretation: divided by N - K, K the (side, year)
cells estimated (2 |Y|), the unbiased form; the declaration names no divisor. `by_year=False` is the calibration's
mutation (vi) (one mean a side over the whole half); `unclustered=True` its mutation (i) (each trade its own cluster).

**Beside, deciding nothing:** the pooled e_bar = sum E_d / sum n_d with F-14's ratio-form SE (`clustered`), the
calibration's mutation (v).

**The score** of both rules is (e_bal - SE) / (1 + w); ties: more trades, then the lower id in section 6's order.
**The choice rule** (stage B): in each category, among variants passing K1 to K3 on the choice years, the largest
score is the pick; a pick whose e_bal is at or below zero is not frozen (the category closes). **The ranking rule**
(stage C): a frozen pick is eligible when its category is one of the six new ones (`ts_screen.LIST_CATEGORIES`), K1
to K3 hold in each ranking year and e_bal over both is above zero; the eligible are ranked by the score on the ranking
years and the first N_list listed. `p14`'s and `rl3`'s picks are never listed; `places` gives every pick the place the
same rule would give it over all eight categories (reported beside). **The gap flag** (`gap_flag`): a listed pick
whose e_bal under the gap rebook (`e_bal_gap`) is at or below zero.

**The kill lines** (section 11): K1 at least 100 trades **and at least 50 of each side** in each year named; K2 the
share of trades reaching the 15:10 flatten or a window's flatten (`unresolved`) at most 5 % overall and in each year;
K3 at least 90 % of trades with their realised risk within 10 % of intended (`risk_ok`), overall and in each year (the
safe reading: section 11 writes "overall and in each year" for K2 and nothing for K3).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from scipy import stats as _st

from extended import ts_screen as TSS

TASK = "Q-296"


@dataclass(frozen=True)
class Clustered:
    n: int
    e_bar: float
    se_s: float
    se_w: float
    se: float
    D: int
    G_w: int
    G: int
    by: str
    s2: float
    n_eff: float


def cluster_se(e: np.ndarray, keys: Sequence[Any]) -> tuple[float, int]:
    """(SE, clusters) of the ratio mean under the declared form; NaN with fewer than two clusters."""
    e = np.asarray(e, dtype=float)
    if e.size == 0:
        return float("nan"), 0
    uniq: dict[Any, int] = {}
    idx = np.array([uniq.setdefault(k, len(uniq)) for k in keys], dtype=np.int64)
    D = len(uniq)
    E = np.bincount(idx, weights=e, minlength=D)
    nd = np.bincount(idx, minlength=D).astype(float)
    N = float(nd.sum())
    if D < 2:
        return float("nan"), D
    eb = float(E.sum() / N)
    v = D / (D - 1.0) * float(((E - eb * nd) ** 2).sum()) / (N * N)
    return math.sqrt(v), D


def clustered(e: Sequence[float], sessions: Sequence[Any], weeks: Sequence[Any], *,
              unclustered: bool = False) -> Clustered:
    """Section 9's statistic (the module docstring). `unclustered=True` is the calibration's mutation (i): the whole
    deciding SE replaced by the trade-level SE (each trade its own cluster)."""
    x = np.asarray(e, dtype=float)
    n = int(x.size)
    if n == 0:
        nan = float("nan")
        return Clustered(0, nan, nan, nan, nan, 0, 0, 0, "", nan, nan)
    eb = float(x.mean())
    s2 = float(x.var(ddof=1)) if n > 1 else float("nan")
    se_s, D = cluster_se(x, list(sessions))
    se_w, G_w = cluster_se(x, list(weeks))
    if unclustered:
        se, G, by = (math.sqrt(s2 / n) if n > 1 else float("nan")), n, "trade"
    elif se_w > se_s:
        se, G, by = se_w, G_w, "week"
    else:
        se, G, by = se_s, D, "session"
    n_eff = s2 / (se * se) if se and math.isfinite(se) and se > 0 else float("nan")
    return Clustered(n, eb, se_s, se_w, se, D, G_w, G, by, s2, n_eff)


LONG, SHORT = 1, -1
SIDE_NAMES = {LONG: "long", SHORT: "short"}
HALF = "half"                    # mutation (vi)'s one pseudo-year


@dataclass(frozen=True)
class Balanced:
    """e_bal and its linearised SE (the module docstring); `means` and `counts` per (side, year)."""

    n: int
    e_bal: float
    e_bal_y: dict
    means: dict
    counts: dict
    se_s: float
    se_w: float
    se: float
    D: int
    G_w: int
    G: int
    by: str
    s2: float
    n_eff: float
    defined: bool


def _sum_sq_clusters(c: np.ndarray, keys: Sequence[Any]) -> tuple[float, int]:
    uniq: dict[Any, int] = {}
    idx = np.array([uniq.setdefault(k, len(uniq)) for k in keys], dtype=np.int64)
    U = np.bincount(idx, weights=c, minlength=len(uniq))
    G = len(uniq)
    if G < 2:
        return float("nan"), G
    return math.sqrt(G / (G - 1.0) * float((U * U).sum())), G


def balanced(e: Sequence[float], sides: Sequence[int], years: Sequence[Any], sessions: Sequence[Any],
             weeks: Sequence[Any], *, Y: Sequence[Any] | None = None, unclustered: bool = False,
             by_year: bool = True) -> Balanced:
    """Section 9's deciding statistic (the module docstring). `Y` the half's years (default: the years present);
    `by_year=False` balances each side over the whole half (mutation (vi)); `unclustered=True` takes each trade as
    its own cluster (mutation (i))."""
    x = np.asarray(e, dtype=float)
    sd = np.asarray(sides, dtype=int)
    n = int(x.size)
    yrs = [str(y) for y in years]
    Yd = tuple(str(y) for y in (Y if Y is not None else sorted(set(yrs))))
    if not by_year:
        yrs, Yd = [HALF] * n, (HALF,)
    nan = float("nan")
    if n and not set(np.unique(sd)) <= {LONG, SHORT}:
        raise ValueError("a trade's side is +1 or -1")
    cells = [(s, y) for y in Yd for s in (LONG, SHORT)]
    counts = {c: 0 for c in cells}
    sums = {c: 0.0 for c in cells}
    for xi, si, yi in zip(x, sd, yrs):
        c = (int(si), yi)
        if c not in counts:
            raise ValueError(f"a trade of year {yi} lies outside the half's years {Yd}")
        counts[c] += 1
        sums[c] += float(xi)
    means = {c: (sums[c] / counts[c] if counts[c] else nan) for c in cells}
    defined = n > 0 and all(counts[c] > 0 for c in cells)
    e_bal_y = {y: 0.5 * (means[(LONG, y)] + means[(SHORT, y)]) for y in Yd}
    if not defined:
        return Balanced(n, nan, e_bal_y, means, counts, nan, nan, nan, 0, 0, 0, "", nan, nan, False)
    e_bal = float(np.mean([e_bal_y[y] for y in Yd]))
    keys = list(zip(sd.tolist(), yrs))
    m = np.array([means[(int(s), y)] for s, y in keys])
    N = np.array([counts[(int(s), y)] for s, y in keys], dtype=float)
    c = (x - m) / (2.0 * N) / len(Yd)                  # each trade's part of its session's u_d
    se_s, D = _sum_sq_clusters(c, list(sessions))
    se_w, G_w = _sum_sq_clusters(c, list(weeks))
    K = len(cells)
    s2 = float(((x - m) ** 2).sum() / (n - K)) if n > K else nan
    if unclustered:
        se, G, by = _sum_sq_clusters(c, list(range(n)))[0], n, "trade"
    elif se_w > se_s:
        se, G, by = se_w, G_w, "week"
    else:
        se, G, by = se_s, D, "session"
    n_eff = s2 / (se * se) if se and math.isfinite(se) and se > 0 and math.isfinite(s2) else nan
    return Balanced(n, e_bal, e_bal_y, means, counts, se_s, se_w, se, D, G_w, G, by, s2, n_eff, True)


def t_star(G: int, n_list: int = TSS.N_LIST, *, alpha: float | None = None, normal: bool = False) -> float:
    """The one-sided quantile: at 1 - alpha (default 0.025 / N_list), Student's t on G - 1 degrees of freedom, or the
    normal law (`normal=True`: the calibration's mutation (iii))."""
    a = TSS.ONE_SIDED / float(n_list) if alpha is None else float(alpha)
    if normal:
        return float(_st.norm.ppf(1.0 - a))
    if G < 2:
        return float("nan")
    return float(_st.t.ppf(1.0 - a, G - 1))


def estimate(s: Clustered | Balanced) -> float:
    """The statistic's value: e_bal for the deciding form, e_bar for the pooled one."""
    return float(s.e_bal) if isinstance(s, Balanced) else float(s.e_bar)


def lb(s: Clustered | Balanced, n_list: int = TSS.N_LIST, *, alpha: float | None = None,
       normal: bool = False) -> float:
    return estimate(s) - t_star(s.G, n_list, alpha=alpha, normal=normal) * s.se


def p_value(est: float, se: float, G: int) -> float:
    """The one-sided p-value of the estimate against zero at Student's t on G - 1 degrees of freedom (beside)."""
    if not (math.isfinite(float(est)) and math.isfinite(float(se)) and se > 0 and G >= 2):
        return float("nan")
    return float(_st.t.sf(float(est) / float(se), int(G) - 1))


def score(e_bar: float, se: float, w: float) -> float:
    return (float(e_bar) - float(se)) / (1.0 + float(w))


# ------------------------------------------------------------------------------------------------ kill lines


def side_name(side: int) -> str:
    return SIDE_NAMES[int(side)]


def k1_holds(trades_by_year: Mapping[str, int], side_by_year: Mapping[str, Mapping[str, int]],
             years: Sequence[str]) -> bool:
    """K1 from its counts: at least K1_TRADES trades and at least K1_SIDE of each side in each year named."""
    return all(int(trades_by_year.get(str(y), 0)) >= TSS.K1_TRADES
               and all(int((side_by_year.get(str(y)) or {}).get(n, 0)) >= TSS.K1_SIDE for n in SIDE_NAMES.values())
               for y in years)


def k_lines(trades: Sequence[Mapping[str, Any]], years: Sequence[str]) -> dict[str, Any]:
    """K1 to K3 on one half's trades (rows with `year`, `side`, `unresolved`, `risk_ok`): each line and its counts."""
    by = {y: [t for t in trades if str(t["year"]) == str(y)] for y in years}
    n = {y: len(v) for y, v in by.items()}
    side_n = {y: {nm: sum(1 for t in v if int(t["side"]) == s) for s, nm in SIDE_NAMES.items()} for y, v in by.items()}
    k1 = k1_holds(n, side_n, years)

    def share(rows, key):
        return (sum(1 for t in rows if t[key]) / len(rows)) if rows else float("nan")

    flat = [share(trades, "unresolved")] + [share(by[y], "unresolved") for y in years]
    k2 = bool(trades) and all(not (f > TSS.K2_FLAT_MAX) for f in flat if not math.isnan(f))
    risk = [share(trades, "risk_ok")] + [share(by[y], "risk_ok") for y in years]
    k3 = bool(trades) and all(r >= TSS.K3_SHARE for r in risk if not math.isnan(r))
    return {"k1": bool(k1), "k2": bool(k2), "k3": bool(k3), "trades_by_year": n, "side_by_year": side_n,
            "flat_share": flat[0], "flat_by_year": dict(zip(years, flat[1:])), "risk_share": risk[0],
            "passes": bool(k1 and k2 and k3)}


# ------------------------------------------------------------------------------------------------ the rules


def _ok(r: Mapping[str, Any]) -> bool:
    return bool(r["passes"]) and math.isfinite(float(r["e_bal"])) and math.isfinite(float(r["se"]))


def _key(r: Mapping[str, Any], order: Mapping[str, int]) -> tuple:
    return (-score(r["e_bal"], r["se"], r["w"]), -int(r["trades"]), int(order[r["variant"]]))


def choose(rows: Iterable[Mapping[str, Any]], order: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
    """Stage B (section 9): rows of the choice years, one per variant, each with `variant`, `category`, `w`,
    `trades`, `e_bal`, `se` and `passes` (K1 to K3, K1 with its per-side line). The picks frozen: one a category at
    most, e_bal above zero, in section 6's category order."""
    order = order or TSS.order_of()
    best: dict[str, Mapping[str, Any]] = {}
    for r in rows:
        if not _ok(r):
            continue
        c = r["category"]
        if c not in best or _key(r, order) < _key(best[c], order):
            best[c] = r
    return [dict(best[c]) for c in TSS.CATEGORIES if c in best and float(best[c]["e_bal"]) > 0]


def staged_settings(rows: Iterable[Mapping[str, Any]], top: int | None = None,
                    order: Mapping[str, int] | None = None) -> list[str]:
    """Section 15's staged fallback, its second stage: from the rows read at (k_1, w = 1), one a setting, each
    category's best `top` (four) settings by section 9's rule at that bracket -- the rows the choice rule admits
    (K1 to K3 passed, e_bal and SE finite) in its order (score, then trades, then section 6's order) -- as setting ids
    in section 6's order. A category with fewer admitted rows gives fewer (an interpretation: the rule ranks only what
    it admits; e_bal above zero is the pick's own test, not the ranking's)."""
    order = order or TSS.order_of()
    top = TSS.STAGED_TOP if top is None else int(top)
    ok = [r for r in rows if _ok(r)]
    by: dict[str, list[Mapping[str, Any]]] = {}
    for r in sorted(ok, key=lambda r: _key(r, order)):
        by.setdefault(str(r["category"]), []).append(r)
    keep = {str(r["variant"]).rsplit(":", 2)[0]: int(order[r["variant"]]) for c in by for r in by[c][:top]}
    return sorted(keep, key=keep.get)


def _eligible(r: Mapping[str, Any], categories: Sequence[str]) -> bool:
    return str(r["category"]) in categories and _ok(r) and float(r["e_bal"]) > 0


def rank(rows: Iterable[Mapping[str, Any]], n_list: int = TSS.N_LIST,
         order: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
    """Stage C (section 9): rows of the frozen picks on the ranking years, each with `variant`, `category`, `w`,
    `trades`, `e_bal` and `se` over both years and `passes` (K1 to K3 in each ranking year). The short list, best
    first: only the six new categories (`ts_screen.LIST_CATEGORIES`) take a place."""
    order = order or TSS.order_of()
    ok = [r for r in rows if _eligible(r, TSS.LIST_CATEGORIES)]
    ok.sort(key=lambda r: _key(r, order))
    return [dict(r) for r in ok[:int(n_list)]]


def places(rows: Iterable[Mapping[str, Any]], order: Mapping[str, int] | None = None) -> dict[str, int | None]:
    """Every pick's place by the ranking rule's eligibility and order over all eight categories (reported beside:
    `p14`'s and `rl3`'s "place the rule would give it"); None when not eligible."""
    order = order or TSS.order_of()
    rows = list(rows)
    ok = sorted([r for r in rows if _eligible(r, TSS.CATEGORIES)], key=lambda r: _key(r, order))
    at = {str(r["variant"]): k + 1 for k, r in enumerate(ok)}
    return {str(r["variant"]): at.get(str(r["variant"])) for r in rows}


def gap_flag(r: Mapping[str, Any]) -> bool:
    """Section 9's gap flag: e_bal on the ranking years under the gap rebook (`e_bal_gap`) at or below zero."""
    g = float(r["e_bal_gap"])
    return bool(not math.isfinite(g) or g <= 0)


__all__ = ["TASK", "LONG", "SHORT", "SIDE_NAMES", "Clustered", "Balanced", "cluster_se", "clustered", "balanced",
           "estimate", "t_star", "lb", "p_value", "score", "side_name", "k1_holds", "k_lines", "choose",
           "staged_settings", "rank", "places", "gap_flag"]

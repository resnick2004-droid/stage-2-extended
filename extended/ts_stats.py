"""Q-294: the trigger screen's statistic, its kill lines, the choice rule and the ranking rule (F-14 sections 9 and
11) -- closed-form, nothing drawn.

    from extended import ts_stats as ST
    s = ST.clustered(excess, sessions, weeks)          # e_bar, SE_s, SE_w, SE = max, G, s^2, n_eff
    ST.lb(s, n_list=4)                                 # e_bar - t* SE, t* Student's t at 1 - 0.025 / N_list, G - 1 df
    ST.k_lines(trades, years)                          # K1 to K3, overall and by year
    picks = ST.choose(rows)                            # stage B: one pick a category
    short = ST.rank(rows)                              # stage C: the short list (at most N_list)

**Day clustering** (section 9): with E_d the sum and n_d the count of a variant's excesses in cluster d over D
clusters, e_bar = sum E_d / sum n_d and SE^2 = D / (D - 1) x sum (E_d - e_bar n_d)^2 / (sum n_d)^2, the clusters the
sessions (SE_s) and, separately, the ISO weeks of the sessions' trading dates (SE_w); **SE is the larger**, and G its
clusters' count. The effective count n_eff = s^2 / SE^2, s^2 the trade-level variance (ddof 1). LB = e_bar - t* SE,
t* the 1 - 0.025 / N_list quantile of Student's t with G - 1 degrees of freedom (beside, deciding nothing).

**The score** of both rules is (e_bar - SE) / (1 + w); ties: more trades, then the lower id in section 6's order.
**The choice rule** (stage B): in each category, among variants passing K1 to K3 on the choice years, the largest
score is the pick; a pick whose e_bar is at or below zero is not frozen (the category closes). **The ranking rule**
(stage C): a frozen pick is eligible when K1 to K3 hold in each ranking year and e_bar pooled over both is above zero;
the eligible are ranked by the score on the ranking years and the first N_list listed.

**The kill lines** (section 11): K1 at least 100 trades in each year named; K2 the share of trades reaching the 15:10
flatten or a window's flatten (`unresolved`) at most 5 % overall and in each year; K3 at least 90 % of trades with
their realised risk within 10 % of intended (`risk_ok`), overall and in each year (the safe reading: section 11 writes
"overall and in each year" for K2 and nothing for K3).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from scipy import stats as _st

from extended import ts_screen as TSS

TASK = "Q-294"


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


def t_star(G: int, n_list: int = TSS.N_LIST, *, alpha: float | None = None, normal: bool = False) -> float:
    """The one-sided quantile: at 1 - alpha (default 0.025 / N_list), Student's t on G - 1 degrees of freedom, or the
    normal law (`normal=True`: the calibration's mutation (iii))."""
    a = TSS.ONE_SIDED / float(n_list) if alpha is None else float(alpha)
    if normal:
        return float(_st.norm.ppf(1.0 - a))
    if G < 2:
        return float("nan")
    return float(_st.t.ppf(1.0 - a, G - 1))


def lb(s: Clustered, n_list: int = TSS.N_LIST, *, alpha: float | None = None, normal: bool = False) -> float:
    return s.e_bar - t_star(s.G, n_list, alpha=alpha, normal=normal) * s.se


def score(e_bar: float, se: float, w: float) -> float:
    return (float(e_bar) - float(se)) / (1.0 + float(w))


# ------------------------------------------------------------------------------------------------ kill lines


def k_lines(trades: Sequence[Mapping[str, Any]], years: Sequence[str]) -> dict[str, Any]:
    """K1 to K3 on one half's trades (rows with `year`, `unresolved`, `risk_ok`): each line and its reason."""
    by = {y: [t for t in trades if str(t["year"]) == str(y)] for y in years}
    n = {y: len(v) for y, v in by.items()}
    k1 = all(n[y] >= TSS.K1_TRADES for y in years)

    def share(rows, key):
        return (sum(1 for t in rows if t[key]) / len(rows)) if rows else float("nan")

    flat = [share(trades, "unresolved")] + [share(by[y], "unresolved") for y in years]
    k2 = bool(trades) and all(not (f > TSS.K2_FLAT_MAX) for f in flat if not math.isnan(f))
    risk = [share(trades, "risk_ok")] + [share(by[y], "risk_ok") for y in years]
    k3 = bool(trades) and all(r >= TSS.K3_SHARE for r in risk if not math.isnan(r))
    return {"k1": bool(k1), "k2": bool(k2), "k3": bool(k3), "trades_by_year": n, "flat_share": flat[0],
            "flat_by_year": dict(zip(years, flat[1:])), "risk_share": risk[0], "passes": bool(k1 and k2 and k3)}


# ------------------------------------------------------------------------------------------------ the rules


def _key(r: Mapping[str, Any], order: Mapping[str, int]) -> tuple:
    return (-score(r["e_bar"], r["se"], r["w"]), -int(r["trades"]), int(order[r["variant"]]))


def choose(rows: Iterable[Mapping[str, Any]], order: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
    """Stage B (section 9): rows of the choice years, one per variant, each with `variant`, `category`, `w`,
    `trades`, `e_bar`, `se` and `passes` (K1 to K3). The picks frozen: one a category at most, e_bar above zero, in
    section 6's category order."""
    order = order or TSS.order_of()
    best: dict[str, Mapping[str, Any]] = {}
    for r in rows:
        if not r["passes"] or not math.isfinite(float(r["e_bar"])) or not math.isfinite(float(r["se"])):
            continue
        c = r["category"]
        if c not in best or _key(r, order) < _key(best[c], order):
            best[c] = r
    out = [dict(best[c]) for c in TSS.CATEGORIES if c in best and float(best[c]["e_bar"]) > 0]
    return out


def staged_settings(rows: Iterable[Mapping[str, Any]], top: int | None = None,
                    order: Mapping[str, int] | None = None) -> list[str]:
    """Section 15's staged fallback, its second stage: from the rows read at (k_1, w = 1), one a setting, each
    category's best `top` (four) settings by section 9's rule at that bracket -- the rows the choice rule admits
    (K1 to K3 passed, e_bar and SE finite) in its order (score, then trades, then section 6's order) -- as setting ids
    in section 6's order. A category with fewer admitted rows gives fewer (an interpretation: the rule ranks only what
    it admits; e_bar above zero is the pick's own test, not the ranking's)."""
    order = order or TSS.order_of()
    top = TSS.STAGED_TOP if top is None else int(top)
    ok = [r for r in rows if r["passes"] and math.isfinite(float(r["e_bar"])) and math.isfinite(float(r["se"]))]
    by: dict[str, list[Mapping[str, Any]]] = {}
    for r in sorted(ok, key=lambda r: _key(r, order)):
        by.setdefault(str(r["category"]), []).append(r)
    keep = {str(r["variant"]).rsplit(":", 2)[0]: int(order[r["variant"]]) for c in by for r in by[c][:top]}
    return sorted(keep, key=keep.get)


def rank(rows: Iterable[Mapping[str, Any]], n_list: int = TSS.N_LIST,
         order: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
    """Stage C (section 9): rows of the frozen picks on the ranking years, each with `variant`, `w`, `trades`,
    `e_bar` and `se` pooled over both years and `passes` (K1 to K3 in each ranking year). The short list, best first."""
    order = order or TSS.order_of()
    ok = [r for r in rows if r["passes"] and math.isfinite(float(r["e_bar"])) and float(r["e_bar"]) > 0
          and math.isfinite(float(r["se"]))]
    ok.sort(key=lambda r: _key(r, order))
    return [dict(r) for r in ok[:int(n_list)]]


__all__ = ["TASK", "Clustered", "cluster_se", "clustered", "t_star", "lb", "score", "k_lines", "choose", "staged_settings", "rank"]

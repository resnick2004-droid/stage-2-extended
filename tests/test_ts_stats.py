"""Q-294, Q-296: the trigger screen's statistic, kill lines, choice and ranking rules (`extended/ts_stats.py`, F-15
sections 9 and 11), each against a hand computation, written before the code it checks (F-15 section 17).

What is held:
* **the pooled e_bar beside** (F-14's ratio form): the session-clustered and week-clustered SE by hand, SE the larger
  and G its clusters, n_eff = s^2 / SE^2; the unclustered mutation is the trade-level SE;
* **e_bal, its u_d and max(SE_s, SE_w)** on a hand-computed two-year, two-side example whose long share differs
  between its two years (3 of 5 in 2020, 2 of 5 in 2021), so that the per-year form and a balance over the whole half
  differ on it (the red team's n-2); its value unchanged when one side's trades are duplicated in one year, while the
  balance over the half moves; no e_bal with a (side, year) empty; the unclustered mutation's trade-level SE;
* LB = e_bal - t* SE at Student's t on G - 1 degrees of freedom at 1 - 0.025 / N_list; the normal mutation's z; the
  one-sided p-value beside;
* K1 (100 trades **and 50 of each side** in each year: a variant with no trade of one side in a year is killed and
  counted), K2 (the flatten share at most 5 % overall and each year), K3 (90 % within risk);
* the choice rule on e_bal: the largest (e_bal - SE) / (1 + w) among variants passing K1 to K3, one a category, ties by
  more trades then section 6's order, a pick at e_bal <= 0 not frozen -- and a variant with a large pooled e_bar but
  e_bal <= 0 never picked;
* the ranking rule: eligible when the category is one of the six new ones, K1 to K3 hold and e_bal > 0; ranked by the
  same score, the first N_list listed; `p14`'s and `rl3`'s places reported beside; the gap flag.
"""
from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from extended import ts_screen as TSS
from extended import ts_stats as ST


def test_clustered_se_by_hand():
    e = [1.0, -1.0, 0.5, 2.0, -0.5, 1.0]
    sess = ["a", "a", "b", "c", "c", "d"]
    weeks = [1, 1, 1, 2, 2, 2]
    s = ST.clustered(e, sess, weeks)
    N = 6
    eb = sum(e) / N
    E = {"a": 0.0, "b": 0.5, "c": 1.5, "d": 1.0}
    n = {"a": 2, "b": 1, "c": 2, "d": 1}
    se_s = math.sqrt(4 / 3 * sum((E[k] - eb * n[k]) ** 2 for k in E) / N ** 2)
    Ew, nw = {1: 0.5, 2: 2.5}, {1: 3, 2: 3}
    se_w = math.sqrt(2 / 1 * sum((Ew[k] - eb * nw[k]) ** 2 for k in Ew) / N ** 2)
    assert s.e_bar == pytest.approx(eb) and s.se_s == pytest.approx(se_s) and s.se_w == pytest.approx(se_w)
    assert s.se == pytest.approx(max(se_s, se_w)) and s.G == (2 if se_w > se_s else 4)
    s2 = float(np.var(e, ddof=1))
    assert s.n_eff == pytest.approx(s2 / s.se ** 2)
    u = ST.clustered(e, sess, weeks, unclustered=True)
    assert u.se == pytest.approx(math.sqrt(s2 / N)) and u.G == N


def test_lb_student_t_and_the_normal_mutation():
    s = ST.clustered([0.2, 0.1, -0.1, 0.3, 0.0, 0.4], list("abcdef"), [1, 1, 2, 2, 3, 3])
    t = stats.t.ppf(1 - 0.025 / 4, s.G - 1)
    assert ST.lb(s) == pytest.approx(s.e_bar - t * s.se)
    z = stats.norm.ppf(1 - 0.025 / 4)
    assert ST.lb(s, normal=True) == pytest.approx(s.e_bar - z * s.se)
    assert ST.lb(s, alpha=0.05) == pytest.approx(s.e_bar - stats.t.ppf(0.95, s.G - 1) * s.se)
    b = ST.balanced(*_EX)
    assert ST.lb(b) == pytest.approx(b.e_bal - stats.t.ppf(1 - 0.025 / 4, b.G - 1) * b.se)      # on e_bal, not e_bar
    assert ST.p_value(b.e_bal, b.se, b.G) == pytest.approx(stats.t.sf(b.e_bal / b.se, b.G - 1))


# ------------------------------------------------------------------------------------------------ e_bal by hand

#: (excess, side, year, session, week): 2020 three longs and one short, 2021 one long and three shorts
_TRADES = [(1.0, 1, "2020", "a", 1), (0.5, 1, "2020", "a", 1), (-0.5, 1, "2020", "b", 1), (-1.0, -1, "2020", "b", 1),
           (0.3, -1, "2020", "f", 2), (0.2, 1, "2021", "c", 53), (0.4, -1, "2021", "c", 53),
           (-0.2, -1, "2021", "d", 54), (0.6, -1, "2021", "e", 54), (0.9, 1, "2021", "g", 55)]
_EX = tuple(list(x) for x in zip(*_TRADES))


def _hand(trades, half=False):
    """Section 9's formulas written out, trade by trade (no array code shared with the module)."""
    key = (lambda t: (t[1], "half")) if half else (lambda t: (t[1], t[2]))
    Y = ["half"] if half else sorted({t[2] for t in trades})
    cells = {}
    for t in trades:
        cells.setdefault(key(t), []).append(t[0])
    mean = {k: sum(v) / len(v) for k, v in cells.items()}
    n = {k: len(v) for k, v in cells.items()}
    e_bal = sum((mean[(1, y)] + mean[(-1, y)]) / 2 for y in Y) / len(Y)
    u: dict = {}
    for t in trades:                                  # u_d = (1/|Y|) sum_s (E_s,d - e_bar_s,y n_s,d) / (2 N_s,y)
        u[t[3]] = u.get(t[3], 0.0) + (t[0] - mean[key(t)]) / (2 * n[key(t)]) / len(Y)
    D = len(u)
    se_s = math.sqrt(D / (D - 1) * sum(x * x for x in u.values()))
    wk = {}
    for t in trades:
        wk.setdefault(t[4], set()).add(t[3])
    U = {g: sum(u[d] for d in ds) for g, ds in wk.items()}
    G = len(U)
    se_w = math.sqrt(G / (G - 1) * sum(x * x for x in U.values()))
    return e_bal, se_s, se_w, mean


def test_e_bal_its_influence_values_and_the_larger_se_by_hand():
    b = ST.balanced(*_EX)
    e_bal, se_s, se_w, mean = _hand(_TRADES)
    assert b.defined and b.n == len(_TRADES)
    assert b.e_bal == pytest.approx(e_bal) and b.se_s == pytest.approx(se_s) and b.se_w == pytest.approx(se_w)
    assert b.se == pytest.approx(max(se_s, se_w)) and b.by == ("week" if se_w > se_s else "session")
    assert b.G == (b.G_w if se_w > se_s else b.D) and b.D == 7 and b.G_w == 5
    # the per-year values: 2020's longs (1 + 0.5 - 0.5) / 3 against its shorts (-1 + 0.3) / 2
    assert b.e_bal_y["2020"] == pytest.approx(((1.0 + 0.5 - 0.5) / 3 + (-1.0 + 0.3) / 2) / 2)
    assert b.e_bal_y["2021"] == pytest.approx(((0.2 + 0.9) / 2 + (0.4 - 0.2 + 0.6) / 3) / 2)
    assert b.e_bal == pytest.approx((b.e_bal_y["2020"] + b.e_bal_y["2021"]) / 2)
    # s^2 about the (side, year) means, over N - 4; n_eff = s^2 / SE^2
    s2 = sum((t[0] - mean[(t[1], t[2])]) ** 2 for t in _TRADES) / (len(_TRADES) - 4)
    assert b.s2 == pytest.approx(s2) and b.n_eff == pytest.approx(s2 / b.se ** 2)
    # the balance over the whole half (mutation (vi)) differs on this example: the long share differs between years
    h = ST.balanced(*_EX, by_year=False)
    assert h.e_bal == pytest.approx(_hand(_TRADES, half=True)[0])
    assert abs(h.e_bal - b.e_bal) > 0.01                  # 0.22 against 0.2 here
    # the unclustered mutation (i): each trade its own cluster
    un = ST.balanced(*_EX, unclustered=True)
    c = [(t[0] - mean[(t[1], t[2])]) / (2 * sum(1 for x in _TRADES if (x[1], x[2]) == (t[1], t[2]))) / 2
         for t in _TRADES]
    assert un.se == pytest.approx(math.sqrt(len(c) / (len(c) - 1) * sum(x * x for x in c))) and un.G == len(c)


def test_e_bal_ignores_one_sides_lean_in_one_year():
    """Duplicating 2021's short trades (same sessions) changes no (side, year) mean, so e_bal is unchanged; the
    balance over the half moves (its short mean now weighs 2021 more)."""
    dup = _TRADES + [t for t in _TRADES if t[2] == "2021" and t[1] == -1]
    ex = tuple(list(x) for x in zip(*dup))
    assert ST.balanced(*ex).e_bal == pytest.approx(ST.balanced(*_EX).e_bal)
    assert ST.balanced(*ex, by_year=False).e_bal != pytest.approx(ST.balanced(*_EX, by_year=False).e_bal)
    # the pooled e_bar moves too: it weighs the lean
    assert ST.clustered(ex[0], ex[3], ex[4]).e_bar != pytest.approx(ST.clustered(_EX[0], _EX[3], _EX[4]).e_bar)


def test_no_e_bal_with_a_side_missing_in_a_year():
    no_short_2021 = [t for t in _TRADES if not (t[2] == "2021" and t[1] == -1)]
    b = ST.balanced(*(list(x) for x in zip(*no_short_2021)))
    assert not b.defined and math.isnan(b.e_bal) and math.isnan(b.se)
    # a year of the half with no trade at all: undefined too (Y named)
    only_2020 = [t for t in _TRADES if t[2] == "2020"]
    assert not ST.balanced(*(list(x) for x in zip(*only_2020)), Y=("2020", "2021")).defined
    assert ST.balanced(*(list(x) for x in zip(*only_2020))).defined           # Y the years present: 2020 alone


def _trades(n2020, n2021, flat=0, risk_bad=0, short2020=None, short2021=None):
    s20 = n2020 // 2 if short2020 is None else short2020
    s21 = n2021 // 2 if short2021 is None else short2021
    out = [{"year": "2020", "side": -1 if k < s20 else 1, "unresolved": False, "risk_ok": True} for k in range(n2020)]
    out += [{"year": "2021", "side": -1 if k < s21 else 1, "unresolved": False, "risk_ok": True}
            for k in range(n2021)]
    for k in range(flat):
        out[k]["unresolved"] = True
    for k in range(risk_bad):
        out[-1 - k]["risk_ok"] = False
    return out


def test_k_lines():
    yrs = ("2020", "2021")
    assert ST.k_lines(_trades(100, 100), yrs)["passes"]
    assert not ST.k_lines(_trades(99, 200), yrs)["k1"]
    assert not ST.k_lines(_trades(100, 100, flat=6), yrs)["k2"]          # 6 % of 2020's trades: the year fails
    assert ST.k_lines(_trades(200, 200, flat=10), yrs)["k2"]             # 5 % of 2020's exactly: passes
    assert not ST.k_lines(_trades(100, 100, risk_bad=11), yrs)["k3"]     # 89 % in 2021


def test_k1s_per_side_line():
    """Section 11: at least 50 of each side in each year; a side missing in a year kills the variant (counted)."""
    yrs = ("2020", "2021")
    ok = ST.k_lines(_trades(100, 100, short2021=50), yrs)
    assert ok["k1"] and ok["side_by_year"]["2021"] == {"long": 50, "short": 50}
    assert not ST.k_lines(_trades(100, 100, short2021=49), yrs)["k1"]   # 49 shorts in 2021
    assert not ST.k_lines(_trades(100, 100, short2020=51), yrs)["k1"]   # 49 longs in 2020
    dead = ST.k_lines(_trades(300, 300, short2021=0), yrs)              # no short in 2021: killed, its counts kept
    assert not dead["k1"] and not dead["passes"] and dead["side_by_year"]["2021"]["short"] == 0
    assert ST.k1_holds({"2020": 100, "2021": 100}, {"2020": {"long": 50, "short": 50},
                                                    "2021": {"long": 50, "short": 50}}, yrs)
    assert not ST.k1_holds({"2020": 100, "2021": 100}, {"2020": {"long": 50, "short": 50},
                                                        "2021": {"long": 51, "short": 49}}, yrs)


def row(v, e_bal, se, trades=200, passes=True, e_bar=None, e_bal_gap=None):
    var = next(x for x in TSS.variants() if x.id == v)
    return {"variant": v, "category": var.category, "w": var.w, "e_bal": e_bal, "se": se, "trades": trades,
            "passes": passes, "e_bar": e_bal if e_bar is None else e_bar,
            "e_bal_gap": e_bal if e_bal_gap is None else e_bal_gap}


def test_choice_rule():
    a, b, c = "pdhl:market:break:k1:1", "pdhl:market:break:k2:1", "pdhl:market:fade:k1:1"
    # scores: a (0.1 - 0.02) / 2 = 0.04; b (0.2 - 0.05) / 2 = 0.075; c fails K
    picks = ST.choose([row(a, 0.1, 0.02), row(b, 0.2, 0.05), row(c, 1.0, 0.01, passes=False)])
    assert [p["variant"] for p in picks] == [b]
    tie = ST.choose([row(a, 0.1, 0.02, trades=300), row("pdhl:market:fade:k1:1", 0.1, 0.02, trades=300),
                     row("pdhl:market:break:k2:1", 0.1, 0.02, trades=400)])
    assert [p["variant"] for p in tie] == ["pdhl:market:break:k2:1"]     # more trades first
    tie = ST.choose([row("pdhl:market:fade:k1:1", 0.1, 0.02), row(a, 0.1, 0.02)])
    assert [p["variant"] for p in tie] == [a]                             # then section 6's order
    assert ST.choose([row(a, -0.01, 0.0), row(b, -0.2, 0.01)]) == []       # the pick's e_bal <= 0: not frozen
    # a large pooled e_bar never rescues an e_bal at or below zero (the pooled mean is beside)
    assert ST.choose([row(a, -0.01, 0.0, e_bar=0.5)]) == []
    many = ST.choose([row(a, 0.1, 0.02), row("vsurge:0.99:against:k2:1", 0.3, 0.1), row("gap:0.5:fill:k1:1", 0.2, 0.0)])
    assert [p["category"] for p in many] == ["pdhl", "gap", "vsurge"]
    assert ST.choose([row(a, float("nan"), float("nan"), passes=False)]) == []    # no e_bal: never a pick


def test_ranking_rule():
    ids = ["pdhl:market:break:k1:1", "vwap:session:1:beyond:revert:k1:1", "sweep:pd:5:fade:k1:1",
           "p14:with:market:day:k1:1", "rl3:on:fade:k1:1", "gap:0.25:fill:k1:1"]
    rows = [row(ids[0], 0.10, 0.01), row(ids[1], 0.20, 0.02), row(ids[2], 0.05, 0.10), row(ids[3], 0.30, 0.03),
            row(ids[4], 0.4, 0.01), row(ids[5], 0.4, 0.01, passes=False)]
    short = ST.rank(rows)
    # p14 (best score) and rl3 are never listed; the six new categories only
    assert [r["variant"] for r in short] == [ids[1], ids[0], ids[2]]
    place = ST.places(rows)
    assert place == {ids[4]: 1, ids[3]: 2, ids[1]: 3, ids[0]: 4, ids[2]: 5, ids[5]: None}
    more = rows + [row("ext:0.90:revert:k1:1", 0.5, 0.01), row("vsurge:0.95:with:k1:1", 0.15, 0.01)]
    assert len(ST.rank(more)) == TSS.N_LIST
    assert set(TSS.LIST_CATEGORIES) == set(TSS.CATEGORIES) - {"p14", "rl3"}
    # e_bal at or below zero is never listed, whatever the pooled e_bar
    assert ST.rank([row(ids[0], 0.0, 0.01, e_bar=0.3)]) == []


def test_the_gap_flag():
    assert ST.gap_flag(row("gap:0.25:fill:k1:1", 0.1, 0.01, e_bal_gap=0.0))
    assert ST.gap_flag(row("gap:0.25:fill:k1:1", 0.1, 0.01, e_bal_gap=-0.02))
    assert not ST.gap_flag(row("gap:0.25:fill:k1:1", 0.1, 0.01, e_bal_gap=0.03))

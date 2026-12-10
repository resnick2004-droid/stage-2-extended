"""Q-294: the trigger screen's statistic, kill lines, choice and ranking rules (`extended/ts_stats.py`, F-14 sections
9 and 11), each against a hand computation.

What is held:
* the session-clustered and week-clustered SE of the ratio mean (section 9's formula, computed here by hand on a small
  table), SE the larger and G its clusters, n_eff = s^2 / SE^2; the unclustered mutation is the trade-level SE;
* LB = e_bar - t* SE at Student's t on G - 1 degrees of freedom at 1 - 0.025 / N_list; the normal mutation's z;
* K1 (100 trades in each year), K2 (the flatten share at most 5 % overall and each year), K3 (90 % within risk);
* the choice rule: the largest (e_bar - SE) / (1 + w) among variants passing K1 to K3, one a category, ties by more
  trades then section 6's order, a pick at e_bar <= 0 not frozen;
* the ranking rule: eligible when K1 to K3 hold in each ranking year and the pooled e_bar is above zero, ranked by the
  same score, the first N_list listed.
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


def _trades(n2020, n2021, flat=0, risk_bad=0):
    out = [{"year": "2020", "unresolved": False, "risk_ok": True} for _ in range(n2020)]
    out += [{"year": "2021", "unresolved": False, "risk_ok": True} for _ in range(n2021)]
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


def row(v, e_bar, se, trades=200, passes=True):
    var = next(x for x in TSS.variants() if x.id == v)
    return {"variant": v, "category": var.category, "w": var.w, "e_bar": e_bar, "se": se, "trades": trades,
            "passes": passes}


def test_choice_rule():
    a, b, c = "pdhl:market:break:k1:1", "pdhl:market:break:k1:2", "pdhl:market:fade:k1:1"
    # scores: a (0.1 - 0.02) / 2 = 0.04; b (0.2 - 0.05) / 3 = 0.05; c fails K
    picks = ST.choose([row(a, 0.1, 0.02), row(b, 0.2, 0.05), row(c, 1.0, 0.01, passes=False)])
    assert [p["variant"] for p in picks] == [b]
    tie = ST.choose([row(a, 0.1, 0.02, trades=300), row("pdhl:market:fade:k1:1", 0.1, 0.02, trades=300),
                     row("pdhl:market:break:k2:1", 0.1, 0.02, trades=400)])
    assert [p["variant"] for p in tie] == ["pdhl:market:break:k2:1"]     # more trades first
    tie = ST.choose([row("pdhl:market:fade:k1:1", 0.1, 0.02), row(a, 0.1, 0.02)])
    assert [p["variant"] for p in tie] == [a]                             # then section 6's order
    assert ST.choose([row(a, -0.01, 0.0), row(b, -0.2, 0.01)]) == []       # the pick's e_bar <= 0: not frozen
    many = ST.choose([row(a, 0.1, 0.02), row("vsurge:0.99:against:k2:2", 0.3, 0.1), row("gap:0.5:fill:k1:1", 0.2, 0.0)])
    assert [p["category"] for p in many] == ["pdhl", "gap", "vsurge"]


def test_ranking_rule():
    ids = ["pdhl:market:break:k1:1", "vwap:session:1:beyond:revert:k1:1", "sweep:pd:5:fade:k1:1",
           "p14:with:market:day:k1:1", "rl3:on:fade:k1:1", "gap:0.25:fill:k1:1"]
    rows = [row(ids[0], 0.10, 0.01), row(ids[1], 0.20, 0.02), row(ids[2], 0.05, 0.10), row(ids[3], 0.30, 0.03),
            row(ids[4], -0.1, 0.01), row(ids[5], 0.4, 0.01, passes=False)]
    short = ST.rank(rows)
    assert [r["variant"] for r in short] == [ids[3], ids[1], ids[0], ids[2]]
    assert len(ST.rank(rows + [row("ext:0.90:revert:k1:1", 0.5, 0.01)])) == TSS.N_LIST

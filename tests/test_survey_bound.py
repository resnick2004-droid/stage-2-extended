"""Q-234, the build before F-13's pin, item 11 (the draft's section 8 (i); the red team's second read B-1): on a
synthetic arm with dollar caps, `three_way_stats.mcdiarmid`'s estimate equals the `wave42.composite_per_seed`
difference and its sum of c_u^2 equals section 8's formula with r_d = hi_d - lo_d; a planted r_d = 1 on a dollar
dimension fails it, and so does every mutant of the mapping (`extended.survey_parts.bound_inputs`).

The synthetic arms are drawn from the survey build's tests' role (`survey_topstep_tests`, part SV-T), through
`survey_seeds.seed_key`; nothing here reads a bar or a result file.
"""
from __future__ import annotations

import dataclasses
import inspect
import textwrap

import numpy as np
import pytest

from extended import survey_parts as SP
from extended import survey_seeds as SVS
from extended import wave42 as W42

J = 6
N = 300                                                    # starts: horizons 63, 126 and 252 all reached by some


def _rng(stream: int) -> np.random.Generator:
    key = SVS.seed_key(SVS.issue("survey_topstep_tests"), "plant", part=SVS.PARTS["SV-T"], history=0, plant=stream,
                     replicate=0)
    return np.random.default_rng(np.random.SeedSequence([int(k) for k in key]))


def _values() -> dict:
    """W42-R2's values with dollar caps (bankroll and cost in dollars, speed in days, the shares on [0, 1])."""
    return {"budgets": {"primary": 1500.0},
            "dimensions": [{"name": "money", "lo": 0.0, "hi": 1.0}, {"name": "bankroll", "lo": 120.0, "hi": 3400.0},
                           {"name": "speed", "lo": 10.0, "hi": 127.0}, {"name": "cost", "lo": 49.0, "hi": 2100.0},
                           {"name": "steady", "lo": 0.0, "hi": 1.0}, {"name": "ruin", "lo": 0.0, "hi": 1.0}],
            "weights": {"money": 0.2, "bankroll": 0.2, "speed": 0.15, "cost": 0.15, "steady": 0.15, "ruin": 0.15}}


def _arm(stream: int, shift: float) -> dict:
    g = _rng(stream)
    shape = (N, J)
    arm = {}
    for m in (1, 2, 3):
        arm[f"net_month_{m}"] = g.normal(shift * 100.0, 600.0, shape)
        arm[f"peak_month_{m}"] = g.uniform(0.0, 2500.0, shape)
    arm["spent_before_first_payout"] = g.uniform(0.0, 4000.0, shape)          # some above B: run out
    passed = g.uniform(size=shape) < 0.75                                       # a quarter unpassed by W (B-5)
    first = np.where(passed, g.integers(1, W42.W + 1, shape), W42.W + 1).astype(float)
    arm["first_pass_days"] = first
    arm["first_payout_days"] = np.minimum(first + g.integers(0, 60, shape), W42.W + 1).astype(float)
    arm["cash_to_first_pass"] = g.uniform(0.0, 3000.0, shape)                  # outside the caps on both sides
    arm["peak_oop_12_months"] = g.uniform(0.0, 5000.0, shape)
    arm["share_months_positive"] = g.uniform(0.0, 1.0, shape)
    return arm


def _sessions_left() -> np.ndarray:
    return np.linspace(20, 400, N).astype(int)               # E_63, E_126 and E_252 nested, each a different size


def test_the_bound_is_the_composites_difference_and_the_formulas_c_u():
    v, f, b, sl = _values(), _arm(1, 0.3), _arm(2, 0.0), _sessions_left()
    assert SP.bound_problems(v, f, b, sl, 0.05) == []
    dims = SP.bound_dimensions(v)
    by = {d.name: d for d in dims}
    assert by["bankroll"].r == pytest.approx(3400.0 - 120.0) and by["bankroll"].a == 120.0
    assert all(d.source == "clip" and d.kind == "mean" for d in dims)
    # the composite difference is not trivially zero, and values fall outside the caps (the clip is exercised)
    est = float(np.mean(W42.composite_per_seed(v, sl, f) - W42.composite_per_seed(v, sl, b)))
    assert abs(est) > 1e-3
    assert (f["cash_to_first_pass"] > 2100.0).any() and (f["cash_to_first_pass"] < 49.0).any()
    assert (f["first_pass_days"] > W42.W).mean() > 0.1                       # B-5's units are exercised
    # the formula by hand on one unit of each stratum
    c = SP.c_u_formula(v, sl, J)
    w = v["weights"]
    n63, n126, n252 = (int((sl >= h).sum()) for h in (63, 126, 252))
    top = 2 * (w["money"] / n63 + (w["speed"] + w["cost"] + w["ruin"]) / n126
               + (w["bankroll"] + w["steady"]) / n252) / J
    assert c[-1, 0] == pytest.approx(top) and c[0, 0] == 0.0


def test_a_planted_r_of_one_on_a_dollar_dimension_fails():
    v, f, b, sl = _values(), _arm(1, 0.3), _arm(2, 0.0), _sessions_left()
    for name in ("bankroll", "cost"):
        planted = tuple(dataclasses.replace(d, r=1.0) if d.name == name else d for d in SP.bound_dimensions(v))
        got = SP.bound_problems(v, f, b, sl, 0.05, dims=planted)
        assert any("c_u^2" in p for p in got) and any("estimate" in p for p in got), (name, got)


def _edit(fn_name: str, old: str, new: str):
    orig = getattr(SP, fn_name)
    src = textwrap.dedent(inspect.getsource(orig))
    assert src.count(old) == 1, (fn_name, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SP.__file__, "exec"), SP.__dict__, ns)
    return ns[fn_name]


MUTANTS = [
    ("unit_inputs", "out[name] = x if d.direction > 0 else lo + hi - x", "out[name] = x"),           # no reflection
    ("unit_inputs", "x = np.where(np.asarray(v[\"first_pass_days\"], float) <= W42.W, x, hi)", "pass"),  # no B-5
    ("unit_inputs", "x = np.where(np.asarray(v[\"first_pass_days\"], float) <= W42.W, x, hi)",
     "x = np.where(np.asarray(v[\"first_pass_days\"], float) <= W42.W, x, lo)"),                     # B-5's wrong cap
    ("bound_dimensions", "a=lo, r=hi - lo,", "a=lo, r=1.0,"),                                        # r_d = 1
    ("bound_inputs", "np.flatnonzero(sl >= d.horizon)", "np.flatnonzero(sl >= 0)"),                  # E_h ignored
]


@pytest.mark.parametrize("fn,old,new", MUTANTS, ids=[f"{m[0]}:{i}" for i, m in enumerate(MUTANTS)])
def test_a_mutant_mapping_fails_the_check(monkeypatch, fn, old, new):
    v, f, b, sl = _values(), _arm(1, 0.3), _arm(2, 0.0), _sessions_left()
    monkeypatch.setattr(SP, fn, _edit(fn, old, new))
    try:
        got = SP.bound_problems(v, f, b, sl, 0.05)
    except Exception as e:                                   # a mutant may also be refused by the bound itself
        got = [f"refused: {e}"]
    assert got, f"the mutant {fn}: {new!r} passed the check"

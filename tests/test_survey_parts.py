"""Q-234, the build before F-13's pin, item 2 (the parts, `extended/survey_parts.py`) and item 6's space half: the
space narrowed by the declaration and refused without S1, the schedule builder's map onto the route, the gate on its
declared keys, and the reachability check (4096 Sobol points routed with no bars, 32 of them end to end through
`survey_route.route_simulate` on synthetic bars in a child process). Each test plants a defect that fails it, and the
mutants of the module's guards fail these tests.

S1's reading is stood in by `tests/survey_route_world.py`'s synthetic k ranges (never `results/s1_range.csv`); the
seed is the survey build's tests' role (`survey_seeds`' `survey_topstep_tests`).
"""
from __future__ import annotations

import inspect
import json
import math
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pytest

from extended import search_space as SS
from extended import survey_parts as SP
from extended import survey_route as SR
from extended import survey_seeds as SVS
from extended import walker as W

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SLOTS = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
SOURCES = {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"], "ny_pm": ["p14"]}
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
SOURCE_PARAMS = {"rl3": {"kind": "pd", "cutoff": W.slot(14, 30)}}
REACH = 4096


def _edit(fn_name: str, old: str, new: str):
    orig = getattr(SP, fn_name)
    src = textwrap.dedent(inspect.getsource(orig))
    assert src.count(old) == 1, (fn_name, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SP.__file__, "exec"), SP.__dict__, ns)
    return ns[fn_name]


@pytest.fixture(scope="module")
def spaces():
    with RW.s1_loaded():
        sp = SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=["S2"])
        rsp = SP.route_space(SLOTS)
    return sp, rsp


# ------------------------------------------------------------------------------------------------ the space


def test_the_space_is_the_loaders_narrowed_by_the_declaration(spaces):
    sp, rsp = spaces
    names = set(sp.names())
    # T1 narrowed per session; T7, A1 and A2 held; S2 one design-wide dimension
    for sess, want in SOURCES.items():
        assert sp.dim(SS.slot_dim(f"{sess}.0", "T1")).values == tuple(want), sess
        assert set(want) < set(rsp.dim(SS.slot_dim(f"{sess}.0", "T1")).values), sess
    for lever, cell in SP.HELD.items():
        assert lever not in names
        if lever in rsp.names():
            assert sp.fixed[lever] == (cell,) and lever in sp.held
    assert "S2" in names and not any(n.endswith(".S2") for n in names)
    assert sp.dim("S2").slot is None and (sp.dim("S2").lo, sp.dim("S2").hi) == (
        rsp.dim("ny_am.0.S2").lo, rsp.dim("ny_am.0.S2").hi)
    assert all(SS.slot_dim(f"{s}.0", "S1") in names for s in SOURCES)
    # every other dimension is the loader's, unchanged and in the loader's order
    same = [d for d in rsp.dims if d.lever not in ("T1", "S2") and d.lever not in SP.HELD]
    assert [d.name for d in sp.dims if d.lever not in ("T1", "S2")] == [d.name for d in same]
    # the plateau's largest neighbourhood: 73 with S5 held at mixed (E-315 (2); the draft's 74 less S5), inside 75
    assert SP.k_max(sp) == 73
    # Q-246: the tested neighbourhood -- real and integer levers only, the categoricals read beside -- is 44, the
    # exact law's k (the declared bound, met exactly); every categorical dimension adds none
    assert SP.k_stepped(sp) == SP.K_STEPPED_DECLARED == 44
    assert SP.k_stepped(sp) == 2 * sum(d.kind != SS.CAT for d in sp.dims if d.active_if is None) + sum(
        max(sum(2 for e in sp.dims if e.active_if == (p, c) and e.kind != SS.CAT) for c in {e.active_if[1] for e in
            sp.dims if e.active_if and e.active_if[0] == p}) for p in {d.active_if[0] for d in sp.dims if d.active_if})
    from extended import survey as SV
    SV.check_levers(sp)                                     # every dimension a searched lever (F-8)
    assert SV.space_digest(sp) == SV.space_digest(SP._narrow(rsp, SOURCES, SP.HELD, ["S2"]))


def test_k_stepped_refuses_a_space_above_its_declared_bound(spaces, monkeypatch):
    """Q-246: a space whose tested neighbourhood exceeds `K_STEPPED_DECLARED` is refused (the exact law's k would be
    understated); `k_max` keeps its own bound for section 13's cell count."""
    sp, _ = spaces
    monkeypatch.setattr(SP, "K_STEPPED_DECLARED", 43)
    with pytest.raises(SP.PartsRefused, match="largest tested neighbourhood is 44"):
        SP.k_stepped(sp)
    assert SP.k_max(sp) == 73


@pytest.mark.parametrize("over,match", [
    ({"held": {"T7": "admit", "A1": "steady", "A2": "steady"}}, "held levers"),
    ({"held": {"A1": "steady", "A2": "steady"}}, "held levers"),
    ({"design_wide": []}, "design-wide"),
    ({"sources": {**SOURCES, "london": ["p14", "coin"]}}, "sided sources"),
    ({"sources": {**SOURCES, "london": ["p14", "rl3"]}}, "sided sources"),
    ({"sources": {**SOURCES, "ny_pm": ["p16"]}}, "sided sources"),
    ({"sources": {k: v for k, v in SOURCES.items() if k != "asia"}}, "every slotted session"),
    ({"sources": {**SOURCES, "ny_am": ["p14", "p14"]}}, "distinct"),
])
def test_a_planted_parameter_refuses(spaces, over, match):
    _, rsp = spaces
    kw = {"sources": SOURCES, "held": SP.HELD, "design_wide": ["S2"], **over}
    with pytest.raises(SP.PartsRefused, match=match):
        SP._narrow(rsp, kw["sources"], kw["held"], kw["design_wide"])


def test_the_space_refuses_without_s1_never_as_not_computed():
    """Item 6: with S1's reading absent (as in a clean checkout without the supplied file) the space refuses."""
    from extended import lever_space as LS

    with RW.s1_absent():
        with pytest.raises(SP.PartsRefused, match="S1's reading is absent") as e:
            SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=["S2"])
        assert not isinstance(e.value, LS.NotComputed)
        # the mutant without the requirement builds a space with no stop width: killed by the refusal above
        m = _edit("make_space", "    require_s1()\n", "")
        got = m(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=["S2"])
        assert not any(n.endswith(".S1") for n in got.names()), "the mutant's space lacks S1"


# ------------------------------------------------------------------------------------------------ the schedule


def test_the_route_map_puts_the_one_w_on_every_on_slot_and_holds_the_held(spaces):
    sp, rsp = spaces
    with RW.s1_loaded():
        got = SP.reachability(sp, rsp, 64, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                              source_params=SOURCE_PARAMS)
    assert got["points"] == 64 and not got["refused"]
    for d in got["designs"]:
        out = SP.to_route(sp, rsp, d)
        assert "S2" not in out and rsp.check(out) is None
        for sl in rsp.slots:
            on = d[SS.slot_dim(sl.name, "on")] == SS.ON
            assert out[SS.slot_dim(sl.name, "S2")] == (d["S2"] if on else None)
        for lever, cell in SP.HELD.items():
            if lever in rsp.names():
                assert out[lever] == cell
        rt = SP.route_point(sp, rsp, d, side_rules=SIDE_RULES, source_params=SOURCE_PARAMS)
        assert {s.w for s in rt.slots} == {d["S2"]}           # one w a design
    build = SP.make_schedule()                              # its declared parameters: none
    with RW.s1_loaded():
        for d in got["designs"][:8]:
            sch = build(d)
            assert sch["slots"] == SLOTS and sch["route_design"] == SP.to_route(sp, rsp, d)
    with pytest.raises(SP.PartsRefused, match="no component slot"):
        build({"S2": 1.0})


def test_a_point_the_survey_space_refuses_is_a_route_refusal(spaces):
    sp, rsp = spaces
    with RW.s1_loaded():
        d = SP.reachability(sp, rsp, 1, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                            source_params=SOURCE_PARAMS)["designs"][0]
    bad = dict(d, S2=float(sp.dim("S2").hi) * 2)
    with pytest.raises(SR.RouteRefused, match="survey's space refuses"):
        SP.to_route(sp, rsp, bad)


MAP_MUTANTS = [
    ("expand", 'out[key] = w if design.get(SS.slot_dim(sl.name, "on")) == SS.ON else None', "out[key] = w"),
    ("expand", "            out[lever] = cell\n", "            pass\n"),
    ("expand", "out = {k: v for k, v in design.items() if k != \"S2\"}", "out = dict(design)"),
]


@pytest.mark.parametrize("fn,old,new", MAP_MUTANTS, ids=[f"map{i}" for i in range(len(MAP_MUTANTS))])
def test_a_mutant_route_map_fails_the_reachability_check(spaces, monkeypatch, fn, old, new):
    sp, rsp = spaces
    monkeypatch.setattr(SP, fn, _edit(fn, old, new))
    with RW.s1_loaded():
        got = SP.reachability(sp, rsp, 64, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                              source_params=SOURCE_PARAMS)
    assert got["refused"], f"the mutant {new!r} routed every point"


# ------------------------------------------------------------------------------------------------ reachability


def test_4096_declared_points_route_with_no_refusal(spaces):
    sp, rsp = spaces
    with RW.s1_loaded():
        got = SP.declared_reachability(sp, rsp, side_rules=SIDE_RULES, source_params=SOURCE_PARAMS)
    assert SP.REACH_POINTS == REACH and got["points"] == REACH and got["refused"] == []
    on = {s: sum(d[SS.slot_dim(f"{s}.0", "on")] == SS.ON for d in got["designs"]) for s in SOURCES}
    rl3 = sum(d["ny_am.0.T1"] == "rl3" for d in got["designs"])
    assert all(v > 0 for v in on.values()) and rl3 > 0, (on, rl3)   # every slot and both NY AM sources reached


def test_a_space_that_offers_a_sideless_source_is_caught_by_the_reachability_check(spaces):
    """The planted defect: the narrowing skipped, so `coin` and `p16` reach the route, which refuses them by name."""
    _, rsp = spaces
    with RW.s1_loaded():
        m = _edit("_narrow", "            d = SS.Dim(d.name, d.kind, values=want, active_if=d.active_if, lever=d.lever, "
                  "slot=d.slot)\n", "            pass\n")
        sp_m = m(rsp, SOURCES, SP.HELD, ["S2"])
        got = SP.reachability(sp_m, rsp, 256, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                              source_params=SOURCE_PARAMS)
    assert got["refused"] and any("no playbook side" in r for _, r in got["refused"])


def test_32_points_run_end_to_end_through_the_routes_engine_path():
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "survey_parts_child.py"), "reach"], cwd=ROOT,
                       capture_output=True, text=True, timeout=900)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert r.returncode == 0 and out["ok"], {k: out.get(k) for k in ("points", "raced", "refused", "masked")}
    assert out["points"] == 32 and out["raced"] >= 16 and out["taken"] > 0
    m = subprocess.run([sys.executable, str(ROOT / "tests" / "survey_parts_child.py"), "reach-mutant"], cwd=ROOT,
                       capture_output=True, text=True, timeout=900)
    got = json.loads(m.stdout.strip().splitlines()[-1])
    assert m.returncode == 0 and got["ok"] and "asks for R" in got["refused"], got


def _parts_shift(spaces):
    """feature-rules section 2 for the parts' use of the bars (E-323 m2-6): every decision the route takes for day i of
    a reached point with alert at or before minute t (`<=`), the stop records included, unchanged when every bar
    stamped t or later is replaced by a fixed-seed walk; the cuts are fixed slots and the day's own offers' alerts.
    Returns (problems, checked, moved)."""
    from extended import triggers as T

    sp, rsp = spaces
    bars = PW.bars()
    hist = T.History.from_bars(bars)
    cal = RW.fake_sources(bars)
    kinds = RW.day_kinds(hist)
    with RW.s1_loaded():
        designs = SP.reachability(sp, rsp, 8, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                                  source_params=SOURCE_PARAMS)["designs"]
        rts = [SP.route_point(sp, rsp, d, side_rules=SIDE_RULES, source_params=SOURCE_PARAMS) for d in designs]
    days = list(hist.days)
    picks = [len(days) // 3, len(days) // 2, len(days) - 3]          # inside the roll and the clock change's months
    fixed = (W.slot(1, 0), W.slot(8, 0), W.slot(9, 35), W.slot(12, 30))
    bad, n_checked, n_moved = [], 0, 0
    for k, rt in enumerate(rts):
        for i in picks:
            base = SR.decisions(rt, hist, i, cal=cal, day_kinds=kinds, news_windows=None)
            alerts = sorted({int(r["alert"]) for r in base if r["kind"] == "offer"})
            cuts = sorted(set(fixed) | set(alerts[:2]) | set(alerts[-1:]))
            for c, t in enumerate(cuts):
                ts = RW.ts_of_slot(days[i], t)
                rng = np.random.default_rng(PW.derived(PW.SHIFT, (k * len(picks) + picks.index(i)) * 64 + c))
                b2 = bars.copy()
                late = b2["ts"].to_numpy() >= ts
                walk = 15000.0 + np.cumsum(rng.normal(0.0, 3.0, int(late.sum())))
                b2.loc[late, "open"] = walk
                b2.loc[late, "close"] = walk
                b2.loc[late, "high"] = walk + 1.0
                b2.loc[late, "low"] = walk - 1.0
                h2 = T.History.from_bars(b2)
                got = SR.decisions(rt, h2, i, cal=cal, day_kinds=kinds, news_windows=None)
                keep = lambda rows: [r for r in rows if r["kind"] == "stop" or r["alert"] <= t]  # noqa: E731
                if json.dumps(keep(got), sort_keys=True, default=str) != json.dumps(keep(base), sort_keys=True,
                                                                                      default=str):
                    bad.append((rt.design_id, days[i], t))
                n_checked += 1
                n_moved += got != base                     # the replacement bites on the later decisions
    return bad, n_checked, n_moved


def test_the_route_decisions_of_the_reached_points_are_shift_invariant(spaces):
    bad, n_checked, n_moved = _parts_shift(spaces)
    assert bad == [] and n_checked >= 8 * 3 * 4 and n_moved > 0


def test_a_one_bar_look_ahead_fails_the_parts_shift_test(spaces, monkeypatch):
    """E-323 m2-6's mutant: the volatility at the alert read one bar later (the bar stamped at the alert) is caught at
    `alert <= t` with the alerts among the cuts."""
    from extended import h4_coin_source as CS

    real = CS.alert_sigma_cross_session
    monkeypatch.setattr(CS, "alert_sigma_cross_session", lambda closes, i, alert, **kw: real(closes, i, alert + 1, **kw))
    bad, _, _ = _parts_shift(spaces)
    assert bad, "the one-bar look-ahead passed the shift test"


# ------------------------------------------------------------------------------------------------ the gate


def _view(n=6, j=4, **over):
    v = {"supply": np.full((n, j), 3.0), "unresolved_share": np.full((n, j), 0.01),
         "realised_risk": np.full((n, j), 0.97), "stop_band": np.zeros((n, j)), "pair_share": np.full((n, j), 0.02)}
    v.update(over)
    return v


def test_the_gate_passes_a_clean_view_and_refuses_each_planted_violation():
    g = SP.make_gate(pair_cap=0.05)
    assert g(_view()) is None and tuple(g.keys) == SP.GATE_KEYS
    line = float(g.line)
    assert 0 < line < 1
    one = lambda x, v: np.where(np.arange(x.size).reshape(x.shape) == 5, v, x)  # noqa: E731
    base = _view()
    plants = {"supply": one(base["supply"], 0.0), "unresolved_share": one(base["unresolved_share"], line + 1e-6),
              # Q-246: the share-of-starts rule -- more than the line's share of the 6 starts below (every seed index
              # of a start carrying its one pooled share) refuses
              "realised_risk": np.where(np.arange(6)[:, None] < math.floor(SP.REALISED_START_LINE * 6) + 1,
                                        SP.REALISED_SHARE - 1e-6, base["realised_risk"]),
              "stop_band": one(base["stop_band"], 1.0), "pair_share": one(base["pair_share"], 0.05 + 1e-6)}
    for k, v in plants.items():
        assert g(_view(**{k: v})) is not None and k in g(_view(**{k: v})), k
    # Q-246: one start below no longer refuses (the old any-unit rule's false refusal), nor the line's share exactly;
    # a view whose seed indices differ at a start (units, not starts) refuses as a defect, never counted
    assert g(_view(realised_risk=np.where(np.arange(6)[:, None] == 2, SP.REALISED_SHARE - 1e-6,
                                          base["realised_risk"]))) is None
    at = np.where(np.arange(6)[:, None] < math.floor(SP.REALISED_START_LINE * 6), SP.REALISED_SHARE - 1e-6,
                  base["realised_risk"])
    assert g(_view(realised_risk=at)) is None
    with pytest.raises(SP.PartsRefused, match="one pooled share a start"):
        g(_view(realised_risk=one(base["realised_risk"], SP.REALISED_SHARE - 1e-6)))
    # at the line exactly each passes (the bounds are inclusive as the rows write them)
    assert g(_view(unresolved_share=np.full((6, 4), line), realised_risk=np.full((6, 4), SP.REALISED_SHARE),
                   pair_share=np.full((6, 4), 0.05))) is None
    with pytest.raises(SP.PartsRefused, match="reads exactly"):
        g({**_view(), "extra": np.zeros((6, 4))})
    with pytest.raises(SP.PartsRefused, match="not finite"):
        g(_view(supply=np.full((6, 4), np.nan)))
    with pytest.raises(SP.PartsRefused):
        SP.make_gate(pair_cap=1.5)


GATE_MUTANTS = [
    ('if (x["supply"] <= 0).any():', 'if (x["supply"] < 0).any():', "supply"),
    ('if (x["unresolved_share"] > line).any():', 'if (x["unresolved_share"] > 2 * line).any():', "unresolved_share"),
    ("if below > REALISED_START_LINE:", "if False:", "realised_risk"),
    ('if (x["stop_band"] > 0).any():', 'if (x["stop_band"] > 1).any():', "stop_band"),
    ('if (x["pair_share"] > cap).any():', 'if (x["pair_share"] > 1.0).any():', "pair_share"),
    ("if v.size == 0 or not np.isfinite(v).all():", "if False:", "nan"),
]


@pytest.mark.parametrize("old,new,key", GATE_MUTANTS, ids=[m[2] for m in GATE_MUTANTS])
def test_a_mutant_gate_admits_its_planted_violation(monkeypatch, old, new, key):
    m = _edit("make_gate", old, new)
    g = m(pair_cap=0.05)
    line = float(g.line)
    base = _view()
    planted = {"supply": {"supply": np.where(base["supply"] > 0, 0.0, 0.0)},
               "unresolved_share": {"unresolved_share": np.full((6, 4), line * 1.5)},
               "realised_risk": {"realised_risk": np.full((6, 4), 0.5)},
               "stop_band": {"stop_band": np.ones((6, 4))},
               "pair_share": {"pair_share": np.full((6, 4), 0.2)},
               "nan": {"supply": np.full((6, 4), np.nan)}}[key]
    real = SP.make_gate(pair_cap=0.05)
    try:
        assert real(_view(**planted)) is not None
    except SP.PartsRefused:
        pass                                                 # the real gate refuses the nan view
    try:
        got = g(_view(**planted))
    except SP.PartsRefused:
        got = "refused"
    assert got is None, f"the mutant {key} still refused: {got}"


# ------------------------------------------------------------------------------------------------ E-315 (6)


def test_the_space_refuses_a10_crossed_with_a12_before_any_run(spaces):
    sp, rsp = spaces
    with RW.s1_loaded():
        got = SP.reachability(sp, rsp, 512, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                              source_params=SOURCE_PARAMS)
    designs = got["designs"]
    assert not any(d["A10"] != "replace" and d["A12"] > 0 for d in designs)          # never sampled
    assert any(d["A10"] != "replace" for d in designs) and any(d["A12"] > 0 for d in designs)
    base = next(d for d in designs if d["A10"] == "replace" and d["A12"] > 0)
    crossed = dict(base, A10="house_stop")                                           # the planted control
    why = sp.check(crossed)
    assert why is not None and why[0] == "rule" and "never crossed" in why[1]
    assert SP.uncrossed(dict(base, A12=0, A10="house_zero")) is None and SP.uncrossed(base) is None
    with pytest.raises(SR.RouteRefused, match="survey's space refuses"):
        SP.to_route(sp, rsp, crossed)
    m = _edit("uncrossed", "int(a12) > 0", "int(a12) > 99")
    assert m(crossed) is None                                                        # the mutant admits it: killed


# ------------------------------------------------------------------------------------------------ E-321 (3): A18 x A5


def _a18_rule(sp, design):
    from extended import plateau as PL

    steps = {d.name: (PL.CELLS if d.kind == SS.CAT else (d.step or (float(d.hi) - float(d.lo)) / 16.0))
             for d in sp.dims if sp.active(d, design)}
    return PL.PlateauRule(steps=steps, radius=1, tolerance_se=3.0, margin=0.0, side="worse", min_share=1.0,
                          min_neighbours=1, min_per_lever=1)


def _on_design(sp, a5):
    d = {n: None for n in sp.names()}
    for dim in sp.dims:
        if dim.slot is None:
            d[dim.name] = dim.values[0] if dim.kind == SS.CAT else (int(dim.lo) if dim.kind == SS.INT
                                                                   else float(dim.lo))
    d.update({"A4": "standard", "A12": 0, "A10": "replace", "A5": a5})
    for dim in sp.dims:                                      # every slot off: the slot dimensions inactive
        if dim.slot is not None:
            d[dim.name] = SS.OFF if dim.name.endswith(".on") else None
    d = RW.with_slot(sp, d, "ny_am.0", T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120, S1=0.2)
    return sp.repair(d, ["A5", "ny_am.0.on"])


def _without_conditional(monkeypatch):
    monkeypatch.setattr(SP, "CONDITIONAL", {})
    with RW.s1_loaded():
        return SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=["S2"])


def test_a18_lock_with_a5_consistency_is_one_cell(spaces, monkeypatch):
    """E-321 (3): A18 is active only on the Standard path; A5 x A18 is three cells, a Consistency design holds A18
    None (refused with a value), and `expand` gives the route the cell that runs there. The mutant space without the
    condition counts four cells and is caught."""
    sp, rsp = spaces
    assert sp.dim("A18").active_if == ("A5", "standard")
    assert SP.cells(sp, ("A5", "A18")) == 3
    cons = _on_design(sp, "consistency")
    assert cons["A18"] is None and sp.check(cons) is None
    assert sp.check({**cons, "A18": "lock"})[0] == "invalid"
    assert SP.expand(rsp, cons)["A18"] == SP.A18_INACTIVE
    assert SP.k_max(sp) == 73                                 # unchanged: the largest design is a Standard one
    mut = _without_conditional(monkeypatch)
    assert SP.cells(mut, ("A5", "A18")) == 4                  # the mutant counts the cell twice: killed


def test_the_plateau_takes_no_a18_step_from_a_consistency_design(spaces, monkeypatch):
    """E-321 (3): the axes neighbourhood of a Consistency design has no A18 step (one neighbour fewer than its Standard
    twin's), and its A5 step to the Standard path re-activates A18 at a cell; the mutant space without the condition
    reads the A18 step and is caught."""
    from extended import plateau as PL

    sp, _ = spaces
    cons, std = _on_design(sp, "consistency"), _on_design(sp, "standard")
    nc, _, _ = PL.neighbours(sp, cons, _a18_rule(sp, std))
    ns, _, _ = PL.neighbours(sp, std, _a18_rule(sp, std))
    assert not any("A18" in lv for _, _, lv in nc)
    assert any("A18" in lv for _, _, lv in ns) and len(ns) == len(nc) + 1
    a5 = [nb for nb, _, lv in nc if lv == ("A5",)]
    assert len(a5) == 1 and a5[0]["A5"] == "standard" and a5[0]["A18"] is not None and sp.check(a5[0]) is None
    mut = _without_conditional(monkeypatch)
    mc = {**cons, "A18": "elig"}
    nm, _, _ = PL.neighbours(mut, mc, _a18_rule(mut, mc))
    assert any("A18" in lv for _, _, lv in nm)                # the mutant steps A18 from a Consistency design: killed

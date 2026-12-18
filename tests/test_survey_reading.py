"""Q-234 (E-324 (3), E-325 (2), E-326 (3)): F-13's reading call (`extended/survey_reading.py`, through
`survey_runner.DesignRunner`), the other baselines' stop sources (`survey_runner.arm_stops`) and the search years'
stop-column check (`extended/stop_columns.py`), on synthetic bars only (the child `tests/survey_reading_child.py`,
the vendored tree on its path) and synthetic frames:

* **the stop sources**: every baseline's declared stops and causal threshold read from its declaration, each agreeing
  with a second statement of the rule; a planted disagreement in any source refuses, an unknown arm refuses;
* **the reading call**: the protocol's own starts (its stride and offset) and seeds, every key of W42-R2 and the gate's,
  the gate's table keys from the runner's own table equal to the screen's (S-I1, S-I2), the split readings equal to the
  reference call's, the baselines independent of the design, a unit's one-month net cash equal to the race's own
  relative cash, the book of positions, and each refusal and control;
* **end to end**: `survey.read_all` at the screen with the savings on (the gated design dropped on its table, the split
  run, the baselines once a protocol, the real path lazy), `survey.promote` to the deciding size (the floors read on
  the screen readings, the best two re-read), and E-324 (3)'s inert check (`survey.same_journey`) on the reading call's
  own journeys (an inert neighbour inert, a moved one not, an unread one refused); planted tables refuse;
* **the stop-column check**: the toy route's stop column against Q-171's own trailing range of the same bars, and six
  planted columns caught; a baseline's column against its declared rule, in process;
* **what an arm keeps** (Q-264 round 9 (2)): each start's lanes reduced to the matrices' keys, so an arm's memory
  grows by a kept row a unit (the pre-round-9 arm, every ledger kept, its positive control), values byte-identical;
* **statically**: the reading module reaches the design's engine only through `survey_runner.run_unit` and
  `survey_route.route_simulate`, the baselines' only through `survey_replay.simulate` in `baseline_arm`, reads the real
  path only at `REAL_OUTCOMES`, and names no reader of the vendored pnl channel (a planted bypass fails the scan).

The randomness is the survey build's tests' role (`survey_seeds`' `survey_topstep_tests`, part SV-T).
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "survey_reading_child.py"
READING = ROOT / "extended" / "survey_reading.py"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def test_every_baseline_reads_its_stops_from_its_declaration_and_a_disagreement_refuses():
    out = _child("stops")
    assert out["ok"], out["problems"]
    assert set(out["stops"]) == {"naive_coin", "p14", "p15", "p16"} and all(out["rpc"][a] > 0 for a in out["rpc"])
    assert set(out["refused"]) == {"unknown", "p15-spec", "p15-cell", "p16-stop", "p16-pfa", "naive-build",
                                   "naive-follows-p16"} and all(out["refused"].values())


def test_the_reading_call_reads_the_protocols_starts_and_seeds_and_its_controls_fail():
    out = _child("reading")
    assert out["ok"], out["problems"]
    assert out["shape"][1] == 2 and out["positions"] > 0 and 0.9 <= out["realised_min"] <= 1.0
    assert all(out["refusals"].values()) and len(out["refusals"]) == 9
    # Q-246 (the lead's follow-up): the major-news floor's count over every booked trade, a planted violation refused
    n = out["news"]
    assert n["report"]["violations"] == 0 and n["booked"] == n["report"]["checked"] == out["positions"]
    assert n["planted"] == 1 and set(n["caught"]) == {"violation", "no count", "BEA undeclared", "no interval",
                                                      "open of the release bar", "stress arms", "BEA declared reads"}
    assert set(n["stress_checked"]) == {"worse_1", "missed_0.1"} and all(v > 0 for v in n["stress_checked"].values())
    assert all(n["caught"].values()) and all(v in (0, None) for v in n["clean"].values())


def test_screen_promote_and_the_inert_check_run_end_to_end_through_the_reading_call():
    out = _child("e2e")
    assert out["ok"], out["problems"]
    assert out["inert"] is True and out["moved"] is False and out["deciding_readings"] == 2
    assert out["caught"] == {"hash": True, "unit": True, "no-hash": True, "horizons": True}


def test_the_stop_column_check_holds_on_the_toy_route_and_catches_each_plant():
    out = _child("stop-columns")
    assert out["ok"], out["problems"]
    assert out["rows"] > 0 and len(out["caught"]) == 6 and all(out["caught"].values())


def test_an_arm_keeps_its_keys_only_and_its_values_are_unchanged():
    """Q-264 round 9 (2): what an arm holds grows by a kept row a unit (its matrices' keys, no ledger), where every
    lane's ledger kept to the arm's end grew it by the ledgers (the positive control, the pre-round-9 arm) -- for one
    baseline's arm, the design's (less its positions and news report, kept by design) and the real path's (the red
    team's m-4); the design's, the real path's and the four baselines' values byte-identical with and without the
    release, nothing compared empty (m-5)."""
    out = _child("retained")
    assert out["ok"], out["problems"]
    arms = ("baseline", "design", "real")                 # the red team's m-4: the three arms, not the baseline's alone
    assert set(out["growth_kb_a_unit"]) == set(arms)
    for arm in arms:
        g = out["growth_kb_a_unit"][arm]
        assert g["new"] <= 2.0 <= 20.0 <= g["old"], (arm, g)
        assert {k: v for k, v in out["structure"].items() if k.startswith(f"{arm}:")} == {
            f"{arm}:new:32": True, f"{arm}:new:64": True, f"{arm}:old:32": False, f"{arm}:old:64": False}
    kbd = out["kept_by_design_kb"]                        # the design's positions and news report measured apart
    assert all(kbd[f"design:{w}:{s}"] > 0 for w in ("new", "old") for s in (32, 64))
    assert out["same"] == {"design": True, "real": True, "baselines": True}
    c = out["counted"]                                    # m-5: every compared array non-empty, the arms counted
    assert out["units"] > 0 and all(c[k]["arrays"] > 0 and c[k]["cells"] > 0 and c[k]["empty"] == 0 for k in c)
    assert set(c) == {"design", "real", "baselines"}


def test_the_residue_filter_reads_a_per_unit_retention_of_numpy_made_objects():
    """Q-276 (the Q-275 review's r-2): the retained check's residue filter is narrowed to numpy's `_stride_tricks_impl`
    file (the residue the review measured); a plant keeping `np.mean` scalars a unit is read above the check's bound
    under it, unfiltered it reads the same, and the first form's frame-wide filter (the mutant) reads it below the
    bound: the control can fail. The retained check prints the filtered-out bytes beside its readings."""
    out = _child("residue-control")
    assert out["ok"], out["problems"]
    g = out["growth_kb_a_unit"]
    assert g["narrow"] > 2.0 and g["none"] > 2.0 and g["wide"] < 2.0, g
    assert g["wide"] < g["narrow"] / 2, g
    kept = _child("retained")
    assert set(kept["filtered_out_kb"]) == {f"{a}:{w}:{s}" for a in ("baseline", "design", "real")
                                            for w in ("new", "old") for s in (32, 64)}


# ------------------------------------------------------------------------------------------------ in process


def test_the_baselines_latency_is_h4s():
    """F-13 section 1: each baseline at its registered latency, H4's own table (`scripts/h4_rebaseline.py`)."""
    from extended import survey_reading as RD

    tree = ast.parse((ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8"))
    got = [ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n, ast.AnnAssign)
           and isinstance(n.target, ast.Name) and n.target.id == "BASELINE_LATENCY"]
    assert got == [RD.BASELINE_LATENCY]


def _frame(stops, dates=None, S=None):
    d = dates or ["2021-03-01"] * len(stops)
    t = pd.DataFrame({"date": d, "stop_ticks": [float(x) for x in stops]})
    if S is not None:
        t["S"] = S
    return t


def test_a_baselines_stop_column_against_its_rule_and_each_plant():
    from extended import stop_columns as SCOL

    dates = ["2021-03-01", "2021-03-02"]
    t = _frame([50, 100, 100], dates=["2021-03-01", "2021-03-01", "2021-03-02"], S=[50, 100, 100])
    facts = {(0, 0): SimpleNamespace(stop_ticks=50), (0, 1): SimpleNamespace(stop_ticks=100),
             (1, 0): SimpleNamespace(stop_ticks=100)}
    assert SCOL.baseline_problems("p14", t, facts, dates=dates, stops=(50, 100)) == []
    assert SCOL.baseline_problems("p15", t, stops=(100,))                       # 50 is off P-15's one stop
    assert SCOL.baseline_problems("p14", _frame([50, 100], S=[50, 99]), stops=(50, 100))       # S and stop differ
    bad = {**facts, (1, 0): SimpleNamespace(stop_ticks=50)}
    assert SCOL.baseline_problems("p14", t, bad, dates=dates, stops=(50, 100))                # the facts' stop
    late = _frame([50], dates=["2024-01-02"])
    assert any("outside the search years" in x for x in SCOL.baseline_problems("p14", late, stops=(50, 100)))
    assert SCOL.baseline_problems("p14", _frame([]), stops=(50, 100))                         # no trade at all
    assert SCOL.summary({"a": [], "b": ["x"]}) == {"holds": False, "arms": 2, "problems": {"b": ["x"]}}


def test_the_starts_are_the_protocols_stride_and_offset_inside_its_block():
    from extended import search_space as SS
    from extended import survey_reading as RD

    dates = [f"2021-01-{d:02d}" for d in range(4, 30)]
    for stride, off in ((1, 0), (5, 0), (5, 3), (10, 9)):
        p = SS.Protocol("composite", (("2021-01-06", "2021-01-25"),), (0, 1), 0, start_stride=stride,
                        start_offset=off)
        got = RD.starts_of(dates, p)
        inside = [d for d in dates if "2021-01-06" <= d <= "2021-01-25"]
        assert [s.date for s in got] == inside[off::stride]
        assert [s.left for s in got] == [len(inside) - inside.index(s.date) for s in got]
        assert all(s.horizon == min(RD.YEAR, s.left) for s in got)


def test_the_realised_share_reads_each_booked_trade():
    from extended import survey_reading as RD

    rows = [{"contracts": 3, "realised_risk": 95.0, "intended_capped_risk": 100.0},
            {"contracts": 1, "realised_risk": 80.0, "intended_capped_risk": 100.0},
            {"contracts": 0, "realised_risk": 0.0, "intended_capped_risk": 100.0}]
    assert RD.realised_share(rows) == 0.5 and RD.realised_share([]) == 1.0
    with pytest.raises(RD.ReadingRefused):
        RD.realised_share([{"contracts": 2, "realised_risk": None, "intended_capped_risk": 100.0}])


# ------------------------------------------------------------------------------------------------ the static scan

#: names the reading module must never reach: the vendored pnl channel's readers and the engine around the route
FORBIDDEN_ATTRS = {"SharedDayDraw", "EmpiricalDraw", "shifted_blocks", "mean_r", "facts_for"}
FORBIDDEN_MODULES = {"extended.three_way_baseline", "extended.design_trades", "extended.gate"}


def scan(src: str) -> list[str]:
    """The reading module's reach (the module docstring's last point)."""
    tree = ast.parse(src)
    out = []
    owner: dict[int, str] = {}
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for n in ast.walk(fn):
                owner.setdefault(id(n), fn.name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRS:
            out.append(f"names {node.attr}")
        if isinstance(node, ast.ImportFrom) and node.module:
            names = {f"{node.module}.{a.name}" for a in node.names} | {node.module}
            bad = names & FORBIDDEN_MODULES
            if owner.get(id(node)) == "load_world":           # the real world's history from the walker arrays
                bad -= {"extended.design_trades"}
            if bad:
                out.append(f"imports {sorted(bad)}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            who, what, where = node.func.value.id, node.func.attr, owner.get(id(node), "")
            if what == "simulate" and not (who == "SRP" and where == "baseline_arm"):
                out.append(f"calls {who}.simulate in {where or 'the module'}")
            if what == "route_simulate" and not (who == "SR" and where == "real_arms"):
                out.append(f"calls {who}.route_simulate in {where or 'the module'}")
            if what == "run_unit" and not (who == "RN" and where in ("design_arm", "stress_news")):  # m-4: the stress
                # arms' news count reads the same door at the stress arms
                out.append(f"calls {who}.run_unit in {where or 'the module'}")
        if isinstance(node, ast.keyword) and node.arg == "outcome":
            if not (owner.get(id(node)) == "real_arms" and isinstance(node.value, ast.Name)
                    and node.value.id == "outcome"):
                out.append(f"passes an outcome in {owner.get(id(node), 'the module')}")
        if isinstance(node, ast.Constant) and node.value == "vendored":
            out.append("names the vendored outcome")
    return out


def test_the_reading_module_reaches_the_engine_only_through_its_doors():
    from extended import survey_reading as RD

    assert scan(READING.read_text(encoding="utf-8")) == []
    assert set(RD.REAL_OUTCOMES.values()) == {"rebooked", "as_walked"}


@pytest.mark.parametrize("old,new", [
    ("        rec = SRP.simulate(job.blocks,", "        rec = TB.simulate(job.blocks,"),
    ("\n        run = RN.run_unit(prep, st.index,", "\n        run = SRP.simulate(prep, st.index,"),
    ("\n            run = RN.run_unit(prep, st.index,", "\n            run = SRP.simulate(prep, st.index,"),  # m-4
    ("                                       outcome=outcome)", "                                       outcome=\"vendored\")"),
    ("    from extended import survey_route as SR\n\n    seed, part = world.coin()",
     "    from extended import survey_route as SR\n    from extended import design_trades as DT\n\n"
     "    seed, part = world.coin()"),
], ids=["baseline-around-the-replay", "design-around-the-route", "stress-news-around-the-route", "vendored-outcome",
        "facts-around-the-route"])
def test_a_planted_bypass_fails_the_scan(old, new):
    src = READING.read_text(encoding="utf-8")
    assert src.count(old) == 1, old
    assert scan(src.replace(old, new))


# ------------------------------------------------------------------------------------------------ the fix round (E-329)


def test_a_context_without_the_capabilities_takes_no_saving():
    """The hook's failure (`test_survey_route`'s stub context has no gate): a saving is the parts' capability, so a
    context lacking a gate or a runner, or their methods, takes none and runs the reference path."""
    from extended import survey as SV

    assert SV.SAVINGS
    bare = SimpleNamespace(runner=lambda s, p: None)
    assert SV.saves(bare, "table") is False and SV.saves(bare, "split") is False
    assert SV.saves(SimpleNamespace(), "table") is False

    class Rn:
        def __call__(self, s, p): ...
        def table_keys(self, s, p): ...
        def design_run(self, s, p): ...
        def baseline_arms(self, p): ...

    def gate(view): ...
    gate.table, gate.table_keys = gate, ("supply",)
    full = SimpleNamespace(runner=Rn(), gate=gate, gate_keys=("supply", "realised_risk"))
    assert SV.saves(full, "table") and SV.saves(full, "split")
    assert not SV.saves(SimpleNamespace(runner=Rn(), gate=gate, gate_keys=("realised_risk",)), "table")
    with pytest.raises(ValueError):
        SV.saves(full, "plateau")


def _topstep_spec(screen: dict) -> dict:
    """A survey-spec block naming F-13's runner part, its seeds the block's roles (read from `survey_seeds`, never
    typed), its other values well-formed placeholders: `load_spec` reads its form only."""
    from extended import survey as SV
    from extended import survey_seeds as SVS

    R = SVS.ROLES
    h = "0" * 64
    part = {"params": {}, "data": {}, "sha256": h}
    return {"prereg_id": "F-99",
            "survey": {"n": 8, "method": "sobol", "seed": R["survey_topstep_sample"], "max_proposals": 64},
            "screen": screen,
            "rounds": {"count": 2, "seed": R["survey_topstep_fit"], "batch": 4, "pool": 64, "acquisition": "ei",
                       "kappa": 2.0, "xi": 0.0, "centres": 2, "local": 4, "local_scale": 0.05, "restarts": 1,
                       "p_feasible": 0.5},
            "protocol": {"measure": "composite", "blocks": [["2020-01-02", "2023-12-29"]],
                         "seeds": list(SVS.index_range("deciding")), "horizon": 0, "sha256": h},
            "objective": {"rule_id": SV.W42_RULE, "values_row": "fixture", "code_sha256": h},
            "baselines": {"names": list(SV.BASELINES), "seed": R["survey_topstep_coins"]},
            "finalists": {"candidates": 2, "reread_seeds": list(SVS.index_range("reread")), "z": 2.0},
            "no_harm": {"margin": 0.01, "margin_row": "fixture"},
            "plateau": {"rule": {"margin": "delta_star", "side": "worse"}, "seed": R["survey_topstep_plateau"],
                        "box_seed": None, "seeds": list(SVS.plateau_range())},     # Q-247 item 2
            "parts": {"space": {"id": "extended.survey_parts:make_space", **part, "digest": h},
                      "gate": {"id": "extended.survey_parts:make_gate", **part, "keys": ["supply"]},
                      "schedule_builder": {"id": "extended.survey_parts:make_schedule", **part},
                      "runner": {"id": SV.TOPSTEP_RUNNER, **part, "params": {"coin_role": SVS.COIN_ROLE}},
                      "playbook": {"id": "extended.survey_parts:make_playbook", **part},
                      "engine": {"id": "extended.search_space", "sha256": h}}}


def _block(s: dict) -> str:
    return "# F-99\n\n```survey-spec\n" + json.dumps(s) + "\n```\n"


def test_the_run_refuses_a_topstep_screen_off_e326s_band_at_load():
    """m-2: `survey.load_spec` holds a declaration naming F-13's runner to `survey_seeds.check_spec_seeds` -- the
    draft's old screen (four indices from the first above the re-read range, every fourth start) refuses before any
    reading; the band's sizes load; a seed off its role refuses; a fixture runner's declaration is not held to the
    Topstep block."""
    from extended import survey as SV
    from extended import survey_seeds as SVS

    roles = ["survey", "round-1"]
    first = max(SVS.index_range("reread")) + 1
    old = {"seeds": list(range(first, first + 4)), "start_stride": 4, "start_offset": 0, "roles": roles,
           "promote": 2}
    with pytest.raises(SV.SpecRefused, match="E-326"):
        SV.load_spec(_block(_topstep_spec(old)))
    lo, hi = SVS.SCREEN_SEED_COUNT
    for n, stride in ((lo, SVS.SCREEN_STRIDE[0]), (hi, SVS.SCREEN_STRIDE[1])):
        ok = {"seeds": list(SVS.screen_range(n)), "start_stride": stride, "start_offset": 0, "roles": roles,
              "promote": 2}
        assert SV.load_spec(_block(_topstep_spec(ok))).screen["start_stride"] == stride
    wrong = _topstep_spec(ok)
    wrong["rounds"]["seed"] = SVS.ROLES["survey_topstep_plateau"]
    with pytest.raises(SV.SpecRefused):
        SV.load_spec(_block(wrong))
    unplateaued = _topstep_spec(ok)                  # Q-247 item 2: F-13's block declares the plateau's own seeds
    del unplateaued["plateau"]["seeds"]
    with pytest.raises(SV.SpecRefused, match="plateau"):
        SV.load_spec(_block(unplateaued))
    fixture = _topstep_spec(old)
    fixture["parts"]["runner"]["id"] = "survey_world:make_runner"
    assert SV.load_spec(_block(fixture)).screen["start_stride"] == 4


def test_the_worlds_coin_is_checked_to_its_role_and_part():
    """m-4: `World.coin` issues the role's seed and checks its use (`survey_seeds.check_use`) before any draw; a role
    no longer allowed its part refuses."""
    import dataclasses

    from extended import survey_reading as RD
    from extended import survey_seeds as SVS

    w = RD.World(hist=None, cal=None, day_kinds={}, news_windows=lambda i: (), fee_for_stop=lambda s: 0.0,
                 tick_value=0.5, market_entry_ticks=1.0, band=(1.0, 2.0), base=None, baselines={}, data={},
                 coin_role=RD.TESTS_ROLE, synthetic=True)
    seed, part = w.coin()
    assert SVS.is_issued(seed) and seed.role == RD.TESTS_ROLE and part == SVS.PARTS["SV-T"]
    real = dataclasses.replace(w, coin_role=SVS.COIN_ROLE, synthetic=False)
    assert real.coin()[1] == SVS.PARTS["SV-C"]
    with pytest.raises(RD.ReadingRefused):
        dataclasses.replace(w, coin_role=SVS.COIN_ROLE).coin()            # the coin role on a synthetic world
    old = SVS.ROLE_USE[SVS.COIN_ROLE]
    SVS.ROLE_USE[SVS.COIN_ROLE] = (old[0], frozenset({"SV-T"}))
    try:
        with pytest.raises(SVS.ProvenanceRefused, match="m-9"):
            real.coin()
    finally:
        SVS.ROLE_USE[SVS.COIN_ROLE] = old


def test_the_shared_baselines_are_read_only_at_every_level():
    """m-7: a reader can neither write into a shared baseline matrix nor assign a key of an arm or of the arms."""
    import numpy as np

    from extended import survey_screen as SCR

    cache, stats = SCR.BaselineCache(), SCR.ScreenStats()
    proto = SimpleNamespace(seeds=(0, 1), starts=(1, 0), blocks=(("2021-01-04", "2021-12-30"),), horizon=0)
    starts, arms = cache.get(proto, lambda p: (("2021-01-04",), {"p14": {"k": np.zeros((1, 2))}}), stats)
    with pytest.raises(ValueError):
        arms["p14"]["k"][0, 0] = 1.0
    with pytest.raises(TypeError):
        arms["p14"]["k"] = np.ones((1, 2))
    with pytest.raises(TypeError):
        arms["p16"] = {}
    again = cache.get(proto, lambda p: pytest.fail("the protocol's baselines ran twice"), stats)
    assert again[1] is arms and stats.baseline_runs == 1 and stats.baseline_reused == 1
    assert {**arms}["p14"]["k"].tolist() == [[0.0, 0.0]]


def test_the_runners_horizons_are_the_surveys_sessions_left():
    """m-8: reported horizons equal min(the rule's longest horizon, the survey's sessions left); one off refuses; a
    runner that reports none is not checked here (the reading call always reports them)."""
    import numpy as np

    from extended import survey as SV

    ctx = SimpleNamespace(W=SimpleNamespace(HORIZONS=(21, 126, 252)))
    sl = np.array([300, 252, 251, 5])
    SV.check_horizons(ctx, SimpleNamespace(horizons=(252, 252, 251, 5)), sl)
    SV.check_horizons(ctx, SimpleNamespace(horizons=None), sl)
    for bad in ((252, 252, 251, 6), (300, 252, 251, 5), (252, 252, 251)):
        with pytest.raises(SV.SurveyRefused, match="m-8"):
            SV.check_horizons(ctx, SimpleNamespace(horizons=bad), sl)


def test_the_real_bar_identities_read_their_role_and_the_bands_size():
    """m-5, m-6: the real-bar identities draw from their own declared role (part SV-I) and read the screen band's
    size from `survey_seeds`; each start at the reading call's longest horizon."""
    import importlib.util

    from extended import survey_reading as RD
    from extended import survey_seeds as SVS

    spec = importlib.util.spec_from_file_location("screen_identity_constants", ROOT / "identity" / "screen_identity.py")
    ID = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ID)
    assert ID.STRIDE == SVS.SCREEN_STRIDE[1] and ID.SEED_INDICES == SVS.screen_range(SVS.SCREEN_SEED_COUNT[0])
    assert ID.YEAR == RD.YEAR
    for f in ("screen_identity.py", "stop_column_check.py"):
        body = (ROOT / "identity" / f).read_text(encoding="utf-8").split('"""', 2)[2]
        assert "SVS.identity_coin()" in body and "survey_topstep_tests" not in body, f


def test_news_log_leaves_out_a_stand_aside_note_and_still_refuses_a_loose_booked_row():
    """E-448 (Q-306f): a race-log row of law `TABLE_ROOM_UNSIZED` (the m-5 note: a room-sized leaf no micro fits,
    booked nothing) is left out of the ledger join; a loose row of any other law still refuses, its law named."""
    from extended import survey_reading as RD
    from extended.three_way_baseline import TABLE_ROOM_UNSIZED

    assert RD.STAND_ASIDE_LAWS == (TABLE_ROOM_UNSIZED,)               # stated in the module, held to the race's
    st, dates = RD.Start(0, "2021-01-04", 300), ["2021-01-04"] * 8
    note = {"_rows": [{"i": 5, "j": 2, "law": TABLE_ROOM_UNSIZED}], "_trades": []}
    assert RD.news_log(note, st, dates, None) == []
    loose = {"_rows": [{"i": 5, "j": 2, "law": "race"}], "_trades": []}
    with pytest.raises(RD.ReadingRefused, match="'race'"):
        RD.news_log(loose, st, dates, None)
    both = {"_rows": [{"i": 5, "j": 2, "law": TABLE_ROOM_UNSIZED}, {"i": 6, "j": 0, "law": "race"}], "_trades": []}
    with pytest.raises(RD.ReadingRefused, match=r"books 1 trade"):
        RD.news_log(both, st, dates, None)

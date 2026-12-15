"""Q-297a: the combined survey's per-unit cost pilot (`scripts/q297_pilot.py`) -- built, not run. Light: the cells, their
jobs, the closed row list, the measurement on a synthetic runner, the pre-flight's refusals. No bar is read, no outcome
is computed. Tests that need S1's reading (git-ignored; a clean run's supply) skip in a tree without it."""
from __future__ import annotations

import csv
import dataclasses
import importlib.util
import json
import math
import sys
import time
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, str(ROOT / "scripts"))
Q = _load("q297_pilot_under_test", "scripts/q297_pilot.py")
OLD = _load("f13_pilot_old_under_test", "scripts/f13_pilot.py")      # a fresh copy: the control for "r10 is unchanged"


def _s1():
    from extended import lever_space as LS

    try:
        LS.bounds("S1")
    except LS.LeverRefused:
        pytest.skip("results/s1_range.csv is absent in this tree (a clean run's supply)")


@pytest.fixture(scope="module")
def world():
    _s1()
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import walker as W

    control = Q.control_design()
    rspace = SP.route_space(Q.SLOTS)
    base = RN.base_job(seed=1, bankroll=1e6)
    kw = dict(side_rules=RN.SIDE_RULES, source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    return types.SimpleNamespace(control=control, rspace=rspace, base=base, kw=kw,
                                 designs=Q.cell_designs(control, rspace))


# ------------------------------------------------------------------------------------------------ the cells


def test_the_control_is_r10s_design_and_the_stride_is_r10s():
    man = json.loads((ROOT / Q.R10_MANIFEST).read_text(encoding="utf-8"))
    from extended import search_space as SS

    d = Q.control_design()
    assert SS.design_id(d) == man["parameters"]["design_id"] == "a5559446d76ce4ed"      # r10's, read from its manifest
    assert Q.STRIDE == man["parameters"]["deciding_stride"]                              # the same strided starts
    assert man["parameters"]["plan"]["sizes"]["screen"]["start_stride"] == Q.STRIDE
    bad = json.loads(json.dumps(man))
    bad["parameters"]["design"]["S3"] += 1.0                                             # a planted change
    import tempfile

    with tempfile.TemporaryDirectory() as t, pytest.raises(Q.PilotRefused, match="design_id"):
        (Path(t) / "results").mkdir()                                                    # the same check, mutated
        (Path(t) / Q.R10_MANIFEST).write_text(json.dumps(bad), encoding="utf-8")
        Q.control_design(Path(t))


DECLARED = {
    "control": set(), "control_end": set(), "a3one": {"A3"}, "phase_w": {"A3", "S2", "phase_w"}, "dll": {"A14"},
    "a17": {"A17"},
}


def test_each_cell_differs_from_the_control_only_in_its_declared_keys(world):
    assert tuple(world.designs) == Q.CELLS
    for name, keys in DECLARED.items():
        assert set(Q.differences(world.control, world.designs[name])) == keys, name
    for name in ("rl3", "ny_p14", "five"):                                              # slot keys only
        assert all(k.split(".")[0] in ("asia", "evening", "london", "ny_am", "ny_pm")
                   for k in Q.differences(world.control, world.designs[name])), name
    assert world.designs["rl3"]["asia.0.on"] == "off" and world.designs["rl3"]["ny_am.0.T1"] == "rl3"
    # the rl3 cell and its p14 twin differ in the trigger's keys only
    twin = set(Q.differences(world.designs["ny_p14"], world.designs["rl3"]))
    assert twin == {"ny_am.0.T1", "ny_am.0.T4", "ny_am.0.T5"}, twin
    # five sessions: the control's three untouched, the two new ones on
    five = world.designs["five"]
    assert all(five[k] == v for k, v in world.control.items() if k.split(".")[0] in ("asia", "evening", "london"))
    assert five["ny_am.0.on"] == five["ny_pm.0.on"] == "on"
    assert world.designs["phase_w"]["phase_w"] == Q.PHASE_W and Q.PHASE_W["evaluation"] == world.designs["phase_w"]["S2"]
    assert set(Q.CHANGES) == set(Q.CELLS)
    with pytest.raises(Q.PilotRefused, match="no cell"):
        Q.cell_designs(world.control, world.rspace, ("nonsense",))


def test_each_cells_job_carries_its_lever_and_a_wrong_cell_is_caught(world):
    for name, d in world.designs.items():
        job = Q.job_for(d, world.base, **world.kw)
        assert Q.lever_problems(name, job) == [], name
    control_job = Q.job_for(world.designs["control"], world.base, **world.kw)
    for name in ("phase_w", "dll", "a17", "rl3", "five"):     # the positive control: the control's job is not those cells
        assert Q.lever_problems(name, control_job), name
    dll_job = Q.job_for(world.designs["dll"], world.base, **world.kw)
    assert dll_job.args["dll_election"] is not None and "state_sizing" not in dll_job.args
    a17_job = Q.job_for(world.designs["a17"], world.base, **world.kw)
    assert a17_job.args["state_sizing"] is not None and a17_job.args.get("dll_election") is None
    assert "state_sizing" not in control_job.args and "dll_election" not in control_job.args
    pw = Q.job_for(world.designs["phase_w"], world.base, **world.kw)
    assert pw.route.phase_w.as_dict() == Q.PHASE_W


def test_a17_needs_the_pilots_channel_and_the_runner_uses_it(world):
    from extended import survey_parts as SP
    from extended import survey_route as SR
    from extended import survey_runner as RN

    d = world.designs["a17"]
    # E-416: Q-297b item 5 wired A17 into the survey's own path (the pilot's refusal is lifted), so the survey's path
    # now admits the design and carries its state sizing, as the pilot's channel does
    sj = RN.design_job(d, SP.route_space(SP.slots_of(d)), base=world.base, **world.kw)
    assert sj.args.get("state_sizing") is not None
    from extended import survey_seeds as SVS

    runner = Q.pilot_runner_class()(coin_role=SVS.PILOT_ROLE, side_rules=world.kw["side_rules"], source_params=world.kw["source_params"])
    sch = Q.build_schedule(d)
    assert sch["design"][Q.A17_KEY] == Q.A17_LEVEL            # the design the caches key on keeps it
    job = runner.job(sch, world.base)
    assert job.args["state_sizing"] is not None and Q.lever_problems("a17", job) == []
    from extended import search_space as SS

    assert SS.design_id(sch["design"]) != SS.design_id(Q.build_schedule(world.designs["control"])["design"])
    # A17 at its base is the control's job, object for object (the base adds no key)
    base_d = dict(world.control)
    base_d[Q.A17_KEY] = "none"
    assert "state_sizing" not in Q.job_for(base_d, world.base, **world.kw).args


def test_every_added_session_is_admitted_by_the_space_and_a_closed_first_mark_is_not(world):
    from extended import survey_parts as SP
    from extended import survey_route as SR

    for name in ("rl3", "ny_p14", "five"):
        SP.expand(world.rspace, world.designs[name])
    bad = dict(world.designs["ny_p14"])
    bad["ny_am.0.first"] = 0                                   # the whole window from 0 is inside the closed window
    with pytest.raises(SR.RouteRefused, match="closed window"):
        SP.expand(world.rspace, bad)
    assert world.designs["ny_p14"]["ny_am.0.first"] > 0       # the search found the earliest admitted mark


# ------------------------------------------------------------------------------------------------ the closed lists


def _row(kind, label, metric, value=1.0):
    return dict(kind=kind, label=label, metric=metric, value=value)


def test_the_row_list_is_closed_and_refuses_an_outcome_a_foreign_cell_and_r10s_other_sizes():
    ok = [_row("call", "world", "wall_s"), _row("call", "table:phase_w", "wall_s"),
          _row("call", "design:screen:rl3", "per_unit_s"), _row("call", "real:screen:five", "call_peak_private_mb"),
          _row("call", "baselines:screen", "units"), _row("machine", f"peak:{Q.FP.MEASURED}", "peak_gb_a_worker"),
          _row("machine", f"{Q.FP.EXPLORATORY}/in_call_peak:a17:{Q.FP.MEASURED}", "private_gb_a_worker"),
          _row("run", "pilot", "wall_s")]
    assert Q.row_problems(ok) == []
    for bad in (_row("call", "design:screen:control", "pass_rate"), _row("call", "design:screen:rl2", "wall_s"),
                _row("call", "design:deciding:control", "wall_s"), _row("call", "baselines:screen:dll", "wall_s"),
                _row("measure", "composite", "value"), _row("call", "real:screen:control", "lift"),
                _row("bytes", f"with_positions:{Q.FP.MEASURED}", "pickled")):
        assert Q.row_problems([bad]) == [f"{bad['kind']} {bad['label']!r} {bad['metric']!r}"], bad
    with pytest.raises(Q.PilotRefused, match="outside the closed list"):
        Q.call_line([_row("call", "design:screen:control", "p_pass")])
    ln = Q.call_line([_row("call", "design:screen:dll", "wall_s", 2.0), _row("call", "design:screen:dll", "units", 272.0)])
    assert ln.startswith(Q.FP.CALL_LINE) and json.loads(ln[len(Q.FP.CALL_LINE):])["units"] == 272.0


def test_r10s_pilot_is_unchanged_and_its_row_list_does_not_admit_this_pilots_labels():
    assert Q.FP.ROWS_ALLOWED == OLD.ROWS_ALLOWED and Q.FP.STAGES == OLD.STAGES and Q.FP.PARAMS_ALLOWED == OLD.PARAMS_ALLOWED
    assert Q.FP.row_problems([_row("call", "design:screen", "wall_s")]) == []             # r10's labels hold there
    assert Q.FP.row_problems([_row("call", "design:screen:rl3", "wall_s")]) != []         # this pilot's do not
    assert Q.row_problems([_row("call", "design:screen", "wall_s")]) != []
    assert Q.FP.CALL_METRICS == OLD.CALL_METRICS


def test_the_parameters_and_the_plan_keys_are_a_closed_list():
    plan = Q.plan(types.SimpleNamespace(seeds=tuple(range(16)), start_stride=64), 17, ("control", "rl3"), None)
    ok = {"task": "x", "cells": {}, "plan": plan, "stride": 64}
    assert Q.param_problems(ok) == []
    assert Q.param_problems({**ok, "pass_rate": 0.5}) == ["parameter 'pass_rate'"]
    assert Q.param_problems({**ok, "plan": {**plan, "lift": 1}}) == ["plan key 'lift'"]
    bad = json.loads(json.dumps(plan))
    bad["cells"]["rl3"]["p"] = 0.1
    assert Q.param_problems({**ok, "plan": bad}) == ["plan size key 'p'"]


# ------------------------------------------------------------------------------------------------ the plan and the wall


def test_the_expected_wall_is_read_from_r10_and_is_under_three_hours_at_r10s_starts():
    rates = Q.r10_rates()
    with open(ROOT / Q.R10, newline="", encoding="utf-8") as fh:
        rows = {(r["label"], r["metric"]): float(r["value"]) for r in csv.DictReader(fh) if r["kind"] == "call"}
    assert rates["design"] == rows[("design:screen", "per_unit_s")] and rates["world"] == rows[("world", "wall_s")]
    units = 17 * 16
    w = Q.expected_wall(rates, units, len(Q.CELLS))
    want = (rates["world"] + len(Q.CELLS) * (rates["table"] + units * (rates["design"] + rates["real"]))
            + units * rates["baselines"])
    assert w == want and w < Q.WALL_LIMIT_S
    assert Q.expected_wall(rates, 1034 * 16, len(Q.CELLS)) > Q.WALL_LIMIT_S               # every start would not fit
    from extended import survey_reading as RD

    dates = [r["date"] for r in csv.DictReader(open(ROOT / "results" / "search_calendar.csv", newline="", encoding="utf-8"))]
    prot = Q.protocol(Q.FP.block(), Q.STRIDE)
    n = len(RD.starts_of(dates, prot))
    assert n == 17 and len(prot.seeds) == 16                                              # r10's plan: 17 starts, 16 seeds
    info = Q.plan(prot, n, Q.CELLS, rates)
    assert info["cells"]["rl3"]["units"] == 272 and info["baselines"]["units"] == 272
    assert info["expected_wall_s"] == w and info["units"] == 272 * (len(Q.CELLS) + 1)
    with pytest.raises(Q.PilotRefused):
        Q.protocol(Q.FP.block(), 0)


# ------------------------------------------------------------------------------------------------ the measurement


@dataclasses.dataclass(frozen=True)
class Out:
    trades_hash: str


class FakeRunner:
    """A runner of the pilot's interface: records every call and the caches' identity at each cell's start."""

    def __init__(self):
        from extended import survey_reading as RD

        self.calls, self.seen = [], []
        self._prepared, self._tables = RD.Prepared(), RD.Prepared()

    @property
    def world(self):
        self.calls.append(("world",))
        return "w"

    def _cell(self, sch):
        return sch["design"]["cell"]

    def table_keys(self, sch, p):
        self.seen.append((self._cell(sch), id(self._prepared), id(self._tables)))
        self._prepared.get("k", lambda: object())
        self.calls.append(("table", self._cell(sch)))

    def design_run(self, sch, p):
        self.calls.append(("design", self._cell(sch), len(p.seeds)))
        return Out("h")

    def real_path(self, sch, p, h):
        assert h == "h"
        self.calls.append(("real", self._cell(sch)))

    def baseline_arms(self, p):
        self.calls.append(("baselines", len(p.seeds)))


def test_the_measurement_times_each_cell_once_the_baselines_once_and_drops_the_caches(capsys):
    prot = Q.protocol(Q.FP.block(), Q.STRIDE)
    names = ("control", "rl3", "control_end")
    designs = {n: {"cell": n} for n in names}
    rn = FakeRunner()
    rates = {"world": 1.0, "table": 1.0, "design": 0.01, "real": 0.01, "baselines": 0.01}
    rows, info = Q.measure(rn, lambda d: {"design": dict(d)}, designs, prot, starts_of=lambda p: 17, peak=lambda: 7.0,
                           timers=Q.FP.Timers(), rates=rates)
    assert [c[:2] for c in rn.calls if c[0] != "baselines"] == [("world",)] + [(k, n) for n in names
                                                                              for k in ("table", "design", "real")]
    assert [c for c in rn.calls if c[0] == "baselines"] == [("baselines", 16)]           # once
    labels = [r["label"] for r in rows if r["metric"] == "wall_s"]
    assert labels == ["world"] + [x for n in names for x in (f"table:{n}", f"design:screen:{n}", f"real:screen:{n}")][:3] \
        + ["baselines:screen"] + [x for n in names[1:] for x in (f"table:{n}", f"design:screen:{n}", f"real:screen:{n}")]
    units = {r["label"]: r["value"] for r in rows if r["metric"] == "units"}
    assert all(v == 17 * 16 for k, v in units.items() if k != "world" and not k.startswith("table")), units
    assert len({i for _, i, _ in rn.seen}) == len(names) == len({i for _, _, i in rn.seen})   # a new cache each cell
    assert Q.row_problems(rows) == []
    assert not any(r["metric"] in ("pass_rate", "composite", "lift", "p") for r in rows)
    out = capsys.readouterr().out.splitlines()
    plan_lines = [ln for ln in out if ln.startswith(Q.FP.PLAN_LINE)]
    assert len(plan_lines) == 1
    plan = json.loads(plan_lines[0][len(Q.FP.PLAN_LINE):])
    assert plan["cells"]["rl3"]["units"] == 272 and set(plan["cells"]) == set(names)      # each cell's units printed
    assert plan["expected_wall_s"] == Q.expected_wall(rates, 272, 3)
    calls = [json.loads(ln[len(Q.FP.CALL_LINE):])["label"] for ln in out if ln.startswith(Q.FP.CALL_LINE)]
    assert calls == [r["label"] for r in rows if r["metric"] == "wall_s"]                  # each call reported as it ends
    assert info["cells"]["control"]["units"] == 272


def test_a_call_whose_rows_leave_the_list_refuses_the_measurement(monkeypatch):
    prot = Q.protocol(Q.FP.block(), Q.STRIDE)
    real_timed = Q.FP.timed_call

    def dirty(*a, **k):
        v, rows = real_timed(*a, **k)
        return v, rows + [dict(kind="call", label=k["label"], metric="pass_rate", value=0.5)]

    monkeypatch.setattr(Q.FP, "timed_call", dirty)
    with pytest.raises(Q.PilotRefused, match="outside the closed list"):
        Q.measure(FakeRunner(), lambda d: {"design": dict(d)}, {"control": {"cell": "control"}}, prot,
                  starts_of=lambda p: 17, peak=lambda: 1.0, timers=Q.FP.Timers(), emit=None)


def test_the_machine_rows_read_the_peak_and_each_cells_in_call_peak():
    rows = [_row("call", "world", "peak_mb", 3000.0), _row("call", "world", "private_mb", 2000.0),
            _row("call", "design:screen:dll", "call_peak_private_mb", 3500.0),
            _row("call", "real:screen:dll", "call_peak_private_mb", 3300.0),
            _row("call", "design:screen:a17", "call_peak_private_mb", 2900.0),
            _row("call", "world", "private_peak_mb", 3100.0)]
    out = Q.machine_rows(rows, {"cores": 12, "available_gb": 12.0}, lambda p, a, c: 3, lambda p, s, a, c: 2,
                         ("dll", "a17", "rl3"))
    by = {(r["label"], r["metric"]): r["value"] for r in out}
    assert by[(f"peak:{Q.FP.MEASURED}", "peak_gb_a_worker")] == pytest.approx(3000.0 / 1024.0)
    assert by[(f"{Q.FP.EXPLORATORY}/in_call_peak:dll:{Q.FP.MEASURED}", "private_gb_a_worker")] == pytest.approx(3500.0 / 1024)
    assert by[(f"{Q.FP.EXPLORATORY}/in_call_peak:all:{Q.FP.MEASURED}", "private_gb_a_worker")] == pytest.approx(3500.0 / 1024)
    assert not any(":rl3:" in lab for lab, _ in by)                                       # no reading, no row
    assert Q.row_problems(out) == []


# ------------------------------------------------------------------------------------------------ the pre-flight


def test_the_preflight_refuses_without_bars_and_the_bars_check_reads_none(tmp_path):
    assert "absent or empty" in Q.bars_problem(tmp_path)
    pf = Q.preflight(root=tmp_path, result="q297_pilot_cost_unused")
    assert not pf["holds"] and "absent or empty" in pf["why"][0]                          # the bars: the first refusal
    (tmp_path / Q.BARS_REL).mkdir(parents=True)
    assert "absent or empty" in Q.bars_problem(tmp_path)                                  # a bare folder
    (tmp_path / Q.BARS_REL / "NQ").write_text("x", encoding="utf-8")
    assert Q.bars_problem(tmp_path) is None
    assert "absent or empty" not in Q.preflight(root=tmp_path, result="q297_pilot_cost_unused")["why"][0]


def test_the_preflight_refuses_a_bad_name_and_a_written_result_and_holds_on_the_cells(monkeypatch, tmp_path):
    import extended

    monkeypatch.setattr(extended, "RESULTS_DIR", tmp_path)
    assert "q297_pilot_cost" in Q.preflight(result="f13_pilot_cost")["why"][0]
    csv_path, man = Q.result_paths("q297_pilot_cost_r1", tmp_path)
    csv_path.write_text("x", encoding="utf-8")
    pf = Q.preflight(result="q297_pilot_cost_r1")
    assert not pf["holds"] and "exists" in pf["why"][0]
    _s1()
    if Q.bars_problem():
        pytest.skip("the bars are not linked in this tree")
    t0 = time.perf_counter()
    pf = Q.preflight(result="q297_pilot_cost_r2")
    assert pf["holds"], pf["why"]
    assert time.perf_counter() - t0 < 120
    assert set(pf["plan"]["cells"]) == set(Q.CELLS) and pf["plan"]["expected_wall_s"] < Q.WALL_LIMIT_S
    # a thinning that is too thin is fine; a stride of one reads every start and the wall bound refuses it
    big = Q.preflight(result="q297_pilot_cost_r3", stride=1)
    assert not big["holds"] and any("under" in w for w in big["why"]), big["why"]
    bad = Q.preflight(result="q297_pilot_cost_r4", cells=("control", "nonsense"))
    assert not bad["holds"]


def test_the_preflight_refuses_a_cell_whose_lever_is_not_in_its_job(monkeypatch, tmp_path):
    import extended

    _s1()
    if Q.bars_problem():
        pytest.skip("the bars are not linked in this tree")
    monkeypatch.setattr(extended, "RESULTS_DIR", tmp_path)
    real = Q.cell_designs

    def no_phase(control, rspace, cells=Q.CELLS):          # the planted defect: the per-phase cell carries no phase_w
        out = real(control, rspace, cells)
        if "phase_w" in out:
            out["phase_w"].pop("phase_w")
        return out

    monkeypatch.setattr(Q, "cell_designs", no_phase)
    pf = Q.preflight(result="q297_pilot_cost_r5")
    assert not pf["holds"] and any(w.startswith("phase_w:") and "per-phase" in w for w in pf["why"]), pf["why"]


def test_the_script_names_no_seed_and_draws_no_randomness():
    text = (ROOT / "scripts" / "q297_pilot.py").read_text(encoding="utf-8")
    for token in ("random", "default_rng", "seed="):
        assert token not in text.replace("seed=int(SVS.pilot_coin()[0])", "").replace("seed=int(seed)", ""), token


def test_main_runs_the_whole_glue_on_a_synthetic_runner_and_writes_only_closed_rows(monkeypatch, capsys):
    """`main` end to end on the fake runner: the control and cell designs from r10's manifest, the plan, the calls, the
    machine rows, the closed-list checks and the parameters, with the result writer and the world's checks replaced
    (nothing is written, no bar is read)."""
    _s1()
    from extended import resolution_range as RNG
    from extended import results as RES
    from extended import survey_parts as SP

    dates = [r["date"] for r in csv.DictReader(open(ROOT / "results" / "search_calendar.csv", newline="", encoding="utf-8"))]
    seen: dict = {}

    class Runner2(FakeRunner):
        def __init__(self, **kw):
            super().__init__()
            seen["kw"] = kw

        @property
        def world(self):
            return types.SimpleNamespace(dates=dates, hist=types.SimpleNamespace(days=[]), day_kinds={}, cal=None)

        def _cell(self, sch):
            return sch["design"].get("cell", "x")

    monkeypatch.setattr(Q, "pilot_runner_class", lambda: Runner2)
    monkeypatch.setattr(Q, "preflight", lambda **k: {"holds": True, "plan": {"baselines": {"starts": 17}}})
    monkeypatch.setattr(Q, "build_schedule", lambda d: {"design": dict(d)})
    monkeypatch.setattr(SP, "load_stops", lambda cite: types.SimpleNamespace(days=[]))
    monkeypatch.setattr(RNG, "check_stop_identity", lambda *a, **k: None)
    from extended import survey_route as SR

    monkeypatch.setattr(SR, "trailing", lambda *a, **k: None)
    got = {}
    monkeypatch.setattr(RES, "write_result", lambda df, name, **kw: got.update(df=df, name=name, **kw))
    assert Q.main(["--cells", "control,dll,five", "--result", "q297_pilot_cost_t1"]) == 0
    df, params = got["df"], got["parameters"]
    assert got["name"] == "q297_pilot_cost_t1" and got["script"] == "scripts/q297_pilot.py"
    assert Q.row_problems(df.to_dict("records")) == [] and Q.param_problems(params) == []
    labels = set(df["label"])
    assert {"world", "baselines:screen", "design:screen:dll", "real:screen:five", "table:control"} <= labels
    assert not any(l.endswith(":rl3") for l in labels)                                   # only the cells asked for
    assert set(params["cells"]) == {"control", "dll", "five"} and params["stride"] == 64
    assert params["control_design_id"] == "a5559446d76ce4ed" and params["cells"]["control"]["design_id"] == "a5559446d76ce4ed"
    assert seen["kw"]["coin_role"] == "survey_topstep_pilot"
    assert "pilot-plan: " in capsys.readouterr().out


# ------------------------------------------------------------------------------------------------ Q-300 item 4


def _hand_designs():
    on = {f"{s}.0.{k}": None for s in Q.SLOTS for k in Q.SLOT_KEYS}
    on.update({f"{s}.0.on": "off" for s in Q.SLOTS})
    a = dict(on, **{"london.0.on": "on", "london.0.S1": 0.5, "ny_am.0.on": "on", "ny_am.0.S1": 0.7, "S2": 1.0})
    b = dict(a, **{"S2": 1.5, "phase_w": {"evaluation": 1.5}})
    return {"control": a, "phase_w": b}


def test_q300_s1_at_the_survey_k_sets_every_on_slot_only_and_refuses_a_held_off_session():
    """Q-300 item 4: `at_survey_k` sets each on slot's S1 to `combined_base.s1_stop` and nothing else; the cells
    still differ from the control only in their own keys; a cell with a session on that the map holds off refused."""
    from test_q300_fill import _region

    from extended import combined_base as CBS

    reg = _region()                                          # the hand region: asia held off, ny_pm w_max 2
    ds = _hand_designs()
    got = Q.at_survey_k(ds, reg)
    for name, d in ds.items():
        diff = set(Q.differences(d, got[name]))
        assert diff == {"london.0.S1", "ny_am.0.S1"}, name
        assert got[name]["london.0.S1"] == CBS.s1_stop(reg, "london")
        assert got[name]["ny_am.0.S1"] == CBS.s1_stop(reg, "ny_am")
        assert got[name]["evening.0.S1"] is None                              # an off slot untouched
    assert set(Q.differences(got["control"], got["phase_w"])) == set(Q.differences(ds["control"], ds["phase_w"]))
    bad = {"control": dict(ds["control"], **{"asia.0.on": "on", "asia.0.S1": 0.4})}
    with pytest.raises(Q.PilotRefused, match="holds off"):
        Q.at_survey_k(bad, reg)
    assert Q.param_problems({"task": "x", "s1": {"rule": Q.S1_SURVEY_RULE}}) == []


def test_q300_the_survey_region_is_the_committed_map_at_its_manifests_sha():
    reg, cite = Q.survey_region()
    man = json.loads((ROOT / (Q.SURVEY_MAP + ".manifest.json")).read_text(encoding="utf-8"))
    assert cite == {"rule": Q.S1_SURVEY_RULE, "map": Q.SURVEY_MAP, "map_sha256": man["sha256"]}
    from extended import combined_base as CBS

    for s in Q.SLOTS:
        k = CBS.s1_stop(reg, s)
        assert k is None or (math.isfinite(k) and k > 0)


def test_q300_the_cells_at_the_survey_k_build_their_jobs(world):
    """With S1 supplied: every cell at the survey's k is admitted by the route's space with its job and its lever
    (the preflight's own checks), and differs from the control at the survey's k only in its declared keys."""
    reg, _ = Q.survey_region()
    ds = Q.at_survey_k(world.designs, reg)
    ctl = ds["control"]
    for name, keys in DECLARED.items():
        assert set(Q.differences(ctl, ds[name])) == keys, name
    for name, d in ds.items():
        job = Q.job_for(d, world.base, **world.kw)
        assert Q.lever_problems(name, job) == [], name

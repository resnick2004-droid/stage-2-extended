"""Q-234 (E-315, E-317): F-13's design runner (`extended/survey_runner.py`), items 2, 3 and 5 of the draft's head list,
on synthetic bars only (the child `tests/survey_runner_child.py`, the vendored tree on its path):

* every design-wide searched lever reaches the job, each moved alone, and the runner's map is the declared space's
  design-wide levers exactly (its held and refused levers too); **the room cap and the stand-aside are set in every
  design** of a 64-point declared-space sample, the registered job's sizing, and a sizing without them refuses;
* **an evaluation at zero contracts with room left ends** (C-1): every out-of-room end holds a positive room that buys
  no micro; some occur on the toy; a job without the room cap refuses;
* E-317 (2) (b) on the runner: A7, A8 or A4 crossed with house money and Back2Funded off equals the baseline mode's
  vendored path at the same arguments, every record field and log;
* the stress arms are H4's runner's (`ARM_SPECS`) and reach the race;
* item 3's calls: a mismatched R refused before the facts, a flip leaf refused by name before the table, every lane's
  log through `check_taken_rr`, and each mutant runner (a call dropped, the route bypassed) caught;
* statically: the runner names none of the vendored pnl channel's readers and reaches the engine only through the
  route's `facts` and `route_simulate` (a planted bypass fails the scan);
* Q-264 round 8 (the pilot's failure, E-358): a window with no trade runs under the base job's own draws, equal to
  the vendored engine with the holding on; a traded window's router timed, held and strict; every block time the
  walk's, re-run apart; the pilot's preflight's synthetic check; each mutant killed.
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "survey_runner_child.py"
RUNNER = ROOT / "extended" / "survey_runner.py"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def test_every_searched_lever_reaches_the_job_and_every_design_sets_the_room_and_the_stand_aside():
    out = _child("mapping")
    assert out["ok"], out["problems"]
    assert out["sample"] == 64 and out["sizing_set"] == 64 and out["moves"] == 14


def test_an_evaluation_at_zero_contracts_with_room_left_ends():
    out = _child("out-of-room")
    assert out["ok"], out["problems"]
    assert out["ended_out_of_room"] > 0 and out["sat"] > 0


def test_no_account_ceiling_binds_under_the_band():
    """Q-264 round 2: at every risk the band's narrow edge buys at most each state's cap (the control above it)."""
    out = _child("ceiling-under-band")
    assert out["ok"], out["problems"]
    assert all(v["most"] <= v["file_cap"] <= v["registered_cap"] for v in out["states"].values())
    assert out["before"] > out["states"]["combine"]["registered_cap"]


def test_the_out_of_room_threshold_is_causal():
    """E-321 ruling 1: (a) fixed-stop jobs equal the vendored path; (b) the threshold unmoved by later days' stops;
    (c) the log minimum restored is killed on a range-scaled toy."""
    out = _child("threshold")
    assert out["ok"], out["problems"]
    assert out["fixed_stop_ends"] > 0
    assert out["log_min_mutant_killed"] == {"by_later_days": True, "by_the_run": True}
    assert out["own_cache_mutant_killed"] == {"by_the_pin": True, "by_the_draws_check": True}   # E-323 m2-1
    c, m = out["thresholds"]["causal"], out["thresholds"]["log_min"]
    assert c[0] == c[1] and m[0] != m[1] and m[0] > c[0]


def test_a3_as_run_and_the_refused_values():
    """m-2, m-3, m-8."""
    out = _child("a3-refusals")
    assert out["ok"], out["problems"]
    assert out["max_trades_an_account_day_one"] == 1
    assert out["p14_min_rpc"] > 0                                     # E-323 m2-3: P-14's least rung, declared


def test_the_path_seed_is_inert_on_the_replay():
    """m-7."""
    out = _child("seed-inert")
    assert out["ok"], out["problems"]
    assert out["trades"] > 0


def test_crossed_inventory_and_pricing_with_house_and_back2funded_off_equal_the_vendored_path():
    out = _child("crossed-identity")
    assert out["ok"], out["problems"]
    assert out["cases"] == 3


def test_the_stress_arms_are_h4s_and_reach_the_race():
    out = _child("arms")
    assert out["ok"], out["problems"]
    assert out["worse_checked"] > 0 and 0.05 < out["missed_share"] < 0.15


def test_a_window_with_no_trade_runs_under_the_base_jobs_draws_and_the_times_are_the_walks():
    """Q-264 round 8 (the pilot's failure, E-358): `run_unit` -> `route_simulate` -> the survey's replay -> the vendored
    `SharedDayDraws`, with the base job's own draws, on two windows with no trade -- the leading sessions, and a tail
    after the last trade run to the block's end (the red team's m-3; the toy's tail variant) -- refused at 4160223 with
    the pilot's D-351 error, and on a traded one: the traded window's router timed, held and strict; each empty
    window's lifted and idle, its run equal to the vendored engine's with the holding on and an empty log read as timed; every trade's
    block times equal to its order re-filled and re-walked alone; the four mutants killed."""
    out = _child("empty-window")
    assert out["ok"], out["problems"]
    assert set(out["reference_equal"]) == {"empty_lead", "empty_tail"} and all(out["reference_equal"].values())
    n = out["times"]
    assert n["trades"] > 0 and n["entries"] == n["exits"] == n["trades"]
    w = out["windows"]
    assert w["empty_lead"]["trades"] == 0 and w["empty_lead"]["horizon"] > 1 and w["traded"]["taken"] > 0
    assert all(r["gap"] is not None and r["held"] and r["timed"] for r in w["traded"]["routers"])
    t = w["empty_tail"]
    assert t["trades"] == 0 and t["horizon"] > 1 and t["start"] + t["horizon"] == w["traded"]["start"] + w["traded"]["horizon"]
    for name in ("empty_lead", "empty_tail"):
        assert all(not r["held"] and r["routed"] == 0 for r in w[name]["routers"])
    m = out["mutants"]
    assert m["exemption_removed"] and m["exemption_widened"]
    assert m["exemption_removed_by_window"] == {"empty_lead": True, "empty_tail": True}
    assert all(m[k]["by_walk"] and m[k]["by_guard"] for k in ("times_dropped", "times_defaulted"))


def test_the_pilot_preflight_builds_the_replays_draws_on_a_window_with_no_trade():
    """Q-264 round 8: `survey_runner.window_check` (the preflight's synthetic check) holds on the base job and refuses,
    naming D-351, with the exemption removed or widened; the pilot's preflight runs it and refuses by it."""
    out = _child("window-check")
    assert out["ok"], out["problems"]
    assert out["mutant_killed"] and out["preflight_mutant_killed"] and out["widened_killed"]


def test_check_vacuous_and_the_prepare_times_guard_refuse_and_their_deleted_calls_are_killed():
    """Q-264 round 8, the red team's m-1 and m-2: `survey_replay.check_vacuous` refuses a router holding a trade,
    each counter non-zero, no router and a non-empty race log, and passes an idle one; a gutted check and the replay
    with its call deleted are killed (a lift widened to a traded window then runs unrefused). `survey_runner.prepare`
    itself refuses zeroed or dropped block times naming Q-264 round 8; the prepare with its guard call deleted is
    killed."""
    out = _child("vacuous-and-prepare")
    assert out["ok"], out["problems"]
    assert out["idle_passes"] and all(out["refused"].values()) and len(out["refused"]) == 8
    assert out["widened_refused_by_belt"]
    m = out["mutants"]
    assert m["check_gutted"] and m["call_deleted"]
    assert out["prepare_refuses"] == {"zeroed": True, "dropped": True}
    assert m["guard_call_deleted"] == {"zeroed": True, "dropped": True}


def test_the_boundary_calls_and_their_mutants():
    out = _child("calls")
    assert out["ok"], out["problems"]
    assert out["taken_rr_calls"] == 3
    assert set(out["mutants"]) == {"policy-check-dropped", "flip-admitted", "route-bypassed", "runs-another-policy"}
    assert all(out["mutants"].values())


# ------------------------------------------------------------------------------------------------ the static scan

#: names a runner must never call: the vendored pnl channel's readers (`survey_route.PNL_READERS`) and the engine
#: reached around the route (`design_trades.facts_for`, the baseline mode's `simulate`)
FORBIDDEN_ATTRS = {"SharedDayDraw", "EmpiricalDraw", "shifted_blocks", "mean_r", "facts_for"}
FORBIDDEN_MODULES = {"extended.three_way_baseline", "extended.design_trades", "extended.gate"}
REQUIRED_CALLS = {("SR", "facts"), ("SR", "route_simulate"), ("SR", "check_policy_reads"), ("SR", "build")}


def scan(src: str) -> list[str]:
    tree = ast.parse(src)
    out = []
    calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRS:
            out.append(f"names {node.attr}")
        if isinstance(node, ast.ImportFrom) and node.module:
            names = {f"{node.module}.{a.name}" for a in node.names} | {node.module}
            if names & FORBIDDEN_MODULES:
                out.append(f"imports {sorted(names & FORBIDDEN_MODULES)}")
        if isinstance(node, ast.Import):
            out += [f"imports {a.name}" for a in node.names if a.name in FORBIDDEN_MODULES]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            calls.add((node.func.value.id, node.func.attr))
            if node.func.attr == "simulate" and node.func.value.id != "SR":
                out.append(f"calls {node.func.value.id}.simulate around the route")
        if isinstance(node, ast.keyword) and node.arg == "outcome":
            out.append("passes an outcome")
    out += [f"never calls {a}.{b}" for a, b in sorted(REQUIRED_CALLS - calls)]
    return out


def test_the_runner_reaches_the_engine_only_through_the_route():
    assert scan(RUNNER.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("old,new", [
    ("    facts = SR.facts(table, dates, tick_value=tick_value)",
     "    from extended import design_trades as DT\n    facts = DT.facts_for(table.trades, table.aux, dates)"),
    ("    rec, acct = SR.route_simulate(prep.table, prep.blocks,", "    acct = {}\n    rec = SRP.simulate(prep.blocks,"),
    ("    report = SR.check_policy_reads(checked, table)", "    report = {}"),
], ids=["facts-around-the-route", "engine-around-the-route", "policy-check-dropped"])
def test_a_planted_bypass_fails_the_scan(old, new):
    src = RUNNER.read_text(encoding="utf-8")
    assert src.count(old) == 1, old
    assert scan(src.replace(old, new))


# ------------------------------------------------------------------------------------------------ the parts


def test_the_runner_and_playbook_parts_take_their_declared_parameters_only():
    from extended import survey_parts as SP
    from extended import survey_playbook as PBW
    from extended import survey_runner as RN
    from extended import walker as W

    good = dict(coin_role="survey_topstep_coins", side_rules={"p14": "with_breakout", "rl3": "fade"},
                source_params={"rl3": {"kind": "pd", "cutoff": W.slot(14, 30)}})
    rn = SP.make_runner(**good)
    assert isinstance(rn, RN.DesignRunner)
    for bad in ({"coin_role": "survey_topstep_tests"}, {"side_rules": {"p14": "with_breakout", "rl3": "with"}},
                {"source_params": {"rl3": {"kind": "pd", "cutoff": W.slot(14, 0)}}}):
        with pytest.raises(RN.RunnerRefused):
            SP.make_runner(**{**good, **bad})
    with pytest.raises(RN.RunnerRefused, match="Protocol"):           # Q-234: the reading call reads a protocol
        rn({}, None)
    assert SP.make_playbook() is PBW.write

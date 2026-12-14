"""The child process of `tests/test_q203b_account_policy.py` (Q-203b): A15 and A17 wired into the survey's runner, on
synthetic bars only (`tests/survey_parts_world.py`, through `tests/survey_runner_child.py`'s toy job), the vendored
tree on its path, never the bar store. Prints one JSON line last.

    python tests/q203b_child.py mapping    # the bases add nothing to the job; every level reaches it; the refusals
    python tests/q203b_child.py routing    # each A15 level's offer order on synthetic accounts, the vendored router;
                                           # a mutant map per level killed
    python tests/q203b_child.py state      # each A17 rule's size on every booked trade of the toy, from the ledger
    python tests/q203b_child.py conduct    # one position at a time and no copied trade under every level and rule
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import survey_route_world as RW  # noqa: E402
import survey_runner_child as RC  # noqa: E402   (its toy job, its band at the caps)
from extended import lever_space as LS  # noqa: E402
from extended import survey_fast as SF  # noqa: E402
from extended import survey_playbook as PBW  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

RULES = ("floor", "target", "floor_target")
#: the playbook's A15 line before Q-203b (the base's text must not move)
BASE_A15_TEXT = ("each trade goes to the longest-waiting account that can take it; an account that cannot passes it to "
                 "the next")


def job_with(sp, rsp, b, *, a15=None, a17=None, **over):
    """The toy design's job with A15 and A17 set (the space holds them, so set on the firm path's levers the route
    passes, as a released space's design will carry them), through `survey_runner.job_args`."""
    d = RC.toy_design(sp, **over)
    job = RN.design_job(d, rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    lv = {**job.route.firm_levers, "S2": d["S2"]}
    if a15 is not None:
        lv["A15"] = a15
    if a17 is not None:
        lv["A17"] = a17
    args, levers, prov = RN.job_args(lv, b, trades_per_day=1)
    return dataclasses.replace(job, args=args, levers=levers, provenance=prov)


def prepared_with(sp, rsp, b, **kw):
    w = RC.world()
    return RN.prepare(job_with(sp, rsp, b, **kw), w["hist"], cal=w["cal"], day_kinds=w["kinds"],
                      news_windows=RC.NO_NEWS, fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE,
                      market_entry_ticks=RW.ENTRY_TICKS)


def _refused(fn, exc, text: str) -> bool:
    try:
        fn()
    except exc as e:
        return text in str(e)
    return False


# ------------------------------------------------------------------------------------------------ mapping


def mapping() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    base_job = RN.design_job(RC.toy_design(sp), rsp, base=b, side_rules=RW.SIDE_RULES,
                             source_params={"rl3": RW.RL3_PARAMS})
    a0 = base_job.args
    if set(a0) != {"seed", "draws", "path"} or "routing_rule" in a0["draws"]:
        problems.append(f"the base job carries {sorted(a0)} / draws {sorted(a0['draws'])}: the bases add nothing")
    if set(a0["draws"]) != {"protocol", *b.draws, "sizing"}:
        problems.append(f"the base draws are {sorted(a0['draws'])}")
    same = job_with(sp, rsp, b)
    if same.args != a0 or same.provenance != base_job.provenance:
        problems.append("the test's job builder at the bases is not design_job's job")
    if job_with(sp, rsp, b, a15=("longest_waiting",), a17=("none",)).args != a0:
        problems.append("the bases as a space's fixed cells change the job")
    RN.check_engine_rules()
    for level, rule in RN.ROUTING.items():
        a = job_with(sp, rsp, b, a15=level)
        got = a.args["draws"].get("routing_rule", "absent")
        if got != ("absent" if rule is None else rule):
            problems.append(f"A15 {level}: the draws' routing_rule is {got!r}")
        rest = {k: v for k, v in a.args["draws"].items() if k != "routing_rule"}
        if rest != a0["draws"] or a.args["path"] != a0["path"] or "state_sizing" in a.args:
            problems.append(f"A15 {level} moved more than the routing rule")
        if rule is not None and level not in a.provenance["A15"]:
            problems.append(f"A15 {level}: the provenance does not name it")
        row = dict((r[0], r[1:]) for r in PBW.lever_lines(a))["A15"]
        if row != (level, RN.ROUTING_TEXT[level]):
            problems.append(f"A15 {level}: the playbook's line is {row}")
    if dict((r[0], r[1:]) for r in PBW.lever_lines(base_job))["A15"] != ("longest_waiting", BASE_A15_TEXT):
        problems.append("the base's playbook line for A15 moved")
    for rule in RULES:
        a = job_with(sp, rsp, b, a17=rule)
        st = a.args.get("state_sizing")
        if not isinstance(st, SRP.StateSizing) or st.rule != rule:
            problems.append(f"A17 {rule}: the job's state sizing is {st!r}")
        if a.args["draws"] != a0["draws"] or a.args["path"] != a0["path"]:
            problems.append(f"A17 {rule} moved more than the state sizing")
        if dict((r[0], r[1:]) for r in PBW.lever_lines(a))["A17"] != (rule, SRP.STATE_TEXT[rule]):
            problems.append(f"A17 {rule}: the playbook's line")
        # Q-297b part 2b: the size rule states the job's state rule (no longer refused), the trade's risk its own
        # function's; the log check, whose records hold no balance at a sized call, refuses it by name
        sr = PBW.size_rule(a)
        if sr.state is not st:
            problems.append(f"A17 {rule}: the playbook's size rule does not carry the job's state rule")
        kw = dict(balance=100.0, room=900.0, stop_ticks=12, rr=1.5)
        if sr.state_risk("combine", 400.0, **kw) != st.risk("combine", 400.0, **kw):
            problems.append(f"A17 {rule}: the page's risk is not the state rule's")
        if not _refused(lambda: PBW.log_problems(types.SimpleNamespace(size=sr), [], None, (), 0, {}, {}),
                        PBW.PlaybookRefused, "Q-297b part 2b"):
            problems.append(f"A17 {rule}: the log check reads a state rule it holds no state for")
        if PBW.size_rule(base_job).state is not None:
            problems.append("the base's size rule carries a state rule")
    refusals = {
        "closest_to_target with consistency": _refused(
            lambda: job_with(sp, rsp, b, a15="closest_to_target", A5="consistency"), RN.RunnerRefused,
            "'consistency'"),
        "by_component": _refused(lambda: job_with(sp, rsp, b, a15="by_component"), RN.RunnerRefused, "A15 is one of"),
        "value_map": _refused(lambda: job_with(sp, rsp, b, a15="value_map"), RN.RunnerRefused, "A15 is one of"),
        "A17 unknown": _refused(lambda: job_with(sp, rsp, b, a17="half"), RN.RunnerRefused, "A17 is one of"),
    }
    from propedge.campaign.lockstep import ConductModel

    rtp = dataclasses.replace(b, conduct=ConductModel(rtp=True, enforcement_p=0.0))
    refusals["A17 under RTP"] = _refused(lambda: job_with(sp, rsp, rtp, a17="floor"), RN.RunnerRefused,
                                         "Responsible Trading")
    if job_with(sp, rsp, rtp).args.get("state_sizing") is not None:
        problems.append("RTP with A17 none")
    p15, p17 = prepared_with(sp, rsp, b, a15="most_room"), prepared_with(sp, rsp, b, a17="floor")
    for name, prep in (("A15", p15), ("A17", p17)):
        refusals[f"fast evaluator {name}"] = _refused(
            lambda: SF.run_units(prep, [(0, (0,), 1)], evaluator="fast", audit_spec="any", seed=RC.coin_seed(),
                                 part=0, history=0), RN.RunnerRefused, "Q-203b")
    start, horizon = RC.window(p17)
    refusals["A17 on the baseline mode's replay"] = _refused(
        lambda: SR.route_simulate(p17.table, p17.blocks, p17.args, p17.facts, start, [0], horizon,
                                  dates=list(p17.dates), levers=None, seed=RC.coin_seed(), part=0, history=0,
                                  block_sessions=len(p17.dates)), SR.RouteRefused, "Q-203b")
    problems += [f"not refused: {k}" for k, v in refusals.items() if not v]
    return {"ok": not problems, "problems": problems, "levels": sorted(RN.ROUTING), "rules": sorted(RULES),
            "refusals": refusals}


# ------------------------------------------------------------------------------------------------ routing


C0, F0, C1, F1 = ("combine", 0), ("funded", 0), ("combine", 1), ("funded", 1)
KEYS = (C0, F0, C1, F1)                       # the lockstep loop's day list
STAMPS = {C0: 4, F0: 3, C1: 1, F1: 2}         # each account's last routed trade (oldest: C1)
CUSHIONS = {C0: 500.0, F0: 2000.0, C1: 1800.0, F1: 300.0}
PROGRESS = {C0: 0.2, F0: 0.4, C1: 0.9, F1: 0.1}
FLOOR = -2000.0
#: each level's offer order, stated from its declared meaning (not from the router)
ORDERS = {
    "longest_waiting": [C1, F1, F0, C0],      # oldest stamp first
    "round_robin": [C0, F0, C1, F1],          # the day's list, from its start (no trade routed yet)
    "closest_to_target": [C1, F0, C0, F1],    # progress, highest first
    "most_room": [F0, C1, C0, F1],            # cushion, largest first
    "funded_first": [F1, F0, C1, C0],         # funded, then evaluations, each longest-waiting
    "evaluation_first": [C1, C0, F1, F0],     # evaluations, then funded, each longest-waiting
}


class Asked:
    def __init__(self, key, log, answer):
        self.key, self.log, self.answer = key, log, answer

    def can_take(self, h, j, balance, floor):
        self.log.append(self.key)
        return self.answer


def offer_order(level: str, a5: str = "standard") -> tuple[list, tuple | None]:
    """(the accounts the vendored router asks, in order, when none can take the trade; the account it hands the trade
    to when all can) for one trade, under the job's routing rule for `level`."""
    from propedge.campaign.shared_days import TradeRouter

    rule = RN.routing_rule(level, a5=a5)
    out = []
    for answer in (False, True):
        table = types.SimpleNamespace(historical_day=lambda d: 0)
        rt = TradeRouter(table, [1], [(np.array([600.0]), np.array([645.0]))], able=True, rule=rule, rule_seed=0)
        rt._last.update(STAMPS)
        rt._tick = max(STAMPS.values())
        if rt.wants_progress:
            rt.progress = dict(PROGRESS)
        log: list = []
        draws = {k: Asked(k, log, answer) for k in KEYS}         # held here: the router keeps weak references
        for k, d in draws.items():
            rt.register(k, d)
        rt.begin_day(0, list(KEYS), states={k: (FLOOR + CUSHIONS[k], FLOOR) for k in KEYS})
        took = [k for k, js in rt.assignments(0).items() if js]
        out.append((log, took[0] if took else None))
    return out[0][0], out[1][1]


def routing() -> dict:
    problems: list[str] = []
    orders = {}
    for level in RN.ROUTING:
        asked, took = offer_order(level)
        orders[level] = [list(k) for k in asked]
        if asked != ORDERS[level]:
            problems.append(f"{level}: offered {asked}, its declared order {ORDERS[level]}")
        if took != ORDERS[level][0]:
            problems.append(f"{level}: handed to {took}, not its first {ORDERS[level][0]}")
    # a mutant map per level: the level sent to the next level's rule
    names = list(RN.ROUTING)
    killed = 0
    saved = dict(RN.ROUTING)
    try:
        for i, level in enumerate(names):
            RN.ROUTING[level] = saved[names[(i + 1) % len(names)]]
            try:
                asked, took = offer_order(level)
            finally:
                RN.ROUTING[level] = saved[level]
            killed += int(asked != ORDERS[level])
    finally:
        RN.ROUTING.clear()
        RN.ROUTING.update(saved)
    # the job's rule reaches the vendored router the survey's replay builds
    sp, rsp = RC.toy_space()
    b = RC.base()
    for level, rule in RN.ROUTING.items():
        prep = prepared_with(sp, rsp, b, a15=level)
        sd, _ = SRP.draws_for_window(prep.blocks, prep.args)
        if sd.router.rule != rule or sd.router.one_at_a_time != b.draws["one_at_a_time"] or not sd.router.able:
            problems.append(f"{level}: the replay's router holds rule {sd.router.rule!r}, gap {sd.router.one_at_a_time}")
    return {"ok": not problems and killed == len(names), "problems": problems, "orders": orders,
            "mutants_killed": killed}


# ------------------------------------------------------------------------------------------------ state


def _goal_room(kind: str, a5: str) -> tuple[float, float]:
    """The kind's goal and start room stated apart from the module: the verified rules, b* by `modes_rules`."""
    from extended import modes_rules as MR
    from extended import modes_terms as M

    if kind == "combine":
        return float(LS.rule("combine_profit_target")), float(LS.rule("combine_mll"))
    mode = {"standard": "TS/std", "consistency": "TS/con"}[a5]
    return float(MR.b_star(M.funded_terms(mode))["b_star"]), -float(LS.rule("xfa_mll_start"))


def want_risk(rule: str, r: float, *, kind: str, balance: float, room: float, stop: int, rr: float, tv: float,
              a5: str) -> float:
    goal, start = _goal_room(kind, a5)
    one = stop * tv
    out = r
    if rule in ("floor", "floor_target"):
        out = min(out, r * max(0.0, min(1.0, room / start)))
    if rule in ("target", "floor_target") and goal - balance > 0:
        win = math.floor(rr * stop + 1e-9) * tv
        out = min(out, math.ceil((goal - balance) / win - 1e-9) * one)
    return max(out, min(one, r))


def _rows(run) -> list[dict]:
    return [dict(r, lane=lane) for lane, p in enumerate(run.records.paths) for r in (getattr(p, "trades", None) or [])]


def state() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    checked, below = {}, {}
    tv = float(b.tick_value)
    for rule in RULES:
        prep = prepared_with(sp, rsp, b, a17=rule)
        proto = prep.args["draws"]["protocol"]
        run, _ = RC.unit(prep)
        rows = _rows(run)
        n = nb = 0
        for r in rows:
            if r.get("state_rule") != rule:
                problems.append(f"{rule}: a booked trade without the rule ({r.get('state_rule')!r})")
                continue
            base = float(proto.combine_risk if r["kind"] == "combine" else proto.funded_risk)
            if float(r["state_base_risk"]) != base:
                problems.append(f"{rule}: the leg's risk {r['state_base_risk']} is not the protocol's {base}")
            room = float(r["balance_before"]) - float(r["floor"])
            if abs(float(r["room"]) - room) > 1e-9:
                problems.append(f"{rule}: the room the draw saw {r['room']} is not the cushion {room}")
            stop = float(r["risk_per_contract"]) / tv
            if abs(stop - round(stop)) > 1e-9:
                problems.append(f"{rule}: a stop of {stop} ticks")
            want = want_risk(rule, base, kind=r["kind"], balance=float(r["balance_before"]), room=room,
                             stop=int(round(stop)), rr=float(r["rr"]), tv=tv, a5=proto.payout_path)
            if abs(float(r["intended_risk"]) - want) > 1e-9:
                problems.append(f"{rule}: {r['kind']} trade at balance {r['balance_before']}: intended "
                                f"{r['intended_risk']}, the rule's {want}")
            n += 1
            nb += int(want < base - 1e-9)
        checked[rule], below[rule] = n, nb
    base_prep = RC.prepared(sp, rsp, b)
    base_run, _ = RC.unit(base_prep)
    base_rows = _rows(base_run)
    if any("state_rule" in r for r in base_rows):
        problems.append("the base's trades carry a state rule")
    # the check's positive control: the base's own sizes fail the floor rule's oracle somewhere
    proto = base_prep.args["draws"]["protocol"]
    control = sum(
        abs(float(r["intended_risk"]) - want_risk(
            "floor", float(proto.combine_risk if r["kind"] == "combine" else proto.funded_risk), kind=r["kind"],
            balance=float(r["balance_before"]), room=float(r["balance_before"]) - float(r["floor"]),
            stop=int(round(float(r["risk_per_contract"]) / tv)), rr=float(r["rr"]), tv=tv,
            a5=proto.payout_path)) > 1e-9 for r in base_rows)
    if not control:
        problems.append("the oracle cannot fail: the base's sizes pass the floor rule's")
    return {"ok": not problems and all(checked.values()), "problems": problems[:20], "checked": checked,
            "below_leg": below, "control_fails": control}


# ------------------------------------------------------------------------------------------------ conduct


def conduct() -> dict:
    from extended import levers_path as LP

    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    routers: dict[str, str | None] = {}
    runs = taken = 0
    logs: dict = {}
    cells = [("A15", lv) for lv in RN.ROUTING] + [("A17", r) for r in RULES]
    orig = LP.simulate_lockstep_path
    for lever, level in cells:
        seen: list = []

        def spy(*a, **k):
            rt = getattr(k.get("day_hook"), "__self__", None)
            seen.append(None if rt is None else (rt.rule, rt.one_at_a_time, rt.able, rt.times is not None))
            return orig(*a, **k)

        prep = prepared_with(sp, rsp, b, **{lever.lower(): level})
        LP.simulate_lockstep_path = spy
        try:
            run, _ = RC.unit(prep)
        finally:
            LP.simulate_lockstep_path = orig
        runs += 1
        rules = {s[0] for s in seen if s is not None}
        if lever == "A15":
            routers[level] = rules.pop() if len(rules) == 1 else f"several: {rules}"
        if any(s is None or s[1] != b.draws["one_at_a_time"] or not s[2] or not s[3] for s in seen):
            problems.append(f"{lever} {level}: a router without the strict rule, able routing or times: {seen}")
        over = np.asarray(run.records.overlaps)
        if over.size == 0 or over.any():
            problems.append(f"{lever} {level}: positions held at once {over.tolist()}")
        logs[(lever, level)] = [(r["lane"], r["kind"], r["index"], r["day"]) for r in _rows(run)]
        for lane, p in enumerate(run.records.paths):
            rows = getattr(p, "trades", None) or []
            keys = [(int(r["historical_day"]), int(r["trade_index"])) for r in rows]
            if len(keys) != len(set(keys)):
                problems.append(f"{lever} {level} lane {lane}: one trade taken by two accounts (copied)")
            taken += len(rows)
    base = logs[("A15", RN.ROUTING_BASE)]
    differ = sorted(f"{k[0]} {k[1]}" for k, v in logs.items() if v != base)
    if not differ:
        problems.append("no level or rule moved the taken trades on the toy: the wiring reaches nothing")
    return {"ok": not problems and taken > 0, "problems": problems, "runs": runs, "taken": taken, "routers": routers,
            "differ": differ}


SECTIONS = {"mapping": mapping, "routing": routing, "state": state, "conduct": conduct}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: q203b_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

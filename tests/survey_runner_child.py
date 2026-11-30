"""The child process of `tests/test_survey_runner.py` and `tests/test_survey_playbook.py` (Q-234): F-13's design runner
(`extended/survey_runner.py`) and playbook writer (`extended/survey_playbook.py`) on synthetic bars only
(`tests/survey_parts_world.py`), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/survey_runner_child.py mapping       # every searched lever onto the job; the room cap and stand-aside
                                                      # set in every design of a declared-space sample
    python tests/survey_runner_child.py out-of-room   # an evaluation at zero contracts with room left ends (C-1)
    python tests/survey_runner_child.py crossed-identity   # A7, A8, A4 crossed, A10 and A12 off: the survey's path
                                                      # equals the vendored (baseline-mode) path, every field
    python tests/survey_runner_child.py arms          # the stress arms reach the race as H4's runner reads them
    python tests/survey_runner_child.py playbook      # the playbook's stop and contracts against the taken-trade log
    python tests/survey_runner_child.py calls         # item 3: the boundary calls in order, and their mutants

The race's coin field is the tests' role's (`survey_seeds`' `survey_topstep_tests`, part SV-T); the draws are none.
"""
from __future__ import annotations

import dataclasses
import inspect
import json
import math
import sys
import textwrap
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

from extended import levers_terms as LT  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_playbook as PBW  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

SEEDS = (0, 1, 2)
#: the declared space's slots and sources (F-13's survey-spec block, the space part's parameters)
DECL_SLOTS = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
DECL_SOURCES = {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"], "ny_pm": ["p14"]}
#: the toys' design-wide settings: large risks, so the room, the evaluation's ceiling and the funded tiers bind
TOY = {"A4": "standard", "A12": 0, "A10": "replace", "S2": 1.5, "S3": 1500.0, "S4": 2000.0, "A6": 5, "A7": 3,
       "A11": 20, "A3": "all", "A5": "standard", "A8": "off", "A18": "elig"}
SAMPLE = 64                                                    # declared-space points checked for the sizing


def coin_seed() -> int:
    return int(SVS.issue("survey_topstep_tests"))


def toy_space():
    with RW.s1_loaded():
        sp = SP.make_space(slots=RW.SLOTS, sources={"london": ["p14"], "ny_am": ["p14", "rl3"], "ny_pm": ["p14"]},
                           held=SP.HELD, design_wide=["S2"])
        rsp = SP.route_space(RW.SLOTS)
    return sp, rsp


def toy_design(sp, **over) -> dict:
    d: dict = {}
    for dim in sp.dims:
        if dim.slot is not None:
            d[dim.name] = SS.OFF if dim.name.endswith(".on") else None
        elif dim.kind == SS.CAT:
            d[dim.name] = dim.values[0]
        else:
            d[dim.name] = int(dim.lo) if dim.kind == SS.INT else float(dim.lo)
    d.update(TOY)
    d = RW.with_slot(sp, d, "ny_am.0", T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120, S1=0.2)
    d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=60, last=300, S1=0.5)
    d = RW.with_slot(sp, d, "ny_pm.0", T1="p14", T4=2, T5="market", first=0, last=120, S1=0.15)
    d.update(over)
    for n in sp.names():
        d.setdefault(n, None)
    why = sp.check(d)
    if why is not None:
        raise AssertionError(f"the toy design is refused by the space: {why}")
    return d


_WORLD: dict = {}


def world():
    if not _WORLD:
        b = PW.bars(long=True)
        hist = T.History.from_bars(b)
        cal = RW.fake_sources(b)
        _WORLD.update(hist=hist, cal=cal, kinds=RW.day_kinds(hist))
    return _WORLD


def base(bankroll: float = 1e6) -> RN.BaseJob:
    return RN.base_job(seed=coin_seed(), bankroll=bankroll)


def prepared(sp, rsp, b=None, **over):
    w = world()
    job = RN.design_job(toy_design(sp, **over), rsp, base=b or base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS})
    return RN.prepare(job, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=None,
                      fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)


def window(prep):
    first = min(prep.facts)[0]
    start = max(0, first - 1)
    return start, len(prep.dates) - start


def unit(prep, arm: str = RN.POINT, seeds=SEEDS, **kw):
    start, horizon = window(prep)
    return RN.run_unit(prep, start, seeds, horizon, arm=arm, seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0,
                       calendar=frozenset(date.fromisoformat(x) for x in prep.dates), **kw), start


# ------------------------------------------------------------------------------------------------ mapping


def mapping() -> dict:
    """Every design-wide searched lever onto the job, each moved alone, and the sizing in a declared-space sample."""
    sp, rsp = toy_space()
    b = base()
    problems: list[str] = []

    def args_of(**over):
        job = RN.design_job(toy_design(sp, **over), rsp, base=b, side_rules=RW.SIDE_RULES,
                            source_params={"rl3": RW.RL3_PARAMS})
        return job.args, job.levers

    a0, lv0 = args_of()
    p0, d0 = a0["path"], a0["draws"]
    sub, act = LT.standard_prices()
    want0 = {"max_concurrent_combines": 3, "stop_buying_when_queued": True, "subscription": sub, "activation": act,
             "max_concurrent_accounts": 5, "purchase_budget": (20, RN.month_sessions()), "max_total_accounts": None}
    for k, v in want0.items():
        if p0.get(k) != v:
            problems.append(f"base: path {k} is {p0.get(k)!r}, not {v!r}")
    if (sub, act) != (float(b.rules.subscription), float(b.rules.activation)):
        problems.append("the standard price path is not the ledger's prices")
    pr = d0["protocol"]
    if (pr.combine_rr, pr.funded_rr, pr.combine_risk, pr.funded_risk, pr.payout_path) != (1.5, 1.5, 1500.0, 2000.0,
                                                                                         "standard"):
        problems.append("base: the protocol does not carry S2, S3, S4 and A5")
    leaves = [lf for lf, _ in SR._policy_leaves(p0["risk_policy"])]
    if [(lf.risk, lf.rr, lf.max_trades) for lf in leaves] != [(1500.0, 1.5, None), (2000.0, 1.5, None)]:
        problems.append(f"base: the policy's leaves {[(lf.risk, lf.rr, lf.max_trades) for lf in leaves]}")
    if not lv0.off or "funded_account_cls" in p0:
        problems.append("base: levers or a funded class set with A10 replace, A12 0, A18 elig")
    moves = {
        "A7": ({"A7": 7}, lambda a, lv: a["path"]["max_concurrent_combines"] == 7),
        "A8": ({"A8": "on"}, lambda a, lv: a["path"]["stop_buying_when_queued"] is False),
        "A4": ({"A4": "naf"}, lambda a, lv: (a["path"]["subscription"], a["path"]["activation"]) == LT.naf_prices()),
        "A6": ({"A6": 2}, lambda a, lv: a["path"]["max_concurrent_accounts"] == 2
               and a["draws"]["protocol"].max_concurrent_accounts == 2),
        "A11": ({"A11": 7}, lambda a, lv: a["path"]["purchase_budget"] == (7, RN.month_sessions())),
        "A5": ({"A5": "consistency"}, lambda a, lv: a["draws"]["protocol"].payout_path == "consistency"),
        "A3": ({"A3": "one"}, lambda a, lv: all(lf.max_trades == 1 for lf, _ in
                                                 SR._policy_leaves(a["path"]["risk_policy"]))),
        "A3cap": ({"A3": "cap"}, lambda a, lv: a["draws"]["protocol"].params.get("consistency_cap_exits") is True),
        "A18": ({"A18": "lock"}, lambda a, lv: a["path"].get("funded_account_cls") is RN.funded_class("lock")),
        "A10": ({"A10": "house_zero"}, lambda a, lv: lv.house == "zero"),
        "A12": ({"A12": 2}, lambda a, lv: lv.reactivations == 2),
        "S2": ({"S2": 2.5}, lambda a, lv: a["draws"]["protocol"].combine_rr == 2.5
               and all(lf.rr == 2.5 for lf, _ in SR._policy_leaves(a["path"]["risk_policy"]))),
        "S3": ({"S3": 900.0}, lambda a, lv: a["draws"]["protocol"].combine_risk == 900.0),
        "S4": ({"S4": 800.0}, lambda a, lv: a["draws"]["protocol"].funded_risk == 800.0),
    }
    for name, (over, ok) in moves.items():
        a, lv = args_of(**over)
        if not ok(a, lv):
            problems.append(f"{name}: the lever does not reach the job ({over})")
        if a["draws"]["protocol"].params.get("consistency_cap_exits") is not (over.get("A3") == "cap"):
            problems.append(f"{name}: the consistency cap is set off A3 cap")
    # the runner part builds the same job from the schedule builder's output
    rn = SP.make_runner(coin_role=SVS.COIN_ROLE, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    with RW.s1_loaded():                                       # the route's space is built with S1 (as in a run)
        sched = SP.make_schedule()(toy_design(sp))
        j2 = rn.job(sched, b)
    if j2.args["path"] != a0["path"] or j2.args["draws"] != a0["draws"] or j2.levers != lv0:
        problems.append("the runner part's job from the schedule is not design_job's")
    if p0["stop_buying_when_queued"] is not True:
        problems.append("A8 off does not stop buying while a pass waits")
    # the partition: every design-wide dimension of the declared space is mapped, every mapped lever a dimension
    with RW.s1_loaded():
        dsp = SP.make_space(slots=DECL_SLOTS, sources=DECL_SOURCES, held=SP.HELD, design_wide=["S2"])
        drsp = SP.route_space(DECL_SLOTS)
    wide = {d.name for d in dsp.dims if d.slot is None}
    if wide != set(RN.RUNNER_MAP):
        problems.append(f"the runner maps {sorted(RN.RUNNER_MAP)}, the space's design-wide levers are {sorted(wide)}")
    held = {k for k in dsp.fixed if k not in ("T2b", "T6", "T8", SS.OVERLAP_KEY, SS.FIRMS_KEY)}
    if held != set(RN.HELD_CELLS):
        problems.append(f"the runner holds {sorted(RN.HELD_CELLS)}, the space fixes {sorted(held)}")
    gone = {k for k, cls in dsp.refused.items() if cls != "DroppedLever"}
    if gone != set(RN.DECLARED_READINGS):
        problems.append(f"the refused levers {sorted(gone)} are not the runner's declared readings")
    # the sizing in every design of a declared-space sample (Sobol at the tests' role's seed)
    rep = SP.reachability(dsp, drsp, SAMPLE, seed=coin_seed(), side_rules=RW.SIDE_RULES,
                          source_params={"rl3": RW.RL3_PARAMS})
    n_set = 0
    for d in rep["designs"]:
        job = RN.design_job(d, drsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
        rule = job.args["draws"]["sizing"]
        if rule.room_cap is None or rule.stand_aside is None or rule != RN.registered_sizing(b.tick_value):
            problems.append(f"design {SS.design_id(d)}: the sizing's room cap or stand-aside is unset")
        else:
            n_set += 1
    # the refusal bites: the toy job's sizing (neither set) is refused
    from propedge.campaign.sizing import SizingRule

    try:
        RN.check_sizing(dataclasses.replace(SizingRule.from_ledger(), fee_schedule=(1.22, 3.78)), b.tick_value)
        problems.append("check_sizing admits the toy job's sizing (no room cap, no stand-aside)")
    except RN.RunnerRefused:
        pass
    reg = b.sizing
    if reg.room_cap != ("combine",) or [k for k, _, _ in reg.stand_aside] != ["combine", "funded"]:
        problems.append(f"the registered sizing's room cap {reg.room_cap} or stand-aside {reg.stand_aside}")
    return {"ok": not problems, "problems": problems[:12], "sample": len(rep["designs"]), "sizing_set": n_set,
            "moves": len(moves)}


# ------------------------------------------------------------------------------------------------ C-1's end


def out_of_room() -> dict:
    """An evaluation at zero contracts with room left ends: on the toy job, every combine the path ends out of room
    holds a positive room that buys no micro at the smallest stop its R is offered at; some do; and a job whose sizing
    drops the room cap (a planted defect) never ends one."""
    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    run, start = unit(prep)
    rpc_min = float(np.min(prep.table.aux["stop_ticks"].to_numpy(float))) * RW.TICK_VALUE
    ended, problems = 0, []
    for p in run.records.paths:
        for c in p.combines:
            if not c.out_of_room:
                continue
            ended += 1
            room = float(c.balance) - float(c.floor)
            if not (room > 0 and room + 1e-9 < rpc_min):
                problems.append(f"an out-of-room end with room {room} (smallest stop's risk a micro {rpc_min})")
    if ended == 0:
        problems.append("no evaluation ends out of room on the toy job")
    mut = dataclasses.replace(prep, args={**prep.args, "draws": {**prep.args["draws"], "sizing": dataclasses.replace(
        prep.args["draws"]["sizing"], room_cap=None)}})
    refused = False
    try:
        unit(mut)
    except RN.RunnerRefused:
        refused = True
    if not refused:
        problems.append("a job without the room cap ran (check_sizing did not refuse it)")
    return {"ok": not problems, "problems": problems[:8], "ended_out_of_room": ended}


# ------------------------------------------------------------------------------------------------ (b) on the runner


def crossed_identity() -> dict:
    """E-317 (2) (b) on the runner: A7, A8 and A4 crossed, A10 replace and A12 0 -- the survey's path (RD-03's, the
    design's levers off) equals the baseline mode's vendored path at the same arguments, every record field and log."""
    import survey_replay_child as RC

    sp, rsp = toy_space()
    problems, cases = [], 0
    for over in ({"A7": 7}, {"A8": "on", "A6": 1}, {"A4": "naf"}):
        prep = prepared(sp, rsp, **over)
        start, horizon = window(prep)
        kw = dict(seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0, block_sessions=len(prep.dates),
                  dates=list(prep.dates), calendar=frozenset(date.fromisoformat(x) for x in prep.dates),
                  keep_paths=True)
        mine, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, start, list(SEEDS), horizon,
                                    levers=prep.job.levers, **kw)
        theirs, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, start, list(SEEDS), horizon,
                                      levers=None, **kw)
        d = RC._eq(theirs, mine, "records")
        if d:
            problems.append(f"{over}: {d[:3]}")
        if not sum(len(lg) for lg in mine.logs):
            problems.append(f"{over}: no trade logged")
        cases += 1
    return {"ok": not problems, "problems": problems, "cases": cases}


# ------------------------------------------------------------------------------------------------ item 5: the arms


def h4_arm_specs() -> dict:
    """H4's runner's arms, read from `scripts/h4_rebaseline.py`'s `ARM_SPECS` text (each entry's name and ArmSpec)."""
    import ast

    tree = ast.parse((ROOT / "scripts" / "h4_rebaseline.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "ARM_SPECS":
            out = {}
            for el in node.value.elts:
                name = el.elts[0].value
                call = el.elts[3]
                out[name] = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
            return out
    raise AssertionError("no ARM_SPECS in scripts/h4_rebaseline.py")


def arms() -> dict:
    """The stress arms reach the race: equal to H4's; `missed_0.1` misses signals and the deciding arm none; on each
    lane's first trade (one account state for both arms) `worse_1` books a race's or a walk's same exit, at the same
    barriers, 2 d lower (a tick a side on the trade's dollars a tick)."""
    from extended import three_way_journey as J

    problems: list[str] = []
    h4 = h4_arm_specs()
    for name, spec in RN.ARMS.items():
        want = J.ArmSpec(**h4[name]) if name in h4 else None
        if want != spec:
            problems.append(f"arm {name}: {spec} is not H4's {h4.get(name)}")
    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    runs = {a: unit(prep, arm=a)[0] for a in RN.ARMS}
    laws = {a: [r["law"] for lg in runs[a].records.logs for r in lg] for a in runs}
    missed = laws["missed_0.1"].count("missed")
    if laws["off"].count("missed") or laws["worse_1"].count("missed"):
        problems.append("a signal missed off the missed arm")
    share = missed / max(1, len(laws["missed_0.1"]))
    if not 0.05 < share < 0.15:
        problems.append(f"the missed arm misses {share:.3f} of the signals it is handed")
    checked = 0
    for lane in range(len(SEEDS)):
        a, b = runs["off"].records.logs[lane][0], runs["worse_1"].records.logs[lane][0]
        if (a["i"], a["j"]) != (b["i"], b["j"]):
            problems.append(f"lane {lane}: the arms' first trades differ")
            continue
        if a["law"] == b["law"] and a["law"] in ("race", "walk") and a["exit"] == b["exit"] and abs(a["L_ticks"] - b["L_ticks"]) < 1e-9 \
                and abs(a["G"] - b["G"]) < 1e-9:
            checked += 1
            if abs((a["out"] - b["out"]) - 2.0 * a["d"]) > 1e-6:
                problems.append(f"lane {lane}: worse_1 books {b['out']} against {a['out']} (d {a['d']})")
    if checked == 0:
        problems.append("no first trade compared under worse_1")
    return {"ok": not problems, "problems": problems, "missed_share": round(share, 4), "worse_checked": checked}


# ------------------------------------------------------------------------------------------------ the playbook


def _writers(pb):
    s = pb.size

    def state_blind(kind, sb, room, st):                   # one size: the plain risk at the entry allowance
        rpc = st * s.tick_value
        return min(int(math.floor(s.risk[kind] / rpc)), s.cap(kind, 0.0)), ""

    def room_blind(kind, sb, room, st):
        return s.contracts(kind, sb, 1e12, st)

    def tier_blind(kind, sb, room, st):                    # the top tier always
        return s.contracts(kind, 1e12, room, st)

    def ceiling_blind(kind, sb, room, st):                 # the evaluation's ceiling ignored
        sz = dataclasses.replace(s, combine_micros=10 ** 6)
        return sz.contracts(kind, sb, room, st)

    return {"state_blind": state_blind, "room_blind": room_blind, "tier_blind": tier_blind,
            "ceiling_blind": ceiling_blind}


#: the state each mutant writer must fail on
MUTANT_STATES = {"state_blind": PBW.STATES, "room_blind": ("near_floor",), "tier_blind": ("lower_tier",),
                 "ceiling_blind": ("eval_ceiling",)}


def playbook() -> dict:
    """The playbook's stop equals the route's per component and day; its contracts equal the firm path's taken-trade
    log trade by trade, each of the three account states present; each mutant writer fails on its state."""
    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    run, start = unit(prep)
    pb = PBW.write(prep.job)
    w = world()
    trail = SR.trailing(w["hist"], day_kinds=w["kinds"], cal=w["cal"])
    problems = list(PBW.stop_problems(pb, prep.job.route, trail))
    res = PBW.log_problems(pb, run.taken, prep.table, prep.dates, start, trail)
    problems += res["problems"][:6]
    for st in PBW.STATES:
        if res["states"][st] < 1:
            problems.append(f"the log holds no trade in the state {st}")
    killed = {}
    for name, fn in _writers(pb).items():
        r = PBW.log_problems(pb, run.taken, prep.table, prep.dates, start, trail, writer=fn)
        killed[name] = bool(r["problems"])
        if not r["problems"]:
            problems.append(f"the mutant writer {name} passes")
    # the stop's mutant: a playbook rounding down
    bad = dataclasses.replace(pb, components=tuple(dataclasses.replace(c, stop=_FloorStop(**dataclasses.asdict(c.stop)))
                                                   for c in pb.components))
    killed["stop_rounds_down"] = bool(PBW.stop_problems(bad, prep.job.route, trail))
    if not killed["stop_rounds_down"]:
        problems.append("a playbook whose stop rounds down passes")
    text = PBW.render(pb)
    for c in pb.components:
        if c.name not in text:
            problems.append(f"the page omits {c.name}")
    if "Skip NY PM alerts while an RL3 ticket" not in text or "One position at a time" not in text:
        problems.append("the page omits the firm-wide chain's execution rules")
    return {"ok": not problems, "problems": problems[:12], "checked": res["checked"], "states": res["states"],
            "mutants": killed}


@dataclasses.dataclass(frozen=True)
class _FloorStop(PBW.StopRule):
    def stop(self, trail_pts):
        s, why = super().stop(trail_pts)
        if s is None:
            return s, why
        return max(1, int(math.floor(float(self.k) * float(trail_pts) / float(self.tick)))), ""


# ------------------------------------------------------------------------------------------------ item 3: the calls


def _runner_mutant(fn: str, old: str, new: str):
    src = textwrap.dedent(inspect.getsource(getattr(RN, fn)))
    assert src.count(old) == 1, (fn, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), RN.__file__, "exec"),
         dict(RN.__dict__), ns)
    return ns[fn]


def calls() -> dict:
    """Item 3: the policy checked before the job is built (a mismatched R refused before the facts and blocks), a flip
    leaf refused by name before the route's table is built, every lane's log through `check_taken_rr` (counted), and
    each mutant runner dropping a call caught."""
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy

    sp, rsp = toy_space()
    w = world()
    job = RN.design_job(toy_design(sp), rsp, base=base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS})
    kw = dict(cal=w["cal"], day_kinds=w["kinds"], news_windows=None, fee_for_stop=lambda s: RW.FEE,
              tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    pr = job.args["draws"]["protocol"]
    wrong = RiskPolicy(id="wrong-r", root=Phase(combine=Leaf("c", pr.combine_risk, 2.0),
                                                 funded=Leaf("f", pr.funded_risk, 2.0)))
    flip = RiskPolicy(id="flip", root=Phase(combine=Leaf("c", pr.combine_risk, pr.combine_rr),
                                             funded=Leaf("f", pr.funded_risk, pr.funded_rr, source="flip")))
    counts = {"build": 0, "facts": 0, "taken_rr": 0}
    orig = {"build": SR.build, "facts": SR.facts, "taken_rr": SR.check_taken_rr}

    def spy(name):
        def f(*a, **k):
            counts[name] += 1
            return orig[name](*a, **k)
        return f

    SR.build, SR.facts, SR.check_taken_rr = spy("build"), spy("facts"), spy("taken_rr")
    out: dict = {}
    problems: list[str] = []

    def attempt(prep_fn, policy) -> tuple[str, dict]:
        for k in counts:
            counts[k] = 0
        j = dataclasses.replace(job, args={**job.args, "path": {**job.args["path"], "risk_policy": policy}})
        try:
            prep_fn(j, w["hist"], **kw)
            return "ran", dict(counts)
        except RN.RunnerRefused as e:
            return f"runner: {e}"[:120], dict(counts)
        except SR.RouteRefused as e:
            return f"route: {e}"[:120], dict(counts)
        except Exception as e:                                   # noqa: BLE001 -- a late engine error is the defect
            return f"late: {type(e).__name__}"[:120], dict(counts)

    try:
        why, c = attempt(RN.prepare, wrong)
        out["wrong_r"] = why
        if not (why.startswith("route:") and c["facts"] == 0):
            problems.append(f"a mismatched R is not refused before the facts ({why}, {c})")
        why, c = attempt(RN.prepare, flip)
        out["flip"] = why
        if not (why.startswith("runner:") and "flip leaf" in why and c["build"] == 0):
            problems.append(f"a flip leaf is not refused by name before the table is built ({why}, {c})")
        mutants = {
            "policy-check-dropped": (_runner_mutant("prepare", "    report = SR.check_policy_reads(", "    report = {} or ("),
                                     wrong, lambda why, c: why.startswith("route:") and c["facts"] == 0),
            "flip-admitted": (_runner_mutant("prepare", "    refuse_flip(job.args[\"path\"][\"risk_policy\"])\n", ""),
                              flip, lambda why, c: why.startswith("runner:") and "flip leaf" in why and c["build"] == 0),
        }
        killed = {}
        for name, (fn, pol, ok) in mutants.items():
            why, c = attempt(fn, pol)
            killed[name] = not ok(why, c)
        # every lane's log through check_taken_rr, through the route's accounting
        for k in counts:
            counts[k] = 0
        prep = RN.prepare(job, w["hist"], **kw)
        run, _ = unit(prep)
        out["taken_rr_calls"] = counts["taken_rr"]
        if counts["taken_rr"] != len(SEEDS) or len(run.accounting["logged"]) != len(SEEDS):
            problems.append(f"check_taken_rr ran {counts['taken_rr']} times on {len(SEEDS)} lanes")
        # a runner bypassing the route (the lever path's replay directly, no accounting, no lane's log checked)
        for k in counts:
            counts[k] = 0
        byp = _runner_mutant("run_unit", "    rec, acct = SR.route_simulate(prep.table, prep.blocks,",
                             "    acct = {}\n    rec = SRP.simulate(prep.blocks,")
        try:
            start, horizon = window(prep)
            r = byp(prep, start, SEEDS, horizon, seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0,
                    calendar=frozenset(date.fromisoformat(x) for x in prep.dates))
            killed["route-bypassed"] = "lanes" not in r.accounting or counts["taken_rr"] != len(SEEDS)
        except Exception:                                        # noqa: BLE001 -- a crash also kills it
            killed["route-bypassed"] = True
        out["mutants"] = killed
        for name, k in killed.items():
            if not k:
                problems.append(f"the mutant runner {name} passes")
    finally:
        SR.build, SR.facts, SR.check_taken_rr = orig["build"], orig["facts"], orig["taken_rr"]
    return {"ok": not problems, "problems": problems, **out}


SECTIONS = {"mapping": mapping, "out-of-room": out_of_room, "crossed-identity": crossed_identity, "arms": arms,
            "playbook": playbook, "calls": calls}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: survey_runner_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

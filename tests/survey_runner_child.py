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
    python tests/survey_runner_child.py threshold     # E-321 ruling 1: the causal out-of-room threshold, (a) to (c)
    python tests/survey_runner_child.py a3-refusals   # m-2, m-3, m-8: A3 as run; A9, A19, outcomes refused
    python tests/survey_runner_child.py seed-inert    # m-7: the path's seed inert on the replay
    python tests/survey_runner_child.py ceiling-under-band   # Q-264: the evaluation's ceiling and the funded tiers
                                                      # unreachable at the band's floor, at every risk
    python tests/survey_runner_child.py empty-window  # Q-264 round 8: the base job's draws on a window with no trade
                                                      # and a traded one; the times against the walk; the mutants
    python tests/survey_runner_child.py window-check  # Q-264 round 8: the preflight's synthetic check and its mutants
    python tests/survey_runner_child.py vacuous-and-prepare   # Q-264 round 8 m-1, m-2: check_vacuous and prepare's
                                                      # times guard, directly, and the mutants deleting their calls

The race's coin field is the tests' role's (`survey_seeds`' `survey_topstep_tests`, part SV-T); the draws are none.
**The band** (Q-264 round 2): the toys' large risks (`TOY`, so the room, the evaluation's ceiling and the funded tiers
bind) put their designs' own bands above the toys' stops, and under the band those ceilings cannot bind at all
(`ceiling-under-band`); every other section runs with the route's band stood in at the caps
(`survey_route_world.band_at_caps`), the engine's checks being their subject, not the band.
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

_BAND = RW.band_at_caps()
_BAND.__enter__()                    # Q-264 round 2 (the module docstring's band)

SEEDS = (0, 1, 2)
#: the declared space's slots and sources (F-13's survey-spec block, the space part's parameters)
DECL_SLOTS = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
DECL_SOURCES = {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"], "ny_pm": ["p14"]}
#: the toys' design-wide settings: large risks, so the room, the evaluation's ceiling and the funded tiers bind
TOY = {"A4": "standard", "A12": 0, "A10": "replace", "S2": 1.5, "S3": 1500.0, "S4": 2000.0, "A6": 5, "A7": 3,
       "A11": 20, "A3": "all", "A5": "standard", "A8": "off", "A18": "elig"}
SAMPLE = 64                                                    # declared-space points checked for the sizing


def NO_NEWS(i: int) -> tuple:
    """The toys' declared news windows: none (F-13 section 4: no verified news window reaches Topstep's accounts)."""
    return ()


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
    d = sp.repair(d, list(over))                        # a conditional lever (A18 under A5, E-321 (3)) settled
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
    return RN.prepare(job, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=NO_NEWS,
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
    prov = RN.design_job(toy_design(sp), rsp, base=b, side_rules=RW.SIDE_RULES,
                         source_params={"rl3": RW.RL3_PARAMS}).provenance
    if prov.get("joint_cap") != RN.JOINT_CAP or "able" not in prov.get("A15", ""):
        problems.append("the provenance does not name the lifted joint cap (m-1) or the able routing (B-1)")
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


def spy_engine():
    """The engine's decisions of one run, recorded (a test spy on the vendored `TierSizedDraw`'s methods, this child
    process only; nothing vendored is edited): every `can_take` (an offered trade's routing), every `out_of_room` (a
    session's end check), every sizing call with a trade (taken, stood aside or unsized). Returns (records, undo)."""
    from propedge.campaign.sizing import TierSizedDraw as TSD

    rec: dict = {"offers": [], "sessions": [], "trades": []}
    orig = {n: TSD.__dict__[n] for n in ("can_take", "out_of_room", "begin_session", "__call__")}

    def can_take(self, h, j, balance, floor):
        ok = orig["can_take"](self, h, j, balance, floor)
        rec["offers"].append({"kind": self.kind, "h": int(h), "j": int(j), "balance": float(balance),
                              "floor": float(floor), "ok": bool(ok)})
        return ok

    def out_of_room(self, balance, floor):
        out = orig["out_of_room"](self, balance, floor)
        rec["sessions"].append({"kind": self.kind, "balance": float(balance), "floor": float(floor), "out": bool(out)})
        return out

    def begin_session(self, balance, floor):
        self.__dict__["_spy_session"] = (float(balance), float(floor))
        return orig["begin_session"](self, balance=balance, floor=floor)

    def call(self, n, day, slot, cushion, need=None, stretch=False):
        before = int(self.stats.unsized)
        out = orig["__call__"](self, n, day, slot, cushion, need=need, stretch=stretch)
        lt = self.last_trade
        if lt is not None:
            why = "stood_aside" if lt.get("stood_aside") else ("unsized" if int(self.stats.unsized) > before else "")
            rec["trades"].append({"kind": self.kind, "h": int(lt["historical_day"]), "j": int(lt["trade_index"]),
                                  "session_balance": self.__dict__["_spy_session"][0],
                                  "room": float(np.asarray(cushion, float).ravel()[0]),
                                  "contracts": 0 if why else int(lt["contracts"]), "why": why})
        return out

    TSD.can_take, TSD.out_of_room, TSD.begin_session, TSD.__call__ = can_take, out_of_room, begin_session, call
    # the spy is the test's instrument: the source pin (E-323 m2-1) still reads the vendored functions themselves
    from extended import survey_replay as SRP_

    real_sources = SRP_.cache_sources

    def sources():
        got = real_sources()
        got["TierSizedDraw.out_of_room"] = orig["out_of_room"]
        return got

    SRP_.cache_sources = sources

    def undo():
        for k, v in orig.items():
            setattr(TSD, k, v)
        SRP_.cache_sources = real_sources

    return rec, undo


def out_of_room() -> dict:
    """C-1's end, causal (E-321 ruling 1): on the toy job every combine the path ends out of room holds a positive
    room below one micro at the design's smallest issuable stop (`causal_min_rpc`); some do; some combines sit (a trade
    passed while the room still buys a micro at the floor stop); and a job whose sizing drops the room cap is
    refused."""
    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    rec, undo = spy_engine()
    try:
        run, start = unit(prep)
    finally:
        undo()
    floor_rpc = float(prep.job.min_rpc)
    ended, problems = 0, []
    for p in run.records.paths:
        for c in p.combines:
            if not c.out_of_room:
                continue
            ended += 1
            room = float(c.balance) - float(c.floor)
            if not (room > 0 and room + 1e-9 < floor_rpc):
                problems.append(f"an out-of-room end with room {room} (the causal threshold {floor_rpc})")
    sat = sum(1 for r in rec["offers"] if r["kind"] == "combine" and not r["ok"]
              and r["balance"] - r["floor"] >= floor_rpc)
    if ended == 0:
        problems.append("no evaluation ends out of room on the toy job")
    if sat == 0:
        problems.append("no evaluation sits (a trade passed with room for a micro at the floor stop)")
    mut = dataclasses.replace(prep, args={**prep.args, "draws": {**prep.args["draws"], "sizing": dataclasses.replace(
        prep.args["draws"]["sizing"], room_cap=None)}})
    refused = False
    try:
        unit(mut)
    except RN.RunnerRefused:
        refused = True
    if not refused:
        problems.append("a job without the room cap ran (check_sizing did not refuse it)")
    return {"ok": not problems, "problems": problems[:8], "ended_out_of_room": ended, "sat": sat,
            "floor_rpc": floor_rpc}


# ------------------------------------------------------------------------------------------------ ruling 1: causal


def _fixed_stop_job(stop_ticks: int):
    """A baseline-shaped job with one fixed stop (`early_look`'s RL3 toy at `stop_ticks`, the registered sizing): its
    blocks, args, facts, window and the run's keywords."""
    import importlib.util

    import score_fv3_grid as gf

    from extended import design_trades as DT
    from extended import h4_coin_source as CS
    from propedge.campaign.risk_policy import RiskPolicy

    spec = importlib.util.spec_from_file_location("early_look_for_threshold", ROOT / "scripts" / "early_look.py")
    el = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = el
    spec.loader.exec_module(el)
    days, arrays = el.toy_bars(260, PW.derived(THRESH, 0))
    hist = DT.history_from_arrays(days, arrays)
    sp_ = DT.rl3_spec(el.KIND, el.CUTOFF, el.RULE, int(stop_ticks), name="fixed_stop_toy")
    ctxs = {i: T.DayContext(i, d) for i, d in enumerate(days)}
    tv = RN.micro_tick_value()
    built = DT.build_trades(sp_, hist, lambda i: ctxs[i], day_kinds={d: "n" for d in days}, rr_grid=CS.RR_GRID,
                            fresh_rr=1.5, fee_micro_eq=1.22, tick_value=tv, market_entry_ticks=1.0)
    blocks, _ = gf.gate_blocks(built.trades, days, tv, list(CS.RR_GRID), require_sides=True, require_exits=True)
    facts = DT.facts_for(built.trades, built.aux, days, tick_value=tv, rr_cols=CS.RR_GRID, entry_ticks=0.0)
    args = el.toy_args()
    proto = dataclasses.replace(args["draws"]["protocol"], combine_risk=1500.0, funded_risk=1500.0, combine_rr=1.5,
                                funded_rr=1.5, trades_per_day=max(1, max(len(b.pnl) for b in blocks)))
    args["draws"] = {**args["draws"], "protocol": proto, "sizing": RN.registered_sizing(tv)}
    args["path"] = {**args["path"], "risk_policy": RiskPolicy.from_protocol(proto, with_rr=True)}
    first = min(facts)[0]
    start = max(0, first - 1)
    run = dict(seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0, block_sessions=len(days), dates=days,
               calendar=frozenset(date.fromisoformat(x) for x in days), keep_paths=True, log=True)
    return list(blocks), args, facts, start, len(days) - start, run, int(stop_ticks) * tv


#: this child's stream of the tests' role for the fixed-stop toys' bars
THRESH = 3
#: the range-scaled toy of (b) and (c): each component's k raised so the window's narrowest stop is above S1's floor
WIDE = {"london.0.S1": 0.8, "ny_am.0.S1": 0.3, "ny_pm.0.S1": 0.25}


def threshold() -> dict:
    """E-321 ruling 1's tests, refusing: (a) on fixed-stop jobs the causal threshold (the fixed stop's own risk a micro)
    leaves every field equal to the vendored path (the baseline mode, D-318's log minimum); (b) on the range-scaled toy
    the threshold the draws read is unchanged when later days' stops are narrowed, and the run leaves it as declared;
    (c) a mutant restoring the log minimum is killed there."""
    import survey_replay_child as RC
    from extended import survey_replay as SRP
    from extended import three_way_baseline as TB
    from propedge.campaign.shared_days import SharedDayDraws

    problems: list[str] = []
    out: dict = {}
    # (a)
    ends = 0
    for st in (50, 80):
        blocks, args, facts, start, horizon, run, rpc = _fixed_stop_job(st)
        base = TB.simulate(blocks, args, facts, start, SEEDS, horizon, **run)
        mine = SRP.simulate(blocks, args, facts, start, SEEDS, horizon, levers=SRP.levers_of({}), min_rpc=rpc, **run)
        d = RC._eq(base, mine, "records")
        if d:
            problems.append(f"(a) fixed stop {st}: differs from the vendored path: {d[:3]}")
        ends += sum(int(c.out_of_room) for p in base.paths for c in p.combines)
    out["fixed_stop_ends"] = ends
    if ends == 0:
        problems.append("(a) no out-of-room end on the fixed-stop jobs: the identity is vacuous")
    # (b) the threshold reads no day's trades (a toy whose narrowest stop lies above S1's floor, so the two differ)
    sp, rsp = toy_space()
    prep = prepared(sp, rsp, **WIDE)
    start, horizon = window(prep)
    w = float(prep.job.args["draws"]["protocol"].combine_rr)
    n = len(prep.blocks)
    cut = start + horizon // 2
    later = [b if i < cut else dataclasses.replace(b, risk_per_contract=np.asarray(b.risk_per_contract, float) * 0.25)
             for i, b in enumerate(prep.blocks)]

    def threshold_of(blocks, fill) -> float:
        sd = SharedDayDraws({0: list(blocks[start:start + horizon])}, seed=prep.args["seed"], replay=True,
                            **prep.args["draws"])
        fill(sd)
        dr = sd.draw_for("combine", 0, 0)
        dr.set_risk(float(prep.job.args["draws"]["protocol"].combine_risk), w)
        return float(dr._min_offered_rpc(w))

    causal = lambda sd: SRP.causal_offered(sd, SRP.policy_rrs(prep.args), prep.job.min_rpc)   # noqa: E731
    log_min = lambda sd: None                                                                    # noqa: E731
    t0, t1 = threshold_of(prep.blocks, causal), threshold_of(later, causal)
    m0, m1 = threshold_of(prep.blocks, log_min), threshold_of(later, log_min)
    out["thresholds"] = {"causal": [t0, t1], "log_min": [m0, m1]}
    if not (t0 == t1 == float(prep.job.min_rpc)):
        problems.append(f"(b) the causal threshold moved with later days' stops: {t0} -> {t1}")
    if not m0 > float(prep.job.min_rpc):
        problems.append(f"(b) on the toy the log minimum {m0} is not above the causal floor: the toy cannot tell them")
    run, _ = unit(prep)                                          # the run leaves the cache as declared (check_offered)
    # (c) the log minimum restored: killed by the threshold's move with later days and by the run's own check
    by_move = m0 != m1
    orig = SRP.causal_offered
    SRP.causal_offered = lambda sd, rrs, v: sd._offered[0]          # the log fills it, as D-318 does
    by_run = False
    try:
        unit(prep)
    except SRP.ReplayRefused:
        by_run = True
    finally:
        SRP.causal_offered = orig
    killed = by_move and by_run
    out["log_min_mutant_killed"] = {"by_later_days": by_move, "by_the_run": by_run}
    # (c2) E-323 m2-1: the red team's probe -- every draw built on a cache of its own (the path's link to draw_for):
    # the shared cache untouched, each draw reading its log; killed by the draws' check at construction
    orig_f = SharedDayDraws.factories

    def own_cache(self):
        def mk(kind):
            def f(index, start_day):
                d = self.draw_for(kind, index, start_day)
                d._min_rpc = {}
                return d
            return f
        return mk("combine"), mk("funded")

    SharedDayDraws.factories = own_cache
    kills = {}
    real_pin = SRP.cache_source_problems
    try:
        for how in ("by_the_pin", "by_the_draws_check"):
            if how == "by_the_draws_check":                          # the pin silenced: the draws' own check alone
                SRP.cache_source_problems = lambda source=None: []
            kills[how] = False
            try:
                unit(prep)
            except SRP.ReplayRefused as e:
                kills[how] = ("source changed" in str(e)) if how == "by_the_pin" else ("shared declared" in str(e))
    finally:
        SharedDayDraws.factories = orig_f
        SRP.cache_source_problems = real_pin
    own_killed = all(kills.values())
    out["own_cache_mutant_killed"] = kills
    if not own_killed:
        problems.append("(c2) a draw on a cache of its own passes")
    if not killed:
        problems.append("(c) the mutant restoring the log minimum passes")
    return {"ok": not problems, "problems": problems, **out}


# ------------------------------------------------------------------------------------------------ (b) on the runner


def crossed_identity() -> dict:
    """E-317 (2) (b) on the runner: A7, A8 and A4 crossed, A10 replace and A12 0 -- the survey's path (RD-03's, the
    design's levers off) equals the baseline mode's vendored path at the same arguments, every record field and log."""
    import survey_replay_child as RC
    from extended import survey_replay as SRP_

    sp, rsp = toy_space()
    problems, cases = [], 0
    for over in ({"A7": 7}, {"A8": "on", "A6": 1}, {"A4": "naf"}):
        prep = prepared(sp, rsp, **over)
        start, horizon = window(prep)
        kw = dict(seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0, block_sessions=len(prep.dates),
                  dates=list(prep.dates), calendar=frozenset(date.fromisoformat(x) for x in prep.dates),
                  keep_paths=True)
        mine, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, start, list(SEEDS), horizon,
                                    levers=prep.job.levers, min_rpc=SRP_.VENDORED_D318, **kw)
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


def _clone(pb, cls=None, **size_over):
    cls = cls or type(pb)
    kw = {f.name: getattr(pb, f.name) for f in dataclasses.fields(pb)}
    if size_over:
        kw["size"] = dataclasses.replace(pb.size, **size_over)
    return cls(**kw)


class _NeverEnd(PBW.Playbook):
    def at_session(self, kind, room):
        return PBW.TRADE


class _EndAtTradeStop(PBW.Playbook):
    """The red team's B-1 mutant: an evaluation ends when its room buys no micro at this trade's stop."""

    def on_offer(self, kind, sb, room, st):
        if kind in self.size.room_capped and int(math.floor(max(room, 0.0) / (st * self.size.tick_value) + 1e-9)) < 1:
            return PBW.END
        return super().on_offer(kind, sb, room, st)


class _StateBlind(PBW.Playbook):
    def at_trade(self, kind, sb, room, st):
        return self.size.contracts(kind, 0.0, 1e12, st)

    def on_offer(self, kind, sb, room, st):
        return PBW.TAKE if self.size.contracts(kind, 0.0, 1e12, st)[0] >= 1 else PBW.PASS


class _RoomBlind(PBW.Playbook):
    def at_trade(self, kind, sb, room, st):
        return self.size.contracts(kind, sb, 1e12, st)


class _TierBlind(PBW.Playbook):
    def at_trade(self, kind, sb, room, st):
        return self.size.contracts(kind, 1e12, room, st)


def _writers(pb):
    return {"state_blind": _clone(pb, _StateBlind), "room_blind": _clone(pb, _RoomBlind),
            "tier_blind": _clone(pb, _TierBlind), "ceiling_blind": _clone(pb, combine_micros=10 ** 6),
            "never_end": _clone(pb, _NeverEnd), "end_at_trade_stop": _clone(pb, _EndAtTradeStop),
            "never_stand_aside": _clone(pb, stand_aside={})}


def _checked(prep, pb_fn=None, args=None):
    """One run of the toy job under the engine spy: the playbook (or `pb_fn`'s) against every decision."""
    w = world()
    rec, undo = spy_engine()
    try:
        start, horizon = window(prep)
        rec_run, _ = SR.route_simulate(prep.table, prep.blocks, args or prep.args, prep.facts, start, list(SEEDS),
                                       horizon, dates=list(prep.dates), levers=prep.job.levers, seed=coin_seed(),
                                       part=SVS.PARTS["SV-T"], history=0, block_sessions=len(prep.dates),
                                       calendar=frozenset(date.fromisoformat(x) for x in prep.dates), keep_paths=True,
                                       min_rpc=float(prep.job.min_rpc))
    finally:
        undo()
    trail = SR.trailing(w["hist"], day_kinds=w["kinds"], cal=w["cal"])
    return rec, RN.taken_log(rec_run.paths), start, trail


def playbook() -> dict:
    """E-321 ruling 2: the playbook's stop equals the route's per component and day; its routing, end and size equal
    the engine's on every offered trade, every session's end check and every sizing call, and its contracts the booked
    ledger's, each of the three account states present; each mutant writer fails -- the state-, room-, tier- and
    ceiling-blind ones and the never-end and end-at-this-trade's-stop ones on the registered job, the never-stand-aside
    one on a variant job whose stand-aside binds (on the registered sizing it cannot: its cost floor is S1's stop
    floor). Ruling 3: every lever's value, the components' parameters and T6 on the page, a page dropping one caught."""
    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    job = dataclasses.replace(prep.job, args=prep.args)
    pb = PBW.write(job)
    rec, taken, start, trail = _checked(prep)
    problems = list(PBW.stop_problems(pb, prep.job.route, trail))
    res = PBW.log_problems(pb, taken, prep.table, prep.dates, start, trail, rec)
    problems += res["problems"][:6]
    for st in PBW.STATES:
        if res["states"][st] < 1:
            problems.append(f"the log holds no booked trade in the state {st}")
    c = res["counts"]
    if not (c["offers_pass"] and c["sessions_end"] and c["unsized"] >= 0 and c["booked"]):
        problems.append(f"the toy does not exercise a pass and an end: {c}")
    killed = {}
    for name, m in _writers(pb).items():
        if name == "never_stand_aside":
            continue
        r = PBW.log_problems(m, taken, prep.table, prep.dates, start, trail, rec)
        killed[name] = bool(r["problems"])
    # the variant job: a stand-aside floor above S1's (60 ticks a micro), so the stand-aside binds
    sz = prep.args["draws"]["sizing"]
    var_sa = tuple((k, s_, 60 * RW.TICK_VALUE) for k, s_, _ in sz.stand_aside)
    vargs = {**prep.args, "draws": {**prep.args["draws"], "sizing": dataclasses.replace(sz, stand_aside=var_sa)}}
    vpb = PBW.write(dataclasses.replace(prep.job, args=vargs))
    vrec, vtaken, vstart, vtrail = _checked(prep, args=vargs)
    vres = PBW.log_problems(vpb, vtaken, prep.table, prep.dates, vstart, vtrail, vrec)
    problems += [f"variant: {x}" for x in vres["problems"][:4]]
    stood = sum(1 for r in vrec["offers"] if not r["ok"])
    vm = PBW.log_problems(_writers(vpb)["never_stand_aside"], vtaken, prep.table, prep.dates, vstart, vtrail, vrec)
    killed["never_stand_aside"] = bool(vm["problems"])
    # the stop's mutant: a playbook rounding down
    bad = dataclasses.replace(pb, components=tuple(dataclasses.replace(c_, stop=_FloorStop(**dataclasses.asdict(c_.stop)))
                                                   for c_ in pb.components))
    killed["stop_rounds_down"] = bool(PBW.stop_problems(bad, prep.job.route, trail))
    for name, k in killed.items():
        if not k:
            problems.append(f"the mutant writer {name} passes")
    # ruling 3: the page
    text = PBW.render(pb)
    problems += PBW.page_problems(pb, job, text)
    if "Skip NY PM alerts while an RL3 ticket" not in text or "One position at a time" not in text:
        problems.append("the page omits the firm-wide chain's execution rules")
    page_killed = {}
    for lever in ("A11", "A7", "A10"):
        dropped = "\n".join(x for x in text.split("\n") if not x.startswith(f"- {lever} = "))
        page_killed[f"drop_{lever}"] = bool(PBW.page_problems(pb, job, dropped))
    dropped = "\n".join(x for x in text.split("\n") if "Parameter cutoff" not in x)
    page_killed["drop_rl3_cutoff"] = bool(PBW.page_problems(pb, job, dropped))
    # E-323 m2-5: the three corrected sentences, each dropped from its page, caught
    js = RN.design_job(toy_design(sp, A10="house_stop"), rsp, base=base(), side_rules=RW.SIDE_RULES,
                       source_params={"rl3": RW.RL3_PARAMS})
    ts = PBW.render(PBW.write(js))
    for name, cut in (("house_stop_activation", "; activate a pass only if net cash stays above zero after its fee, "
                                                "else it waits"),
                      ("a7_ceiling", "keep "), ("sitting_unnamed", "until a rebill withheld under house money (A10)")):
        if cut not in ts:
            problems.append(f"the page lacks {cut!r}")
        page_killed[name] = bool(PBW.page_problems(PBW.write(js), js, ts.replace(cut, "", 1)))
    for name, k in page_killed.items():
        if not k:
            problems.append(f"the mutant page {name} passes")
    # every lever's value moves the page: a design moved on each searched lever renders its new value
    for lever, over in (("A7", {"A7": 6}), ("A11", {"A11": 9}), ("A10", {"A10": "house_zero"}),
                        ("A10", {"A10": "house_stop"}), ("A12", {"A12": 2}),
                        ("A5", {"A5": "consistency"}), ("A3", {"A3": "cap"}), ("A18", {"A18": "lock"}),
                        ("A4", {"A4": "naf"}), ("A6", {"A6": 3}), ("A8", {"A8": "on"})):
        j2 = RN.design_job(toy_design(sp, **over), rsp, base=base(), side_rules=RW.SIDE_RULES,
                           source_params={"rl3": RW.RL3_PARAMS})
        t2 = PBW.render(PBW.write(j2))
        bad2 = PBW.page_problems(PBW.write(j2), j2, t2)
        if bad2 or t2 == text:
            problems.append(f"{lever}: the page does not carry the moved value ({bad2[:2]})")
    return {"ok": not problems, "problems": problems[:14], "checked": res["checked"], "states": res["states"],
            "counts": c, "variant_passed_offers": stood, "variant_counts": vres["counts"], "mutants": killed,
            "page_mutants": page_killed}


@dataclasses.dataclass(frozen=True)
class _FloorStop(PBW.StopRule):
    def stop(self, trail_pts):
        s, why = super().stop(trail_pts)
        if s is None:
            return s, why
        return max(1, int(math.floor(float(self.k) * float(trail_pts) / float(self.tick)))), ""


# ------------------------------------------------------------------------------------------------ the minors


def a3_and_refusals() -> dict:
    """m-2: `prepare` runs the policy it checks, at A3 `one` (at most one trade an account a trading day on the
    ledger) and `cap` (the evaluation's consistency cap on); m-3: a design carrying A9 or A19 off their declared readings
    refused; m-8: `run_unit` refuses every outcome but the race's, and a caller's own threshold."""
    sp, rsp = toy_space()
    problems: list[str] = []
    out: dict = {}
    for a3 in ("one", "cap"):
        prep = prepared(sp, rsp, A3=a3)
        pol = prep.args["path"]["risk_policy"]
        if pol is not prep.job.args["path"]["risk_policy"]:
            problems.append(f"A3 {a3}: the policy run is not the job's")
        leaves = [lf for lf, _ in SR._policy_leaves(pol)]
        if a3 == "one" and any(lf.max_trades != 1 for lf in leaves):
            problems.append("A3 one: a leaf trades more than one a session")
        if (prep.args["draws"]["protocol"].params.get("consistency_cap_exits") is True) != (a3 == "cap"):
            problems.append(f"A3 {a3}: the consistency cap is set wrongly in the protocol that runs")
        run, _ = unit(prep)
        per = {}
        for r in run.taken:
            k = (r["lane"], r["kind"], r["index"], r["day"])
            per[k] = per.get(k, 0) + 1
        out[f"max_trades_an_account_day_{a3}"] = max(per.values())
        if a3 == "one" and max(per.values()) != 1:
            problems.append(f"A3 one: {max(per.values())} trades an account a day on the ledger")
    b = base()
    for lever, v in (("A9", "exp_30"), ("A19", "half")):
        d = {**toy_design(sp), lever: v}
        try:
            RN.job_args(d, b, trades_per_day=1)
            problems.append(f"{lever} = {v} not refused")
        except RN.RunnerRefused:
            pass
    prep = prepared(sp, rsp)
    start, horizon = window(prep)
    for kw in ({"outcome": "as_walked"}, {"outcome": "rebooked"}, {"outcome": "vendored"}, {"min_rpc": 1.0},
               {"min_rpc": "vendored_d318_log_minimum"}):
        try:
            RN.run_unit(prep, start, SEEDS, horizon, seed=coin_seed(), part=SVS.PARTS["SV-T"], history=0, **kw)
            problems.append(f"run_unit admitted {kw}")
        except RN.RunnerRefused:
            pass
    # m2-11: the route's news windows declared, never None
    job = RN.design_job(toy_design(sp), rsp, base=base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS})
    w = world()
    try:
        RN.prepare(job, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=None,
                   fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
        problems.append("prepare admitted news_windows=None")
    except RN.RunnerRefused:
        pass
    # m2-3: P-14's causal threshold from its declaration (the least rung); E-325 (2), Q-234: P-15's, P-16's and the
    # naive coin's from theirs (`arm_stops`, held against their declarations in tests/survey_reading_child.py `stops`),
    # and an arm with no declared rule refused
    from propedge.research import resolved_coin as rc

    got = RN.arm_min_rpc("p14", RW.TICK_VALUE)
    out["p14_min_rpc"] = got
    if got != min(int(x) for x in rc.RUNGS) * RW.TICK_VALUE or got == max(int(x) for x in rc.RUNGS) * RW.TICK_VALUE:
        problems.append(f"P-14's threshold {got} is not its least rung's")
    for arm in ("p15", "p16", "naive_coin"):
        if RN.arm_min_rpc(arm, RW.TICK_VALUE) != min(RN.arm_stops(arm)) * RW.TICK_VALUE:
            problems.append(f"arm {arm}'s threshold is not its declared least stop's")
    try:
        RN.arm_min_rpc("coin", RW.TICK_VALUE)
        problems.append("an arm with no declared stop rule given a threshold")
    except RN.RunnerRefused:
        pass
    return {"ok": not problems, "problems": problems, **out}


def seed_inert() -> dict:
    """m-7: the path's seed (`base_job(seed=)`, the draws' and the path's `seed`) is inert on the replay: two seeds of
    the tests' role's streams give every record field and log equal."""
    import survey_replay_child as RC

    sp, rsp = toy_space()
    runs = []
    for k in (5, 6):
        prep = prepared(sp, rsp, b=RN.base_job(seed=PW.derived(SEEDS_STREAM, k), bankroll=1e6))
        runs.append(unit(prep)[0])
    d = RC._eq(runs[0].records, runs[1].records, "records")
    return {"ok": not d and runs[0].taken == runs[1].taken, "problems": d[:4], "trades": len(runs[0].taken)}


#: this child's stream of the tests' role for the path seeds of `seed_inert`
SEEDS_STREAM = 4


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
    kw = dict(cal=w["cal"], day_kinds=w["kinds"], news_windows=NO_NEWS, fee_for_stop=lambda s: RW.FEE,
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
            "runs-another-policy": (_runner_mutant(
                "prepare", '    args = {**job.args, "draws": {**job.args["draws"], "protocol": proto}}',
                '    args = {**job.args, "draws": {**job.args["draws"], "protocol": proto}, "path": {**job.args["path"], '
                '"risk_policy": policy_for(proto, "all")}}'),
                job.args["path"]["risk_policy"], lambda why, c: why == "ran"),
            "policy-check-dropped": (_runner_mutant("prepare", "    report = SR.check_policy_reads(", "    report = {} or ("),
                                     wrong, lambda why, c: why.startswith("route:") and c["facts"] == 0),
            "flip-admitted": (_runner_mutant("prepare", "    refuse_flip(checked)\n", ""),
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


def ceiling_under_band() -> dict:
    """Q-264: under the design's own band no account ceiling binds: at every risk of S3's (S4's) range on a grid, the
    contracts one risk buys at its state's narrow edge (`lever_space.band_at_risk`, the real arithmetic, not the stand-in)
    are at most the file's `cap_micros` for that state, and the registered sizing's own cap for the state is at least
    that -- so the evaluation's ceiling (`eval_ceiling`) and the funded tiers (`lower_tier`) never bind on a trade the
    route issues. The control: at the caps' floor (the route before Q-264) the top risk buys more than the ceiling."""
    from extended import lever_space as LS

    sp, _ = toy_space()
    tv = RN.micro_tick_value()
    sz = RN.registered_sizing(tv)
    rows = LS.stop_band_rows()["rows"]
    problems, most = [], {}
    for state, lever in LS.STOP_BAND_STATES:
        dim = next(x for x in sp.dims if x.name == lever)
        kind, bal = ("combine", 0.0) if state == "combine" else ("funded", 0.0 if "below" in state else 2000.0)
        cap = sz.cap_micros(kind, bal)                    # the file's family: (kind, balance) as Stage 2 built it
        if cap is None:
            return {"ok": False, "problems": ["the registered sizing has no cap (fixed risk)"]}
        reg = int(cap)
        top = 0
        for j in range(65):
            risk = float(dim.lo) + (float(dim.hi) - float(dim.lo)) * j / 64
            lo, hi = LS.band_at_risk(rows[state], risk)
            if lo > hi:
                continue
            n = int(math.floor(risk / (lo * tv)))
            top = max(top, n)
            if n > int(rows[state]["cap_micros"]):
                problems.append(f"{state} at {risk:g}: {n} micros at the narrow edge, above the file's cap")
        if int(rows[state]["cap_micros"]) > reg:
            problems.append(f"{state}: the file's cap {rows[state]['cap_micros']} is above the registered {reg}")
        most[state] = {"most": top, "file_cap": int(rows[state]["cap_micros"]), "registered_cap": reg}
    s3 = next(x for x in sp.dims if x.name == "S3")
    before = int(math.floor(float(s3.hi) / (int(LS.stop_caps()["floor_ticks"]) * tv)))
    if not before > most["combine"]["registered_cap"]:
        problems.append(f"the control: the caps' floor buys {before} micros, not above the ceiling")
    return {"ok": not problems, "problems": problems[:8], "states": most, "before": before}


# ------------------------------------------------------------------------------------------------ Q-264 round 8


def _unit_at(prep, start: int, horizon: int):
    return RN.run_unit(prep, start, SEEDS, horizon, arm=RN.POINT, seed=coin_seed(), part=SVS.PARTS["SV-T"],
                       history=0, calendar=frozenset(date.fromisoformat(x) for x in prep.dates))


#: Q-264 round 8 (the red team's m-3): the tail variant's sessions without a trade at the block's end -- each held
#: under a whole-day news window, so every offer is refused there (`triggers.admit`) and the design's last trade falls
#: before them
TAIL_SESSIONS = 5


def prepared_tail(sp, rsp):
    """The toy design on the toy world with its last `TAIL_SESSIONS` sessions under a whole-day news window (the red
    team's m-3: the toy design trades on the block's last session, so it has no empty tail): a start after its last
    trade, its window run to the block's end, holds no trade -- the pilot's case exactly."""
    w = world()
    n = len(w["hist"])
    whole = (T.Window(0, T.DAY_SLOTS - 1, "news", "q264r8_toy_tail"),)
    job = RN.design_job(toy_design(sp), rsp, base=base(), side_rules=RW.SIDE_RULES,
                        source_params={"rl3": RW.RL3_PARAMS})
    return RN.prepare(job, w["hist"], cal=w["cal"], day_kinds=w["kinds"],
                      news_windows=lambda i: whole if i >= n - TAIL_SESSIONS else (),
                      fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)


def _windows(prep, tail=None) -> dict[str, tuple]:
    """The units the section runs, each (prep, start, horizon): every session before the design's first trade (the S1
    warm-up: a window with no trade), the sessions after the tail variant's last trade (`prepared_tail`: a start's
    window run to the block's end, `survey_reading.starts_of`, holding no trade -- the pilot's case exactly), and a
    traded window."""
    days = sorted({i for i, _ in prep.facts})
    out = {"empty_lead": (prep, 0, days[0])}
    for p in (prep, tail):
        if p is None:
            continue
        last, n = max(i for i, _ in p.facts), len(p.dates)
        if last < n - 1 and "empty_tail" not in out:
            out["empty_tail"] = (p, last + 1, n - 1 - last)
    out["traded"] = (prep, *window(prep))
    return out


def _router_spy(seen: list):
    """`levers_path.simulate_lockstep_path` (the survey's replay's path) wrapped: the vendored router it is handed (its
    `day_hook`'s owner) recorded with its timing flags, and its counts after the path."""
    from extended import levers_path as LP

    orig = LP.simulate_lockstep_path

    def spy(*a, **k):
        rt = getattr(k.get("day_hook"), "__self__", None)
        p = orig(*a, **k)
        seen.append(None if rt is None else {
            "timed": rt.times is not None, "held": rt.exits_by_rr is not None, "gap": rt.one_at_a_time,
            "days": len(rt.n_trades), "trades": int(sum(rt.n_trades)), "routed": int(rt.routed),
            "skipped": int(rt.skipped), "busy": int(rt.skipped_busy), "passed_over": int(rt.passed_over)})
        return p

    return orig, spy


def times_against_walk(prep, blocks=None) -> tuple[list[str], dict]:
    """Every trade day's block times against the route's own walk, re-run here order by order and apart from the
    table: each trade's offer read from `survey_route.decisions` (its alert, its live slot, its side, its working
    stretches), its order filled and walked alone by the walker (`walker.trade`, the stretch's `triggers.rules_for`,
    the trade's stop and its own w); the block's entry the fill bar, which opens at or after the alert plus the
    declared L (and at or after the order's live slot), and its exit -- `exit_t` and `exit_by_rr` at the own w -- the
    walk's exit bar (where a window's flatten shortens the walk, `rules_for` other than the journey's, a flattened
    position's exit the window's flatten bar, `triggers.flatten_bar`, as `design_trades._walk` books it; counted)."""
    from extended import walker as W

    blocks = prep.blocks if blocks is None else blocks
    w = world()
    hist, rt = w["hist"], prep.job.route
    trail = SR.trailing(hist, day_kinds=w["kinds"], cal=w["cal"])
    t, a = prep.table.trades, prep.table.aux
    problems: list[str] = []
    n = {"trades": 0, "entries": 0, "exits": 0, "shortened": 0}
    slots = {sl.name: sl for sl in rt.slots}
    dates = t["date"].astype(str).to_numpy()
    for di in sorted({i for i, _ in prep.facts}):
        b = blocks[di]
        rows = np.flatnonzero(dates == prep.dates[di])
        if b.entry_t is None or b.exit_t is None or b.exit_by_rr is None:
            problems.append(f"day {di}: a trade day without its times")
            continue
        recs = SR.decisions(rt, hist, di, cal=w["cal"], day_kinds=w["kinds"], news_windows=NO_NEWS, trail=trail)
        o, h, l, c = hist.day(di)
        wins = rt.windows_on(date.fromisoformat(prep.dates[di]))
        for j, p in enumerate(rows):
            n["trades"] += 1
            comp, R, S = str(a["component"].iloc[p]), float(a["rr"].iloc[p]), int(t["S"].iloc[p])
            sl = slots[comp]
            lat = 0 if sl.latency is None else int(sl.latency)
            ent, ex = float(b.entry_t[j]), float(b.exit_t[j])
            exr = float(np.asarray(b.exit_by_rr.get(R, [np.nan] * len(b)))[j])
            dec = int(t["decision_slot_minutes"].iloc[p])
            offers = [r for r in recs if r["slot"] == comp and r["kind"] == "offer" and r["decision"] == dec
                      and not r["refused"] and not r["void"]]
            if not offers:
                problems.append(f"day {di} trade {j}: no admitted offer of {comp} at decision {dec}")
                continue
            ctx = SR._context(sl.trigger(*wins[comp]), w["cal"], hist, di, NO_NEWS)
            cands = []
            for r in offers:
                off = T.Offer(sl.source, 0, r["decision"], r["sub"], r["alert"], r["live"], r["entry"],
                              float("nan") if r["level"] is None else float(r["level"]), r["role"], r["expires"],
                              r["group"], tag=r["tag"])
                kind, price = T.order_for(off, int(r["side"]))
                for lv, last in r["segments"]:
                    er = T.rules_for(int(lv), ctx, T.JOURNEY)
                    tr = W.trade(W.Order(kind, int(r["side"]), int(lv), price, None if last is None else int(last) + 1),
                                 o, h, l, c, S, (R,), rules=er)
                    if tr.fill.status == "filled":
                        x = int(tr.rule.exit[0])
                        short = er != T.JOURNEY
                        if (short and int(tr.rule.kind[0]) == W.FLATTEN and int(er.walk_end) < int(T.JOURNEY.walk_end)
                                and W.walk_end(o, er) == int(er.walk_end)):
                            fbw = T.flatten_bar(o, er, T.JOURNEY)          # the window's flatten booking
                            x = x if fbw is None else int(fbw)
                        cands.append((int(tr.fill.bar), x, short, r))
                        break
                    if tr.fill.status == "void":
                        break
            hit = [x for x in cands if float(x[0]) == ent]
            if not hit:
                problems.append(f"day {di} trade {j}: entry {ent} is no re-walked fill of its offers "
                                f"({[x[0] for x in cands]})")
                continue
            fb, wx, short, r = hit[0]
            if not (ent - 1 >= int(r["alert"]) + lat and ent - 1 >= int(r["live"])):
                problems.append(f"day {di} trade {j}: entry bar {ent} opens before alert {r['alert']} + L {lat} "
                                f"or live {r['live']}")
            n["entries"] += 1
            if not (ex == exr and ex >= ent):
                problems.append(f"day {di} trade {j}: exit_t {ex}, exit at its own w {exr}, entry {ent}")
            n["shortened"] += int(short)
            if exr != float(wx):
                problems.append(f"day {di} trade {j}: exit {exr} is not the walk's exit {wx} at w {R:g}")
            n["exits"] += 1
    return problems, n


def empty_window() -> dict:
    """Q-264 round 8 (the pilot's failure, E-358): the base job's own draws (rotation, `one_at_a_time`,
    `hold_to_own_exit`) through `run_unit` -> `route_simulate` -> the survey's replay -> the vendored `SharedDayDraws`,
    on two windows with no trade -- the leading sessions, and the tail after the last trade of the `prepared_tail`
    variant, run to the block's end (the red team's m-3) -- (it refused there: the vendored D-159 availability reads a
    log with no trade day as untimed) and on a traded window (the holding and the strict rule on, the router timed); the empty window's run
    equals the reference in which the vendored availability reads an empty log as timed (its own "an empty day needs
    none") with the holding on -- every record field, log and taken trade; the traded window's block times against
    the walk (`times_against_walk`); and the mutants: the exemption removed, the exemption widened to a traded
    window, the times dropped, the times defaulted."""
    import propedge.campaign.shared_days as SD

    from extended import levers_path as LP
    from extended import survey_replay as SRP

    import survey_replay_child as RCH

    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    problems: list[str] = []
    want = RN.BaseJob.__dataclass_fields__["draws"].default_factory()
    got = {k: prep.args["draws"].get(k) for k in want}
    if got != want or want.get("mode") != "rotation" or not want.get("hold_to_own_exit") or want.get(
            "one_at_a_time") is None:
        problems.append(f"the draws are not the base job's rotation with the holding and the strict rule: {got}")
    wins = _windows(prep, prepared_tail(sp, rsp))
    out: dict = {"windows": {}, "mutants": {}}
    if "empty_tail" not in wins:
        problems.append("no empty tail window (the red team's m-3)")
    seen: list = []
    orig, spy = _router_spy(seen)
    runs = {}
    LP.simulate_lockstep_path = spy
    try:
        for name, (pw, s, h) in wins.items():
            trades = int(sum(len(b) for b in pw.blocks[s:s + h]))
            seen.clear()
            try:
                run = _unit_at(pw, s, h)
            except Exception as e:                                       # noqa: BLE001 -- the failure, on record
                problems.append(f"{name} ({s}, {h}, {trades} trades): {type(e).__name__}: {e}"[:400])
                continue
            runs[name] = run
            lanes = run.accounting["lanes"]
            out["windows"][name] = {"start": s, "horizon": h, "trades": trades, "routers": list(seen),
                                    "taken": len(run.taken),
                                    "handed": int(sum(x.get("handed_to_race", 0) for x in lanes))}
            if len(seen) != len(SEEDS) or any(x is None for x in seen):
                problems.append(f"{name}: {len(seen)} routers seen for {len(SEEDS)} lanes")
                continue
            if trades:
                if not all(x["timed"] and x["held"] and x["gap"] == float(want["one_at_a_time"]) for x in seen):
                    problems.append(f"{name}: a traded window's router is not timed, held and strict: {seen[0]}")
                if not run.taken:
                    problems.append(f"{name}: a traded window took no trade")
            else:
                if any(x["trades"] or x["routed"] or x["skipped"] or x["busy"] or x["passed_over"] for x in seen):
                    problems.append(f"{name}: an empty window's router saw a trade: {seen[0]}")
                if run.taken or out["windows"][name]["handed"]:
                    problems.append(f"{name}: an empty window took a trade")
    finally:
        LP.simulate_lockstep_path = orig
    # the reference: the vendored availability reading an empty log as timed, the holding and the strict rule on
    avail, wd = SD.flat_routing_available, getattr(SRP, "window_draws", None)
    ref_eq = {}
    SD.flat_routing_available = lambda blocks: (not any(len(b) for b in blocks)) or avail(blocks)
    if wd is not None:
        SRP.window_draws = lambda window, draws: (dict(draws), False)
    try:
        for name in [k for k in wins if k.startswith("empty") and k in runs]:
            ref = _unit_at(*wins[name])
            d = RCH._eq(runs[name].records, ref.records, "records")
            if runs[name].taken != ref.taken:
                d.append("the taken-trade logs differ")
            ref_eq[name] = not d
            problems += [f"{name} against the reference: {x}" for x in d[:4]]
    finally:
        SD.flat_routing_available = avail
        if wd is not None:
            SRP.window_draws = wd
    out["reference_equal"] = ref_eq
    if not ref_eq:
        problems.append("no empty window was compared to the reference")
    # the traded window's times against the walk
    bad, n = times_against_walk(prep)
    problems += bad[:6]
    out["times"] = n
    if not (n["trades"] and n["entries"] == n["trades"] == n["exits"]):
        problems.append(f"the times check read too little: {n}")
    check = getattr(RN, "check_block_times", None)
    if check is None:
        problems.append("survey_runner.check_block_times is missing")
    elif check(prep.table, prep.blocks, prep.dates):
        problems.append(f"check_block_times refuses the route's own blocks: {check(prep.table, prep.blocks, prep.dates)[:3]}")
    # the mutants
    _, s, h = wins["traded"]
    first = min(i for i, _ in prep.facts)

    def mutated(fn):
        return [fn(b) if len(b) else b for b in prep.blocks]

    dropped = mutated(lambda b: dataclasses.replace(b, entry_t=None, exit_t=None))
    zero = mutated(lambda b: dataclasses.replace(b, entry_t=np.zeros(len(b)), exit_t=np.zeros(len(b)),
                                                exit_by_rr={k: np.zeros(len(b)) for k in b.exit_by_rr}))
    for name, blocks in (("times_dropped", dropped), ("times_defaulted", zero)):
        by_walk = bool(times_against_walk(prep, blocks)[0])
        by_guard = check is not None and bool(check(prep.table, blocks, prep.dates))
        try:
            _unit_at(dataclasses.replace(prep, blocks=blocks), s, h)
            by_engine = False
        except Exception:                                                # noqa: BLE001 -- refused: killed
            by_engine = True
        out["mutants"][name] = {"by_walk": by_walk, "by_guard": by_guard, "by_engine": by_engine}
        if not (by_walk and by_guard):
            problems.append(f"mutant {name} survives: {out['mutants'][name]}")
    if wd is not None:
        removed = {}
        SRP.window_draws = lambda window, draws: (dict(draws), False)          # the exemption removed
        try:
            for name in [k for k in wins if k.startswith("empty")]:
                try:
                    _unit_at(*wins[name])
                    removed[name] = False
                except ValueError as x:
                    removed[name] = "D-351" in str(x)
        finally:
            SRP.window_draws = wd
        out["mutants"]["exemption_removed_by_window"] = removed
        out["mutants"]["exemption_removed"] = bool(removed) and all(removed.values())

        def widened(window, draws):                                              # the exemption on every window
            return {**draws, "hold_to_own_exit": False, "one_at_a_time": None}, True

        seen.clear()
        SRP.window_draws, LP.simulate_lockstep_path = widened, spy
        try:
            try:
                _unit_at(prep, s, h)
                killed = any(not (x["timed"] and x["held"] and x["gap"] is not None) for x in seen if x)
            except Exception:                                            # noqa: BLE001 -- refused: killed
                killed = True
        finally:
            SRP.window_draws, LP.simulate_lockstep_path = wd, orig
        out["mutants"]["exemption_widened"] = killed
        for k in ("exemption_removed", "exemption_widened"):
            if not out["mutants"][k]:
                problems.append(f"mutant {k} survives")
    else:
        problems.append("survey_replay.window_draws is missing")
    out["first_trade_day"] = first
    return {"ok": not problems, "problems": problems[:12], **out}


#: the vendored router's counters `survey_replay.check_vacuous` reads, each planted non-zero alone (the red team's m-1)
VACUOUS_COUNTERS = ("routed", "skipped", "skipped_busy", "passed_over", "skipped_opposite")
#: `survey_replay.replay`'s call of the belt and `survey_runner.prepare`'s call of the times guard, as written (the
#: mutants delete each)
VACUOUS_CALL = "    if lifted:\n        check_vacuous(sd, log)\n"
GUARD_CALL = ("    bad = check_block_times(table, blocks, dates)\n    if bad:\n        raise RunnerRefused(f\"REFUSED "
              "(Q-264 round 8): the blocks do not carry the walk's times: {bad[:3]}\")\n")


def _srp_mutant(fn: str, old: str, new: str):
    from extended import survey_replay as SRP

    src = textwrap.dedent(inspect.getsource(getattr(SRP, fn)))
    assert src.count(old) == 1, (fn, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SRP.__file__, "exec"),
         dict(SRP.__dict__), ns)
    return ns[fn]


def vacuous_and_prepare() -> dict:
    """The red team's m-1 and m-2 (Q-264 round 8).

    m-1: `survey_replay.check_vacuous` called directly refuses a router holding a trade, each counter of
    `VACUOUS_COUNTERS` non-zero alone, no router, and a non-empty race log, and passes an idle router with an empty
    log; a gutted `check_vacuous` is killed by those cases. End to end, a lift widened to the traded window (reported
    lifted) is refused by `check_vacuous` after the path; the replay with its call deleted (`VACUOUS_CALL`) is killed,
    the widened lift then running unrefused.

    m-2: `survey_runner.prepare` itself refuses (`RunnerRefused`, naming Q-264 round 8) when the blocks' times are
    zeroed or dropped on the trade days (`_gate_blocks` wrapped); the prepare with its guard call deleted (`GUARD_CALL`)
    is killed, building the defective blocks unrefused."""
    import types

    from extended import survey_replay as SRP

    problems: list[str] = []
    out: dict = {"mutants": {}}
    idle = {"n_trades": [0, 0, 0], **{k: 0 for k in VACUOUS_COUNTERS}}

    def sd_of(**over):
        return types.SimpleNamespace(router=types.SimpleNamespace(**{**idle, **over}))

    cases = {"held_trade": (sd_of(n_trades=[0, 1, 0]), []), "no_router": (types.SimpleNamespace(router=None), []),
             "race_log": (sd_of(), [{"law": "target", "i": 0, "j": 0}]),
             **{k: (sd_of(**{k: 1}), []) for k in VACUOUS_COUNTERS}}

    def refusals(fn) -> dict[str, bool]:
        got = {}
        for name, (sd, log) in cases.items():
            try:
                fn(sd, log)
                got[name] = False
            except SRP.ReplayRefused:
                got[name] = True
        return got

    try:
        SRP.check_vacuous(sd_of(), [])
        out["idle_passes"] = True
    except SRP.ReplayRefused as e:
        out["idle_passes"] = False
        problems.append(f"check_vacuous refuses an idle router: {e}")
    out["refused"] = refusals(SRP.check_vacuous)
    if not all(out["refused"].values()):
        problems.append(f"check_vacuous passes {[k for k, v in out['refused'].items() if not v]}")
    out["mutants"]["check_gutted"] = not all(refusals(lambda sd, log: None).values())

    sp, rsp = toy_space()
    prep = prepared(sp, rsp)
    s, h = window(prep)
    wd, rp = SRP.window_draws, SRP.replay

    def widened(window_, draws):                         # the lift on every window, reported as lifted
        return {**draws, **SRP.TIMED_SWITCHES}, True

    def widened_run() -> str:
        try:
            _unit_at(prep, s, h)
            return ""
        except SRP.ReplayRefused as e:
            return str(e)

    SRP.window_draws = widened
    try:
        msg = widened_run()
        out["widened_refused_by_belt"] = "Q-264 round 8" in msg and "held, routed or logged" in msg
        if not out["widened_refused_by_belt"]:
            problems.append(f"a lift widened to a traded window is not refused by check_vacuous: {msg!r}")
        SRP.replay = _srp_mutant("replay", VACUOUS_CALL, "")
        try:
            out["mutants"]["call_deleted"] = widened_run() == ""
        finally:
            SRP.replay = rp
    finally:
        SRP.window_draws = wd
    for k in ("check_gutted", "call_deleted"):
        if not out["mutants"][k]:
            problems.append(f"mutant {k} survives")

    # m-2: prepare itself refuses blocks whose times are not the walk's
    gate = RN._gate_blocks

    def planted(how):
        def g(table, dates, tick_value):
            bl = gate(table, dates, tick_value)
            if how == "dropped":
                return [dataclasses.replace(b, entry_t=None, exit_t=None) if len(b) else b for b in bl]
            return [dataclasses.replace(b, entry_t=np.zeros(len(b)), exit_t=np.zeros(len(b)),
                                        exit_by_rr={k: np.zeros(len(b)) for k in b.exit_by_rr}) if len(b) else b
                    for b in bl]
        return g

    out["prepare_refuses"], unguarded = {}, {}
    orig_prepare = RN.prepare
    for how in ("zeroed", "dropped"):
        RN._gate_blocks = planted(how)
        try:
            try:
                prepared(sp, rsp)
                out["prepare_refuses"][how] = False
            except RN.RunnerRefused as e:
                out["prepare_refuses"][how] = "Q-264 round 8" in str(e)
            RN.prepare = _runner_mutant("prepare", GUARD_CALL, "")
            try:
                prepared(sp, rsp)
                unguarded[how] = True                    # built unrefused: the test's assertion fails -- killed
            except RN.RunnerRefused:
                unguarded[how] = False
            finally:
                RN.prepare = orig_prepare
        finally:
            RN._gate_blocks = gate
    out["mutants"]["guard_call_deleted"] = unguarded
    if not all(out["prepare_refuses"].values()):
        problems.append(f"prepare does not refuse the planted times: {out['prepare_refuses']}")
    if not all(unguarded.values()):
        problems.append(f"mutant guard_call_deleted survives: {unguarded}")
    return {"ok": not problems, "problems": problems[:8], **out}


def window_check() -> dict:
    """Q-264 round 8: the pilot's preflight's synthetic check (`survey_runner.window_check`) holds on the base job, and
    refuses -- naming D-351 -- with the empty-window exemption removed (the pilot's failure, in seconds); the pilot's
    preflight (`scripts/f13_pilot.py`, S1 stood in) carries no refusal of it, and refuses by it under the same mutant."""
    import importlib.util

    from extended import survey_replay as SRP

    import tempfile

    import extended

    spec = importlib.util.spec_from_file_location("f13_pilot_window_check", ROOT / "scripts" / "f13_pilot.py")
    PI = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = PI
    spec.loader.exec_module(PI)
    # Q-275 (the Q-273 re-read's n-1): the pre-flight's results folder an empty one of this child's own, so a pilot
    # result committed in place (its refusal of an existing result comes first) never stands in for this check's state
    extended.RESULTS_DIR = Path(tempfile.mkdtemp(prefix="s2x_window_check_results_"))
    problems: list[str] = []
    out: dict = {}
    b = base()
    got = RN.window_check(b)
    if got:
        problems.append(f"the check refuses the base job: {got}")
    wd = SRP.window_draws
    SRP.window_draws = lambda window, draws: (dict(draws), False)                # the exemption removed
    try:
        bad = RN.window_check(b)
        with RW.s1_loaded():
            pf_bad = PI.preflight()
    finally:
        SRP.window_draws = wd
    out["mutant_killed"] = bool(bad) and "D-351" in " ".join(bad)
    if not out["mutant_killed"]:
        problems.append(f"the check passes with the exemption removed: {bad}")
    mine = [x for x in pf_bad["why"] if "Q-264 round 8" in x]
    out["preflight_mutant_killed"] = bool(mine) and not pf_bad["holds"] and "D-351" in mine[0]
    if not out["preflight_mutant_killed"]:
        problems.append(f"the preflight passes the mutant: {pf_bad['why'][:2]}")
    with RW.s1_loaded():
        pf = PI.preflight()
    out["preflight_why"] = [x[:160] for x in pf["why"]]
    if any("Q-264 round 8" in x for x in pf["why"]):
        problems.append(f"the preflight refuses the base job's draws: {pf['why']}")
    keep = SRP.window_draws
    SRP.window_draws = lambda window, draws: ({**draws, **SRP.TIMED_SWITCHES}, True)   # lifted on every window
    try:
        out["widened_killed"] = bool(RN.window_check(b))
    finally:
        SRP.window_draws = keep
    if not out["widened_killed"]:
        problems.append("the check passes with the exemption widened to the traded window")
    return {"ok": not problems, "problems": problems[:6], **out}


SECTIONS = {"mapping": mapping, "out-of-room": out_of_room, "crossed-identity": crossed_identity, "arms": arms,
            "playbook": playbook, "calls": calls, "threshold": threshold, "a3-refusals": a3_and_refusals,
            "seed-inert": seed_inert, "ceiling-under-band": ceiling_under_band, "empty-window": empty_window,
            "window-check": window_check, "vacuous-and-prepare": vacuous_and_prepare}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: survey_runner_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

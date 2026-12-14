"""The child process of `tests/test_q282_dll.py` (Q-282): Topstep's DLL election on the survey's path, and Q-203c's
carried minors, on synthetic bars only (`tests/survey_parts_world.py`, through `tests/survey_runner_child.py`'s toy
job), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/q282_child.py off        # the election off (no key, A14 `none`, the keyword): master's digests
    python tests/q282_child.py accounts   # the engine's limit on elected accounts, scripted draws: a day at the limit
                                          # stops, the account trades the next session; the doubled cap at a request
    python tests/q282_child.py elected    # the toy under the election: rooms, barriers, the day's stop, caps, conduct
    python tests/q282_child.py a17        # A17 under the election: the rule on the account's state, the binding cut
    python tests/q282_child.py compose    # per-phase w, A12 (Back2Funded) and the election together
    python tests/q282_child.py mutants    # a mutant per rule, each killed
    python tests/q282_child.py minors     # m-1, m-3, m-5 (an unbooked funded opening end to end), m-6
    python tests/q282_child.py refusals   # the fast evaluator and the playbook refuse the election

Every oracle here is stated apart from the module: the room from the ledger's balances and P&L, the barrier from the
trade's facts and that room, the cap from the engine's rules, A17's size from the rule's text (q203b's `want_risk`,
its funded goal the elected cap over the request share).
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import q203c_child as QC  # noqa: E402   (the master digests, the per-phase oracle)
import survey_route_world as RW  # noqa: E402
import survey_runner_child as RC  # noqa: E402   (its toy job, its band at the caps)
from extended import dll_election as DE  # noqa: E402
from extended import lever_space as LS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import three_way_baseline as TB  # noqa: E402

EPS = 1e-9
PHASES = QC.PHASES


def _refused(fn, exc, text: str) -> bool:
    try:
        fn()
    except exc as e:
        return text in str(e)
    return False


def design(sp, *, dll=DE.ELECTED, phase_w=None, **over) -> dict:
    """The toy design with the job keys set on the design dict (the toy space holds neither)."""
    d = RC.toy_design(sp, **over)
    if dll is not None:
        d[SP.DLL_KEY] = dll
    if phase_w is not None:
        d[SP.PHASE_W_KEY] = phase_w
    return d


def job(sp, rsp, b, *, a17=None, **kw):
    d = design(sp, **kw)
    j = RN.design_job(d, rsp, base=b, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    if a17 is not None:                                  # A17 is held by the space: set on the firm levers (q203b's)
        lv = {**j.route.firm_levers, "S2": d["S2"], "A17": a17}
        args, levers, prov = RN.job_args(lv, b, trades_per_day=1, phase_w=j.route.phase_w, dll=d.get(SP.DLL_KEY))
        j = dataclasses.replace(j, args=args, levers=levers, provenance=prov)
    return j


def prep_of(j):
    w = RC.world()
    return RN.prepare(j, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                      fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)


def prepared(sp, rsp, b, **kw):
    return prep_of(job(sp, rsp, b, **kw))


def rows_of(run) -> list[dict]:
    return [dict(r, lane=lane) for lane, p in enumerate(run.records.paths) for r in (getattr(p, "trades", None) or [])]


# ------------------------------------------------------------------------------------------------ the oracles


def room_oracle(rows: list[dict], dll: float | None) -> tuple[list[str], dict, dict]:
    """The room each booked trade's draw saw -- min(the cushion, the limit less the day's realised loss so far), the
    cushion alone without a limit -- from the ledger's own balances and P&L; no booked loss past it; no trade after the
    day reached the limit; `dll_day_binds` where the day's room is the nearer. Returns (problems, each trade's binding
    room by (lane, historical day, index), counts)."""
    bad, day, hit, binding = [], {}, {}, {}
    n = {"day_binds": 0, "limit_days": 0}
    for r in rows:
        k = (r["lane"], r["kind"], int(r["index"]), int(r["day"]))
        dp = day.get(k, 0.0)
        if k in hit:
            bad.append(f"{k}: a trade after the day reached the limit")
        cushion = float(r["balance_before"]) - float(r["floor"])
        want = cushion if dll is None else min(cushion, dll + dp)
        if float(r["room"]) != want:
            bad.append(f"{k} slot {r['slot']}: the draw saw the room {r['room']!r}, the oracle's {want!r}")
        if float(r["pnl"]) < -want - EPS:
            bad.append(f"{k}: booked {r['pnl']!r} past the binding room {want!r}")
        binds = dll is not None and cushion > dll + dp + EPS
        if dll is not None and bool(r.get("dll_day_binds")) != binds:
            bad.append(f"{k}: dll_day_binds {r.get('dll_day_binds')!r}, the oracle's {binds}")
        n["day_binds"] += int(binds)
        binding[(r["lane"], int(r["historical_day"]), int(r["trade_index"]))] = (want, cushion, r)
        dp += float(r["pnl"])
        day[k] = dp
        if dll is not None and dp <= -dll + EPS and k not in hit:
            hit[k] = True
            n["limit_days"] += 1
    return bad, binding, {**n, "hit": hit}


def limit_days_oracle(run, rows: list[dict], hit: dict, limit: float) -> tuple[list[str], int, int]:
    """A day at the limit is not a failure: no account is recorded failed (or closed) on a day it stopped at the limit
    above its floor; returns the problems and how many such days the account traded after. An evaluation the
    registered out-of-room end (D-318, D-335) closed that evening is the floor's end, not the limit's: it is allowed
    only where its cushion at the close is under the limit (the next session's room the cushion's, not the day's)
    and counted apart."""
    bad, cont, oor = [], 0, 0
    last = {}
    for r in rows:
        last[(r["lane"], r["kind"], int(r["index"]), int(r["day"]))] = r
    later = {}
    for r in rows:
        later.setdefault((r["lane"], r["kind"], int(r["index"])), set()).add(int(r["day"]))
    recs = {}
    for lane, p in enumerate(run.records.paths):
        for c in p.combines:
            recs[(lane, "combine", int(c.index))] = c
        for f in p.funded:
            recs[(lane, "funded", int(f.index))] = f
    for k in hit:
        r = last[k]
        if float(r["balance_after"]) <= float(r["floor"]) + EPS:
            continue                                     # the floor's breach, not the limit's
        acct = k[:3]
        rec = recs.get(acct)
        if acct[1] == "combine" and rec is not None and rec.failed and int(rec.fail_day) == int(r["rel_day"]) \
                and rec.out_of_room and float(rec.balance) - float(rec.floor) < limit - EPS:
            oor += 1
        elif acct[1] == "combine" and rec is not None and rec.failed and int(rec.fail_day) == int(r["rel_day"]):
            bad.append(f"{acct}: failed on the day it stopped at the limit above its floor")
        if acct[1] == "funded" and rec is not None and rec.closed and rec.ended_on == int(r["day"]):
            bad.append(f"{acct}: closed on the day it stopped at the limit above its floor")
        cont += int(any(d > k[3] for d in later.get(acct, ())))
    return bad, cont, oor


def cap_oracle(run, rules, cap: float, base_cap: float) -> tuple[list[str], int]:
    """Every payout request (net + fee over the split) at most the path's cap; how many above the unelected cap
    `base_cap` (the base rules', never the path's own, which the election doubled)."""
    bad, above = [], 0
    for lane, p in enumerate(run.records.paths):
        for f in p.funded:
            for net in f.payout_cash:
                req = (float(net) + float(rules.payout_fee)) / float(rules.profit_split)
                if req > cap + 1e-6:
                    bad.append(f"lane {lane} funded {f.index}: a request of {req!r} above the cap {cap!r}")
                above += int(req > float(base_cap) + 1e-6)
    return bad, above


def barrier_oracle(run, prep, start: int, binding: dict) -> tuple[list[str], dict]:
    """The race's loss barrier from the trade's facts and the ledger's binding room: L = min(stop d, c - e - x_stop),
    fractional (never rounded, E-237); a race loss books exactly -(e + L + x_stop) -- never past c -- and a win
    -e + G d - x_target (each exit its own cost: the toy's target, stop and flatten costs differ); a fill failure where
    the floor binds. Returns the problems and counts."""
    bad = []
    n = {"race_checked": 0, "race_day_binding": 0, "fractional_L": 0, "unequal_costs": 0}
    for lane, lg in enumerate(run.records.logs):
        for rec in lg:
            if rec["law"] not in ("race", "walk", "fill_fail"):
                continue
            key = (lane, int(rec["i"]) - int(start), int(rec["j"]))
            if key not in binding:
                bad.append(f"{key}: a booked race record with no ledger row")
                continue
            c, cushion, r = binding[key]
            f = prep.facts[(int(rec["i"]), int(rec["j"]))]
            d = float(r["realised_risk"]) / float(f.stop_ticks)
            if abs(float(rec["d"]) - d) > 1e-12 * max(1.0, d):
                bad.append(f"{key}: dollars a tick {rec['d']!r}, the ledger's {d!r}")
            e = float(f.e_ticks) * d + float(rec["fee"])
            xs, xt = float(f.xs_ticks) * d, float(f.xt_ticks) * d
            n["unequal_costs"] += int(len({f.xt_ticks, f.xs_ticks, f.xf_ticks}) > 1)
            if rec["law"] == "fill_fail":
                if cushion > c + EPS:
                    bad.append(f"{key}: a fill failure where the day's room binds")
                continue
            L = min(float(f.stop_ticks) * d, c - e - xs)
            if abs(float(rec["L"]) - L) > 1e-9 * max(1.0, abs(L)):
                bad.append(f"{key}: L {rec['L']!r}, the oracle's {L!r} (room {c!r})")
            n["fractional_L"] += int(L < float(f.stop_ticks) * d and abs(L / d - round(L / d)) > 1e-6)
            if rec["law"] == "race":
                n["race_checked"] += 1
                n["race_day_binding"] += int(cushion > c + EPS)
                want = (-e - L - xs) if int(rec["exit"]) == -1 else (-e + float(rec["G"]) * d - xt)
                if abs(float(rec["out"]) - want) > 1e-9 * max(1.0, abs(want)):
                    bad.append(f"{key}: booked {rec['out']!r}, the oracle's {want!r}")
                if float(rec["out"]) < -c - 1e-9:
                    bad.append(f"{key}: a race loss {rec['out']!r} past the binding room {c!r}")
    return bad, n


def conduct_problems(run) -> list[str]:
    bad = []
    over = np.asarray(run.records.overlaps)
    if over.size == 0 or over.any():
        bad.append(f"positions held at once {over.tolist()}")
    for lane, p in enumerate(run.records.paths):
        keys = [(int(r["historical_day"]), int(r["trade_index"])) for r in (getattr(p, "trades", None) or [])]
        if len(keys) != len(set(keys)):
            bad.append(f"lane {lane}: one trade taken by two accounts (copied)")
    return bad


def dll_on_every_account(run, dll: float | None) -> list[str]:
    bad = []
    for lane, p in enumerate(run.records.paths):
        for rec in (*p.combines, *p.funded):
            if (rec.dll is None) != (dll is None) or (dll is not None and float(rec.dll) != dll):
                bad.append(f"lane {lane} {type(rec).__name__} {rec.index}: the limit {rec.dll!r}, want {dll!r}")
    return bad


def check_elected(run, prep, start, b) -> tuple[list[str], dict]:
    """Every oracle of the election on one unit's run."""
    e = prep.args["dll_election"]
    rules = prep.args["path"]["rules"]
    rows = rows_of(run)
    bad, binding, n = room_oracle(rows, e.dll)
    hit = n.pop("hit")
    b2, cont, oor = limit_days_oracle(run, rows, hit, e.dll)
    b3, above = cap_oracle(run, rules, e.cap(prep.args["draws"]["protocol"].payout_path), float(b.rules.std_cap))
    b4, nb = barrier_oracle(run, prep, start, binding)
    bad += b2 + b3 + b4 + conduct_problems(run) + dll_on_every_account(run, e.dll)
    if float(rules.std_cap) != DE.DOUBLES * float(b.rules.std_cap) or \
            float(rules.cons_cap) != DE.DOUBLES * float(b.rules.cons_cap):
        bad.append("the path's caps are not the base's doubled")
    return bad, {**n, "limit_days_continued": cont, "limit_days_out_of_room": oor, "above_base_cap": above, **nb, "booked": len(rows)}


# ------------------------------------------------------------------------------------------------ off


def off() -> dict:
    """The election off is master's job and records: no key, A14 `none` on the design, `dll="none"` as the keyword --
    each the one-w digests pinned at 12ae7b2 (`q203c_child.MASTER_DIGESTS`) and the base job object for object."""
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    digests = {}
    for a3 in ("all", "one"):
        j0 = job(sp, rsp, b, dll=None, A3=a3)
        variants = {"A14 none": job(sp, rsp, b, dll=DE.BASE, A3=a3),
                    "keyword none": RN.design_job(RC.toy_design(sp, A3=a3), rsp, base=b, side_rules=RW.SIDE_RULES,
                                                  source_params={"rl3": RW.RL3_PARAMS}, dll=DE.BASE)}
        for name, j1 in variants.items():
            if j1.args != j0.args or j1.provenance != j0.provenance or j1.levers != j0.levers or j1.route != j0.route:
                problems.append(f"A3 {a3} {name}: the job differs from the base job")
            if "dll_election" in j1.args or "combine_account_cls" in j1.args["path"] or \
                    j1.args["path"]["rules"] is not b.rules:
                problems.append(f"A3 {a3} {name}: an election key on the base job")
        for name, j1 in (("no key", j0), *variants.items()):
            run, _ = RC.unit(prep_of(j1))
            got = QC.records_digest(run)
            digests[f"{a3} {name}"] = got
            if got != QC.MASTER_DIGESTS[a3]:
                problems.append(f"A3 {a3} {name}: the records digest {got}, master's {QC.MASTER_DIGESTS[a3]}")
    return {"ok": not problems, "problems": problems, "digests": digests}


# ------------------------------------------------------------------------------------------------ accounts


class Scripted:
    """A draw of scripted P&L by (day, slot), recording the room it is handed; settles as the engine's binary draws."""

    settlement = "pessimistic"

    def __init__(self, script):
        self.script, self.rooms = dict(script), []

    def __call__(self, n, day, slot, cushion, **kw):
        self.rooms.append((int(day), int(slot), float(np.asarray(cushion).ravel()[0])))
        return np.array([self.script.get((int(day), int(slot)), math.nan)])


def accounts(combine_cls=None) -> dict:
    """The engine's own limit on the election's accounts, scripted: losses of 600 a slot -- the second liquidated at
    the limit's room (400), the session stopped there, not failed; the next session trades again, its room the whole
    limit; a funded account the same; the doubled cap at a request. `combine_cls` a mutant's class."""
    from propedge.campaign.lockstep import CombineAccount, FundedAccount
    from propedge.contract.adapter import Policy, rules_from_ledger

    rules = rules_from_ledger()
    e = DE.election_terms(rules)
    problems: list[str] = []
    C = combine_cls or DE.elected_class(CombineAccount, e.dll)
    F = DE.elected_class(FundedAccount, e.dll)
    pol = Policy(rr=1.0, risk=600.0, trades_per_day=3)
    loss = -600.0
    c = C(index=0, purchase_day=0, draw=Scripted({(0, s): loss for s in range(3)} | {(1, 0): loss}),
          floor_start=-float(rules.mll))
    if c.dll != e.dll:
        problems.append(f"the evaluation carries the limit {c.dll!r}")
    c.trade_day(rules, pol, 0, 1)
    want0 = [(0, 0, min(float(rules.mll), e.dll)), (0, 1, min(float(rules.mll) + loss, e.dll + loss))]
    if c.draw.rooms != want0:
        problems.append(f"day 0's rooms {c.draw.rooms}, the oracle's {want0}")
    if c.failed or c.B != -e.dll or c.last_day_pnl != -e.dll:
        problems.append(f"day 0: failed {c.failed}, balance {c.B}, the day {c.last_day_pnl} -- the limit {e.dll}")
    if c.alive:
        c.trade_day(rules, pol, 1, 2)
    day1 = [r for r in c.draw.rooms if r[0] == 1]
    if not (c.alive or c.passed) or c.trades != 3 or not day1 or day1[0] != (1, 0, e.dll):
        problems.append(f"the next session: alive {c.alive}, trades {c.trades}, rooms {c.draw.rooms}")
    c2 = C(index=1, purchase_day=0, draw=Scripted({}), floor_start=-float(rules.mll))
    c2.failed = True
    c2.reset(5)
    if c2.dll != e.dll:
        problems.append("a reset lost the limit")
    if not _refused(lambda: C(index=2, purchase_day=0, draw=Scripted({}), floor_start=-1.0, dll=500.0),
                    DE.ElectionRefused, "the election's is"):
        problems.append("an account handed another limit was not refused")
    # funded: the same day mechanics, and the request at the doubled cap
    fpol = Policy(rr=1.0, risk=600.0, trades_per_day=3, payout_path="standard")
    a = F(index=0, activation_day=0, draw=Scripted({(0, 0): loss, (0, 1): loss, (0, 2): loss}), horizon_days=100,
          floor_start=float(rules.xfa_mll_start))
    a.trade_day(rules, fpol, float(DE.elected_rules(rules, e).std_cap), 0, 1)
    if a.closed or a.B != -e.dll:
        problems.append(f"the funded day: closed {a.closed}, balance {a.B}")
    caps = {}
    for name, cap in (("elected", float(DE.elected_rules(rules, e).std_cap)), ("base", float(rules.std_cap))):
        big = F(index=1, activation_day=0, draw=Scripted({}), horizon_days=100, floor_start=float(rules.xfa_mll_start))
        big.B, big.win_days, big.w_days = 20000.0, int(rules.std_winning_days), int(rules.std_winning_days)
        net = big.trade_day(rules, fpol, cap, 0, 1)
        caps[name] = None if net is None else float(net)
    want = {k: float(rules.profit_split) * min(float(rules.payout_max_frac_of_balance) * 20000.0, v) - float(
        rules.payout_fee) for k, v in (("elected", e.std_cap), ("base", float(rules.std_cap)))}
    if caps != want:
        problems.append(f"the requests {caps}, the oracle's {want}")
    return {"ok": not problems, "problems": problems, "caps": caps}


# ------------------------------------------------------------------------------------------------ elected


def elected() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    counts: dict = {}
    off_rows = {}
    for a3 in ("all", "one"):
        prep = prepared(sp, rsp, b, A3=a3)
        run, start = RC.unit(prep)
        bad, n = check_elected(run, prep, start, b)
        problems += [f"A3 {a3}: {x}" for x in bad[:10]]
        for k, v in n.items():
            counts[k] = counts.get(k, 0) + v
        p0 = prepared(sp, rsp, b, dll=None, A3=a3)
        r0, s0 = RC.unit(p0)
        b0, _, _ = room_oracle(rows_of(r0), None)
        b1, above0 = cap_oracle(r0, p0.args["path"]["rules"], float(b.rules.std_cap), float(b.rules.std_cap))
        problems += [f"A3 {a3} off: {x}" for x in (b0 + b1)[:5]]
        off_rows[a3] = len(rows_of(r0))
        if QC.records_digest(run) == QC.records_digest(r0):
            problems.append(f"A3 {a3}: the election moved nothing on the toy")
        if above0:
            problems.append(f"A3 {a3} off: a request above the unelected cap")
    return {"ok": not problems, "problems": problems[:20], "counts": counts, "off_booked": off_rows}


# ------------------------------------------------------------------------------------------------ A17


def want_risk(rule: str, r: float, *, kind: str, balance: float, room: float, stop: int, rr: float, tv: float,
              funded_goal: float) -> float:
    """A17's size from the rule's text (`lever_space` A17), its goals stated apart: the evaluation's the verified
    profit target, the funded account's the elected cap over the request share (the least balance whose request
    reaches the cap, min(share x B, cap))."""
    goal = float(LS.rule("combine_profit_target")) if kind == "combine" else funded_goal
    start = float(LS.rule("combine_mll")) if kind == "combine" else -float(LS.rule("xfa_mll_start"))
    one = stop * tv
    out = r
    if rule in ("floor", "floor_target"):
        out = min(out, r * max(0.0, min(1.0, room / start)))
    if rule in ("target", "floor_target") and goal - balance > 0:
        win = math.floor(rr * stop + 1e-9) * tv
        out = min(out, math.ceil((goal - balance) / win - 1e-9) * one)
    return max(out, min(one, r))


def a17_checks(run, prep, rule: str, b) -> tuple[list[str], dict]:
    rows = rows_of(run)
    e = prep.args["dll_election"]
    rules = prep.args["path"]["rules"]
    proto = prep.args["draws"]["protocol"]
    tv = float(b.tick_value)
    goal = e.cap(proto.payout_path) / float(rules.payout_max_frac_of_balance)
    spec = prep.args["state_sizing"]
    bad: list[str] = []
    if abs(spec.terms["funded"].goal - goal) > 1e-9 or not spec.elected:
        bad.append(f"the module's funded goal {spec.terms['funded'].goal}, the oracle's {goal}")
    n = {"checked": 0, "funded_cut": 0, "eval_day_bound": 0, "eval_cushion_bound": 0}
    for r in rows:
        base = float(proto.combine_risk if r["kind"] == "combine" else proto.funded_risk)
        cushion = float(r["balance_before"]) - float(r["floor"])
        stop = int(round(float(r["risk_per_contract"]) / tv))
        want = want_risk(rule, base, kind=r["kind"], balance=float(r["balance_before"]), room=cushion, stop=stop,
                         rr=float(r["rr"]), tv=tv, funded_goal=goal)
        if abs(float(r["intended_risk"]) - want) > 1e-9:
            bad.append(f"{r['kind']} {r['index']} day {r['day']}: intended {r['intended_risk']}, the rule's {want} "
                       f"(cushion {cushion}, balance {r['balance_before']})")
        room, binds = float(r["room"]), bool(r.get("dll_day_binds"))
        realised = float(r["realised_risk"])
        if (r["kind"] == "combine" or binds) and realised > room + 1e-9:
            bad.append(f"{r['kind']} {r['index']} day {r['day']}: risked {realised} past the binding room {room}")
        if r["kind"] == "funded" and binds and realised + 1e-9 < min(want, float(r["intended_risk"])) \
                and realised <= room + 1e-9:
            n["funded_cut"] += 1
        if r["kind"] == "combine":
            n["eval_day_bound"] += int(binds and want > room + 1e-9)
            n["eval_cushion_bound"] += int(not binds and want > cushion + 1e-9)
        n["checked"] += 1
    return bad, n


def a17() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    counts = {}
    for rule in ("floor", "target", "floor_target"):
        prep = prepared(sp, rsp, b, a17=rule, A3="all")
        run, start = RC.unit(prep)
        bad, n = a17_checks(run, prep, rule, b)
        b2, _ = check_elected(run, prep, start, b)
        problems += [f"{rule}: {x}" for x in (bad + b2)[:10]]
        counts[rule] = n
    from propedge.campaign.lockstep import ConductModel

    rtp = dataclasses.replace(b, conduct=ConductModel(rtp=True, enforcement_p=0.0))
    if not _refused(lambda: job(sp, rsp, rtp, dll=None, a17="floor"), RN.RunnerRefused, "Responsible Trading"):
        problems.append("A17 under RTP without the election was not refused")
    # Q-297b item 4 (E-405 (4) m-2): refused with the election too (an RTP-placed account pays on the Consistency
    # path); the election alone under RTP, without A17, is admitted
    if not _refused(lambda: job(sp, rsp, rtp, a17="floor"), RN.RunnerRefused, "E-405 (4) m-2"):
        problems.append("A17 under RTP with the election was not refused (m-2)")
    if job(sp, rsp, rtp).args.get("dll_election") is None:
        problems.append("the election under RTP without A17 was not admitted")
    return {"ok": not problems, "problems": problems[:20], "counts": counts}


# ------------------------------------------------------------------------------------------------ compose


def compose() -> dict:
    """Per-phase w, A12 (one Back2Funded reactivation) and the election together: every booked trade at its phase's w
    (a reactivated account a new index, its own opening), every account carrying the limit, every election oracle."""
    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    prep = prepared(sp, rsp, b, phase_w=PHASES, A3="one", A12=1)
    if prep.table.phase_w is None or prep.args.get("dll_election") is None or not prep.job.levers.reactivations:
        problems.append("the composed job lacks a part")
    run, start = RC.unit(prep)
    rows = QC._rows(run)
    problems += QC.oracle_problems(rows, PHASES)[:10]
    bad, n = check_elected(run, prep, start, b)
    problems += bad[:10]
    # a reactivation is a new funded instance from the same Combine (levers_path: combine_index carried), so the
    # records count it apart from the counters channel the unit does not wrap
    react = 0
    for p in run.records.paths:
        roots = [(int(f.combine_index), int(f.combine_purchase_day)) for f in p.funded if int(f.combine_index) >= 0]
        react += len(roots) - len(set(roots))
    n["reactivations"] = react
    return {"ok": not problems and react > 0, "problems": problems[:20], "counts": n}


# ------------------------------------------------------------------------------------------------ mutants


def mutants() -> dict:
    """A mutant per rule of the election, each run on the toy (or the scripted accounts), each killed by an oracle
    above -- never by the module's own checks alone."""
    sp, rsp = RC.toy_space()
    b = RC.base()
    killed: dict[str, bool] = {}
    detail: dict = {}

    def elected_bad(prep):
        run, start = RC.unit(prep)
        return check_elected(run, prep, start, b)[0]

    # 1. the room taken as the limit, not the limit less the day's realised loss
    orig_call = DE.ElectedDraw.__call__

    def room_at_limit(self, n, day, slot, cushion, **kw):
        acct = self.account
        return orig_call(self, n, day, slot, np.array([min(float(acct.B) - float(acct.F), self.election.dll)]), **kw)

    DE.ElectedDraw.__call__ = room_at_limit
    try:
        bad = elected_bad(prepared(sp, rsp, b, A3="all"))
    finally:
        DE.ElectedDraw.__call__ = orig_call
    killed["room = the limit, not less the day's loss"] = any("the oracle's" in x for x in bad)
    detail["room"] = bad[:2]
    # 2. the cap doubled without the election
    p0 = prepared(sp, rsp, b, dll=None, A3="all")
    e = DE.election_terms(b.rules)
    m0 = dataclasses.replace(p0, args={**p0.args, "path": {**p0.args["path"],
                                                           "rules": DE.elected_rules(b.rules, e)}})
    r0, _ = RC.unit(m0)
    bad, above = cap_oracle(r0, b.rules, float(b.rules.std_cap), float(b.rules.std_cap))
    killed["the cap doubled without the election"] = bool(bad) and QC.records_digest(r0) != QC.MASTER_DIGESTS["all"]
    # 3. a DLL hit counted as a failure
    from propedge.campaign.lockstep import CombineAccount

    C = DE.elected_class(CombineAccount, e.dll)

    class FailAtLimit(C):
        def trade_day(self, rules, policy, rel_day, calendar_day, *a, **k):
            super().trade_day(rules, policy, rel_day, calendar_day, *a, **k)
            if not self.failed and not self.passed and self.last_day_pnl <= -self.dll + EPS:
                self.failed, self.fail_day, self.resolved_on = True, int(rel_day), int(calendar_day)

    acc = accounts(combine_cls=FailAtLimit)
    pf = prepared(sp, rsp, b, A3="all")
    pf = dataclasses.replace(pf, args={**pf.args, "path": {**pf.args["path"], "combine_account_cls": FailAtLimit}})
    bad = elected_bad(pf)
    killed["a DLL hit counted as a failure"] = (not acc["ok"]) and any("failed on the day" in x for x in bad)
    detail["fail"] = bad[:2]
    # 4. A17 reading the binding room as its cushion (the election's account unbound from A17's draw)
    orig_bind = SRP.StateSizedDraw.bind_elected
    SRP.StateSizedDraw.bind_elected = lambda self, acct, dll: None
    try:
        prep = prepared(sp, rsp, b, a17="floor", A3="all")
        run, _ = RC.unit(prep)
        bad, _ = a17_checks(run, prep, "floor", b)
    finally:
        SRP.StateSizedDraw.bind_elected = orig_bind
    killed["A17 reads the barrier as its cushion"] = any("the rule's" in x for x in bad)
    # 5. no cut of the funded leg to the day's room under A17
    orig_cut = SRP.StateSizedDraw._day_cut
    SRP.StateSizedDraw._day_cut = lambda self, inner, binds: None
    try:
        prep = prepared(sp, rsp, b, a17="floor", A3="all")
        run, _ = RC.unit(prep)
        bad, _ = a17_checks(run, prep, "floor", b)
    finally:
        SRP.StateSizedDraw._day_cut = orig_cut
    killed["no funded cut to the day's room"] = any("past the binding room" in x for x in bad)
    # 6. the race's barrier at the floor's room, not the binding one
    orig_law = TB.RaceOver._law

    def floor_law(self, h, j, risk, lt, room, st, vend):
        return orig_law(self, h, j, risk, lt, st[0] + st[1], st, vend)

    TB.RaceOver._law = floor_law
    try:
        bad = elected_bad(prepared(sp, rsp, b, A3="all"))
    finally:
        TB.RaceOver._law = orig_law
    killed["the barrier at the floor's room"] = any(": L " in x for x in bad)
    detail["barrier"] = bad[:2]
    # 7. the limit off the funded accounts (the evaluation's only: not carried into the XFA)
    pn = prepared(sp, rsp, b, A3="all")
    from propedge.campaign.lockstep import FundedAccount

    pn = dataclasses.replace(pn, args={**pn.args, "path": {**pn.args["path"], "funded_account_cls": FundedAccount}})
    # Q-297b item 4 (E-405 (4) m-4): the module's own guards bypassed -- `check_election` returns the election as
    # given, and the funded accounts' draws are left unwrapped (as an engine that never carried the limit into the
    # XFA would run them) -- so the oracle `dll_on_every_account` is what must kill the mutant; a refusal no longer
    # counts as a kill
    orig_check, orig_draw = SRP.check_election, DE.ElectedDraw

    class FundedUnwrapped(orig_draw):
        def __new__(cls, inner, election):
            if getattr(DE.base_of(inner), "kind", None) == "funded":
                return inner
            return super().__new__(cls)

    SRP.check_election = lambda args: args.get("dll_election")
    DE.ElectedDraw = FundedUnwrapped
    try:
        bad = elected_bad(pn)
        killed["the limit not carried into the funded account"] = any("the limit" in x for x in bad)
        detail["funded_limit"] = [x for x in bad if "the limit" in x][:2]
    except SRP.ReplayRefused:
        killed["the limit not carried into the funded account"] = False
    finally:
        SRP.check_election, DE.ElectedDraw = orig_check, orig_draw
    return {"ok": all(killed.values()), "killed": killed, "detail": detail}


# ------------------------------------------------------------------------------------------------ the carried minors


def minors() -> dict:
    """m-1 (the job keys in the design: two entries where two archetypes differ only in the per-phase w or A14; the
    reading's preparation cache), m-3 (the probes at the path's funded class), m-5 (an unbooked funded opening end to
    end), m-6 (a per-phase design without holding refused)."""
    from extended import search_space as SS
    from extended import survey as SV
    from extended import survey_reading as RD
    from extended import survey_screen as SCR
    from propedge.campaign.lockstep import FundedAccount

    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    w = RC.world()
    # ---- m-1: the survey's table cache and the reading's preparation cache
    d1 = design(sp, dll=None, A3="one")
    d2 = design(sp, dll=None, phase_w=PHASES, A3="one")
    d3 = design(sp, dll=DE.ELECTED, A3="one")
    calls = []

    class Runner:
        def table_keys(self, schedule, protocol):
            calls.append(SS.design_id(schedule["design"]))
            return SCR.TableReport({"supply": 1.0}, tuple(protocol.blocks), "h", tag=SV.SEARCH_TAG)

    class Stats:
        table_reports = 0

    proto = type("P", (), {"blocks": (("2021-01-04", "2021-12-31"),)})()
    ctx = type("C", (), {"E": type("E", (), {"SS": SS}), "tables": {}, "runner": Runner(), "stats": Stats(),
                         "build_schedule": staticmethod(lambda d: {"design": d})})()
    for d in (d1, d2, d3, d2):
        SV.table_report(ctx, d, proto)
    if len(ctx.tables) != 3 or len(calls) != 3:
        problems.append(f"m-1: the table cache holds {len(ctx.tables)} entries from {len(calls)} reads, want 3 and 3")
    runner = type("R", (), {})()
    runner.world = type("W", (), {"base": b, "hist": w["hist"], "cal": w["cal"], "day_kinds": w["kinds"],
                                  "news_windows": staticmethod(RC.NO_NEWS), "fee_for_stop": staticmethod(lambda s: RW.FEE),
                                  "tick_value": RW.TICK_VALUE, "market_entry_ticks": RW.ENTRY_TICKS})()
    runner._prepared = RD.Prepared()
    runner.job = lambda schedule, base: RN.design_job(schedule["design"], rsp, base=base, side_rules=RW.SIDE_RULES,
                                                      source_params={"rl3": RW.RL3_PARAMS})
    got = [RD.prepared(runner, {"design": d}) for d in (d1, d2, d3)]
    if len(runner._prepared._by) != 3 or got[0].table.phase_w is not None or got[1].table.phase_w is None \
            or got[2].args.get("dll_election") is None or got[1].args.get("dll_election") is not None:
        problems.append("m-1: the reading's preparation cache does not tell the archetypes apart")
    if not _refused(lambda: RN.design_job(d2, rsp, base=b, side_rules=RW.SIDE_RULES,
                                          source_params={"rl3": RW.RL3_PARAMS},
                                          phase_w={**PHASES, "funded_open": 2.0}), RN.RunnerRefused, "m-1"):
        problems.append("m-1: a design and a call disagreeing on the per-phase w were not refused")
    # ---- m-3: the probes at the path's funded class
    F100 = dataclasses.make_dataclass("F100", [("B", float, dataclasses.field(default=100.0))],
                                      bases=(FundedAccount,))
    pw = SR.PhaseW(**PHASES)
    pproto = got[1].args["draws"]["protocol"]
    pol = RN.policy_for(pproto, "one", pw, F100)
    stub = type("T", (), {"phase_w": pw})()
    try:
        SR.check_policy_reads(pol, stub, funded_cls=F100)
    except SR.RouteRefused as e:
        problems.append(f"m-3: the policy on its own class refused: {e}")
    if not _refused(lambda: SR.check_policy_reads(pol, stub), SR.RouteRefused, "Q-203c"):
        problems.append("m-3: the mutant (probes at the vendored class's start) passed a policy pivoted at 100")
    # ---- m-5: an unbooked funded opening, end to end (the missed arm)
    prep = prepared(sp, rsp, b, dll=None, phase_w=PHASES, A3="one")
    run, _ = RC.unit(prep, arm="missed_0.1")
    rows = QC._rows(run)
    problems += QC.oracle_problems(rows, PHASES)[:5]
    unbooked = 0
    for lg in run.records.logs:
        booked: dict = {}
        pending: set = set()
        for rec in lg:
            acct = tuple(rec["acct"])
            if acct[0] != "funded":
                continue
            fin = math.isfinite(float(rec.get("out", math.nan)))
            if not booked.get(acct) and not fin:
                if abs(float(rec["R"]) - PHASES["funded_open"]) > 1e-12:
                    problems.append(f"m-5: an unbooked opening on {acct} read at {rec['R']}")
                pending.add(acct)
            if fin:
                if not booked.get(acct) and acct in pending:
                    unbooked += 1                         # the opening missed, the next booked trade the opening
                    if abs(float(rec["R"]) - PHASES["funded_open"]) > 1e-12:
                        problems.append(f"m-5: {acct}'s first booked trade after a missed opening at {rec['R']}")
                booked[acct] = booked.get(acct, 0) + 1
    # ---- m-6: a per-phase design without holding each position to its own exit
    loose = dataclasses.replace(b, draws={**dict(b.draws), "hold_to_own_exit": False, "one_at_a_time": None})
    if not _refused(lambda: job(sp, rsp, loose, dll=None, phase_w=PHASES, A3="one"), RN.RunnerRefused, "m-6"):
        problems.append("m-6: a per-phase design without holding was not refused")
    try:
        job(sp, rsp, loose, dll=None, A3="one")
        job(sp, rsp, dataclasses.replace(b, draws={**dict(b.draws), "hold_to_own_exit": False}), dll=None,
            phase_w=PHASES, A3="one")
    except RN.RunnerRefused as e:
        problems.append(f"m-6: refused where it holds (or one w): {e}")
    return {"ok": not problems, "problems": problems[:20], "unbooked_openings": unbooked}


# ------------------------------------------------------------------------------------------------ refusals


def refusals() -> dict:
    from extended import survey_fast as SF
    from extended import survey_playbook as PBW

    sp, rsp = RC.toy_space()
    b = RC.base()
    prep = prepared(sp, rsp, b, A3="one")
    got = {
        "fast evaluator": _refused(lambda: SF.run_units(prep, [(0, (0,), 1)], evaluator="fast", audit_spec="any",
                                                        seed=RC.coin_seed(), part=0, history=0),
                                   RN.RunnerRefused, "Q-282"),
        "the baseline mode's replay": _refused(
            lambda: SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, 0, [0], 2,
                                      dates=list(prep.dates), levers=None), SR.RouteRefused, "Q-282"),
        "an elected class without the election": _refused(
            lambda: SRP.check_election({**prep.args, "dll_election": None}), SRP.ReplayRefused, "Q-282"),
        "A14 unknown": _refused(lambda: job(sp, rsp, b, dll="on"), RN.RunnerRefused, "A14 is one of"),
    }
    problems = [f"not refused: {k}" for k, v in got.items() if not v]
    # Q-297b item 2 lifts the playbook's election refusal: the page states the election, read from the job
    e = prep.args["dll_election"]
    page = PBW.render(PBW.write(prep.job))
    for piece in (f"- A14 = elected: elect the {e.dll:g} dollar daily loss limit",
                  f"The {e.dll:g} dollar daily loss limit is elected"):
        if piece not in page:
            problems.append(f"the playbook does not state the election: {piece!r}")
    if "No daily loss limit is elected" in page:
        problems.append("the elected page says no limit is elected")
    return {"ok": not problems, "problems": problems, "refusals": got}


SECTIONS = {"off": off, "accounts": accounts, "elected": elected, "a17": a17, "compose": compose,
            "mutants": mutants, "minors": minors, "refusals": refusals}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: q282_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

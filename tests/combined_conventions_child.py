"""The child process of `tests/test_combined_conventions.py` (Q-304, E-422 (4)): the combined family's account
conventions (`extended/combined_conventions.py`) and M3 passing the signal on (`extended/combined_news.py`), on
synthetic data only -- stand-in draws and accounts, the vendored router and accounts, and the toy world of
`tests/survey_runner_child.py` (synthetic bars) -- the vendored tree on its path, never the bar store. Prints one JSON
line last.

    python tests/combined_conventions_child.py router    # #6: an M3-bound account passes the signal to the next
    python tests/combined_conventions_child.py margin    # #7: the cap with its margin over scripted journeys
    python tests/combined_conventions_child.py accounts  # #9 (the crumb's end), #12 (the 4-5 PM request), #18's gate
    python tests/combined_conventions_child.py journey   # #8, #9, #18 on the toy journey, against a planted run
    python tests/combined_conventions_child.py seat      # #10: same evening against the declared fallback
    python tests/combined_conventions_child.py halfday   # #11: a synthetic early close on the toy route
    python tests/combined_conventions_child.py regime    # #13: the scale's own checks
    python tests/combined_conventions_child.py mechanics # E-429: the baselines' mechanics, the policy the design's
    python tests/combined_conventions_child.py scaled    # #13 on the toy journey: sizing, fee, out of room, A17
    python tests/combined_conventions_child.py paired    # E-429 on the combined runner: designs and baselines paired

Every check has its control: the planted run, the other switch, or the stand-in without the change. No randomness is
drawn here but the toy journey's, on the tests' own coin role (`survey_runner_child.coin_seed`).
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_runner_child as RC  # noqa: E402  (puts the vendored tree on the path)

import numpy as np  # noqa: E402

import q282_child as Q282  # noqa: E402
from extended import combined_conventions as CC  # noqa: E402
from extended import combined_news as CN  # noqa: E402
from extended import day_calendar as DC  # noqa: E402
from extended import dll_election as DE  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

PHASES = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}


def _decl(**over):
    """The declared conventions with the regime scale off unless named (the sections that run a job unscaled; #13's
    own sections scale their jobs)."""
    return CC.declared(**{"regime": False, **over})
LANES = (0, 1, 2, 3)
TOL = 1e-6


# ------------------------------------------------------------------------------------------------ #6: the router


class _Rule:
    def cap_micros(self, kind, balance):
        return 10


class _Base:
    """A sized vendored draw's stand-in for the router's question: every trade sized at `n` micros of a cap of 10."""

    def __init__(self, router, key, n):
        self.router, self.key, self.n, self.kind = router, key, n, key[0]
        self.rule, self._rpc = _Rule(), [[50.0]]
        self.asked = 0
        router.register(key, self)

    def can_take(self, h, j, balance, floor):
        self.asked += 1
        return True

    def _plain_size(self, h, j, room, cap):
        return {"contracts": self.n, "cap_micros": cap}, ""


def _router(m3_on: bool):
    from propedge.campaign.shared_days import TradeRouter

    table = NS(historical_day=lambda t: 0)
    r = TradeRouter(table, [1], [(np.array([float(W.slot(7, 0) + 1)]), np.array([float(W.slot(9, 0))]))], able=True)
    day = "2021-03-05"
    spec = CN.M3Spec((RC_ts(day, W.slot(7, 30)),), ("bls",))
    unit = NS(start=0, facts={(0, 0): NS(entry=float(W.slot(7, 0) + 1))})
    a, b = ("funded", 0), ("funded", 1)
    base_a, base_b = _Base(r, a, 10), _Base(r, b, 4)     # A at its full size before the release; B below it
    keep = [base_a, base_b]
    if m3_on:
        keep += [CN.M3Draw(x, spec, unit=unit, dates=[day], sizing=NS(headroom_frac=1.0)) for x in (base_a, base_b)]
    last0 = dict(r._last)
    r.begin_day(5, [a, b], states={a: (1000.0, 0.0), b: (1000.0, 0.0)})
    return r, keep, last0, a, b


def RC_ts(day, slot):
    from extended import survey_reading as RD

    return RD.bar_ts(day, slot)


def router() -> dict:
    problems: list[str] = []
    r, keep, last0, a, b = _router(True)
    m3a = keep[2]
    if r._assigned[a] != [] or r._assigned[b] != [0]:
        problems.append(f"M3 on: assigned {r._assigned}, want A none and B the trade")
    if (r._last[a], r._last[b]) != (0, 1):                    # A waiting since today, B stamped by the routed trade
        problems.append(f"M3 on: the stamps {r._last}")
    if r.routed != 1 or r.passed_over != 1 or r.skipped != 0:
        problems.append(f"M3 on: routed {r.routed}, passed over {r.passed_over}, skipped {r.skipped}")
    if (m3a.m3_passed_on, m3a.m3_stood_aside, keep[3].m3_passed_on) != (1, 1, 0):
        problems.append(f"M3 on: counts {(m3a.m3_passed_on, m3a.m3_stood_aside, keep[3].m3_passed_on)}")
    if r.trade_index(a, 5, 0) is not None or r.trade_index(b, 5, 0) != 0:
        problems.append("M3 on: A is handed a trade index (a phantom hold) or B none")
    path = NS()
    n = CN.publish_m3(path, keep[2:], counts := {})
    if (n, getattr(path, CN.M3_PASSED, None), counts.get(CN.M3_COUNT), counts.get(CN.M3_PASSED)) != (1, 1, 1, 1):
        problems.append(f"the count is not reported: {n}, {vars(path)}, {counts}")
    r0, keep0, _, a0, b0 = _router(False)                  # the control: no M3, A (longest waiting) takes it
    if r0._assigned[a0] != [0] or r0._assigned[b0] != []:
        problems.append(f"control: assigned {r0._assigned}, want A the trade")
    # the election registers over M3 alone (it holds the day's limit), A17's wrapper over both
    rr, keep2, *_ = _router(True)
    el = DE.ElectedDraw(keep2[2], DE.election_terms(RC.base().rules))
    if rr._draws.get(("funded", 0)) is not el:
        problems.append("the election over M3 did not register")
    return {"ok": not problems, "problems": problems}


# ------------------------------------------------------------------------------------------------ #7: the margin


class _Scripted:
    """A draw honouring the need: its scripted gross, closed at the need where it reaches it."""

    settlement = "race"
    takes_need = True

    def __init__(self, grosses):
        self.g, self.k, self.last_trade, self.kinds = list(grosses), 0, None, []

    def need_kind(self, kind):
        self.kinds.append(kind)

    def __call__(self, n, day, slot, cushion, need=None):
        g = float(self.g[self.k % len(self.g)])
        self.k += 1
        hit = need is not None and g >= float(need) - 1e-12
        self.last_trade = {"at_need": bool(hit)}
        return np.array([float(need) if hit else g])


def _scripts() -> list[list[float]]:
    """Deterministic gross sequences (no randomness): big wins, losses, and the in-between."""
    out = []
    for a in (7, 11, 13, 17, 19, 23):
        out.append([((k * a * 37) % 41 - 14) * 100.0 + 7.0 for k in range(1, 60)])
    out.append([2507.0, -403.0, 2207.0, 1807.0, -903.0, 3007.0])
    out.append([1707.0, 1707.0, 1707.0])
    return out


def _journey(cls, rules, grosses, *, capped: bool) -> dict:
    from propedge.campaign.lockstep import CombineAccount  # noqa: F401  (the vendored class, for the record)

    d = _Scripted(grosses)
    acct = cls(index=0, purchase_day=0, draw=d, floor_start=-float(rules.mll))
    pol = NS(trades_per_day=1, stop_day_on_win=False, stop_day_on_loss=False)
    days, targets = 0, []
    while acct.alive and days < 200:
        acct.trade_day(rules, pol, days, days + 1, need_aware=capped, consistency_cap=capped)
        targets.append(float(acct.last_target))
        days += 1
    return {"passed": bool(acct.passed), "failed": bool(acct.failed), "B": float(acct.B), "best": float(acct.best_day),
            "targets": targets, "kinds": [k for k in d.kinds if k is not None],
            "at_need": bool((d.last_trade or {}).get("at_need"))}


def margin() -> dict:
    from propedge.campaign.lockstep import CombineAccount

    rules = RC.base().rules
    frac, target, m = float(rules.consistency_max_day_frac), float(rules.profit_target), CC.MARGIN
    M = CC.margin_class(CombineAccount, m)
    problems: list[str] = []
    n = {"journeys": 0, "passes": 0, "need_passes": 0, "lifted_uncapped": 0, "kinds": Counter()}
    for g in _scripts():
        j = _journey(M, rules, g, capped=True)
        n["journeys"] += 1
        n["passes"] += int(j["passed"])
        n["kinds"].update(j["kinds"])
        if j["best"] >= frac * target - TOL or j["best"] > (frac - m) * target + TOL:
            problems.append(f"capped: best day {j['best']} at or above the line")
        if any(t > target + TOL for t in j["targets"]):
            problems.append(f"capped: the target lifted to {max(j['targets'])}")
        if j["passed"] and abs(j["B"] - target) <= TOL:
            problems.append("capped: a pass on the target itself")
        if j["passed"] and j["at_need"]:                          # a pass at the need: on the margin, above $3,000
            n["need_passes"] += 1
            if abs(j["B"] - target * (1 + m)) > TOL:
                problems.append(f"capped: a need pass at {j['B']}, not the target plus the margin")
        u = _journey(CombineAccount, rules, g, capped=False)    # the planted uncapped run
        n["lifted_uncapped"] += int(any(t > target + TOL for t in u["targets"]))
    if n["passes"] == 0 or n["need_passes"] == 0:
        problems.append("no capped journey passed: the margin's checks never met a pass")
    if n["lifted_uncapped"] == 0:
        problems.append("the planted uncapped runs never lifted the target: the check has no teeth")
    if not (n["kinds"]["pass"] and n["kinds"]["consistency"]):
        problems.append(f"the need kinds told to the race: {dict(n['kinds'])}")
    # the need: the target plus m x the target less the balance, refused where the day would pass the margin's line
    acct = M(index=0, purchase_day=0, draw=_Scripted([0.0]), floor_start=-float(rules.mll))
    acct.B = 1000.0                                          # a pass today would make the day the best: refused
    x = acct.need_to_pass(rules, 0.0)
    if x is not None:
        problems.append(f"need_to_pass {x} where the day's gain would cross (0.55 - m) of the balance")
    acct.B = 2500.0
    x2 = acct.need_to_pass(rules, 0.0)
    if x2 is None or abs(x2 - (target * (1 + m) - 2500.0)) > TOL:
        problems.append(f"need_to_pass near the target {x2}")
    if abs(acct.day_allowance(rules, 100.0) - ((frac - m) * target - 100.0)) > TOL:
        problems.append("day_allowance")
    try:
        CC.margin_class(M, m)
        problems.append("a margin over a margin was not refused")
    except CC.ConventionRefused:
        pass
    return {"ok": not problems, "problems": problems,
            "counts": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in n.items()}}


# ------------------------------------------------------------------------------------------------ the accounts


class _Plain:
    settlement = "race"

    def __init__(self, pnls):
        self.p, self.k, self.last_trade, self.marked = list(pnls), 0, None, 0

    def mark_out_of_room(self):
        self.marked += 1

    def __call__(self, n, day, slot, cushion, **kw):
        v = self.p[self.k] if self.k < len(self.p) else math.nan
        self.k += 1
        return np.array([v])


def accounts() -> dict:
    from propedge.campaign.lockstep import FundedAccount
    from propedge.contract.payout_timing import REQUEST_4_TO_5PM

    problems: list[str] = []
    conv = _decl()
    rules = RC.base().rules
    pol = NS(trades_per_day=1, stop_day_on_win=False, stop_day_on_loss=False, payout_path="standard",
             payout_frac=1.0, keep_balance=0.0)
    # #9: a crumb ends at the close, as the trader closes one; a funded account with room does not
    Crumb = CC.crumb_class(FundedAccount, conv.crumb_room)
    out = {}
    for name, room in (("crumb", conv.crumb_room - 0.01), ("room", conv.crumb_room + 0.01)):
        d = _Plain([])
        a = Crumb(index=0, activation_day=0, draw=d, horizon_days=100, floor_start=-2000.0)
        a.B = a.F + room
        a.trade_day(rules, pol, 1e9, 0, 1)
        out[name] = (bool(a.closed), bool(a.abandoned), a.ended_on, bool(a.q304_out_of_room), d.marked)
    if out["crumb"] != (True, True, 1, True, 1) or out["room"] != (False, False, None, False, 0):
        problems.append(f"the crumb's end: {out}")
    # #12: the session after a request counts toward the next cycle at 4-5 PM; at the default it is left out
    counted = {}
    for timing in (REQUEST_4_TO_5PM, None):
        kw = {} if timing is None else {"payout_timing": timing}
        a = FundedAccount(index=0, activation_day=0, draw=_Plain([]), horizon_days=100, floor_start=-2000.0, **kw)
        a.request_day_next = False
        a.B, a.win_days, a.w_days = 5000.0, int(rules.std_winning_days), int(rules.std_winning_days)
        a.paid_once, a.since_pay = True, 1000.0
        a.draw = _Plain([math.nan])
        net = a.trade_day(rules, pol, 1e9, 0, 1)            # a close that requests
        a.draw = _Plain([float(rules.std_winning_day_min) + 1.0])
        a.trade_day(rules, pol, 1e9, 1, 2)                  # the session after it, a winning day
        counted[str(timing)] = (net is not None, int(a.w_days), int(a.win_days), bool(a.last_request_day))
    if counted[str(REQUEST_4_TO_5PM)] != (True, 1, 1, False) or counted["None"][1:] != (0, 0, True):
        problems.append(f"the request window: {counted}")
    # #18's gate: the declared variant on a job carrying the conventions only
    tv = RN.micro_tick_value()
    reg = RN.registered_sizing(tv)
    var = CC.room_capped_sizing(reg)
    gate = {}
    for name, sizing, args in (("registered", reg, None), ("variant_bare", var, None),
                               ("variant_conv", var, {CC.KEY: conv}),
                               ("variant_off", var, {CC.KEY: _decl(room_cap_funded=False)}),
                               ("other_conv", dataclasses.replace(var, headroom_frac=0.5), {CC.KEY: conv})):
        try:
            RN.check_sizing(sizing, tv, args)
            gate[name] = "ok"
        except RN.RunnerRefused:
            gate[name] = "refused"
    if gate != {"registered": "ok", "variant_bare": "refused", "variant_conv": "ok", "variant_off": "refused",
                "other_conv": "refused"}:
        problems.append(f"check_sizing: {gate}")
    if tuple(var.room_cap) != ("combine", "funded") or tuple(reg.room_cap or ()) != ("combine",):
        problems.append(f"the room caps: {reg.room_cap} -> {var.room_cap}")
    return {"ok": not problems, "problems": problems, "crumb": out, "request": counted, "gate": gate}


# ------------------------------------------------------------------------------------------------ the toy journey


def _job(conv=None, **over):
    sp, rsp = RC.toy_space()
    b = RC.base()
    d = Q282.design(sp, dll=DE.ELECTED, phase_w=PHASES, A3="cap", **over)
    j = RN.design_job(d, rsp, base=b, side_rules=Q282.RW.SIDE_RULES, source_params={"rl3": Q282.RW.RL3_PARAMS},
                      a3_cap_one=True)
    if conv is not None:
        j = dataclasses.replace(j, args=CC.apply(j.args, conv))
    return j


def _sim(prep):
    start, horizon = RC.window(prep)
    cal = frozenset(date.fromisoformat(x) for x in prep.dates)
    rec, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, start, list(LANES), horizon,
                               dates=list(prep.dates), levers=prep.job.levers, seed=RC.coin_seed(),
                               part=RC.SVS.PARTS["SV-T"], history=0, block_sessions=len(prep.dates), calendar=cal,
                               arm=RN.ARMS[RN.POINT], keep_paths=True, min_rpc=float(prep.job.min_rpc), outcome="race")
    return rec


def _rows(rec) -> list[dict]:
    return [dict(r, lane=j) for j, p in enumerate(rec.paths) for r in (getattr(p, "trades", None) or [])]


def _logs(rec) -> list[dict]:
    return [dict(e) for lg in rec.logs for e in lg]


def _whole(x) -> bool:
    return x is not None and math.isfinite(float(x)) and abs(float(x) - round(float(x))) <= TOL


def journey() -> dict:
    problems: list[str] = []
    conv = _decl()
    prep_on = Q282.prep_of(_job(conv))
    start = RC.window(prep_on)[0]
    on = _sim(prep_on)
    # the planted runs: #9's and #18's (no crumb's end, no funded room cap); #8's (placeable off)
    planted = _sim(Q282.prep_of(_job(_decl(crumb=False, room_cap_funded=False))))
    unplaced = _sim(Q282.prep_of(_job(_decl(placeable=False))))
    rows, logs = _rows(on), _logs(on)
    prows, plogs = _rows(planted), _logs(planted)
    ulogs = _logs(unplaced)
    # #18: no trade's dollars at the stop exceed the room it was sized on, in any phase
    over = [r for r in rows if r.get("contracts") and r["contracts"] * r["risk_per_contract"] > r["room"] + TOL]
    p_over = [r for r in prows if r.get("contracts") and r["contracts"] * r["risk_per_contract"] > r["room"] + TOL]
    paid_from = {(j, int(f.index)): int(f.activation_day) + 1 + int(f.first_payout_day)
                 for j, p in enumerate(on.paths) for f in p.funded if int(f.first_payout_day) >= 0}
    phases = Counter("combine" if r["kind"] == "combine" else
                     "paid" if int(r["day"]) > paid_from.get((r["lane"], int(r["index"])), 10 ** 9) else "funded"
                     for r in rows)
    if over:
        problems.append(f"#18: {len(over)} trades over their room")
    if not p_over:
        problems.append("#18's control: the planted run (no funded room cap) put no trade over its room")
    # #9: no fill failure from a crumb, the crumbs counted out of room
    ff = [e for e in logs if e.get("law") == "fill_fail"]
    crumbs = [e for e in logs if (e.get("acct") or ("?",))[0] == "funded" and float(e["room"]) < conv.crumb_room - TOL]
    oor = [int(getattr(p, CC.FUNDED_OUT_OF_ROOM)) for p in on.paths]
    p_ff = [e for e in plogs if e.get("law") == "fill_fail" and float(e["room"]) < conv.crumb_room]
    if ff or crumbs:
        problems.append(f"#9: {len(ff)} fill failures, {len(crumbs)} funded trades routed under the crumb's room")
    if sum(oor) == 0:
        problems.append("#9: no funded account counted out of room")
    if not p_ff:
        problems.append("#9's control: the planted run had no crumb's fill failure")
    ended = sum(1 for p in on.paths for f in p.funded if f.abandoned and f.closed)
    if ended < sum(oor):
        problems.append(f"#9: {sum(oor)} counted out of room, {ended} funded records closed by the trader")
    # #8: whole ticks; the minimum target; the need met exactly or by under one tick
    cut = [e for e in logs if e.get("G_whole") is not None]
    frac_g = [e for e in cut if not _whole(e["G"]) or int(round(e["G"])) != int(e["G_whole"])]
    under = [e for e in cut if int(e["G_whole"]) < conv.min_target_ticks]
    unmet, over_tick, corner = [], [], 0
    for e in cut:
        if e.get("need_kind") == "consistency":
            if float(e["need"]) > float(e["need_asked"]) + TOL:
                unmet.append(e)
            continue
        gap = float(e["need"]) - float(e["need_asked"])
        if gap < -TOL:
            unmet.append(e)
        elif gap >= float(e["d"]) - TOL:
            if e.get("min_target_corner") and int(e["G_whole"]) == conv.min_target_ticks:
                corner += 1                                   # the declared corner: the fewest contracts at the floor
            else:
                over_tick.append(e)
    floor_cut = [e for e in logs if e.get("L_whole") is not None]
    frac_l = [e for e in floor_cut if not _whole(e.get("L_ticks")) or int(round(e["L_ticks"])) != int(e["L_whole"])
              or float(e["room_placed"]) > float(e["room"]) + TOL]
    scaled = [e for e in cut if e.get("need_scaled")]
    bad_scaled = [e for e in scaled if not int(e["contracts_asked"]) > 0]
    if frac_g or under or unmet or over_tick or frac_l or bad_scaled:
        problems.append(f"#8: fractional G {len(frac_g)}, under the floor {len(under)}, need unmet {len(unmet)}, "
                        f"over a tick {len(over_tick)}, floor-cut off a tick {len(frac_l)}, scaled {len(bad_scaled)}")
    if not (cut and floor_cut and scaled):
        problems.append(f"#8: the toy met no cut ({len(cut)}), floor cut ({len(floor_cut)}) or scaled count "
                        f"({len(scaled)}): the checks have no case")
    p_cap = [e for e in ulogs if e.get("need") is not None and math.isfinite(float(e["need"])) and float(e["need"]) > 0
             and e.get("law") in ("race", "walk", "move") and not _whole(e.get("G"))]
    p_l = [e for e in ulogs if e.get("L_ticks") is not None and not _whole(e["L_ticks"])]
    if not (p_cap or p_l):
        problems.append("#8's control: the planted run (placeable off) placed no fractional level")
    # the ledger agrees with the race on a scaled trade's contracts
    led = {(r["lane"], int(r["historical_day"]), int(r["trade_index"]), r["kind"], int(r["index"])): r for r in rows}
    mism = 0
    for j, lg in enumerate(on.logs):
        for e in lg:
            if e.get("need_scaled"):
                r = led.get((j, int(e["i"]) - start, int(e["j"]), e["acct"][0], int(e["acct"][1])))
                if r is None or int(r["contracts"]) >= int(e["contracts_asked"]):
                    mism += 1
    if mism:
        problems.append(f"#8: {mism} scaled trades whose ledger row keeps the asked contracts")
    counts = {"trades": len(rows), "phases": dict(phases), "planted_over_room": len(p_over), "out_of_room": oor,
              "planted_crumb_fill_fail": len(p_ff), "need_cut": len(cut), "scaled": len(scaled), "corner": corner,
              "floor_cut": len(floor_cut), "planted_fractional": len(p_cap) + len(p_l),
              "need_kinds": dict(Counter(e.get("need_kind") for e in cut))}
    return {"ok": not problems, "problems": problems, "counts": counts}


# ------------------------------------------------------------------------------------------------ #10: the seat


def seat() -> dict:
    problems: list[str] = []
    out = {}
    for sw in CC.SEAT_FREES:
        prep = Q282.prep_of(_job(_decl(seat_frees=sw), A6=1))
        if prep.args["draws"]["protocol"].params.get("seat_frees") != sw:
            problems.append(f"{sw}: the protocol carries {prep.args['draws']['protocol'].params}")
        rec = _sim(prep)
        same, nxt, traded_next = 0, 0, 0
        for j, p in enumerate(rec.paths):
            fs = sorted(p.funded, key=lambda f: f.index)
            rows = [r for r in (getattr(p, "trades", None) or []) if r["kind"] == "funded"]
            for a, b in zip(fs, fs[1:]):
                if a.ended_on is None:
                    continue
                if b.activation_day == a.ended_on:
                    same += 1
                    if any(int(r["index"]) == b.index and int(r["day"]) == b.activation_day + 1 for r in rows):
                        traded_next += 1
                elif b.activation_day == a.ended_on + 1:
                    nxt += 1
        out[sw] = {"same_evening": same, "next_session": nxt, "traded_next_session": traded_next}
    if out["same_evening"]["same_evening"] == 0 or out["same_evening"]["traded_next_session"] == 0:
        problems.append(f"same_evening: no funded ending followed that evening by a pass trading next session {out}")
    if out["next_session"]["same_evening"] != 0:
        problems.append(f"next_session (the fallback): a seat freed the same evening {out}")
    try:
        _decl(seat_frees="tomorrow")
        problems.append("an undeclared seat switch was not refused")
    except CC.ConventionRefused:
        pass
    return {"ok": not problems, "problems": problems, "counts": out}


# ------------------------------------------------------------------------------------------------ #11: half-days


class _HoldRule:
    """A news rule's stand-in: no window of its own, the hold rule set (`combined_news.NewsRule.apply`'s flag)."""

    IS_NEWS_RULE = True

    def apply(self, ctx, windows=()):
        return dataclasses.replace(ctx, hold=True)


class _Inner:
    def __init__(self, days):
        self.days, self.news_rule = tuple(days), _HoldRule()

    def __call__(self, i):
        return ()


def _half_cal(cal, d: date, close: str, *, defect: bool = False):
    row = {"date": d.isoformat(), "kind": "data_defect_candidate" if defect else "early_close",
           "close_ct": "" if defect else close, "source": "store: bars 17:00-12:14 CT (as scheduled)"}
    return dataclasses.replace(cal, calendar={**cal.calendar, d: row}, early_end=frozenset({*cal.early_end, d}))


def halfday() -> dict:
    problems: list[str] = []
    w = RC.world()
    hist, cal0, kinds = w["hist"], w["cal"], w["kinds"]
    j = _job()
    plain = RN.prepare(j, hist, cal=cal0, day_kinds=kinds, news_windows=_Inner(hist.days),
                       fee_for_stop=lambda s: Q282.RW.FEE, tick_value=Q282.RW.TICK_VALUE,
                       market_entry_ticks=Q282.RW.ENTRY_TICKS)
    traded = Counter(str(x) for x in plain.table.trades["date"])
    d_iso = max(traded, key=lambda x: (traded[x], x))          # the toy's busiest day: every session trades
    d = date.fromisoformat(d_iso)
    close = "12:15"
    flat = DC.slot_of(close) - CC.EARLY_CLOSE_LEAD
    cal = _half_cal(cal0, d, close)
    rows_before = int(traded[d_iso])
    tables = {}
    for name, nw in (("void", _Inner(hist.days)), ("half", CC.HalfDayWindows(_Inner(hist.days), {d_iso: DC.slot_of(close)}))):
        t = SR.build(j.route, hist, cal=cal, day_kinds=kinds, news_windows=nw, fee_for_stop=lambda s: Q282.RW.FEE,
                     tick_value=Q282.RW.TICK_VALUE, market_entry_ticks=Q282.RW.ENTRY_TICKS)
        tables[name] = t
    on_d = {k: t.trades[t.trades["date"].astype(str) == d_iso] for k, t in tables.items()}
    aux_d = {k: t.aux[t.aux["date"].astype(str) == d_iso] for k, t in tables.items()}
    if len(on_d["void"]):
        problems.append(f"without the half-days the early-close date traded {len(on_d['void'])} rows")
    if not len(on_d["half"]):
        problems.append("with the half-days the early-close date's early sessions did not trade")
    late_exit = [float(x) for x in on_d["half"]["exit_t"] if float(x) > flat + 1]
    late_entry = [float(x) for x in on_d["half"]["entry_t"] if float(x) >= flat]
    limits = sorted({int(x) for x in aux_d["half"]["time_limit"]}) if len(aux_d["half"]) else []
    if late_exit or late_entry or any(x > flat for x in limits):
        problems.append(f"a position past the flat time: exits {late_exit[:3]}, entries {late_entry[:3]}, "
                        f"walk ends {limits}")
    win = j.route.windows_on(d)
    late_sessions = sorted(n for n, (a, b) in win.items() if b >= flat)
    comp = sorted(set(str(x) for x in aux_d["half"]["component"])) if len(aux_d["half"]) else []
    if any(c in late_sessions for c in comp):
        problems.append(f"a session ending after the flat time traded: {comp} (late {late_sessions})")
    if not late_sessions:
        problems.append("the toy's slots hold no session past the flat time: the late-session check has no case")
    other = {k: t.trades[t.trades["date"].astype(str) != d_iso] for k, t in tables.items()}
    if not other["void"].reset_index(drop=True).equals(other["half"].reset_index(drop=True)):
        problems.append("the half-days changed another date's trades")
    # the walk: under the hold rule the early close still ends it; an order live inside the window is refused
    ctx = CC.HalfDayWindows(_Inner(hist.days), {d_iso: DC.slot_of(close)}).half_day_context(
        dataclasses.replace(DC.day_context(cal, "NQ", d, 0), hold=True), None, cal, d)
    er = T.rules_for(flat - 60, ctx, T.JOURNEY)
    off = T.Offer(source="p14", session=0, decision=flat + 5, sub=0, alert=flat + 5, live=flat + 5, entry=T.MARKET)
    kept, refused = T.admit([off], ctx)
    if ctx.void or er.walk_end != flat or er.flatten != "close" or kept or [w_ for _, w_ in refused] != ["early_close"]:
        problems.append(f"the walk at the early close: void {ctx.void}, end {er.walk_end} (flat {flat}), "
                        f"refused {refused}")
    if T.rules_for(flat - 60, dataclasses.replace(ctx, windows=()), T.JOURNEY) != T.JOURNEY:
        problems.append("the hold rule's walk changed without the early-close window")
    # a data defect stays void; an unverified date is not a half-day
    bad = _half_cal(cal0, d, close, defect=True)
    ctx2 = CC.HalfDayWindows(_Inner(hist.days), {d_iso: DC.slot_of(close)}).half_day_context(
        DC.day_context(bad, "NQ", d, 0), None, bad, d)
    if not ctx2.void:
        problems.append("a data-defect date was admitted")
    rows = [{"date": "2021-11-26", "kind": "early_close", "close_ct": "12:15", "source": "store: x (as scheduled)"},
            {"date": "2021-12-24", "kind": "early_close", "close_ct": "12:15", "source": "store: ended 11:00"},
            {"date": "2021-04-02", "kind": "data_defect_candidate", "close_ct": "", "source": "(as scheduled)"},
            {"date": "2024-07-03", "kind": "early_close", "close_ct": "12:15", "source": "(as scheduled)"}]
    got = CC.verified_half_days(rows)
    if got != {"2021-11-26": DC.slot_of("12:15")}:
        problems.append(f"the verified list: {got}")
    real = CC.verified_half_days()
    if not real or max(real) > CC.LAST_READ or any(v != DC.slot_of("12:00") and v != DC.slot_of("12:15")
                                                   and v != DC.slot_of("08:15") for v in real.values()):
        problems.append(f"the calendar's verified half-days: {len(real)}, {sorted(set(real.values()))}")
    return {"ok": not problems, "problems": problems,
            "counts": {"date_rows_full_day": rows_before, "half_rows": int(len(on_d["half"])),
                       "late_sessions": late_sessions, "traded_components": comp, "verified_half_days": len(real)}}


# ------------------------------------------------------------------------------------------------ #13: the regime


def _bdays(first: str, last: str) -> list[str]:
    d, e, out = date.fromisoformat(first), date.fromisoformat(last), []
    while d <= e:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


@dataclasses.dataclass(frozen=True)
class _Blk:
    risk_per_contract: object


def regime() -> dict:
    from propedge.campaign.sizing import size_trade

    problems: list[str] = []
    days = _bdays("2020-01-02", "2020-03-31") + _bdays("2023-09-01", "2023-12-29")
    n = len(days)
    lvl = np.array([50.0 if x < "2021" else 100.0 for x in days])
    trail = {"ny": lvl.copy(), "london": lvl.copy() * 0.8}
    s = CC.regime_scale(trail, ["ny"], days)
    ref_rows = [i for i, x in enumerate(days) if CC.REF_FIRST <= x <= CC.REF_LAST]
    if not np.allclose(s[ref_rows[-1]], 1.0) or abs(CC.reference_level(trail, ["ny"], days) - 100.0) > TOL:
        problems.append(f"s_d on the reference quarter's own level: {s[ref_rows[-1]]}")
    k = 30                                                  # a 2020 day well inside its own level
    if not abs(s[k] - 2.0) <= TOL:
        problems.append(f"a 2020 day at half the reference level: s = {s[k]}")
    # shift invariance: the levels to day d read nothing after d
    cut = 40
    t2 = {key: v.copy() for key, v in trail.items()}
    t2["ny"][cut + 1:] *= 3.0
    a, b = CC.day_levels(trail, ["ny"], days), CC.day_levels(t2, ["ny"], days)
    if not np.array_equal(a[:cut + 1], b[:cut + 1]) or np.array_equal(a, b):
        problems.append("the level at day d read a later day (or the planted change moved nothing)")
    # the 2020 funded opening: capped before (the funded tier's 20 micros), its ask at the scaled level
    ask, cap, rpc = 1000.0, 20, 50 * 0.5                    # a 50-tick stop, a micro's half-dollar tick
    before = size_trade(ask, rpc, cap)
    after = size_trade(ask, rpc * float(s[k]), cap)
    if not (before.at_cap and before.realised_risk < ask - TOL):
        problems.append(f"the unscaled opening is not capped: {before}")
    if not (after.realised_risk >= ask - TOL):
        problems.append(f"the scaled opening does not reach its ask: {before.realised_risk} -> {after.realised_risk}")
    fee = 0.62
    r_before = fee * before.contracts / before.realised_risk
    r_after = fee * after.contracts / after.realised_risk
    if not r_after < r_before - TOL:
        problems.append(f"the fee in R did not fall: {r_before} -> {r_after}")
    blocks = [_Blk(np.array([rpc, rpc * 2])) for _ in range(3)]
    sb = CC.scale_blocks(blocks, [1.0, 2.0, 0.5])
    if not (np.allclose(sb[1].risk_per_contract, [rpc * 2, rpc * 4]) and np.allclose(sb[2].risk_per_contract,
                                                                                     [rpc / 2, rpc])
            and np.allclose(sb[0].risk_per_contract, blocks[0].risk_per_contract)):
        problems.append("scale_blocks")
    refused = {}
    for name, fn in (("late_day", lambda: CC.regime_scale(trail, ["ny"], days + ["2024-01-02"])),
                     ("no_reference", lambda: CC.reference_level(trail, ["ny"], days[:20])),
                     ("regime_unplaced", lambda: CC.declared(placeable=False))):
        try:
            fn()
            refused[name] = False
        except CC.ConventionRefused:
            refused[name] = True
    if not all(refused.values()):
        problems.append(f"not refused: {refused}")
    return {"ok": not problems, "problems": problems, "counts": {"days": n, "s_2020": float(s[k]),
                                                                  "risk": [before.realised_risk, after.realised_risk]}}


# ------------------------------------------------------------------------------------------------ E-429: the split


def _rdc():
    import survey_reading_child as RDC

    return RDC


def mechanics() -> dict:
    """E-429 (A)/(B): a baseline's conventions are the design's mechanics alone (the same `mechanics_key`, the policy
    off); the baseline-scope race places whole ticks without the cost floor's contract scaling (the design scope's
    control scales); `mechanics_job` changes a toy baseline's job in the mechanics' keys only, its dates, blocks' days
    and facts' keys (the coin's) unchanged, and under #13 scales its blocks and facts by the world's day scale;
    `baseline_problems` passes it and catches each planted unpaired job."""
    from extended import combined_baselines as CB

    problems: list[str] = []
    d = _decl()
    m = d.mechanics()
    if m.mechanics_key() != d.mechanics_key() or (m.margin, m.room_cap_funded, m.scope) != (0.0, False, "mechanics"):
        problems.append(f"mechanics(): {m}")
    refused = {}
    for name, fn in (("mechanics_with_margin", lambda: dataclasses.replace(m, margin=0.005)),
                     ("mechanics_with_room_cap", lambda: dataclasses.replace(m, room_cap_funded=True)),
                     ("unknown_scope", lambda: dataclasses.replace(d, scope="baseline"))):
        try:
            fn()
            refused[name] = False
        except CC.ConventionRefused:
            refused[name] = True
    if not all(refused.values()):
        problems.append(f"not refused: {refused}")
    # the race: the baseline scope against the design scope on the same toy job
    jm, jd = _job(m), _job(d)
    reg_sizing = _job(None).args["draws"]["sizing"]
    if getattr(jm.args["path"].get("combine_account_cls"), "Q304_MARGIN", None) is not None \
            or jm.args["draws"]["sizing"] != reg_sizing or jd.args["draws"]["sizing"] == reg_sizing:
        problems.append("the mechanics' job carries the margin or the funded room cap (or the design's lacks it)")
    lm, ld = _logs(_sim(Q282.prep_of(jm))), _logs(_sim(Q282.prep_of(jd)))
    cut = [e for e in lm if e.get("G_whole") is not None]
    frac = [e for e in cut if not _whole(e["G"]) or int(round(e["G"])) != int(e["G_whole"])]
    scaled = [e for e in lm if e.get("need_scaled") or e.get("min_target_corner")]
    under = [e for e in cut if int(e["G_whole"]) < m.min_target_ticks]
    unmet = [e for e in cut if e.get("need_kind") != "consistency"
             and not (-TOL <= float(e["need"]) - float(e["need_asked"]) < float(e["d"]) - TOL)]
    l_whole = [e for e in lm if e.get("L_whole") is not None]
    d_scaled = [e for e in ld if e.get("need_scaled")]
    if frac or scaled or unmet:
        problems.append(f"the baseline scope's race: fractional {len(frac)}, scaled {len(scaled)}, unmet {len(unmet)}")
    if not (cut and under and l_whole):
        problems.append(f"the baseline scope met no cut ({len(cut)}), no cut under the floor ({len(under)}) or no "
                        f"floor-cut level ({len(l_whole)}): its checks have no case")
    if not d_scaled:
        problems.append("the design scope's control scaled no contracts")
    # mechanics_job on a toy re-read baseline
    RDC = _rdc()
    w = RDC.world()
    job = w.baselines["p14"]
    jb = CC.mechanics_job(job, d)
    diff = set(CB.job_diff(job.args, jb.args))
    allowed = {"path.payout_timing", "path.funded_account_cls", "draws.protocol.params.seat_frees"}
    other = sorted(k for k in diff if k not in allowed and not k.startswith(CC.KEY))
    if other or not {"path.payout_timing", "draws.protocol.params.seat_frees"} <= diff:
        problems.append(f"mechanics_job changed {sorted(diff)}")
    if jb.blocks is not job.blocks or jb.facts is not job.facts or tuple(jb.dates) != tuple(job.dates):
        problems.append("mechanics_job moved the blocks, the facts or the dates with the regime off")
    by_date = {str(x)[:10]: 2.0 for x in job.dates}
    dr = _decl(regime=True)
    js = CC.mechanics_job(job, dr, by_date)
    rpc0 = [np.asarray(b.risk_per_contract, float) for b in job.blocks if b.risk_per_contract is not None]
    rpc1 = [np.asarray(b.risk_per_contract, float) for b in js.blocks if b.risk_per_contract is not None]
    if not (all(np.allclose(b, 2.0 * a) for a, b in zip(rpc0, rpc1)) and set(js.facts) == set(job.facts)
            and all(abs(js.facts[k].tick_value - 2.0 * job.facts[k].tick_value) < TOL for k in job.facts)):
        problems.append("mechanics_job under #13 did not scale the blocks and facts by the day's scale")
    refused["half_days_on_a_baseline"] = _refuses(lambda: CC.mechanics_job(job, _decl(half_days=True)),
                                                  CC.ConventionRefused)
    if not refused["half_days_on_a_baseline"]:
        problems.append("#11 on a re-read baseline was not refused")
    if CC.baseline_problems(dr, None, js.args, js.dates, by_date) or CC.baseline_problems(d, None, jb.args, jb.dates,
                                                                                            None):
        problems.append("a paired baseline was flagged")
    planted = {
        "seat next_session": CC.mechanics_job(job, _decl(seat_frees="next_session")).args,
        "the design's policy": {**CC.apply(job.args, d), },
        "no conventions (a design-only mechanic)": job.args,
        "another scale": CC.mechanics_job(job, dr, {k: 3.0 for k in by_date}).args,
    }
    caught = {k: bool(CC.baseline_problems(dr if k == "another scale" else d, None, a, job.dates,
                                           by_date if k == "another scale" else None))
              for k, a in planted.items()}
    if not all(caught.values()):
        problems.append(f"a planted unpaired baseline was not caught: {caught}")
    return {"ok": not problems, "problems": problems, "refused": refused, "caught": caught,
            "counts": {"cut": len(cut), "under_floor": len(under), "floor_cut": len(l_whole),
                       "design_scaled": len(d_scaled), "diff": sorted(diff)}}


def scaled() -> dict:
    """#13 on the toy journey: the prepared job's blocks and facts at the day's scale (`scale_prepared`); every trade
    sized on the scaled risk a micro; the fee in R lower at s = 2 than at s = 1 on the same coin; the out-of-room
    threshold read at the session's scale (more evaluations end out of room at s = 3); A17 reads its stop in whole
    ticks at the scaled tick; a regime-on job without its scale, and a scale without the regime, refused."""
    from extended import survey_parts as SP

    problems: list[str] = []
    dr = _decl(regime=True)
    prep = Q282.prep_of(_job(dr))
    runs = {}
    for k in (1.0, 2.0, 3.0):
        p2 = CC.scale_prepared(prep, {str(x)[:10]: k for x in prep.dates})
        runs[k] = (p2, _sim(p2))
    rows = {k: _rows(r) for k, (_, r) in runs.items()}
    logs = {k: _logs(r) for k, (_, r) in runs.items()}
    bad_rpc = [r for r in rows[2.0] if r.get("risk_per_contract") is not None and r.get("contracts")
               and not any(abs(float(r["risk_per_contract"]) - 2.0 * float(x)) < TOL
                           for x in np.asarray(prep.blocks[int(r["historical_day"]) + RC.window(prep)[0]]
                                               .risk_per_contract, float))]

    def fee_r(rs):
        v = [float(r["fee"]) / float(r["realised_risk"]) for r in rs if r.get("fee") and r.get("realised_risk")]
        return float(np.mean(v)) if v else float("nan")

    f1, f2 = fee_r(rows[1.0]), fee_r(rows[2.0])
    if bad_rpc:
        problems.append(f"{len(bad_rpc)} trades not sized on the scaled risk a micro")
    if not (math.isfinite(f1) and math.isfinite(f2) and f2 < f1 - TOL):
        problems.append(f"the fee in R did not fall: {f1} -> {f2}")
    oor = {k: sum(int(getattr(p, "combines_out_of_room", 0) or 0) + int(getattr(p, CC.FUNDED_OUT_OF_ROOM, 0) or 0)
                  for p in r.paths) for k, (_, r) in runs.items()}
    # the identity: at s = 1 on every day the scaled journey is the unscaled one, row for row
    plain = _rows(_sim(Q282.prep_of(_job(_decl()))))
    if [sorted((k, repr(v)) for k, v in r.items()) for r in plain] != \
            [sorted((k, repr(v)) for k, v in r.items()) for r in rows[1.0]]:
        problems.append("the journey at s = 1 is not the unscaled journey")
    # the thresholds at the session's scale, on stand-ins (the toy's counts move with the whole path, not asserted):
    # D-318's least micro and #9's crumb room, a room between 1x and 3x each
    th = _thresholds(problems)
    # A17 under the scale
    j0 = _job(None)                                      # A17 is held by the space: set on the firm levers (q282's)
    d0 = Q282.design(RC.toy_space()[0], dll=DE.ELECTED, phase_w=PHASES, A3="cap")
    args, levers, prov = RN.job_args({**j0.route.firm_levers, "S2": d0["S2"], "A17": "floor_target"}, RC.base(),
                                     trades_per_day=1, phase_w=j0.route.phase_w, dll=d0.get(SP.DLL_KEY),
                                     a3_cap_one=True)
    j17 = dataclasses.replace(j0, args=CC.apply(args, dr), levers=levers, provenance=prov)
    if j17.args.get("state_sizing") is None:
        problems.append("the A17 job carries no state sizing")
    p17 = CC.scale_prepared(Q282.prep_of(j17), {str(x)[:10]: 2.0 for x in prep.dates})
    try:
        r17 = _rows(_sim(p17))
        a17 = len(r17)
    except Exception as e:  # noqa: BLE001
        a17 = f"refused: {e}"
        problems.append(f"A17 under the scale: {e}")
    refused = {}
    for name, fn in (("regime_without_scale", lambda: _sim(prep)),
                     ("scale_without_regime", lambda: _sim(dataclasses.replace(
                         prep, args={**dict(prep.args), CC.KEY: _decl(), CC.REGIME_KEY: np.ones(len(prep.blocks))}))),
                     ("scaled_twice", lambda: CC.scale_prepared(runs[2.0][0], {str(x)[:10]: 2.0 for x in prep.dates}))):
        try:
            fn()
            refused[name] = False
        except (CC.ConventionRefused, SRP.ReplayRefused):
            refused[name] = True
    if not all(refused.values()):
        problems.append(f"not refused: {refused}")
    return {"ok": not problems, "problems": problems, "refused": refused,
            "counts": {"trades": {str(k): len(v) for k, v in rows.items()}, "fee_r": [f1, f2],
                       "out_of_room": {str(k): v for k, v in oor.items()}, "a17_trades": a17, "thresholds": th}}


class _Stub:
    """`PlaceableRace`'s #13 reading on a stand-in race: the methods themselves, the state set by hand."""

    q304_scale_for = CC.PlaceableRace.q304_scale_for
    _block_of = CC.PlaceableRace._block_of
    q304_session = CC.PlaceableRace.q304_session
    out_of_room = CC.PlaceableRace.out_of_room


def _thresholds(problems: list[str]) -> dict:
    from propedge.campaign.lockstep import FundedAccount

    least = 100.0
    base = NS(rule=NS(room_capped=lambda kind: True), kind="combine", _rpc=[[least]], _rr=1.0,
              _min_offered_rpc=lambda rr: least, relative_days=True, start_day=0,
              table=NS(historical_day=lambda t: int(t)))
    out = {}
    for s in (1.0, 3.0):
        r = _Stub()
        r._inner, r._scale, r._session_s = base, np.full(10, s), None
        r.q304_session(2)
        out[f"d318_{s}"] = bool(r.out_of_room(1000.0 + 2.0 * least, 1000.0))
    r = _Stub()
    r._inner, r._scale, r._session_s = base, np.full(10, 3.0), None
    out["d318_before_session_refused"] = _refuses(lambda: r.out_of_room(1000.0, 900.0), CC.ConventionRefused)
    conv = _decl(regime=True)
    Crumb = CC.crumb_class(FundedAccount, conv.crumb_room)
    rules = RC.base().rules
    pol = NS(trades_per_day=1, stop_day_on_win=False, stop_day_on_loss=False, payout_path="standard",
             payout_frac=1.0, keep_balance=0.0)
    for s in (1.0, 3.0):
        d = _Plain([])
        d.q304_scale_for = lambda rel, s=s: s
        a = Crumb(index=0, activation_day=0, draw=d, horizon_days=100, floor_start=-2000.0)
        a.B = a.F + 2.0 * conv.crumb_room
        a.trade_day(rules, pol, 1e9, 0, 1)
        out[f"crumb_{s}"] = bool(a.q304_out_of_room)
    want = {"d318_1.0": False, "d318_3.0": True, "d318_before_session_refused": True, "crumb_1.0": False,
            "crumb_3.0": True}
    if out != want:
        problems.append(f"the thresholds at the session's scale: {out}, want {want}")
    return out


def paired() -> dict:
    """E-429 on the combined runner (the toy world): the reader's re-read baselines carry the designs' mechanics --
    `expected_mechanics` read off a design's prepared job equals each baseline's, the same world scale on every day,
    the same coin (`world.coin`) -- and a planted unpaired baseline (the seat's fallback on the baselines alone) or a
    switch off the mechanics is refused before any arm is read; the world scale on a real world without the reference
    quarter refuses."""
    import combined_part2_child as P2
    from extended import combined_baselines as CB
    from extended import combined_engine as CE
    from extended import combined_survey as CV
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    problems: list[str] = []
    RDC = _rdc()
    rule, m3 = P2._news()
    w = RDC.world()
    sp = RDC._W["sp"]
    rn = P2._runner(w, rule, m3)
    spec = CV.load_spec(P2.DRAFT.read_bytes())
    rd = CE.EngineReader(rn, spec, CE.Scorer(None, None, None), base_design={}, gate=lambda v: None, gate_keys=(),
                         news_ctx=P2._toy_ctx())
    sched = SP.make_schedule()(RDC.toy(sp))
    prep = RD.prepared(rn, sched)
    want = CC.expected_mechanics(rn.conventions, rn.m3)
    got_design = CC.mechanics_of(prep.args)
    if got_design != want and not all(got_design[k] is want[k] or got_design[k] == want[k] for k in want):
        problems.append(f"the design's prepared job reads {got_design}, the runner's mechanics {want}")
    jobs = rd._paired(CB.survey_jobs(rn.world, rule=rule, m3=m3))
    for b, j in jobs.items():
        bad = CC.pairing_problems(prep.args, j.args, design_dates=prep.dates, baseline_dates=j.dates)
        if bad:
            problems.append(f"{b}: {bad}")
    sc = rn.regime_scale
    if sc is None or not rn.conventions.regime:
        problems.append("the regime scale is not on in the runner")
    coin = rn.world.coin()
    if coin != rn.world.coin():
        problems.append("the world's coin is not one field for every arm")
    refused = {}
    orig = rn.baseline_jobs
    try:
        rn.baseline_jobs = lambda js: {b: CC.mechanics_job(j, dataclasses.replace(rn.conventions,
                                                                                    seat_frees="next_session"), sc)
                                       for b, j in js.items()}
        refused["planted: the seat's fallback on the baselines alone"] = _refuses(
            lambda: rd._paired(CB.survey_jobs(rn.world, rule=rule, m3=m3)), CE.EngineRefused)
    finally:
        rn.baseline_jobs = orig
    sw = CC.BASELINE_CONVENTIONS
    try:
        CC.BASELINE_CONVENTIONS = "none"
        refused["the switch off the mechanics"] = _refuses(lambda: rn.baseline_jobs({}), CE.EngineRefused)
    finally:
        CC.BASELINE_CONVENTIONS = sw
    refused["a real world without the reference quarter"] = _refuses(
        lambda: CC.world_scale(dataclasses.replace(w, synthetic=False)), CC.ConventionRefused)
    if not all(refused.values()):
        problems.append(f"not refused: {refused}")
    return {"ok": not problems, "problems": problems, "refused": refused,
            "counts": {"baselines": sorted(jobs), "mechanics": {k: repr(v)[:80] for k, v in want.items()},
                       "scale_days": len(sc or {})}}


def _refuses(fn, exc) -> bool:
    try:
        fn()
    except exc:
        return True
    return False


SECTIONS = {"router": router, "margin": margin, "accounts": accounts, "journey": journey, "seat": seat,
            "halfday": halfday, "regime": regime, "mechanics": mechanics, "scaled": scaled, "paired": paired}


if __name__ == "__main__":
    name = sys.argv[1]
    try:
        out = SECTIONS[name]()
    except Exception as e:  # noqa: BLE001  (the parent reads the failure)
        import traceback

        out = {"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-3000:]}
    print(json.dumps(out, default=repr))

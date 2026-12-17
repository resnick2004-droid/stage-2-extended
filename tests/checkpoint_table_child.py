"""Q-306d's engine checks, run by `tests/test_checkpoint_table.py`, one section a process (the vendored tree goes on this
process's `sys.path`):

    python tests/checkpoint_table_child.py <repository root> <section>      # prints one JSON line last

No bar, no atlas, no result file. The draws are synthetic day blocks from a generator seeded by `SEED` (fixed here,
before any run); the rules are Stage 2's verified ledger.

Sections:
* `engine` -- the vendored engine (`lockstep.simulate_lockstep_path`, the rotation router, tier sizing with the room
  cap on both phases and headroom 1, the registered form) under a synthetic table holding every action kind the four
  solved tables use: a dollar ask at a state's R, the room-sized ask (the solve's sentinel), abandon, `max_trades` 0
  and collect. Held: every trade is read at its state's R (`rr_used` the leaf's R, its outcome the block's at that R);
  its contracts are the ask's whole micros under the cap and the room's (`sizing.TierSizedDraw._plain_size`); a
  room-sized trade takes the most whole micros the room carries under the cap; no trade at an abandon or no-trade
  state, each decided at least once, an abandoned evaluation ends; a collect trade is the draw's stretch at the
  smallest carried R reaching the shortfall to the winning-day minimum (reported beside: how many of them aim above
  the shortfall, where the solve's collect aims at it); and the payout -- at every eligible funded close the engine
  requests min(payout_max_frac_of_balance x B, the cap) when at least payout_min, and nothing otherwise.
* `sizing` -- the solve's brackets (`state_solve.StateCombineDP` / `StateFundedDP.bracket` on the tiny synthetic
  problem of `tests/state_solve_synthetic.py`) against the engine's own sizing (`TierSizedDraw._plain_size`, called on
  a draw holding one trade at the rung's risk a micro) at every state where the solve offers and trades the action:
  the dollar ask's contracts equal; the room-sized ask's engine contracts at least the solve's (the engine's room cut
  carries no stop-side cost), each state where they differ counted.
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
import traceback
from pathlib import Path

REPO = Path(sys.argv[1])
SECTION = sys.argv[2]
for _p in (str(REPO), str(REPO / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()
import numpy as np  # noqa: E402

from propedge.campaign.lockstep import ConductModel, simulate_lockstep_path  # noqa: E402
from propedge.campaign.protocols import Protocol  # noqa: E402
from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers  # noqa: E402
from propedge.campaign.shared_days import SharedDayDraws  # noqa: E402
from propedge.campaign.sizing import CURRENT_TIER, SizingRule, TierSizedDraw  # noqa: E402
from propedge.contract.adapter import rules_from_ledger  # noqa: E402
from propedge.outcomes.distribution import DayBlock  # noqa: E402

from extended import three_way_baseline as TB  # noqa: E402

#: the synthetic blocks' seed and the path seeds, fixed here before any run (Q-306d)
SEED = 30_604
RRS = (1.0, 2.0, 3.0)
RPC = 25.0                  # dollars a micro at the stop (50 ticks at $0.50)
SENTINEL = 100000.0         # the solve's room-sized ask (`config/state_solve_v1.yaml`, held equal by the test)
EPS = 1e-9


def blocks(n: int = 160) -> list[DayBlock]:
    """`n` days of two trades, each won at R with the driftless odds 1 / (1 + R) (one uniform a trade for every R)."""
    g = np.random.default_rng([SEED, 1])
    out = []
    for _ in range(n):
        u = g.random(2)
        r_by = {R: np.where(u < 1.0 / (1.0 + R), R, -1.0).astype(float) for R in RRS}
        et = 500.0 + 60.0 * np.arange(2, dtype=float)
        out.append(DayBlock(pnl=r_by[1.0] * 300.0, risked=np.full(2, 300.0), exit_reasons=("target", "target"),
                            risk_per_contract=np.full(2, RPC), entry_t=et, exit_t=et + 30.0, r_by_rr=r_by,
                            exit_by_rr={R: et + 30.0 for R in RRS}))
    return out


def table() -> RiskPolicy:
    """Every action kind of the solved tables: the evaluation a dollar ask at 2R from its start, the room-sized ask at
    3R below it, abandon further down; the funded account no trade (max_trades 0) near its floor, a dollar ask at 3R,
    a dollar ask at 1R, collect higher up; the paid phase a dollar ask at 2R."""
    combine = Tiers(on="balance", tiers=((-1e9, Leaf("combine abandon", 0.0, None, 0, True)),
                                         (-750.0, Leaf("combine room 3R", SENTINEL, 3.0, 1)),
                                         (-250.0, Leaf("combine $500 2R", 500.0, 2.0, 1))))
    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded none", 250.0, 1.0, 0)),
                                        (-1500.0, Leaf("funded $250 3R", 250.0, 3.0, 1)),
                                        (500.0, Leaf("funded $500 1R", 500.0, 1.0, 1)),
                                        (1000.0, Leaf("funded collect $250", 250.0, None, 1, False, "collect"))))
    return RiskPolicy(id="q306d_synthetic", root=Phase(combine=combine, funded=funded,
                                                       paid=Leaf("paid $250 2R", 250.0, 2.0, 1)))


def sizing_rule() -> SizingRule:
    """Tier sizing at headroom 1 with the room cap on both phases and no stand-aside share (the registered form the
    checkpoint's runner uses: `survey_runner.registered_sizing`, `combined_conventions.room_capped_sizing`)."""
    return dataclasses.replace(SizingRule.from_ledger(CURRENT_TIER, headroom_frac=1.0), room_cap=("combine", "funded"))


def _leaf(regime: str | None) -> str | None:
    return None if not regime else str(regime).split(" / ")[-1]


def section_engine() -> dict:
    probs: list[str] = []
    rules = rules_from_ledger()
    rule = sizing_rule()
    proto = Protocol(name="q306d", combine_rr=2.0, combine_risk=500.0, funded_rr=2.0, funded_risk=250.0,
                     trades_per_day=2, max_concurrent_accounts=3)
    bl = blocks()
    sd = SharedDayDraws({0: bl}, seed=SEED + 1, replay=True, protocol=proto, mode="rotation", flip=None, sizing=rule,
                        hold_to_own_exit=True)
    lp = simulate_lockstep_path(proto, seed=SEED + 2, horizon_days=len(bl) + 1, edge=0.0, rules=rules,
                                initial_bankroll=1e9, max_concurrent_accounts=3,
                                subscription=float(rules.subscription), billing_days=int(rules.billing_days),
                                activation=float(rules.activation), payout_lag_days=3, max_concurrent_combines=3,
                                max_total_accounts=3, conduct=ConductModel(rtp=False, enforcement_p=0.0),
                                combine_max_days=2000, funded_horizon_days=100_000, record_days=True,
                                record_trades=True, risk_policy=table(), **sd.lockstep_kwargs())
    kinds = {"dollar": 0, "room_sized": 0, "collect": 0}
    collect_above = 0
    for t in lp.trades:
        leaf = _leaf(t["regime"])
        where = f"day {t['day']} {t['kind']}-{t['index']} ({leaf})"
        if t["policy_abandon"] or t["policy_max_trades"] == 0:
            probs.append(f"{where}: a trade at a state that takes none")
            continue
        rpc, room, cap = float(t["risk_per_contract"]), float(t["room"]), int(t["cap_micros"])
        n = min(int(math.floor(float(t["policy_risk"]) / rpc)), cap)
        n = min(n, int(math.floor(max(room, 0.0) / rpc + EPS)))
        if int(t["contracts"]) != n:
            probs.append(f"{where}: {t['contracts']} contracts, the ask's whole micros under the cap and room {n}")
        if t["policy_source"] == "collect":
            kinds["collect"] += 1
            need_r = float(t["need"]) / float(t["realised_risk"])
            want = min(R for R in RRS if R >= need_r - EPS)
            if t["policy_rr"] is not None or not t.get("stretch") or abs(float(t["rr_used"]) - want) > EPS:
                probs.append(f"{where}: a collect trade not the stretch at the smallest R reaching the shortfall")
            collect_above += int(want * float(t["realised_risk"]) > float(t["need"]) + EPS)
            continue
        kinds["room_sized" if abs(float(t["policy_risk"]) - SENTINEL) < EPS else "dollar"] += 1
        R = float(t["policy_rr"])
        if abs(float(t["rr_used"]) - R) > EPS or abs(float(t["rr"]) - R) > EPS:
            probs.append(f"{where}: read at R {t['rr_used']}, its state's R {R}")
        h, j = int(t["historical_day"]), int(t["trade_index"])
        if not t["at_need"] and abs(float(t["u"]) - float(bl[h].r_by_rr[R][j])) > EPS:
            probs.append(f"{where}: its outcome is not the block's at R {R}")
        if abs(float(t["policy_risk"]) - SENTINEL) < EPS and int(t["contracts"]) != min(cap, int(math.floor(room / rpc + EPS))):
            probs.append(f"{where}: the room-sized ask is not the room's whole micros under the cap")
    decided = {}
    for r in lp.account_days:
        decided[_leaf(r["regime"])] = decided.get(_leaf(r["regime"]), 0) + 1
    if not decided.get("funded none"):
        probs.append("the no-trade state was never decided (the check would be vacuous)")
    if any(_leaf(t["regime"]) == "funded none" for t in lp.trades):
        probs.append("a trade at the no-trade state")
    for k, v in kinds.items():
        if not v:
            probs.append(f"no {k} trade was taken (the check would be vacuous)")
    # abandon (D-334: taken at the close whose state the table abandons): every evaluation ended by the policy stands
    # at an abandon leaf, and none ended otherwise does
    pol = table()
    abandoned = 0
    for c in lp.combines:
        st = {"phase": "combine", "balance": float(c.balance), "cushion": float(c.balance) - float(c.floor),
              "cushion_frac": (float(c.balance) - float(c.floor)) / 2000.0, "days_in_state": 0, "win_days": 0,
              "line_gap": 1e12, "request_day": 0}
        at = bool(pol.decide(st).abandon)
        if bool(c.abandoned_by_policy) != (at and not (c.passed or c.failed or c.unresolved)):
            probs.append(f"combine {c.index}: abandoned {c.abandoned_by_policy}, its closing state's leaf abandon {at}")
        abandoned += int(bool(c.abandoned_by_policy))
    if not abandoned:
        probs.append("no evaluation was abandoned (the check would be vacuous)")
    # the payout: at every eligible funded close the request is the base's, taken when at least the minimum
    frac, cap_, pmin = (float(rules.payout_max_frac_of_balance), float(rules.std_cap), float(rules.payout_min))
    eligible = requested = 0
    for r in lp.account_days:
        if r["kind"] != "funded" or r["state"] in ("closed",):
            continue
        req = float(r["requested"] or 0.0)
        b_close = float(r["balance"]) + req
        base = min(frac * b_close, cap_)
        if r["eligible"] and base >= pmin - EPS:
            eligible += 1
            requested += int(req > 0)
            if abs(req - base) > 0.005:
                probs.append(f"day {r['day']} funded-{r['index']}: requested {req}, the base {base}")
        elif req > 0:
            probs.append(f"day {r['day']} funded-{r['index']}: a request at a close the rule does not pay")
    if not eligible:
        probs.append("no eligible close (the payout check would be vacuous)")
    # positive controls (computed from the ledger, not from the checks above): every strategy trade's state R moved
    # by half an R is caught at every trade; a payout at half the base is caught at every eligible close that paid
    planted_r = sum(1 for t in lp.trades if t["policy_source"] != "collect"
                    and abs(float(t["rr_used"]) - (float(t["policy_rr"]) + 0.5)) > EPS)
    strategy = sum(1 for t in lp.trades if t["policy_source"] != "collect")
    planted_pay = sum(1 for r in lp.account_days if r["kind"] == "funded" and float(r["requested"] or 0.0) > 0
                      and abs(float(r["requested"]) - 0.5 * min(frac * (float(r["balance"]) + float(r["requested"])),
                                                                 cap_)) > 0.005)
    if planted_r != strategy or planted_pay != requested:
        probs.append(f"a positive control did not bite: R {planted_r} of {strategy}, payout {planted_pay} of "
                     f"{requested}")
    return {"problems": probs, "trades": len(lp.trades), "kinds": kinds, "decided": decided,
            "combines_abandoned": abandoned, "collect_aiming_above_the_shortfall": collect_above,
            "eligible_closes": eligible, "requested_closes": requested,
            "controls": {"planted_r_caught": planted_r, "planted_payout_caught": planted_pay}}


def section_sizing() -> dict:
    import state_solve_synthetic as SSS

    probs: list[str] = []
    rule = sizing_rule()
    c, f = SSS.tables(SSS.tiny_problem())
    out: dict = {}
    for kind, dpo in (("combine", c), ("funded", f)):
        spec = dpo._spec
        caps = (np.full(dpo.nS, float(spec.combine_cap)) if kind == "combine" else dpo.rungs.funded_cap(dpo.B))
        cmp = {"dollar": [0, 0], "room_sized": [0, 0]}         # [states compared, engine contracts differ]
        more = missed = 0                                     # missed: the positive control's misses
        # Q-306d round 2: the walker's table mode sizes a room-sized ask by `table_room_n` (the solve's n_room at the
        # stop side's cost a micro, under the engine's count): [states compared, differ from the solve's], and the
        # control (a solve count planted one higher matched)
        walker = [0, 0]
        walker_missed = 0
        for a, (r, R) in enumerate(dpo.actions):
            if r <= 0 or (kind == "funded" and R == SSS.sp.COLLECT_R):
                continue
            room_sized = dpo.is_room_sized(r)
            for k in range(spec.K):
                br = dpo.bracket(r, R, k)
                on = dpo.allowed[a] & br["traded"]
                if not on.any():
                    continue
                rpc = float(spec.stop_ticks[k]) * float(spec.tv(k))
                d = object.__new__(TierSizedDraw)
                d.rule, d.kind, d.target_risk = rule, kind, float(r)
                d._rpc, d._fee = [np.array([rpc])], [None]
                unit = np.broadcast_to(np.asarray(br["unit"], float), dpo.room.shape)
                pairs = np.unique(np.stack([dpo.room[on], caps[on], br["n"][on], unit[on]], axis=1), axis=0)
                for room, cap, n_solve, u in pairs:
                    s, why = d._plain_size(0, 0, float(room), int(cap))
                    n_eng = 0 if s is None else int(s["contracts"])
                    key = "room_sized" if room_sized else "dollar"
                    cmp[key][0] += 1
                    if room_sized:
                        n_tab = min(n_eng, TB.table_room_n(float(room), rpc, float(u) - rpc))
                        walker[0] += 1
                        walker_missed += int(n_tab == int(n_solve) + 1)
                        if n_tab != int(n_solve):
                            walker[1] += 1
                            probs.append(f"{kind} room-sized rung {k} room {room:g}: the walker's table mode sizes "
                                         f"{n_tab}, the solve {n_solve:g}")
                    missed += int(not room_sized and n_eng == int(n_solve) + 1)   # a solve count planted one higher
                    if n_eng != int(n_solve):
                        cmp[key][1] += 1
                        if not room_sized:
                            probs.append(f"{kind} ({r:g}, {R:g}) rung {k} room {room:g}: the engine sizes {n_eng}, "
                                         f"the solve {n_solve:g}")
                        elif n_eng < int(n_solve):
                            probs.append(f"{kind} room-sized rung {k} room {room:g}: the engine sizes {n_eng}, fewer "
                                         f"than the solve's {n_solve:g}")
                        else:
                            more += 1
        out[kind] = {"compared": cmp, "room_sized_engine_more": more, "planted_missed": missed,
                     "walker_room_sized": walker, "walker_planted_missed": walker_missed}
        if walker_missed:
            probs.append(f"{kind}: a solve count planted one micro higher matched the walker at {walker_missed} states")
        if missed:
            probs.append(f"{kind}: a solve count planted one micro higher matched the engine at {missed} states")
        if not cmp["dollar"][0]:
            probs.append(f"{kind}: no dollar ask compared (vacuous)")
    if not out["combine"]["compared"]["room_sized"][0]:
        probs.append("combine: no room-sized ask compared (vacuous)")
    return {"problems": probs, **out}


SECTIONS = {"engine": section_engine, "sizing": section_sizing}

if __name__ == "__main__":
    try:
        res = SECTIONS[SECTION]()
    except Exception:                                        # noqa: BLE001 -- reported, the test fails on it
        res = {"problems": [traceback.format_exc()[-3000:]]}
    print(json.dumps(res, default=str))

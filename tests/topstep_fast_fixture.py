"""Q-237 (E-319 (2)) step (a): the synthetic Topstep fixtures on which the vectorised prototype
(`extended/topstep_fast.py`) is compared with TB (`extended/three_way_baseline.py`, outcome "race") lane for lane and
its rate is measured. No bar, no result: every trade's facts and historical outcome are drawn from a numpy generator
seeded with the tests' issued seed (`three_way_seeds.issue("tests")`) and a fixed variant tuple written here.

Imported only by processes that have put the vendored engine on the path (`extended.use_vendored_stage2()`).

Variants (each a job TB takes as it takes a registered baseline's: blocks, the job's args, the trades' facts):
- `base` -- the Topstep base case as H3-D reads it: the protocol's fixed legs as a policy with each leg's R
  (`RiskPolicy.from_protocol(with_rr=True)`), need-aware and consistency-capped Combine exits, current-tier sizing
  with the fee re-priced at size (D-324), rotation with `can_take`, the strict rule (5 minutes) holding each position
  to its exit at its account's R; a large bankroll;
- `table` -- a state table (Phase / Tiers on cushion, win days and request day; a leaf with one trade, a no-trade
  leaf and an abandon leaf), the stand-aside and the room cap (D-318 out of room), the policy's inputs to the cent,
  two funded seats under four accounts in all (a pass waits in the hold queue);
- `tight` -- the base case on a bankroll that runs out: rebills refused (a Combine abandoned), purchases refused and
  ruin;
- `race` -- the base case with every fill after 13:00 CT and every kind a target or a stop: no move and no walk,
  only the race (the rate of the machinery without the walk's draws);
- `paths` -- the funded account's other branches: the Consistency payout path, a request between 4 and 5 PM CT (no
  request day left out), a keep balance and half the allowed request, sizing at the entry tier for life.
"""
from __future__ import annotations

import dataclasses
from typing import Any

import numpy as np

from propedge.campaign.lockstep import ConductModel
from propedge.campaign.payout_method import payout_method_terms
from propedge.campaign.protocols import Protocol
from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers
from propedge.campaign.sizing import SizingRule
from propedge.contract.adapter import rules_from_ledger
from propedge.contract.rules import load_rules
from propedge.outcomes.distribution import DayBlock

from extended import three_way_baseline as TB
from extended import three_way_seeds as S

SEED = S.issue("tests")
PART = S.PARTS["tests"]
#: this item's own generator words beside the tests' seed (a list key, no arithmetic on the seed). Every stream of
#: Q-237's tests is `default_rng([tests seed, FIXTURE_WORD, k])`, three words, k its own (E-323 m-4; held distinct across
#: the files by `tests/test_topstep_audit_scan.py`): k = 0 .. 4 the variants' trades (`_rng`), 5 .. 9 the variants'
#: sides (`_sides_rng`), 101 .. 102 `tests/test_topstep_fast.py`'s generators, 103 .. 105 `tests/test_topstep_kernel.py`'s,
#: 110 `tests/topstep_lever_checks.py`'s cents check (Q-238)
FIXTURE_WORD = 237
VARIANTS = ("base", "table", "tight", "race", "paths")
#: the stream index of each variant's sides (k above): the variant's index past the trades' streams
SIDES_STREAM = {v: 5 + i for i, v in enumerate(VARIANTS)}
N_DAYS = 300
RS = (1.5, 2.0, 3.0)
STOPS = (40, 60, 100, 150, 200)            # ticks
TICK = 0.5                                 # a micro's tick value (MNQ)
OPENS = TB.FV3_OPENS
LIMIT = 1330                               # 15:10 CT on the bar-end clock
FEES = (1.22, 3.78)                        # the fixture's round turns (a micro, a mini)
LOG_FEE = 0.74                             # the log's own fee a micro (re-priced by the draw at size)
E_T, XT_T, XS_T, XF_T = 0.5, 0.0, 1.0, 2.0


def _rng(variant: str) -> np.random.Generator:
    return np.random.default_rng([int(SEED), FIXTURE_WORD, VARIANTS.index(variant)])


def _sides_rng(variant: str) -> np.random.Generator:
    return np.random.default_rng([int(SEED), FIXTURE_WORD, SIDES_STREAM[variant]])


def blocks_and_facts(variant: str, n_days: int = N_DAYS, same_moment: bool = True, sides: str = "long",
                     distinct_alerts: bool = False) -> tuple[list, dict]:
    """The log's day blocks and every trade's facts: 1 to 4 trades a day at random fills (some before 13:00 CT, so a
    move bar before the limit: the move law; some after: the race or the walk by kind), random stops, kinds at every R,
    exits at every R, a few trades at one alert minute (two subs), a few outcomes left blank at an R (no outcome).
    `sides`: "long" (every trade +1, as before) or "mixed" (each trade +1 or -1 from the variant's own sides stream,
    for D-339's cross-account rule); `distinct_alerts`: no two trades of a day at one alert minute (each decision moved
    to one minute past the previous trade's when it would repeat it; still at or before its fill) -- routing without
    the strict rule never hands a lane a second rung of an alert. Neither draws from the trades' stream."""
    if distinct_alerts and same_moment:
        raise ValueError("distinct alerts need same_moment=False")
    srng = _sides_rng(variant) if sides == "mixed" else None
    if sides not in ("long", "mixed"):
        raise ValueError("sides is 'long' or 'mixed'")
    rng = _rng(variant)
    blocks, facts = [], {}
    for i in range(n_days):
        k = int(rng.integers(1, 5))
        fills = np.arange(1205, 1320, 5) if variant == "race" else np.arange(10, 1320, 5)
        et = np.sort(rng.choice(fills, size=k, replace=False)).astype(float)
        stops = rng.choice(STOPS, size=k)
        dec = [int(et[j]) - int(rng.integers(0, 6)) for j in range(k)]
        if k >= 2 and rng.random() < 0.15 and same_moment:     # two trades at one alert minute: subs 0 and 1
            dec[1] = dec[0]
            et[1] = et[0]
        if distinct_alerts:
            for j in range(1, k):
                if dec[j] <= dec[j - 1]:
                    dec[j] = dec[j - 1] + 1                   # fills 5 minutes apart: still at or before its fill
        r_by, ex_by, walked_by, kinds_by = {}, {}, {}, [dict() for _ in range(k)]
        be = [TB.move_bar(int(et[j])) for j in range(k)]
        for R in RS:
            Gs = [TB.target_ticks(R, int(stops[j])) for j in range(k)]
            kinds = []
            for j in range(k):
                has_move = be[j] is not None and int(et[j]) < be[j] < LIMIT
                kinds.append(str(rng.choice(list("ts" if variant == "race" else ("tsfb" if has_move else "tsf")))))
                kinds_by[j][R] = kinds[j]
            gross = np.array([{"t": Gs[j], "s": -float(stops[j]), "b": 0.0,
                               "f": float(np.round(rng.uniform(-stops[j] + 1, Gs[j] - 1)))}[kinds[j]]
                              for j in range(k)])
            ex_t = np.array([{"t": XT_T, "s": XS_T, "b": XS_T, "f": XF_T}[kinds[j]] for j in range(k)])
            r = (gross - E_T - ex_t) / stops - LOG_FEE / (stops * TICK)
            blank = rng.random(k) < 0.04                   # no outcome at this R (the room rule left it blank)
            r = np.where(blank, np.nan, r)
            r_by[R] = r
            ex_by[R] = np.minimum(et + rng.integers(1, 120, size=k), float(LIMIT))
            walked_by[R] = gross
        rpc = stops * TICK
        blocks.append(DayBlock(pnl=np.nan_to_num(r_by[2.0]) * 500.0, risked=np.full(k, 500.0),
                               exit_reasons=tuple("x" * k), risk_per_contract=rpc.astype(float),
                               mae=np.full(k, 150.0), entry_t=et, exit_t=ex_by[RS[0]].astype(float),
                               r_by_rr=r_by, mae_by_rr={R: np.full(k, 0.3) for R in RS}, fee=np.full(k, LOG_FEE),
                               sides=(np.ones(k) if srng is None else np.where(srng.random(k) < 0.5, 1.0, -1.0)),
                               exit_by_rr={R: v.astype(float) for R, v in ex_by.items()}))
        for j in range(k):
            ent = int(et[j])
            facts[(i, j)] = TB.TradeFacts(
                decision=dec[j], entry=ent, stop_ticks=int(stops[j]), tick_value=TICK, kinds=dict(kinds_by[j]),
                limit=LIMIT, sigma=float(rng.uniform(2.0, 8.0)), be_open=be[j], be_vendored=be[j],
                e_ticks=E_T, xt_ticks=XT_T, xs_ticks=XS_T, xf_ticks=XF_T, fee_per_contract=LOG_FEE,
                walked={R: float(walked_by[R][j]) for R in RS})
    return blocks, facts


def _table_policy() -> RiskPolicy:
    combine = Tiers(on="cushion", name="c", tiers=(
        (0.0, Leaf("c low", 300.0, 3.0, max_trades=1)),
        (600.0, Tiers(on="days_in_state", name="age", tiers=(
            (0.0, Leaf("c mid", 700.0, 2.0)),
            (60.0, Leaf("c old", 0.0, None, max_trades=0, abandon=True))))),
        (1600.0, Leaf("c high", 1200.0, 1.5))))
    funded = Tiers(on="request_day", name="req", tiers=(
        (0.0, Tiers(on="win_days", name="wd", tiers=(
            (0.0, Leaf("f base", 600.0, 2.0)),
            (3.0, Leaf("f near", 400.0, 3.0, max_trades=2))))),
        (1.0, Leaf("f request day", 400.0, 2.0, max_trades=0))))
    paid = Tiers(on="line_gap", name="gap", tiers=(
        (-1e12, Leaf("p under", 300.0, 1.5, max_trades=1)),
        (0.0, Leaf("p base", 500.0, 2.0))))
    return RiskPolicy(id="q237_table", root=Phase(combine=combine, funded=funded, paid=paid),
                      description="Q-237's synthetic state table (fixture only)")


def job(variant: str = "base", n_days: int = N_DAYS, *, rules: dict | None = None, path: dict | None = None,
        draws: dict | None = None, params: dict | None = None, sizing: dict | None = None, proto: dict | None = None,
        policy: Any = None, same_moment: bool = True, sides: str = "long",
        distinct_alerts: bool = False) -> tuple[list, dict, dict]:
    """(blocks, args, facts) for one variant -- `args` exactly as TB takes a job's ({"draws", "path", "seed"}). The
    keywords (step (b)'s branch fixtures) change the job before it is handed to both paths: `rules` (the ledger's
    fields), `path` and `draws` (the job's options), `params` and `proto` (the protocol's), `sizing` (the rule's
    fields), `policy` (a RiskPolicy, or a callable of the protocol), `same_moment` (False: no two trades at one alert
    minute, for routing without the strict rule), `sides` and `distinct_alerts` (`blocks_and_facts`)."""
    if variant not in VARIANTS:
        raise ValueError(f"variant is one of {VARIANTS}")
    blocks, facts = blocks_and_facts(variant, n_days, same_moment, sides, distinct_alerts)
    rules_over, path_over, draws_over = dict(rules or {}), dict(path or {}), dict(draws or {})
    sizing_over, policy_over = dict(sizing or {}), policy
    rules = rules_from_ledger()
    if rules_over:
        rules = dataclasses.replace(rules, **rules_over)
    prm: dict[str, Any] = {"need_aware_exits": True, "consistency_cap_exits": True}
    if variant == "table":
        prm["decision_inputs_cents"] = True
    prm.update(params or {})
    pay = (dict(payout_path="consistency", keep_balance=500.0, payout_frac=0.5) if variant == "paths" else {})
    pay.update(proto or {})
    pf = dict(name=f"q237_{variant}", combine_rr=1.5, combine_risk=1200.0, funded_rr=2.0, funded_risk=600.0,
              trades_per_day=4, max_concurrent_accounts=5, params=prm)
    pf.update(pay)
    proto = Protocol(**pf)
    lag = int(payout_method_terms("aeropay", ledger=load_rules()).lag_days)
    sizing = dataclasses.replace(SizingRule.from_ledger(), fee_schedule=FEES)
    policy = RiskPolicy.from_protocol(proto, with_rr=True)
    path: dict[str, Any] = dict(
        edge=0.0, rules=rules, initial_bankroll=1e9, max_concurrent_accounts=5,
        subscription=float(rules.subscription), billing_days=int(rules.billing_days),
        activation=float(rules.activation), payout_lag_days=lag, max_concurrent_combines=2,
        max_total_accounts=5, conduct=ConductModel(rtp=False, enforcement_p=0.0), combine_max_days=2000,
        funded_horizon_days=100_000, record_trades=True, risk_policy=policy)
    if variant == "table":
        sizing = dataclasses.replace(sizing, stand_aside=(("combine", 0.5, 25.0), ("funded", 0.4, 0.0)),
                                     room_cap=("combine", "funded"))
        path.update(risk_policy=_table_policy(), max_concurrent_accounts=2, max_total_accounts=4)
    if variant == "paths":
        from propedge.campaign.sizing import ENTRY_TIER
        from propedge.contract.payout_timing import REQUEST_4_TO_5PM

        sizing = dataclasses.replace(SizingRule.from_ledger(ENTRY_TIER), fee_schedule=FEES)
        path.update(payout_timing=REQUEST_4_TO_5PM)
    if variant == "tight":
        path.update(initial_bankroll=3.5 * float(rules.subscription) + float(rules.activation))
    if sizing_over:
        sizing = dataclasses.replace(sizing, **sizing_over)
    if policy_over is not None:
        path["risk_policy"] = policy_over(proto) if callable(policy_over) else policy_over
    path.update(path_over)
    d = {"protocol": proto, "mode": "rotation", "flip": None, "sizing": sizing, "route_able": True,
         "one_at_a_time": 5.0, "hold_to_own_exit": True}
    d.update(draws_over)
    args = {"draws": d, "path": path, "seed": int(SEED)}
    return blocks, args, facts


# ------------------------------------------------------------------------------------------------ step (b)'s branches


def _abandon_funded_policy(proto: Any) -> RiskPolicy:
    """The fixed legs with R, and a funded account abandoned (D-329) once it has been in its state 15 sessions."""
    funded = Tiers(on="days_in_state", name="age", tiers=(
        (0.0, Leaf("f", 600.0, 2.0)),
        (15.0, Leaf("f old", 0.0, None, max_trades=0, abandon=True))))
    return RiskPolicy(id="q237_abandon_funded", root=Phase(combine=Leaf("c", 1200.0, 1.5), funded=funded),
                      description="Q-237's funded abandon (fixture only)")


def _abandon_combine_policy(proto: Any) -> RiskPolicy:
    """A small-risk Combine abandoned (D-329) once it has been in its state 10 sessions; the funded leg fixed."""
    combine = Tiers(on="days_in_state", name="age", tiers=(
        (0.0, Leaf("c", 300.0, 1.5)),
        (10.0, Leaf("c old", 0.0, None, max_trades=0, abandon=True))))
    return RiskPolicy(id="q237_abandon_combine", root=Phase(combine=combine, funded=Leaf("f", 600.0, 2.0)),
                      description="Q-237's Combine abandon (fixture only)")


def _r3_combine_policy(proto: Any) -> RiskPolicy:
    """The Combine traded at 3R (its exit at 3R later or earlier than the log's single exit, the 1.5R one), the funded
    leg at 2R: holding a position to its own exit (D-351) moves which trades an account can take."""
    return RiskPolicy(id="q237_r3", root=Phase(combine=Leaf("c", float(proto.combine_risk), 3.0),
                                               funded=Leaf("f", float(proto.funded_risk), 2.0)),
                      description="Q-237's holding fixture (fixture only)")


def _plant_cents_edge(blocks: list, args: dict, facts: dict, spec: dict) -> tuple[list, dict, dict]:
    """D-328's fixture (E-323 B-2): TB (the reference) runs the job over 1, 2, ... sessions; the first running Combine
    whose balance at that close carries a float residue off the cent (sums of cent P&Ls: its cent rounding differs from
    it) gives the edge E, its rounding. The Combine's policy then trades as before everywhere but at a balance read as
    exactly E, where it abandons (D-329): with the inputs to the cent the account at E is abandoned at that close; read
    as the float, its balance falls just below or above E and it trades on (D-328's own case). Planted from TB's own
    run, never from the fast path's."""
    import math

    edge = None
    for h in range(1, 61):
        rec = TB.simulate(blocks, args, facts, int(spec["start"]), list(range(int(spec["lanes"]))), h, seed=SEED,
                          part=PART, history=0, block_sessions=len(blocks), outcome="race", keep_paths=True)
        for p in rec.paths:
            for c in p.combines:
                b = float(c.balance)
                if c.resolved_on is None and b != 0.0 and float(round(b + 0.0, 2)) != b:
                    edge = float(round(b + 0.0, 2))
                    break
            if edge is not None:
                break
        if edge is not None:
            break
    if edge is None:
        raise ValueError("the cents fixture found no running Combine's balance off the cent in 60 sessions")
    proto = args["draws"]["protocol"]
    trade = Leaf("c", float(proto.combine_risk), float(proto.combine_rr))
    at_edge = Leaf("c at the cent edge", 0.0, None, max_trades=0, abandon=True)
    combine = Tiers(on="balance", name="cent edge", tiers=((-1e12, trade), (edge, at_edge),
                                                            (math.nextafter(edge, math.inf), trade)))
    pol = RiskPolicy(id="q237_cents_edge", root=Phase(combine=combine,
                                                       funded=Leaf("f", float(proto.funded_risk), float(proto.funded_rr))),
                     description="Q-237's D-328 fixture: an abandon at one balance read to the cent (fixture only)")
    return blocks, {**args, "path": {**args["path"], "risk_policy": pol}}, facts


def _plant_exit_at_next_entry(blocks: list, args: dict, facts: dict, spec: dict) -> tuple[list, dict, dict]:
    """D-339's boundary (E-323 F-1): on every day with two trades or more, the first trade exits -- at every R and in
    the log -- at the minute the second enters, on the opposite side. A position is open strictly before its exit
    (`TradeRouter`: `open_until > t`), so the second is not refused for the first; read as open at its own exit minute,
    it would be. Only the exits and the sides move: no draw, no fact."""
    out = []
    for b in blocks:
        et = np.asarray(b.entry_t, float)
        if len(et) >= 2:
            ex = {R: np.asarray(v, float).copy() for R, v in b.exit_by_rr.items()}
            for v in ex.values():
                v[0] = et[1]
            xt = np.asarray(b.exit_t, float).copy()
            xt[0] = et[1]
            sd = np.asarray(b.sides, float).copy()
            sd[1] = -sd[0]
            b = dataclasses.replace(b, exit_by_rr=ex, exit_t=xt, sides=sd)
        out.append(b)
    return out, args, facts


#: E-323 F-1: the registered jobs' option shape (`atlas_a3.gate_kwargs` on FV3-C's config through
#: `customer_slices.engine_args`, as `scripts/topstep_fast_identity.py`'s pre-flight reads it): the cross-account rule
#: with the holding, the strict rule at 5 minutes, the seat freed the same evening, the inputs to the cent, the
#: Combine room-capped, the stand-aside's floor, the MAE settlement, the 5 PM payout timing, D-501's 20 in 21 budget,
#: five Combines and five seats in five accounts
_REGISTERED_SHAPE = dict(
    sides="mixed", params=dict(decision_inputs_cents=True, no_trade_standard_path_only=True,
                               seat_frees="same_evening"),
    sizing=dict(room_cap=("combine",), stand_aside=(("combine", 0.0, 22.5), ("funded", 0.0, 22.5))),
    draws=dict(cross_account=True, hold_to_own_exit=True, one_at_a_time=5.0, settlement="mae"),
    path=dict(payout_timing="after_5pm_ct", purchase_budget=(20, 21), max_concurrent_combines=5,
              max_concurrent_accounts=5, max_total_accounts=5))

#: step (b)'s branch fixtures (E-319 (2)(b)): name -> the job's keywords (`job`), the window and lanes, the arm, and the
#: branches that must fire there (counted on TB's side by `tests/topstep_admission_checks.py` from TB's records, its
#: race log and its draws; each count equal to the fast path's own)
_RACE = ("trade race exit 1", "trade race exit -1")
BRANCH_FIXTURES: dict[str, dict[str, Any]] = {
    "base": dict(fire=_RACE + ("trade walk exit 1", "trade walk exit -1", "trade walk exit 0", "trade move exit 1",
                               "trade move exit -1", "trade move exit 0", "trade move exit 3", "combine passed",
                               "combine breached", "funded activated", "funded breach", "funded payout",
                               "fee at size with a mini", "combine sized at the tier's cap")),
    "race_only": dict(variant="race", fire=_RACE),
    "fill_failure": dict(rules=dict(mll=700.0), fire=("trade fill_fail", "combine liquidated at the floor")),
    "need_aware_only": dict(params=dict(consistency_cap_exits=False), fire=("combine passed",)),
    "consistency_cap_only": dict(params=dict(need_aware_exits=False), fire=("combine passed",)),
    "no_need_exits": dict(params=dict(need_aware_exits=False, consistency_cap_exits=False), fire=("combine passed",)),
    "consistency_raised_target": dict(params=dict(need_aware_exits=False, consistency_cap_exits=False),
                                      rules=dict(consistency_max_day_frac=0.3),
                                      fire=("combine pass at a raised target (consistency)",)),
    "combine_lock_binds": dict(rules=dict(profit_target=4000.0, mll=1000.0), fire=("combine floor at its lock",)),
    "combine_lock_off": dict(rules=dict(profit_target=4000.0, mll=1000.0, combine_mll_lock_at=None),
                             fire=("combine breached",)),
    "funded_breach": dict(rules=dict(xfa_mll_start=-700.0), fire=("funded breach",)),
    "funded_lock": dict(proto=dict(funded_risk=1200.0), rules=dict(std_winning_days=12),
                        fire=("funded floor at its lock",)),
    "payout_cap": dict(rules=dict(std_cap=300.0), fire=("funded payout at its cap",)),
    "payout_minimum": dict(rules=dict(payout_min=900.0), fire=("funded eligible, request under the minimum",)),
    "profit_since_payout": dict(rules=dict(std_winning_days=2, std_winning_day_min=40.0),
                                fire=("funded standard eligibility held by no profit since the payout",)),
    "profit_since_off": dict(rules=dict(std_winning_days=2, std_winning_day_min=40.0,
                                        require_profit_since_payout=False), fire=("funded payout",)),
    "payout_fee_split": dict(rules=dict(payout_fee=20.0, profit_split=0.8), fire=("funded payout",)),
    "request_day_excluded": dict(fire=("funded request day excluded", "funded winning day")),
    "consistency_path": dict(variant="paths", horizon=252, fire=("funded payout",)),
    "keep_balance": dict(variant="paths", horizon=252, proto=dict(keep_balance=1000.0, payout_frac=1.0),
                         fire=("funded request held to the keep balance", "funded payout")),
    "consistency_blocked": dict(variant="paths", horizon=252, rules=dict(cons_max_day_frac=0.25),
                                fire=("funded consistency share blocks the payout",)),
    "consistency_after_5pm": dict(variant="paths", horizon=252, path=dict(payout_timing="after_5pm_ct"),
                                  fire=("funded request day excluded", "funded payout")),
    "lag_long": dict(path=dict(payout_lag_days=7), fire=("payout arrived",)),
    "lag_zero": dict(path=dict(payout_lag_days=0), fire=("payout arrived",)),
    "ladder_tiers": dict(proto=dict(funded_risk=1500.0), rules=dict(std_winning_days=30),
                         fire=("funded sized above the first tier", "funded sized at the tier's cap")),
    "entry_tier": dict(variant="paths", horizon=252, fire=("funded sized at the tier's cap",)),
    "headroom": dict(sizing=dict(headroom_frac=0.4), fire=("combine sized at the tier's cap",)),
    "stand_aside_share": dict(sizing=dict(stand_aside=(("combine", 0.9, 0.0), ("funded", 0.9, 0.0))),
                              draws=dict(route_able=False), fire=("combine stood aside",)),
    "stand_aside_floor": dict(sizing=dict(stand_aside=(("combine", 0.0, 40.0), ("funded", 0.0, 30.0))),
                              draws=dict(route_able=False), fire=("combine stood aside", "funded stood aside")),
    "stand_aside_routed_around": dict(sizing=dict(stand_aside=(("combine", 0.9, 40.0), ("funded", 0.9, 30.0))),
                                      fire=("combine passed",)),
    "room_cap_out_of_room": dict(variant="table", lanes=16, fire=("combine out of room", "combine room capped")),
    "room_cap_combine": dict(sizing=dict(room_cap=("combine",)), rules=dict(mll=1000.0),
                             fire=("combine room capped", "combine out of room")),
    "fee_per_contract": dict(sizing=dict(fee_schedule=None), fire=("funded payout",)),
    "rebill": dict(horizon=252, rules=dict(profit_target=6000.0), fire=("rebill",)),
    "abandon_at_rebill": dict(proto=dict(combine_risk=150.0), path=dict(initial_bankroll=2 * 49.0 + 20.0),
                              fire=("combine abandoned at a rebill", "ruin")),
    "tight_bankroll": dict(variant="tight", fire=("ruin",)),
    "budget_binds": dict(rules=dict(mll=600.0), path=dict(purchase_budget=(3, 21)),
                         fire=("purchase refused: the budget alone",)),
    "budget_registered_shape": dict(rules=dict(mll=600.0), path=dict(purchase_budget=(20, 21)),
                                    fire=("combine breached",)),
    "hold_queue": dict(variant="table", lanes=16,
                       fire=("lanes with a pass waiting (peak queue > 0)", "passes on hold at the end")),
    "buy_while_queued": dict(path=dict(stop_buying_when_queued=False, max_concurrent_accounts=1,
                                       max_total_accounts=None),
                             fire=("lanes with a pass waiting (peak queue > 0)",)),
    "total_cap_with_queue": dict(path=dict(stop_buying_when_queued=False, max_concurrent_accounts=1,
                                           max_total_accounts=3),
                                 fire=("lanes with a pass waiting (peak queue > 0)",)),
    "activation_unaffordable": dict(rules=dict(profit_target=600.0), path=dict(initial_bankroll=2 * 49.0 + 100.0),
                                    fire=("lanes with a pass waiting (peak queue > 0)", "ruin")),
    "combine_max_days": dict(path=dict(combine_max_days=8), fire=("combine unresolved",)),
    "funded_horizon": dict(path=dict(funded_horizon_days=12), fire=("funded horizon end",)),
    "policy_table": dict(variant="table", lanes=16, fire=("combine passed",)),
    "policy_abandon_combine": dict(policy=_abandon_combine_policy, fire=("combine abandoned by the policy",)),
    "policy_abandon_funded": dict(policy=_abandon_funded_policy, fire=("funded abandoned by the policy",)),
    "route_not_able": dict(draws=dict(route_able=False), fire=_RACE),
    "no_strict_hold": dict(draws=dict(one_at_a_time=None, hold_to_own_exit=True), same_moment=False, fire=_RACE),
    "no_strict_no_hold": dict(draws=dict(one_at_a_time=None, hold_to_own_exit=False), same_moment=False,
                              fire=_RACE),
    "strict_gap_wide": dict(draws=dict(one_at_a_time=30.0), fire=_RACE),
    "settlement_pessimistic": dict(draws=dict(settlement="pessimistic"), rules=dict(mll=700.0),
                                   fire=("trade fill_fail",)),
    "settlement_legacy": dict(draws=dict(settlement="legacy"), rules=dict(mll=700.0), fire=("trade fill_fail",)),
    "one_combine": dict(path=dict(max_concurrent_combines=1), fire=("combine passed",)),
    "conduct_none": dict(path=dict(conduct=None), fire=("combine passed",)),
    "arm_twin": dict(arm="twin", start=5, fire=_RACE),
    "arm_plant": dict(arm="plant", start=5, fire=_RACE),
    "arm_worse": dict(arm="worse", start=5, fire=_RACE),
    "arm_missed": dict(arm="missed", start=5, fire=("trade missed",)),
    # ---- E-323 (3): D-339, D-351 and D-328 told from their absence
    "cross_account": dict(sides="mixed", same_moment=False, distinct_alerts=True,
                          draws=dict(cross_account=True, hold_to_own_exit=True, one_at_a_time=None),
                          fire=("router opposite (cross-account)",) + _RACE),
    "cross_implied_hold": dict(sides="mixed", same_moment=False, distinct_alerts=True, policy=_r3_combine_policy,
                               draws=dict(cross_account=True, hold_to_own_exit=False, one_at_a_time=None),
                               path=dict(max_concurrent_combines=1, max_concurrent_accounts=1, max_total_accounts=2),
                               fire=("router opposite (cross-account)", "router no account")),
    "cross_at_exit_minute": dict(sides="mixed", same_moment=False, distinct_alerts=True, plant=_plant_exit_at_next_entry,
                                 draws=dict(cross_account=True, hold_to_own_exit=True, one_at_a_time=None),
                                 fire=("router opposite (cross-account)",) + _RACE),
    "cross_with_strict": dict(sides="mixed", draws=dict(cross_account=True, hold_to_own_exit=False, one_at_a_time=5.0),
                              fire=("router busy (strict rule)",) + _RACE),
    "hold_without_strict": dict(same_moment=False, distinct_alerts=True, policy=_r3_combine_policy,
                                draws=dict(cross_account=False, hold_to_own_exit=True, one_at_a_time=None),
                                path=dict(max_concurrent_combines=1, max_concurrent_accounts=1, max_total_accounts=2),
                                fire=("router no account",) + _RACE),
    "seat_same_evening": dict(params=dict(seat_frees="same_evening"), rules=dict(xfa_mll_start=-700.0),
                              path=dict(max_concurrent_accounts=1, max_total_accounts=None,
                                        stop_buying_when_queued=False),
                              fire=("funded breach", "lanes with a pass waiting (peak queue > 0)")),
    "cents_edge": dict(variant="race", params=dict(decision_inputs_cents=True), plant=_plant_cents_edge,
                       fire=("combine abandoned by the policy",)),
    "registered_shape": dict(**_REGISTERED_SHAPE, horizon=252,
                             fire=("combine passed", "funded payout", "router busy (strict rule)",
                                   "combine room capped")),
}
#: every fixture's defaults
FIXTURE_DEFAULTS: dict[str, Any] = dict(variant="base", start=0, horizon=126, lanes=12, arm=None)


def branch_job(name: str) -> tuple[list, dict, dict, dict]:
    """(blocks, args, facts, spec) of one branch fixture; spec: variant, start, horizon, lanes, arm, fire."""
    spec = {**FIXTURE_DEFAULTS, **BRANCH_FIXTURES[name]}
    kw = {k: spec[k] for k in ("rules", "path", "draws", "params", "sizing", "proto", "policy", "same_moment", "sides",
                               "distinct_alerts") if k in spec}
    blocks, args, facts = job(spec["variant"], **kw)
    if "plant" in spec:
        blocks, args, facts = spec["plant"](blocks, args, facts, spec)
    return blocks, args, facts, spec


__all__ = ["SEED", "PART", "VARIANTS", "N_DAYS", "RS", "job", "blocks_and_facts", "BRANCH_FIXTURES",
           "FIXTURE_DEFAULTS", "branch_job"]

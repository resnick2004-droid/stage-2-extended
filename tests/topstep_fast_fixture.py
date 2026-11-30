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
#: this item's own generator words beside the tests' seed (a list key, no arithmetic on the seed)
FIXTURE_WORD = 237
VARIANTS = ("base", "table", "tight", "race", "paths")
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


def blocks_and_facts(variant: str, n_days: int = N_DAYS) -> tuple[list, dict]:
    """The log's day blocks and every trade's facts: 1 to 4 trades a day at random fills (some before 13:00 CT, so a
    move bar before the limit: the move law; some after: the race or the walk by kind), random stops, kinds at every R,
    exits at every R, a few trades at one alert minute (two subs), a few outcomes left blank at an R (no outcome)."""
    rng = _rng(variant)
    blocks, facts = [], {}
    for i in range(n_days):
        k = int(rng.integers(1, 5))
        fills = np.arange(1205, 1320, 5) if variant == "race" else np.arange(10, 1320, 5)
        et = np.sort(rng.choice(fills, size=k, replace=False)).astype(float)
        stops = rng.choice(STOPS, size=k)
        dec = [int(et[j]) - int(rng.integers(0, 6)) for j in range(k)]
        if k >= 2 and rng.random() < 0.15:                 # two trades at one alert minute: subs 0 and 1
            dec[1] = dec[0]
            et[1] = et[0]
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
                               sides=np.ones(k), exit_by_rr={R: v.astype(float) for R, v in ex_by.items()}))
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


def job(variant: str = "base", n_days: int = N_DAYS) -> tuple[list, dict, dict]:
    """(blocks, args, facts) for one variant -- `args` exactly as TB takes a job's ({"draws", "path", "seed"})."""
    if variant not in VARIANTS:
        raise ValueError(f"variant is one of {VARIANTS}")
    blocks, facts = blocks_and_facts(variant, n_days)
    rules = rules_from_ledger()
    params: dict[str, Any] = {"need_aware_exits": True, "consistency_cap_exits": True}
    if variant == "table":
        params["decision_inputs_cents"] = True
    pay = (dict(payout_path="consistency", keep_balance=500.0, payout_frac=0.5) if variant == "paths" else {})
    proto = Protocol(name=f"q237_{variant}", combine_rr=1.5, combine_risk=1200.0, funded_rr=2.0, funded_risk=600.0,
                     trades_per_day=4, max_concurrent_accounts=5, params=params, **pay)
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
    args = {"draws": {"protocol": proto, "mode": "rotation", "flip": None, "sizing": sizing, "route_able": True,
                      "one_at_a_time": 5.0, "hold_to_own_exit": True},
            "path": path, "seed": int(SEED)}
    return blocks, args, facts


__all__ = ["SEED", "PART", "VARIANTS", "N_DAYS", "RS", "job", "blocks_and_facts"]

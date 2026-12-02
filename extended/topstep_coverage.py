"""Q-237 step (b) (E-319 (2)(b), E-320 (3)): the vectorised Topstep path's **coverage** -- every option a job can hand
TB (`extended/three_way_baseline.py`'s `simulate` and `replay`, and through them the vendored `SharedDayDraws` and
`simulate_lockstep_path`), each either implemented exactly by `extended/topstep_fast.py` or refused by name.

    from extended import topstep_coverage as COV
    COV.COVERAGE["path.purchase_budget"]      # ("implemented", "D-501: ...")
    COV.check(args, tb_kw, arm)               # raises COV.Refused naming the first option outside the fast path

**The table** (`COVERAGE`): one row an option, keyed `<where>.<name>`:

- `tb.<kw>`        -- `three_way_baseline.simulate`'s keywords;
- `args.<key>`     -- the job's top level (`{"draws", "path", "seed"}`);
- `draws.<kw>`     -- `SharedDayDraws.__init__`'s keywords (the job's `args["draws"]`);
- `path.<kw>`      -- `simulate_lockstep_path`'s keywords (the job's `args["path"]`);
- `protocol.<f>`   -- `Protocol`'s fields; `params.<key>` its `params` keys the vendored campaign reads;
- `policy.<f>`     -- the legs' `propsim.Policy` fields (`Protocol.combine_policy` / `funded_policy`);
- `sizing.<f>`     -- `SizingRule`'s fields;
- `rules.<f>`      -- `propsim.Rules`' fields (the ledger's Topstep rules);
- `conduct.<f>`    -- `ConductModel`'s fields;
- `leaf.<f>`       -- the risk policy's `Leaf` fields (`Tiers` and `Phase` are its only other nodes);
- `arm.<f>`        -- `three_way_journey.ArmSpec`'s fields;
- `facts.<f>`      -- `three_way_baseline.TradeFacts`' fields;
- `levers.<f>`     -- Q-238: `extended.levers_path.Levers`' fields, read when a job runs F-13's replay
  (`survey_replay.simulate`'s `levers`, with its `min_rpc`; the `tb.levers` and `tb.min_rpc` rows).

Each row's status is one of:

- `implemented` -- the fast path reproduces TB on every value the vendored engine admits (fixtures under
  `tests/test_topstep_admission.py` exercise it);
- `refused`     -- outside the fast path: a job carrying it at anything but its inert value (`INERT_VALUES`) is
  refused, the option's name in the message;
- `inert`       -- read by nothing the fast path compares under the covered options (the reason given); a value that
  would make it live is refused by the row that makes it live (for example the RTP's DLL: `conduct.rtp`);
- `supplied`    -- TB itself supplies it (a job cannot): the vendored call's own arguments.

`tests/test_topstep_admission.py` fails if any option of those signatures and dataclasses is missing from the table,
if a refused option does not refuse by name, or if one of the four registered jobs -- its option set built without bars
as its builder builds it (`scripts/topstep_fast_identity.py`'s `job_options`, E-323 F-1) -- carries an option the
table does not hold or `check_job` refuses.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Mapping

TASK = "Q-237"

IMPLEMENTED, REFUSED, INERT, SUPPLIED = "implemented", "refused", "inert", "supplied"
STATUSES = (IMPLEMENTED, REFUSED, INERT, SUPPLIED)


class Refused(ValueError):
    """A job outside the fast path's branches: refused, never run partly."""


_RTP_OFF = "inert while `conduct.rtp` is off (refused on): read only by the RTP"
_NO_RESET = "inert while `path.reset_failed_combines` is off (refused on)"
_REC = "a record or an output only: nothing the path decides reads it"
_POLICY_RR = ("inert: every trading leaf of the risk policy carries an R (a leaf without one is refused, C2-6) and an "
              "abandon decision ends the account before it routes, so the leg's R is never read")

#: option -> (status, the reason or the decision it follows)
COVERAGE: dict[str, tuple[str, str]] = {
    # ---- three_way_baseline.simulate
    "tb.blocks": (IMPLEMENTED, "the job's day blocks"),
    "tb.args": (IMPLEMENTED, "the job ({draws, path, seed}), every option below"),
    "tb.facts": (IMPLEMENTED, "every trade's TradeFacts (C2-8 checked as TB checks them)"),
    "tb.start": (IMPLEMENTED, "the window's first block"),
    "tb.seed_indices": (IMPLEMENTED, "the lanes; a repeat refused"),
    "tb.horizon": (IMPLEMENTED, "sessions; horizon_days = horizon + 1"),
    "tb.seed": (IMPLEMENTED, "the coin field's role seed (three_way_fastkeys keys)"),
    "tb.part": (IMPLEMENTED, "the coin key's part"),
    "tb.history": (IMPLEMENTED, "the coin key's history"),
    "tb.block_sessions": (IMPLEMENTED, "J.check_window, as TB"),
    "tb.dates": (IMPLEMENTED, "TF.check_dates, as TB (undated only under a synthetic role)"),
    "tb.calendar": (IMPLEMENTED, "TF.check_dates' calendar, as TB"),
    "tb.arm": (IMPLEMENTED, "the arms (arm.* rows)"),
    # E-328 (the red team's m2-5, m2-8): no journey reading comes from this path. It emits neither TB.simulate's
    # records (J.Records, the journey measures) nor BaselineRecords' beside counters, so nothing is computed from fast
    # lanes until a records adapter has its own identity against TB.simulate's records; and every registered job
    # room-caps the Combine (D-318's look-ahead), so H4-B's TB rows are never compared with a causal-threshold reading.
    "tb.budget": (REFUSED, "a records' reading (TF.records_of); the fast path returns paths, not records"),
    "tb.guard": (REFUSED, "a KeyGuard's records of the keys drawn; not kept by the fast path"),
    "tb.outcome": (REFUSED, "only 'race' (the martingale redraw); 'vendored', 'rebooked' and 'as_walked' refused"),
    "tb.keep_paths": (INERT, _REC),
    "tb.log": (INERT, _REC),
    # ---- Q-238: F-13's replay (`survey_replay.simulate`'s keywords beside TB's)
    "tb.levers": (IMPLEMENTED, "RD-03's lever path (survey_replay): A10 house money and A12 Back2Funded (levers.* rows)"),
    "tb.min_rpc": (IMPLEMENTED, "the out-of-room threshold: a causal one (E-321 ruling 1) at the policy's R values, or "
                                "survey_replay.VENDORED_D318 (the log's minimum); the room cap's role gate opens only "
                                "for a survey_runner.CausalThreshold from a declared rule (m-7), every other value "
                                "keeping E-323 m-5's roles"),
    # ---- the job's top level
    "args.draws": (IMPLEMENTED, "SharedDayDraws' keywords (draws.* rows)"),
    "args.path": (IMPLEMENTED, "simulate_lockstep_path's keywords (path.* rows)"),
    "args.seed": (INERT, "seeds only the vendored tables and streams a replay with these options never draws: the "
                         "replay's day table (none), a routing rule (refused), flips (refused), tier 3's draws (0 %)"),
    # ---- SharedDayDraws
    "draws.self": (SUPPLIED, "the instance"),
    "draws.blocks_by_group": (SUPPLIED, "TB's {0: blocks[:horizon]}"),
    "draws.protocol": (IMPLEMENTED, "the protocol (protocol.* rows)"),
    "draws.seed": (SUPPLIED, "TB passes args['seed']"),
    "draws.replay": (SUPPLIED, "TB's replay=True"),
    "draws.mode": (IMPLEMENTED, "'rotation' only; any other mode refused"),
    "draws.group_of": (INERT, "rotation ignores it (one group)"),
    "draws.sizing": (IMPLEMENTED, "a SizingRule (exactly that class) in a tier mode (sizing.* rows)"),
    "draws.settlement": (INERT, "the vendored draw's settlement shapes only the P&L RaceOver replaces; settle() is "
                                "finite wherever the outcome is (fixtures 'settlement_*')"),
    "draws.markets": (REFUSED, "one market (None) only"),
    "draws.route_able": (IMPLEMENTED, "D-318's can_take, on or off"),
    "draws.flip": (REFUSED, "the flip stream (D-339)"),
    "draws.cross_account": (IMPLEMENTED, "D-339's cross-account rule: a trade refused while a position on the opposite "
                                         "side is open on any of the lane's accounts, each held to its exit at its "
                                         "account's R (D-351's holding, which the rule implies); its sides required "
                                         "on every trade day (D-348)"),
    "draws.hold_to_own_exit": (IMPLEMENTED, "D-351, on or off; on in effect under the cross-account or the strict rule "
                                            "(SharedDayDraws' own reading); the per-R exits required (D-349)"),
    "draws.one_at_a_time": (IMPLEMENTED, "D-429's strict rule at its gap, or None"),
    "draws.routing_rule": (REFUSED, "D-568's routing rules"),
    "draws.mean_block": (REFUSED, "D-663's resampled calendar (a replay draws none)"),
    # ---- simulate_lockstep_path
    "path.protocol": (SUPPLIED, "TB passes args['draws']['protocol']"),
    "path.edge": (INERT, "read only by the default binary draws; TB supplies the draw factories"),
    "path.seed": (SUPPLIED, "TB passes args['seed']"),
    "path.rules": (IMPLEMENTED, "propsim.Rules exactly (rules.* rows); another class refused"),
    "path.initial_bankroll": (IMPLEMENTED, "the cash at day 0"),
    "path.horizon_days": (SUPPLIED, "TB's horizon + 1"),
    "path.max_concurrent_accounts": (IMPLEMENTED, "the funded seats"),
    "path.subscription": (IMPLEMENTED, "the Combine's fee at purchase and each rebill"),
    "path.billing_days": (IMPLEMENTED, "the rebill period"),
    "path.activation": (IMPLEMENTED, "the activation fee"),
    "path.payout_lag_days": (IMPLEMENTED, "a payout's arrival after its request"),
    "path.max_concurrent_combines": (IMPLEMENTED, "the Combine slots"),
    "path.reinvest": (REFUSED, "reinvest=False (only the initial bankroll spent)"),
    "path.max_attempts": (REFUSED, "a cap on the Combines bought"),
    "path.stop_buying_when_queued": (IMPLEMENTED, "on or off"),
    "path.activation_timing": (REFUSED, "activation on pass ('on_pass'); 'on_activation' implemented"),
    "path.combine_max_days": (IMPLEMENTED, "a Combine unresolved at its last day"),
    "path.funded_horizon_days": (IMPLEMENTED, "a funded account's last trading day"),
    "path.combine_draw_factory": (SUPPLIED, "TB's RaceOver-wrapped vendored draws"),
    "path.funded_draw_factory": (SUPPLIED, "TB's RaceOver-wrapped vendored draws"),
    "path.day_hook": (SUPPLIED, "the vendored TradeRouter.begin_day"),
    "path.record_trades": (INERT, _REC),
    "path.conduct": (IMPLEMENTED, "a ConductModel with the RTP off and tier 3 at 0 % (conduct.* rows); None alike"),
    "path.record_days": (INERT, _REC),
    "path.near_miss_frac": (INERT, _REC + " (record_days' near-miss flags)"),
    "path.reset_failed_combines": (REFUSED, "resets (D-146)"),
    "path.reset_fee": (INERT, _NO_RESET),
    "path.risk_policy": (IMPLEMENTED, "a plain RiskPolicy of Phase / Tiers / Leaf nodes (leaf.* rows), validated as "
                                      "the vendored path validates it"),
    "path.max_total_accounts": (IMPLEMENTED, "the accounts held in all (Combines, funded, the hold queue)"),
    "path.payout_timing": (IMPLEMENTED, "both PAYOUT_TIMINGS (the request day left out, or not)"),
    "path.wallet": (REFUSED, "a shared wallet (D-206)"),
    "path.flip_draw_factory": (REFUSED, "the flip stream (D-339)"),
    "path.flip": (REFUSED, "the flip stream (D-339)"),
    "path.funded_account_cls": (REFUSED, "another funded class (another firm's contract)"),
    "path.household_closure": (REFUSED, "a household rule (Topstep's FundedAccount declares none)"),
    "path.focused_trader": (REFUSED, "the Focused Trader Program (off in the verdict)"),
    "path.purchase_budget": (IMPLEMENTED, "D-501's self-imposed purchase budget (K, window days)"),
    "path.combine_account_cls": (REFUSED, "another Combine class (another firm's evaluation)"),
    "path.wallet_stop": (REFUSED, "D-630 (a)'s wallet stop"),
    "path.pause_after_funded": (REFUSED, "D-630 (b)'s pause"),
    "path.seat_ramp": (REFUSED, "D-630 (c)'s seat ramp"),
    # ---- Protocol and its params
    "protocol.name": (INERT, "a label"),
    "protocol.combine_rr": (INERT, _POLICY_RR),
    "protocol.combine_risk": (IMPLEMENTED, "the Combine draw's risk at purchase (the policy sets it each session)"),
    "protocol.funded_rr": (INERT, _POLICY_RR),
    "protocol.funded_risk": (IMPLEMENTED, "the funded draw's risk at activation (the policy sets it each session)"),
    "protocol.trades_per_day": (IMPLEMENTED, "the session's slots; below the window's busiest day refused, as the "
                                             "vendored SharedDayDraws refuses it"),
    "protocol.payout_path": (IMPLEMENTED, "'standard' or 'consistency'"),
    "protocol.keep_balance": (IMPLEMENTED, "the funded leg's keep balance"),
    "protocol.payout_frac": (IMPLEMENTED, "the share of the allowed request"),
    "protocol.sizing_rule": (INERT, "read only by the default binary draws"),
    "protocol.max_concurrent_accounts": (INERT, "read by simulate_lockstep_campaign and the flip slots, never by the "
                                                "path TB calls"),
    "protocol.family": (INERT, "a label"),
    "protocol.source": (INERT, "a label"),
    "protocol.note": (INERT, "a label"),
    "protocol.params": (IMPLEMENTED, "the keys below; any other key refused"),
    "params.need_aware_exits": (IMPLEMENTED, "D-306"),
    "params.consistency_cap_exits": (IMPLEMENTED, "D-313"),
    "params.decision_inputs_cents": (IMPLEMENTED, "D-328: the policy's dollar inputs rounded to the cent (a fixture "
                                                  "at a sub-cent balance tells it from its absence)"),
    "params.no_trade_standard_path_only": (INERT, "D-324: reads an account's policy_override, which only the RTP "
                                                  "sets (refused)"),
    "params.seat_frees": (IMPLEMENTED, "D-339: 'next_session' (the seat freed the day after a funded account ends) "
                                       "or 'same_evening' (at that close)"),
    "params.xfa_second_trade": (REFUSED, "the XFA's second trade (D-368)"),
    "params.xfa_collect_from": (REFUSED, "the collect phase (D-368)"),
    # ---- the legs' propsim.Policy
    "policy.rr": (INERT, _POLICY_RR),
    "policy.risk": (IMPLEMENTED, "the leg's risk at purchase or activation"),
    "policy.trades_per_day": (IMPLEMENTED, "the session's slots"),
    "policy.stop_day_on_win": (REFUSED, "a session stopped on a win"),
    "policy.stop_day_on_loss": (REFUSED, "a session stopped on a loss"),
    "policy.payout_path": (IMPLEMENTED, "as protocol.payout_path"),
    "policy.payout_frac": (IMPLEMENTED, "as protocol.payout_frac"),
    "policy.keep_balance": (IMPLEMENTED, "as protocol.keep_balance"),
    # ---- SizingRule
    "sizing.mode": (IMPLEMENTED, "'current_tier' and 'entry_tier'; 'fixed_risk' refused (TB's race reads contracts)"),
    "sizing.ladder": (IMPLEMENTED, "the funded scaling ladder's tiers (thresholds, minis, micros a mini)"),
    "sizing.combine_limit_micros": (IMPLEMENTED, "the Combine's contract limit"),
    "sizing.headroom_frac": (IMPLEMENTED, "the share of the limit used"),
    "sizing.stand_aside": (IMPLEMENTED, "D-301's stand-aside per kind"),
    "sizing.room_cap": (IMPLEMENTED, "D-313's room cap and D-318's out of room per kind. D-318's end reads a "
                                     "LOOK-AHEAD carried from TB: the least stop offering the account's R over the "
                                     "whole window, later sessions included (sizing._min_offered_rpc); so a "
                                     "room-capped job runs on the fast path only under the four registered "
                                     "baselines' coin field or the tests' (topstep_fast.ROOM_CAP_ROLES; E-323 m-5), "
                                     "until a causal threshold is ruled with H3-D's jobs"),
    "sizing.fee_schedule": (IMPLEMENTED, "D-324's fee at size, or the facts' fee a contract"),
    # ---- propsim.Rules (Topstep's verified ledger)
    "rules.profit_target": (IMPLEMENTED, "the Combine's target"),
    "rules.mll": (IMPLEMENTED, "the trailing maximum loss limit"),
    "rules.consistency_max_day_frac": (IMPLEMENTED, "the Combine's consistency target and allowance"),
    "rules.xfa_mll_start": (IMPLEMENTED, "the funded floor at activation"),
    "rules.xfa_lock_at": (IMPLEMENTED, "the funded floor's lock and its hardening at a payout"),
    "rules.std_winning_days": (IMPLEMENTED, "the Standard path's winning days"),
    "rules.std_winning_day_min": (IMPLEMENTED, "a winning day's least net"),
    "rules.std_cap": (IMPLEMENTED, "the Standard path's payout cap"),
    "rules.cons_min_days": (IMPLEMENTED, "the Consistency path's trading days"),
    "rules.cons_max_day_frac": (IMPLEMENTED, "the Consistency path's best-day share"),
    "rules.cons_cap": (IMPLEMENTED, "the Consistency path's payout cap"),
    "rules.payout_min": (IMPLEMENTED, "the least request"),
    "rules.payout_max_frac_of_balance": (IMPLEMENTED, "the request's share of the balance"),
    "rules.profit_split": (IMPLEMENTED, "the trader's share"),
    "rules.combine_mll_lock_at": (IMPLEMENTED, "the Combine floor's lock (None: no lock)"),
    "rules.payout_fee": (IMPLEMENTED, "the fee a payout"),
    "rules.require_profit_since_payout": (IMPLEMENTED, "the Standard path's profit since the last payout"),
    "rules.subscription": (INERT, "the path reads path.subscription; the rules' value is read by the job builder"),
    "rules.billing_days": (INERT, "the path reads path.billing_days"),
    "rules.activation": (INERT, "the path reads path.activation"),
    "rules.reset_fee": (INERT, _NO_RESET),
    "rules.b2f_fee": (INERT, "the back-to-funded fee: read by no part of the vendored campaign"),
    "rules.b2f_max": (INERT, "the back-to-funded count: read by no part of the vendored campaign"),
    "rules.floor_mode": (IMPLEMENTED, "liquidation at the floor ('truncate', 'resize'); 'none' refused (propsim D-04)"),
    "rules.edge_mode": (INERT, "read only by the default binary draws"),
    # ---- ConductModel
    "conduct.rtp": (REFUSED, "the Responsible Trading Program (placement off in the verdict)"),
    "conduct.rtp_dll": (INERT, _RTP_OFF),
    "conduct.losers_window": (INERT, _RTP_OFF),
    "conduct.min_trades": (INERT, _RTP_OFF),
    "conduct.max_position_share": (INERT, _RTP_OFF),
    "conduct.enforcement_p": (REFUSED, "tier 3's denial above 0 % (0 % in the verdict)"),
    "conduct.pattern_breaches": (INERT, "tier 3's exposure: no effect at 0 % denial"),
    "conduct.pattern_window_days": (INERT, "tier 3's exposure: no effect at 0 % denial"),
    "conduct.rtp_warnings": (INERT, _RTP_OFF),
    # ---- the risk policy's leaves
    "leaf.name": (INERT, "a label"),
    "leaf.risk": (IMPLEMENTED, "the state's dollar risk"),
    "leaf.rr": (IMPLEMENTED, "the state's R (a trading leaf without one refused, C2-6)"),
    "leaf.max_trades": (IMPLEMENTED, "D-162's session slots (0: no trade)"),
    "leaf.abandon": (IMPLEMENTED, "D-329's abandon, read at the session's start and the close (D-334)"),
    "leaf.source": (REFUSED, "a 'flip' or 'collect' leaf; 'strategy' implemented"),
    # ---- the arms
    "arm.twin": (IMPLEMENTED, "the antithetic twin"),
    "arm.plant_eps": (IMPLEMENTED, "P3's plant on the race"),
    "arm.worse_ticks": (IMPLEMENTED, "measure 29's worse fill"),
    "arm.missed_q": (IMPLEMENTED, "measure 28's missed share"),
    "arm.enforcement_q": (REFUSED, "tier 3's denial on the arm (TB refuses it too)"),
    "arm.reading": (REFUSED, "the martingale reading only (TB refuses any other)"),
    # ---- TradeFacts
    "facts.decision": (IMPLEMENTED, "the alert minute (the coin key's moment)"),
    "facts.entry": (IMPLEMENTED, "the fill bar's end"),
    "facts.stop_ticks": (IMPLEMENTED, "the stop"),
    "facts.tick_value": (IMPLEMENTED, "a contract's tick"),
    "facts.kinds": (IMPLEMENTED, "the historical kind at every R"),
    "facts.limit": (IMPLEMENTED, "the time limit known at the fill"),
    "facts.sigma": (IMPLEMENTED, "the volatility at the alert"),
    "facts.be_open": (IMPLEMENTED, "the move bar"),
    "facts.be_vendored": (INERT, "counted beside by TB, never deciding"),
    "facts.e_ticks": (IMPLEMENTED, "the entry's spread"),
    "facts.xt_ticks": (IMPLEMENTED, "a target exit's ticks"),
    "facts.xs_ticks": (IMPLEMENTED, "a stop's and a breakeven's ticks"),
    "facts.xf_ticks": (IMPLEMENTED, "a flatten's ticks"),
    "facts.fee_per_contract": (IMPLEMENTED, "the fee where the draw reports none"),
    "facts.walked": (INERT, "the as-walked arm only (refused)"),
    "facts.walked_mirror": (INERT, "the as-walked arm only (refused)"),
    "facts.underlying": (IMPLEMENTED, "the coin key's market (an unknown market refused)"),
    # ---- Q-238: the lever path's options (`levers_path.Levers`)
    "levers.reactivations": (IMPLEMENTED, "A12, Back2Funded: the per-XFA limit (0 off)"),
    "levers.reactivation_fee": (IMPLEMENTED, "A12's fee a reactivation"),
    "levers.reactivation_window_days": (IMPLEMENTED, "A12's window in calendar days on the run's dates (a reactivation "
                                                     "without dates refused, as survey_replay refuses it)"),
    "levers.reactivation_window_sessions": (INERT, "the gate's window (no dates): the replay reads the days"),
    "levers.expiry": (REFUSED, "U-1's expiry of a pass on hold (A9 is read at exp_none)"),
    "levers.expiry_days": (INERT, "inert while levers.expiry is 'none' (refused otherwise)"),
    "levers.expiry_sessions": (INERT, "inert while levers.expiry is 'none' (refused otherwise)"),
    "levers.house": (IMPLEMENTED, "A10, house money: 'off', 'stop' or 'zero'"),
    "levers.count_reactivations": (INERT, "counts reactivations in the Focused Trader purchase measure, which is "
                                          "refused (path.focused_trader)"),
    "levers.counters": (INERT, _REC + " (the lever counters: not emitted, never compared)"),
    "levers.max_concurrent_combines": (REFUSED, "L-I's seat keyword (levers_args; never read by the path)"),
    "levers.lift_joint_cap": (REFUSED, "L-I's joint cap (levers_args; never read by the path)"),
    "levers.stop_buying_when_queued": (REFUSED, "L-I's queue keyword (levers_args; never read by the path)"),
    "levers.subscription": (REFUSED, "A-4's price keyword (levers_args; never read by the path)"),
    "levers.activation": (REFUSED, "A-4's price keyword (levers_args; never read by the path)"),
    "levers.day_ordinals": (SUPPLIED, "the replay's Levers.with_dates from the run's dates"),
}

#: an option's value at which it is inert (a refused option carried at this value is admitted): a value equal to one
#: of these, or a callable that returns True for it
INERT_VALUES: dict[str, tuple] = {
    "tb.budget": (None,), "tb.guard": (None,), "tb.outcome": ("race",),
    "draws.markets": (None,), "draws.flip": (None,),
    "draws.routing_rule": (None,), "draws.mean_block": (None,),
    "path.reinvest": (True,), "path.max_attempts": (None,), "path.activation_timing": ("on_activation",),
    "path.reset_failed_combines": (False,), "path.wallet": (None,), "path.flip_draw_factory": (None,),
    "path.flip": (None,), "path.funded_account_cls": (None,), "path.household_closure": (None, False),
    "path.focused_trader": (None,), "path.combine_account_cls": (None,), "path.wallet_stop": (None,),
    "path.pause_after_funded": (None,), "path.seat_ramp": (None,),
    "params.xfa_second_trade": (False, None, 0),
    "params.xfa_collect_from": (None,),
    "policy.stop_day_on_win": (False,), "policy.stop_day_on_loss": (False,),
    "conduct.rtp": (False,), "conduct.enforcement_p": (0.0,),
    "leaf.source": ("strategy",),
    "arm.enforcement_q": (0.0, 0), "arm.reading": ("martingale",),
    "levers.expiry": ("none",), "levers.max_concurrent_combines": (None,), "levers.lift_joint_cap": (False,),
    "levers.stop_buying_when_queued": (None,), "levers.subscription": (None,), "levers.activation": (None,),
}


def _inert(key: str, value: Any) -> bool:
    """`value` is one of the option's inert values: None and the booleans by identity, any other by type and value
    (so 0 is not False, and an object that merely compares equal is not admitted)."""
    for v in INERT_VALUES.get(key, ()):
        if v is None or isinstance(v, bool):
            if value is v or (isinstance(value, bool) and isinstance(v, bool) and bool(value) == v):
                return True
        elif type(value) is type(v) and value == v:
            return True
    return False


def status(key: str) -> str:
    row = COVERAGE.get(key)
    if row is None:
        raise Refused(f"REFUSED (Q-237 coverage): the option {key!r} is in no row of the fast path's coverage table")
    return row[0]


def admit(key: str, value: Any, present: bool = True) -> None:
    """One option at one value: admitted if implemented, inert or supplied, or refused at its inert value; refused
    (naming it) otherwise, and refused if the table does not hold it."""
    st = status(key)
    if st == REFUSED and present and not _inert(key, value):
        raise Refused(f"REFUSED (Q-237 coverage): {key} = {value!r} is outside the fast path "
                      f"({COVERAGE[key][1]})")


def _fields(obj: Any) -> dict[str, Any]:
    return {f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)}


def check(args: Mapping[str, Any], tb_kw: Mapping[str, Any], arm: Any) -> None:
    """Every option the job hands TB, each at its value, against the table (`admit`); the classes the fast path reads
    held to exactly the vendored ones. Raises `Refused` naming the first option outside."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import ConductModel
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers
    from propedge.campaign.sizing import SizingRule
    from propsim import Rules

    for k, v in tb_kw.items():
        admit(f"tb.{k}", v)
    for k in args:
        admit(f"args.{k}", args[k])
    dr, pk = args["draws"], args["path"]
    for k, v in dr.items():
        admit(f"draws.{k}", v)
    for k, v in pk.items():
        admit(f"path.{k}", v)
    proto = dr.get("protocol")
    if proto is None:
        raise Refused("REFUSED (Q-237 coverage): the job names no protocol")
    for k, v in _fields(proto).items():
        admit(f"protocol.{k}", v)
    for k, v in (getattr(proto, "params", None) or {}).items():
        admit(f"params.{k}", v)
    for pol in (proto.combine_policy(), proto.funded_policy()):
        for k, v in _fields(pol).items():
            admit(f"policy.{k}", v)
    sz = dr.get("sizing")
    if sz is None or type(sz) is not SizingRule:
        raise Refused(f"REFUSED (Q-237 coverage): draws.sizing is {type(sz).__name__}, not exactly SizingRule (tier "
                      "sizing only: TB's race reads the contracts)")
    for k, v in _fields(sz).items():
        admit(f"sizing.{k}", v)
    if sz.mode not in ("current_tier", "entry_tier"):
        raise Refused(f"REFUSED (Q-237 coverage): sizing.mode = {sz.mode!r} is outside the fast path (the tier modes "
                      "only)")
    rules = pk.get("rules")
    if type(rules) is not Rules:
        raise Refused(f"REFUSED (Q-237 coverage): path.rules is {type(rules).__name__}, not exactly propsim.Rules")
    for k, v in _fields(rules).items():
        admit(f"rules.{k}", v)
    if rules.floor_mode == "none":
        raise Refused("REFUSED (Q-237 coverage): rules.floor_mode = 'none' (rejected by propsim D-04)")
    c = pk.get("conduct")
    if c is not None:
        if type(c) is not ConductModel:
            raise Refused(f"REFUSED (Q-237 coverage): path.conduct is {type(c).__name__}, not a ConductModel")
        for k, v in _fields(c).items():
            admit(f"conduct.{k}", float(v) if k == "enforcement_p" else v)
    pol = pk.get("risk_policy")
    if pol is None or type(pol) is not RiskPolicy:
        raise Refused(f"REFUSED (Q-237 coverage): path.risk_policy is {type(pol).__name__}, not a plain RiskPolicy "
                      "(TB's race needs each trade read at an R)")

    def walk(node: Any) -> None:
        if type(node) is Leaf:
            for k, v in _fields(node).items():
                admit(f"leaf.{k}", v)
            return
        if type(node) is Phase:
            for n in (node.combine, node.funded) + ((node.paid,) if node.paid is not None else ()):
                walk(n)
            return
        if type(node) is Tiers:
            for _, n in node.tiers:
                walk(n)
            return
        raise Refused(f"REFUSED (Q-237 coverage): a policy node {type(node).__name__} is outside the fast path")

    walk(pol.root)
    for k, v in _fields(arm).items():
        if k == "enforcement_q":
            v = float(v)
        admit(f"arm.{k}", v)


#: E-323 m-5: the coin fields a room-capped job runs under on the fast path -- the four registered baselines' (H4-B's
#: coin field, `h4b_coins`) and the tests' -- until a causal out-of-room threshold is ruled with H3-D's jobs
ROOM_CAP_ROLES = ("h4b_coins", "tests")


def _room_cap_coin(seed: Any) -> bool:
    """The coin field is an issued seed of a role in `ROOM_CAP_ROLES` (E-328 m2-4: its provenance, not an attribute an
    `int` subclass could carry)."""
    from extended import three_way_seeds as S

    return bool(S.is_issued(seed)) and getattr(seed, "role", None) in ROOM_CAP_ROLES


def check_levers(levers: Any) -> None:
    """Q-238: every field of the job's `Levers` against the table (`admit`); refused naming the first outside."""
    if levers is None:
        return
    for k, v in _fields(levers).items():
        admit(f"levers.{k}", v)


def causal_threshold(tb_kw: Mapping[str, Any]) -> bool:
    """Q-238: the job runs F-13's replay under a causal out-of-room threshold **from a declared rule** (E-321 ruling 1;
    the red team's m-7): a `survey_runner.CausalThreshold` its declared rules made (`causal_min_rpc`, `arm_min_rpc`),
    so D-318's end reads no later session. A bare number -- one computed from the window's log, say -- is not one."""
    v = tb_kw.get("min_rpc")
    if tb_kw.get("levers") is None or v is None or isinstance(v, (str, bool)):
        return False
    from extended import survey_runner as RN

    return RN.is_declared_threshold(v)


def check_job(args: Mapping[str, Any], tb_kw: Mapping[str, Any], arm: Any, seed: Any) -> None:
    """Everything the fast path refuses from a job's options alone, before any block is read (the fast path's own
    check and `scripts/topstep_fast_identity.py`'s pre-flight, F-1): `check`'s table; rotation only; the payout timing
    and D-501's budget as the vendored path checks them; the policy's tier-1 validation (D-151); a bankroll below one
    subscription (the vendored early return); a room-capped job outside `ROOM_CAP_ROLES` (m-5)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import check_purchase_budget
    from propedge.contract.payout_timing import DEFAULT_PAYOUT_TIMING, check_payout_timing

    check(args, tb_kw, arm)
    dr, pk = args["draws"], args["path"]
    if dr.get("mode") != "rotation":
        raise Refused(f"REFUSED (Q-237 coverage): draws.mode = {dr.get('mode')!r}; rotation only (TB's baselines)")
    try:
        check_payout_timing(pk["payout_timing"] if "payout_timing" in pk else DEFAULT_PAYOUT_TIMING)
        check_purchase_budget(pk.get("purchase_budget"))
    except ValueError as e:
        raise Refused(f"(the vendored path) {e}") from None
    pk["risk_policy"].validate()                     # D-151's tier 1, as simulate_lockstep_path validates it
    seat = str((getattr(dr["protocol"], "params", None) or {}).get("seat_frees", "next_session"))
    if seat not in ("next_session", "same_evening"):
        raise Refused(f"(the vendored path) seat_frees is 'next_session' or 'same_evening', got {seat!r}")
    if float(pk["initial_bankroll"]) < float(pk["subscription"]):
        raise Refused("(the vendored path) a bankroll below one subscription: simulate_lockstep_path returns before any "
                      "day runs, a record the fast path does not reproduce")
    check_levers(tb_kw.get("levers"))
    if tuple(dr["sizing"].room_cap or ()) and not causal_threshold(tb_kw) and not _room_cap_coin(seed):
        raise Refused("REFUSED (E-323 m-5): sizing.room_cap reads D-318's out-of-room end against the least stop "
                      "offering the account's R over the whole window -- sessions after the current one included (a "
                      "look-ahead carried from TB); a room-capped job runs on the fast path only as the four "
                      f"registered baselines' coin field or the tests' ({ROOM_CAP_ROLES}), until a causal threshold is "
                      "ruled with H3-D's jobs (Q-238: or F-13's replay under its declared causal threshold)")


def check_facts(facts: Mapping[Any, Any]) -> None:
    """Every TradeFacts field in the table (a field added to the class refuses here)."""
    for f in facts.values():
        for k in (x.name for x in dataclasses.fields(f)):
            status(f"facts.{k}")
        break


__all__ = ["TASK", "IMPLEMENTED", "REFUSED", "INERT", "SUPPLIED", "STATUSES", "Refused", "COVERAGE", "INERT_VALUES",
           "ROOM_CAP_ROLES", "status", "admit", "check", "check_job", "check_facts", "check_levers", "causal_threshold"]

"""Q-234 (E-313, E-315, E-317): F-13's design runner -- a survey design (the survey space's point, `survey_parts`) turned
into the firm path's job and run through the route, the build before F-13's pin, items 2 (the runner), 3 (its calls to
the route's boundary checks) and 5 (the stress arms) of the draft's head list (`prereg/DRAFT_F-13_topstep_survey.md`).

    from extended import survey_runner as RN
    base = RN.base_job(seed=..., bankroll=...)                      # the registered job's fixed parts
    job = RN.design_job(design, rspace, base=base, side_rules=..., source_params=...)   # every searched lever mapped
    prep = RN.prepare(job, hist, cal=..., day_kinds=..., news_windows=None, fee_for_stop=..., tick_value=...,
                      market_entry_ticks=...)                         # the route's table, its facts and blocks
    run = RN.run_unit(prep, start, seed_indices, horizon, arm="point", seed=..., part=..., history=...,
                      dates=..., calendar=...)                        # the race, accounted; the taken-trade log

**Every searched lever onto the job (E-317 (2)).** `RUNNER_MAP` names, for each design-wide lever of the survey space,
where it goes; the slot levers are the route's (`survey_route.route`). **Inventory and pricing are the vendored path's
own arguments**: A7 `max_concurrent_combines`, A8 `stop_buying_when_queued` (`on` False, `off` True: vendored
`lockstep.py` 2100), A4 `subscription` and `activation` (each price path's, `levers_terms`), as the registered jobs pass
them (`levers_path.levers_args`); **house money (A10) and Back2Funded (A12) through `survey_replay.levers_of`**, the
lever path's options, never crossed with each other (the space refuses the cross, E-315 (6)). The rest: S2 the
protocol's one R (both legs), S3 and S4 its dollar risks, A5 its payout path, A6 the funded seats (the path's
`max_concurrent_accounts`), A11 the purchase budget (D-501's `(K, window)`, the window RD-05's month), A18 the funded
account's class (RD-02's `payout_policy`: `elig` the vendored account, `lock` `PPLock`), A3 the session rule on the
policy's leaves and the protocol's consistency cap. The held and fixed levers hold their declared cells. **A3, as
E-321 (5) rules it**: the engine limits an account's trades a trading day (`Leaf.max_trades`; D-162, the engine's
session is the trading day) and caps a day by the consistency allowance in the evaluation only (D-313,
`CombineAccount.trade_day`), so `one` is one trade an account a trading day, `all` applies neither, and `cap` is the
evaluation's cap, its funded part parked. A9 and A19 are read at their declared readings; a design carrying any other
value refuses (m-3).

**The sizing is the registered job's** (E-315 (3); E-313 (2)): every design's draw sizes by
`score_fv3_grid.sizing_rule` on the registered configuration (`vendor/stage2/config/fv3_corrected_portfolio.yaml`,
`vendor/stage2/scripts/score_fv3_grid.py` 1237-1257), so **`room_cap` and `stand_aside` are set in every design**
(D-313's room on the evaluation, D-212's and D-272's stand-aside on both legs), with the allowance, the headroom (D-117)
and the fee at the contracts held (D-324: S5 held at the mix). `check_sizing` refuses a job whose rule differs.

**The out-of-room end, causal** (E-321 ruling 1; the red team's B-3). The path ends a room-capped evaluation at the
session's start when its room buys no micro at the smallest stop it can be offered (D-318, `levers_path.py` 1031-1036);
the vendored draw reads that smallest stop from its whole log, later days included. The runner passes instead the
smallest risk a micro the design's own rule can ever issue (`causal_min_rpc`: S1's stop floor, `lever_space.stop_caps()`,
times a micro's dollars a tick), fixed before the run, through `survey_replay.causal_offered`. An evaluation whose
room still buys a micro at that floor but not at today's stops sits: under `able` routing its trades pass to the next
account (D-318), until a rule ends it.

**The boundary calls (item 3).** `run_unit` calls `survey_route.check_policy_reads` before it builds the job, refuses a
flip leaf by name first (`refuse_flip`), reads facts only through `survey_route.facts`, reaches the engine only through
`survey_route.route_simulate` (which runs `check_taken_rr` on every lane's log against `own_rr` and reconciles the
accounting), reads each trade per R (the policy's leaves at the design's w), and hands no route table to a reader of
`survey_route.PNL_READERS`: `run_unit` admits the race's outcome only (m-8), every other refused. **The stress arms (item 5)**: `ARMS`, H4's runner's
`worse_1` and `missed_0.1` exactly (`scripts/h4_rebaseline.py` `ARM_SPECS`), beside the deciding `off`.

**Every baseline's causal threshold** (E-323 m2-3, E-325 (2)): `arm_stops(arm)` reads the stops each baseline's own
declared rule can issue from its declaration (`ARM_STOP_RULES`), each against a second statement of the rule;
`arm_min_rpc` is the least of them times a micro's dollars a tick. The search years' stop-column check holds each
baseline's trades to the same stops (`extended/stop_columns.py`).

**The survey's reading call** (Q-234, E-324 (3)): `DesignRunner.__call__` and Q-223's capabilities `table_keys`,
`design_run` and `baseline_arms` (`extended/survey_reading.py`): the design through `run_unit` only, the baselines
through the baseline mode at their causal thresholds, the real path at the route's other outcomes (beside, the
no-harm floor's), on the protocol's own seeds and starts (E-326 (3)).

**The blocks' times (Q-264 round 8; the pilot's failure, E-358).** The base job's draws hold each position to its own
exit under the one-at-a-time rule (`BaseJob.draws`; D-351, D-429), which read every trade's entry and exit time:
`prepare` refuses blocks that do not carry the route's own walk's times (`check_block_times`), and the survey's replay
builds a window with no trade at all without the vendored refusal it met there (`survey_replay.window_draws`).
`window_check` is the pilot's preflight's synthetic check of that construction, no bar read.

**A15 and A17, wired (Q-203b; the lead's ruling, 2026-12-07).** The space still holds both at their bases
(`lever_space.HELD_UNTIL_WIRED`); a design carrying another declared level runs it (`WIRED`): A15 here, A17 through
`survey_replay.state_sizing` (installed by `survey_replay.replay`; refused under the Responsible Trading Program). The
bases add nothing to the job -- no `routing_rule` keyword, no `state_sizing` key -- so every base path is the one it
was. The fast evaluator refuses both off their bases.

**A15, routing (the lead's ruling, 2026-12-07, amending E-261's declared rotations).** Each level is one of Stage 2's
opt-in routing rules (D-568, vendored `shared_days.ROUTING_RULES`), handed to the vendored `SharedDayDraws` as its
`routing_rule` keyword (`ROUTING`). A rule changes only the **order** in which the vendored router offers a trade to
the live accounts; every check after it is unchanged -- the session's cap, flat at the entry, D-318's `able`
(`can_take`), the strict one-position-at-a-time rule (D-429) and the opposite-side rule (D-339) -- and the
longest-waiting order (D-216) breaks every tie. The base, `longest_waiting`, adds **no** keyword: the router is built
exactly as before, so every path is the one it was.

| level | vendored rule | which account is offered the trade first |
|---|---|---|
| `longest_waiting` | none (the base) | the one whose last routed trade is oldest (D-216; with `able`, D-318) |
| `round_robin` | `fixed_order` | the day's accounts in the lockstep loop's order, cycling from the one after the last routed |
| `closest_to_target` | `closest_to_goal` | the highest progress: a Combine's balance over its profit target, a funded account's winning days over the Standard path's required days (written by the path each day) |
| `most_room` | `most_room` | the largest cushion above the loss floor **at the session's start** (the day hook's states; the router routes the whole day before any account trades, so it cannot read the cushion at the trade) |
| `funded_first` | `funded_first` | funded accounts before evaluations |
| `evaluation_first` | `combine_first` | evaluations before funded accounts |

E-261's `by_component` is dropped (the vendored router knows day trade indices, not components); `value_map` is out
(Stage 2's `results/u_value_map.csv` is EXPLORATORY, D-668, and reads the whole window); D-568's `random` is not
offered. **`closest_to_target` with A5 `consistency` is refused by name**: its funded progress counts the Standard
path's winning days, which are not the Consistency path's eligibility.

**Per-phase w (Q-203c).** `design_job(..., phase_w=)` gives the design a w for each account phase -- the evaluation
(its S2), the funded opening trade, the funded trades after it (`survey_route.PhaseW`); the route walks every trade at
every phase's w and `policy_for` builds the balance table that asks each phase's w (`survey_route`'s per-phase
section). It needs A3 `one`; the protocol's funded leg carries the after's w. None, or one w for all phases, adds
nothing: the job, the route and the table are the one-w ones. The fast evaluator and the playbook refuse a per-phase
design by name (no identity, no page line for it yet).

**The job keys in the design (Q-203c's red team m-1; Q-282).** The per-phase w and A14 may ride in the design dict
(`survey_parts.JOB_KEYS`), the survey's one channel for them, so every id and cache keyed on the design dict tells two
designs apart that differ only there; `design_job` reads them (a keyword given as well must agree) and the route reads
the design without them. A per-phase design needs the base's draws to hold each position to its own exit
(`hold_to_own_exit` or `one_at_a_time`; m-6).

**The DLL election (Q-282; `extended/dll_election.py`).** A14 `elected` (None or `none`: nothing added, master's job
object for object): the verified entry `dll_offer_status` read (`dll_election.election_terms`), every evaluation and
funded account of the path elected at the limit (`combine_account_cls`, and `funded_account_cls` over A18's class),
the payout caps doubled on the path's rules (`dll_election.elected_rules`), the job's `dll_election` key (the replay
wraps every account's draw in `dll_election.ElectedDraw`), and A17's funded goal at the doubled cap. A17 runs under the
election (the Q-203b refusal replaced: its wrapper reads the elected account's own balance and cushion); under the
Responsible Trading Program without the election it stays refused. The fast evaluator and the playbook refuse the
election by name (no identity, no page line yet).

**The stage-1 screen's evaluator (Q-238; E-326 (3), E-330).** `DesignRunner` carries the evaluator the declaration
names (`EVALUATORS`; `survey_parts.make_runner`'s `evaluator` and `audit_spec`): `replay` -- `run_unit`, the route's
replay above, **the default** -- or `fast`, which runs in `extended/survey_fast.py` (`run_units`: Q-237's vectorised
Topstep path widened to F-13's options, only through the standing TB audit under the declared spec, its TB side F-13's
replay; counts and the audit's summary only, no journey input, E-328 (4)(b)). **This module never imports the fast
path** (the fix round's import closure): a declaration that adopts the fast evaluator names `survey_fast` and its
closure among its deciding files. The replay stays the default until the widened path's real-bar identity holds.
"""
from __future__ import annotations

import dataclasses
import math
import re
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from extended import search_space as SS
from extended import survey_parts as SP
from extended import survey_replay as SRP
from extended import survey_route as SR
from extended import three_way_journey as J

TASK = "Q-234"
#: the registered configuration whose sizing every design takes (vendored, relative to `vendor/stage2`)
REGISTERED_CONFIG = "config/fv3_corrected_portfolio.yaml"
#: the arms (item 5; F-13 section 10 (c)): the deciding `off` and the stress arms `worse_1` and `missed_0.1`, H4's
#: runner's exactly (`scripts/h4_rebaseline.py` `ARM_SPECS`, 83-88: the race's ArmSpec of each)
ARMS: dict[str, J.ArmSpec] = {"off": J.ArmSpec(), "worse_1": J.ArmSpec(worse_ticks=1),
                              "missed_0.1": J.ArmSpec(missed_q=0.10)}
POINT = "off"
RACE = "race"
#: where each design-wide searched lever goes (E-317 (2)); the slot levers are the route's
RUNNER_MAP: dict[str, str] = {
    "S2": "protocol: combine_rr = funded_rr = w (the design's one R; every trading leaf asks for it)",
    "S3": "protocol: combine_risk (dollars at the stop, evaluation)",
    "S4": "protocol: funded_risk (dollars at the stop, funded)",
    "A3": "policy: every leaf's max_trades (one: 1 a day; all, cap: the protocol's); protocol: consistency_cap_exits "
          "(cap: the evaluation's D-313 cap) -- ruled (E-321 (5)): the engine's session is the trading day (D-162); "
          "`cap`'s funded half is parked",
    "A4": "path: subscription, activation (levers_terms' standard or naf prices) -- the vendored arguments",
    "A5": "protocol: payout_path (standard, consistency)",
    "A6": "path: max_concurrent_accounts (funded seats); protocol: max_concurrent_accounts",
    "A7": "path: max_concurrent_combines -- the vendored argument; the joint cap lifted (JOINT_CAP)",
    "A8": "path: stop_buying_when_queued (on: False, off: True) -- the vendored argument",
    "A10": "levers: house (survey_replay.levers_of)",
    "A11": "path: purchase_budget = (A11, RD-05's month in sessions)",
    "A12": "levers: reactivations, their fee and window (survey_replay.levers_of)",
    "A18": "path: funded_account_cls (elig: the vendored FundedAccount; lock: payout_policy.PPLock)",
}
#: the held and fixed levers the runner reads, at their declared cells (the survey space's `fixed`)
HELD_CELLS: dict[str, Any] = {"T7": "off", "A1": "steady", "A2": "steady", "S5": "mixed", "A15": "longest_waiting",
                              "A16": "dealt", "A17": "none", "A20": "every_eligible_close", "A21": "aeropay"}
#: Q-203b (the lead's ruling, 2026-12-07): the held levers the runner **wires** -- the space still holds them at their
#: bases (`lever_space.HELD_UNTIL_WIRED`, unchanged until the full-scope family re-declares them), but a design carrying
#: another declared level runs it: A15 as the vendored D-568 routing rule (`account_policy.routing_rule`, the draws'
#: `routing_rule`, absent for the base), A17 as the state rule on every account's draw (`account_policy.state_sizing`,
#: the job's `state_sizing`, absent for the base)
WIRED = ("A15", "A17")
#: what runs for the held levers whose cell names more than the engine's switch (the red team's B-1: A15)
HELD_TEXT: dict[str, str] = {
    "A15": ("held at 'longest_waiting' as the order; the routing that runs is D-318's `able` (the registered "
            "fidelity.routing): each trade goes to the longest-waiting account that can take it, and one an account "
            "cannot take passes to the next"),
}
#: the joint cap (the red team's m-1): every design runs with it lifted, RD-03 2.2's inventory lever; the baselines keep
#: their registered cap (scripts/h4_rebaseline.py)
JOINT_CAP = ("max_total_accounts None: the joint cap on evaluations, passes and funded accounts together lifted in "
             "every design (RD-03 2.2's inventory lever, which A7's row cites); the baselines keep their registered cap")
#: the refused levers' declared readings (A9's U-1 deciding reading; A19 held at the maximum request)
DECLARED_READINGS: dict[str, str] = {"A9": "exp_none", "A19": "max"}
#: Q-238 (E-326 (3)): the stage-1 screen's evaluators (`run_units`); the replay the default until the widened fast
#: path's real-bar identity holds
EVALUATORS = ("replay", "fast")
DEFAULT_EVALUATOR = "replay"
#: the protocol's parameters every design carries (the registered fidelity: D-306's need-aware exits)
PROTOCOL_PARAMS = {"need_aware_exits": True}
A8_STOP_BUYING = {"on": False, "off": True}
A3_RULES = ("one", "all", "cap")
#: Q-304 #7 (E-422 (4)): A3 `cap` at one trade an account a session -- the combined family's fixed value (the operator's
#: rule, E-372 (5), with the evaluation's D-313 cap on); only a caller that names it (`a3_cap_one`) runs it
A3_CAP_ONE_TEXT = ("cap at one trade an account a session (Q-304 #7): every leaf's max_trades 1, the evaluation's "
                   "D-313 cap on (consistency_cap_exits)")
A18_RULES = ("elig", "lock")


class RunnerRefused(ValueError):
    """A design, a job or an input the runner cannot stand behind: a defect, never a refused cell (F-13 section 6)."""


# ------------------------------------------------------------------------------------------------ A15 (Q-203b)


A15_RULING = "the lead's ruling, 2026-12-07"
ROUTING_BASE = "longest_waiting"
#: A15's levels and the vendored D-568 rule each maps to (None: the base, no keyword)
ROUTING: dict[str, str | None] = {
    "longest_waiting": None,
    "round_robin": "fixed_order",
    "closest_to_target": "closest_to_goal",
    "most_room": "most_room",
    "funded_first": "funded_first",
    "evaluation_first": "combine_first",
}
#: what the user does under each level (the playbook's line and the job's provenance)
ROUTING_TEXT: dict[str, str] = {
    "longest_waiting": ("each trade goes to the longest-waiting account that can take it; an account that cannot "
                        "passes it to the next"),                 # the playbook's line before Q-203b, unchanged
    "round_robin": ("each trade is offered to the accounts in a fixed cycle, starting after the account that took the "
                    "last one (D-568 `fixed_order`); one that cannot take it (D-318's `able`) passes it to the next"),
    "closest_to_target": ("each trade is offered first to the account closest to its goal -- an evaluation nearest its "
                          "profit target, a funded account nearest its payout's winning days (D-568 `closest_to_goal`); "
                          "one that cannot take it (D-318's `able`) passes it on, ties to the longest-waiting"),
    "most_room": ("each trade is offered first to the account with the most room above its loss floor at the "
                  "session's start (D-568 `most_room`); one that cannot take it (D-318's `able`) passes it on, ties "
                  "to the longest-waiting"),
    "funded_first": ("each trade is offered to the funded accounts first, then the evaluations (D-568 "
                     "`funded_first`); one that cannot take it (D-318's `able`) passes it on, ties to the "
                     "longest-waiting"),
    "evaluation_first": ("each trade is offered to the evaluations first, then the funded accounts (D-568 "
                         "`combine_first`); one that cannot take it (D-318's `able`) passes it on, ties to the "
                         "longest-waiting"),
}
#: the level refused on the Consistency path, and why
CONSISTENCY_REFUSED = {"closest_to_target": ("its funded progress counts the Standard path's winning days "
                                             "(`rules.std_winning_days`), not the Consistency path's eligibility")}


def routing_rule(a15: Any, *, a5: str) -> str | None:
    """A15's vendored routing rule (`ROUTING`; None for the base), refused for an undeclared level and for
    `closest_to_target` on the Consistency path (`CONSISTENCY_REFUSED`)."""
    a15 = SRP.one_cell(a15)
    if a15 not in ROUTING:
        raise RunnerRefused(f"REFUSED: A15 is one of {tuple(ROUTING)} ({A15_RULING}), got {a15!r}")
    if a5 == "consistency" and a15 in CONSISTENCY_REFUSED:
        raise RunnerRefused(f"REFUSED: A15 {a15!r} with A5 'consistency': {CONSISTENCY_REFUSED[a15]}")
    return ROUTING[a15]


def routing_level(rule: str | None) -> str:
    """The A15 level a vendored rule (or None) stands for: `ROUTING` inverted."""
    for level, r in ROUTING.items():
        if r == rule:
            return level
    raise RunnerRefused(f"REFUSED: the routing rule {rule!r} is no A15 level's")


def check_engine_rules() -> None:
    """Every mapped rule is one of the vendored `shared_days.ROUTING_RULES` (the vendored tree on the path)."""
    from propedge.campaign.shared_days import ROUTING_RULES

    bad = sorted(r for r in ROUTING.values() if r is not None and r not in ROUTING_RULES)
    if bad:
        raise RunnerRefused(f"REFUSED: the A15 rules {bad} are not the engine's D-568 rules {ROUTING_RULES}")


# ------------------------------------------------------------------------------------------------ the base job


#: Q-264 round 9 (3): the vendored files `registered_sizing` and `micro_tick_value` parse (relative to
#: `vendor/stage2`): the registered configuration, the instrument parameters, the fills, the rules ledger, the
#: instruments
PARSED_SOURCES = (REGISTERED_CONFIG, "config/orb_model.yaml", "config/fills.yaml", "config/rules.yaml",
                  "config/instruments.yaml")
_PARSED: dict[tuple, Any] = {}


def parsed_once(what: str, arg: Any, make: Any) -> Any:
    """Q-264 round 9 (3): `make()` parsed once for each content of `PARSED_SOURCES` -- keyed by `what`, `arg` and the
    sha256 of every source's bytes, read at each call, so a changed file is parsed again. `run_unit` read the
    registered sizing and a micro's tick value from the YAML on every unit (the toy design arm's largest per-unit
    setup); the value each call returns is the same parse of the same bytes, so every check made with it is the
    check made before (`check_sizing` compares the job's sizing to it on every unit as before).

    **Shared, and keyed without the parser** (Q-264 round 9, the red team's m-3): every caller with the same key gets
    the one object first made -- immutable here (`SizingRule` and its ladder are frozen dataclasses of tuples,
    strings and numbers; a tick value is a float), so no caller can change another's -- and the key omits `make`, so
    a test that patches the parser (`orb_kit.params`, `score_fv3_grid.sizing_rule`) is served the earlier parse
    unless it clears `_PARSED` or plants a changed source."""
    import hashlib

    from extended import VENDOR_STAGE2

    key = (str(what), arg, tuple(hashlib.sha256((VENDOR_STAGE2 / r).read_bytes()).hexdigest() for r in PARSED_SOURCES))
    if key not in _PARSED:
        _PARSED[key] = make()
    return _PARSED[key]


def registered_sizing(tick_value: float) -> Any:
    """The registered job's sizing rule (`score_fv3_grid.sizing_rule` on `REGISTERED_CONFIG`): its room cap, its
    stand-aside, its tier and headroom, its fee at the contracts held (parsed once for each content of its sources,
    `parsed_once`; the rule is a frozen dataclass)."""
    from extended import VENDOR_STAGE2, use_vendored_stage2

    use_vendored_stage2()
    import score_fv3_grid as gf

    return parsed_once("registered_sizing", float(tick_value),
                       lambda: gf.sizing_rule(gf.config(VENDOR_STAGE2 / REGISTERED_CONFIG), float(tick_value)))


def micro_tick_value() -> float:
    """A micro's dollars a tick (`orb_kit.params("NQ")`), the blocks' and the stand-aside floor's unit (parsed once
    for each content of its sources, `parsed_once`)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.data.orb_kit import params

    def make() -> float:
        q = params("NQ")
        return float(q["micro_tick"]) * float(q["micro_point_value"])

    return parsed_once("micro_tick_value", None, make)


@dataclass(frozen=True)
class BaseJob:
    """The job's parts no lever moves: the ledger's rules, the bankroll, the payout lag, the conduct model at the verdict
    (placement off, 0 % denial), the horizons, the draws' routing flags and the registered sizing."""

    rules: Any
    sizing: Any
    initial_bankroll: float
    payout_lag_days: int
    seed: int
    tick_value: float
    conduct: Any = None
    combine_max_days: int = 2000
    funded_horizon_days: int = 100_000
    draws: Mapping[str, Any] = field(default_factory=lambda: {"mode": "rotation", "flip": None, "route_able": True,
                                                              "one_at_a_time": 5.0, "hold_to_own_exit": True})


def base_job(*, seed: int, bankroll: float) -> BaseJob:
    """The base job on the verified ledger (`rules_from_ledger`), Aeropay's lag (A21), the registered sizing."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import ConductModel
    from propedge.campaign.payout_method import payout_method_terms
    from propedge.contract.adapter import rules_from_ledger
    from propedge.contract.rules import load_rules

    tv = micro_tick_value()
    lag = int(payout_method_terms(HELD_CELLS["A21"], ledger=load_rules()).lag_days)
    return BaseJob(rules=rules_from_ledger(), sizing=registered_sizing(tv), initial_bankroll=float(bankroll),
                   payout_lag_days=lag, seed=int(seed), tick_value=tv,
                   conduct=ConductModel(rtp=False, enforcement_p=0.0))


def check_sizing(sizing: Any, tick_value: float, args: Mapping[str, Any] | None = None) -> None:
    """Refuse a draw sizing that is not the registered job's: its room cap and stand-aside set, every field equal.
    Q-304 #18: one declared variant admitted -- the registered sizing with its room cap on the funded kind too -- and
    only on a job carrying the combined family's conventions with it on (`args`; `combined_conventions.
    declared_sizing_ok`, duck-typed through the conventions' own method)."""
    want = registered_sizing(tick_value)
    if getattr(sizing, "room_cap", None) is None or getattr(sizing, "stand_aside", None) is None:
        raise RunnerRefused("REFUSED (E-315 (3)): the design's draw sets no room cap or no stand-aside; the survey's job "
                            "sets both as the registered job does (score_fv3_grid.py 1256-1257)")
    conv = None if args is None else args.get(SRP.CONV_KEY)
    if conv is not None and sizing != want:
        if not getattr(type(conv), "IS_CONVENTIONS", False) or not conv.sizing_ok(sizing, want):
            raise RunnerRefused(f"REFUSED (E-315 (3), Q-304 #18): the design's sizing {sizing!r} is neither the "
                                f"registered job's {want!r} nor its declared room-capped variant")
        return
    if sizing != want:
        raise RunnerRefused(f"REFUSED (E-315 (3)): the design's sizing {sizing!r} is not the registered job's {want!r}")


# ------------------------------------------------------------------------------------------------ the mapping


def _lever(design: Mapping[str, Any], key: str) -> Any:
    if key not in design or design[key] is None:
        raise RunnerRefused(f"REFUSED: the design carries no value for {key} ({RUNNER_MAP.get(key, 'a lever')})")
    return design[key]


def _whole(x: Any, key: str, lo: int) -> int:
    if isinstance(x, bool) or float(x) != int(float(x)) or int(float(x)) < lo:
        raise RunnerRefused(f"REFUSED: {key} is a whole number of at least {lo}, got {x!r}")
    return int(float(x))


def prices(a4: str) -> tuple[float, float]:
    """A4's (subscription, activation): each price path's from `levers_terms` (the record and the ledger)."""
    from extended import levers_terms as LT

    if a4 == "standard":
        return LT.standard_prices()
    if a4 == "naf":
        return LT.naf_prices()
    raise RunnerRefused(f"REFUSED: A4 is one of ('standard', 'naf'), got {a4!r}")


def month_sessions() -> int:
    """RD-05's month in sessions (A11's window, `lever_space` A11's detail)."""
    from extended import modes_terms as M

    return int(M.declared("month"))


def funded_class(a18: str) -> type | None:
    """A18's funded-account class: `elig` the vendored account (None), `lock` RD-02's `PPLock`."""
    if a18 == "elig":
        return None
    if a18 == "lock":
        from extended import payout_policy as PP

        return PP.cell_class("lock")
    raise RunnerRefused(f"REFUSED: A18 is one of {A18_RULES}, got {a18!r}")


#: Q-297b item 3 (E-411 (2), E-412 (3)): the registered state table S4's rule reads -- P-16's policy, its file the one
#: the vendored D-509 script fixes by LF sha256 (`a3_brk30_cb20.NOCLOSE_POLICIES_SHA256`, read from its text, never
#: typed here); `paid` = PAID_TABLE asks a paid account for the table's leaf at its own state, read live by the engine
POLICY_FILE_REL = "vendor/stage2/results/state_policy_v12_noclose_policies.json"
POLICY_PIN_REL = "vendor/stage2/scripts/a3_brk30_cb20.py"
POLICY_ID = "state_dp_e-0.050_lamstar_noclose"
PAID_TABLE = "table"


def registered_table() -> Any:
    """P-16's registered state table as the vendored `RiskPolicy.from_dict` loads it, refused unless its file hashes
    (LF) to the sha256 the vendored D-509 script fixes."""
    import hashlib
    import json
    from pathlib import Path

    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import RiskPolicy

    root = Path(__file__).resolve().parent.parent
    pin = re.search(r'^NOCLOSE_POLICIES_SHA256 = "([0-9a-f]{64})"', (root / POLICY_PIN_REL).read_text("utf-8"), re.M)
    raw = (root / POLICY_FILE_REL).read_bytes().replace(b"\r\n", b"\n")
    if pin is None or hashlib.sha256(raw).hexdigest() != pin.group(1):
        raise RunnerRefused(f"REFUSED (Q-297b item 3): {POLICY_FILE_REL} is not the file D-509 fixes by LF sha256")
    return RiskPolicy.from_dict(json.loads(raw.decode("utf-8"))[POLICY_ID])


def paid_node(w_after: float, max_trades: int | None) -> Any:
    """E-412 (3): the registered table's paid branch, every tier as registered, each leaf's dollars and its no-trade
    rule kept (`max_trades` 0 stays 0; a trading leaf takes `max_trades`, A3's) and its R replaced by `w_after`, S2's
    third w (the leaf's R not read). Refused on a leaf that is not a plain strategy leaf (abandon, flip, collect)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import Leaf, Phase, Tiers

    def rebuilt(node: Any) -> Any:
        if isinstance(node, Leaf):
            if node.abandon or node.source != "strategy":
                raise RunnerRefused(f"REFUSED (Q-297b item 3): the registered paid leaf {node.name!r} is not a plain "
                                    "strategy leaf")
            mt = 0 if node.max_trades == 0 else max_trades
            return dataclasses.replace(node, rr=float(w_after), max_trades=mt)
        if isinstance(node, Tiers):
            return Tiers(node.on, tuple((f, rebuilt(c)) for f, c in node.tiers), name=node.name)
        if isinstance(node, Phase):
            raise RunnerRefused("REFUSED (Q-297b item 3): the registered paid branch holds a phase node")
        raise RunnerRefused(f"REFUSED (Q-297b item 3): an unknown policy node {type(node).__name__}")

    paid = getattr(registered_table().root, "paid", None)
    if paid is None:
        raise RunnerRefused("REFUSED (Q-297b item 3): the registered table has no paid branch")
    return rebuilt(paid)


def policy_for(protocol: Any, a3: str, phase_w: Any = None, funded_cls: Any = None, *, funded_after_risk: Any = None,
               paid: Any = None, cap_one: bool = False) -> Any:
    """The design's risk policy: the protocol's two legs at its R (every leaf reads it, `with_rr`), each leaf's session
    trade limit A3's (`one`: one trade an account an engine session, the trading day; `all` and `cap`: the protocol's
    slots) -- A3 as E-321 (5) rules it (the module docstring).

    **Q-203c, per-phase w** (`phase_w` a `survey_route.PhaseW`; None the one-w policy above, unchanged): the evaluation
    leg at the evaluation's w; the funded leg a balance table -- exactly the funded account's start balance
    (`survey_route.funded_start_balance` of the path's funded class `funded_cls`: no trade has moved it, its opening
    trade is next) at the opening's w, every other balance at the after's -- and paid accounts at the after's. A3 must
    be `one` (the opening is one trade; the policy decides R once a session).

    **Q-297b item 3, per-phase funded dollars** (E-411 (2), E-412 (3); None for both: the policies above, unchanged):
    `funded_after_risk` the asked risk of every funded trade after the opening until the first payout (the opening's is
    the protocol's `funded_risk`); `paid` = `PAID_TABLE` a paid account takes the registered table's leaf at its own
    state (`paid_node`: its dollars, no trade where it trades none, its R the after's w). Either given builds the
    balance table even at one w for every phase (A3 `one` required); the after leaf at the opening's dollars and no
    paid read is the table above exactly.

    **Q-304 #7, `cap_one`** (False: everything above, unchanged): A3 `cap` at one trade an account a session -- every
    leaf's max_trades 1, as `one`'s, the protocol's D-313 cap on (`job_args`) -- admitted wherever `one` is (a per-phase
    w, the per-phase dollars). Named only with A3 `cap`."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import NO_LINE, Leaf, Phase, RiskPolicy, Tiers

    if a3 not in A3_RULES:
        raise RunnerRefused(f"REFUSED: A3 is one of {A3_RULES}, got {a3!r}")
    if cap_one and a3 != "cap":
        raise RunnerRefused(f"REFUSED (Q-304 #7): cap_one names A3 'cap', got {a3!r}")
    mt = 1 if a3 == "one" or cap_one else None
    one = a3 == "one" or cap_one                                 # one trade an account a session
    if paid not in (None, PAID_TABLE):
        raise RunnerRefused(f"REFUSED (Q-297b item 3): a paid account reads {PAID_TABLE!r} or nothing, got {paid!r}")
    if paid is None and funded_after_risk is not None and float(funded_after_risk) == float(protocol.funded_risk):
        funded_after_risk = None                                 # one dollar figure, no paid read: master's policy
    s4 = funded_after_risk is not None or paid is not None
    if s4:                                                       # Q-297b item 3: the per-phase dollars
        r_after = float(funded_after_risk) if funded_after_risk is not None else float(protocol.funded_risk)
        if not (math.isfinite(r_after) and r_after > 0):
            raise RunnerRefused(f"REFUSED (Q-297b item 3): the after-opening risk is positive, got {funded_after_risk!r}")
        if phase_w is None:                                      # one w for every phase: the table still pivots
            w = float(protocol.combine_rr)
            phase_w = SR.PhaseW(evaluation=w, funded_open=w, funded_after=w)
    if phase_w is not None:                                      # Q-203c
        if not one:
            raise RunnerRefused(f"REFUSED (Q-203c): a per-phase w needs A3 'one' (the funded opening is one trade; the "
                                f"policy decides R once a session), got {a3!r}")
        pw = phase_w
        start = SR.funded_start_balance(funded_cls)
        r_after = float(funded_after_risk) if funded_after_risk is not None else protocol.funded_risk
        after = Leaf("funded after", r_after, pw.funded_after, max_trades=mt)
        opening = Leaf("funded opening", protocol.funded_risk, pw.funded_open, max_trades=mt)
        funded = Tiers("balance", ((-NO_LINE, after), (start, opening), (math.nextafter(start, math.inf), after)),
                       name="opening")
        paid_n = after if paid is None else paid_node(pw.funded_after, mt)
        p = RiskPolicy(id=f"survey:{protocol.name}:{a3}:phases" + (":s4" if s4 else ""),
                       description="the design's legs at each phase's w: the evaluation, the funded opening, after it "
                                   "(Q-203c)" + ("; the funded dollars by phase, the paid leaf the registered table's "
                                                 "at its state (Q-297b item 3)" if s4 else ""),
                       root=Phase(combine=Leaf("combine base", protocol.combine_risk, pw.evaluation, max_trades=mt),
                                  funded=funded, paid=paid_n))
        p.validate()
        return p
    p = RiskPolicy(id=f"survey:{protocol.name}:{a3}", description="the design's fixed legs at its R (F-13)",
                   root=Phase(combine=Leaf("combine base", protocol.combine_risk, protocol.combine_rr, max_trades=mt),
                              funded=Leaf("funded base", protocol.funded_risk, protocol.funded_rr, max_trades=mt)))
    p.validate()
    return p


@dataclass(frozen=True)
class DesignJob:
    """One design's job: its route, its firm path arguments (`draws`, `path`, `seed`), its lever options and where
    every lever went (`provenance`)."""

    design: Mapping[str, Any]
    route: Any
    args: Mapping[str, Any]
    levers: Any
    provenance: Mapping[str, str]
    min_rpc: float = 0.0                       # the causal out-of-room threshold (`causal_min_rpc`)


def job_args(design: Mapping[str, Any], base: BaseJob, *, trades_per_day: int, name: str = "survey",
             phase_w: Any = None, dll: Any = None, funded_after: Any = None, paid: Any = None, a3_cap_one: bool = False
             ) -> tuple[dict[str, Any], Any, dict[str, str]]:
    """(args, levers, provenance): the design's firm-path arguments on the base job (the module docstring).
    `phase_w` (Q-203c) a w for each phase (`survey_route.phase_w_of`; None or one w for all: the one-w job unchanged).
    `dll` (Q-282) A14, the DLL election (`dll_election.LEVELS`; None or `none`: the job unchanged).
    `funded_after` and `paid` (Q-297b item 3; `policy_for`): the asked risk after the funded opening (S4 the
    opening's) and the paid accounts' read of the registered table (`PAID_TABLE`); None for both: the job unchanged.
    `a3_cap_one` (Q-304 #7; `policy_for`'s `cap_one`): A3 `cap` at one trade an account a session; False: unchanged."""
    from extended import dll_election as DE
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import CombineAccount, FundedAccount
    from propedge.campaign.protocols import Protocol

    for lever, cell in DECLARED_READINGS.items():
        got = design.get(lever, cell)
        if got != cell:
            raise RunnerRefused(f"REFUSED: {lever} is read at its declared {cell!r}; the design carries {got!r}, which "
                                "no path maps")
    for lever, cell in HELD_CELLS.items():
        if lever in WIRED:                                       # Q-203b: read below, every declared level
            continue
        got = design.get(lever, cell)
        got = got[0] if isinstance(got, (tuple, list)) and len(got) == 1 else got   # a fixed lever's one cell
        if got != cell:
            raise RunnerRefused(f"REFUSED: {lever} is held at {cell!r}, the design carries {design[lever]!r}")
    w = float(_lever(design, "S2"))
    r_e, r_f = float(_lever(design, "S3")), float(_lever(design, "S4"))
    if not (math.isfinite(w) and w > 0 and math.isfinite(r_e) and r_e > 0 and math.isfinite(r_f) and r_f > 0):
        raise RunnerRefused(f"REFUSED: S2, S3 and S4 are positive, got {w!r}, {r_e!r}, {r_f!r}")
    a3 = str(_lever(design, "A3"))
    a5 = str(_lever(design, "A5"))
    seats = _whole(_lever(design, "A6"), "A6", 1)
    combines = _whole(_lever(design, "A7"), "A7", 1)
    a8 = str(_lever(design, "A8"))
    if a8 not in A8_STOP_BUYING:
        raise RunnerRefused(f"REFUSED: A8 is one of {sorted(A8_STOP_BUYING)}, got {a8!r}")
    sub, act = prices(str(_lever(design, "A4")))
    budget = _whole(_lever(design, "A11"), "A11", 1)
    if a5 == "consistency" and str(_lever(design, "A18")) != "elig":
        raise RunnerRefused("REFUSED (E-321 (3)): A18 is inactive on the Consistency path (one cell, the vendored "
                            f"account); the design carries {design['A18']!r}")
    cls = funded_class(str(_lever(design, "A18")))
    try:                                                         # Q-203c: None is the one-w job, unchanged
        pw = SR.phase_w_of(phase_w, w)
    except SR.RouteRefused as e:
        raise RunnerRefused(str(e)) from e
    holds = bool(base.draws.get("hold_to_own_exit")) or base.draws.get("one_at_a_time") is not None
    if pw is not None and not holds:
        raise RunnerRefused("REFUSED (Q-203c m-6): a per-phase w holds each position to its own exit -- a block's one "
                            "exit_t is the evaluation's w's, so a funded trade at another w would close there "
                            "(D-349, D-351): the base's draws need hold_to_own_exit or one_at_a_time (D-429)")
    try:                                                         # Q-282: A14, the DLL election
        a14 = DE.level(dll)
        election = DE.election_terms(base.rules) if a14 == DE.ELECTED else None
    except DE.ElectionRefused as e:
        raise RunnerRefused(str(e)) from e
    a15, a17 = (SRP.one_cell(design.get(k, HELD_CELLS[k])) for k in WIRED)
    try:                                                         # Q-203b: A15 and A17 wired
        routing = routing_rule(a15, a5=a5)
        check_engine_rules()
        state = SRP.state_sizing(a17, a4=str(_lever(design, "A4")), a5=a5, tick_value=base.tick_value,
                                rules=base.rules, election=election)
    except SRP.ReplayRefused as e:
        raise RunnerRefused(str(e)) from e
    if state is not None and bool(getattr(base.conduct, "rtp", False)):
        # Q-297b item 4 (E-405 (4) m-2): refused with the election too -- an RTP-placed account activates on the
        # Consistency path, while A17's funded goal reads A5 alone, so it would size toward the other path's cap
        raise RunnerRefused("REFUSED (Q-203b, Q-282, E-405 (4) m-2): A17 under the Responsible Trading Program is "
                            "refused, with or without the DLL election: a daily loss limit reaches the vendored "
                            "accounts mid-path unbound to A17's draw, and an RTP-placed account pays on the "
                            "Consistency path while A17's funded goal is read from A5 alone")
    if election is not None:                                     # Q-282: the elected classes, A18's inside
        cls = DE.elected_class(FundedAccount if cls is None else cls, election.dll)
    tpd = _whole(trades_per_day, "trades_per_day", 1)
    params = dict(PROTOCOL_PARAMS)
    params["consistency_cap_exits"] = a3 == "cap"
    f_rr = w if pw is None else pw.funded_after                  # Q-203c: the funded leg's resting w
    try:
        proto = Protocol(name=name, combine_rr=w, combine_risk=r_e, funded_rr=f_rr, funded_risk=r_f,
                         trades_per_day=tpd, payout_path=a5, max_concurrent_accounts=seats, params=params)
    except Exception as e:                                       # a tier-1 refusal of the protocol is a defect
        raise RunnerRefused(f"REFUSED: the design's protocol is refused: {e}") from e
    one = {"cap_one": True} if a3_cap_one else {}               # Q-304 #7: nothing passed otherwise
    if funded_after is None and paid is None:
        policy = policy_for(proto, a3, **one) if pw is None else policy_for(proto, a3, pw, cls, **one)
    else:                                                        # Q-297b item 3: the funded dollars by phase
        policy = policy_for(proto, a3, pw, cls, funded_after_risk=funded_after, paid=paid, **one)
    rules = base.rules if election is None else DE.elected_rules(base.rules, election)   # Q-282: the caps doubled
    path = dict(edge=0.0, rules=rules, initial_bankroll=float(base.initial_bankroll), max_concurrent_accounts=seats,
                subscription=float(sub), billing_days=int(rules.billing_days), activation=float(act),
                payout_lag_days=int(base.payout_lag_days), max_concurrent_combines=combines, max_total_accounts=None,
                stop_buying_when_queued=A8_STOP_BUYING[a8], conduct=base.conduct,
                combine_max_days=int(base.combine_max_days), funded_horizon_days=int(base.funded_horizon_days),
                record_trades=True, risk_policy=policy, purchase_budget=(budget, month_sessions()))
    if cls is not None:
        path["funded_account_cls"] = cls
    if election is not None:                                     # Q-282: every evaluation bought carries the limit
        path["combine_account_cls"] = DE.elected_class(CombineAccount, election.dll)
    draws = {"protocol": proto, **dict(base.draws), "sizing": base.sizing}
    if routing is not None:                                      # Q-203b: the base adds no keyword
        draws["routing_rule"] = routing
    check_sizing(draws["sizing"], base.tick_value)
    try:
        lv = SRP.levers_of(design, a9=DECLARED_READINGS["A9"])
    except SRP.ReplayRefused as e:
        raise RunnerRefused(str(e)) from e
    prov = {k: RUNNER_MAP[k] for k in RUNNER_MAP}
    prov.update({k: HELD_TEXT.get(k, f"held at {v!r}") for k, v in HELD_CELLS.items()})
    prov["joint_cap"] = JOINT_CAP
    if a3_cap_one:                                               # Q-304 #7: the base adds nothing
        prov["A3"] = A3_CAP_ONE_TEXT
    prov.update({k: f"declared reading {v!r}" for k, v in DECLARED_READINGS.items()})
    if a15 != HELD_CELLS["A15"]:
        prov["A15"] = f"wired (Q-203b): {a15!r} -- {ROUTING_TEXT[a15]}"
    if a17 != HELD_CELLS["A17"]:
        prov["A17"] = f"wired (Q-203b): {a17!r} -- {SRP.STATE_TEXT[a17]}"
    if pw is not None:                                           # Q-203c: the one-w job adds nothing
        prov["S2"] = (f"per-phase w (Q-203c): the evaluation {pw.evaluation:g} (S2), the funded opening trade "
                      f"{pw.funded_open:g}, the funded trades after it {pw.funded_after:g} -- policy_for's balance "
                      "table, one trade an account a session")
    if election is not None:                                     # Q-282: the base adds nothing
        prov[DE.DESIGN_KEY] = f"elected (Q-282): {DE.TEXT} -- {election.source}"
    if policy.id.endswith(":s4"):                                # Q-297b item 3: the base adds nothing
        prov["S4"] = (f"by phase (Q-297b item 3): the funded opening {r_f:g}, after it {float(funded_after or r_f):g}"
                      + (f"; a paid account the registered table's leaf at its own state ({POLICY_ID}, its R "
                         "not read)" if paid is not None else ""))
    out = {"seed": int(base.seed), "draws": draws, "path": path}
    if state is not None:                                        # Q-203b: the base adds no key
        out["state_sizing"] = state
    if election is not None:                                     # Q-282: the base adds no key
        out["dll_election"] = election
    return out, lv, prov


def _job_key(design: Mapping[str, Any], key: str, given: Any) -> Any:
    """Q-203c m-1, Q-282: a job key's value -- the design's own (`survey_parts.JOB_KEYS`), or the keyword -- refused
    when both are given and differ (the design dict is what the survey's caches and ids key on)."""
    own = design.get(key)
    if given is None:
        return own
    if own is not None and own != given:
        raise RunnerRefused(f"REFUSED (m-1): the design carries {key} = {own!r} and the call {given!r}")
    return given


def design_job(design: Mapping[str, Any], rspace: SS.Space, *, base: BaseJob, side_rules: Mapping[str, Any],
               source_params: Mapping[str, Mapping[str, Any]], trades_per_day: int = 1,
               phase_w: Any = None, dll: Any = None, band: Any = None, a3_cap_one: bool = False) -> DesignJob:
    """The survey design's route (`survey_parts.expand` onto the route's space, then `survey_route.route`) and its job
    (`job_args`). `trades_per_day` is raised to the table's busiest day by `prepare`. `phase_w` (Q-203c) a w for each
    phase, carried by the route and the job alike (None, or one w for all: the one-w job unchanged). `dll` (Q-282)
    A14, the DLL election (None or `none`: the job unchanged). `band` (Q-297b item 9) the route's band rule
    (`survey_route.ONE_BAND` one band for every design; None, master's: each design's own).

    **The job keys in the design** (Q-203c's red team m-1): a design dict may carry each as a key of its own
    (`survey_parts.JOB_KEYS`: `phase_w`, A14) -- the survey's only channel for them -- so every id and cache the survey
    keys on the design dict (`search_space.design_id`: its table, prune and preparation caches) tells two designs that
    differ only there apart. The route reads the design without them (`survey_parts.expand` drops them)."""
    phase_w = _job_key(design, SP.PHASE_W_KEY, phase_w)
    dll = _job_key(design, SP.DLL_KEY, dll)
    funded_after = design.get(SP.FUNDED_AFTER_KEY)               # Q-297b item 3: the design's own keys only
    paid = design.get(SP.PAID_KEY)
    wired = {k: design[k] for k in (SP.ROUTING_KEY, SP.STATE_KEY) if design.get(k) is not None}   # Q-297b item 5
    rd = SP.expand(rspace, design)
    from extended import dll_election as DE

    try:                                                         # the runner's refusal, before the route reads A14
        DE.level(dll)
    except DE.ElectionRefused as e:
        raise RunnerRefused(str(e)) from e
    rt = SR.route(rspace, rd, side_rules=side_rules, source_params=source_params, phase_w=phase_w, dll=dll,
                  band=band)
    unused = sorted(k for k in rt.firm_levers if k not in RUNNER_MAP and k not in HELD_CELLS
                    and k not in DECLARED_READINGS)
    if unused:
        raise RunnerRefused(f"REFUSED: the route passed the firm path levers {unused}, which the runner does not map")
    ws = sorted({float(sl.w) for sl in rt.slots})
    if ws != [float(_lever(design, "S2"))]:
        raise RunnerRefused(f"REFUSED: the route's components read the w {ws}, not the design's one S2")
    args, lv, prov = job_args({**rt.firm_levers, "S2": design["S2"], **wired}, base, trades_per_day=trades_per_day,
                              phase_w=rt.phase_w, dll=dll, funded_after=funded_after, paid=paid,
                              **({"a3_cap_one": True} if a3_cap_one else {}))
    return DesignJob(dict(design), rt, args, lv, prov, causal_min_rpc(rt, base.tick_value))


class CausalThreshold(float):
    """Q-238 (the red team's m-7): an out-of-room threshold **from a declared causal rule** -- a float (every reader
    takes it as its value) carrying its rule (`source`), made only by this module's `causal_min_rpc` (a design's S1
    floor) and `arm_min_rpc` (a baseline's declared stops). The fast path's room-cap role gate
    (`topstep_coverage.causal_threshold`) admits only this type: a bare number -- one computed from a window's log, say
    -- never relaxes it."""

    source: str

    def __new__(cls, value: float, source: str, _token: object = None):
        if _token is not _THRESHOLD_ISSUER:
            raise RunnerRefused("REFUSED (m-7): a CausalThreshold is made only by survey_runner's declared rules "
                                "(causal_min_rpc, arm_min_rpc)")
        obj = super().__new__(cls, float(value))
        obj.source = str(source)
        obj._q238_issuer = _THRESHOLD_ISSUER
        return obj

    def __repr__(self) -> str:
        return f"CausalThreshold({float(self)!r}, {self.source!r})"


_THRESHOLD_ISSUER = object()


def is_declared_threshold(v: Any) -> bool:
    """`v` is a CausalThreshold this module's declared rules made (m-7)."""
    return type(v) is CausalThreshold and getattr(v, "_q238_issuer", None) is _THRESHOLD_ISSUER


def causal_min_rpc(rt: Any, tick_value: float) -> float:
    """The smallest risk a micro the design's own rule can ever issue (E-321 ruling 1): every component's stop is
    S1's k x T(d), issued only at or above the stop caps' floor and the design's band's floor (`survey_route.stop_on`,
    `survey_route.limits(rt)`'s `lo_ticks`, Q-264), so that least stop's ticks times a micro's dollars a tick --
    fixed from the declaration, before any day is read."""
    from extended import survey_route as SR

    if not rt.slots or any(not (sl.k > 0) for sl in rt.slots):
        raise RunnerRefused("REFUSED: a component without S1's range-scaled stop: no causal threshold is declared")
    return CausalThreshold(int(SR.limits(rt)["lo_ticks"]) * float(tick_value),
                           "the design's least stop (survey_route.limits lo_ticks: the caps' floor and its band's)",
                           _THRESHOLD_ISSUER)


#: E-323 m2-3 (E-325 (2)): each baseline arm's declared stop rule, the source its stops are read from, each agreeing
#: with a second, independent statement of the same rule (`arm_stops`)
ARM_STOP_RULES = {
    "p14": "propedge.research.resolved_coin.RUNGS (FV3-C's rungs in MNQ ticks), agreeing with the least of "
           "vendor/stage2/config/fv3_corrected_portfolio.yaml ladder.stops_ticks",
    "p15": "scripts/rc_dev_test.py P15.stop_ticks (P-15's registered spec, one fixed stop), agreeing with its cell id "
           "rc_dev_test.CELL (rc_s<stop>_all) and lying on FV3-C's rungs (resolved_coin.RUNGS, the 25-point rung its "
           "spec describes)",
    "p16": "scripts/rc150_dev_test.py SPEC.stop_ticks (P-16's registered spec, one fixed stop), agreeing with "
           "rc150_dev_test.STOP, its cell id rc150_dev_test.CELL and scripts/pfa_screen.py P16_STOP_TICKS (D-544)",
    "naive_coin": "extended/h4_coin_source.py P16_STOP_TICKS (the stop H4's naive coin is built at, "
                  "scripts/h4_rebaseline.py build_naive_coin_bundle; H4's declaration: P-16's registered shape), "
                  "agreeing with P-16's registered stop (rc150_dev_test.SPEC.stop_ticks, pfa_screen.P16_STOP_TICKS)",
}
_CELL_STOP = re.compile(r"rc_s(\d+)_all")


def _cell_stop(cell: str) -> int:
    m = _CELL_STOP.fullmatch(str(cell))
    if not m:
        raise RunnerRefused(f"REFUSED: the cell id {cell!r} names no stop (rc_s<stop>_all)")
    return int(m.group(1))


def arm_stops(arm: str) -> tuple[int, ...]:
    """E-323 m2-3: every stop (ticks) a baseline arm's own declared rule can issue (`ARM_STOP_RULES`), read from its
    declaration and refused unless a second statement of the same rule agrees -- the rule the search years' stop-column
    check (`extended/stop_columns.py`) holds each baseline's trades to. P-14: FV3-C's rungs, their least the registered
    ladder's least; P-15: its spec's one stop, its cell id's, on FV3-C's rungs; P-16: its spec's one stop, its module's
    `STOP`, its cell id's and `pfa_screen.P16_STOP_TICKS`; the naive coin: the stop H4 builds it at, P-16's registered
    one. Any other arm refuses."""
    if arm not in ARM_STOP_RULES:
        raise RunnerRefused(f"REFUSED: no declared stop rule is read for arm {arm!r} ({sorted(ARM_STOP_RULES)})")
    from extended import VENDOR_STAGE2, use_vendored_stage2

    use_vendored_stage2()
    from propedge.research import resolved_coin as rc

    rungs = tuple(sorted(int(x) for x in rc.RUNGS))
    if arm == "p14":
        import score_fv3_grid as gf

        ladder = [int(x) for x in gf.config(VENDOR_STAGE2 / REGISTERED_CONFIG)["ladder"]["stops_ticks"].values()]
        if not rungs or min(rungs) != min(ladder):
            raise RunnerRefused(f"REFUSED: P-14's rungs {list(rungs)} and the registered ladder {ladder} disagree on "
                                "the least")
        return rungs
    if arm == "p15":
        import rc_dev_test as D

        s = int(D.P15.stop_ticks)
        if not (_cell_stop(D.CELL) == _cell_stop(D.P15.cell) == s) or s not in rungs:
            raise RunnerRefused(f"REFUSED: P-15's spec stop {s}, its cell {D.CELL!r} and FV3-C's rungs {list(rungs)} "
                                "disagree")
        return (s,)
    import pfa_screen as PS
    import rc150_dev_test as R150

    p16 = int(R150.SPEC.stop_ticks)
    if not (p16 == int(R150.STOP) == _cell_stop(R150.CELL) == _cell_stop(R150.SPEC.cell) == int(PS.P16_STOP_TICKS)):
        raise RunnerRefused(f"REFUSED: P-16's spec stop {p16}, its STOP {R150.STOP}, its cell {R150.CELL!r} and "
                            f"pfa_screen.P16_STOP_TICKS {PS.P16_STOP_TICKS} disagree")
    if arm == "p16":
        return (p16,)
    from extended import h4_coin_source as CS

    if int(CS.P16_STOP_TICKS) != p16:
        raise RunnerRefused(f"REFUSED: the naive coin's build stop {CS.P16_STOP_TICKS} is not P-16's registered {p16}")
    return (int(CS.P16_STOP_TICKS),)


def arm_min_rpc(arm: str, tick_value: float) -> float:
    """E-323 m2-3: the causal threshold of a baseline arm -- the least stop its own declared rule can issue
    (`arm_stops`), read from its declaration, times a micro's dollars a tick. Every arm of `ARM_STOP_RULES` has one
    (E-325 (2): P-15, P-16 and the naive coin read as P-14 is); any other refuses."""
    return CausalThreshold(min(arm_stops(arm)) * float(tick_value), f"arm {arm}'s declared stops (arm_stops)",
                           _THRESHOLD_ISSUER)


# ------------------------------------------------------------------------------------------------ item 3: the calls


def refuse_flip(policy: Any) -> None:
    """Item 3: a flip leaf refused by name before the job is built (A1 and A2 held at steady; no flip stream wired)."""
    for leaf, phases in SR._policy_leaves(policy):
        if str(getattr(leaf, "source", "strategy")) == SR.FLIP_SOURCE:
            raise RunnerRefused(f"REFUSED (item 3): leaf {leaf.name!r} ({sorted(phases)}) is a flip leaf: the survey's "
                                "race reads no flip stream (A1 and A2 are held at steady)")


@dataclass
class Prepared:
    """A design's job on one history: the route's table, its facts (`survey_route.facts`), the blocks, the dates."""

    job: DesignJob
    table: Any
    facts: Mapping[tuple[int, int], Any]
    blocks: Sequence[Any]
    dates: tuple[str, ...]
    args: Mapping[str, Any]
    policy_report: Mapping[str, Any]


def _gate_blocks(table: Any, dates: Sequence[str], tick_value: float) -> list:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    import score_fv3_grid as gf
    import zero_edge_decomposition as zd

    keys = sorted({1.0, *[float(r) for r in table.rr_grid]})
    blocks, used = gf.gate_blocks(zd.pad(table.trades, keys), list(dates), float(tick_value), keys,
                                  require_sides=True, require_exits=True)
    if int(used) != len(table.trades):
        raise RunnerRefused("REFUSED: the blocks hold a different number of trades than the route's table")
    return list(blocks)


def check_block_times(table: Any, blocks: Sequence[Any], dates: Sequence[str]) -> list[str]:
    """Q-264 round 8: every trade day's block carries each trade's entry and exit time from the route's own walk at the
    trade's own w -- `entry_t` the table's fill bar, `exit_t` and `exit_by_rr` at the own w (`aux["rr"]`) the table's
    `exit_t_<w>` (the walk's exit bar, `survey_route.build`), finite, the exit at or after the entry -- in the order
    `score_fv3_grid.gate_blocks` lays a day (by entry, stable); each block holds exactly its day's trades. What the
    holding (D-351) and the one-at-a-time rule (D-429) read; never defaulted. The problems, empty when all hold."""
    import numpy as np

    t, a = table.trades, table.aux
    pw = getattr(table, "phase_w", None)
    out: list[str] = []
    if len(blocks) != len(dates):
        return [f"{len(blocks)} blocks for {len(dates)} sessions"]
    by: dict[str, list[int]] = {}
    for p, d in (enumerate(t["date"].astype(str)) if len(t) else ()):
        by.setdefault(d, []).append(p)
    if set(by) - {str(d) for d in dates}:
        out.append(f"trades on {len(set(by) - {str(d) for d in dates})} day(s) outside the sessions")
    for i, d in enumerate(dates):
        rows, b = by.get(str(d), []), blocks[i]
        if len(b) != len(rows):
            out.append(f"{d}: the block holds {len(b)} trade(s), the table {len(rows)}")
            continue
        if not rows:
            continue
        if b.entry_t is None or b.exit_t is None or b.exit_by_rr is None:
            out.append(f"{d}: a trade day without its entry and exit times (D-159, D-351)")
            continue
        rows = [rows[k] for k in np.argsort(t["entry_t"].to_numpy(float)[rows], kind="stable")]
        for j, p in enumerate(rows):
            w = float(a["rr"].iloc[p])
            ent, ex = float(t["entry_t"].iloc[p]), float(t[f"exit_t_{w:g}"].iloc[p])
            got = (float(b.entry_t[j]), float(b.exit_t[j]),
                   float(np.asarray(b.exit_by_rr[w])[j]) if w in b.exit_by_rr else float("nan"))
            if not (np.isfinite(ent) and np.isfinite(ex) and ex >= ent):
                out.append(f"{d} trade {j}: the walk's entry {ent} and exit {ex} at its own w {w:g}")
            elif got != (ent, ex, ex):
                out.append(f"{d} trade {j}: the block's entry, exit and exit at w {w:g} are {got}, the walk's "
                           f"{(ent, ex, ex)}")
            tr = getattr(table, "table_rs", None)                # Q-306d: and at every R of a solved table's grid
            for w2 in (pw.ws if pw is not None else tuple(tr) if tr is not None else ()):   # Q-203c: every phase's w
                ex2 = float(t[f"exit_t_{w2:g}"].iloc[p])
                got2 = float(np.asarray(b.exit_by_rr[w2])[j]) if w2 in b.exit_by_rr else float("nan")
                if not (np.isfinite(ex2) and ex2 >= ent and got2 == ex2):
                    out.append(f"{d} trade {j}: the block's exit at the phase w {w2:g} is {got2}, the walk's {ex2}")
    return out


#: `window_check`'s synthetic sessions (four search-year weekdays) and its one trade's day, bars, stop and w
WINDOW_CHECK_DAYS = ("2021-03-01", "2021-03-02", "2021-03-03", "2021-03-04")
WINDOW_CHECK_TRADE = {"day": 2, "entry_t": 600.0, "exit_t": 645.0, "stop_ticks": 40, "rr": 1.0}


def window_check(base: BaseJob) -> list[str]:
    """Q-264 round 8, the pilot's preflight (light, no bar read): the base job's draws through the survey's replay
    construction (`survey_replay.draws_for_window`, the vendored `SharedDayDraws`) on two synthetic windows laid by the
    runner's own `_gate_blocks` -- the sessions before `WINDOW_CHECK_TRADE`'s day (no trade: the pilot's failure) and
    all of `WINDOW_CHECK_DAYS` (one timed trade) -- each built without a refusal, the empty window's timed switches
    lifted, the traded window's kept with flat routing on. The problems, empty when all hold."""
    import types

    import pandas as pd

    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.protocols import Protocol

    tr, w = WINDOW_CHECK_TRADE, float(WINDOW_CHECK_TRADE["rr"])
    row = {"date": WINDOW_CHECK_DAYS[tr["day"]], "stop_ticks": tr["stop_ticks"], "entry_t": tr["entry_t"],
           "exit_t": tr["exit_t"], "flat": False, "dir": 1, "fee_micro_eq": 0.0, f"r_{w:g}": 1.0, f"mae_{w:g}": 0.0,
           f"exit_t_{w:g}": tr["exit_t"]}
    table = types.SimpleNamespace(trades=pd.DataFrame([row]), rr_grid=(w,))
    out: list[str] = []
    try:
        blocks = _gate_blocks(table, list(WINDOW_CHECK_DAYS), float(base.tick_value))
        risk = float(tr["stop_ticks"]) * float(base.tick_value)
        proto = Protocol(name="window_check", combine_rr=w, combine_risk=risk, funded_rr=w, funded_risk=risk,
                         trades_per_day=1, payout_path="standard", max_concurrent_accounts=1,
                         params=dict(PROTOCOL_PARAMS))
    except Exception as e:                                       # noqa: BLE001 -- a refusal is reported
        return [f"the synthetic window: {type(e).__name__}: {e}"]
    args = {"seed": int(base.seed), "draws": {"protocol": proto, **dict(base.draws), "sizing": base.sizing}}
    timed = base.draws.get("mode") == "rotation" and (bool(base.draws.get("hold_to_own_exit"))
                                                      or base.draws.get("one_at_a_time") is not None)
    for name, window in (("empty", blocks[:tr["day"]]), ("traded", blocks)):
        try:
            sd, lifted = SRP.draws_for_window(window, args)
        except Exception as e:                                   # noqa: BLE001 -- the pilot's failure, in seconds
            out.append(f"the {name} window: {type(e).__name__}: {e}")
            continue
        if name == "empty" and lifted != timed:
            out.append(f"the empty window's timed switches lifted: {lifted}, the job's draws timed: {timed}")
        if name == "traded" and (lifted or (timed and not sd.flat_routing)
                                 or sd.one_at_a_time != base.draws.get("one_at_a_time")):
            out.append(f"the traded window: lifted {lifted}, flat routing {sd.flat_routing}, the strict rule "
                       f"{sd.one_at_a_time}")
    return out


def prepare(job: DesignJob, hist: Any, *, cal: Any, day_kinds: Mapping[str, str], news_windows: Any,
            fee_for_stop: Any, tick_value: float, market_entry_ticks: float) -> Prepared:
    """The route's table (`survey_route.build`), the policy checked against it **before** the job is built (a flip
    leaf refused by name first), the facts through `survey_route.facts` only, and the blocks; the protocol's slots
    raised to the table's busiest day."""
    if news_windows is None or not callable(news_windows):
        raise RunnerRefused("REFUSED (E-323 m2-11): the route takes the declared news windows, a callable of the day "
                            "(one returning none where none reaches the firm's accounts), never None by default")
    checked = job.args["path"]["risk_policy"]
    refuse_flip(checked)
    table = SR.build(job.route, hist, cal=cal, day_kinds=day_kinds, news_windows=news_windows,
                     fee_for_stop=fee_for_stop, tick_value=tick_value, market_entry_ticks=market_entry_ticks)
    if not len(table.trades):
        raise RunnerRefused("REFUSED: the design's route gives no trade on this history")
    fcls = job.args["path"].get("funded_account_cls")           # m-3: the probes at the path's own funded class
    report = SR.check_policy_reads(checked, table, fcls)
    dates = tuple(str(d) for d in hist.days)
    facts = SR.facts(table, dates, tick_value=tick_value)
    blocks = _gate_blocks(table, dates, tick_value)
    bad = check_block_times(table, blocks, dates)
    if bad:
        raise RunnerRefused(f"REFUSED (Q-264 round 8): the blocks do not carry the walk's times: {bad[:3]}")
    busiest = int(table.trades["date"].astype(str).value_counts().max())
    proto = job.args["draws"]["protocol"]
    if int(proto.trades_per_day) < busiest:
        proto = dataclasses.replace(proto, trades_per_day=busiest)
    args = {**job.args, "draws": {**job.args["draws"], "protocol": proto}}
    if args["path"]["risk_policy"] is not checked:       # E-323 m2-7: the object the run uses, by identity
        raise RunnerRefused("REFUSED: the policy that runs is not the policy checked")
    check_sizing(args["draws"]["sizing"], tick_value, args)
    return Prepared(job, table, facts, blocks, dates, args, report)


@dataclass
class UnitRun:
    """One start's lanes: the records, the route's accounting, and the taken-trade log (`taken_log`)."""

    records: Any
    accounting: Mapping[str, Any]
    taken: list[dict[str, Any]]
    arm: str


#: the taken-trade log's fields, one row a booked trade, from the firm path's per-trade ledger (`record_trades`)
TAKEN_KEYS = ("lane", "kind", "index", "day", "slot", "balance_before", "floor", "room", "contracts",
              "risk_per_contract", "intended_risk", "cap_micros", "historical_day", "trade_index", "session_balance")


def taken_log(paths: Sequence[Any]) -> list[dict[str, Any]]:
    """Every booked trade of every lane's path (its per-trade ledger), with the account's balance at the session's
    start (`session_balance`: the balance before its first trade that day, nothing traded between the session's start
    and it)."""
    out = []
    for lane, p in enumerate(paths):
        rows = list(getattr(p, "trades", None) or [])
        first: dict[tuple[str, int, int], float] = {}
        for r in rows:
            k = (str(r["kind"]), int(r["index"]), int(r["day"]))
            first.setdefault(k, float(r["balance_before"]))
            out.append({"lane": lane, **{f: r.get(f) for f in TAKEN_KEYS if f not in ("lane", "session_balance")},
                        "session_balance": first[k]})
    return out


def run_unit(prep: Prepared, start: int, seed_indices: Sequence[int], horizon: int, *, arm: str = POINT, seed: int,
             part: int, history: int, calendar: Any = None, **kw: Any) -> UnitRun:
    """One start's lanes through `survey_route.route_simulate` (the race, accounted, every lane's log checked), the
    design's A10 and A12 on the lever path, at the arm `arm` (`ARMS`)."""
    if arm not in ARMS:
        raise RunnerRefused(f"REFUSED: the arm is one of {sorted(ARMS)}, got {arm!r}")
    if kw.get("outcome", RACE) != RACE:                  # m-8: the route's declared outcome only
        raise RunnerRefused(f"REFUSED: the runner reads the race only, got outcome {kw.get('outcome')!r}")
    if "min_rpc" in kw:
        raise RunnerRefused("REFUSED: the out-of-room threshold is the design's declared one (causal_min_rpc)")
    check_sizing(prep.args["draws"]["sizing"], micro_tick_value(), prep.args)
    rec, acct = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, int(start), list(seed_indices),
                                  int(horizon), dates=list(prep.dates), levers=prep.job.levers, seed=int(seed),
                                  part=int(part), history=int(history), block_sessions=len(prep.dates),
                                  calendar=calendar, arm=ARMS[arm], keep_paths=True,
                                  min_rpc=float(prep.job.min_rpc), **kw)
    return UnitRun(rec, acct, taken_log(rec.paths), arm)


# ------------------------------------------------------------------------------------------------ the survey part


#: the runner part's declared parameters (F-13's survey-spec block, `parts.runner.params`)
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
RL3_KIND = "pd"


class DesignRunner:
    """The survey's runner part (`survey_parts.make_runner`): its declared parameters checked, each design's job built
    from the schedule builder's output (`job`), its units run (`prepare`, `run_unit`), and **the survey's reading
    call** (Q-234, E-324 (3); `extended/survey_reading.py`): `__call__(schedule, protocol)` is `survey.RunOutput` with
    every arm -- the design's (W42-R2's keys and the gate's), the four baselines' at their causal thresholds, the real
    path -- on the protocol's own seeds and starts (its stride and offset, the screen's or the deciding size's,
    E-326 (3)); and Q-223's three capabilities: `table_keys` (the route's table, no campaign), `design_run` (the
    design's arm alone, its real path `Deferred`) and `baseline_arms(protocol)` (no design read).

    **The world** (`survey_reading.World`: the bars, the calendar, the baselines' jobs, the coin role) is not a declared
    parameter: `world=` hands a synthetic one (the tests'), and without it the runner loads the real one on first use
    (`survey_reading.load_world`, heavy: a clean run under the lock). Its coin role is the runner's declared one; a
    synthetic world reads the tests' role only.

    **The stop reference** (Q-264 round 6, the fix check's n-4): with `stops` (the space part's cite of the map's clean
    run's `results/f13_stop_reference.csv`, {result, sha256}, loaded by `survey_parts.load_stops`, or a
    `resolution_range.StopReference` already built), every world the runner takes -- the real one at its first use,
    in each survey worker as in the survey's own process -- is held to it right after its load: the file equals
    `survey_route.trailing` on the world's bars, day for day (`resolution_range.check_stop_identity`), or the runner
    refuses (`RunnerRefused`) before any reading."""

    def __init__(self, *, coin_role: str, side_rules: Mapping[str, Any], source_params: Mapping[str, Mapping[str, Any]],
                 world: Any = None, evaluator: str = DEFAULT_EVALUATOR, audit_spec: str | None = None,
                 stops: Any = None):
        from extended import walker as W

        roles = self.coin_roles()
        if coin_role not in roles:                       # Q-247: the pilot's own role (never a survey's:
            raise RunnerRefused(f"REFUSED: the coin role is {roles[0]!r}, got {coin_role!r}")   # check_spec_seeds)
        if dict(side_rules) != SIDE_RULES:
            raise RunnerRefused(f"REFUSED: the side rules are F-13's {SIDE_RULES}, got {dict(side_rules)}")
        want = {"rl3": {"kind": RL3_KIND, "cutoff": W.slot(14, 30)}}
        if {k: dict(v) for k, v in source_params.items()} != want:
            raise RunnerRefused(f"REFUSED: the source parameters are F-13's {want}, got {dict(source_params)}")
        self.coin_role, self.side_rules, self.source_params = coin_role, dict(side_rules), want
        if evaluator not in EVALUATORS:                  # Q-238: the stage-1 screen's evaluator, the declaration's
            raise RunnerRefused(f"REFUSED: the evaluator is one of {EVALUATORS}, got {evaluator!r}")
        if (evaluator == "fast") != (audit_spec is not None):
            raise RunnerRefused("REFUSED: the fast evaluator names its declared audit spec, and only it does")
        self.evaluator, self.audit_spec = evaluator, audit_spec
        self._stop_ref = None
        if stops is not None:                                     # Q-264 round 6, n-4
            from extended import survey_parts as _SP

            try:
                self._stop_ref = _SP.load_stops(stops) if isinstance(stops, Mapping) else stops
            except _SP.PartsRefused as e:
                raise RunnerRefused(str(e)) from None

        self._world = None
        self._prepared = None
        if world is not None:
            self.world = world

    @property
    def world(self) -> Any:
        """The world the readings read (the class docstring): the one handed, or the real one loaded once."""
        if getattr(self, "_world", None) is None:
            from extended import survey_reading as RD

            self.world = RD.load_world(coin_role=self.coin_role)
        return self._world

    @world.setter
    def world(self, w: Any) -> None:
        from extended import survey_reading as RD

        RD.check_world(w, self.coin_role)
        if getattr(self, "_stop_ref", None) is not None:          # Q-264 round 6, n-4: the pinned file on the bars
            from extended import resolution_range as RNG
            from extended import survey_route as SR

            try:
                RNG.check_stop_identity(self._stop_ref, w.hist.days,
                                        SR.trailing(w.hist, day_kinds=w.day_kinds, cal=w.cal))
            except RNG.RangeRefused as e:
                raise RunnerRefused(str(e)) from None
        self._world, self._prepared, self._tables = w, RD.Prepared(), RD.Prepared()

    @staticmethod
    def coin_roles() -> tuple[str, ...]:
        """The coin roles this runner reads: F-13's survey role and the pilot's (Q-247); a family's runner its own."""
        from extended import survey_seeds as SVS

        return (SVS.COIN_ROLE, SVS.PILOT_ROLE)

    def job(self, schedule: Mapping[str, Any], base: BaseJob) -> DesignJob:
        """The design's job from the schedule builder's output (`survey_parts.make_schedule`), its route-space design
        checked against `survey_parts.expand`'s."""
        rspace = SP.route_space(schedule["slots"])
        if SP.expand(rspace, schedule["design"]) != dict(schedule["route_design"]):
            raise RunnerRefused("REFUSED: the schedule's route design is not survey_parts.expand's")
        return design_job(schedule["design"], rspace, base=base, side_rules=self.side_rules,
                          source_params=self.source_params)

    prepare = staticmethod(prepare)
    run_unit = staticmethod(run_unit)

    def table_keys(self, schedule: Mapping[str, Any], protocol: Any) -> Any:
        """Q-223 saving 1: the design's table keys on the protocol's years (`survey_screen.TableReport`), from the
        route's table built on the world's bars, no campaign."""
        from extended import survey_reading as RD

        return RD.table_report(self, schedule, protocol)

    def design_run(self, schedule: Mapping[str, Any], protocol: Any) -> Any:
        """Q-223 saving 3: the design's arm alone, on the protocol's seeds and starts, its real path deferred."""
        from extended import survey_reading as RD

        return RD.design_output(self, schedule, protocol, deferred=True)

    def stress_news(self, schedule: Mapping[str, Any], protocol: Any) -> dict[str, dict[str, Any]]:
        """Q-246 (the red team's m-4): the major-news floor's report on each stress arm of the design, on the
        protocol's seeds and starts (`survey_reading.stress_news`); the finalists' stress reading applies
        `survey.news_check_arms` to it."""
        from extended import survey_reading as RD

        return RD.stress_news_output(self, schedule, protocol)

    def real_path(self, schedule: Mapping[str, Any], protocol: Any, trades_hash: str) -> Any:
        """Q-247: the design's real path alone (`survey_reading.real_output`), what `design_run`'s deferral runs -- a
        parallel or resumed run (`survey_parallel`) rebuilds the deferral in the survey's own process with it."""
        from extended import survey_reading as RD

        return RD.real_output(self, schedule, protocol, trades_hash)

    def prune_report(self, schedule: Mapping[str, Any], protocol: Any) -> Any:
        """Q-247 item 3: the zero-edge ceiling prune's report (`survey_reading.prune_report`), no campaign."""
        from extended import survey_reading as RD

        return RD.prune_report(self, schedule, protocol)

    def baseline_arms(self, protocol: Any) -> tuple[tuple[str, ...], Mapping[str, Mapping[str, Any]]]:
        """Q-223 saving 3: (the starts, every baseline's arm) on the protocol's seeds and starts, no design read."""
        from extended import survey_reading as RD

        return RD.baseline_output(self, protocol)

    def __call__(self, schedule: Mapping[str, Any], protocol: Any) -> Any:
        """The survey's reading call: every arm of one design on one protocol, eagerly (`survey.RunOutput`)."""
        from extended import survey_reading as RD

        RD.check_protocol(protocol)
        return RD.full_output(self, schedule, protocol)


__all__ = ["TASK", "REGISTERED_CONFIG", "ARMS", "POINT", "RUNNER_MAP", "HELD_CELLS", "WIRED", "A15_RULING", "ROUTING_BASE", "ROUTING", "ROUTING_TEXT",
           "CONSISTENCY_REFUSED", "routing_rule", "routing_level", "check_engine_rules", "DECLARED_READINGS",
           "RunnerRefused", "registered_sizing", "micro_tick_value", "BaseJob", "base_job", "check_sizing", "prices",
           "month_sessions", "funded_class", "policy_for", "DesignJob", "job_args", "design_job", "refuse_flip",
           "ARM_STOP_RULES", "arm_stops", "arm_min_rpc", "Prepared", "prepare", "UnitRun", "TAKEN_KEYS", "taken_log", "run_unit", "SIDE_RULES", "RL3_KIND",
           "DesignRunner", "EVALUATORS", "DEFAULT_EVALUATOR", "CausalThreshold",
           "is_declared_threshold"]

"""Q-234 (E-308, E-313 (2), E-315 (4), E-321): F-13's playbook writer -- a survey design's one-page rules for trading it
by hand, **stating the evaluation's execution, both stop and size, and every lever's value** (the draft's head list,
item 2's playbook writer, `prereg/DRAFT_F-13_topstep_survey.md` lines 50-68), so the carried playbook is the design
tested.

    from extended import survey_playbook as PBW
    pb = PBW.write(job)                         # the runner's `DesignJob` (`survey_runner.design_job`)
    pb.stop("ny_am.0", trail_pts)               # -> (stop ticks, "") or (None, the stand-aside reason)
    pb.at_session("combine", room)              # -> "end" or "trade" (the out-of-room end, at a session's start/close)
    pb.on_offer("combine", session_balance, session_room, stop_ticks)   # -> "take" or "pass" (the routing)
    pb.at_trade("combine", session_balance, room, stop_ticks)           # -> (micros, "") or (0, why)
    text = PBW.render(pb)                       # plain text, for a person to act on by hand

**Hand entry only** (CLAUDE.md; DIRECTIVE Part 1). The page is plain text for a person to read; nothing here places,
sends, schedules or formats an order for a machine, and nothing here reads a file, a bar or a result.

**The stop** (S1, the route's rule, `survey_route.stop_on`): the day's trailing range T(d) -- `trail20_range_pts`
over the 20 prior walked sessions, read per session as `s1_range.LEVER_SESSIONS` maps it (`ny` for both NY AM and NY
PM, each overnight session its own), from bars closed before the alert -- times the component's k, checked against the
caps unrounded (both edges inclusive), then whole ticks half up, at least one, then the rounded stop against the
design's stop band (both edges inclusive; Q-264: D-212 (1) at its S3 and S4). **The stand-aside reasons are exactly
`survey_route.STAND_ASIDE`**: `no_trail` (T(d) undefined), `below_floor`, `above_cap`, `below_band`, `above_band`. The
playbook states the rule and its parameters (k, the caps and the band in ticks, the tick) and computes it from them,
never by calling the route.

**The size, the routing and the end** (E-313 (2): the sizing the evaluation applies, the firm path's `TierSizedDraw`
under the registered rule; E-321 rulings 1 and 2: the engine's own routing and the causal end):
- **at the trade** (`at_trade`): the dollar risk of the account's mode (S3 in the evaluation, S4 funded) over the
  trade's risk a micro (its stop ticks times a micro's dollars a tick), rounded down; capped by the **allowance read at
  the session's start** (the evaluation's fixed ceiling; funded, the scaling plan's tier of the balance at the
  session's start) times the headroom (D-117); **stood aside** (no trade) when the stop's risk a micro is below the cost
  floor or the size carries less than the stand-aside share of the risk (D-212, D-272); on a kind the room cap names
  (D-313), cut to the whole micros the room above the floor buys at the trade; below one micro, no trade (`unsized`);
- **the routing** (`on_offer`, D-318's `able`, the registered routing): each trade goes to the longest-waiting account
  that can take it at its state at the session's start (the same size rule, the room the session's start's); one an
  account cannot take **passes to the next account** -- the account neither trades nor ends;
- **the end** (`at_session`, C-1 as E-321 ruling 1 makes it causal): a room-capped account ends, at a session's start
  or its close, when its room buys no micro at **the smallest stop the design can issue** (S1's floor, declared before
  the run: the runner's `causal_min_rpc`); an account whose room buys a micro there but not at today's stops sits
  until a rule ends it.
A lookup the user follows by the account's state (its kind, its balance at the session's start, its room), **never a
fixed size**. No daily-loss-limit state (E-315 (4): the election is not modelled, A14 dropped).

**Q-297b part 2b (the combined survey):** **a paid account's sizing** (S4's paid read, `survey_parts.PAID_KEY`) is
stated as the registered table's paid branch (`PaidTable`, read from the job's own policy: its tiers on the account's
state at the session's start -- balance, cushion, request day, winning days, line gap -- each leaf's dollars and trade
limit, its R the after's w), the lookup the vendored `Tiers.decide`'s rule (the last tier whose threshold is at or
below the state); **A17's state rule** is stated by the job's own `survey_replay.StateSizing` (its rule's words and
each kind's goal and start room; the trade's risk its `risk`, the engine's function). The page states both; **the
refusing log check does not read them** -- its records hold neither a paid account's state nor the balance at a sized
call -- so `log_problems` refuses a playbook carrying either, by name, rather than check it partly.

**Every lever's value** (E-321 ruling 3, the red team's B-2): the page prints each searched, held and declared lever
as `<lever> = <value>: <what the user does>`, every value read from the job (its protocol, path arguments and lever
options), each component's parameters (RL3's level kind and cutoff) and T6's limit life; `lever_lines` is the list a
test holds against the job.

**The refusing check** (`log_problems`): on the engine's records of one run -- every offered trade's routing
(`can_take`), every session's end check (`out_of_room`), every draw call's size (taken, stood aside or unsized) and
the booked ledger -- the playbook's answer equals the engine's, decision by decision; its stop equals the route's on
the trade's day and component; `state_of` classes each booked trade's account state (near the floor: the room cut
binds; a lower scaling tier; at the evaluation's ceiling -- the third state confirmed in E-321 m-9) so the test holds
each class present and a mutant writer blind to it fails.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

from extended import s1_range as S1R
from extended import survey_route as SR

TASK = "Q-234"
EPS = 1e-9                                         # the engine's own tolerance in the sizing comparisons (sizing.py)
KINDS = ("combine", "funded")
#: the account states the refusing test holds present (E-315 (4): no daily-loss-limit state; E-321 m-9)
STATES = ("near_floor", "lower_tier", "eval_ceiling")
STOOD_ASIDE, UNSIZED = "stood_aside", "unsized"
TAKE, PASS, END, TRADE = "take", "pass", "end", "trade"


class PlaybookRefused(ValueError):
    """A design, an input or a log the writer cannot stand behind."""


@dataclass(frozen=True)
class StopRule:
    """S1's translation for one component: k times the session's trailing range, the caps in ticks, the tick, and the
    design's stop band in ticks (Q-264: the rounded stop stands aside outside it)."""

    k: float
    session: str
    floor_ticks: int
    cap_ticks: int
    tick: float
    band_lo_ticks: int
    band_hi_ticks: int
    one_band: bool = False                         # Q-297b item 2: the family's one band for every design (item 9)

    def stop(self, trail_pts: float) -> tuple[int | None, str]:
        if not math.isfinite(float(trail_pts)):
            return None, "no_trail"
        x = float(self.k) * float(trail_pts)
        if x < int(self.floor_ticks) * float(self.tick):
            return None, "below_floor"
        if x > int(self.cap_ticks) * float(self.tick):
            return None, "above_cap"
        s = max(1, int(math.floor(x / float(self.tick) + 0.5)))
        if s < int(self.band_lo_ticks):
            return None, "below_band"
        if s > int(self.band_hi_ticks):
            return None, "above_band"
        return s, ""


#: the paid table's state variables in the user's words (the vendored `risk_policy.VARIABLES`)
PAID_WORDS = {"balance": "the balance", "cushion": "the room above the floor", "cushion_frac": "the room's share",
              "days_in_state": "the days since the first payout", "win_days": "the winning days toward the next payout",
              "line_gap": "the profit since the last payout", "request_day": "the payout request day (1 on the session "
                                                                           "after a request)"}
_MONEY = ("balance", "cushion", "line_gap")


def _paid_at(v: float, on: str) -> str:
    if on in _MONEY:
        return ("-" if v < 0 else "") + f"${abs(v):,.2f}".replace(".00", "")
    return f"{v:g}"


@dataclass(frozen=True)
class PaidTable:
    """Q-297b part 2b: a paid account's sizing as the page states it -- the registered table's paid branch (`root`,
    the vendored node the job's policy holds; `policy_id` its registered id; `w` the R every leaf reads)."""

    policy_id: str
    root: Any
    w: float

    def leaf(self, state: Mapping[str, float]) -> tuple[float, int | None]:
        """(dollars at the stop, trades a session; 0 none) at the account's state: in each tier table the last tier
        whose threshold is at or below the state's value (the vendored `Tiers.decide`'s rule)."""
        node = self.root
        while hasattr(node, "tiers"):
            v = float(state[node.on])
            chosen = node.tiers[0][1]
            for f, child in node.tiers:
                if v >= float(f):
                    chosen = child
            node = chosen
        return float(node.risk), (None if node.max_trades is None else int(node.max_trades))

    def _lines(self, node: Any) -> list[str]:
        if not hasattr(node, "tiers"):
            mt = node.max_trades
            if mt == 0:
                return ["no trade"]
            return [f"{float(node.risk):g} dollars at the stop" + ("" if mt is None else f", at most {int(mt)} "
                                                                    f"trade{'s' if int(mt) != 1 else ''}")]
        kids: list[tuple[float, list[str]]] = []
        for f, child in node.tiers:
            r = self._lines(child)
            if not kids or kids[-1][1] != r:            # equal neighbours read one leaf: one range
                kids.append((float(f), r))
        if len(kids) == 1:
            return kids[0][1]
        out = []
        for i, (f, r) in enumerate(kids):
            word = PAID_WORDS.get(node.on, node.on)
            head = f"{word} below {_paid_at(kids[1][0], node.on)}" if i == 0 else \
                f"{word} from {_paid_at(f, node.on)}"
            out += [f"{head}: {r[0]}"] if len(r) == 1 else [f"{head}:"] + ["  " + x for x in r]
        return out

    def lines(self) -> list[str]:
        """The table as the page prints it: nested ranges, equal neighbouring tiers merged."""
        return self._lines(self.root)


@dataclass(frozen=True)
class SizeRule:
    """The evaluation's sizing, routing and end as the playbook states them (the registered rule's parameters and the
    design's causal threshold, read from the job)."""

    risk: Mapping[str, float]                      # kind -> dollars at the stop (S3, S4)
    tick_value: float                              # a micro's dollars a tick
    combine_micros: int                            # the evaluation's fixed ceiling, micros
    tiers: tuple[tuple[float, int], ...]           # funded: (balance from, micros), ascending
    headroom: float                                # D-117's share of the allowance
    stand_aside: Mapping[str, tuple[float, float]]  # kind -> (least share of the risk, least risk a micro)
    room_capped: tuple[str, ...]                   # D-313's kinds
    mode: str                                      # the registered tier mode (`current_tier`)
    floor_rpc: float = 0.0                         # the causal end's threshold: the smallest issuable stop's risk a micro
    #: Q-297b item 2: S4 by phase -- a funded account at its start balance (its opening trade next) asks `risk`'s
    #: funded dollars, at any other balance `funded_after` (None: one figure); `funded_start` the class's start balance
    funded_after: float | None = None
    funded_start: float | None = None
    #: Q-297b item 2: the DLL election's limit (None: none elected); the engine hands the room min(the room above the
    #: floor, the limit plus the day's net), which the page states
    elected_dll: float | None = None
    #: Q-297b part 2b: a paid account's table (None: a paid account sizes as funded) and A17's state rule (the job's
    #: `survey_replay.StateSizing`; None: none)
    paid: PaidTable | None = None
    state: Any = None

    def state_risk(self, kind: str, r: float, *, balance: float, room: float, stop_ticks: int, rr: float) -> float:
        """A17's dollars at the stop for the trade (the job's `StateSizing.risk`: balance above the start, room above
        the floor, the trade's stop and R); `r` the mode's risk."""
        if self.state is None:
            raise PlaybookRefused("REFUSED: the design states no A17 rule")
        return float(self.state.risk(kind, float(r), balance=float(balance), room=float(room),
                                     stop_ticks=int(stop_ticks), rr=float(rr)))

    def risk_of(self, kind: str, session_balance: float) -> float:
        """The dollars at the stop the account asks at its state (S3; S4's opening or after, by the balance)."""
        if kind == "funded" and self.funded_after is not None \
                and float(session_balance) != float(self.funded_start):
            return float(self.funded_after)
        return float(self.risk[kind])

    def _kind(self, kind: str) -> None:
        if kind not in KINDS:
            raise PlaybookRefused(f"REFUSED: an account is one of {KINDS}, got {kind!r}")

    def allowance(self, kind: str, session_balance: float) -> int:
        self._kind(kind)
        if kind == "combine":
            return int(self.combine_micros)
        out = self.tiers[0][1]
        for lo, micros in self.tiers:
            if float(session_balance) >= float(lo):
                out = micros
        return int(out)

    def cap(self, kind: str, session_balance: float) -> int:
        return int(math.floor(float(self.headroom) * self.allowance(kind, session_balance)))

    def contracts(self, kind: str, session_balance: float, room: float, stop_ticks: int) -> tuple[int, str]:
        """(micros, "") or (0, why) at the account's state (the module docstring's size)."""
        self._kind(kind)
        r = self.risk_of(kind, session_balance)
        rpc = int(stop_ticks) * float(self.tick_value)
        if not rpc > 0:
            raise PlaybookRefused(f"REFUSED: a stop of {stop_ticks!r} ticks")
        n = min(int(math.floor(r / rpc)), self.cap(kind, session_balance))
        sa = self.stand_aside.get(kind)
        if sa is not None and (n * rpc + EPS < sa[0] * r or rpc + EPS < sa[1]):
            return 0, STOOD_ASIDE
        if kind in self.room_capped:
            n = min(n, int(math.floor(max(float(room), 0.0) / rpc + EPS)))
        if n < 1:
            return 0, UNSIZED
        return n, ""

    def ends(self, kind: str, room: float) -> bool:
        """The causal end: a room-capped account whose room buys no micro at the smallest issuable stop."""
        self._kind(kind)
        return kind in self.room_capped and float(room) + EPS < float(self.floor_rpc)


@dataclass(frozen=True)
class Component:
    name: str
    session: str
    source: str
    side_rule: Any
    window: tuple[int, int]
    latency: int | None
    entry: str
    w: float
    stop: StopRule
    params: Mapping[str, Any] = field(default_factory=dict)
    #: Q-297b item 2: (evaluation, funded opening, after) w when the design reads a w for each phase (None: one w)
    phase_w: tuple[float, float, float] | None = None


@dataclass(frozen=True)
class Playbook:
    design_id: str
    components: tuple[Component, ...]
    size: SizeRule
    levers: tuple[tuple[str, str, str], ...]       # (lever, value, what the user does), every lever of the design
    gap_minutes: float = 0.0                       # D-429: minutes flat after an exit before the next entry, firm-wide
    limit_minutes: int = 0                         # T6: how long a limit order works
    combine_max_days: int = 0                      # the path's limit on an evaluation's trading days

    def component(self, name: str) -> Component:
        for c in self.components:
            if c.name == name:
                return c
        raise PlaybookRefused(f"REFUSED: no component {name!r}")

    def stop(self, name: str, trail_pts: float) -> tuple[int | None, str]:
        return self.component(name).stop.stop(trail_pts)

    def at_trade(self, kind: str, session_balance: float, room: float, stop_ticks: int) -> tuple[int, str]:
        return self.size.contracts(kind, session_balance, room, stop_ticks)

    def contracts(self, kind: str, session_balance: float, room: float, stop_ticks: int) -> tuple[int, str]:
        return self.at_trade(kind, session_balance, room, stop_ticks)

    def on_offer(self, kind: str, session_balance: float, session_room: float, stop_ticks: int) -> str:
        n, _ = self.size.contracts(kind, session_balance, session_room, stop_ticks)
        return TAKE if n >= 1 else PASS

    def at_session(self, kind: str, room: float) -> str:
        return END if self.size.ends(kind, room) else TRADE


def size_rule(job: Any) -> SizeRule:
    """The job's sizing as the playbook states it: the protocol's risks, the registered rule's ceiling, tiers,
    headroom, stand-aside and room cap, and the design's causal threshold (each read from the job, never typed)."""
    rule = job.args["draws"]["sizing"]
    proto = job.args["draws"]["protocol"]
    from extended import survey_replay as SRP

    state = SRP.check_state_sizing(job.args.get("state_sizing"))   # Q-297b part 2b: A17 stated (no longer refused)
    if rule.stand_aside is None or rule.room_cap is None:
        raise PlaybookRefused("REFUSED: the job's sizing sets no stand-aside or no room cap (E-315 (3))")
    if rule.mode != "current_tier":
        raise PlaybookRefused(f"REFUSED: the playbook states the current-tier sizing, the job's is {rule.mode!r}")
    if not float(getattr(job, "min_rpc", 0.0)) > 0:
        raise PlaybookRefused("REFUSED: the job declares no causal out-of-room threshold (E-321 ruling 1)")
    lad = rule.ladder
    from extended import survey_parts as SP
    from extended import survey_runner as RN

    after = start = paid = None
    if str(getattr(job.args["path"]["risk_policy"], "id", "")).endswith(":s4"):    # Q-297b item 2: S4 by phase
        if (getattr(job, "design", None) or {}).get(SP.PAID_KEY) is not None:     # part 2b: the paid table stated
            paid = paid_table(job)
        after = float(job.design.get(SP.FUNDED_AFTER_KEY) or proto.funded_risk)
        start = float(SR.funded_start_balance(job.args["path"].get("funded_account_cls")))
    e = job.args.get("dll_election")
    return SizeRule(risk={"combine": float(proto.combine_risk), "funded": float(proto.funded_risk)},
                    tick_value=RN.micro_tick_value(), combine_micros=int(rule.combine_limit_micros),
                    tiers=tuple((float(t), int(m) * int(lad.micros_per_mini)) for t, m in zip(lad.thresholds,
                                                                                                lad.minis)),
                    headroom=float(rule.headroom_frac),
                    stand_aside={k: (float(s), float(f)) for k, s, f in rule.stand_aside},
                    room_capped=tuple(rule.room_cap), mode=str(rule.mode), floor_rpc=float(job.min_rpc),
                    funded_after=after, funded_start=start, elected_dll=None if e is None else float(e.dll),
                    paid=paid, state=state)


def paid_table(job: Any) -> PaidTable:
    """Q-297b part 2b: the paid branch of the job's own policy (`survey_runner.policy_for`'s `paid_node`: the
    registered table's, each leaf's R the after's w), checked to be that: one R on every leaf, the route's after w."""
    from extended import survey_runner as RN

    root = getattr(job.args["path"]["risk_policy"].root, "paid", None)
    if root is None:
        raise PlaybookRefused("REFUSED (Q-297b part 2b): a paid read whose policy holds no paid branch")
    rrs: set[float] = set()

    def walk(node: Any) -> None:
        if hasattr(node, "tiers"):
            for _, child in node.tiers:
                walk(child)
        else:
            if node.rr is None or node.abandon:
                raise PlaybookRefused(f"REFUSED (Q-297b part 2b): the paid leaf {node.name!r} sets no R or abandons")
            rrs.add(float(node.rr))
    walk(root)
    pw = getattr(getattr(job, "route", None), "phase_w", None)
    want = None if pw is None else float(pw.funded_after)
    if len(rrs) != 1 or (want is not None and rrs != {want}):
        raise PlaybookRefused(f"REFUSED (Q-297b part 2b): the paid leaves read the R {sorted(rrs)}, not the after's w "
                              f"{want}")
    return PaidTable(RN.POLICY_ID, root, rrs.pop())


def _num(x: Any) -> str:
    return f"{float(x):g}"


def lever_lines(job: Any) -> tuple[tuple[str, str, str], ...]:
    """Every lever of the design as (lever, value, what the user does), each value read from the job."""
    from extended import survey_replay as SRP
    from extended import survey_runner as RN

    a, lv, d = job.args, job.levers, job.design
    pr, path = a["draws"]["protocol"], a["path"]
    from extended import survey_parts as SP

    rrs = {float(lf.rr) for lf, _ in SR._policy_leaves(path["risk_policy"]) if lf.rr is not None}
    pw = getattr(getattr(job, "route", None), "phase_w", None)
    if pw is None and len(rrs) > 1:
        raise PlaybookRefused(f"REFUSED (Q-203c): the policy reads the w {sorted(rrs)} with no per-phase w on the route")
    if pw is not None and rrs - {float(pw.evaluation), float(pw.funded_open), float(pw.funded_after)}:
        raise PlaybookRefused(f"REFUSED (Q-297b item 2): the policy reads the w {sorted(rrs)}, not the route's phases")
    s4 = str(getattr(path["risk_policy"], "id", "")).endswith(":s4")
    election = a.get("dll_election")
    sub, act = path["subscription"], path["activation"]
    k, win = path["purchase_budget"]
    a3 = str(d["A3"])
    a3_text = {"one": "one trade per account per trading day",
               "all": "every trade the routing gives the account, no daily stop",
               "cap": ("an evaluation stops for the day once its gain reaches the day's consistency allowance and "
                       "closes a winning trade there (D-313); funded accounts trade on")}[a3]
    if a3 == "cap" and all(lf.max_trades == 1 for lf, _ in SR._policy_leaves(path["risk_policy"])):
        a3_text = ("one trade per account per trading day; an evaluation's winning trade closes at the day's "  # Q-304 #7
                   "consistency allowance, a declared margin under the firm's 55 % (D-313)")
    house = {"off": "a failed evaluation is replaced; no house-money rule",
             "stop": ("once net cash rises above the bankroll, buy no more evaluations and pay no rebill (house "
                      "money); activate a pass only if net cash stays above zero after its fee, else it waits"),
             "zero": ("once net cash rises above the bankroll, pay a fee -- a purchase, a rebill or an activation -- only "
                      "if net cash stays above zero after it; else the purchase is not made, the evaluation lapses "
                      "at its rebill, or the pass waits")}
    a10 = {"off": "replace", "stop": "house_stop", "zero": "house_zero"}[lv.house]
    if lv.reactivations:
        a12 = (f"reactivate a funded account lost before its first payout up to {lv.reactivations} times, at "
               f"{_num(lv.reactivation_fee)} each, within {lv.reactivation_window_days} calendar days")
    else:
        a12 = "no Back2Funded reactivation"
    cls = path.get("funded_account_cls")
    a18 = "lock" if cls is not None and getattr(cls, "LOCK", False) else "elig"
    a18_text = {"elig": "ask the first payout at the first eligible close",
                "lock": "ask the first payout only once the funded loss limit has locked"}[a18]
    if pr.payout_path == "consistency":
        a18_text += " (on the Consistency path the first-request rule is inactive: one cell, E-321 (3))"
    a8 = "off" if path["stop_buying_when_queued"] else "on"
    a15 = RN.routing_level(a["draws"].get("routing_rule"))
    a17 = SRP.state_level(SRP.check_state_sizing(a.get("state_sizing")))
    if pw is None:
        s2 = ("S2", _num(pr.combine_rr), f"the target is {_num(pr.combine_rr)} x the stop, both modes")
    else:                                            # Q-297b item 2: the target by phase
        s2 = ("S2", _num(pw.evaluation),
              f"the target is {_num(pw.evaluation)} x the stop in an evaluation, {_num(pw.funded_open)} x on a funded "
              f"account's opening trade and {_num(pw.funded_after)} x on its trades after it")
    if not s4:
        s4_row = ("S4", _num(pr.funded_risk), f"risk {_num(pr.funded_risk)} dollars at the stop in a funded account")
    else:                                            # Q-297b item 2: S4 by phase
        after = float(job.design.get(SP.FUNDED_AFTER_KEY) or pr.funded_risk)
        paid = job.design.get(SP.PAID_KEY)
        s4_row = ("S4", _num(pr.funded_risk),
                  f"risk {_num(pr.funded_risk)} dollars at the stop on a funded account's opening trade (its balance "
                  f"still the activation's), {_num(after)} dollars on every trade after it"
                  + (f"; once paid, the registered table's dollars at the account's state ({RN.POLICY_ID})"
                     if paid is not None else ""))
    rows = [
        s2,
        ("S3", _num(pr.combine_risk), f"risk {_num(pr.combine_risk)} dollars at the stop in an evaluation"),
        s4_row,
        ("A3", a3, a3_text),
        ("A4", str(d["A4"]), f"the {d['A4']} price path: subscription {_num(sub)}, activation {_num(act)}"),
        ("A5", str(pr.payout_path), f"choose the {pr.payout_path} payout path at each activation"),
        ("A6", str(path["max_concurrent_accounts"]),
         f"at most {path['max_concurrent_accounts']} funded accounts at once"),
        ("A7", str(path["max_concurrent_combines"]),
         f"keep {path['max_concurrent_combines']} evaluations running: buy one each evening a slot is free, the cash, "
         "the purchase budget (A11), the house rule (A10) and banking (A8) permitting; "
         + ("no cap on all accounts together" if path.get("max_total_accounts") is None else
            f"at most {int(path['max_total_accounts'])} accounts live in all, evaluations and funded together "
            "(the shared cap)")),
        ("A8", a8, {"on": "keep buying evaluations while a pass waits for a funded seat",
                    "off": "buy no evaluation while a pass waits for a funded seat"}[a8]),
        ("A10", a10, house[lv.house]),
        ("A11", str(k), f"at most {k} evaluation purchases in any {win} trading sessions"),
        ("A12", str(lv.reactivations), a12),
        ("A18", a18, a18_text),
        ("A9", RN.DECLARED_READINGS["A9"], "a pass waits for a funded seat with no expiry"),
        ("A19", RN.DECLARED_READINGS["A19"], "request the maximum the payout rules allow"),
        ("A15", a15, RN.ROUTING_TEXT[a15]),                     # Q-203b: the job's level (its routing rule)
        ("A16", RN.HELD_CELLS["A16"], "accounts are dealt to the components by the router"),
        ("A17", a17, SRP.STATE_TEXT[a17]),                      # Q-203b: the job's state rule
        ("A20", RN.HELD_CELLS["A20"], "request a payout at every eligible close"),
        ("A21", RN.HELD_CELLS["A21"], "payouts by Aeropay"),
        ("A1", RN.HELD_CELLS["A1"], "steady risk in an evaluation (no flip)"),
        ("A2", RN.HELD_CELLS["A2"], "steady risk in a funded account (no flip)"),
        ("T7", RN.HELD_CELLS["T7"], "no admission forecast: every alert of a component is a trade"),
        ("S5", RN.HELD_CELLS["S5"], "as many NQ minis as fit, the rest in MNQ micros"),
    ]
    want = set(RN.RUNNER_MAP) | set(RN.HELD_CELLS) | set(RN.DECLARED_READINGS)
    if election is not None:                         # Q-297b item 2: the election's row (A14)
        from extended import dll_election as DE

        rows.append((DE.DESIGN_KEY, DE.ELECTED,
                     f"elect the {_num(election.dll)} dollar daily loss limit at each evaluation's checkout, carried "
                     f"into its funded account: a day's net loss reaching it ends that account's day (not a failure); "
                     f"both payout caps doubled ({_num(election.std_cap)} Standard, {_num(election.cons_cap)} "
                     "Consistency)"))
        want.add(DE.DESIGN_KEY)
    if {r[0] for r in rows} != want:
        raise PlaybookRefused(f"REFUSED: the page's levers {sorted(r[0] for r in rows)} are not the design's "
                              f"{sorted(want)}")
    return tuple(rows)


def write(job: Any) -> Playbook:
    """The design's playbook from the runner's job: each component's trigger, side, window, entry, w, stop rule and
    parameters (the route's), the size, routing and end (the evaluation's), every lever's value (the job's)."""
    from extended import triggers as T
    from extended import walker as W

    caps = SR.limits(job.route)
    comps = []
    for sl in job.route.slots:
        pw = getattr(job.route, "phase_w", None)
        comps.append(Component(sl.name, sl.session, sl.source, sl.side_rule, (int(sl.first), int(sl.last)),
                               sl.latency, sl.entry, float(sl.w),
                               StopRule(float(sl.k), S1R.LEVER_SESSIONS[sl.session], int(caps["floor_ticks"]),
                                        int(caps["cap_ticks"]), float(W.TICK), int(caps["band_lo_ticks"]),
                                        int(caps["band_hi_ticks"]), bool(getattr(job.route, "one_band", False))),
                               dict(sl.params),
                               None if pw is None else (float(pw.evaluation), float(pw.funded_open),
                                                        float(pw.funded_after))))
    gap = job.args["draws"].get("one_at_a_time")
    if gap is None:
        raise PlaybookRefused("REFUSED: the job's draws hold no one-position-at-a-time rule (D-429)")
    return Playbook(job.route.design_id, tuple(comps), size_rule(job), lever_lines(job), float(gap),
                    int(T.LIMIT_WINDOW), int(job.args["path"]["combine_max_days"]))


def _ct(slot: int) -> str:
    """A walker slot (minutes after 17:00 CT the evening before) as its Chicago clock time."""
    m = (17 * 60 + int(slot)) % 1440
    return f"{m // 60:02d}:{m % 60:02d} CT"


def component_lines(c: Component) -> list[str]:
    lat = "latency-free" if c.latency is None else f"{c.latency} minutes from alert to order"
    out = [f"- {c.name}: {c.source} in {c.session}, window {c.window[0]}..{c.window[1]} minutes after the session's "
           f"start, side {c.side_rule}, {c.entry} entry, {lat}; target {c.w:g} x the stop"
           + ("." if c.phase_w is None else f" in an evaluation, {c.phase_w[1]:g} x on a funded account's opening "
              f"trade, {c.phase_w[2]:g} x after it.")]
    for key in sorted(c.params):
        v = c.params[key]
        shown = f"{v} ({_ct(v)})" if key == "cutoff" else f"{v}"
        out.append(f"  Parameter {key} = {shown}.")
    out.append(f"  Stop: {c.stop.k:g} x the {c.stop.session} trailing range (20 prior walked sessions), in whole "
               f"ticks half up; stand aside when the range is undefined, below {c.stop.floor_ticks} ticks or above "
               f"{c.stop.cap_ticks} ticks, or when the stop in ticks is below {c.stop.band_lo_ticks} or above "
               f"{c.stop.band_hi_ticks} "
               + ("(the one stop band, the same for every design of the family)." if c.stop.one_band
                  else "(the stop band at this design's risks)."))
    return out


def render(pb: Playbook) -> str:
    """The page, plain text: every value from the playbook's fields."""
    s = pb.size
    out = [f"Playbook {pb.design_id} -- traded by hand; no order is placed for you.", "", "Components:"]
    for c in pb.components:
        out += component_lines(c)
    out.append(f"- T6 = {pb.limit_minutes}: a limit entry works {pb.limit_minutes} minutes, then is cancelled.")
    out += ["", "Contracts (micros), by the account's state:"]
    for kind in KINDS:
        sa = s.stand_aside.get(kind)
        room = " then at most the whole micros the room above the floor buys (none: no trade today)" \
            if kind in s.room_capped else ""
        cap = (f"{s.combine_micros} micros" if kind == "combine" else
               "the scaling tier of the balance at the session's start: " +
               ", ".join(f"from {lo:g}: {m} micros" for lo, m in s.tiers))
        risk = (f"{s.risk[kind]:g}" if kind != "funded" or s.funded_after is None else
                f"{s.risk[kind]:g} (at the activation's balance {s.funded_start:g}: the opening trade; at any other "
                f"balance {s.funded_after:g})")
        out.append(f"- {kind}: {risk} dollars / (stop ticks x {s.tick_value:g}), rounded down, at most "
                   f"{s.headroom:g} x {cap}{room}; stand aside when a micro risks under {sa[1]:g} dollars"
                   f"{'' if not sa or sa[0] == 0 else f' or the size carries under {sa[0]:g} of the risk'}.")
    if s.state is not None:                          # Q-297b part 2b: A17, stated from the job's rule
        from extended import survey_replay as SRP

        out.append(f"- A17 = {s.state.rule}: in place of the dollars above, {SRP.STATE_TEXT[s.state.rule]}; "
                   + "; ".join(f"{k}: goal {t.goal:g} above the start, room {t.start_room:g} at the mode's start"
                               for k, t in sorted(s.state.terms.items())) + ".")
    if s.paid is not None:                           # Q-297b part 2b: a paid account, the registered table
        out.append(f"- paid (a funded account after its first payout): in place of the funded dollars, the registered "
                   f"table's ({s.paid.policy_id}) at the account's state at the session's start, target {s.paid.w:g} x "
                   "the stop; the same micros rule, caps and stand-aside as funded:")
        out += [f"    {x}" for x in s.paid.lines()]
    out += ["", "Routing and the end:",
            "- Each trade goes to the account that has waited longest among those that can take it at their state at "
            "the session's start; an account that cannot take it passes it to the next and does not end.",
            f"- An evaluation ends when, at a session's start or close, its room above the floor is under "
            f"{s.floor_rpc:g} dollars (one micro at the smallest stop this design issues); one whose room buys a "
            "micro there but not at today's stops sits -- still billed and holding an evaluation slot -- until a "
            f"rebill withheld under house money (A10), its {pb.combine_max_days} trading days' limit, or the horizon "
            "ends it."]
    out += ["", "Execution:", f"- One position at a time across the firm, each trade on one account; {pb.gap_minutes:g} "
            "minutes flat after an exit before the next entry. Never two positions, never opposite sides."]
    srcs = {(c.source, c.session) for c in pb.components}
    if any(src == "rl3" for src, _ in srcs) and any(ses == "ny_pm" for _, ses in srcs):
        out.append("- Skip NY PM alerts while an RL3 ticket or its position is live.")
    if s.elected_dll is None:
        out += ["- No daily loss limit is elected (not modelled)."]
    else:                                            # Q-297b item 2: the election, in the user's words
        out += [f"- The {s.elected_dll:g} dollar daily loss limit is elected: the room above the floor is at most the "
                f"limit plus today's net (a day's net loss at {s.elected_dll:g} ends that account's day, not a "
                "failure)."]
    out += ["", "Levers:"] + [f"- {lever} = {value}: {text}." for lever, value, text in pb.levers]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------ the refusing check


def table_rows(table: Any, dates: Sequence[str]) -> dict[tuple[int, int], int]:
    """Each trade's row in the route's table, keyed as `survey_route.facts` keys it (block day, index within it)."""
    at = {str(d): i for i, d in enumerate(dates)}
    day_n: dict[int, int] = {}
    out = {}
    for p, d in enumerate(table.trades["date"].astype(str)):
        di = at[d]
        j = day_n.get(di, 0)
        day_n[di] = j + 1
        out[(di, j)] = p
    return out


def state_of(pb: Playbook, row: Mapping[str, Any], stop_ticks: int) -> str | None:
    """The account state that binds a booked trade's size: `near_floor` (the room cut), `lower_tier` (a funded tier
    below the top binds), `eval_ceiling` (the evaluation's ceiling binds), or None (the risk alone)."""
    s = pb.size
    kind = str(row["kind"])
    rpc = int(stop_ticks) * float(s.tick_value)
    plain = int(math.floor(float(s.risk[kind]) / rpc))
    cap = s.cap(kind, float(row["session_balance"]))
    if kind in s.room_capped and int(math.floor(max(float(row["room"]), 0.0) / rpc + EPS)) < min(plain, cap):
        return "near_floor"
    if kind == "funded" and cap < plain and cap < int(math.floor(s.headroom * s.tiers[-1][1])):
        return "lower_tier"
    if kind == "combine" and cap < plain:
        return "eval_ceiling"
    return None


def _stop_of(pb: Playbook, key: tuple[int, int], rows: Mapping, aux: Any, trail: Mapping[str, np.ndarray],
             problems: list[str]) -> int | None:
    if key not in rows:
        problems.append(f"the engine's trade {key} is not one of the route's")
        return None
    p = rows[key]
    comp = str(aux["component"].iloc[p])
    c = pb.component(comp)
    s, why = c.stop.stop(float(trail[c.stop.session][key[0]]))
    route_stop = int(aux["stop_ticks"].iloc[p])
    if s != route_stop:
        problems.append(f"trade {key} ({comp}): the playbook's stop {s} ({why}) is not the route's {route_stop}")
        return None
    return int(s)


def log_problems(pb: Any, taken: Sequence[Mapping[str, Any]], table: Any, dates: Sequence[str], start: int,
                 trail: Mapping[str, np.ndarray], decisions: Mapping[str, Sequence[Mapping[str, Any]]]
                 ) -> dict[str, Any]:
    """The refusing check (the module docstring): {"problems", "checked", "states", "counts"}. `decisions` are the
    engine's records of the run: `offers` (each `can_take`: kind, h, j, balance, floor, ok), `sessions` (each
    `out_of_room`: kind, balance, floor, out), `trades` (each sizing call with a trade: kind, h, j, session_balance,
    room, contracts, why). `pb` may be a mutant writer with the same four methods. **Q-297b part 2b:** a playbook
    stating a paid table or an A17 rule is refused here by name (its records hold neither state), never checked in
    part."""
    size = getattr(pb, "size", None)
    if getattr(size, "paid", None) is not None or getattr(size, "state", None) is not None:
        raise PlaybookRefused("REFUSED (Q-297b part 2b): the log check's records hold no paid account's state and no "
                              "balance at a sized call, so a page stating the paid table or an A17 rule is not "
                              "checked decision by decision (page_problems holds its statement to the job)")
    rows = table_rows(table, dates)
    aux = table.aux
    problems: list[str] = []
    states: dict[str, int] = {k: 0 for k in STATES}
    counts = {"offers_take": 0, "offers_pass": 0, "sessions_end": 0, "sessions_trade": 0, "trades": 0,
              "stood_aside": 0, "unsized": 0, "booked": 0}
    for r in decisions["offers"]:
        s = _stop_of(pb, (int(start) + int(r["h"]), int(r["j"])), rows, aux, trail, problems)
        if s is None:
            continue
        want = TAKE if r["ok"] else PASS
        got = pb.on_offer(str(r["kind"]), float(r["balance"]), float(r["balance"]) - float(r["floor"]), s)
        counts["offers_take" if r["ok"] else "offers_pass"] += 1
        if got != want:
            problems.append(f"offer {r['kind']} ({r['h']}, {r['j']}): the playbook says {got}, the engine {want}")
    for r in decisions["sessions"]:
        want = END if r["out"] else TRADE
        got = pb.at_session(str(r["kind"]), float(r["balance"]) - float(r["floor"]))
        counts["sessions_end" if r["out"] else "sessions_trade"] += 1
        if got != want:
            problems.append(f"session {r['kind']} room {float(r['balance']) - float(r['floor'])}: the playbook says "
                            f"{got}, the engine {want}")
    for r in decisions["trades"]:
        s = _stop_of(pb, (int(start) + int(r["h"]), int(r["j"])), rows, aux, trail, problems)
        if s is None:
            continue
        got = pb.at_trade(str(r["kind"]), float(r["session_balance"]), float(r["room"]), s)
        want = (int(r["contracts"]), str(r["why"]))
        counts["trades"] += 1
        if r["why"]:
            counts[str(r["why"])] += 1
        if (int(got[0]), str(got[1])) != want:
            problems.append(f"trade {r['kind']} ({r['h']}, {r['j']}): the playbook's {got} is not the engine's {want}")
    for r in taken:
        s = _stop_of(pb, (int(start) + int(r["historical_day"]), int(r["trade_index"])), rows, aux, trail, problems)
        if s is None:
            continue
        if abs(float(r["room"]) - (float(r["balance_before"]) - float(r["floor"]))) > 1e-6:
            problems.append(f"booked trade ({r['historical_day']}, {r['trade_index']}): the logged room is not the "
                            "balance less the floor")
        got, why = pb.at_trade(str(r["kind"]), float(r["session_balance"]), float(r["room"]), s)
        if int(got) != int(r["contracts"]):
            problems.append(f"booked trade ({r['historical_day']}, {r['trade_index']}) ({r['kind']}): the playbook's "
                            f"{got} micros ({why}) are not the firm path's {r['contracts']}")
        if isinstance(pb, Playbook):
            st = state_of(pb, r, s)
            if st is not None:
                states[st] += 1
        counts["booked"] += 1
    return {"problems": problems, "checked": sum(v for k, v in counts.items() if k not in ("stood_aside", "unsized")),
            "states": states, "counts": counts}


def stop_problems(pb: Playbook, rt: Any, trail: Mapping[str, np.ndarray]) -> list[str]:
    """The playbook's stop against `survey_route.stops`, per component and day."""
    want = SR.stops(rt, trail)
    out = []
    for c in pb.components:
        got = [c.stop.stop(float(x)) for x in trail[c.stop.session]]
        if got != list(want[c.name]):
            bad = next(i for i, (a, b) in enumerate(zip(got, want[c.name])) if a != b)
            out.append(f"{c.name}: day {bad}: the playbook's {got[bad]} is not the route's {want[c.name][bad]}")
    return out


def page_problems(pb: Playbook, job: Any, text: str) -> list[str]:
    """Every lever's value, every component's parameters and T6 on the page, each read again from the job here."""
    a, lv = job.args, job.levers
    pr, path = a["draws"]["protocol"], a["path"]
    from extended import triggers as T

    want = {"S2": _num(pr.combine_rr), "S3": _num(pr.combine_risk), "S4": _num(pr.funded_risk),
            "A3": str(job.design["A3"]), "A4": str(job.design["A4"]), "A5": str(pr.payout_path),
            "A6": str(path["max_concurrent_accounts"]), "A7": str(path["max_concurrent_combines"]),
            "A8": "off" if path["stop_buying_when_queued"] else "on",
            "A10": {"off": "replace", "stop": "house_stop", "zero": "house_zero"}[lv.house],
            "A11": str(path["purchase_budget"][0]), "A12": str(lv.reactivations),
            "A18": "lock" if getattr(path.get("funded_account_cls"), "LOCK", False) else "elig"}   # Q-297b item 2:
    # an elected funded class is no lock class (lever_lines' own rule)
    out = [f"the page lacks '{k} = {v}:'" for k, v in want.items() if f"- {k} = {v}: " not in text]
    for k in ("A9", "A19", "A15", "A16", "A17", "A20", "A21", "A1", "A2", "T7", "S5"):
        if f"- {k} = " not in text:
            out.append(f"the page lacks {k}")
    for name, v in (("subscription", path["subscription"]), ("activation", path["activation"])):
        if f"{name} {_num(v)}" not in text:
            out.append(f"the page lacks the {name} price {v}")
    for sl in job.route.slots:
        for key, v in sl.params.items():
            if f"Parameter {key} = {v}" not in text:
                out.append(f"the page lacks {sl.name}'s {key} = {v}")
        for piece in (f"{sl.name}: {sl.source} in {sl.session}", f"window {sl.first}..{sl.last}",
                      f"{sl.k:g} x the {S1R.LEVER_SESSIONS[sl.session]} trailing range", f"target {sl.w:g} x"):
            if piece not in text:
                out.append(f"the page lacks {sl.name}'s '{piece}'")
    # Q-297b item 2: the per-phase lines, each read again from the job
    from extended import survey_parts as SP

    pw = getattr(job.route, "phase_w", None)
    if pw is not None and (f"{_num(pw.funded_open)} x on a funded account's opening trade and {_num(pw.funded_after)} "
                           "x on its trades after it") not in text:
        out.append("the page lacks the target by phase")
    if str(getattr(path["risk_policy"], "id", "")).endswith(":s4"):
        after = float(job.design.get(SP.FUNDED_AFTER_KEY) or pr.funded_risk)
        if f"{_num(after)} dollars on every trade after it" not in text:
            out.append("the page lacks S4's after-opening dollars")
    e = a.get("dll_election")
    if e is not None and (f"- A14 = elected: elect the {_num(e.dll)} dollar daily loss limit" not in text
                          or "No daily loss limit is elected" in text):
        out.append("the page does not state the election")
    if getattr(job.route, "one_band", False) and "(the one stop band, the same for every design of the family)" \
            not in text:
        out.append("the page does not state the one band")
    if path.get("max_total_accounts") is not None and \
            f"at most {int(path['max_total_accounts'])} accounts live in all" not in text:
        out.append("the page lacks the shared cap of live accounts")
    st = a.get("state_sizing")                       # Q-297b part 2b: A17 and the paid table, read again from the job
    if st is not None:
        from extended import survey_replay as SRP

        for piece in [f"- A17 = {st.rule}: in place of the dollars above, {SRP.STATE_TEXT[st.rule]}"] + \
                [f"{k}: goal {t.goal:g} above the start, room {t.start_room:g}" for k, t in st.terms.items()]:
            if piece not in text:
                out.append(f"the page lacks A17's '{piece}'")
    if (getattr(job, "design", None) or {}).get(SP.PAID_KEY) is not None:
        want_paid = paid_table(job)
        head = f"the registered table's ({want_paid.policy_id}) at the account's state"
        body = "\n".join(f"    {x}" for x in want_paid.lines())
        if head not in text or f"target {want_paid.w:g} x" not in text or body not in text:
            out.append("the page does not state the paid table as the job's policy holds it")
    if f"T6 = {int(T.LIMIT_WINDOW)}:" not in text:
        out.append("the page lacks T6")
    if f"under {_num(job.min_rpc)} dollars" not in text:
        out.append("the page lacks the end's threshold")
    # E-323 m2-5: what the engine does, in the user's words
    if f"keep {path['max_concurrent_combines']} evaluations running: buy one each evening a slot is free" not in text:
        out.append("the page states A7 as a ceiling, not the evenings' filling of free slots")
    if lv.house == "stop" and "activate a pass only if net cash stays above zero after its fee" not in text:
        out.append("the page omits house_stop's activation rule")
    if lv.house == "zero" and "a purchase, a rebill or an activation" not in text:
        out.append("the page omits house_zero's activation rule")
    if (f"until a rebill withheld under house money (A10), its {int(path['combine_max_days'])} trading days' limit, "
            "or the horizon ends it") not in text:
        out.append("the page names no rule that ends a sitting evaluation")
    return out


__all__ = ["TASK", "KINDS", "STATES", "STOOD_ASIDE", "UNSIZED", "TAKE", "PASS", "END", "TRADE", "PlaybookRefused",
           "PAID_WORDS", "PaidTable", "paid_table",
           "StopRule", "SizeRule", "Component", "Playbook", "size_rule", "lever_lines", "write", "component_lines",
           "render", "table_rows", "state_of", "log_problems", "stop_problems", "page_problems"]

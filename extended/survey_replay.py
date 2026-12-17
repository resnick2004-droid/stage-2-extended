"""Q-234 (E-315, the lead's ruling on A10 and A12): the survey's replay through RD-03's re-composed path, so a design's
evaluation-purchase rule (A10) and Back2Funded reactivations (A12) act inside it. `extended/three_way_baseline.py` and
every H3 build file are unchanged: this module copies `three_way_baseline.replay`'s few lines (602-628) with one
difference -- the path is `extended.levers_path.simulate_lockstep_path(..., levers=lv)` (RD-03's copy of the vendored
path, `levers_path.py:568`), which with every option off is the vendored path bit for bit (its docstring, (0)).

    lv = SRP.levers_of(design)                        # A10 -> house, A12 -> reactivations (fee, window: RD-03's record)
    rec = SRP.simulate(blocks, args, facts, start, seeds, horizon, levers=lv, dates=dates, seed=..., part=..., ...)

**Each account's draw is wrapped exactly as the baseline mode wraps it**: through `three_way_baseline.RaceOver`, read
at call time, so `survey_route.route_simulate`'s accounting swap (`AccountingDraw`) reaches it the same way.
`simulate` is `three_way_baseline.simulate` itself, its one replay call pointed here for the call (a module swap under
a lock, refused on entry unless the original is in place, restored whatever happens) -- the units, the coin lanes,
the records and the logs are the baseline mode's own code.

**The wrappers' order (Q-304, E-422 (4)):** each account's vendored draw, then M3 on it where the job carries `m3`
(innermost: its `can_take` is the router's question on the trade as the outer wrappers size it, so a bound account
passes the signal on, item #6), then A17's state rule, then the election, then the race through its one door -- made
`combined_conventions.PlaceableRace` in place where the job carries the combined family's conventions (`CONV_KEY`,
duck-typed: the module is never imported here), whose crumbs' count is written beside the path after it -- a design's
job or, under E-429, a re-read baseline's (the mechanics alone, `combined_conventions.mechanics_job`). Under #13 the
job carries `REGIME_KEY` too (`regime_window`): the window's day scale is set on A17's wrapper (`scale_days`) and on
the race. A job without `m3`, A17, the election or the conventions builds its draws exactly as before.

**The causal out-of-room threshold** (Q-234's fix round, E-321 ruling 1; the red team's B-3). The vendored D-318 end
(`TierSizedDraw.out_of_room`, `sizing.py` 483-488) ends a room-capped evaluation whose room buys no micro at the
smallest stop **anywhere in its log** (`_min_offered_rpc`, 465-481) -- on a replay, later days included, a look-ahead
once stops scale with the day's range (S1). With `min_rpc` given, `causal_offered` fills the draws' shared cache of that
minimum (`SharedDayDraws`' per-group `offered_cache`, which every `TierSizedDraw` of the path reads before it would scan
the log) with the smallest risk a micro the design's own rule can ever issue, fixed before the run from the
declaration, at every R the policy asks for; after the path the cache is checked unchanged (a scan of the log -- a key
the policy did not declare -- refuses). An account that cannot trade under it sits until a rule ends it. With
`min_rpc` has no default (E-323 m2-2): the vendored rule runs only when a caller names it, `VENDORED_D318` (the
identities), and every draw the path builds is checked to read the shared declared cache, at its construction and
after the path (`check_shared`, m2-1).

**A17, the state rule (Q-203b; E-261's `lever_space.state_risk`; the lead's ruling, 2026-12-07).** A job carrying
`state_sizing` (`StateSizing`, from `survey_runner.job_args`) has every account's vendored draw wrapped in it
(`StateSizedDraw`) before the race's wrapper; a job without the key (A17 `none`) builds its draws exactly as before.
The wrapper makes each trade's intended dollar risk -- the draw's `target_risk`, the session's leg risk (S3 or S4) -- is `state_risk(rule, r, ...)` **before** the
vendored cuts (the allowance and headroom D-117, the stand-aside D-212 / D-272, the room cap D-313), which apply
unchanged. Its inputs:

* the room is **the cushion at the trade** -- the account's balance less its floor just before it, the value the
  engine passes the draw (`cushion`), so causal; the floor is the one in force at the session's start (Topstep's
  floors trail at the close, `lockstep.py` 515, 784, so it holds through the session) and the balance is that floor
  plus the cushion. The cushion is the room only where no daily loss limit binds the draw's barrier. **Under the DLL
  election** (Q-282, below) the engine hands the draw the nearer of the two barriers, so the wrapper reads the
  account's own balance and cushion instead (`bind_elected`: the elected account binds itself to its draw); A17 under
  the Responsible Trading Program without the election stays refused (`survey_runner.job_args`: its limit reaches the
  vendored accounts mid-path, unbound, `lockstep.py` 385, 2088, 2149);
* the start room and the goal are the mode's (`modes_terms`, `modes_rules`): in the evaluation the room at the start
  (`start_room`) and the Combine's profit target; when funded the room at activation and `b*` (`modes_rules.b_star`,
  the payout path's), each checked against the engine's rules (`rules.profit_target`, `rules.mll`,
  `rules.xfa_mll_start`) and refused where they differ;
* one micro's risk is the trade's stop -- its risk a micro (`DayBlock.risk_per_contract`) over a micro's dollars a
  tick, refused unless whole ticks -- and its win the target at the state's R, floor(R x stop) ticks (FV3's).

**What bounds A17's risk** (the Q-203b red team's m-1): on both kinds, the leg's risk (S3 or S4) -- no rule sizes above
it -- with one micro the least. **On evaluations** the vendored room cap (D-313; the registered sizing's `room_cap` is
`[combine]`) then cuts the trade to the whole micros the cushion carries, so there the risk is also at most the
cushion. **On funded accounts nothing cuts it to the cushion**: the `target` rule does not read the room, and a funded
trade may risk more than the cushion, as the base's own funded trades may; the race settles it at the floor net of the
stop-side cost (E-237). Whether the funded leg is room-capped under A17 is Q-282's to rule (a declared change of the
registered sizing), not this module's.

**A17 under the DLL election (Q-282; `extended/dll_election.py`).** Each account's draw is wrapped once more, outside
A17's (`dll_election.ElectedDraw`), and the elected account binds both to itself. The rule's inputs are the account's
balance and its cushion to the floor at the trade (exact: the engine's own `B - F`), and the trade's dollar risk is at
most min(the cushion, the day's room -- the limit less the day's realised loss), the binding room the engine hands the
draw: on evaluations by the vendored room cap (D-313, which cuts to whole micros of the room it is handed, the binding
one); on funded accounts **where the day's room binds** by the same cut, the funded kind room-capped for the call
(`_day_cut`); where the floor's room binds on a funded account the registered sizing stands, as without the election
(a funded account has no out-of-room end, so a cut to its cushion would leave one that can neither trade nor fail; the
race settles it at the floor net of the stop-side cost, E-237). A trade the cut leaves at zero micros where the day's
room binds ends the account's session (`ElectedDraw`), not the account. The funded goal b* is read at the doubled cap
(`state_sizing(..., election=)`). The router asks `can_take` at the session's start, where the day's room is the whole
limit.

**One wrapper, two readers** (the lead's ruling): the same risk is applied when the draw is called (`__call__`, the
cushion at the trade) and when the vendored router asks whether the account can take a trade (`can_take`, the D-318
question, which the router asks at the session's start with the states it holds -- for an account's first trade of a
session the same state as the trade's). The wrapper re-registers itself with the router so its `can_take` is the one
asked. It refuses the D-368 second trade and the collect phase (`stretch`, `can_stretch`, `trade_dollars`): no survey
design uses them. After each call it holds the trade the draw reports to the one it computed the risk for
(`last_trade`'s day and index), refusing a disagreement, and it writes the rule and the leg's risk beside
(`state_rule`, `state_base_risk`).

**The levers from the design** (`levers_of`): A10 `replace` -> `house="off"`, `house_stop` -> `"stop"`,
`house_zero` -> `"zero"`; A12 n -> `reactivations=n` with its fee (`back2funded_reactivation_fee_50k`) and window
(`back2funded_window_days`, and the window in sessions by `levers_terms.sessions_for_days`) from the record, as
RD-03's cells source them (`extended/cl_reading.py` 142-143); A9 at `exp_none` -> `expiry="none"`. The counters are
on (the identity reads them). **RD-03's crossing rule stands** (`Levers.__post_init__`, `levers_path.py` 222-227:
Back2Funded and house money never together): a design with both is refused here (`ReplayRefused`), never re-mapped.

**A window with no trade** (Q-264 round 8; the pilot's failure, E-358). The base job's draws hold each position to its
own exit under the one-at-a-time rule (D-351, D-429), which the vendored `SharedDayDraws` admits only when every trade
day carries its entry and exit times (D-159). The route's blocks carry them on every day (`score_fv3_grid.gate_blocks`,
held by `survey_runner.check_block_times`); but on a start whose window holds **no trade at all** the vendored
availability reads the log as untimed and refused the holding. `window_draws` lifts the two timed switches there only
-- where no position can ever open, the router holding no trade; a window with any trade day takes the job's draws
unchanged. What guarantees that the lifted switches act on nothing is `window_draws`' own condition (every block of the
window empty) and the vendored router's early return on a day with no trade (`TradeRouter.begin_day`); `check_vacuous`
is the belt that confirms it after the path (the red team's m-1). The path on an empty window equals the vendored
engine's with the holding on and an empty log read as timed (`tests/survey_runner_child.py` `empty-window`). **Only
this replay lifts**: `three_way_baseline.replay` (the levers-off path, `survey_route.route_simulate` with `levers`
None) still refuses an empty window with the vendored D-351 error -- it fails closed -- and the survey never reaches
it (its design, real and baseline arms all run through `simulate` here; the red team's m-4).
"""
from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np

from extended import lever_space as LS
from extended import levers_path as LP
from extended import three_way_baseline as TB

TASK = "Q-234"
HOUSE = {"replace": "off", "house_stop": "stop", "house_zero": "zero"}
EXPIRY = {"exp_none": "none"}
#: the baseline mode's replay, captured at import: `simulate` swaps it under `_LOCK` and refuses unless it is in place
REPLAY = TB.replay
_LOCK = threading.Lock()


class ReplayRefused(ValueError):
    """A design or an input this replay cannot stand behind."""


# ------------------------------------------------------------------------------------------------ A17 (Q-203b)


STATE_FIRM = "topstep"
STATE_BASE = "none"
STATE_TEXT: dict[str, str] = {
    "none": "no sizing by distance to the floor or the target beyond the rules above",
    "floor": ("each trade's dollar risk is the mode's risk times the room above the floor just before it over the "
              "room at the mode's start, at most the mode's risk and at least one micro"),
    "target": ("each trade's dollar risk is at most the fewest whole micros whose win reaches what is left to the "
               "goal (the Combine's profit target, or b* when funded), at least one micro"),
    "floor_target": "each trade's dollar risk is the smaller of the floor rule's and the target rule's",
}
A4_CONFIG = {"standard": "TS-S", "naf": "TS-N"}             # the evaluation's price path (RD-05 2.1)
A5_MODE = {"standard": "TS/std", "consistency": "TS/con"}   # the funded payout path (RD-05 2.2)
KINDS = ("combine", "funded")
TICK_TOL = 1e-9
#: Q-282: the day's room binds where the account's cushion exceeds it by more (`dll_election.EPS`)
DLL_EPS = 1e-9


def one_cell(cell: Any) -> Any:
    """A fixed lever's one cell (a space's fixed value is a 1-tuple), else the cell."""
    return cell[0] if isinstance(cell, (tuple, list)) and len(cell) == 1 else cell


@dataclass(frozen=True)
class StateTerms:
    """One account kind's state inputs: the goal (balance above the start) and the room at the mode's start."""

    goal: float
    start_room: float


@dataclass(frozen=True)
class StateSizing:
    """A17's rule on a job: the rule, a micro's dollars a tick, and each account kind's terms."""

    rule: str
    tick_value: float
    terms: Mapping[str, StateTerms]
    firm: str = STATE_FIRM
    elected: bool = False                     # Q-282: the terms are the DLL election's (b* at the doubled cap)

    def __post_init__(self) -> None:
        if self.rule not in LS.declared("state_rules") or self.rule == STATE_BASE:
            raise ReplayRefused(f"REFUSED: a state sizing takes a rule of {LS.declared('state_rules')} other "
                                f"than {STATE_BASE!r} (the base installs none), got {self.rule!r}")
        if set(self.terms) != set(KINDS):
            raise ReplayRefused(f"REFUSED: the state terms are {KINDS}'s, got {sorted(self.terms)}")
        if not (math.isfinite(float(self.tick_value)) and float(self.tick_value) > 0):
            raise ReplayRefused(f"REFUSED: a micro's dollars a tick is positive, got {self.tick_value!r}")
        LS.require_declared(self.firm, ("A17",))

    def risk(self, kind: str, r: float, *, balance: float, room: float, stop_ticks: int, rr: float,
             tick_value: float | None = None) -> float:
        """The trade's intended dollar risk under the rule (`lever_space.state_risk`) for an account of `kind` whose
        leg risk is `r`, at `balance` (above the start) and `room` (above the floor), on a stop of `stop_ticks` at R
        `rr` (its target floor(rr x stop) ticks). `tick_value` (Q-304 #13): the day's dollars a tick a micro under the
        regime scale; None, this spec's own (every other job)."""
        t = self.terms[kind]
        target = int(math.floor(float(rr) * int(stop_ticks) + 1e-9))
        tv = float(self.tick_value) if tick_value is None else float(tick_value)
        return LS.state_risk(self.rule, float(r), firm=self.firm, room=float(room), start_room=float(t.start_room),
                             to_goal=float(t.goal) - float(balance), stop_ticks=int(stop_ticks),
                             target_ticks=target, tick_value=tv)

    def wrap(self, draw: Any) -> "StateSizedDraw":
        return StateSizedDraw(draw, self)


def state_sizing(a17: Any, *, a4: str, a5: str, tick_value: float, rules: Any = None,
                 election: Any = None) -> StateSizing | None:
    """A17's sizing for a job (None for `none`, the base: no wrapper). The terms are the modes' (`modes_terms`,
    `modes_rules`): the evaluation's profit target and start room at the price path `a4`, the funded path `a5`'s b*
    and room at activation; with `rules` (the engine's), each checked against it. Q-282: under the DLL election
    (`election`, a `dll_election.Election`) the funded goal b* is read at the path's doubled cap -- the least balance
    whose request reaches the cap the election allows."""
    a17 = one_cell(a17)
    if a17 not in LS.declared("state_rules"):
        raise ReplayRefused(f"REFUSED: A17 is one of {LS.declared('state_rules')} (E-261), got {a17!r}")
    if a17 == STATE_BASE:
        return None
    if a4 not in A4_CONFIG or a5 not in A5_MODE:
        raise ReplayRefused(f"REFUSED: A17 reads A4 of {tuple(A4_CONFIG)} and A5 of {tuple(A5_MODE)}, got "
                            f"{a4!r}, {a5!r}")
    from extended import modes_rules as MR
    from extended import modes_terms as M

    t, f = M.eval_terms(A4_CONFIG[a4]), M.funded_terms(A5_MODE[a5])
    if t.dll is not None or f.dll is not None:
        raise ReplayRefused("REFUSED: A17's room is the cushion at the trade; a mode with a daily loss limit "
                            "would race another barrier")
    if election is not None:                             # Q-282: b* at the elected cap
        import dataclasses as _dc

        f = _dc.replace(f, cap=float(election.cap(a5)))
    terms = {"combine": StateTerms(float(t.target), float(MR.start_room(M.EVAL, t))),
             "funded": StateTerms(float(MR.b_star(f)["b_star"]), float(MR.start_room(M.FUNDED, f)))}
    if rules is not None:
        got = (float(rules.profit_target), float(rules.mll), -float(rules.xfa_mll_start))
        want = (terms["combine"].goal, terms["combine"].start_room, terms["funded"].start_room)
        if any(abs(a - b) > 1e-9 for a, b in zip(got, want)):
            raise ReplayRefused(f"REFUSED: the engine's target, loss limit and funded start room {got} are not "
                                f"the modes' {want}")
    return StateSizing(a17, float(tick_value), terms, elected=election is not None)


def check_state_sizing(spec: Any) -> StateSizing | None:
    """A job's `state_sizing`: None or a `StateSizing`, else refused."""
    if spec is not None and not isinstance(spec, StateSizing):
        raise ReplayRefused(f"REFUSED: a job's state sizing is a StateSizing, got {type(spec).__name__}")
    return spec


def check_election(args: Mapping[str, Any]) -> Any:
    """Q-282: a job's DLL election (`dll_election`), None or an `Election` carried consistently -- the path's rules
    with the doubled caps, its evaluation and funded classes elected at the election's limit, a state rule's terms the
    election's -- and None exactly when none of them is; else refused."""
    from extended import dll_election as DE

    e = args.get("dll_election")
    path = args.get("path", {})
    classes = [path.get("combine_account_cls"), path.get("funded_account_cls")]
    elected = [DE.is_elected(c) for c in classes]
    st = args.get("state_sizing")
    if e is None:
        if any(elected) or (st is not None and getattr(st, "elected", False)):
            raise ReplayRefused("REFUSED (Q-282): an elected account class or state rule on a job without the election")
        return None
    if not isinstance(e, DE.Election):
        raise ReplayRefused(f"REFUSED (Q-282): a job's election is an Election, got {type(e).__name__}")
    if not all(elected) or any(float(c.Q282_ELECTED_DLL) != e.dll for c in classes):
        raise ReplayRefused("REFUSED (Q-282): the election's job carries an account class not elected at its limit")
    rules = path.get("rules")
    if rules is None or float(rules.std_cap) != e.std_cap or float(rules.cons_cap) != e.cons_cap:
        raise ReplayRefused("REFUSED (Q-282): the election's job runs on rules without its doubled caps")
    if st is not None and not getattr(st, "elected", False):
        raise ReplayRefused("REFUSED (Q-282): the election's job carries a state rule whose terms are not the "
                            "election's")
    return e


def state_level(spec: StateSizing | None) -> str:
    return STATE_BASE if spec is None else spec.rule


class StateSizedDraw:
    """An account's vendored `TierSizedDraw` under A17 (the module docstring): every attribute and call its own, the
    intended risk replaced by the state rule's for the call and for `can_take`, then restored."""

    def __init__(self, inner: Any, spec: StateSizing):
        kind = getattr(inner, "kind", None)
        if kind not in KINDS:
            raise ReplayRefused(f"REFUSED: A17 sizes a combine or funded draw, got kind {kind!r}")
        if getattr(inner, "_rpc", None) is None:
            raise ReplayRefused("REFUSED: A17 reads each trade's stop from the draw's risk a micro; this draw "
                                "sizes at a fixed risk (no stops)")
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "_spec", spec)
        object.__setattr__(self, "_floor", None)
        object.__setattr__(self, "_acct", None)          # Q-282: the elected account (`bind_elected`)
        object.__setattr__(self, "_dll", None)
        object.__setattr__(self, "_scale", None)         # Q-304 #13: the window's day scale (`scale_days`)
        router, key = getattr(inner, "router", None), getattr(inner, "key", None)
        register = getattr(router, "register", None)
        if register is not None and key is not None:
            register(key, self)                  # the router asks this wrapper's `can_take` (one risk, two readers)

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(object.__getattribute__(self, "_inner"), name, value)

    @property
    def wrapped_draw(self) -> Any:
        return object.__getattribute__(self, "_inner")

    @property
    def state_spec(self) -> StateSizing:
        return object.__getattribute__(self, "_spec")

    def begin_session(self, balance: float, floor: float) -> None:
        object.__setattr__(self, "_floor", float(floor))
        object.__getattribute__(self, "_inner").begin_session(balance=balance, floor=floor)

    def bind_elected(self, acct: Any, dll: float) -> None:
        """Q-282: the DLL election's account (`dll_election.ElectedDraw.bind_account`): the rule reads its balance and
        its cushion to the floor at the trade, and the funded leg is cut to the whole micros of the day's room where
        that room binds (the module docstring's A17 under the election)."""
        if not object.__getattribute__(self, "_spec").elected:
            raise ReplayRefused("REFUSED (Q-282): an elected account under a state rule whose terms are not the "
                                "election's (b* at the doubled cap)")
        held = object.__getattribute__(self, "_acct")
        if held is not None and held is not acct:
            raise ReplayRefused("REFUSED (Q-282): one state-sized draw, one account: the draw is bound already")
        object.__setattr__(self, "_acct", acct)
        object.__setattr__(self, "_dll", float(dll))

    def _day_cut(self, inner: Any, binds: bool) -> Any:
        """Q-282: the funded leg's rule room-capped for the call where the day's room binds (the evaluation's is
        already: D-313, `[combine]`); None where nothing changes. The rule to restore is returned."""
        rule = inner.rule
        if not binds or inner.kind != "funded" or rule.room_capped("funded"):
            return None
        import dataclasses as _dc

        inner.rule = _dc.replace(rule, room_cap=tuple(sorted({*(rule.room_cap or ()), "funded"})))
        return rule

    def _index(self, day: int, slot: int) -> tuple[int, int] | None:
        """(historical day, trade index) of the call, as the vendored draw finds them; None where it has no trade."""
        inner = object.__getattribute__(self, "_inner")
        t = int(day) if inner.relative_days else int(inner.start_day) + 1 + int(day)
        h = inner.table.historical_day(t)
        if h < 0:
            return None
        j = slot if inner.router is None else inner.router.trade_index(inner.key, t, slot)
        if j is None or j >= len(inner._pnl[h]):
            return None
        return int(h), int(j)

    def scale_days(self, scale: Any) -> None:
        """Q-304 #13: the regime scale of the window's block days (one a block day the draw reads, in its order): the
        draw's risk a micro is then the stop's dollars at the scaled tick, so its stop in ticks reads the scaled
        dollars a tick (`_tick`). Set once, by the replay, before any call."""
        if object.__getattribute__(self, "_scale") is not None:
            raise ReplayRefused("REFUSED (Q-304 #13): the day scale is set once")
        object.__setattr__(self, "_scale", np.asarray(scale, dtype=float))

    def _tick(self, h: int) -> float:
        spec, sc = object.__getattribute__(self, "_spec"), object.__getattribute__(self, "_scale")
        return float(spec.tick_value) if sc is None else float(spec.tick_value) * float(sc[int(h)])

    def _stop(self, h: int, j: int) -> int:
        inner = object.__getattribute__(self, "_inner")
        x = float(inner._rpc[h][j]) / self._tick(h)
        s = int(round(x))
        if s < 1 or abs(x - s) > TICK_TOL:
            raise ReplayRefused(f"REFUSED: trade ({h}, {j})'s risk a micro is {x!r} ticks, not whole ticks")
        return s

    def _risk(self, h: int, j: int, balance: float, room: float) -> float:
        inner, spec = object.__getattribute__(self, "_inner"), object.__getattribute__(self, "_spec")
        rr = getattr(inner, "_rr", None)
        if rr is None:
            raise ReplayRefused("REFUSED: A17 reads the target at the state's R; the draw asks for no R")
        sc = object.__getattribute__(self, "_scale")
        return spec.risk(inner.kind, float(inner.target_risk), balance=balance, room=room,
                         stop_ticks=self._stop(h, j), rr=float(rr), tick_value=None if sc is None else self._tick(h))

    def __call__(self, n: int, day: int, slot: int, cushion: Any, **kw: Any) -> Any:
        inner = object.__getattribute__(self, "_inner")
        acct = object.__getattribute__(self, "_acct")
        restore = None
        if acct is not None and not kw.get("stretch") and self._index(day, slot) is not None:
            # Q-282: the day's room cuts the trade where it is nearer than the floor (the funded leg's room cap for
            # this call only, restored below)
            room = float(np.asarray(cushion, dtype=float).ravel()[0])
            restore = self._day_cut(inner, float(acct.B) - float(acct.F) > room + DLL_EPS)
        try:
            return self._sized(n, day, slot, cushion, **kw)
        finally:
            if restore is not None:
                inner.rule = restore

    def _sized(self, n: int, day: int, slot: int, cushion: Any, **kw: Any) -> Any:
        inner = object.__getattribute__(self, "_inner")
        if kw.get("stretch"):
            raise ReplayRefused("REFUSED: A17 takes no D-368 second trade (no survey design uses it)")
        floor = object.__getattribute__(self, "_floor")
        if floor is None:
            raise ReplayRefused("REFUSED: A17's draw was called before begin_session (its floor unknown)")
        at = self._index(day, slot)
        if at is None:
            return inner(n, day, slot, cushion, **kw)
        h, j = at
        room = float(np.asarray(cushion, dtype=float).ravel()[0])
        base = float(inner.target_risk)
        acct = object.__getattribute__(self, "_acct")
        if acct is None:
            risk = self._risk(h, j, floor + room, room)
        else:                                            # Q-282: the account's own state (the cut in __call__)
            risk = self._risk(h, j, float(acct.B), float(acct.B) - float(acct.F))
        inner.target_risk = risk
        try:
            out = inner(n, day, slot, cushion, **kw)
        finally:
            inner.target_risk = base
        lt = getattr(inner, "last_trade", None)
        if lt:
            if (int(lt.get("historical_day", -1)), int(lt.get("trade_index", -1))) != (h, j):
                raise ReplayRefused(f"REFUSED: the draw traded ({lt.get('historical_day')}, "
                                    f"{lt.get('trade_index')}), A17 sized ({h}, {j})")
            lt["state_rule"] = object.__getattribute__(self, "_spec").rule
            lt["state_base_risk"] = base
        return out

    def can_take(self, h: int, j: int, balance: float, floor: float) -> bool:
        inner = object.__getattribute__(self, "_inner")
        base = float(inner.target_risk)
        risk = self._risk(int(h), int(j), float(balance), float(balance) - float(floor))
        restore, f = None, floor
        dll = object.__getattribute__(self, "_dll")
        if dll is not None:                              # Q-282: at the session's start the day's room is the limit
            c = float(balance) - float(floor)
            if c > dll + DLL_EPS:
                f = float(balance) - dll
                restore = self._day_cut(inner, True)
        inner.target_risk = risk
        try:
            return bool(inner.can_take(h, j, balance, f))
        finally:
            inner.target_risk = base
            if restore is not None:
                inner.rule = restore

    def can_stretch(self, *a: Any, **k: Any) -> bool:
        raise ReplayRefused("REFUSED: A17 takes no D-368 second trade or collect phase")

    def trade_dollars(self, *a: Any, **k: Any) -> float | None:
        raise ReplayRefused("REFUSED: A17 takes no D-368 second trade")


def base_draw(draw: Any) -> Any:
    """The vendored draw under any `StateSizedDraw` (and, Q-282, any `dll_election.ElectedDraw`)."""
    from extended import dll_election as DE

    while isinstance(draw, (StateSizedDraw, DE.ElectedDraw)) or getattr(type(draw), "IS_M3_DRAW", False):
        draw = draw.wrapped_draw                          # Q-297b item 7: and M3's (combined_news.M3Draw)
    return draw


def levers_of(design: Mapping[str, Any], *, a9: str = "exp_none") -> LP.Levers:
    """The design's path options: A10 and A12 (and A9's declared reading), every other option off; counters on."""
    from extended import levers_terms as LT

    house = design.get("A10", "replace")
    if house not in HOUSE:
        raise ReplayRefused(f"REFUSED: A10 = {house!r} maps to no house rule ({sorted(HOUSE)})")
    if a9 not in EXPIRY:
        raise ReplayRefused(f"REFUSED: A9 is read at {sorted(EXPIRY)} only, got {a9!r}")
    n = design.get("A12", 0)
    if isinstance(n, bool) or int(n) != n or int(n) < 0:
        raise ReplayRefused(f"REFUSED: A12 is a whole number of reactivations, got {n!r}")
    kw: dict[str, Any] = {"house": HOUSE[house], "expiry": EXPIRY[a9], "counters": True}
    if int(n):
        days = LT.reactivation_window_days()
        kw.update(reactivations=int(n), reactivation_fee=LT.reactivation_fee(), reactivation_window_days=days,
                  reactivation_window_sessions=LT.sessions_for_days(days))
    try:
        return LP.Levers(**kw)
    except LP.LeverRefused as e:
        raise ReplayRefused(f"REFUSED (RD-03's crossing rule, levers_path.Levers): {e}") from e


def policy_rrs(args: Mapping[str, Any]) -> tuple[float, ...]:
    """The R values the job's policy asks for (its trading leaves'); refused when a trading leaf asks for none -- but
    under a solved state table (Q-306d) a collect leaf, whose draw reads at no R: None last."""
    from extended import survey_route as SR

    out = set()
    collect = False
    table = args.get(TB.TABLE_KEY) is not None              # Q-306d: a solved state table's collect leaf
    for leaf, _ in SR._policy_leaves(args["path"]["risk_policy"]):
        if bool(getattr(leaf, "abandon", False)) or float(leaf.risk) <= 0 or leaf.max_trades == 0:
            continue
        if leaf.rr is None and table and str(getattr(leaf, "source", "strategy")) == SR.COLLECT_SOURCE:
            collect = True
            continue
        if leaf.rr is None:
            raise ReplayRefused("REFUSED: a trading leaf asks for no R: the causal threshold is declared per R")
        out.add(float(leaf.rr))
    if not out and not collect:
        raise ReplayRefused("REFUSED: the policy has no trading leaf")
    return tuple(sorted(out)) + ((None,) if collect else ())


#: the vendored source the causal threshold relies on (E-321's ruling on the open point): the cache's construction and
#: its hand-over to each draw (`SharedDayDraws.__init__`, `draw_for`, shared_days.py 787, 824), and the draw taking it
#: and reading it (`TierSizedDraw.__init__`, `_min_offered_rpc`, sizing.py 460, 465-481) -- LF sha256 of each
#: function's `inspect.getsource` text, pinned; any change refuses the fill
CACHE_SOURCES_SHA256 = {
    "SharedDayDraws.__init__": "3d7a211c1c02ad76150e680a1690604be17353b55cfb1f712e930d1ee54394e5",
    "SharedDayDraws.draw_for": "4b0c1604b745f2c11fd781b3a785f7754dae50cce493d27c4a4df64e7f8e1ba6",
    "TierSizedDraw.__init__": "b1c401880ee37401b0ea2f21ee9bbd8af6c6569a596454de9292ebb820e41c7b",
    "TierSizedDraw._min_offered_rpc": "2ab6708355915b7c25721e15fda9003a4d534340cd4fe6a168b4fc4dea1d2cbf",
    # E-323 m2-1: the path's link to the draws and the reader that keys and compares it
    "SharedDayDraws.factories": "77f13be4085f8256e45b37185d26a968cb1c22cf81a59094d72bcb5c940f6e3b",
    "SharedDayDraws.lockstep_kwargs": "172489da0c4237959c067283b7041e84bf09bc86c5b871a6ab77613076d837a7",
    "TierSizedDraw.out_of_room": "82fb9b17a716adcb1fb09e019bcb638c9d37715dc8b96f88c66efcca3f3fd496",
    "TierSizedDraw.set_risk": "5d0e5b2e9ce8eb5e4784f12a0492335f78243444f2d7a162799e56298dfd1908",
}
#: E-323 m2-2: the explicit name a caller gives to run the vendored D-318 threshold (the log's minimum, a look-ahead on
#: range-scaled stops); `min_rpc` has no default, and the survey's runner refuses this value
VENDORED_D318 = "vendored_d318_log_minimum"


def cache_sources() -> dict[str, Any]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.shared_days import SharedDayDraws
    from propedge.campaign.sizing import TierSizedDraw

    return {"SharedDayDraws.__init__": SharedDayDraws.__init__, "SharedDayDraws.draw_for": SharedDayDraws.draw_for,
            "TierSizedDraw.__init__": TierSizedDraw.__init__,
            "TierSizedDraw._min_offered_rpc": TierSizedDraw._min_offered_rpc,
            "SharedDayDraws.factories": SharedDayDraws.factories,
            "SharedDayDraws.lockstep_kwargs": SharedDayDraws.lockstep_kwargs,
            "TierSizedDraw.out_of_room": TierSizedDraw.out_of_room, "TierSizedDraw.set_risk": TierSizedDraw.set_risk}


def check_shared(draws: Sequence[Any], cache: Any) -> None:
    """E-323 m2-1: every draw the path built reads the shared, declared cache (its `_min_rpc` is the cache itself), at
    its construction and again after the path -- a draw holding a cache of its own would read its log."""
    for dr in draws:
        if getattr(dr, "_min_rpc", None) is not cache:
            raise ReplayRefused(f"REFUSED: a draw ({getattr(dr, 'key', None)}) does not read the shared declared "
                                "out-of-room cache: it would read its own log's smallest stop")


#: Q-264 round 9 (3): each pinned function's source hash, kept with the code object it was read for
_SOURCE_SHA: dict[str, tuple[Any, str]] = {}


def cache_source_problems(source: Any = None) -> list[str]:
    """Each pinned function's source against its pin; `source(fn)` overrides `inspect.getsource` (a planted change).

    **Read once a code object** (Q-264 round 9 (3)): every replay window calls this, and `inspect.getsource` of the
    eight functions was a lane's largest fixed cost on the toy (the pilot's profile). A function's source is hashed
    again whenever `cache_sources` hands a function whose code object is not the one hashed (a replaced or patched
    function), and always under a planted `source`; a code object is immutable, so the code that runs is the code
    whose source was hashed, and the verdict on it is the one a fresh read gives (`tests/test_survey_replay.py`).

    **A wrapper is refused** (Q-264 round 9, the red team's m-2): `inspect.getsource` follows `__wrapped__`, so a
    replacement made with `functools.wraps(original)` would hash to the original's source while its own code runs. A
    pinned function carrying `__wrapped__` is therefore refused before any hash, memoised or fresh. (Behaviour carried
    by `__defaults__`, `__kwdefaults__`, `__closure__` or `__globals__` stays outside the pin, as before.)"""
    import hashlib
    import inspect

    get = source or inspect.getsource
    out = []
    for name, fn in cache_sources().items():
        if getattr(fn, "__wrapped__", None) is not None:  # m-2: getsource would read the wrapped function's source
            out.append(f"{name}: it carries __wrapped__ (a wrapper: its source read would be the wrapped "
                       "function's, not the code that runs)")
            continue
        code = getattr(fn, "__code__", None)
        memo = _SOURCE_SHA.get(name) if source is None else None
        if memo is not None and code is not None and memo[0] is code:
            got = memo[1]
        else:
            got = hashlib.sha256(get(fn).replace("\r\n", "\n").encode("utf-8")).hexdigest()
            if source is None and code is not None:
                _SOURCE_SHA[name] = (code, got)
        if got != CACHE_SOURCES_SHA256[name]:
            out.append(f"{name}: its source hashes to {got}, not the pinned {CACHE_SOURCES_SHA256[name]}")
    return out


def causal_offered(sd: Any, rrs: Sequence[float], min_rpc: float) -> dict:
    """Fill the draws' shared smallest-offered-stop cache with the declared `min_rpc` at every R in `rrs` (the module
    docstring); returns the cache, to be checked by `check_offered` after the path."""
    bad = cache_source_problems()
    if bad:
        raise ReplayRefused(f"REFUSED: the vendored offered cache's source changed: {bad}")
    v = float(min_rpc)
    if not (v > 0 and v == v and v != float("inf")):
        raise ReplayRefused(f"REFUSED: the causal threshold is a positive risk a micro, got {min_rpc!r}")
    caches = getattr(sd, "_offered", None)
    if not isinstance(caches, dict) or set(caches) != {0} or not isinstance(caches[0], dict) or caches[0]:
        raise ReplayRefused("REFUSED: the draws' offered cache is not one empty per-group dict (SharedDayDraws D-319)")
    caches[0].update({(None if r is None else float(r)): v for r in rrs})   # Q-306d: None, a collect leaf's (rr None)
    return caches[0]


def check_offered(cache: Mapping[float, float], rrs: Sequence[float], min_rpc: float) -> None:
    """After the path: the cache holds the declared threshold at the declared R values only (else the log was read)."""
    want = {(None if r is None else float(r)): float(min_rpc) for r in rrs}
    if dict(cache) != want:
        raise ReplayRefused(f"REFUSED: the out-of-room threshold left its declared value {want}: {dict(cache)} -- the "
                            "log's smallest stop was read")


#: Q-264 round 8: the job's draw switches that need the log's entry and exit times (D-159's flat routing) -- the holding
#: of each position to its own exit (D-351) and the one-at-a-time rule (D-429, which implies it) -- and their values on
#: a window with no trade (`window_draws`)
TIMED_SWITCHES: dict[str, Any] = {"hold_to_own_exit": False, "one_at_a_time": None}


def window_draws(window: Sequence[Any], draws: Mapping[str, Any]) -> tuple[dict[str, Any], bool]:
    """Q-264 round 8 (the pilot's failure, E-358): (the draws the vendored `SharedDayDraws` takes on one replay window,
    whether the window's timed switches were lifted).

    **A window with a trade day**: the job's draws unchanged -- every vendored check applies in full, and a trade day
    without its entry and exit times refuses (D-159, D-351). **A window with no trade at all** (a start whose sessions
    to the block's end hold none of the design's trades, `survey_reading.starts_of`), under rotation with a timed switch
    on: the switches set to `TIMED_SWITCHES`. The vendored availability (`shared_days.flat_routing_available`) reads a
    log with no trade day as untimed -- its list of timed trade days is empty -- and `SharedDayDraws` then refuses the
    holding (D-351), though no position can open on that window: both switches act only on a trade the router routes
    (`TradeRouter.begin_day`), and its every day holds none. Nothing is defaulted (the window has no time to miss), the
    job's declared draws are unchanged in its record. This condition, with the vendored router's early return on a
    day with no trade, is what guarantees the lift acts on nothing; `check_vacuous` confirms it after the path. Refused rather than lifted: a flip stream or the
    cross-account rule (they act beside the log's trades, D-339), the XFA second trade or collect (D-368)."""
    d = dict(draws)
    if any(len(b) for b in window):
        return d, False
    if d.get("mode") != "rotation" or not (d.get("hold_to_own_exit") or d.get("one_at_a_time") is not None):
        return d, False
    if d.get("flip") is not None or d.get("cross_account"):
        raise ReplayRefused("REFUSED (Q-264 round 8): a window with no trade under a flip stream or the cross-account "
                            "rule: those act beside the log's trades, so the timed switches are not lifted")
    params = getattr(d.get("protocol"), "params", None) or {}
    if params.get("xfa_second_trade") or params.get("xfa_collect_from") is not None:
        raise ReplayRefused("REFUSED (Q-264 round 8): a window with no trade under the XFA second trade or collect "
                            "(D-368): the timed switches are not lifted")
    return {**d, **TIMED_SWITCHES}, True


def check_vacuous(sd: Any, log: Sequence[Any] | None) -> None:
    """The belt, after the path on a window whose timed switches were lifted (`window_draws`): refused unless its
    router held no trade on any day and routed, skipped, skipped as busy or opposite and passed over none, and the
    lane's race log is empty. The guarantee itself is `window_draws`' condition (every block empty) and the vendored
    router's early return on a day with no trade (`TradeRouter.begin_day`); this confirms it, so a later change that
    lifted on a traded window while reporting the lift refuses here (the red team's m-1)."""
    r = getattr(sd, "router", None)
    if r is None or any(int(x) for x in r.n_trades) or r.routed or r.skipped or r.skipped_busy or r.passed_over \
            or r.skipped_opposite or log:
        raise ReplayRefused("REFUSED (Q-264 round 8): a window replayed with its timed switches lifted held, routed or "
                            "logged a trade")


#: Q-297b item 13 (E-409 (3)): the attribute a replayed path carries its race router's D-429 count under -- the offers
#: the strict rule skipped while an account held a position (`shared_days.TradeRouter.skipped_busy`). Written onto the
#: path object beside its records, never into them (`three_way_baseline.BaselineRecords`, the published counts): no
#: record, count or registered identity's output changes; `survey_reading.busy_of` reads it
BUSY_ATTR = "router_skipped_busy"

#: Q-304: the design job's key carrying the account conventions (`combined_conventions.KEY`, held equal by a test;
#: duck-typed here, so no module of the baselines' imports that one)
CONV_KEY = "q304_conventions"
#: Q-304 #13: the job's key carrying the regime scale, one a block day of the job's blocks
#: (`combined_conventions.REGIME_KEY`, held equal by a test); its blocks and facts are scaled with it
REGIME_KEY = "regime_scale"


def regime_window(args: Mapping[str, Any], unit: Any, n: int, conv: Any) -> np.ndarray | None:
    """Q-304 #13: the regime scale of the unit's window (the job's scale from the unit's start, `n` block days), None
    without one. Refused on a scale without the conventions' race (which reads it: the out-of-room threshold and the
    crumb at the day's scale) or a scale that does not cover the window."""
    scale = args.get(REGIME_KEY)
    if scale is None:
        if conv is not None and getattr(conv, "regime", False):
            raise ReplayRefused(f"REFUSED (Q-304 #13): the job's conventions carry the regime scale on, its arguments "
                                f"no {REGIME_KEY!r} (scale the prepared job first)")
        return None
    if conv is None or not getattr(conv, "regime", False) or not getattr(conv, "placeable", False):
        raise ReplayRefused(f"REFUSED (Q-304 #13): a job carrying {REGIME_KEY!r} carries the conventions with the "
                            "regime scale and the placeable race on")
    if unit is None:
        raise ReplayRefused("REFUSED (Q-304 #13): the regime scale is read on the race (a unit)")
    s = np.asarray(scale, dtype=float)
    a = int(unit.start)
    if a < 0 or a + int(n) > len(s) or not np.all(np.isfinite(s) & (s > 0)):
        raise ReplayRefused(f"REFUSED (Q-304 #13): the scale ({len(s)} days) does not cover the window "
                            f"[{a}, {a + int(n)}) with positive values")
    return s[a:a + int(n)]


def publish_busy(path: Any, sd: Any) -> int | None:
    """The replay's router's D-429 count written onto `path` (`BUSY_ATTR`, past any frozen dataclass's guard); None,
    and nothing written, where the draws hold no router count or the path takes no attribute."""
    n = getattr(getattr(sd, "router", None), "skipped_busy", None)
    if n is None or isinstance(n, bool) or int(n) != n:
        return None
    try:
        object.__setattr__(path, BUSY_ATTR, int(n))
    except (AttributeError, TypeError):
        return None
    return int(n)


def draws_for_window(blocks: Sequence[Any], args: Mapping[str, Any]) -> tuple[Any, bool]:
    """(the vendored `SharedDayDraws` over one replay window, as-happened, on the job's draws through `window_draws`;
    whether the window's timed switches were lifted)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.shared_days import SharedDayDraws

    window = list(blocks)
    draws, lifted = window_draws(window, args["draws"])
    return SharedDayDraws({0: window}, seed=args["seed"], replay=True, **draws), lifted


def replay(blocks: Sequence[Any], args: Mapping[str, Any], horizon: int, *, levers: LP.Levers,
           dates: Sequence[str] | None = None, unit: Any = None, lane: int = 0, outcome: str = "race",
           log: list | None = None, counts: dict | None = None, published: list | None = None,
           min_rpc: Any) -> Any:
    """`three_way_baseline.replay` with RD-03's path and the design's options (the module docstring)."""
    lv = LP.check_levers(levers)
    if lv is None:
        raise ReplayRefused("REFUSED: the survey's replay takes the design's levers (Levers(), all off, at least)")
    if outcome not in TB.OUTCOMES:
        raise ValueError(f"outcome is one of {TB.OUTCOMES}, got {outcome!r}")
    if outcome != "vendored" and unit is None:
        raise ValueError("the race needs the unit's coin field and the trades' facts")
    n = int(horizon)
    if dates is not None:
        lv = lv.with_dates(list(dates)[:n])
    elif lv.reactivations:
        raise ReplayRefused("REFUSED: a reactivation's window is read in calendar days: the replay needs its dates")
    from extended import use_vendored_stage2

    use_vendored_stage2()
    sd, lifted = draws_for_window(blocks[:n], args)
    cache = None
    if min_rpc is None or (isinstance(min_rpc, str) and min_rpc != VENDORED_D318):
        raise ReplayRefused(f"REFUSED (E-323 m2-2): min_rpc is the declared threshold or {VENDORED_D318!r}, got "
                            f"{min_rpc!r}")
    if min_rpc != VENDORED_D318:
        rrs = policy_rrs(args)
        cache = causal_offered(sd, rrs, min_rpc)
    kw = sd.lockstep_kwargs()
    if "flip" in kw:
        raise ValueError("REFUSED: a flip stream is not read on the baseline mode")
    cf, ff = kw["combine_draw_factory"], kw["funded_draw_factory"]
    book: dict = {"alerts": set(), "held": {}}
    built: list = []

    m3, m3_draws = args.get("m3"), []                    # Q-297b item 7: M3 on every account's draw (combined_news)
    if m3 is not None and not getattr(type(m3), "IS_M3_SPEC", False):
        raise ReplayRefused(f"REFUSED: the job's 'm3' key is an M3 spec (combined_news.M3Spec), got {type(m3).__name__}")
    conv, races = args.get(CONV_KEY), []                 # Q-304: a design job's account conventions (combined_conventions)
    if conv is not None and not getattr(type(conv), "IS_CONVENTIONS", False):
        raise ReplayRefused(f"REFUSED: the job's {CONV_KEY!r} key is the conventions (combined_conventions."
                            f"Conventions), got {type(conv).__name__}")
    state = check_state_sizing(args.get("state_sizing"))
    election = check_election(args)
    if election is not None:
        from extended import dll_election as DE
    win = regime_window(args, unit, n, conv)             # Q-304 #13: the window's day scale, or None

    def account_draw(factory):
        """One account's draw: the vendored draw; M3 on it (Q-297b item 7; Q-304 #6: innermost, so its `can_take` is
        the router's question on the trade as the outer wrappers size it); A17's state rule (Q-203b) and the election
        (Q-282) over it; the race outermost -- under the conventions (Q-304 #8, #9), their race."""
        def make(i, d):
            draw = factory(i, d)
            if m3 is not None:
                draw = m3.wrap(draw, unit=unit, dates=dates, sizing=args["draws"]["sizing"])
                m3_draws.append(draw)
            if state is not None:
                draw = state.wrap(draw)
                if win is not None:                      # Q-304 #13: A17 reads its stop at the day's scaled tick
                    draw.scale_days(win)
            if election is not None:
                draw = DE.ElectedDraw(draw, election)
            if cache is not None:                        # E-323 m2-1: every draw on the shared declared cache
                check_shared([draw], cache)
                built.append(draw)
            race = TB.RaceOver(draw, unit, lane, outcome, log, counts, book)   # the race's one door
            if conv is not None:                         # Q-304 #8: the placeable race, made in place
                race = conv.place(race, scale=win)
            races.append(race)
            return race
        return make

    kw["combine_draw_factory"] = account_draw(cf)
    kw["funded_draw_factory"] = account_draw(ff)
    LP.take_published()
    p = LP.simulate_lockstep_path(args["draws"]["protocol"], seed=args["seed"], horizon_days=n + 1, **args["path"],
                                  **kw, levers=lv)
    got = LP.take_published()
    publish_busy(p, sd)                                  # Q-297b item 13: the router's D-429 count beside the path
    if m3 is not None:                                   # Q-297b item 7: M3's stand-asides, counted by reason
        m3.publish(p, m3_draws, got)
    if conv is not None:                                 # Q-304 #9: the funded accounts ended out of room
        conv.publish(p, races)
    if lifted:
        check_vacuous(sd, log)
    if cache is not None:
        check_shared(built, cache)
        check_offered(cache, rrs, min_rpc)
    if published is not None:
        published.append(got)
    return p


def simulate(blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], Any], start: int,
             seed_indices: Sequence[int], horizon: int, *, levers: LP.Levers, dates: Sequence[str] | None = None,
             published: list | None = None, min_rpc: Any, **kw: Any) -> Any:
    """`three_way_baseline.simulate` with its replay this module's (the module docstring); `dates` are the job's
    session dates (block day i's date `dates[i]`), as the baseline mode takes them."""
    lv = LP.check_levers(levers)

    def rp(sl, a, h, **k):
        window = None if dates is None else list(dates)[int(start):int(start) + int(h)]
        return replay(sl, a, h, levers=lv, dates=window, published=published, min_rpc=min_rpc, **k)

    with _LOCK:
        if TB.replay is not REPLAY:
            raise ReplayRefused("REFUSED: three_way_baseline.replay is not the original captured at import")
        TB.replay = rp
        try:
            return TB.simulate(blocks, args, facts, start, seed_indices, horizon, dates=dates, **kw)
        finally:
            TB.replay = REPLAY


__all__ = ["TASK", "HOUSE", "EXPIRY", "REPLAY", "ReplayRefused", "STATE_FIRM", "STATE_BASE", "STATE_TEXT", "A4_CONFIG",
           "A5_MODE", "KINDS", "one_cell", "StateTerms", "StateSizing", "state_sizing", "check_state_sizing", "state_level",
           "StateSizedDraw", "base_draw", "check_election", "DLL_EPS", "levers_of", "policy_rrs", "causal_offered",
           "check_offered", "check_shared", "VENDORED_D318", "CACHE_SOURCES_SHA256", "cache_sources", "cache_source_problems", "replay", "simulate",
           "TIMED_SWITCHES", "window_draws", "check_vacuous", "draws_for_window", "BUSY_ATTR", "publish_busy",
           "CONV_KEY", "REGIME_KEY", "regime_window"]

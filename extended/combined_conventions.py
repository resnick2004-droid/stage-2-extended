"""Q-304 (E-422 (4); the operator's review of the second checkpoint exports, items #7-#13 and #18; fix round 1, the
lead's ruling E-429): **the combined family's account and evaluation conventions**, each declared in the draft
(`prereg/DRAFT_F-XX_combined_survey.md`, section 3's "The account conventions"), split in two (E-429, the objective's
"same convention", CHARTER section 2: a firm or market convention on the design arms alone is a false-pass channel):

* **(A) the mechanics** (`MECHANICS`) -- what the firm, the exchange or the platform does: M3 decided at routing (#6),
  the whole-tick placement of a target or a floor-cut level (#8's placement, not its contract scaling), the crumb
  closed at the close (#9), the seat (#10), the half-days (#11), the 4-5 PM CT request (#12), the regime scale (#13).
  They apply to the designs **and** to the re-read baselines (naive coin, P-14, P-15, P-16 and their elected
  variants as the survey re-reads them), paired on the same coin keys: `mechanics_job` puts a baseline job under
  `Conventions.mechanics()` (the switch `BASELINE_CONVENTIONS` = "mechanics", read by `combined_engine.EngineReader`),
  and the reader refuses a baseline whose mechanics differ from the designs' (`baseline_problems`).
* **(B) the design's policy** (`POLICY`) -- how a design chooses to trade: #7's margin under the consistency cap, #8's
  cost-floor contract scaling, #18's room cap on every phase. Design-only, the design's fixed values; a baseline keeps
  its registered policy (E-422 (a): P-16 unchanged as a policy).

The B-I identities stay at the registered convention, every convention off: the registered baselines' modules, the
pre-gate and the identities name nothing of this module (`tests/test_combined_conventions.py`'s grep guard) and the
identities' door refuses both job keys (`survey_reading.IDENTITY_OFF_KEYS`).

    from extended import combined_conventions as CC
    conv = CC.declared()                          # the family's values: the margin, the cost floor, the switches
    args = CC.apply(job.args, conv)               # a design job's arguments under them (the job's KEY says so)
    bjob = CC.mechanics_job(baseline_job, conv, CC.world_scale(world))   # a re-read baseline's: the mechanics alone

**#7, the consistency cap with a margin.** A3 is `cap` (`combined_space.A3_FIXED`): one trade an account a session
(the operator's rule, E-372 (5); `survey_runner.policy_for` under a per-phase w) with the evaluation's D-313 cap on
(`consistency_cap_exits`). The Combine account takes `margin_class`: the day's allowance is (0.55 - m) x the effective
target less the day's gain (`day_allowance`, D-313's, with the margin), and the need-aware exit's need (D-306's
`need_to_pass`) is the effective target plus m x the profit target less the balance, given only where the day's gain
would stay at or below (0.55 - m) x the balance it reaches -- m = `MARGIN` = 0.005, declared: the ledger's boundary
note (`combine_consistency_boundary_note`, 8284208 "at or below" against 8284197 "below") leaves exactly 0.55 in
doubt, so no pass is planned on 0.55 or on the target itself. The lock's own test (the vendored `trade_day`, the target
lifted only above 0.55 x) is the firm's, unchanged. Each call tells the account's race which kind of exit the need is
(`need_kind`: `pass` or `consistency`), for #8's rounding.

**#8, whole-tick placeable targets and a minimum target** (`PlaceableRace`, the race's wrapper on a job carrying
`KEY`, `TB.RaceOver`'s law otherwise unchanged). A need-capped target -- the race's as-placed min(G, (need + e + x_t)
/ d) -- is placed at whole ticks: **rounded up** for a pass need (the need met exactly or exceeded by under one tick of
the position), **rounded down** for the consistency allowance (so the cap is never crossed by the rounding; the
draft's interpretation, stated). A cut target under the cost floor (`min_target_ticks`, the Combine row's
`cost_drag_floor_ticks`, `lever_space.one_band()`'s lower edge) takes **fewer contracts** (the design's policy; a
baseline's race, scope `mechanics`, places the whole-tick target at its registered count and trades nothing where that
target is under one tick, `below_min`) -- the most, down from the
sized count, whose cut target is at least the floor -- so the need is still met; it never skips the need: a pass need
that no count reaches at the floor takes one contract at the floor (the need then exceeded by more than a tick, the
declared corner); an allowance that one contract cannot carry at the floor is no trade (`below_min`). The loss barrier
where the room cuts it (the floor-cut level, room - e - x_s) is placed at whole ticks at or above the floor (rounded
toward the entry) wherever one whole tick fits and the fill's own check still passes. Each change is written beside
the trade (`need_asked`, `need_kind`, `contracts_asked`, `need_scaled`, `G_whole`, `L_whole`, `room_placed`, `min_target_corner`).

**#9, a crumb funded account ends at the close** (`crumb_class`). A funded account whose room above its floor at the
close is under one micro at the cost floor (`crumb_room` = `min_target_ticks` x a micro's dollars a tick) is closed at
that close as out of room -- by the trader, as the policy's abandon closes one (`close_abandoned`'s fields: not a
breach, nothing of the balance credited; a payout requested at that close still arrives) -- so it is never routed a
signal it cannot fund. Counted on the path (`FUNDED_OUT_OF_ROOM`).

**#10, the seat frees the same evening** (`Protocol.params["seat_frees"]`, D-339; the re-composed path,
`levers_path.py` 772): `seat_frees` `same_evening` by default, `next_session` the declared fallback -- the ledger's
`xfa_seat_frees_at` is not verified (`levers_terms.NEVER_LOADED`, U-3; the lead's Q-307 verifies it), so the switch is
the lead's to set before the pin.

**#11, holiday half-days keep their early sessions** (`HalfDayWindows`), **built and held off for both arms**
(`Conventions.half_days` False, E-429): the re-read baselines' registered tables hold no row on an early close (P-14
walks the A1 days, P-15 and P-16 coin the A1 days, `combined_additions` keeps early closes out for designs and
baselines alike), so admitting a design's half-day sessions would trade the designs on days the baselines cannot --
the pairing E-429 forbids; the baselines' half-day rows are a generator item of their own (the lead's). The rule as
built: A search-year
date of `config/calendar_early_closes.csv` of kind holiday or early_close whose source records the bar store's last bar
"(as scheduled)" is a verified half-day (the lead's ruling on Q-307: Topstep's article 13350348 states the 15-minute
rule with a 2026 table only, so the exchange's schedule as the store confirms it stands for the date's close). On one,
the sessions whose live window ends before the early close less 15 minutes are admitted, every position flat by then
(the `early_close` window: no order goes live in it, `triggers.rules_for` ends every walk at its start, under the hold
rule too); a later session stays void, and so does the whole date where any other void reason holds (a data defect,
H2's). Applying Topstep's current 15-minute rule to CME's past calendar is a declared assumption (E-424).

**#12, payout requests in the 4-5 PM CT window** (`payout_timing` = the vendored `REQUEST_4_TO_5PM`): the eligible day
is the request day; the next session counts toward the next cycle (`FundedAccount.request_day_next` stays False).

**#18, the loss limit is never a stop** (`room_capped_sizing`): the registered sizing with its room cap on both kinds
(D-313's whole micros of the room, the funded kind added): no trade's dollars at the stop exceed the account's room in
any phase. The evaluation's low-room action is the state solve's (Q-306); here the evaluation side is the constraint
only (D-313's cut, unchanged). `survey_runner.check_sizing` admits this variant only on a job carrying `KEY`.

**#13, regime normalisation** (`regime_scale`, `world_scale`, `scale_prepared`, `mechanics_job`), **on for the designs
and the re-read baselines together** (E-429; `Conventions.regime` True): s_d = the reference level / day d's level,
the level the median of the route's trail measure (`survey_route.trailing`) pooled over the 20 trading days ending at
d (each T(d') from days before d' only, so nothing after d's open is read), the reference the same pooled median over
2023-10-02 to 2023-12-29. One world scale serves every arm (`world_scale`: all four S1 sessions pooled, so a design's
and a baseline's day carry the same s_d whatever slots each reads -- the build's interpretation). Sizing, the caps and
the per-micro costs act on risk_per_contract x s_d (the blocks' `risk_per_contract`, the facts' `tick_value`), the walk
and the coin in real ticks (no coin key moves: the dates, the blocks' days and the facts' keys are the same). The
dollar thresholds a micro is read against -- D-318's declared least risk a micro, #9's crumb room, A17's stop in
ticks -- are read at the session's scale (`PlaceableRace.q304_session`, `q304_scale_for`; `StateSizedDraw.scale_days`).

Nothing here reads a bar, a result file or an outcome; nothing draws randomness.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from typing import Any, Mapping, Sequence

import numpy as np

from extended import three_way_baseline as TB

TASK = "Q-304"
#: the design job's key carrying the conventions (`apply`); a baseline job never carries it
KEY = "q304_conventions"
#: #7: the declared margin under the ledger's consistency fraction
MARGIN = 0.005
#: #10: the switch's levels, the default first
SEAT_FREES = ("same_evening", "next_session")
#: #12: the payout request's timing (the vendored `propedge.contract.payout_timing.REQUEST_4_TO_5PM`, held equal)
PAYOUT_TIMING = "4_to_5pm_ct"
#: #13: the reference quarter (the last of the search years) and the last date any scale reads
REF_FIRST, REF_LAST = "2023-10-02", "2023-12-29"
LAST_READ = "2023-12-29"
#: #13: the trailing sessions the level's median pools
LEVEL_SESSIONS = 20
#: #13: the job's key carrying the regime scale (`survey_replay.REGIME_KEY`, held equal by a test)
REGIME_KEY = "regime_scale"
#: #13: on a synthetic world only (the tests' toy, which holds no reference quarter), the reference is the pooled
#: median over its last this many sessions; a real world always reads the reference quarter
SYNTHETIC_REF_SESSIONS = 60
#: E-429 (the lead's split): the scopes a job's conventions take -- a design's (mechanics and the design's policy) or a
#: re-read baseline's (the mechanics alone)
SCOPES = ("design", "mechanics")
#: E-429 (A): the mechanics -- what the firm, the exchange or the platform does -- each on the designs and the re-read
#: baselines alike, paired (`mechanics_key`): M3 at routing (#6, the job's `m3`), the whole-tick placement (#8's
#: `placeable`), the crumb's end (#9), the seat (#10), the half-days (#11), the request window (#12), the regime scale
#: (#13), and the cost floor and a micro's dollars a tick they are read at
MECHANICS = ("min_target_ticks", "tick_value", "seat_frees", "payout_timing", "placeable", "crumb", "half_days",
             "regime")
#: E-429 (B): the design's policy -- how a design chooses to trade -- on the designs only: #7's margin, #8's cost-floor
#: contract scaling (the design scope's race), #18's room cap on every phase
POLICY = ("margin", "room_cap_funded", "scope")
#: E-429: the re-read baselines' conventions (`combined_engine.EngineReader`'s switch)
BASELINE_CONVENTIONS = "mechanics"
#: #9: the path's count of funded accounts ended out of room
FUNDED_OUT_OF_ROOM = "funded_out_of_room"
EPS = 1e-9
TOL = 1e-9
#: the provenance line a design job carries under `KEY` (`combined_engine.CombinedRunner.job`)
TEXT = ("the combined family's account conventions (Q-304, the draft's section 3): the consistency cap's margin "
        f"{MARGIN:g} (#7), whole-tick placeable levels and the cost-floor minimum target (#8), a crumb funded account "
        "ended at the close (#9), the seat freed by the declared switch (#10), payout requests 4-5 PM CT (#12), the "
        "room cap on every phase (#18), the regime scale (#13); the half-days held off (#11); the mechanics on the "
        "re-read baselines too (E-429)")


class ConventionRefused(ValueError):
    """A convention or an input this family cannot stand behind."""


# ------------------------------------------------------------------------------------------------ the declaration


@dataclass(frozen=True)
class Conventions:
    """The family's conventions on a design job (the module docstring)."""

    min_target_ticks: int
    tick_value: float
    margin: float = MARGIN
    seat_frees: str = SEAT_FREES[0]
    payout_timing: str = PAYOUT_TIMING
    room_cap_funded: bool = True
    placeable: bool = True
    crumb: bool = True
    half_days: bool = False
    regime: bool = True
    scope: str = SCOPES[0]
    IS_CONVENTIONS = True

    def __post_init__(self) -> None:
        if not (0.0 <= float(self.margin) < 0.55):
            raise ConventionRefused(f"REFUSED: the margin is in [0, 0.55), got {self.margin!r}")
        if self.seat_frees not in SEAT_FREES:
            raise ConventionRefused(f"REFUSED: seat_frees is one of {SEAT_FREES}, got {self.seat_frees!r}")
        if self.payout_timing != PAYOUT_TIMING:
            raise ConventionRefused(f"REFUSED: the family's payout timing is {PAYOUT_TIMING!r}")
        if self.scope not in SCOPES:
            raise ConventionRefused(f"REFUSED: the conventions' scope is one of {SCOPES}, got {self.scope!r}")
        if self.scope == "mechanics" and (float(self.margin) != 0.0 or self.room_cap_funded):
            raise ConventionRefused("REFUSED (E-429): a baseline's conventions are the mechanics alone -- no margin "
                                    "(#7) and no room cap on every phase (#18), the design's policy")
        if self.regime and not self.placeable:
            raise ConventionRefused("REFUSED (#13): the regime scale is read on the placeable race (its out-of-room "
                                    "threshold and the crumb at the day's scale)")
        if int(self.min_target_ticks) < 1 or not float(self.tick_value) > 0:
            raise ConventionRefused("REFUSED: the cost floor is a positive whole tick count, a micro's tick positive")

    @property
    def crumb_room(self) -> float:
        """#9: one micro's dollars at the cost floor (at the reference level; the day's scale on it under #13)."""
        return float(self.min_target_ticks) * float(self.tick_value)

    def mechanics(self) -> "Conventions":
        """E-429 (A): these conventions' mechanics alone -- a re-read baseline's: the design's policy off (no margin,
        no room cap on every phase, the race placing whole ticks without the cost-floor scaling)."""
        return dataclasses.replace(self, margin=0.0, room_cap_funded=False, scope="mechanics")

    def mechanics_key(self) -> tuple:
        """The mechanics' values (`MECHANICS`), equal on a design and its re-read baselines (`pairing_problems`)."""
        return tuple((k, getattr(self, k)) for k in MECHANICS)

    def place(self, race: Any, scale: Any = None) -> Any:
        """`survey_replay.replay`'s hook: the account's race -- built through the race's one door
        (`three_way_baseline.RaceOver`, which `survey_route.route_simulate` swaps for its accounted door) -- made
        #8's `PlaceableRace` in place (its class, its own state), with the window's regime scale (#13) where the job
        carries one; unchanged when #8 is off."""
        if not self.placeable:
            if scale is not None:
                raise ConventionRefused("REFUSED (#13): the regime scale is read on the placeable race")
            return race
        return PlaceableRace.adopt(race, self, scale)

    def sizing_ok(self, sizing: Any, registered: Any) -> bool:
        """`survey_runner.check_sizing`'s one admitted variant (#18): the registered sizing with its room cap on the
        funded kind too, with that convention on."""
        return bool(self.room_cap_funded) and sizing == room_capped_sizing(registered)

    def publish(self, path: Any, races: Sequence[Any]) -> int:
        """`survey_replay.replay`'s hook after the path: #9's count (`publish_out_of_room`)."""
        return publish_out_of_room(path, races)


def declared(**over: Any) -> Conventions:
    """The family's conventions: the cost floor from the lever table's band file (`lever_space.one_band()`'s lower
    edge, the Combine row's `cost_drag_floor_ticks`), a micro's dollars a tick (`survey_runner.micro_tick_value`), the
    declared margin and switches; `over` sets a switch (the lead's fallbacks), never the floor or the tick."""
    from extended import lever_space as LS
    from extended import survey_runner as RN
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.contract.payout_timing import REQUEST_4_TO_5PM

    if REQUEST_4_TO_5PM != PAYOUT_TIMING:
        raise ConventionRefused(f"REFUSED: the vendored request timing is {REQUEST_4_TO_5PM!r}, not {PAYOUT_TIMING!r}")
    bad = sorted(set(over) & {"min_target_ticks", "tick_value"})
    if bad:
        raise ConventionRefused(f"REFUSED: {bad} are read, never set")
    return Conventions(min_target_ticks=int(LS.one_band()["lo_ticks"]), tick_value=float(RN.micro_tick_value()), **over)


def check(conv: Any) -> Conventions | None:
    if conv is not None and not isinstance(conv, Conventions):
        raise ConventionRefused(f"REFUSED: a job's conventions are a Conventions, got {type(conv).__name__}")
    return conv


# ------------------------------------------------------------------------------------------------ #7: the margin


def _tag(acct: Any, kind: str | None) -> None:
    f = getattr(type(getattr(acct, "draw", None)), "need_kind", None)
    if callable(f):
        acct.draw.need_kind(kind)


@lru_cache(maxsize=None)
def margin_class(base: type, margin: float) -> type:
    """`base` (the vendored `CombineAccount`, or the election's subclass of it) with #7's margin (the module
    docstring). Made once a (base, margin), so a job's class is one object."""
    m = float(margin)
    if getattr(base, "Q304_MARGIN", None) is not None:
        raise ConventionRefused(f"REFUSED: {base.__qualname__} carries a margin already")

    def need_to_pass(self: Any, rules: Any, day_pnl: float) -> float | None:
        frac = float(rules.consistency_max_day_frac)
        target = float(rules.profit_target)
        x = max(target, float(self.best_day) / frac) - float(self.B)
        if x <= EPS:
            _tag(self, None)
            return None
        x = x + m * target                                  # the pass planned above the target, never on it
        if frac < 1.0 and float(day_pnl) + x > (frac - m) * (float(self.B) + x) + EPS:
            _tag(self, None)
            return None
        _tag(self, "pass")
        return float(x)

    def day_allowance(self: Any, rules: Any, day_pnl: float) -> float:
        frac = float(rules.consistency_max_day_frac)
        target_eff = max(float(rules.profit_target), float(self.best_day) / frac)
        _tag(self, "consistency")
        return float((frac - m) * target_eff - float(day_pnl))

    name = f"Margin{base.__name__}"
    return type(name, (base,), {"need_to_pass": need_to_pass, "day_allowance": day_allowance, "Q304_MARGIN": m,
                                "__module__": __name__, "__qualname__": name,
                                "__doc__": f"{base.__qualname__} with the consistency margin {m:g} (Q-304 #7)"})


# ------------------------------------------------------------------------------------------------ #9: crumbs


@lru_cache(maxsize=None)
def crumb_class(base: type, room: float) -> type:
    """`base` (the vendored `FundedAccount`, A18's or the election's subclass) ending at the close as out of room when
    its room is under `room` (the module docstring)."""
    room = float(room)
    if not room > 0:
        raise ConventionRefused(f"REFUSED: the crumb room is positive, got {room!r}")

    def trade_day(self: Any, rules: Any, policy: Any, cap: float, rel_day: int, calendar_day: int, *a: Any,
                  **k: Any) -> Any:
        out = base.trade_day(self, rules, policy, cap, rel_day, calendar_day, *a, **k)
        at = getattr(getattr(self, "draw", None), "q304_scale_for", None)   # #13: the next session's scale
        s = 1.0 if at is None else float(at(int(rel_day) + 1))
        if not self.closed and self.ended_on is None and float(self.B) - float(self.F) < room * s - EPS:
            self.close_abandoned(int(calendar_day))   # closed by the trader, as the policy's abandon closes one (D-329)
            self.q304_out_of_room = True
            mark = getattr(type(getattr(self, "draw", None)), "mark_out_of_room", None)
            if callable(mark):
                self.draw.mark_out_of_room()
        return out

    name = f"Crumb{base.__name__}"
    return type(name, (base,), {"trade_day": trade_day, "q304_out_of_room": False, "Q304_CRUMB_ROOM": room,
                                "__module__": __name__, "__qualname__": name,
                                "__doc__": f"{base.__qualname__} ended out of room under ${room:g} (Q-304 #9)"})


# ------------------------------------------------------------------------------------------------ #18: the room cap


def room_capped_sizing(sizing: Any) -> Any:
    """#18: the registered sizing with its room cap on the funded kind too."""
    have = tuple(getattr(sizing, "room_cap", None) or ())
    return dataclasses.replace(sizing, room_cap=tuple(sorted({*have, "combine", "funded"})))


# ------------------------------------------------------------------------------------------------ the job


def apply(args: Mapping[str, Any], conv: Conventions) -> dict[str, Any]:
    """A job's arguments under the conventions: the protocol's `seat_frees`, the path's `payout_timing`, the funded
    class with #9's end, and `KEY`; on a design's (scope `design`) also the Combine class with #7's margin and the
    sizing with #18's room cap. The regime scale (#13) is the prepared job's (`scale_prepared`, `mechanics_job`)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import CombineAccount, FundedAccount

    check(conv)
    if args.get(KEY) is not None:
        raise ConventionRefused("REFUSED: the job carries the conventions already")
    draws, path = dict(args["draws"]), dict(args["path"])
    proto = draws["protocol"]
    draws["protocol"] = dataclasses.replace(proto, params={**dict(proto.params or {}), "seat_frees": conv.seat_frees})
    if conv.room_cap_funded:
        draws["sizing"] = room_capped_sizing(draws["sizing"])
    path["payout_timing"] = conv.payout_timing
    if float(conv.margin) > 0:                           # #7, the design's policy (E-429 (B)): a baseline's none
        path["combine_account_cls"] = margin_class(path.get("combine_account_cls") or CombineAccount,
                                                   float(conv.margin))
    if conv.crumb:
        path["funded_account_cls"] = crumb_class(path.get("funded_account_cls") or FundedAccount, conv.crumb_room)
    return {**dict(args), "draws": draws, "path": path, KEY: conv}


def declared_sizing_ok(sizing: Any, registered: Any, args: Mapping[str, Any] | None) -> bool:
    """`survey_runner.check_sizing`'s one admitted variant: #18's room cap on a job carrying `KEY` with it on."""
    conv = check(None if args is None else args.get(KEY))
    return conv is not None and conv.room_cap_funded and sizing == room_capped_sizing(registered)


# ------------------------------------------------------------------------------------------------ #8: the race


def _base(draw: Any) -> Any:
    seen = 0
    while hasattr(type(draw), "wrapped_draw"):
        draw = draw.wrapped_draw
        seen += 1
        if seen > 8:
            raise ConventionRefused("REFUSED: a draw wrapped more than eight deep")
    return draw


def whole_target(x: float, kind: str | None) -> int:
    """#8: a cut target of `x` ticks at whole ticks: up for a pass need (and any need of no stated kind), down for the
    consistency allowance."""
    if kind == "consistency":
        return int(math.floor(float(x) + TOL))
    return int(math.ceil(float(x) - TOL))


class PlaceableRace(TB.RaceOver):
    """`three_way_baseline.RaceOver` with #8's placeable levels (the module docstring); its own state kept apart from
    the wrapped draw's (`object.__setattr__`)."""

    TAKES_NEED_KIND = True

    def __init__(self, inner: Any, unit: Any, lane: int, outcome: str, log: Any, counts: Any, book: Any = None, *,
                 conv: Conventions, scale: Any = None):
        super().__init__(inner, unit, lane, outcome, log, counts, book)
        self._own(conv, scale)

    def _own(self, conv: Conventions, scale: Any = None) -> None:
        object.__setattr__(self, "_conv", check(conv))
        object.__setattr__(self, "_kind", None)
        object.__setattr__(self, "q304_oor", False)  # never `out_of_room`: D-318's method name
        object.__setattr__(self, "_notes", {})
        if scale is not None and not conv.regime:
            raise ConventionRefused("REFUSED (#13): a regime scale on conventions with the regime off")
        object.__setattr__(self, "_scale", None if scale is None else np.asarray(scale, dtype=float))
        object.__setattr__(self, "_session_s", None)

    def _note(self, h: int, j: int, room: float, info: dict, out: float) -> None:
        """The race's log row with #8's notes beside (what moved, and from what); its `room` the account's room as
        handed, the room the whole-tick barrier was placed at beside (`room_placed`)."""
        notes = dict(object.__getattribute__(self, "_notes"))
        raw = notes.pop("room_raw", None)
        if raw is not None:
            notes["room_placed"], room = float(room), float(raw)
        super()._note(h, j, room, {**info, **notes}, out)

    @classmethod
    def adopt(cls, race: Any, conv: Conventions, scale: Any = None) -> "PlaceableRace":
        """A race the door built (exactly the race's class, `three_way_baseline.RaceOver` as captured when this class
        was made), made this class in place -- its wrapped draw, unit, lane, log, book and state untouched; `scale`
        the window's regime scale (#13), one a block day of the window, or None."""
        base = cls.__mro__[1]
        if type(race) is not base:
            raise ConventionRefused(f"REFUSED (#8): the door built a {type(race).__name__}, not the race {base.__name__}")
        object.__setattr__(race, "__class__", cls)
        race._own(conv, scale)
        return race

    # -- #13: the day's scale, read where a dollar figure meets the room

    def _block_of(self, rel_day: int) -> int | None:
        """The window's block day an account's session `rel_day` reads (the vendored draw's own mapping, as A17's
        `_index` reads it); the nearest earlier block day where that session has none; None before the first."""
        b = _base(object.__getattribute__(self, "_inner"))
        t = int(rel_day) if b.relative_days else int(b.start_day) + 1 + int(rel_day)
        while t >= 0:
            h = int(b.table.historical_day(t))
            if h >= 0:
                return h
            t -= 1
        return None

    def q304_scale_for(self, rel_day: int) -> float:
        """#13: the regime scale of the account's session `rel_day` (1 without a scale)."""
        sc = object.__getattribute__(self, "_scale")
        if sc is None:
            return 1.0
        h = self._block_of(rel_day)
        return float(sc[0]) if h is None else float(sc[min(int(h), len(sc) - 1)])

    def q304_session(self, rel_day: int) -> None:
        """`levers_path`'s call before D-318's out-of-room check: the session that check is for (#13)."""
        object.__setattr__(self, "_session_s", self.q304_scale_for(rel_day))

    def out_of_room(self, balance: float, floor: float) -> bool:
        """D-318's out-of-room test (the vendored draw's) with its threshold -- the declared causal least risk a micro
        (`survey_replay.causal_offered`) -- at the session's regime scale (#13): the least micro costs that many times
        more where the day's level is below the reference. Without a scale, the wrapped draw's own test."""
        inner = object.__getattribute__(self, "_inner")
        if object.__getattribute__(self, "_scale") is None:
            return inner.out_of_room(balance, floor)
        s = object.__getattribute__(self, "_session_s")
        if s is None:
            raise ConventionRefused("REFUSED (#13): the out-of-room test read before its session (q304_session)")
        object.__setattr__(self, "_session_s", None)
        b = _base(inner)
        if not b.rule.room_capped(b.kind) or b._rpc is None:
            return False
        return float(balance) - float(floor) + 1e-9 < float(b._min_offered_rpc(b._rr)) * float(s)

    def need_kind(self, kind: str | None) -> None:
        object.__setattr__(self, "_kind", kind)

    def mark_out_of_room(self) -> None:
        object.__setattr__(self, "q304_oor", True)

    def _fee(self, n: int, lt: Mapping[str, Any], f: Any) -> float:
        b = _base(object.__getattribute__(self, "_inner"))
        rule = getattr(b, "rule", None)
        if lt.get("fee") is not None and rule is not None and getattr(rule, "fee_schedule", None) is not None:
            return float(rule.fee_dollars(int(n)))
        if f.fee_per_contract is None:
            raise ConventionRefused("REFUSED (#8): the trade's fee at another count is unknown")
        return float(f.fee_per_contract) * int(n)

    def _law(self, h: int, j: int, risk: float, lt: Any, room: float, st: list, vend: float) -> tuple[float, dict]:
        if object.__getattribute__(self, "_mode") != "race":
            return super()._law(h, j, risk, lt, room, st, vend)
        if object.__getattribute__(self, "_table") is not None and lt.get("stretch"):
            # Q-306d: a solved table's collect trade -- its target the solve's whole tick and its stop the E-237 race's
            # fractional L (`three_way_baseline.table_collect`): #8's need cut and whole-tick floor level not applied.
            # m-3 (the lead's ruling): strategy trades under the table keep #8 (below); collect keeps the E-237 stop
            return super()._law(h, j, risk, lt, room, st, vend)
        conv: Conventions = object.__getattribute__(self, "_conv")
        u = object.__getattribute__(self, "_unit")
        arm = u.arm
        _key, f = u.key(h, j, lt)
        R = lt.get("rr")
        if R is None:
            return super()._law(h, j, risk, lt, room, st, vend)       # the race's own refusal (C2-6)
        stop = int(f.stop_ticks)
        G_full = float(TB.target_ticks(float(R), stop))
        kind = object.__getattribute__(self, "_kind")
        need = lt.get("need")
        n0 = lt.get("contracts")
        rpc = lt.get("risk_per_contract")
        notes: dict[str, Any] = {}

        def costs(n: int) -> tuple[float, float, float, float]:
            d = n * float(rpc) / stop
            extra = float(arm.worse_ticks) * d
            fee = self._fee(n, lt, f) if n != n0 or lt.get("fee") is None else float(lt["fee"])
            e = f.e_ticks * d + fee + extra
            return d, e, f.xt_ticks * d + extra, f.xs_ticks * d + extra

        n = None if n0 is None else int(n0)
        capped = (need is not None and np.isfinite(float(need)) and float(need) > EPS and n is not None and n >= 1
                  and rpc is not None)
        if capped:
            need = float(need)
            d, e, xt, _xs = costs(n)
            x = (need + e + xt) / d
            if x < G_full - TOL and conv.scope == "mechanics":       # E-429 (A): a baseline's, placed whole
                G_pick = whole_target(x, kind)
                if G_pick < 1:                                         # no whole tick: the platform places none
                    notes.update(need_asked=need, need_kind=kind)
                    info = {"law": "below_min", "kind": f.kinds.get(float(R)), "R": float(R), "G": float("nan"),
                            "need": need, **notes}
                    super()._note(h, j, room, info, math.nan)
                    return math.nan, info
                notes.update(need_asked=need, need_kind=kind)
                lt["need_asked"], lt["need_kind"] = need, kind
                lt["need"] = float(G_pick) * d - e - xt
                notes["G_whole"] = int(G_pick)
            elif x < G_full - TOL:                                     # the need cuts the target
                floor_t = int(conv.min_target_ticks)
                reach: dict[int, int] = {}                             # count -> its whole cut target, need reachable
                for m in range(n, 0, -1):
                    dm, em, xtm, _ = costs(m)
                    xm = (need + em + xtm) / dm
                    if xm < G_full - TOL:
                        reach[m] = whole_target(xm, kind)
                ok = [m for m, G in reach.items() if G >= floor_t]
                if ok:
                    pick = max(ok)
                    G_pick = reach[pick]
                elif kind == "consistency":
                    notes.update(need_asked=need, need_kind=kind)
                    info = {"law": "below_min", "kind": f.kinds.get(float(R)), "R": float(R), "G": float("nan"),
                            "need": need, **notes}
                    super()._note(h, j, room, info, math.nan)
                    return math.nan, info
                else:                                                  # the declared corner: the floor, need exceeded
                    pick = min(reach)
                    G_pick = int(min(G_full, max(floor_t, reach[pick])))
                    notes["min_target_corner"] = True
                if pick != n:
                    self._rescale(lt, n, pick, float(rpc), f)
                    notes.update(contracts_asked=n, need_scaled=True)
                    n = pick
                    risk = n * float(rpc)
                d, e, xt, _xs = costs(n)
                notes.update(need_asked=need, need_kind=kind)
                lt["need_asked"], lt["need_kind"] = need, kind
                lt["need"] = float(G_pick) * d - e - xt
                notes["G_whole"] = int(G_pick)
        # the floor-cut level at whole ticks
        if n is not None and n >= 1 and rpc is not None:
            d, e, _xt, xs = costs(n)
            xf = f.xf_ticks * d + float(arm.worse_ticks) * d
            L_room = room - e - xs
            if L_room < stop * d - TOL and L_room > EPS:
                k = int(math.floor(L_room / d + TOL))
                room2 = k * d + e + xs
                if k >= 1 and min(stop * d, room2 - e - max(xs, xf)) > EPS:
                    notes.update(room_raw=room, L_whole=k)
                    room = room2
        object.__setattr__(self, "_notes", notes)
        try:
            out, info = super()._law(h, j, risk, lt, room, st, vend)
        finally:
            object.__setattr__(self, "_notes", {})
        info.update(notes)
        return out, info

    def _rescale(self, lt: Any, n0: int, n: int, rpc: float, f: Any) -> None:
        """The trade's record and the draw's statistics at `n` contracts in place of `n0` (#8's minimum target)."""
        old = float(lt.get("realised_risk") or n0 * rpc)
        new = n * rpc
        lt["contracts_asked"] = int(n0)
        lt["contracts"] = int(n)
        lt["realised_risk"] = new
        lt["need_scaled"] = True
        if lt.get("fee") is not None:
            lt["fee"] = self._fee(n, lt, f)
        stats = getattr(_base(object.__getattribute__(self, "_inner")), "stats", None)
        if stats is not None and hasattr(stats, "realised_risk"):
            stats.realised_risk += new - old
        if lt.get("at_cap") and n < n0:                               # fewer than the tier's cap: no longer at it
            lt["at_cap"] = False
            if stats is not None and hasattr(stats, "at_cap"):
                stats.at_cap -= 1

    def __call__(self, n: int, day: int, slot: int, cushion: np.ndarray, **kw: Any) -> np.ndarray:
        out = super().__call__(n, day, slot, cushion, **kw)
        lt = getattr(object.__getattribute__(self, "_inner"), "last_trade", None)
        if isinstance(lt, dict) and lt.get("need_scaled") and lt.get("race_u") is not None:
            lt["race_u"] = float(np.asarray(out)[0]) / float(lt["realised_risk"])   # in R of the risk taken
        return out


def races_out_of_room(races: Sequence[Any]) -> int:
    return int(sum(1 for r in races if bool(getattr(type(r), "TAKES_NEED_KIND", False)) and object.__getattribute__(r, "q304_oor")))


def publish_out_of_room(path: Any, races: Sequence[Any]) -> int:
    """#9's count written onto the path (beside its records, as the router's D-429 count is)."""
    n = races_out_of_room(races)
    try:
        object.__setattr__(path, FUNDED_OUT_OF_ROOM, n)
    except (AttributeError, TypeError) as e:
        raise ConventionRefused(f"REFUSED: the out-of-room count cannot be written onto the path ({e})") from e
    return n


# ------------------------------------------------------------------------------------------------ #11: half-days


#: #11: the calendar's kinds with an abbreviated session, and the mark of a close the bar store confirms
HALF_DAY_KINDS = ("holiday", "early_close")
HALF_DAY_VERIFIED = "(as scheduled)"
#: #11: every position flat this many minutes before the early close (Topstep 13350348's rule, applied to CME's past
#: calendar as a declared assumption, E-424)
EARLY_CLOSE_LEAD = 15
#: #11: the void reasons a verified half-day may carry and still be admitted (`day_calendar._day_void`'s: the early end,
#: the scheduled close, and the missing 15:07 bar they imply); any other reason (a data defect, H2's) keeps it void
HALF_DAY_VOIDS = ("early_end", "early_close")
HALF_DAY_NO_BAR = "no_bar_at_"


def verified_half_days(rows: Sequence[Mapping[str, str]] | None = None, last: str = LAST_READ) -> dict[str, int]:
    """#11 (the lead's ruling, Q-307): {date: its early close, in slots after the 17:00 CT reopen} for each search-year
    date of `config/calendar_early_closes.csv` of kind holiday or early_close with a close and a source recording the
    bar store's last bar "(as scheduled)"; every other date (none of these, any data_defect_candidate) is left out, so
    it stays void. No row after `last` is used."""
    from extended import day_calendar as DC

    if rows is None:
        from extended.calendar_early_closes import read_calendar

        rows = read_calendar()
    out: dict[str, int] = {}
    for r in rows:
        d = str(r.get("date", ""))[:10]
        if not d or d > str(last):
            continue
        if r.get("kind") in HALF_DAY_KINDS and r.get("close_ct") and HALF_DAY_VERIFIED in str(r.get("source", "")):
            out[d] = int(DC.slot_of(str(r["close_ct"])))
    return out


class HalfDayWindows:
    """#11: the design route's `news_windows` (the news rule's `DayWindows`, every call and attribute its own) with the
    verified half-days: `survey_route._context` asks `half_day_context` for a day's context, `survey_route.build` asks
    `half_day_admits` for each slot's window. Installed only on the combined runner's design world
    (`combined_engine.CombinedRunner.world`); the baselines' bundles never read it."""

    IS_HALF_DAYS = True

    def __init__(self, inner: Any, half_days: Mapping[str, int]):
        if getattr(inner, "news_rule", None) is None or not callable(inner):
            raise ConventionRefused("REFUSED (#11): the half-days wrap the news rule's day windows")
        if isinstance(inner, HalfDayWindows):
            raise ConventionRefused("REFUSED (#11): the half-days are wrapped once")
        late = sorted(d for d in half_days if str(d) > LAST_READ)
        if late:
            raise ConventionRefused(f"REFUSED (#11): a half-day after {LAST_READ}: {late[0]}")
        self.inner = inner
        self.half_days = {str(d): int(v) for d, v in half_days.items()}

    def __call__(self, i: int) -> Any:
        return self.inner(i)

    @property
    def news_rule(self) -> Any:
        return self.inner.news_rule

    @property
    def days(self) -> Any:
        return self.inner.days

    def flat_by(self, d: Any) -> int | None:
        """The slot every position is flat by on day `d` (its early close less `EARLY_CLOSE_LEAD`), None if no half-day."""
        close = self.half_days.get(str(d)[:10])
        return None if close is None else int(close) - EARLY_CLOSE_LEAD

    def half_day_admits(self, d: Any, first: int, last: int) -> bool:
        """Whether a slot's window [first, last] of live slots on day `d` is admitted: any window on a day that is not
        a verified half-day; on one, a session that ends before the flat time (its last live slot before it)."""
        flat = self.flat_by(d)
        return flat is None or int(last) < flat

    def half_day_context(self, ctx: Any, trigger: Any, cal: Any, d: date) -> Any:
        """Day `d`'s context on a verified half-day: un-voided where every void reason is the early close's own
        (`HALF_DAY_VOIDS`, `no_bar_at_...`) and the store holds bars to the flat time, with the `early_close` window
        from the flat time to the day's end added (no order goes live there; `triggers.rules_for` ends every walk at
        it, under the hold rule too). Any other day, or another reason, unchanged."""
        from extended import day_calendar as DC
        from extended import triggers as T

        flat = self.flat_by(d)
        if flat is None:
            return ctx
        if flat <= 0 or flat >= T.DAY_SLOTS:
            raise ConventionRefused(f"REFUSED (#11): {d}'s flat time {flat} is not a slot of the trading day")
        ro, r0829 = trigger.calendar_reads() if trigger is not None else (False, False)
        f = DC.day_flags(cal, "NQ", d, reads_overnight=ro, reads_0829=r0829, rules=T.JOURNEY)
        why = [r for r in f.void if r not in HALF_DAY_VOIDS and not str(r).startswith(HALF_DAY_NO_BAR)]
        lb = cal.last_bar.get(d)
        if why or lb is None or int(DC.slot_of(str(lb))) < flat:
            return ctx                                            # stays as the calendar has it
        win = T.Window(int(flat), T.DAY_SLOTS - 1, "early_close",
                       f"Q-304 #11: the early close less {EARLY_CLOSE_LEAD} min (13350348; E-424)")
        return dataclasses.replace(ctx, void=False, windows=tuple(ctx.windows) + (win,))


def half_day_windows(news_windows: Any, conv: Conventions) -> Any:
    """The design world's `news_windows` under #11 (unchanged when the convention is off)."""
    if not conv.half_days:
        return news_windows
    return HalfDayWindows(news_windows, verified_half_days())


# ------------------------------------------------------------------------------------------------ #13: the regime


def _check_days(days: Sequence[str]) -> list[str]:
    out = [str(d)[:10] for d in days]
    late = [d for d in out if d > LAST_READ]
    if late:
        raise ConventionRefused(f"REFUSED (#13): the scale reads no day after {LAST_READ}; got {late[0]} "
                                f"({len(late)} such)")
    return out


def pooled(trail: Mapping[str, np.ndarray], sessions: Sequence[str]) -> np.ndarray:
    """The route's trail measure per day, one column per S1 session the route's slots read."""
    ss = sorted(set(str(s) for s in sessions))
    if not ss:
        raise ConventionRefused("REFUSED (#13): the level pools at least one session")
    missing = [s for s in ss if s not in trail]
    if missing:
        raise ConventionRefused(f"REFUSED (#13): no trail measure for {missing}")
    return np.column_stack([np.asarray(trail[s], float) for s in ss])


def day_levels(trail: Mapping[str, np.ndarray], sessions: Sequence[str], days: Sequence[str],
               window: int = LEVEL_SESSIONS) -> np.ndarray:
    """Each day's level: the median of the pooled trail measure over the `window` trading days ending at it (NaN
    where none is defined). Day d's value reads T(d') for d' <= d only, each from days before d'."""
    _check_days(days)
    X = pooled(trail, sessions)
    if X.shape[0] != len(days):
        raise ConventionRefused("REFUSED (#13): the trail measure is not one row a day")
    out = np.full(len(days), np.nan)
    for i in range(len(days)):
        v = X[max(0, i - int(window) + 1):i + 1].ravel()
        v = v[np.isfinite(v)]
        if v.size:
            out[i] = float(np.median(v))
    return out


def reference_level(trail: Mapping[str, np.ndarray], sessions: Sequence[str], days: Sequence[str]) -> float:
    """The reference: the pooled trail measure's median over the reference quarter's days (`REF_FIRST` to
    `REF_LAST`), a constant of the search years; refused when the history reads past `LAST_READ` or holds no
    reference day."""
    ds = _check_days(days)
    X = pooled(trail, sessions)
    rows = [i for i, d in enumerate(ds) if REF_FIRST <= d <= REF_LAST]
    if not rows:
        raise ConventionRefused(f"REFUSED (#13): the history holds no day of the reference quarter {REF_FIRST} to "
                                f"{REF_LAST}")
    v = X[rows].ravel()
    v = v[np.isfinite(v)]
    if not v.size:
        raise ConventionRefused("REFUSED (#13): the reference quarter has no defined trail measure")
    return float(np.median(v))


def regime_scale(trail: Mapping[str, np.ndarray], sessions: Sequence[str], days: Sequence[str], *,
                 reference: float | None = None, window: int = LEVEL_SESSIONS) -> np.ndarray:
    """s_d = the reference / day d's level (1 where the level is undefined: no trade is routed there, the stop
    itself needing the measure)."""
    ref = reference_level(trail, sessions, days) if reference is None else float(reference)
    if not (math.isfinite(ref) and ref > 0):
        raise ConventionRefused(f"REFUSED (#13): the reference level is positive, got {ref!r}")
    lv = day_levels(trail, sessions, days, window)
    return np.where(np.isfinite(lv) & (lv > 0), ref / np.where(lv > 0, lv, 1.0), 1.0)


def scale_blocks(blocks: Sequence[Any], scale: Sequence[float]) -> list[Any]:
    """Each block's risk a contract times its day's scale (the sizing's, the caps' and the costs' dollars)."""
    if len(blocks) != len(scale):
        raise ConventionRefused("REFUSED (#13): one scale a block day")
    out = []
    for b, s in zip(blocks, scale):
        rpc = getattr(b, "risk_per_contract", None)
        out.append(b if rpc is None else dataclasses.replace(b, risk_per_contract=np.asarray(rpc, float) * float(s)))
    return out


def scale_facts(facts: Mapping[tuple[int, int], Any], scale: Sequence[float]) -> dict[tuple[int, int], Any]:
    """Each trade's tick value times its day's scale (the race's dollars a tick; its walk stays in ticks)."""
    return {k: dataclasses.replace(f, tick_value=float(f.tick_value) * float(scale[int(k[0])]))
            for k, f in facts.items()}


def world_scale(world: Any, *, reference: float | None = None) -> dict[str, float]:
    """#13 on a world (E-429: one scale for the designs and the re-read baselines alike, so both arms read the same
    dollars a day): {date: s_d} over the world's history, the level the pooled median of the route's trail measure
    (`survey_route.trailing`, pooled over every session of `s1_range.SESSIONS`) over the `LEVEL_SESSIONS`
    trading days ending at d, the reference the same over the reference quarter. A synthetic world (the tests' toy,
    no reference quarter) reads its last `SYNTHETIC_REF_SESSIONS` sessions instead; a real one never does."""
    from extended import s1_range as S1R
    from extended import survey_route as SR

    hist = world.hist
    days = [str(d)[:10] for d in hist.days]
    trail = SR.trailing(hist, day_kinds=world.day_kinds, cal=world.cal)
    sessions = tuple(S1R.SESSIONS)
    if reference is None and not any(REF_FIRST <= d <= REF_LAST for d in days):
        if not getattr(world, "synthetic", False):
            raise ConventionRefused(f"REFUSED (#13): a real world's history holds the reference quarter {REF_FIRST} "
                                    f"to {REF_LAST}")
        X = pooled(trail, sessions)[-SYNTHETIC_REF_SESSIONS:].ravel()
        X = X[np.isfinite(X)]
        if not X.size:
            raise ConventionRefused("REFUSED (#13): the synthetic world's last sessions hold no trail measure")
        reference = float(np.median(X))
    s = regime_scale(trail, sessions, days, reference=reference)
    return {d: float(v) for d, v in zip(days, s)}


def scale_for(dates: Sequence[Any], by_date: Mapping[str, float]) -> np.ndarray:
    """The scale of each of `dates` (a job's block days), refused where one is not in the world's history."""
    ds = _check_days(dates)
    missing = [d for d in ds if d not in by_date]
    if missing:
        raise ConventionRefused(f"REFUSED (#13): no scale for {len(missing)} block days (first {missing[0]})")
    return np.asarray([by_date[d] for d in ds], dtype=float)


def _scaled_args(args: Mapping[str, Any], s: np.ndarray) -> dict[str, Any]:
    conv = check(args.get(KEY))
    if conv is None or not conv.regime:
        raise ConventionRefused("REFUSED (#13): the scale goes on a job carrying the conventions with the regime on")
    if args.get(REGIME_KEY) is not None:
        raise ConventionRefused("REFUSED (#13): the job is scaled already")
    if not (s.ndim == 1 and np.all(np.isfinite(s) & (s > 0))):
        raise ConventionRefused("REFUSED (#13): one positive scale a block day")
    return {**dict(args), REGIME_KEY: s}


def scale_prepared(prep: Any, by_date: Mapping[str, float]) -> Any:
    """#13 on a prepared design job (`survey_runner.Prepared`): its blocks' risk a micro and its facts' dollars a tick
    times each day's scale (`world_scale`), the scale on the job's arguments (`REGIME_KEY`: the race reads it for the
    out-of-room threshold and the crumb, A17 for its stop in ticks, `survey_replay.regime_window`)."""
    s = scale_for(prep.dates, by_date)
    if len(s) != len(prep.blocks):
        raise ConventionRefused("REFUSED (#13): one scale a block day")
    args = _scaled_args(prep.args, s)
    return dataclasses.replace(prep, blocks=scale_blocks(prep.blocks, s), facts=scale_facts(prep.facts, s), args=args)


def mechanics_job(job: Any, conv: Conventions, by_date: Mapping[str, float] | None = None) -> Any:
    """E-429 (A): a re-read baseline's job (`survey_reading.BaselineJob`, as `combined_baselines.survey_jobs` builds
    it) under the design's mechanics -- `apply` with `conv.mechanics()` (its registered policy kept: no margin, no room
    cap on every phase, no cost-floor scaling), and under #13 its blocks and facts at the same world scale as the
    designs' (`by_date`). Its name, dates, blocks' days and facts' keys are the job's own (the coin's keys unchanged)."""
    mech = check(conv).mechanics()
    if mech.half_days:
        raise ConventionRefused("REFUSED (#11, E-429): the re-read baselines' tables hold no early-close row: the "
                                "half-days stay off for both arms until the baselines' own half-day rows are built")
    args = apply(job.args, mech)
    blocks, facts = job.blocks, job.facts
    if mech.regime:
        if by_date is None:
            raise ConventionRefused("REFUSED (#13): the regime scale is on: the world's scale is required")
        s = scale_for(job.dates, by_date)
        if len(s) != len(blocks):
            raise ConventionRefused("REFUSED (#13): one scale a block day")
        args = _scaled_args(args, s)
        blocks, facts = scale_blocks(blocks, s), scale_facts(facts, s)
    return dataclasses.replace(job, args=args, blocks=blocks, facts=facts)


def mechanics_of(args: Mapping[str, Any]) -> dict[str, Any]:
    """What a job's arguments carry of the mechanics (E-429 (A)), read from the arguments themselves: the conventions'
    mechanics, M3's spec (#6), the seat switch (#10), the request window (#12), the funded class's crumb room (#9)
    and whether the regime scale is on (#13)."""
    conv = check(args.get(KEY))
    fcls = args["path"].get("funded_account_cls")
    proto = args["draws"]["protocol"]
    return {"conventions": None if conv is None else conv.mechanics_key(),
            "m3": args.get("m3"),
            "seat_frees": dict(getattr(proto, "params", None) or {}).get("seat_frees"),
            "payout_timing": args["path"].get("payout_timing"),
            "crumb_room": getattr(fcls, "Q304_CRUMB_ROOM", None),
            "regime": args.get(REGIME_KEY) is not None}


def expected_mechanics(conv: Conventions, m3: Any) -> dict[str, Any]:
    """`mechanics_of` as a design job of the runner carrying `conv` and `m3` reads (`combined_engine.CombinedRunner.job`:
    `apply`, and the prepared job's scale under #13) -- what every re-read baseline must read too."""
    c = check(conv)
    return {"conventions": c.mechanics_key(), "m3": m3, "seat_frees": c.seat_frees, "payout_timing": c.payout_timing,
            "crumb_room": c.crumb_room if c.crumb else None, "regime": bool(c.regime)}


def baseline_problems(conv: Conventions, m3: Any, args: Mapping[str, Any], dates: Sequence[Any],
                      by_date: Mapping[str, float] | None) -> list[str]:
    """E-429: a re-read baseline's job against the designs' mechanics (`expected_mechanics`), the design's policy
    absent from it, and under #13 its scale the world's on each of its days. Empty: paired."""
    want, got = expected_mechanics(conv, m3), mechanics_of(args)
    out = [f"mechanic {k}: the designs' {want[k]!r}, the baseline's {got[k]!r}" for k in want
           if not (want[k] is got[k] or want[k] == got[k])]
    cb = check(args.get(KEY))
    if cb is not None and (cb.scope != "mechanics" or float(cb.margin) != 0.0 or cb.room_cap_funded):
        out.append("the baseline carries the design's policy (E-429 (B))")
    if getattr(args["path"].get("combine_account_cls"), "Q304_MARGIN", None) is not None:
        out.append("the baseline's evaluation carries the margin (#7, the design's policy)")
    sc = args.get(REGIME_KEY)
    if sc is not None:
        if by_date is None:
            out.append("the baseline is scaled, the designs are not")
        elif not np.allclose(np.asarray(sc, float), scale_for(dates, by_date), rtol=0.0, atol=TOL):
            out.append("the baseline's regime scale is not the world's")
    return out


def pairing_problems(design_args: Mapping[str, Any], baseline_args: Mapping[str, Any], *,
                     design_dates: Sequence[Any] = (), baseline_dates: Sequence[Any] = ()) -> list[str]:
    """E-429: a design's job and a re-read baseline's carry the same mechanics (`mechanics_of`), and under #13 the
    same scale on every day both read; the design's policy (`POLICY`) is never on the baseline's. Empty: paired."""
    a, b = mechanics_of(design_args), mechanics_of(baseline_args)
    out = [f"mechanic {k}: the design's {a[k]!r}, the baseline's {b[k]!r}" for k in a if a[k] != b[k]
           and not (k == "m3" and a[k] is b[k])]
    cb = check(baseline_args.get(KEY))
    if cb is not None and (cb.scope != "mechanics" or float(cb.margin) != 0.0 or cb.room_cap_funded):
        out.append("the baseline carries the design's policy (E-429 (B))")
    if getattr(baseline_args["path"].get("combine_account_cls"), "Q304_MARGIN", None) is not None:
        out.append("the baseline's evaluation carries the margin (#7, the design's policy)")
    sa, sb = design_args.get(REGIME_KEY), baseline_args.get(REGIME_KEY)
    if sa is not None and sb is not None and design_dates and baseline_dates:
        da = {str(d)[:10]: float(v) for d, v in zip(design_dates, sa)}
        db = {str(d)[:10]: float(v) for d, v in zip(baseline_dates, sb)}
        off = [d for d in set(da) & set(db) if abs(da[d] - db[d]) > TOL]
        if off:
            out.append(f"the regime scale differs on {len(off)} days (first {sorted(off)[0]})")
    return out


__all__ = ["TASK", "KEY", "TEXT", "MARGIN", "SEAT_FREES", "PAYOUT_TIMING", "REF_FIRST", "REF_LAST", "LAST_READ",
           "LEVEL_SESSIONS", "FUNDED_OUT_OF_ROOM", "ConventionRefused", "Conventions", "declared", "check",
           "margin_class", "crumb_class", "room_capped_sizing", "apply", "declared_sizing_ok", "whole_target",
           "PlaceableRace", "races_out_of_room", "publish_out_of_room", "pooled", "day_levels", "reference_level",
           "regime_scale", "scale_blocks", "scale_facts", "scale_prepared", "HALF_DAY_KINDS", "HALF_DAY_VERIFIED",
           "EARLY_CLOSE_LEAD", "HALF_DAY_VOIDS", "verified_half_days", "HalfDayWindows", "half_day_windows",
           "REGIME_KEY", "SYNTHETIC_REF_SESSIONS", "SCOPES", "MECHANICS", "POLICY", "BASELINE_CONVENTIONS",
           "world_scale", "scale_for", "mechanics_job", "mechanics_of", "pairing_problems", "expected_mechanics",
           "baseline_problems"]

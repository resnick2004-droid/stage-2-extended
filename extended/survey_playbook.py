"""Q-234 (E-308, E-313 (2), E-315 (4)): F-13's playbook writer -- a survey design's one-page rules for trading it by
hand, **stating the evaluation's execution, both stop and size** (the draft's head list, item 2's playbook writer,
`prereg/DRAFT_F-13_topstep_survey.md` lines 50-68), so the carried playbook is the design tested.

    from extended import survey_playbook as PBW
    pb = PBW.write(job)                         # the runner's `DesignJob` (`survey_runner.design_job`)
    pb.stop("ny_am.0", trail_pts)               # -> (stop ticks, "") or (None, the stand-aside reason)
    pb.contracts("combine", session_balance, room, stop_ticks)   # -> (micros, "") or (0, why)
    text = PBW.render(pb)                       # plain text, for a person to act on by hand

**Hand entry only** (CLAUDE.md; DIRECTIVE Part 1). The page is plain text for a person to read; nothing here places,
sends, schedules or formats an order for a machine, and nothing here reads a file, a bar or a result.

**The stop** (S1, the route's rule, `survey_route.stop_on`): the day's trailing range T(d) -- `trail20_range_pts`
over the 20 prior walked sessions, read per session as `s1_range.LEVER_SESSIONS` maps it (`ny` for both NY AM and NY
PM, each overnight session its own), from bars closed before the alert -- times the component's k, checked against the
caps unrounded (both edges inclusive), then whole ticks half up, at least one. **The three stand-aside reasons are
exactly `survey_route.STAND_ASIDE`**: `no_trail` (T(d) undefined), `below_floor`, `above_cap`. The playbook states the
rule and its parameters (k, the caps in ticks, the tick) and computes it from them, never by calling the route.

**The contracts** (E-313 (2): the sizing the evaluation applies, the firm path's `TierSizedDraw` under the registered
rule, at the account's state when the trade is placed): the dollar risk of the account's mode (S3 in the evaluation,
S4 funded) over the trade's risk a micro (its stop ticks times a micro's dollars a tick), rounded down; capped by the
**allowance read at the session's start** (the evaluation's fixed ceiling; funded, the scaling plan's tier of the
balance at the session's start) times the headroom (D-117); **stood aside** (no trade) when the stop's risk a micro is
below the cost floor or the size carries less than the stand-aside share of the risk (D-212, D-272); and on a kind the
room cap names (D-313), cut to the whole micros the room above the floor buys at the trade. **C-1's end**: a
room-capped account whose room buys no micro ends (`out_of_room`); otherwise a size below one micro is no trade. A
lookup the user follows by the account's state (its kind, its balance at the session's start, its room at the trade,
the stop), **never a fixed size**. No daily-loss-limit state (E-315 (4): the election is not modelled, A14 dropped).

**The refusing check** (`log_problems`): on the runner's taken-trade log, the playbook's stop equals the route's on the
trade's day and component, and its contracts equal the firm path's logged contracts trade by trade; `state_of` classes
each trade's account state (near the floor: the room cut binds; a lower scaling tier: the funded tier's allowance
binds below the top tier's; at the evaluation's ceiling: its fixed allowance binds) so the test holds each class
present and a mutant writer blind to the state fails it.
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
#: the account states the refusing test holds present (E-315 (4): no daily-loss-limit state)
STATES = ("near_floor", "lower_tier", "eval_ceiling")
OUT_OF_ROOM, STOOD_ASIDE, UNSIZED = "out_of_room", "stood_aside", "unsized"


class PlaybookRefused(ValueError):
    """A design, an input or a log the writer cannot stand behind."""


@dataclass(frozen=True)
class StopRule:
    """S1's translation for one component: k times the session's trailing range, the caps in ticks, the tick."""

    k: float
    session: str
    floor_ticks: int
    cap_ticks: int
    tick: float

    def stop(self, trail_pts: float) -> tuple[int | None, str]:
        if not math.isfinite(float(trail_pts)):
            return None, "no_trail"
        x = float(self.k) * float(trail_pts)
        if x < int(self.floor_ticks) * float(self.tick):
            return None, "below_floor"
        if x > int(self.cap_ticks) * float(self.tick):
            return None, "above_cap"
        return max(1, int(math.floor(x / float(self.tick) + 0.5))), ""


@dataclass(frozen=True)
class SizeRule:
    """The evaluation's sizing as the playbook states it (the registered rule's parameters, read from the job)."""

    risk: Mapping[str, float]                      # kind -> dollars at the stop (S3, S4)
    tick_value: float                              # a micro's dollars a tick
    combine_micros: int                            # the evaluation's fixed ceiling, micros
    tiers: tuple[tuple[float, int], ...]           # funded: (balance from, micros), ascending
    headroom: float                                # D-117's share of the allowance
    stand_aside: Mapping[str, tuple[float, float]]  # kind -> (least share of the risk, least risk a micro)
    room_capped: tuple[str, ...]                   # D-313's kinds
    mode: str                                      # the registered tier mode (`current_tier`)

    def allowance(self, kind: str, session_balance: float) -> int:
        if kind == "combine":
            return int(self.combine_micros)
        if kind != "funded":
            raise PlaybookRefused(f"REFUSED: an account is 'combine' or 'funded', got {kind!r}")
        out = self.tiers[0][1]
        for lo, micros in self.tiers:
            if float(session_balance) >= float(lo):
                out = micros
        return int(out)

    def cap(self, kind: str, session_balance: float) -> int:
        return int(math.floor(float(self.headroom) * self.allowance(kind, session_balance)))

    def contracts(self, kind: str, session_balance: float, room: float, stop_ticks: int) -> tuple[int, str]:
        """(micros, "") or (0, why): the lookup (the module docstring), at the account's state."""
        if kind not in KINDS:
            raise PlaybookRefused(f"REFUSED: an account is one of {KINDS}, got {kind!r}")
        r = float(self.risk[kind])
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
            return 0, OUT_OF_ROOM if kind in self.room_capped and float(room) > 0 else UNSIZED
        return n, ""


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


@dataclass(frozen=True)
class Playbook:
    design_id: str
    components: tuple[Component, ...]
    size: SizeRule
    policy: Mapping[str, Any]
    gap_minutes: float = 0.0                       # D-429: minutes flat after an exit before the next entry, firm-wide

    def component(self, name: str) -> Component:
        for c in self.components:
            if c.name == name:
                return c
        raise PlaybookRefused(f"REFUSED: no component {name!r}")

    def stop(self, name: str, trail_pts: float) -> tuple[int | None, str]:
        return self.component(name).stop.stop(trail_pts)

    def contracts(self, kind: str, session_balance: float, room: float, stop_ticks: int) -> tuple[int, str]:
        return self.size.contracts(kind, session_balance, room, stop_ticks)


def size_rule(job: Any) -> SizeRule:
    """The job's sizing as the playbook states it: the protocol's risks, the registered rule's ceiling, tiers,
    headroom, stand-aside and room cap (each read from the job's rule, never typed)."""
    rule = job.args["draws"]["sizing"]
    proto = job.args["draws"]["protocol"]
    if rule.stand_aside is None or rule.room_cap is None:
        raise PlaybookRefused("REFUSED: the job's sizing sets no stand-aside or no room cap (E-315 (3))")
    if rule.mode != "current_tier":
        raise PlaybookRefused(f"REFUSED: the playbook states the current-tier sizing, the job's is {rule.mode!r}")
    lad = rule.ladder
    from extended import survey_runner as RN

    return SizeRule(risk={"combine": float(proto.combine_risk), "funded": float(proto.funded_risk)},
                    tick_value=RN.micro_tick_value(), combine_micros=int(rule.combine_limit_micros),
                    tiers=tuple((float(t), int(m) * int(lad.micros_per_mini)) for t, m in zip(lad.thresholds,
                                                                                                lad.minis)),
                    headroom=float(rule.headroom_frac),
                    stand_aside={k: (float(s), float(f)) for k, s, f in rule.stand_aside},
                    room_capped=tuple(rule.room_cap), mode=str(rule.mode))


def write(job: Any) -> Playbook:
    """The design's playbook from the runner's job: each component's trigger, side, window, entry, w and stop rule
    (the route's), the size lookup (the evaluation's), and the account policy (the job's provenance)."""
    from extended import lever_space as LS
    from extended import walker as W

    caps = LS.stop_caps()
    comps = []
    for sl in job.route.slots:
        comps.append(Component(sl.name, sl.session, sl.source, sl.side_rule, (int(sl.first), int(sl.last)),
                               sl.latency, sl.entry, float(sl.w),
                               StopRule(float(sl.k), S1R.LEVER_SESSIONS[sl.session], int(caps["floor_ticks"]),
                                        int(caps["cap_ticks"]), float(W.TICK)), dict(sl.params)))
    gap = job.args["draws"].get("one_at_a_time")
    if gap is None:
        raise PlaybookRefused("REFUSED: the job's draws hold no one-position-at-a-time rule (D-429)")
    return Playbook(job.route.design_id, tuple(comps), size_rule(job), dict(job.provenance), float(gap))


def render(pb: Playbook) -> str:
    """The page, plain text: every value from the playbook's fields."""
    s = pb.size
    out = [f"Playbook {pb.design_id} -- traded by hand; no order is placed for you.", "", "Components:"]
    for c in pb.components:
        lat = "latency-free" if c.latency is None else f"{c.latency} minutes from alert to order"
        out.append(f"- {c.name}: {c.source} in {c.session}, window {c.window[0]}..{c.window[1]} minutes after the "
                   f"session's start, side {c.side_rule}, {c.entry} entry, {lat}; target {c.w:g} x the stop.")
        out.append(f"  Stop: {c.stop.k:g} x the {c.stop.session} trailing range (20 prior walked sessions), in whole "
                   f"ticks half up; stand aside when the range is undefined, below {c.stop.floor_ticks} ticks or "
                   f"above {c.stop.cap_ticks} ticks.")
    out += ["", "Contracts (micros), by the account's state:"]
    for kind in KINDS:
        sa = s.stand_aside.get(kind)
        room = " then at most the whole micros the room above the floor buys (none: the account ends)" \
            if kind in s.room_capped else ""
        cap = (f"{s.combine_micros} micros" if kind == "combine" else
               "the scaling tier of the balance at the session's start: " +
               ", ".join(f"from {lo:g}: {m} micros" for lo, m in s.tiers))
        out.append(f"- {kind}: {s.risk[kind]:g} dollars / (stop ticks x {s.tick_value:g}), rounded down, at most "
                   f"{s.headroom:g} x {cap}{room}; stand aside when a micro risks under {sa[1]:g} dollars"
                   f"{'' if not sa or sa[0] == 0 else f' or the size carries under {sa[0]:g} of the risk'}.")
    out += ["", "Execution:", f"- One position at a time across the firm, each trade on one account; {pb.gap_minutes:g} "
            "minutes flat after an exit before the next entry. Never two positions, never opposite sides."]
    srcs = {(c.source, c.session) for c in pb.components}
    if any(src == "rl3" for src, _ in srcs) and any(ses == "ny_pm" for _, ses in srcs):
        out.append("- Skip NY PM alerts while an RL3 ticket or its position is live.")
    out += ["- No daily loss limit is elected (not modelled)."]
    out += ["", "Account policy:"] + [f"- {k}: {v}" for k, v in sorted(pb.policy.items())]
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
    """The account state that binds the trade's size: `near_floor` (the room cut), `lower_tier` (a funded tier below
    the top binds), `eval_ceiling` (the evaluation's ceiling binds), or None (the risk alone)."""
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


def log_problems(pb: Playbook, taken: Sequence[Mapping[str, Any]], table: Any, dates: Sequence[str], start: int,
                 trail: Mapping[str, np.ndarray], *, writer: Any = None) -> dict[str, Any]:
    """The refusing check (the module docstring): {"problems", "checked", "states"}. `writer(kind, session_balance,
    room, stop_ticks)` overrides the playbook's lookup (a mutant writer)."""
    look = writer if writer is not None else pb.contracts
    rows = table_rows(table, dates)
    aux = table.aux
    problems: list[str] = []
    states: dict[str, int] = {k: 0 for k in STATES}
    n = 0
    for r in taken:
        key = (int(start) + int(r["historical_day"]), int(r["trade_index"]))
        if key not in rows:
            problems.append(f"the log's trade {key} is not one of the route's")
            continue
        p = rows[key]
        comp = str(aux["component"].iloc[p])
        c = pb.component(comp)
        s, why = c.stop.stop(float(trail[c.stop.session][key[0]]))
        route_stop = int(aux["stop_ticks"].iloc[p])
        if s != route_stop:
            problems.append(f"trade {key} ({comp}): the playbook's stop {s} ({why}) is not the route's {route_stop}")
            continue
        if abs(float(r["room"]) - (float(r["balance_before"]) - float(r["floor"]))) > 1e-6:
            problems.append(f"trade {key}: the logged room is not the balance less the floor")
        got, why = look(str(r["kind"]), float(r["session_balance"]), float(r["room"]), int(s))
        if int(got) != int(r["contracts"]):
            problems.append(f"trade {key} ({r['kind']}): the playbook's {got} micros ({why}) are not the firm path's "
                            f"{r['contracts']}")
        st = state_of(pb, r, int(s))
        if st is not None:
            states[st] += 1
        n += 1
    return {"problems": problems, "checked": n, "states": states}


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


__all__ = ["TASK", "KINDS", "STATES", "OUT_OF_ROOM", "STOOD_ASIDE", "UNSIZED", "PlaybookRefused", "StopRule",
           "SizeRule", "Component", "Playbook", "size_rule", "write", "render", "table_rows", "state_of",
           "log_problems", "stop_problems"]

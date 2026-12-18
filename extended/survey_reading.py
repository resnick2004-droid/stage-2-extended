"""Q-234 (E-324 (3), E-325 (2), E-326 (3)): F-13's reading call -- what `survey_runner.DesignRunner` hands the survey
for one design on one protocol (`survey.RunOutput`), and the three capabilities Q-223's exact-bound screen reads
(`survey_screen`): the table keys before the campaign, the design's own run with its real path deferred, and the
baseline arms once a protocol. F-13's draft head item 3 and section 6 (`prereg/DRAFT_F-13_topstep_survey.md`).

    from extended import survey_reading as RD
    world = RD.load_world()                       # heavy: the search years' bars, the four registered baselines
    rn = SP.make_runner(**params); rn.world = world   # or the runner loads it on first use (`DesignRunner.world`)
    rep = rn.table_keys(schedule, protocol)       # survey_screen.TableReport: the route's table, no campaign
    out = rn.design_run(schedule, protocol)       # RunOutput: the design's arm, its real path Deferred
    starts, arms = rn.baseline_arms(protocol)     # the four baselines on the protocol's starts and seeds
    out = rn(schedule, protocol)                  # every arm at once, eagerly (the screen's reference arm)

**The protocol read, never a constant** (E-326 (3)): the seeds are `protocol.seeds`, one column a seed index; the
starts are the world's sessions inside the protocol's one block, every `protocol.start_stride`-th from
`protocol.start_offset` (`starts_of`), so a screen's coarse size (its seeds and stride, the survey-spec block's
`screen` key, `survey.SCREEN_KEYS`) and the deciding size are read by one code path. Each start is read at its own
horizon, min(252, its sessions left to the block's end) -- H4-B's (`scripts/h4_rebaseline.py` `_h4b_start_chunk`),
W42-R1's sessions-left rule, which W42-R2 carries -- so nothing reads past the block (the protocol's horizon is 0;
any other refuses).

**One unit, one convention, the design and every baseline alike** (CHARTER 3.8; F-13 section 1): each start's lanes
are the race on the coin field (`survey_seeds`' `survey_topstep_coins`, part SV-C; the tests' role and part SV-T on a
synthetic world only), and each lane's measures are H4's own per-unit function, `h4_audit.extract_unit_measures`
(every key of `wave42_r2.REQUIRED`, with H4's never-blank rule on each key's complete starts), at each arm's latency
(`BASELINE_LATENCY`, H4's; a design's the largest of its components' L). **The design** runs through
`survey_runner.run_unit` only (the route's race, accounted, every lane's log checked; the causal threshold its own,
`causal_min_rpc`). **The baselines** run through the firm path's baseline mode as H4 ran them (F-13 section 1:
`three_way_baseline`'s race on each registered job's blocks, arguments and facts), with one difference, ruled: the
out-of-room end is causal (E-323 m2-3, E-325 (2)) -- through `survey_replay.simulate`, every lever off (the vendored
path bit for bit, `levers_path`'s (0)), at `survey_runner.arm_min_rpc(name)`, the least stop the arm's own declared
rule can issue; never at `survey_replay.VENDORED_D318`, which only B-I3's identity names. **B-I3's door** (Q-297b
item 16; `identity_arm`): `baseline_arm(..., min_rpc=survey_replay.VENDORED_D318)` -- that value and no other besides
the default -- reads a registered baseline's arm as H4-B read it, only under H4-B's coin role (`IDENTITY_COIN_ROLE`,
`h4b_coins` in part H4-B, issued by the identity's world) on a real world or the tests' role on a synthetic one, and
only on a registered job carrying none of the election, the news rule, M3 or A17's state rule; H4-B's coin role at the
causal threshold refuses too, so that role reads nothing but B-I3.

**The gate's keys on the design's arm** (`survey_parts.GATE_KEYS`): the table keys (`survey_screen.TABLE_KEYS`) from
the runner's own table, `survey_screen.route_table_keys` on the protocol's years and the design's stop band (`table_band`), broadcast
over the units (the screen's S-I2 compares them unit by unit with the screen's own table, built apart); and
the path keys, per unit (Q-246; the red team's B-1): `realised_risk`, the share of the unit's booked trades whose
realised risk lies within `survey_parts.REALISED_TOL` of its allowance-capped intention (the firm path's per-trade
ledger, `realised_risk` and `intended_capped_risk`; `realised_counts`), 1.0 for a unit that books no trade, and
`realised_booked`, its booked trades -- from which the gate pools the reading's share and clusters its standard
error at the start (`survey_parts.realised_start_counts`, `realised_pooled`).

**The real path** (`survey.AS_TRADED`, `survey.REFLECTED`; CHARTER 3.8's exception, the no-harm floor only): the same
units through the route's accounting at the outcomes `REAL_OUTCOMES` -- `rebooked` (each trade's historical gross at
its own w on its trigger's side, the race arm's costs) and `as_walked` (the reflected path, the coin side) -- the
design's own causal threshold, the deciding `off` arm. `design_run` returns it `survey_screen.Deferred`.

**The user's book** (`survey.book_check`): every booked trade of a (start, seed) path as a `components.Position` --
its account, its block day, from its fill bar's end to its exit bar's end at the R it was read at, its side the
table's (the design's trigger side) -- so an overlap across the user's accounts refuses there.

**The major-news floor** (F-13 section 4's conduct row; wired at Q-246's follow-up; `survey.news_check`): every booked
trade of every (start, seed) path of the design's arm as a row of `survey_parts.NEWS_LOG_KEYS` (`news_log`) -- the
engine's ledger row (contracts above zero) joined to the race's interval of the same trade (block day = the start +
its historical day, its trade index; a booked trade without its interval refuses), open from its fill bar's **open** (the
bar before its end, floored: a market fill's own instant, a resting fill's earliest; the red team's m-3) to its exit
bar's end at its R (ceiled), each a minute of the trading day's clock (`walker`: minutes after
17:00 CT of the evening before; `bar_ts`), its contracts, and **its account state's full maximum position** -- the
engine's cap divided by the sizing's headroom (`max_size_micros`): the allowance itself at the registered headroom
1.0, and below it never above the allowance (cap = floor(headroom x allowance)), so the floor never under-counts --
counted against the world's major-news calendar (`World.news`, `survey_parts.load_news`) into the run's `news` report
(`survey_parts.news_report`). A real world carries its calendar or refuses; a synthetic world without one reports no
count (`news` None), which the survey refuses for the Topstep runner. **The stress arms** (`survey_runner.ARMS`
`worse_1`, `missed_0.1`; the red team's m-4) change the balances and so the contracts: `stress_news` counts the floor
on each, through the same `run_unit` and the same log, wherever they are read (the finalists' stress reading, F-13
section 10 (c); `DesignRunner.stress_news`). **The real path is not counted**: it re-books the design's signals at
their historical outcomes for the no-harm floor alone (CHARTER 3.8's exception), never the user's evaluated journey,
and its trades are the same signals the race arm's paths hold.

**The world** (`World`): the bars as a `triggers.History`, the void calendar, the day kinds, the declared news windows,
the fee by stop, a micro's dollars a tick, the market entry's ticks, the stop band, the base job, the four baselines'
jobs, the coin role and the data the run reads (by raw sha256). `load_world` builds the real one inside
`extended.search_cut` (heavy; built here, run by the lead's clean run under the lock); a synthetic world is the tests'.

Nothing here writes a file or reads a held-out day.
"""
from __future__ import annotations

import collections
import hashlib
import math
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import survey_runner as RN
from extended import survey_screen as SCR
from extended import survey_seeds as SVS

TASK = "Q-234"
#: F-13's search block (section 2): the one block a protocol of the survey reads
SEARCH_BLOCK = ("2020-01-02", "2023-12-29")
#: the real path's readings and the race outcome each reads (`three_way_baseline.OUTCOMES`): the trigger's own sides,
#: re-booked as walked, and the reflected path
REAL_OUTCOMES = {"as_traded": "rebooked", "reflected": "as_walked"}
#: each baseline's registered latency (F-13 section 1: P-14 at five minutes, P-15 and P-16 latency-free, the coin at
#: L = 5), H4's (`scripts/h4_rebaseline.py` `BASELINE_LATENCY`; a test holds the two equal)
BASELINE_LATENCY = {"naive_coin": 5.0, "p14": 5.0, "p15": 0.0, "p16": 0.0}
#: Q-297b item 14 (E-411 (4)): the combined survey's matched baselines, each its registered baseline with the DLL
#: election (`combined_baselines.elect`), read at its registered baseline's latency and causal threshold; the only
#: baseline jobs the baseline mode admits with the election
MATCHED_BASELINES = {"p14e": "p14", "p16e": "p16"}
#: a table row's side (`design_trades`' `side` column, the design's own trigger side) as a position's
SIDES = {"long": 1, "short": -1}
#: the firm whose positions the book holds
FIRM = "topstep_50k"
#: the tests' coin role (a synthetic world only) and its part
TESTS_ROLE = "survey_topstep_tests"
#: a year of sessions, every start's longest horizon (H4-B's `min(JM.YEAR, sessions left)`)
YEAR = 252
#: Q-297b item 16 (F-13's B-I3, E-325 (2)): the one coin role read at the vendored out-of-room threshold -- H4-B's own
#: (`scripts/h4_rebaseline.py` `run_h4_b`: role `h4b_coins`, part H4-B) -- and only there (`identity_arm`)
IDENTITY_COIN_ROLE = "h4b_coins"
#: the job keys B-I3 runs without (the draft's section 1: "the registered keys, M3 and the election off"; A17's state
#: rule, which no registered job carries, refused alike; Q-306c: the stop-width dial's key, `combined_base.DIAL_KEY`;
#: Q-306d: a solved state table's race mode, `three_way_baseline.TABLE_KEY`)
IDENTITY_OFF_KEYS = ("dll_election", "news_rule", "m3", "state_sizing", "q304_conventions", "regime_scale",
                     "stop_dial", "state_table_race")
#: Q-297b item 7: M3's stand-asides on a path and in a major-news report (`combined_news.M3_COUNT`, held equal)
M3_COUNT = "m3_stood_aside"
#: the prepared designs kept between `table_keys`, `design_run` and the real path's thunk (most recent first)
KEEP = 4


class ReadingRefused(RN.RunnerRefused):
    """A world, a protocol or a reading the reading call cannot stand behind: a defect, never a refused cell."""


# ------------------------------------------------------------------------------------------------ the world


@dataclass(frozen=True)
class BaselineJob:
    """One registered baseline's job on the search years (H4's `BaselineBundle`'s parts): its session dates, vendored
    day blocks, firm-path arguments and per-trade facts."""

    name: str
    dates: tuple[str, ...]
    blocks: Sequence[Any] = field(repr=False)
    args: Mapping[str, Any] = field(repr=False)
    facts: Mapping[tuple[int, int], Any] = field(repr=False)


@dataclass(frozen=True)
class World:
    """Everything a reading reads besides the design (the module docstring)."""

    hist: Any = field(repr=False)
    cal: Any = field(repr=False)
    day_kinds: Mapping[str, str] = field(repr=False)
    news_windows: Callable[[int], Sequence[Any]] = field(repr=False)
    fee_for_stop: Callable[[int], float] = field(repr=False)
    tick_value: float
    market_entry_ticks: float
    band: tuple[float, float]
    base: Any = field(repr=False)
    baselines: Mapping[str, BaselineJob] = field(repr=False)
    data: Mapping[str, str]
    coin_role: str = SVS.COIN_ROLE
    synthetic: bool = False
    #: Q-246 (the lead's follow-up): the major-news calendar the floor reads (`survey_parts.NewsCalendar`); a real
    #: world carries one (`load_world`), a synthetic world may not
    news: Any = field(default=None, repr=False)
    #: Q-297b part 2: a family's coin source, (role, synthetic) -> (seed, part), issuing and checking its own block's
    #: seed (`combined_seeds`' `world_coin`); None: F-13's roles (`survey_seeds`)
    coin_source: Callable[[str, bool], Any] | None = field(default=None, repr=False)

    @property
    def dates(self) -> tuple[str, ...]:
        return tuple(str(d) for d in self.hist.days)

    def coin(self) -> tuple[Any, int]:
        """(the coin field's seed, its part): the survey's coin role and part SV-C, or on a synthetic world the
        tests' role and part SV-T -- issued by `survey_seeds` and checked by its `check_use` to draw coin keys in that
        part (the red team's m-4: the race builds the keys through `three_way_keys`, which guards H3's and H4's blocks
        only, so the survey block's role and part are checked here, before any draw)."""
        if self.coin_source is not None:              # Q-297b part 2: a family's own block, issued and checked there
            got = self.coin_source(self.coin_role, self.synthetic)
            if got is None:
                raise ReadingRefused(f"REFUSED: the world's coin source issues no field for {self.coin_role!r}")
            return got
        if self.coin_role == SVS.COIN_ROLE and not self.synthetic:
            seed, part = SVS.issue(SVS.COIN_ROLE), SVS.PARTS["SV-C"]
        elif self.coin_role == SVS.PILOT_ROLE and not self.synthetic:     # Q-247: the runtime pilot's own draws
            seed, part = SVS.pilot_coin()
        elif self.coin_role == TESTS_ROLE and self.synthetic:
            seed, part = SVS.issue(TESTS_ROLE), SVS.PARTS["SV-T"]
        else:
            raise ReadingRefused(f"REFUSED: a {'synthetic' if self.synthetic else 'real'} world reads the coin role "
                                 f"{TESTS_ROLE if self.synthetic else SVS.COIN_ROLE!r}, got {self.coin_role!r}")
        SVS.check_use(seed, "coin", part)
        return seed, part


def check_world(world: World, coin_role: str) -> None:
    """The world a runner reads: its coin role the runner's declared one (a synthetic world the tests' role), every
    survey baseline present on the world's own sessions, its band an interval, its sessions inside the search years."""
    from extended import survey as SV

    if not isinstance(world, World):
        raise ReadingRefused(f"REFUSED: the runner reads a survey_reading.World, got {type(world).__name__}")
    if not world.synthetic and world.coin_role != coin_role:
        raise ReadingRefused(f"REFUSED: the world's coin role {world.coin_role!r} is not the runner's {coin_role!r}")
    world.coin()
    if set(world.baselines) != set(SV.BASELINES):
        raise ReadingRefused(f"REFUSED: the world carries the baselines {sorted(world.baselines)}, not "
                             f"{sorted(SV.BASELINES)}")
    for name, job in world.baselines.items():
        if job.name != name or tuple(job.dates) != world.dates:
            raise ReadingRefused(f"REFUSED: baseline {name}'s job is not on the world's sessions (paired starts)")
    lo, hi = world.band
    if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
        raise ReadingRefused(f"REFUSED: the stop band {world.band} is not an interval")
    tv = RN.micro_tick_value()                         # the red team's m-9: every threshold scales with it
    if float(world.tick_value) != tv:
        raise ReadingRefused(f"REFUSED: the world's tick value {world.tick_value!r} is not a micro's dollars a tick "
                             f"{tv!r} (survey_runner.micro_tick_value), on which every causal threshold is declared")
    d = world.dates
    if not d or d[0] < SEARCH_BLOCK[0] or d[-1] > SEARCH_BLOCK[1] or list(d) != sorted(set(d)):
        raise ReadingRefused("REFUSED: the world's sessions are increasing dates inside the search years")
    check_news(world)


def check_news(world: World) -> None:
    """The world's major-news calendar (Q-246's follow-up): a real world carries one, on the calendars the floor
    reads at BEA's declared state (`survey_parts.news_sources`); a synthetic world may carry none."""
    from extended import survey_parts as SP

    if world.news is None:
        if not world.synthetic:
            raise ReadingRefused("REFUSED: the real world carries no major-news calendar (survey_parts.load_news): the "
                                 "conduct floor is never skipped")
        return
    if not isinstance(world.news, SP.NewsCalendar):
        raise ReadingRefused(f"REFUSED: the world's news calendar is a survey_parts.NewsCalendar, got "
                             f"{type(world.news).__name__}")
    if not world.synthetic and tuple(sorted(world.news.coverage)) != tuple(sorted(SP.news_sources())):
        raise ReadingRefused(f"REFUSED: the world's news calendars {sorted(world.news.coverage)} are not the declared "
                             f"{sorted(SP.news_sources())} (BEA_DECLARED {SP.BEA_DECLARED})")


# ------------------------------------------------------------------------------------------------ the starts


@dataclass(frozen=True)
class Start:
    index: int                 # the session's index in the world's dates (the blocks' day)
    date: str
    left: int                  # sessions left to the block's end, the start counted (W42-R1's definition)

    @property
    def horizon(self) -> int:
        return min(YEAR, int(self.left))


def starts_of(dates: Sequence[str], protocol: Any) -> list[Start]:
    """The protocol's starts on the world's sessions: inside its one block, every `start_stride`-th from
    `start_offset` (the module docstring). A protocol with another horizon than 0 or more than one block refuses."""
    blocks = tuple(tuple(b) for b in protocol.blocks)
    if len(blocks) != 1:
        raise ReadingRefused(f"REFUSED: F-13's protocol reads one block, got {blocks}")
    if int(protocol.horizon) != 0:
        raise ReadingRefused(f"REFUSED: F-13's protocol reads 0 sessions past its block, got {protocol.horizon}")
    b0, b1 = (str(x) for x in blocks[0])
    if b0 < SEARCH_BLOCK[0] or b1 > SEARCH_BLOCK[1]:
        raise ReadingRefused(f"REFUSED: the block {blocks[0]} leaves the search years")
    idx = [i for i, d in enumerate(dates) if b0 <= str(d) <= b1]
    if not idx:
        raise ReadingRefused(f"REFUSED: no session of the world lies in the block {blocks[0]}")
    stride, offset = (int(x) for x in getattr(protocol, "starts", (1, 0)))
    last = idx[-1]
    return [Start(i, str(dates[i]), last - i + 1) for i in idx[offset::stride]]


def calendar_set(dates: Sequence[str]) -> frozenset:
    return frozenset(date.fromisoformat(str(x)) for x in dates)


# ------------------------------------------------------------------------------------------------ per unit


def required_keys() -> tuple[str, ...]:
    """Every per-unit key W42-R2 reads (`wave42_r2.REQUIRED`)."""
    from extended import wave42_r2 as W2

    return tuple(W2.REQUIRED)


#: the realised-risk gate's intention (Q-298's checkpoint, the lead's ruling): "capped" -- F-13's, the allowance-capped
#: intention as booked (`intended_capped_risk`), every caller's default -- or "whole" -- the combined survey's
#: (`combined_engine.CombinedRunner.realised_intention`): that intention floored to whole contracts at the trade's risk
#: per contract, at least one (`whole_intention`), so whole-contract granularity alone never fails the tolerance
INTENTIONS = ("capped", "whole")
#: `whole_intention`'s slack on the quotient: a capped intention that is a whole number of contracts reads as that
#: number though the division lands a few ulp under it (the tier's cap is `cap_micros` x the risk per contract)
WHOLE_EPS = 1e-9


def whole_intention(capped: float, risk_per_contract: Any) -> float:
    """The whole-contract-realisable intention: floor(capped / risk per contract) x the risk per contract, at least one
    contract (a booked trade holds one at least; a 0-contract trade is a stand-aside or out of room, never booked)."""
    rpc = None if risk_per_contract is None else float(risk_per_contract)
    if rpc is None or not (math.isfinite(rpc) and rpc > 0):
        raise ReadingRefused(f"REFUSED: a booked trade reports no risk per contract ({risk_per_contract!r}): the "
                             "whole-contract intention cannot be read")
    return max(1, math.floor(float(capped) / rpc + WHOLE_EPS)) * rpc


def need_scaled(r: Mapping[str, Any]) -> bool:
    """E-434: whether a booked trade is Q-304 #8's declared need cut by count -- the race scaled its contracts down from
    the ask (`contracts_asked`) to reach the need at the least target (`combined_conventions.PlaceableRace._rescale`:
    `need_scaled`). A flag on a trade that was not scaled (no ask, or no fewer contracts than asked) refuses."""
    flag = r.get("need_scaled")
    if flag is None or flag is False or (isinstance(flag, float) and math.isnan(flag)) \
            or str(flag).strip().lower() in ("", "false", "0", "0.0", "nan", "none"):
        return False
    asked, n = r.get("contracts_asked"), r.get("contracts")
    try:
        ok = asked is not None and n is not None and 1 <= int(n) < int(asked)
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise ReadingRefused(f"REFUSED (E-434): a trade flagged need-scaled holds {n!r} contracts of the {asked!r} "
                             "asked -- not scaled down")
    return True


def realised_need_scaled(trades: Sequence[Mapping[str, Any]]) -> int:
    """E-434: one lane's booked trades set apart from the realised-risk gate as #8's need cuts by count (`need_scaled`),
    counted beside it."""
    return sum(1 for r in trades if r.get("contracts") and need_scaled(r))


def realised_counts(trades: Sequence[Mapping[str, Any]], intention: str = "capped") -> tuple[int, int]:
    """(within, booked) of one lane's ledger: its booked trades (contracts above zero) and how many have a realised
    risk within `survey_parts.REALISED_TOL` of the intention -- the allowance-capped one (`intention` "capped",
    F-13's) or that one floored to whole contracts ("whole", the combined survey's; `whole_intention`). A booked trade
    without its figures refuses. E-434: a trade Q-304 #8 scaled down to meet the need at the least target
    (`need_scaled`) is a declared need cut, not off-intention: set apart from both counts (`realised_need_scaled`
    counts it beside); a need-scaled flag on a trade not scaled refuses. The gate's line is unchanged."""
    from extended import survey_parts as SP

    if intention not in INTENTIONS:
        raise ReadingRefused(f"REFUSED: the realised-risk intention is one of {INTENTIONS}, got {intention!r}")
    n = ok = 0
    for r in trades:
        if not r.get("contracts"):
            continue
        if need_scaled(r):
            continue
        real, want = r.get("realised_risk"), r.get("intended_capped_risk")
        if real is None or want is None or not (math.isfinite(float(real)) and math.isfinite(float(want))) \
                or float(want) <= 0:
            raise ReadingRefused(f"REFUSED: a booked trade reports no realised risk or capped intention: {dict(r)}")
        if intention == "whole":
            want = whole_intention(float(want), r.get("risk_per_contract"))
        n += 1
        ok += int(abs(float(real) / float(want) - 1.0) <= SP.REALISED_TOL + 1e-12)
    return ok, n


def realised_share(trades: Sequence[Mapping[str, Any]]) -> float:
    """`realised_risk` of one unit (the module docstring, `realised_counts`): within / booked, 1.0 with none."""
    ok, n = realised_counts(trades)
    return 1.0 if n == 0 else ok / n


def exit_minute(block: Any, j: int, R: Any) -> float:
    """A taken trade's exit bar's end at the R it was read at (the block's `exit_by_rr`), else the block's exit."""
    by = getattr(block, "exit_by_rr", None)
    if R is not None and by is not None and float(R) in by and math.isfinite(float(by[float(R)][j])):
        return float(by[float(R)][j])
    return float(block.exit_t[j])


def booked(log: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """A lane's race log rows that booked a trade (`missed` and `day_end` apart)."""
    return [r for r in log if r.get("law") not in ("missed", "day_end")]


def intervals(log: Sequence[Mapping[str, Any]], facts: Mapping[tuple[int, int], Any], blocks: Sequence[Any]
              ) -> list[dict[str, Any]]:
    """H4's overlap rows of a lane (`h4_audit.count_strict_overlaps`' keys): each booked trade's day, fill bar's end
    and exit bar's end at its R."""
    out = []
    for r in booked(log):
        i, j = int(r["i"]), int(r["j"])
        out.append({"day_idx": i, "fill_bar": float(facts[(i, j)].entry),
                    "exit_bar_at_R": exit_minute(blocks[i], j, r.get("R")), "law": r.get("law"), "i": i, "j": j,
                    "acct": r.get("acct"), "R": r.get("R")})
    return out


def positions_of(rows: Sequence[Mapping[str, Any]], sides: Mapping[tuple[int, int], int], dates: Sequence[str]
                 ) -> list[Any]:
    """The user's positions of one path (the module docstring)."""
    from extended import components as C

    out = []
    for r in rows:
        k = (int(r["i"]), int(r["j"]))
        if k not in sides:
            raise ReadingRefused(f"REFUSED: a booked trade {k} is not a row of the design's table")
        out.append(C.Position(FIRM, str(r["acct"]), int(r["i"]), int(r["fill_bar"]), int(math.ceil(r["exit_bar_at_R"])),
                              int(sides[k]), ref=f"{dates[k[0]]}#{k[1]}"))
    return out


#: the trading day's clock (`walker`): a bar index is its end minute after 17:00 CT of the evening the day starts
CLOCK_ZONE = "America/Chicago"
CLOCK_OPEN = (17, 0)


def bar_ts(day: str, minute: int) -> int:
    """UTC epoch seconds of the minute `minute` of the trading day `day`'s clock (`walker.slot`: minutes after 17:00 CT
    of the evening before the trading date), by the absolute clock (no clock change falls inside a session)."""
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    d = date.fromisoformat(str(day)) - timedelta(days=1)
    t0 = datetime(d.year, d.month, d.day, *CLOCK_OPEN, tzinfo=ZoneInfo(CLOCK_ZONE))
    return int(t0.timestamp()) + 60 * int(minute)


def max_size_micros(row: Mapping[str, Any], sizing: Any) -> int:
    """A booked trade's account state's full maximum position in micros (the module docstring): its ledger's headroom
    cap over the sizing's headroom, ceil(cap / headroom) -- the allowance at headroom 1.0, never above it below 1.0.
    A trade without a cap refuses (a fixed-risk sizing states no maximum)."""
    cap, h = row.get("cap_micros"), float(getattr(sizing, "headroom_frac", float("nan")))
    if cap is None or not (0.0 < h <= 1.0):
        raise ReadingRefused(f"REFUSED: a booked trade states no headroom cap or the sizing no headroom ({cap!r}, {h!r}):"
                             " the major-news floor needs the account state's full maximum")
    return int(math.ceil(int(cap) / h - 1e-9))


#: E-448: the race-log laws that book nothing (`three_way_baseline.TABLE_ROOM_UNSIZED`, Q-306d m-5's note; stated here,
#: not imported -- the module reaches the race only through its doors -- and held equal by the reading tests)
STAND_ASIDE_LAWS = ("room_sized_unsized",)


def news_log(lane: Mapping[str, Any], st: Start, dates: Sequence[str], sizing: Any) -> list[dict[str, Any]]:
    """One path's taken-trade log for the major-news floor (the module docstring): `survey_parts.NEWS_LOG_KEYS` and the
    trade's reference, from the lane's ledger (`_trades`) joined to its intervals (`_rows`), both ways -- a booked
    ledger row without its interval, or an interval the ledger does not record (a path read without its ledger would
    otherwise count nothing), refuses. E-448: a race-log row of law `TABLE_ROOM_UNSIZED` (Q-306d m-5: a room-sized
    leaf's trade no micro fits, booked nothing) is a stand-aside, left out of the join; any other loose row refuses,
    its law named."""
    at = {(int(r["i"]), int(r["j"])): r for r in lane["_rows"] if r.get("law") not in STAND_ASIDE_LAWS}
    keys = []
    for t in lane["_trades"]:
        if t.get("historical_day") is None or t.get("trade_index") is None:
            if t.get("contracts"):
                raise ReadingRefused(f"REFUSED: a booked trade's ledger row states no day or index: {dict(t)}")
            continue
        keys.append((int(st.index) + int(t["historical_day"]), int(t["trade_index"])))
    loose = sorted(set(at) - set(keys))
    if loose:
        laws = sorted({str(at[k].get("law")) for k in loose})
        raise ReadingRefused(f"REFUSED: the race's log books {len(loose)} trade(s) at start {st.date} the ledger does not "
                             f"record, first {loose[0]} (law {at[loose[0]].get('law')!r}; laws {laws}): the major-news "
                             "floor cannot size them")
    out = []
    for t in lane["_trades"]:
        if not t.get("contracts"):
            continue
        k = (int(st.index) + int(t["historical_day"]), int(t["trade_index"]))
        r = at.get(k)
        if r is None:
            raise ReadingRefused(f"REFUSED: the booked trade {k} at start {st.date} has no interval in the race's log: "
                                 "the major-news floor cannot place it")
        day = dates[k[0]]
        out.append({"entry_ts": bar_ts(day, math.floor(float(r["fill_bar"])) - 1),        # the fill bar's open (m-3)
                    "exit_ts": bar_ts(day, math.ceil(float(r["exit_bar_at_R"]))),
                    "contracts_me": int(t["contracts"]), "max_me": max_size_micros(t, sizing),
                    "ref": f"{day}#{k[1]}"})
    return out


def table_sides(table: Any, dates: Sequence[str]) -> dict[tuple[int, int], int]:
    """Each table row's side keyed as the facts are (`survey_route.facts`: block day, index within the day, in the
    table's order)."""
    t = table.trades
    at = {str(d): i for i, d in enumerate(dates)}
    day_n: dict[int, int] = {}
    out = {}
    for p in range(len(t)):
        di = at[str(t["date"].iloc[p])]
        j = day_n.get(di, 0)
        day_n[di] = j + 1
        s = SIDES.get(t["side"].iloc[p])
        if s is None:
            raise ReadingRefused(f"REFUSED: the table's row {p} has no side ({t['side'].iloc[p]!r})")
        out[(di, j)] = s
    return out


def unit_rows(rec: Any, st: Start, seeds: Sequence[int], *, name: str, arm: str, blocks: Sequence[Any],
              facts: Mapping[tuple[int, int], Any], latency: float, lag: int) -> list[dict[str, Any]]:
    """One start's lanes as H4's per-unit rows (`h4_audit.extract_unit_measures`), each with its overlap rows."""
    from extended import h4_audit as HA

    out = []
    for j, c in enumerate(seeds):
        rows = intervals(rec.logs[j], facts, blocks)
        row = HA.extract_unit_measures(
            baseline=name, arm=arm, reading="survey", start=st.index, start_date=st.date, seed_index=int(c),
            sessions_left=int(st.left), rel=rec.rel[j], first_pass=int(rec.first_pass[j]),
            first_pay=int(rec.first_pay[j]), arrivals=rec.arrivals[j], path=rec.paths[j], log_rows=rec.logs[j],
            blocks=blocks, latency=float(latency), strict_overlaps=HA.count_strict_overlaps(rows),
            payout_lag=int(lag))
        row["_rows"] = rows
        row["_trades"] = list(getattr(rec.paths[j], "trades", None) or [])
        out.append(row)
    return out


def table_band(rt_trades: Any, route: Any) -> tuple[float, float]:
    """The band the gate's `stop_band` key reads (Q-264 round 2): the one the design's route stood aside outside, at its
    own state risks (`survey_route.RouteTrades.band`, set by `survey_route.build`) -- never the world's fixed one.
    **Checked apart** (the Q-264 red team's m-3): refused when the table or the route was built at the caps alone
    (`survey_route.at_caps`: the map's and the route identity's, never a reading's), and when the table's band is not
    `lever_space.design_band` recomputed at the route's own S3 and S4 (its firm levers, `survey_route.risks`)."""
    from extended import lever_space as LS
    from extended import survey_route as SR

    b = getattr(rt_trades, "band", None)
    if b is None:
        raise ReadingRefused("REFUSED: the route table carries no stop band (survey_route.build sets it, Q-264)")
    if getattr(rt_trades, "at_caps", False) or getattr(route, "at_caps", False):
        raise ReadingRefused("REFUSED: a route table built at the caps alone (survey_route.at_caps) is never gated: "
                             "its band is not the design's (Q-264)")
    want = LS.one_band() if getattr(route, "one_band", False) else LS.design_band(*SR.risks(route))    # Q-297b item 9
    if (float(b[0]), float(b[1])) != (float(want["lo_ticks"]), float(want["hi_ticks"])):
        raise ReadingRefused("REFUSED: the route table's stop band is not lever_space.design_band at the route's "
                             "own S3 and S4 (Q-264, the red team's m-3)")
    return float(b[0]), float(b[1])


def matrices(per_start: Sequence[Sequence[Mapping[str, Any]]], keys: Sequence[str]) -> dict[str, np.ndarray]:
    """{key: start-by-seed matrix} of the units' rows."""
    return {k: np.array([[float(u[k]) for u in lanes] for lanes in per_start], dtype=float) for k in keys}


def kept(lanes: Sequence[Mapping[str, Any]], keys: Sequence[str]) -> list[dict[str, Any]]:
    """Q-264 round 9 (2): what an arm keeps of one start's lanes until its matrices are built -- each lane's `keys`
    only, the values themselves (`matrices` reads nothing else). The lanes' `_trades` (every booked trade's ledger
    row of the path) and `_rows` (its intervals) are read where the start is read (the positions and the major-news
    floor) and released there: kept to the arm's end, they made its memory grow with its units (the pilot's
    `f13-pilot-r8`)."""
    return [{k: u[k] for k in keys} for u in lanes]


# ------------------------------------------------------------------------------------------------ the arms


def design_arm(prep: Any, starts: Sequence[Start], seeds: Sequence[int], *, world: World, protocol: Any,
               busy_out: dict | None = None, intention: str = "capped"
               ) -> tuple[dict[str, np.ndarray], dict[str, list[Any]], dict[str, Any] | None]:
    """The design's arm (every key W42-R2 reads and the gate's), its positions per (start, seed) path, and its
    major-news report (`survey_parts.news_report`, None on a synthetic world without a calendar), each start's lanes
    through `survey_runner.run_unit` -- the race, the deciding `off` arm. **Q-297b item 13:** with `busy_out` (a dict),
    the race router's D-429 count over every path filled into it (`busy_add`); without it nothing changes."""
    from extended import survey_parts as SP

    check_news(world)
    news = None if world.news is None else SP.news_report(world.news)
    sizing = prep.args["draws"]["sizing"]
    seed, part = world.coin()
    cal = calendar_set(prep.dates)
    lag = int(prep.args["path"]["payout_lag_days"])
    lat = design_latency(prep)
    sides = table_sides(prep.table, prep.dates)
    table = SCR.route_table_keys(prep.table, years=SCR.search_years(protocol.blocks),
                                 band=table_band(prep.table, prep.job.route))
    keys = required_keys()
    per, pos, real, nbook = [], {}, [], []
    for st in starts:
        run = RN.run_unit(prep, st.index, list(seeds), st.horizon, arm=RN.POINT, seed=seed, part=part, history=0,
                          calendar=cal)
        lanes = unit_rows(run.records, st, seeds, name="design", arm=RN.POINT, blocks=prep.blocks,
                          facts=prep.facts, latency=lat, lag=lag)
        counts = [realised_counts(u["_trades"], intention) for u in lanes]   # Q-246 (B-1): per unit, pooled by the gate
        real.append([1.0 if n == 0 else ok / n for ok, n in counts])
        nbook.append([float(n) for _, n in counts])
        for c, u in zip(seeds, lanes):
            pos[f"{st.date}|{int(c)}"] = positions_of(u["_rows"], sides, prep.dates)
            if news is not None:                    # Q-246: the major-news floor on every path, as it is read
                try:
                    SP.news_add(news, news_log(u, st, prep.dates, sizing), world.news, f"{st.date}|{int(c)}")
                except SP.NewsRefused as e:         # an uncovered day or a malformed row: a defect, never a pass
                    raise ReadingRefused(f"REFUSED (the major-news floor): {e}") from e
        if news is not None:                        # Q-297b item 7: M3's stand-asides beside the count
            m3_add(news, run.records.paths)
        if busy_out is not None:                    # Q-297b item 13: skipped while busy, beside
            busy_add(busy_out, run.records.paths)
        per.append(kept(lanes, keys))               # Q-264 round 9 (2): the ledgers released with the start
        del run, lanes
    arm = matrices(per, keys)
    shape = (len(starts), len(seeds))
    for k in SCR.TABLE_KEYS:
        arm[k] = np.full(shape, float(table[k]))
    arm["realised_risk"] = np.asarray(real, dtype=float).reshape(shape)
    arm["realised_booked"] = np.asarray(nbook, dtype=float).reshape(shape)
    missing = [k for k in SP.GATE_KEYS if k not in arm]
    if missing:
        raise ReadingRefused(f"REFUSED: the design's arm lacks the gate's keys {missing}")
    return arm, pos, news


#: Q-297b item 13: the keys `busy_add` fills -- the D-429 count summed over the paths that carry it, the paths read,
#: and the paths that carry none (a path not replayed by `survey_replay.replay`); never a zero for a missing count
BUSY_KEYS = ("skipped_busy", "paths", "paths_unsurfaced")


def busy_of(path: Any) -> int | None:
    """A path's race router D-429 count (`survey_replay.publish_busy`), None where the path carries none."""
    from extended import survey_replay as SRP

    v = getattr(path, SRP.BUSY_ATTR, None)
    return None if v is None else int(v)


def busy_add(out: dict, paths: Sequence[Any]) -> None:
    """Q-297b item 13 (E-409 (3)): the paths' D-429 counts added into `out` under `BUSY_KEYS`."""
    for k in BUSY_KEYS:
        out.setdefault(k, 0)
    for p in paths:
        n = busy_of(p)
        out["paths"] += 1
        if n is None:
            out["paths_unsurfaced"] += 1
        else:
            out["skipped_busy"] += n


def m3_add(report: dict, paths: Sequence[Any]) -> None:
    """Q-297b item 7: M3's stand-asides of the paths (`combined_news.publish_m3`) added to a major-news report under
    `M3_COUNT` (beside the refusing count; a path read without M3 adds nothing)."""
    n = [getattr(p, M3_COUNT, None) for p in paths]
    if any(x is not None for x in n):
        report[M3_COUNT] = int(report.get(M3_COUNT, 0)) + sum(int(x or 0) for x in n)


def stress_news(prep: Any, starts: Sequence[Start], seeds: Sequence[int], *, world: World,
                arms: Sequence[str] | None = None) -> dict[str, dict[str, Any]]:
    """The red team's m-4: the major-news floor's report on each stress arm (`survey_runner.ARMS` but the deciding
    `off`, unless `arms` names them), every path through `survey_runner.run_unit` at that arm and the same log as the
    deciding arm's (`news_log`). A world without a calendar refuses (the floor is never skipped here)."""
    from extended import survey_parts as SP

    check_news(world)
    if world.news is None:
        raise ReadingRefused("REFUSED: the stress arms' major-news count needs the world's calendar")
    names = [a for a in RN.ARMS if a != RN.POINT] if arms is None else list(arms)
    bad = [a for a in names if a not in RN.ARMS or a == RN.POINT]
    if bad:
        raise ReadingRefused(f"REFUSED: the stress arms are {sorted(set(RN.ARMS) - {RN.POINT})}, got {bad}")
    seed, part = world.coin()
    cal = calendar_set(prep.dates)
    lag = int(prep.args["path"]["payout_lag_days"])
    lat = design_latency(prep)
    sizing = prep.args["draws"]["sizing"]
    out = {}
    for a in names:
        rep = SP.news_report(world.news)
        for st in starts:
            run = RN.run_unit(prep, st.index, list(seeds), st.horizon, arm=a, seed=seed, part=part, history=0,
                              calendar=cal)
            for c, u in zip(seeds, unit_rows(run.records, st, seeds, name="design", arm=a, blocks=prep.blocks,
                                             facts=prep.facts, latency=lat, lag=lag)):
                try:
                    SP.news_add(rep, news_log(u, st, prep.dates, sizing), world.news, f"{a}|{st.date}|{int(c)}")
                except SP.NewsRefused as e:
                    raise ReadingRefused(f"REFUSED (the major-news floor, arm {a}): {e}") from e
        out[a] = rep
    return out


def stress_news_output(runner: Any, schedule: Mapping[str, Any], protocol: Any) -> dict[str, dict[str, Any]]:
    """`DesignRunner.stress_news`: the stress arms' major-news reports of the design on the protocol's starts and
    seeds (the finalists' stress reading calls it and `survey.news_check_arms` on the result)."""
    check_protocol(protocol)
    w = runner.world
    prep = prepared(runner, schedule)
    return stress_news(prep, starts_of(prep.dates, protocol), tuple(int(c) for c in protocol.seeds), world=w)


def design_latency(prep: Any) -> float:
    """The design's L for measure (30)'s screen hours: the largest of its components' latencies (0 for a ticket)."""
    lat = [float(sl.latency) for sl in prep.job.route.slots if sl.latency is not None]
    return max(lat) if lat else 0.0


#: Q-297b item 19 (E-412 (2)): the readings that draw no coin, so one lane of a start is every lane's -- the as-traded
#: reading (`rebooked`: `three_way_baseline.RaceOver._law` returns through `_rebooked` before any coin is read). Each
#: is computed on its start's first seed index and broadcast to the others; the `reflected` reading reads the side coin
#: (`K.SIDE`) lane by lane and stays on every lane. Justified by the build test that holds the lanes bit-identical on a
#: synthetic world (`tests/combined_child.py lanes`: indices 0 to 3 against 5 and 9, at two coin seeds; every lane's
#: `rel`, `first_pass`, `first_pay`, balances and logs equal); `one_lane=False` reads every lane (the reference).
ONE_LANE_READINGS = frozenset({"as_traded"})


def real_arms(prep: Any, starts: Sequence[Start], seeds: Sequence[int], *, world: World,
              one_lane: bool = True) -> dict[str, dict]:
    """The real path's two readings (`REAL_OUTCOMES`) on the same units, through the route's accounting at the
    design's own causal threshold and levers, the deciding `off` arm. A reading of `ONE_LANE_READINGS` is computed on
    each start's first seed index and broadcast to every seed index of that start (Q-297b item 19), unless
    `one_lane` is false."""
    from extended import survey_route as SR

    seed, part = world.coin()
    cal = calendar_set(prep.dates)
    RN.check_sizing(prep.args["draws"]["sizing"], world.tick_value, prep.args)
    lag = int(prep.args["path"]["payout_lag_days"])
    lat = design_latency(prep)
    keys = required_keys()
    out = {}
    for reading, outcome in REAL_OUTCOMES.items():
        per = []
        lanes = list(seeds)[:1] if (one_lane and reading in ONE_LANE_READINGS and len(seeds)) else list(seeds)
        for st in starts:
            rec, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, st.index, lanes,
                                       st.horizon, dates=list(prep.dates), levers=prep.job.levers, seed=seed,
                                       part=part, history=0, block_sessions=len(prep.dates), calendar=cal,
                                       arm=RN.ARMS[RN.POINT], keep_paths=True, min_rpc=float(prep.job.min_rpc),
                                       outcome=outcome)
            rows = kept(unit_rows(rec, st, lanes, name="design", arm=reading, blocks=prep.blocks,
                                  facts=prep.facts, latency=lat, lag=lag), keys)            # Q-264 round 9 (2)
            if len(lanes) < len(seeds):                 # Q-297b item 19: the one lane broadcast to every seed index
                rows = [dict(rows[0]) for _ in seeds]
            per.append(rows)
            del rec
        out[reading] = matrices(per, keys)
    return out


def identity_arm(job: BaselineJob, world: World, min_rpc: Any) -> bool:
    """Whether a baseline arm is B-I3's (the module docstring): False for the default (`min_rpc` None, the causal
    threshold), refused under H4-B's coin role; True for `survey_replay.VENDORED_D318` under that role on a real world
    (the tests' role on a synthetic one) on a registered job with every key of `IDENTITY_OFF_KEYS` absent; any other
    value or pairing refuses."""
    from extended import survey_replay as SRP

    h4_role = world.coin_role == IDENTITY_COIN_ROLE and not world.synthetic
    if min_rpc is None:
        if world.coin_role == IDENTITY_COIN_ROLE:
            raise ReadingRefused(f"REFUSED (Q-297b item 16): H4-B's coin role {IDENTITY_COIN_ROLE!r} is read only by "
                                 f"B-I3, at {SRP.VENDORED_D318!r}")
        return False
    if isinstance(min_rpc, bool) or not isinstance(min_rpc, str) or min_rpc != SRP.VENDORED_D318:
        raise ReadingRefused(f"REFUSED (Q-297b item 16): a baseline arm's threshold is its declared rule's (min_rpc "
                             f"None) or B-I3's {SRP.VENDORED_D318!r}, got {min_rpc!r}")
    if not (h4_role or (world.synthetic and world.coin_role == TESTS_ROLE)):
        raise ReadingRefused(f"REFUSED (Q-297b item 16): B-I3 reads H4-B's coin role {IDENTITY_COIN_ROLE!r} on a real "
                             f"world (the tests' role on a synthetic one), got {world.coin_role!r} "
                             f"({'synthetic' if world.synthetic else 'real'})")
    if job.name not in BASELINE_LATENCY:
        raise ReadingRefused(f"REFUSED (Q-297b item 16): B-I3 reads a registered baseline {sorted(BASELINE_LATENCY)}, "
                             f"got {job.name!r}")
    on = [k for k in IDENTITY_OFF_KEYS if job.args.get(k) is not None]
    if on:
        raise ReadingRefused(f"REFUSED (Q-297b item 16): B-I3 runs at the registered keys, M3 and the election off; "
                             f"the job carries {on}")
    return True


def baseline_arm(job: BaselineJob, starts: Sequence[Start], seeds: Sequence[int], *, world: World,
                 news_out: dict | None = None, busy_out: dict | None = None,
                 min_rpc: Any = None) -> dict[str, np.ndarray]:
    """One baseline's arm: its registered job through the baseline mode's race (`survey_replay.simulate`, every
    lever off), at the causal threshold of its own declared rule (`survey_runner.arm_min_rpc`), on the design's
    units and coin field. **Q-297b item 7** (E-411 (5)): with `news_out` (a dict), the major-news floor's count on
    every path of the arm, as `design_arm` counts the design's (`survey_parts.news_report`, `news_log`), filled into
    it; the world's calendar is then required (the floor is never skipped). **Q-297b item 13:** with `busy_out`, the
    race router's D-429 count over every path filled into it (`busy_add`). **Q-297b item 16:** `min_rpc` is None (the
    causal threshold, every survey reading) or B-I3's `survey_replay.VENDORED_D318` (`identity_arm`)."""
    from extended import survey_parts as SP
    from extended import survey_replay as SRP

    if not isinstance(job, BaselineJob):
        raise ReadingRefused(f"REFUSED: a baseline arm reads a registered baseline's job, got {type(job).__name__}")
    reg = MATCHED_BASELINES.get(job.name, job.name)
    if (job.args.get("dll_election") is not None) != (job.name in MATCHED_BASELINES):
        raise ReadingRefused(f"REFUSED (Q-282, Q-297b item 14): the baseline mode carries the DLL election for exactly "
                             f"{sorted(MATCHED_BASELINES)}; {job.name!r} "
                             f"{'carries it' if job.args.get('dll_election') is not None else 'does not'}")
    identity = identity_arm(job, world, min_rpc)        # Q-297b item 16: B-I3's door, refused before any draw
    seed, part = world.coin()
    cal = calendar_set(job.dates)
    min_rpc = SRP.VENDORED_D318 if identity else RN.arm_min_rpc(reg, world.tick_value)
    lag = int(job.args["path"]["payout_lag_days"])
    lv = SRP.levers_of({})
    keys = required_keys()
    rep = None
    if news_out is not None:
        check_news(world)
        if world.news is None:
            raise ReadingRefused(f"REFUSED: baseline {job.name}'s major-news count needs the world's calendar")
        rep = SP.news_report(world.news)
        sizing = job.args["draws"]["sizing"]
    per = []
    for st in starts:
        rec = SRP.simulate(job.blocks, job.args, job.facts, st.index, list(seeds), st.horizon, levers=lv,
                           dates=list(job.dates), min_rpc=min_rpc, seed=seed, part=part, history=0,
                           block_sessions=len(job.dates), calendar=cal, keep_paths=True, log=True)
        lanes = unit_rows(rec, st, seeds, name=job.name, arm=RN.POINT, blocks=job.blocks, facts=job.facts,
                          latency=BASELINE_LATENCY[reg], lag=lag)
        if rep is not None:                         # Q-297b item 7: the floor on every baseline path
            for c, u in zip(seeds, lanes):
                try:
                    SP.news_add(rep, news_log(u, st, job.dates, sizing), world.news, f"{job.name}|{st.date}|{int(c)}")
                except SP.NewsRefused as e:
                    raise ReadingRefused(f"REFUSED (the major-news floor, baseline {job.name}): {e}") from e
            m3_add(rep, rec.paths)
        if busy_out is not None:                    # Q-297b item 13: skipped while busy, beside
            busy_add(busy_out, rec.paths)
        per.append(kept(lanes, keys))               # Q-264 round 9 (2)
        del rec, lanes
    if rep is not None:
        news_out.clear()
        news_out.update(rep)
    return matrices(per, keys)


# ------------------------------------------------------------------------------------------------ the reading call


def check_protocol(protocol: Any) -> None:
    from extended import search_space as SS

    if type(protocol) is not SS.Protocol:
        raise ReadingRefused(f"REFUSED: the reading call reads a search_space.Protocol, got {type(protocol).__name__}")


class Prepared:
    """The runner's prepared designs, the most recent `KEEP` kept (a design's `table_keys`, `design_run` and real
    path read one preparation; `prepare` builds the route's table itself, apart from the screen's)."""

    def __init__(self) -> None:
        self._by: collections.OrderedDict[str, Any] = collections.OrderedDict()

    def get(self, key: str, make: Callable[[], Any]) -> Any:
        if key in self._by:
            self._by.move_to_end(key)
            return self._by[key]
        v = make()
        self._by[key] = v
        while len(self._by) > KEEP:
            self._by.popitem(last=False)
        return v


def design_id(schedule: Mapping[str, Any]) -> str:
    from extended import search_space as SS

    return SS.design_id(dict(schedule["design"]))


def table_report(runner: Any, schedule: Mapping[str, Any], protocol: Any) -> Any:
    """The screen's table keys (`survey_screen.route_report`): the design's route table built from the bars, no
    campaign, on the protocol's blocks and the design's stop band (`table_band`, Q-264 round 2)."""
    check_protocol(protocol)
    w = runner.world
    table = _built_table(runner, schedule)              # Q-247: kept for the prune's report
    return SCR.route_report(table, protocol.blocks, band=table_band(table, runner.job(schedule, w.base).route))


def prepared(runner: Any, schedule: Mapping[str, Any]) -> Any:
    """The design's job prepared on the world (`survey_runner.prepare`), kept for its other readings."""
    w = runner.world

    def make():
        job = runner.job(schedule, w.base)
        prep = RN.prepare(job, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                          fee_for_stop=w.fee_for_stop, tick_value=w.tick_value,
                          market_entry_ticks=w.market_entry_ticks)
        hook = getattr(runner, "prepared_hook", None)   # Q-304 #13: the combined runner's regime scale
        return prep if hook is None else hook(prep)

    return runner._prepared.get(design_id(schedule), make)


def design_output(runner: Any, schedule: Mapping[str, Any], protocol: Any, *, deferred: bool,
                  busy_out: dict | None = None) -> Any:
    """`survey.RunOutput` of the design's arm alone, its real path `Deferred` (or computed, `deferred` False);
    `busy_out` (Q-297b item 13) as `design_arm` takes it."""
    from extended import survey as SV

    check_protocol(protocol)
    check_evaluator(runner)
    w = runner.world
    prep = prepared(runner, schedule)
    starts = starts_of(prep.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    arm, pos, news = design_arm(prep, starts, seeds, world=w, protocol=protocol, busy_out=busy_out,
                                intention=getattr(runner, "realised_intention", "capped"))
    h = SCR.table_hash(prep.table)
    del prep                            # a deferred real path holds the schedule, never the prepared table (memory)

    def thunk() -> Mapping[str, Mapping[str, Any]]:
        return real_output(runner, schedule, protocol, h)

    real: Any = SCR.Deferred(thunk) if deferred else thunk()
    return SV.RunOutput(starts=tuple(s.date for s in starts), arms={SV.DESIGN_ARM: arm}, real_path=real,
                        side_source=SV.TRIGGER, positions=pos, data=dict(w.data), seeds=seeds,
                        blocks=tuple((str(a), str(b)) for a, b in protocol.blocks), horizon=int(protocol.horizon),
                        tag=SV.SEARCH_TAG, trades_hash=h,
                        horizons=tuple(int(s.horizon) for s in starts), news=news)


def real_output(runner: Any, schedule: Mapping[str, Any], protocol: Any, trades_hash: str
                ) -> Mapping[str, Mapping[str, Any]]:
    """The design's real path on the protocol's starts and seeds (`survey.AS_TRADED`, `survey.REFLECTED`): what a
    deferred real path runs, and `DesignRunner.real_path` (Q-247: a parallel or resumed run rebuilds the deferral in
    its own process) -- refused unless the design's table is the one its arm read (`trades_hash`)."""
    from extended import survey as SV

    check_protocol(protocol)
    w = runner.world
    again = prepared(runner, schedule)                  # the kept preparation, or the same one rebuilt
    if SCR.table_hash(again.table) != trades_hash:
        raise ReadingRefused("REFUSED: the real path's table is not the one the design's arm read")
    starts = starts_of(again.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    got = real_arms(again, starts, seeds, world=w)
    return {SV.AS_TRADED: got["as_traded"], SV.REFLECTED: got["reflected"]}


def check_evaluator(runner: Any) -> None:
    """Q-247 item 8 (E-339 (4)): the evaluator switch. `replay` (the default) reads every arm through the route's
    replay; `fast` -- Q-238's vectorised path under a declared standing audit (`survey_fast`, its audit spec, a share
    such as `topstep_seeds`' `f13_screen_64`, one lane in 64) -- needs a records adapter (the fast lanes' journey
    records, `three_way_baseline.simulate`'s, under its own identity), which is not built: the switch refuses until it
    is. The lead chooses between it and the replay in parallel (`survey_parallel`) from the pilot's measured T."""
    ev = getattr(runner, "evaluator", "replay")
    if ev != "replay":
        raise ReadingRefused(f"REFUSED (Q-247 item 8): the evaluator {ev!r} reads journeys only through a records "
                             "adapter with its own identity against the replay's records, which is not built; the "
                             "replay reads them (alone, or in parallel)")


def prune_report(runner: Any, schedule: Mapping[str, Any], protocol: Any) -> Any:
    """Q-247 item 3: the zero-edge ceiling prune's inputs (`survey_prune.reach_report`) for the design on the
    protocol's starts -- the route's table (the one `table_report` built, kept), S2 x S3, the Combine's verified profit
    target and W42-R1's window `wave42.W` -- no campaign, no outcome."""
    from extended import survey_prune as PR
    from extended import wave42 as W42

    check_protocol(protocol)
    w = runner.world
    table = _built_table(runner, schedule)
    starts = starts_of(w.dates, protocol)
    return PR.reach_report(list(table.trades["date"].astype(str)), w.dates, [s.index for s in starts],
                           per_trade=PR.per_trade(schedule["design"]), target=float(w.base.rules.profit_target),
                           window=int(W42.W))


def _built_table(runner: Any, schedule: Mapping[str, Any]) -> Any:
    """The design's route table on the world's bars, built once and kept beside the prepared designs (`KEEP`)."""
    from extended import survey_route as SR

    w = runner.world
    keep = getattr(runner, "_tables", None)
    if keep is None:
        keep = runner._tables = Prepared()

    def make():
        job = runner.job(schedule, w.base)
        return SR.build(job.route, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                        fee_for_stop=w.fee_for_stop, tick_value=w.tick_value, market_entry_ticks=w.market_entry_ticks)

    return keep.get(design_id(schedule), make)


def baseline_output(runner: Any, protocol: Any, news_out: dict | None = None
                    ) -> tuple[tuple[str, ...], dict[str, dict[str, np.ndarray]]]:
    """(the starts, {baseline: arm}): every survey baseline on the protocol's starts and seeds, no design read.
    With `news_out` (a dict; Q-297b item 7), each baseline's major-news report filled into it by name, for
    `survey.news_check_baselines`."""
    from extended import survey as SV

    check_protocol(protocol)
    w = runner.world
    starts = starts_of(w.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    arms = {}
    for b in SV.BASELINES:
        rep: dict | None = None if news_out is None else {}
        arms[b] = baseline_arm(w.baselines[b], starts, seeds, world=w, news_out=rep)
        if news_out is not None:
            news_out[b] = rep
    return tuple(s.date for s in starts), arms


def full_output(runner: Any, schedule: Mapping[str, Any], protocol: Any) -> Any:
    """The reference: the design's arm, every baseline and the real path, eagerly, in one `RunOutput`."""
    import dataclasses

    out = design_output(runner, schedule, protocol, deferred=False)
    starts, base = baseline_output(runner, protocol)
    if starts != out.starts:
        raise ReadingRefused("REFUSED: the baselines were read on other starts than the design's (paired)")
    return dataclasses.replace(out, arms={**out.arms, **base})


# ------------------------------------------------------------------------------------------------ the real world


def raw_sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


#: the name H4's runner is registered under when loaded by path (`h4_runner`): of this module's own, shadowing nothing
H4_RUNNER_MODULE = "_s2x_survey_reading_h4_rebaseline"


def load_script(path: Path, name: str) -> Any:
    """A script loaded by its path as the module `name`, **registered in `sys.modules` before it runs** (Q-247 fix
    round: Python 3.12's `dataclasses` reads `sys.modules[cls.__module__]` while a `@dataclass` is built, so a script
    with a dataclass loaded unregistered raises at import -- `load_world` never ran on the bars until this); a name
    already registered from the same file is that module; one registered from another file, or a failed load, refuses
    (the registration removed)."""
    import importlib.util
    import sys

    path = Path(path).resolve()
    have = sys.modules.get(name)
    if have is not None:
        if Path(getattr(have, "__file__", "") or "").resolve() != path:
            raise ReadingRefused(f"REFUSED: the module name {name!r} is registered from another file "
                                 f"({getattr(have, '__file__', None)!r}, not {str(path)!r})")
        return have
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ReadingRefused(f"REFUSED: cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return mod


def h4_runner(root: Path | None = None) -> Any:
    """H4's runner (`scripts/h4_rebaseline.py`), as `load_world` loads it: the vendored tree on the path, then the
    script by path (`load_script`). Light: it reads no bar."""
    from extended import ROOT, use_vendored_stage2

    use_vendored_stage2()
    return load_script(Path(root or ROOT) / "scripts" / "h4_rebaseline.py", H4_RUNNER_MODULE)


def load_world(root: Path | None = None, coin_role: str = SVS.COIN_ROLE, *, coin_source: Any = None,
               base_seed: Any = None) -> World:
    """**Heavy**: the real world on the search years -- the bars inside `extended.search_cut` (as
    `identity/screen_identity.py` reads them), the void calendar, the day kinds, the fee by stop and the stop band (as
    H4's runner reads them), no news window reaching Topstep's accounts (F-13 section 4), the major-news floor's
    calendar (`survey_parts.load_news`: the vendored BLS and FOMC files, and BEA's derived calendar once declared), and
    the four registered baselines' jobs built exactly as H4 builds them (`scripts/h4_rebaseline.py` `build_bundle`,
    each inside its own search cut, I-1's sub-hash verified). The base job's bankroll is the registered jobs' one
    bankroll (refused when they differ). The data report: the search calendar and H4's registered constants, by raw
    sha256 (F-13's runner part's declared data). Built for the lead's clean run under the lock; never run by a test."""
    from extended import ROOT, VENDOR_STAGE2, use_vendored_stage2
    from extended import day_calendar as DC
    from extended import design_trades as DT
    from extended import h4_audit as HA
    from extended import search_cut as SC
    from extended import survey as SV
    from extended import three_way_firm as TF

    root = Path(root or ROOT)
    use_vendored_stage2()
    import atlas_a3 as A
    import rc_screen as RS

    h4 = h4_runner(root)
    last = SEARCH_BLOCK[1]
    cal = DC.load_sources(flags=root / "results" / "h2_overnight_flags.csv", manifest=TF.MANIFEST,
                          calendar=root / "config" / "calendar_early_closes.csv")
    SC.authorise(purpose="survey_reading", declaration=None,
                 what="F-13's reading call: the search years' bars for the design route", last=last, bars=True,
                 root=VENDOR_STAGE2)
    with SC.cut(last=last, root=VENDOR_STAGE2) as cut_log:
        L = RS.inputs()["L"]
        cfg, fcfg, tv = L["cfg"], L["fcfg"], float(L["tv"])
        days_df = L["days"].copy()
        days_df["date"] = days_df["date"].astype(str)
        days_df = days_df.sort_values("date", kind="stable").reset_index(drop=True)
        days = days_df["date"].tolist()
        SC.check_calendar(days, calendar_path=root / HA.H4_SEARCH_CALENDAR_REL, last=last)
        kinds = dict(zip(days_df["date"], days_df["day_kind"].astype(str)))
        arr_fn = A.bar_arrays(dict(cfg), list(days))
        arrays = {str(d): arr_fn(str(d)) for d in days}
        problems = cut_log.problems()
    if problems:
        raise ReadingRefused(f"REFUSED (search_cut): {problems}")
    hist = DT.history_from_arrays(days, arrays)
    del arrays
    jobs = {}
    for b in SV.BASELINES:
        bd = h4.build_bundle(b, last_day=last, root=root)
        jobs[b] = BaselineJob(b, tuple(str(d) for d in bd.dates), list(bd.blocks), dict(bd.args), dict(bd.facts))
    banks = {float(j.args["path"]["initial_bankroll"]) for j in jobs.values()}
    if len(banks) != 1:
        raise ReadingRefused(f"REFUSED: the registered baselines' bankrolls differ: {sorted(banks)}")
    fees: dict[int, float] = {}

    def fee(s: int) -> float:
        if s not in fees:
            fees[s] = float(A.fee_by_stop(fcfg, (int(s),), tv)[int(s)])
        return fees[s]

    sb = h4._load_nq_stop_band(root)                     # the Combine band, as H4's gate (F-13's gate reads each
                                                         # design's own, `table_band`; Q-264 round 2)
    band = (float(sb["combine_lo"]), float(sb["combine_hi"]))
    seed = SVS.issue(coin_role) if coin_source is None else base_seed    # Q-297b part 2: a family's own block
    if seed is None:
        raise ReadingRefused("REFUSED: a world with a family's coin source names its base job's seed (base_seed)")
    base = RN.base_job(seed=seed, bankroll=banks.pop())
    data = {rel: raw_sha(root / rel) for rel in (HA.H4_SEARCH_CALENDAR_REL, HA.H4_REG_CONSTANTS_REL)}
    from extended import survey_parts as SP

    w = World(hist=hist, cal=cal, day_kinds=kinds, news_windows=lambda i: (), fee_for_stop=fee, tick_value=tv,
              market_entry_ticks=float(cfg["slip_ticks"]), band=band, base=base, baselines=jobs, data=data,
              coin_role=coin_role, news=SP.load_news(), coin_source=coin_source)
    check_world(w, coin_role)
    return w


__all__ = ["TASK", "SEARCH_BLOCK", "REAL_OUTCOMES", "BASELINE_LATENCY", "MATCHED_BASELINES", "SIDES", "FIRM", "TESTS_ROLE", "YEAR", "KEEP",
           "ReadingRefused", "BaselineJob", "World", "check_world", "check_news", "CLOCK_ZONE", "CLOCK_OPEN", "bar_ts",
           "max_size_micros", "news_log", "M3_COUNT", "m3_add", "BUSY_KEYS", "busy_of", "busy_add", "Start", "starts_of", "calendar_set",
           "required_keys", "INTENTIONS", "WHOLE_EPS", "whole_intention", "realised_counts", "need_scaled", "realised_need_scaled", "realised_share", "stress_news", "stress_news_output", "exit_minute", "booked", "intervals", "positions_of", "table_sides",
           "unit_rows", "table_band", "matrices", "kept", "design_arm", "design_latency", "real_arms", "baseline_arm", "check_protocol",
           "IDENTITY_COIN_ROLE", "IDENTITY_OFF_KEYS", "identity_arm",
           "Prepared", "design_id", "table_report", "prepared", "design_output", "baseline_output", "full_output",
           "real_output", "check_evaluator", "prune_report", "H4_RUNNER_MODULE", "load_script", "h4_runner",
           "raw_sha", "load_world"]

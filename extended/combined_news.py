"""Q-297b part 3 (E-414; the combined survey's draft `prereg/DRAFT_F-XX_combined_survey.md`, the head's items 6, 7
and 12, section 4's news rule and contract fit, section 6's flatten stress, section 1's baselines): **this family's
news rule, its conduct mechanism M3 and the flatten-at-window stress**, for designs and baselines alike.

    from extended import combined_news as CN
    rule = CN.NewsRule.load(CN.HOLD)                  # the deciding rule (the stress: CN.NewsRule.load(CN.FLATTEN))
    wins = rule.for_days(hist.days)                   # survey_route.build(..., news_windows=wins): the route reads it
    ctx_fn = rule.context_fn(cal_src)                 # h4_coin_source.build_naive_coin_trades' day context
    m3 = CN.M3Spec.load()                             # the major-release minutes M3 stands a full-size trade aside for
    args = CN.with_keys(args, rule=rule, m3=m3)       # the job's named keys: the calendar and M3
    CN.job_diff(registered_args, survey_args)         # the keys that differ, by name

**The news rule (item 6; section 4).** The windows are every window `extended/ts_news.py` builds on the search years
(each release of the calendars this repository holds and E-383's and E-387 (1)'s declared blocks, with Topstep's Tier 1
window, each from the record's `before_min` to its `after_min`, never typed), plus the closed window 08:30-08:59 CT
(`triggers.DayContext.all_windows`). `NewsRule.apply` sets the day's context so that **no FOMC day is out whole**
(`DayContext.fomc` False) and the BLS 07:35 CT window is not drawn (`DayContext.bls` False: section 4's contract fit
replaces that row by the news rule, for designs and baselines alike), and, under `HOLD`, sets the hold rule
(`DayContext.hold`): `triggers.admit` refuses an order going live inside a window (counted by the window's kind),
`triggers.segments` stops a working order at a window and resumes a resting one from the minute after it, never
cancelled, and `triggers.rules_for` ends no walk at a window -- a position open at a window's start is held with its
stop and target working. **The closed window is read the same way** (the lead's ruling, E-413 (4)). **After a window**
a resting leg fills by `post_window_fill` (the red team's n-3, E-412 (4)): from the window's end it is live at its
level and fills only on a bar that trades its level -- at its level (a limit by the house's trade-through of a tick,
a stop on a touch, plus the stop's slippage) -- or at that bar's open when the open is already beyond the level
(better than the level for a limit leg, worse for a stop leg); a level traded through inside the window and left
fills nothing, and the leg keeps working to its cutoff. `design_trades._fill` calls it on every stretch that starts
after a window.

**The flatten stress (item 12; section 6 (b)).** `NewsRule.load(FLATTEN)`: the same windows, FOMC days still traded,
no BLS 07:35 window, and the house's flatten -- a position open at a window's start booked by E-223 M-4's convention
(`triggers.window_flatten_trade`; the deciding reading's R-10 stopped walk to the window's start through the time
limit `design_trades` writes, `walk_end`) -- read beside only, never a refusal, a rank or a keep. Its arm is keyed
apart (`STRESS_ARM`, the arm's name in every key and record; `stress_key`).

**M3 (item 7; section 4's conduct row).** `M3Spec`: the major-release minutes (`survey_parts.load_news`: every BLS
08:30 ET release day at its minute, every scheduled FOMC statement at its minute, BEA's GDP releases once declared --
section 4's list). `M3Draw` wraps every account's draw, inside the race's wrapper (`survey_replay.replay`, the job's
`m3` key): a trade whose contracts equal its account state's full maximum position size
(`survey_reading.max_size_micros`, the same definition the refusing count reads) and whose entry -- its fill bar's
open -- falls at or before a release minute of its own trading day **stands aside**: the draw's sizing undone (its
statistics taken back, as the race takes back a trade it leaves untaken), the trade booked as stood aside with its
reason (`m3`), counted (`m3_stood_aside`). Decided at entry from the clock, the calendar published in advance and the
account's state at the session's start: nothing after the entry is read. The refusing count (`survey.news_check`)
stays on every arm read, designs' and baselines' alike.

**The job's named keys (items 6, 7; section 1).** `with_keys` adds the keys `news_rule` (the rule's mode and the
sha256 of every calendar file it reads) and `m3` (the spec) to a job's arguments; `job_diff` lists the keys two jobs
differ in, so the job-diff test admits exactly section 1's named keys (`NAMED_KEYS`).

Nothing here reads a bar store, writes a file or draws randomness; every calendar is read inside the search years.
"""
from __future__ import annotations

import bisect
import hashlib
import math
from dataclasses import dataclass, replace
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import ROOT
from extended import triggers as T
from extended import ts_news as NW
from extended import walker as W

TASK = "Q-297b"
HOLD, FLATTEN = "hold", "flatten"
MODES = (HOLD, FLATTEN)
#: the flatten stress's arm (section 6 (b)): its own name in every key and record, apart from the deciding arm
STRESS_ARM = "flatten_stress"
#: the job keys this module adds (section 1's calendar and M3); the shared cap is `CAP_KEYS`
NEWS_KEY, M3_KEY = "news_rule", "m3"
#: section 1's shared cap of five live accounts (E-372 (5)): the path's key it sets and its value
CAP_KEYS = ("max_total_accounts",)
SHARED_CAP = 5
#: section 1's named keys of a survey baseline's job against its registered job (the job-diff test admits exactly
#: these; P-14e's and P-16e's election is a fourth, part 2's)
NAMED_KEYS = (("path", "max_total_accounts"), (NEWS_KEY,), (M3_KEY,))


class NewsRuleRefused(ValueError):
    """A rule, a spec or a job this module cannot stand behind."""


# ------------------------------------------------------------------------------------------------ the news rule


def calendar_files(root: Path | None = None) -> tuple[str, ...]:
    """Every file the rule's windows read (relative to the repository): `ts_news`' calendars, the publisher calendars,
    the FOMC statement files (`features.load_calendars`), the BLS 08:30 day files and the Tier 1 record."""
    from extended import calendar_releases as CR

    r = Path(root or ROOT)
    out = [NW.BLS_ALL_REL, NW.FOMC_MINUTES_REL, NW.BEA_GDP_REL, NW.EIA_DATES_REL, "config/rules_extended.yaml"]
    out += [str(CR.csv_path(s).relative_to(r)).replace("\\", "/") for s in CR.SOURCES]
    out += ["vendor/stage2/config/sources/" + n for n in ("fomc_statements.csv", "fomc_statements_2020_2024q1.csv",
                                                           "fomc_statements_2026q3.csv")]
    out += ["vendor/stage2/data/" + n for n in ("release_days_0830_2009_2025.csv", "release_days_0830_2026.csv")]
    return tuple(sorted(set(out)))


def calendar_key(mode: str, root: Path | None = None) -> dict[str, Any]:
    """The job's calendar key (F-13's n-5, adopted): the rule's mode and the raw sha256 of every file it reads."""
    if mode not in MODES:
        raise NewsRuleRefused(f"REFUSED: the news rule's mode is one of {MODES}, got {mode!r}")
    r = Path(root or ROOT)
    return {"mode": mode, "files": {f: hashlib.sha256((r / f).read_bytes()).hexdigest() for f in calendar_files(r)}}


@dataclass(frozen=True)
class NewsRule:
    """This family's news rule (the module docstring): `calendar` the search years' windows (`ts_news`), `mode`
    `HOLD` (the deciding rule) or `FLATTEN` (the stress), `key` the job's calendar key."""

    calendar: Any
    mode: str
    key: Mapping[str, Any]
    #: the route's duck-typed check (`survey_route._context`): no deciding module imports this one
    IS_NEWS_RULE = True

    def __post_init__(self) -> None:
        if self.mode not in MODES:
            raise NewsRuleRefused(f"REFUSED: the news rule's mode is one of {MODES}, got {self.mode!r}")
        if not callable(getattr(self.calendar, "windows_on", None)):
            raise NewsRuleRefused("REFUSED: the rule's calendar gives each day's windows (ts_news.NewsCalendar)")

    @classmethod
    def load(cls, mode: str = HOLD) -> "NewsRule":
        """The production rule: `ts_news.load()`'s calendar (the record's bounds, every calendar file)."""
        return cls(NW.load(), mode, calendar_key(mode))

    @property
    def hold(self) -> bool:
        return self.mode == HOLD

    def windows_on(self, day: Any) -> tuple[T.Window, ...]:
        return tuple(self.calendar.windows_on(day))

    def apply(self, ctx: T.DayContext, *, windows: Sequence[T.Window] | None = None) -> T.DayContext:
        """The day's context under the rule: FOMC days traded, no BLS 07:35 window, the hold rule under `HOLD`; the
        day's windows the rule's (or `windows`, the route's own call of `windows_on`)."""
        wins = self.windows_on(ctx.date) if windows is None else tuple(windows)
        return replace(ctx, fomc=False, bls=False, hold=self.hold, windows=wins)

    def for_days(self, days: Sequence[str]) -> "DayWindows":
        """The route's `news_windows` (`survey_route.build`): day i's windows, carrying the rule."""
        return DayWindows(tuple(str(d) for d in days), self)

    def context_fn(self, cal_src: Any, *, market: str = "NQ", rules: Any = W.STAGE2,
                   reads_overnight: bool = True) -> Callable[[date, int], T.DayContext]:
        """The naive coin's day context (`h4_coin_source.build_naive_coin_trades`): the void calendar's, as H4 builds
        it, under the rule."""
        from extended import day_calendar as DC

        def fn(d: date, i: int) -> T.DayContext:
            return self.apply(DC.day_context(cal_src, market, d, int(i), reads_overnight=reads_overnight, rules=rules))

        return fn


@dataclass(frozen=True)
class DayWindows:
    """Day i's windows of a history's days under a rule: the callable `survey_route.build` reads as `news_windows`,
    whose `news_rule` the route applies to the day's context (`survey_route._context`)."""

    days: tuple[str, ...]
    news_rule: NewsRule

    def __call__(self, i: int) -> tuple[T.Window, ...]:
        return self.news_rule.windows_on(self.days[int(i)])


def route_context(ctx: T.DayContext, news_windows: Any) -> T.DayContext:
    """`survey_route._context`'s hook: the context unchanged unless the route's `news_windows` carries a rule."""
    rule = getattr(news_windows, "news_rule", None)
    if rule is None:
        return ctx
    if not isinstance(rule, NewsRule):
        raise NewsRuleRefused(f"REFUSED: the route's news windows carry a {type(rule).__name__}, not a NewsRule")
    return rule.apply(ctx, windows=ctx.windows)


#: the red team's n-3 (E-412 (4)): the post-window fill, in the trigger library (`triggers.post_window_fill`)
post_window_fill = T.post_window_fill


def stress_key(arm: str) -> str:
    """The flatten stress's arm apart from the deciding arm (section 6 (b)): every key and record carries its name."""
    if arm != STRESS_ARM:
        raise NewsRuleRefused(f"REFUSED: the flatten stress's arm is {STRESS_ARM!r}, got {arm!r}")
    return STRESS_ARM


def stress_world(world: Any, rule: NewsRule) -> Any:
    """Item 12: the reading's world with the flatten stress's windows (`rule` of mode `FLATTEN`) in the route's
    place; every other field the world's."""
    import dataclasses

    if not isinstance(rule, NewsRule) or rule.mode != FLATTEN:
        raise NewsRuleRefused("REFUSED (item 12): the flatten stress reads the rule of mode 'flatten'")
    return dataclasses.replace(world, news_windows=rule.for_days(world.dates))


def flatten_stress(runner: Any, schedule: Mapping[str, Any], protocol: Any, rule: NewsRule, *,
                   m3: "M3Spec | None" = None) -> dict[str, Any]:
    """Item 12 (section 6 (b)): a design's arm on the protocol's starts and seeds (the deciding size's) under the
    flatten stress -- its route built under `rule` (`FLATTEN`), its job carrying that rule's calendar key and `m3` --
    returned under its own arm name (`STRESS_ARM`) with its major-news report, **beside only**: nothing here ranks,
    keeps or refuses a design. The coin field is the deciding reading's (paired, as the fill and supply stress arms
    are); the arm's name keys it apart in every record."""
    import dataclasses

    from extended import survey_reading as RD
    from extended import survey_runner as RN

    RD.check_protocol(protocol)
    w = runner.world
    sw = stress_world(w, rule)
    job = runner.job(schedule, w.base)
    prep = RN.prepare(job, sw.hist, cal=sw.cal, day_kinds=sw.day_kinds, news_windows=sw.news_windows,
                      fee_for_stop=sw.fee_for_stop, tick_value=sw.tick_value, market_entry_ticks=sw.market_entry_ticks)
    prep = dataclasses.replace(prep, args=with_keys(prep.args, rule=rule, m3=m3))
    starts = RD.starts_of(prep.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    arm, _pos, news = RD.design_arm(prep, starts, seeds, world=sw, protocol=protocol)
    return {"arm": stress_key(STRESS_ARM), "starts": tuple(s.date for s in starts), "seeds": seeds,
            "values": arm, "news": news, "deciding": False, "calendar": dict(rule.key)}


# ------------------------------------------------------------------------------------------------ the registered baselines


def registered_removals(trades: Any, rule: NewsRule, *, latency: Mapping[str, int] | int = 0) -> list[int]:
    """The rows of a registered baseline's trade table (`resolved_coin.cell_trades`' schema: `date`, `entry_t` the fill
    bar's end, `decision_slot_minutes`) the rule removes: an order going live inside a window (its decision plus the
    baseline's registered latency) or a fill bar stamped inside one -- no entry inside any window. Positions are held
    (the registered walks end no trade at a window). The offers the registered calendar removed and the rule admits
    are not here (see the hand-back): only what the rule removes from the registered table."""
    lat = int(latency) if not isinstance(latency, Mapping) else None
    out = []
    for p in range(len(trades)):
        d = str(trades["date"].iloc[p])[:10]
        wins = list(rule.windows_on(d)) + [T.Window(T.CLOSED_FIRST, T.CLOSED_LAST, "closed", "E-202 (2)(a)")]
        live = int(trades["decision_slot_minutes"].iloc[p]) + (lat if lat is not None else 0)
        stamp = int(round(float(trades["entry_t"].iloc[p]))) - 1
        if any(w.contains(live) or w.contains(stamp) for w in wins):
            out.append(p)
    return out


# ------------------------------------------------------------------------------------------------ M3


@dataclass(frozen=True)
class M3Spec:
    """M3's calendar (section 4): the major-release minutes, UTC epoch seconds, sorted (`survey_parts.NewsCalendar`'s
    `minutes`), and the calendars they come from."""

    minutes: tuple[int, ...]
    calendars: tuple[str, ...]
    #: the replay's duck-typed check (`survey_replay.replay`): no deciding module imports this one
    IS_M3_SPEC = True

    def __post_init__(self) -> None:
        if list(self.minutes) != sorted(set(int(x) for x in self.minutes)):
            raise NewsRuleRefused("REFUSED: M3's release minutes are increasing epoch seconds")

    @classmethod
    def load(cls) -> "M3Spec":
        from extended import survey_parts as SP

        cal = SP.load_news()
        return cls(tuple(int(x) for x in cal.minutes), tuple(sorted(cal.coverage)))

    @classmethod
    def of(cls, news: Any) -> "M3Spec":
        """From a `survey_parts.NewsCalendar` (the tests' stand-ins)."""
        return cls(tuple(int(x) for x in news.minutes), tuple(sorted(news.coverage)))

    def wrap(self, draw: Any, *, unit: Any, dates: Sequence[str] | None, sizing: Any) -> "M3Draw":
        """`survey_replay.replay`'s hook: the account's draw under M3."""
        return M3Draw(draw, self, unit=unit, dates=dates, sizing=sizing)

    def publish(self, path: Any, draws: Sequence[Any], counts: dict | None = None) -> int:
        """`survey_replay.replay`'s hook after the path: `publish_m3`."""
        return publish_m3(path, draws, counts)

    def binds(self, day: str, entry_bar: float) -> bool:
        """Whether a release minute of trading day `day` falls at or after the entry (its fill bar's open, the bar
        ending at `entry_bar`), before the trading day's end."""
        from extended import survey_reading as RD

        a = RD.bar_ts(day, math.floor(float(entry_bar)) - 1)
        b = RD.bar_ts(day, T.DAY_SLOTS)
        k = bisect.bisect_left(self.minutes, a)
        return k < len(self.minutes) and self.minutes[k] < b


def check_m3(args: Mapping[str, Any]) -> M3Spec | None:
    """A job's `m3` key: None (absent) or an `M3Spec`, else refused."""
    m3 = args.get(M3_KEY)
    if m3 is None:
        return None
    if not isinstance(m3, M3Spec):
        raise NewsRuleRefused(f"REFUSED: the job's {M3_KEY!r} key is an M3Spec, got {type(m3).__name__}")
    return m3


_STATS = (("trades", None), ("intended_risk", "intended_risk"), ("intended_capped_risk", "intended_capped_risk"),
          ("realised_risk", "realised_risk"))


def _uncount(stats: Any, lt: Mapping[str, Any]) -> None:
    """A sized trade taken back out of the vendored draw's statistics (`three_way_baseline.RaceOver._uncount`'s)."""
    if stats is None or not hasattr(stats, "trades"):
        return
    stats.trades -= 1
    for name, key in _STATS[1:]:
        if lt.get(key) is not None:
            setattr(stats, name, getattr(stats, name) - float(lt[key]))
    stats.need_exits -= int(bool(lt.get("at_need")))
    stats.room_capped -= int(bool(lt.get("room_capped")))
    stats.at_cap -= int(bool(lt.get("at_cap")))


def _base(draw: Any) -> Any:
    seen = 0
    while hasattr(type(draw), "wrapped_draw"):
        draw = draw.wrapped_draw
        seen += 1
        if seen > 8:
            raise NewsRuleRefused("REFUSED: a draw wrapped more than eight deep")
    return draw


class M3Draw:
    """One account's draw under M3 (the module docstring): every attribute and call its inner draw's; on a call whose
    trade is sized at its account state's full maximum position and enters at or before a release minute of its
    trading day, the trade stands aside. `unit` the race's unit (its start and facts), `dates` the replay window's
    session dates (historical day h's date `dates[h]`), `sizing` the job's sizing (its headroom)."""

    #: `survey_replay.base_draw`'s duck-typed unwrap: no deciding module imports this one
    IS_M3_DRAW = True

    def __init__(self, inner: Any, spec: M3Spec, *, unit: Any, dates: Sequence[str], sizing: Any):
        if not isinstance(spec, M3Spec):
            raise NewsRuleRefused(f"REFUSED: M3 takes an M3Spec, got {type(spec).__name__}")
        if unit is None or dates is None:
            raise NewsRuleRefused("REFUSED: M3 reads each trade's entry and date: the race's unit and the window's dates")
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "_spec", spec)
        object.__setattr__(self, "_unit", unit)
        object.__setattr__(self, "_dates", list(dates))
        object.__setattr__(self, "_sizing", sizing)
        object.__setattr__(self, "m3_stood_aside", 0)

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "m3_stood_aside":
            object.__setattr__(self, name, value)
            return
        setattr(object.__getattribute__(self, "_inner"), name, value)

    @property
    def wrapped_draw(self) -> Any:
        return object.__getattribute__(self, "_inner")

    def binds(self, lt: Mapping[str, Any]) -> bool:
        """M3's decision on a sized trade (its ledger row): at its account state's full size and entering at or before
        a release minute of its trading day."""
        from extended import survey_reading as RD

        n = int(lt.get("contracts") or 0)
        if n <= 0:
            return False
        if n < RD.max_size_micros(lt, object.__getattribute__(self, "_sizing")):
            return False
        u = object.__getattribute__(self, "_unit")
        h, j = int(lt["historical_day"]), int(lt["trade_index"])
        f = u.facts.get((int(u.start) + h, j))
        if f is None:
            raise NewsRuleRefused(f"REFUSED: M3 finds no facts for the block day {int(u.start) + h}'s trade {j}")
        dates = object.__getattribute__(self, "_dates")
        if not 0 <= h < len(dates):
            raise NewsRuleRefused(f"REFUSED: M3's window has no date for historical day {h}")
        return object.__getattribute__(self, "_spec").binds(str(dates[h]), float(f.entry))

    def __call__(self, n: int, day: int, slot: int, cushion: Any, **kw: Any) -> Any:
        inner = object.__getattribute__(self, "_inner")
        out = inner(n, day, slot, cushion, **kw)
        if math.isnan(float(np.asarray(out, dtype=float).ravel()[0])):
            return out
        b = _base(inner)
        lt = getattr(b, "last_trade", None)
        if not isinstance(lt, dict) or lt.get("stood_aside") or not self.binds(lt):
            return out
        _uncount(getattr(b, "stats", None), lt)
        b.last_trade = {**lt, "u": None, "contracts": 0, "realised_risk": 0.0, "mae": 0.0, "stood_aside": True,
                        "stand_aside_reason": "m3", "m3_contracts": int(lt["contracts"])}
        object.__setattr__(self, "m3_stood_aside", self.m3_stood_aside + 1)
        return np.array([math.nan])


def m3_wrap(draw: Any, args: Mapping[str, Any], *, unit: Any, dates: Sequence[str] | None) -> Any:
    """The account's draw under M3 when the job carries the `m3` key, else unchanged (`M3Spec.wrap`)."""
    spec = check_m3(args)
    if spec is None:
        return draw
    return spec.wrap(draw, unit=unit, dates=dates, sizing=args["draws"]["sizing"])


#: the path's counts key of M3's stand-asides (`publish_m3`; `survey_reading.M3_COUNT`, held equal by a test)
M3_COUNT = "m3_stood_aside"


def publish_m3(path: Any, draws: Sequence[Any], counts: dict | None = None) -> int:
    """After a replay: M3's stand-asides of the path's every account draw, written onto the path itself (the attribute
    `M3_COUNT`, set past any frozen dataclass's guard; `m3_count` reads it) and into the counters channel's counts
    where the replay has them (`counts`, the published dict). Returns the count."""
    n = int(sum(int(getattr(d, M3_COUNT, 0)) for d in draws))
    try:
        object.__setattr__(path, M3_COUNT, n)
    except (AttributeError, TypeError) as e:
        raise NewsRuleRefused(f"REFUSED: M3's stand-asides cannot be written onto the path ({e})") from e
    if isinstance(counts, dict):
        counts[M3_COUNT] = n
    return n


def m3_count(path: Any) -> int | None:
    """A path's M3 stand-asides (`publish_m3`), None for a path read without M3."""
    v = getattr(path, M3_COUNT, None)
    return None if v is None else int(v)


# ------------------------------------------------------------------------------------------------ the job's keys


def with_keys(args: Mapping[str, Any], *, rule: NewsRule | None = None, m3: M3Spec | None = None,
              cap: int | None = None) -> dict[str, Any]:
    """A job's arguments with section 1's named keys set: the calendar's key (`rule.key`), M3 and the shared cap
    (`path.max_total_accounts`); every other key the same object."""
    out = dict(args)
    if rule is not None:
        if not isinstance(rule, NewsRule):
            raise NewsRuleRefused(f"REFUSED: the calendar key comes from a NewsRule, got {type(rule).__name__}")
        out[NEWS_KEY] = {"mode": rule.mode, "files": dict(rule.key["files"])}
    if m3 is not None:
        if not isinstance(m3, M3Spec):
            raise NewsRuleRefused(f"REFUSED: the {M3_KEY!r} key is an M3Spec, got {type(m3).__name__}")
        out[M3_KEY] = m3
    if cap is not None:
        out["path"] = {**dict(args["path"]), **{k: int(cap) for k in CAP_KEYS}}
    return out


def survey_baseline_job(job: Any, *, rule: NewsRule, m3: M3Spec, cap: int = SHARED_CAP) -> Any:
    """A registered baseline's job (`survey_reading.BaselineJob`) as its survey arm reads it: its arguments with
    section 1's three named keys set (`with_keys`: the shared cap, the calendar's key, M3), checked by the job-diff
    test against the registered arguments (`check_job_diff`); its sessions, blocks and facts the registered job's.
    **Not done here** (the hand-back): the blocks and facts rebuilt under the rule's calendar (the registered offers the
    rule removes, `registered_removals`, and those it adds) -- the job's schedule is the registered one until then."""
    import dataclasses

    args = with_keys(job.args, rule=rule, m3=m3, cap=cap)
    check_job_diff(job.args, args)
    return dataclasses.replace(job, args=args)


def _same(a: Any, b: Any) -> bool:
    if a is b:
        return True
    try:
        eq = a == b
        if isinstance(eq, (bool, np.bool_)):
            return bool(eq)
        return bool(np.all(eq))
    except Exception:  # noqa: BLE001 -- an uncomparable pair is a difference
        return False


def job_diff(a: Mapping[str, Any], b: Mapping[str, Any], *, deep: Sequence[str] = ("path", "draws")
             ) -> list[tuple[str, ...]]:
    """The keys two jobs' arguments differ in, as paths: a top-level key, or (`deep`) a key inside one of those
    mappings; an object compared by identity first, then by equality (an uncomparable pair differs)."""
    out: list[tuple[str, ...]] = []
    for k in sorted(set(a) | set(b), key=str):
        if k in deep and isinstance(a.get(k), Mapping) and isinstance(b.get(k), Mapping):
            for kk in sorted(set(a[k]) | set(b[k]), key=str):
                if kk not in a[k] or kk not in b[k] or not _same(a[k][kk], b[k][kk]):
                    out.append((str(k), str(kk)))
        elif k not in a or k not in b or not _same(a[k], b[k]):
            out.append((str(k),))
    return out


def check_job_diff(registered: Mapping[str, Any], survey: Mapping[str, Any],
                   admitted: Sequence[tuple[str, ...]] = NAMED_KEYS) -> list[tuple[str, ...]]:
    """The job-diff test (section 1): the survey arm's job equals its registered job key for key but the named keys;
    any other difference refuses. Returns the differing keys (each one of `admitted`)."""
    diff = job_diff(registered, survey)
    other = [k for k in diff if k not in set(map(tuple, admitted))]
    if other:
        raise NewsRuleRefused(f"REFUSED (the job-diff test): the survey job differs from the registered one in {other}, "
                              f"beyond the named keys {list(admitted)}")
    return diff


__all__ = ["TASK", "HOLD", "FLATTEN", "MODES", "STRESS_ARM", "NEWS_KEY", "M3_KEY", "CAP_KEYS", "SHARED_CAP",
           "NAMED_KEYS", "NewsRuleRefused", "calendar_files", "calendar_key", "NewsRule", "DayWindows",
           "route_context", "post_window_fill", "stress_key", "stress_world", "flatten_stress", "registered_removals", "M3Spec", "check_m3", "M3Draw",
           "m3_wrap", "M3_COUNT", "publish_m3", "m3_count", "with_keys", "survey_baseline_job", "job_diff", "check_job_diff"]

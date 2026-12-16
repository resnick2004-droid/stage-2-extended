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

**M3 passes the signal on (Q-304 item #6; E-422 (4); the draft's routing text: "one an account cannot take passes to
the next").** `M3Draw` wraps the account's **vendored** draw directly -- innermost, under A17's and the election's
wrappers (`survey_replay.replay`) -- and registers itself with the race router, so its `can_take` is the D-318 question
the router asks at the session's start (`shared_days.TradeRouter.begin_day`, `able`): the inner draw's own answer, and
then M3's test on the trade sized as the account would size it at that state (`TierSizedDraw._plain_size` at the
session's tier cap and room, the outer wrappers' risk and room cut already set on the draw); a trade M3 binds is
**not taken by that account**, so the router passes the signal to the next able account -- no stamp, no day and no
hold is spent on the bound account (counted `m3_passed_on`, and in `m3_stood_aside`, the count M3_COUNT publishes).
The call-time test stays as the belt (a state that moved between the session's start and the call; counted in
`m3_stood_aside` too). Where the router does not ask (`able` off, no states), only the call-time test acts, as before.

**The designs' common data voids on the baselines (Q-297b fix round 2; the red team's f-1, the lead's ruling:
symmetry).** A design's `p14` slot stands aside on every day the void calendar voids for an overnight reader that
does not read the 08:29 bar (`day_calendar.day_flags(..., reads_overnight=True, reads_0829=False)` under the
designs' walk rules, `triggers.JOURNEY`: a data-defect candidate, an early end of the bars, a scheduled close before
the walk's last bar, no bar at the walk's last stamp, H2's overnight voids). The registered baselines lose their rows
on those days by the same mechanism as the rule's removals (`baseline_voids`, `NewsRule.void_cut`; the naive coin
already reads this calendar through its day context). The voids only `rl3` reads (`TRIGGER_ONLY`: the previous day's
voids, the 08:29 bar) stay trigger-specific and never reach a baseline.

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
#: Q-297b fix round 2 (f-1): the void calendar's reading the baselines take -- (reads overnight, reads the 08:29 bar),
#: a `p14` slot's that reads overnight -- and the void reasons only a trigger reading the previous day or the 08:29 bar
#: (`rl3`) takes, never applied to a baseline
VOID_READS = (True, False)
TRIGGER_ONLY = ("no_0829_bar", "prior_day_void")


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

    def day_windows(self, day: Any) -> tuple[T.Window, ...]:
        """Every window the rule reads on `day`, sorted: the calendar's and the closed window (no BLS 07:35 window)."""
        return self.apply(T.DayContext(0, str(day)[:10])).all_windows()

    def registered_cut(self, trades: Any, *, latency: Mapping[str, int] | int = 0) -> tuple[Any, list[dict]]:
        """Q-297b part 3b: a registered baseline's trade table under the rule (`scripts/h4_rebaseline.py`
        `build_registered_bundle`'s hook, duck-typed): the rows `registered_removals` names taken out, the rest in their
        order (index reset), and the removed rows' dates and decision minutes (never a price)."""
        drop = registered_removals(trades, self, latency=latency)
        gone = set(drop)
        keep = [p for p in range(len(trades)) if p not in gone]
        kept = trades.iloc[keep].reset_index(drop=True)
        rows = [{"date": str(trades["date"].iloc[p])[:10],
                 "decision_slot_minutes": int(trades["decision_slot_minutes"].iloc[p])} for p in drop]
        return kept, rows

    def baseline_voids(self, cal_src: Any, days: Sequence[str]) -> dict[str, tuple[str, ...]]:
        """f-1: the designs' common data voids on `days` (`baseline_voids`; `h4_rebaseline.build_registered_bundle`'s
        hook, duck-typed)."""
        return baseline_voids(cal_src, days)

    def void_cut(self, trades: Any, voids: Mapping[str, Sequence[str]]) -> tuple[Any, list[dict]]:
        """f-1: a registered baseline's rows on a void day (`voids`, `baseline_voids`) taken out, the rest in their
        order (index reset), and each removed row's date, decision minute and the day's void reasons (never a price):
        the same mechanism as `registered_cut`."""
        drop = void_removals(trades, voids)
        gone = set(drop)
        kept = trades.iloc[[p for p in range(len(trades)) if p not in gone]].reset_index(drop=True)
        rows = [{"date": str(trades["date"].iloc[p])[:10],
                 "decision_slot_minutes": int(trades["decision_slot_minutes"].iloc[p]),
                 "void": tuple(voids[str(trades["date"].iloc[p])[:10]])} for p in drop]
        return kept, rows

    def row_keys(self, trades: Any) -> list[str]:
        """Each row's full identity (`_row_keys`), for the build's record of the rows the sigma drop took (f-6)."""
        return _row_keys(trades)

    def registered_additions(self, design: str, **build: Any) -> Any:
        """Q-297b fix round 1 (B-1): the offers this rule admits that a registered baseline's table lacks, by its own
        registered generator (`combined_additions.registered`; `h4_rebaseline.build_registered_bundle`'s hook, duck-typed,
        inside its search cut). The rule's removals are applied to them afterwards, as to the registered rows."""
        from extended import combined_additions as CA

        return CA.registered(design, **build)

    def baseline_facts(self, facts: Mapping[tuple[int, int], Any], dates: Sequence[str], *,
                       latency: Mapping[str, int] | int = 0) -> tuple[dict, int]:
        """Q-297b part 3b: a registered baseline's per-trade facts under the rule. `HOLD`: unchanged (the registered
        walks end no trade at a window: a position is held with its stop and target working), the same objects.
        `FLATTEN` (the stress): each trade's time limit cut at the first window that starts after its order went live
        (its decision plus the baseline's latency), as `triggers.rules_for` cuts a design's walk -- the window's
        flatten index, where that is before the trade's own limit -- and a historical breakeven exit whose move bar is
        no longer before the limit read as a flatten (`h4_rebaseline._build_facts_for_trades`' own guard). The race
        reads the limit; the historical kinds and gross ticks (the as-walked arm, beside) are otherwise kept.
        Returns (facts, how many limits were cut)."""
        import dataclasses

        if self.mode == HOLD:
            return dict(facts), 0
        lat = int(latency) if not isinstance(latency, Mapping) else 0
        out, cut = {}, 0
        for key, f in facts.items():
            wins = self.day_windows(dates[int(key[0])])
            live = int(f.decision) + lat
            nxt = next((w for w in wins if w.first > live), None)
            if nxt is None or int(nxt.flatten_index) >= int(f.limit):
                out[key] = f
                continue
            lim = int(nxt.flatten_index)
            if lim < int(f.entry):
                raise NewsRuleRefused(f"REFUSED: trade {key} fills after a window that started once it was live "
                                      "(the rule removes it: registered_cut first)")
            kinds = {R: ("f" if k == "b" and (f.be_open is None or int(f.be_open) >= lim) else k)
                     for R, k in f.kinds.items()}
            out[key] = dataclasses.replace(f, limit=lim, kinds=kinds)
            cut += 1
        return out, cut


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
    hook = getattr(runner, "prepared_hook", None)      # Q-304 #13: the combined runner's regime scale
    if hook is not None:
        prep = hook(prep)
    prep = dataclasses.replace(prep, args=with_keys(prep.args, rule=rule, m3=m3))
    starts = RD.starts_of(prep.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    arm, _pos, news = RD.design_arm(prep, starts, seeds, world=sw, protocol=protocol,
                                    intention=getattr(runner, "realised_intention", "capped"))
    return {"arm": stress_key(STRESS_ARM), "starts": tuple(s.date for s in starts), "seeds": seeds,
            "values": arm, "news": news, "deciding": False, "calendar": dict(rule.key)}


# ------------------------------------------------------------------------------------------------ the registered baselines


def registered_removals(trades: Any, rule: NewsRule, *, latency: Mapping[str, int] | int = 0) -> list[int]:
    """The rows of a registered baseline's trade table (`resolved_coin.cell_trades`' schema: `date`, `entry_t` the fill
    bar's end, `decision_slot_minutes`) the rule removes: an order going live inside a window (its decision plus the
    baseline's registered latency), a fill bar stamped inside one, or a window between the two (a market order's
    stretch ends at a window: it never fills after it) -- no entry inside any window. Positions are held
    (the registered walks end no trade at a window). The offers the registered calendar removed and the rule admits
    are added apart (`NewsRule.registered_additions`, Q-297b fix round 1's B-1): only what the rule removes here."""
    lat = int(latency) if not isinstance(latency, Mapping) else None
    out = []
    for p in range(len(trades)):
        d = str(trades["date"].iloc[p])[:10]
        wins = rule.day_windows(d)
        live = int(trades["decision_slot_minutes"].iloc[p]) + (lat if lat is not None else 0)
        stamp = int(round(float(trades["entry_t"].iloc[p]))) - 1
        # Q-297b part 3b: a window anywhere from the order's live minute to its fill bar's stamp -- live inside it, the
        # fill inside it, or a market order going live before it and filling only after it (its stretch ends there)
        if any(w.contains(live) or w.contains(stamp) or live < int(w.first) <= stamp for w in wins):
            out.append(p)
    return out



def baseline_voids(cal_src: Any, days: Sequence[str], *, rules: Any = T.JOURNEY, market: str = "NQ"
                   ) -> dict[str, tuple[str, ...]]:
    """f-1 (the module docstring): {day: its void reasons} for every day of `days` a design's overnight-reading `p14`
    slot is voided on (`day_calendar.day_flags` at `VOID_READS`, the designs' walk rules); days with no void are left
    out. A trigger-only reason (`TRIGGER_ONLY`) refuses; a held-out or confirmation-window day refuses in the calendar."""
    from extended import day_calendar as DC

    ro, r0829 = VOID_READS
    out: dict[str, tuple[str, ...]] = {}
    for d in days:
        day = str(d)[:10]
        f = DC.day_flags(cal_src, market, date.fromisoformat(day), reads_overnight=ro, reads_0829=r0829, rules=rules)
        why = tuple(str(x) for x in f.void)
        bad = [x for x in why if x.split(":")[0] in TRIGGER_ONLY]
        if bad:
            raise NewsRuleRefused(f"REFUSED (f-1): {day}'s void reasons {bad} are a trigger's own, never a baseline's")
        if why:
            out[day] = why
    return out


def void_removals(trades: Any, voids: Mapping[str, Sequence[str]]) -> list[int]:
    """f-1: the rows of a registered baseline's table on a void day (`baseline_voids`), by position."""
    if not len(trades) or not voids:
        return []
    on = {str(d)[:10] for d in voids}
    return [p for p in range(len(trades)) if str(trades["date"].iloc[p])[:10] in on]


def _row_keys(trades: Any) -> list[str]:
    """Each row's identity: its every column, as one CSV line (floats at full precision)."""
    if not len(trades):
        return []
    return trades.to_csv(index=False, header=False, float_format="%.17g").splitlines()


def _facts_in_order(trades: Any, facts: Mapping[tuple[int, int], Any], dates: Sequence[str]) -> list[tuple]:
    """The facts' keys in the kept table's order (`h4_rebaseline._build_facts_for_trades` keys (day index, j) in it),
    each checked against its row's date, decision and fill."""
    keys = sorted(facts)
    if len(keys) != len(trades):
        raise NewsRuleRefused(f"REFUSED: {len(trades)} kept trades against {len(facts)} facts")
    idx = {str(d)[:10]: i for i, d in enumerate(dates)}
    for p, k in enumerate(keys):
        d = str(trades["date"].iloc[p])[:10]
        f = facts[k]
        if idx[d] != int(k[0]) or int(f.decision) != int(trades["decision_slot_minutes"].iloc[p]) \
                or int(f.entry) != int(round(float(trades["entry_t"].iloc[p]))):
            raise NewsRuleRefused(f"REFUSED: trade {p} ({d}) does not match its facts {k}")
    return keys


def check_rule_bundle(house: tuple[Any, Mapping], ruled: tuple[Any, Mapping], rule: NewsRule, dates: Sequence[str], *,
                      latency: Mapping[str, int] | int = 0, additions: Any = None, dropped: Sequence[str] = (),
                      voids: Mapping[str, Sequence[str]] | None = None) -> list[str]:
    """Q-297b part 3b and fix rounds 1 (B-1) and 2 (f-1, f-5, f-6): a registered baseline's (kept trades, facts) under
    the rule against the house's -- **the house's rows less the rule's removals less the void removals, plus exactly
    the admitted additions** (an addition on a void day removed too): every house row the rule keeps and on no void day
    (`voids`, `baseline_voids`; None: no void day) kept with its facts (but for the limits `baseline_facts` cuts under
    the flatten stress), **in the house's order** (an in-order subsequence of the ruled table, f-5); no row on a void
    day; every other row one of `additions` (the registered generator's, `combined_additions`) that the rule admits;
    every admitted addition present unless the sigma drop took **that very row** (`dropped`: the build's
    `rule_sigma_dropped_rows`, each a full row's key, `_row_keys`; f-6). The problems found (none: it holds). The
    lead's heavy identity reads it on the real bundles (`scripts/combined_baseline_identity.py`)."""
    from collections import Counter

    ht, hf = house
    rt, rf = ruled
    probs: list[str] = []
    cols = list(ht.columns)
    if list(rt.columns) != cols:
        return ["the ruled table's columns are not the house's"]
    if any(not isinstance(x, str) for x in dropped):
        return ["the sigma drop's rows are given by their full row keys (f-6), not by date and decision minute"]
    voids = dict(voids or {})
    gone = set(registered_removals(ht, rule, latency=latency)) | set(void_removals(ht, voids))
    h_rows = _row_keys(ht)
    h_keep = [r for p, r in enumerate(h_rows) if p not in gone]
    r_rows = _row_keys(rt)
    add = additions if additions is not None else ht.iloc[0:0]
    if len(add) and list(add.columns) != cols:
        return ["the additions' columns are not the house's"]
    a_gone = (set(registered_removals(add, rule, latency=latency)) | set(void_removals(add, voids))) if len(add) \
        else set()
    a_rows = _row_keys(add)
    a_keep = Counter(r for p, r in enumerate(a_rows) if p not in a_gone)
    on_void = len(void_removals(rt, voids))
    if on_void:
        probs.append(f"{on_void} rows remain on a void day (f-1)")
    hk = Counter(h_keep)
    rc = Counter(r_rows)
    from_house = rc & hk
    if from_house != hk:
        probs.append(f"{sum((hk - rc).values())} house rows the rule and the voids do not remove are missing")
    else:
        j = 0                                           # f-5: the kept house rows, in the house's order
        for r in r_rows:
            if j < len(h_keep) and r == h_keep[j]:
                j += 1
        if j != len(h_keep):
            probs.append("the kept house rows are not in the house's order (f-5)")
    extra = rc - hk
    unknown = extra - a_keep
    if unknown and not on_void:
        probs.append(f"{sum(unknown.values())} rows are neither the house's nor an admitted addition")
    missing = a_keep - extra
    if missing:
        left = missing - Counter(dropped)               # f-6: excused only by the very row the sigma drop took
        if left:
            probs.append(f"{sum(left.values())} admitted additions are missing (not taken by the sigma drop)")
    if probs:
        return probs
    # the facts: every house row's the house's (the stress's limits cut), every addition's its own row's
    keys = _facts_in_order(rt, rf, dates)
    h_keys = _facts_in_order(ht, hf, dates)
    h_fact: dict[str, list] = {}
    for p, k in enumerate(h_keys):
        h_fact.setdefault(h_rows[p], []).append(hf[k])
    want = {}
    for p, k in enumerate(keys):
        lst = h_fact.get(r_rows[p])
        if lst:
            want[k] = lst.pop(0)
    want, _ = rule.baseline_facts(want, dates, latency=latency)
    for k, f in want.items():
        if f != rf[k]:
            probs.append(f"facts {k} differ from the house's under the rule")
    return probs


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
        object.__setattr__(self, "m3_passed_on", 0)
        #: E-430: the lane's stand-aside rows (`survey_route.AccountingDraw` sets the list when the lane keeps them):
        #: one row a pass at routing, the shape of `AccountingDraw._event`'s, reason "m3"
        object.__setattr__(self, "m3_events", None)
        router, key = getattr(inner, "router", None), getattr(inner, "key", None)
        register = getattr(router, "register", None)
        if register is not None and key is not None:
            register(key, self)              # Q-304 #6: the router asks this `can_take` (an outer wrapper may re-register)

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        if name in ("m3_stood_aside", "m3_passed_on", "m3_events"):
            object.__setattr__(self, name, value)
            return
        setattr(object.__getattribute__(self, "_inner"), name, value)

    def sized_at(self, h: int, j: int, balance: float, floor: float) -> dict | None:
        """Q-304 #6: trade `j` of historical day `h` sized as the account would size it at the session's start
        (`balance`, `floor`): the vendored draw's own `_plain_size` at its tier cap for `balance` and the room
        `balance - floor` -- {"historical_day", "trade_index", "contracts", "cap_micros"} -- or None where the draw
        sizes no whole contracts (a fixed-risk draw states no maximum) or takes no trade."""
        b = _base(object.__getattribute__(self, "_inner"))
        plain = getattr(b, "_plain_size", None)
        rule = getattr(b, "rule", None)
        if plain is None or rule is None or getattr(b, "_rpc", None) is None:
            return None
        cap = rule.cap_micros(b.kind, float(balance))
        s, _why = plain(int(h), int(j), float(balance) - float(floor), cap)
        if s is None or s.get("contracts") is None:
            return None
        return {"historical_day": int(h), "trade_index": int(j), "contracts": int(s["contracts"]),
                "cap_micros": s["cap_micros"]}

    def can_take(self, h: int, j: int, balance: float, floor: float) -> bool:
        """Q-304 #6: the inner draw's D-318 answer, and M3's test on the trade as sized at this state: a trade M3
        binds is passed on to the next able account (the class docstring's routing)."""
        inner = object.__getattribute__(self, "_inner")
        if not bool(inner.can_take(h, j, balance, floor)):
            return False
        lt = self.sized_at(h, j, balance, floor)
        if lt is None or not self.binds(lt):
            return True
        object.__setattr__(self, "m3_passed_on", self.m3_passed_on + 1)
        object.__setattr__(self, "m3_stood_aside", self.m3_stood_aside + 1)
        ev = object.__getattribute__(self, "m3_events")
        if ev is not None:                               # E-430: the pass kept as a stand-aside row
            key = getattr(inner, "key", None)
            ev.append({"acct": tuple(key) if isinstance(key, (tuple, list)) else key,
                       "kind": str(getattr(inner, "kind", "")), "h": int(h), "j": int(j), "reason": "m3"})
        return False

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
#: Q-304 #6: the path's count of M3's stand-asides taken at routing (the signal passed on to the next able account)
M3_PASSED = "m3_passed_on"


def publish_m3(path: Any, draws: Sequence[Any], counts: dict | None = None) -> int:
    """After a replay: M3's stand-asides of the path's every account draw, written onto the path itself (the attribute
    `M3_COUNT`, set past any frozen dataclass's guard; `m3_count` reads it) and into the counters channel's counts
    where the replay has them (`counts`, the published dict). Returns the count."""
    n = int(sum(int(getattr(d, M3_COUNT, 0)) for d in draws))
    passed = int(sum(int(getattr(d, M3_PASSED, 0)) for d in draws))     # Q-304 #6: of them, passed on at routing
    try:
        object.__setattr__(path, M3_COUNT, n)
        object.__setattr__(path, M3_PASSED, passed)
    except (AttributeError, TypeError) as e:
        raise NewsRuleRefused(f"REFUSED: M3's stand-asides cannot be written onto the path ({e})") from e
    if isinstance(counts, dict):
        counts[M3_COUNT] = n
        counts[M3_PASSED] = passed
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


def survey_baseline_job(job: Any, *, rule: NewsRule, m3: M3Spec | None, cap: int = SHARED_CAP) -> Any:
    """A registered baseline's job (`survey_reading.BaselineJob`) as its survey arm reads it: its arguments with
    section 1's three named keys set (`with_keys`: the shared cap, the calendar's key, M3), checked by the job-diff
    test against the registered arguments (`check_job_diff`); its sessions, blocks and facts the job's own -- the
    rule's when `job` is `rule_baseline_job`'s (a bundle built under the rule), the registered ones otherwise."""
    import dataclasses

    args = with_keys(job.args, rule=rule, m3=m3, cap=cap)
    check_job_diff(job.args, args)
    return dataclasses.replace(job, args=args)


def bundle_rule_mode(bundle: Any) -> str | None:
    """The rule's mode a baseline bundle (`h4_rebaseline.BaselineBundle`) was built under, None for the house's."""
    k = (getattr(bundle, "meta", None) or {}).get(NEWS_KEY)
    return None if k is None else str(k["mode"])


def rule_baseline_job(bundle: Any, *, rule: NewsRule, m3: M3Spec | None = None, cap: int = SHARED_CAP) -> Any:
    """Q-297b part 3b: a baseline's survey job from its bundle built under `rule`
    (`h4_rebaseline.build_rule_bundle(name, news_rule=rule)`: the registered tables less `registered_removals` plus the admitted additions (B-1), the blocks and
    facts rebuilt on what is left, the stress's limits cut at the windows; the naive coin's offers under the rule's day
    context) -- its arguments with section 1's named keys (`survey_baseline_job`), refused unless the bundle was built
    under this very rule (its calendar key)."""
    from extended import survey_reading as RD

    if not isinstance(rule, NewsRule):
        raise NewsRuleRefused(f"REFUSED: a baseline's survey job is built under a NewsRule, got {type(rule).__name__}")
    k = (getattr(bundle, "meta", None) or {}).get(NEWS_KEY)
    if k is None or k != {"mode": rule.mode, "files": dict(rule.key["files"])}:
        raise NewsRuleRefused(f"REFUSED: baseline {getattr(bundle, 'name', '?')}'s bundle was not built under this "
                              f"rule ({rule.mode}): build_rule_bundle(name, news_rule=rule)")
    job = RD.BaselineJob(str(bundle.name), tuple(str(d) for d in bundle.dates), list(bundle.blocks),
                         dict(bundle.args), dict(bundle.facts))
    return survey_baseline_job(job, rule=rule, m3=m3, cap=cap)


def baseline_flatten_stress(job: Any, protocol: Any, *, world: Any, rule: NewsRule) -> dict[str, Any]:
    """Q-297b part 3b (item 12 for the baselines; section 6 (b)): a baseline's arm under the flatten stress -- `job`
    `rule_baseline_job`'s from the bundle built under `rule` (`FLATTEN`) -- through the baseline mode's race
    (`survey_reading.baseline_arm`, its major-news count on every path) on the protocol's starts and seeds, returned
    under its own arm name (`STRESS_ARM`), **beside only**: nothing here ranks, keeps or refuses anything. The coin
    field is the deciding reading's (paired); the arm's name keys it apart."""
    from extended import survey_reading as RD

    if not isinstance(rule, NewsRule) or rule.mode != FLATTEN:
        raise NewsRuleRefused("REFUSED (item 12): the baselines' flatten stress reads the rule of mode 'flatten'")
    if (job.args.get(NEWS_KEY) or {}).get("mode") != FLATTEN:
        raise NewsRuleRefused(f"REFUSED (item 12): baseline {job.name}'s job is not the flatten stress's "
                              "(rule_baseline_job on a bundle built under it)")
    RD.check_protocol(protocol)
    starts = RD.starts_of(job.dates, protocol)
    seeds = tuple(int(c) for c in protocol.seeds)
    news: dict = {}
    arm = RD.baseline_arm(job, starts, seeds, world=world, news_out=news)
    return {"arm": stress_key(STRESS_ARM), "baseline": job.name, "starts": tuple(s.date for s in starts),
            "seeds": seeds, "values": arm, "news": news, "deciding": False, "calendar": dict(job.args[NEWS_KEY])}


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
           "route_context", "post_window_fill", "stress_key", "stress_world", "flatten_stress", "registered_removals",
           "VOID_READS", "TRIGGER_ONLY", "baseline_voids", "void_removals", "M3Spec", "check_m3", "M3Draw",
           "m3_wrap", "M3_COUNT", "M3_PASSED", "publish_m3", "m3_count", "with_keys", "survey_baseline_job", "bundle_rule_mode", "rule_baseline_job",
           "baseline_flatten_stress", "check_rule_bundle", "job_diff", "check_job_diff"]

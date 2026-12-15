"""Q-281 (the operator, 2026-12-07): **the supply probe** -- under the operator's account rules, how many trades a day do
five accounts actually get, and how often does an account sit idle, and why. An exploratory reading on the **search
years only** (2020-01-02 to 2023-12-29), deciding nothing; it draws no randomness (no redraw: every side is the
trigger's own), so it takes no seed.

    from extended import supply_probe as SP
    SP.check_days(hist.days)                                   # refuses any session from 2024-01-02 on
    trig = SP.triggers()                                       # P-14 at L = 5, market; RL3 `pd`, cutoff 14:30 CT
    groups = SP.day_groups(hist, i, trig, ctxs, sessions, stops, schedule="ny_am_pm", mix="p14")
    day = SP.pack_day(groups, hist, i, ctxs, rr=1.0, side_of=SP.trigger_side_of(trig))
    tally = SP.Tally(); tally.add(day, routed)                 # per-day counts; `SP.summarise` -> the file's rows

**Nothing here is new trade logic.** The offers are the trigger library's (`extended.triggers`: `P14Breakout` at the
reference L = 5 with a market entry, `RL3Tickets` latency-free), admitted by `triggers.admit` (the calendar, the
news / BLS / closed windows, the overnight guard) and executed by `triggers.execute` (the walker's fill and walk,
`triggers.JOURNEY`: the bracket, the window flatten, the 15:10 CT flatten); each side is the trigger's own
(`trigger_sides`: P-14 `with_breakout`, RL3 `fade` -- F-13's draft's declared side rules); the stop is the survey
route's S1 rule (`survey_route.stop_on`: k times the session's trailing range, whole ticks half up, standing aside
outside the caps); the account is the base routing's (`router.Router`, `longest_waiting`, Stage 2 D-429), whose user
book refuses two positions held at once. **The packing** (`pack_day`) is `components.schedule_day`'s chain -- groups in
order of live slot, one at a time across the accounts, the firm busy while an entry order works (`order`), a position
is open (`position`) and for five minutes after its exit (`gap`), a same-bar tie booked as the worse walked trade and
busy to the later exit -- with two changes only, both the operator's: **the side is the trigger's** (`side_of`, not
the coin), and **one trade per account per day** (`accounts`, default 5: once every account has traded, a later offer
is `accounts_full`). `tests/test_supply_probe.py` holds the packing equal to `schedule_day`'s trade for trade under the
coin with the cap open, and to its first five trades with the cap at 5.

**The operator's rules** (Q-281's brief, 2026-12-07), and where each is enforced:

* at most five accounts live, evaluations and funded together -- `ACCOUNTS`;
* one trade per account per day -- the cap in `pack_day`; the router gives each of a day's at most five trades to an
  account that has not traded that day (`longest_waiting` picks the account whose last trade ended longest ago, and
  every account that traded today ended later than every one that did not);
* no two positions open at once across accounts; five minutes flat between trades -- the chain (`GAP_MINUTES` is
  `triggers.GAP_MINUTES`); the router's book refuses any overlap;
* no entry inside Topstep's Tier 1 window or within +-5 minutes of any scheduled release -- the news rule, read two
  ways (`READINGS`):
  - **`operator`, the primary reading (the operator's ruling, E-372 (6), recorded as E-374 (4)):** a `news` window
    over the bars stamped `NEWS_BEFORE` minutes before to `NEWS_AFTER` after every scheduled release (BLS 08:30 ET
    days, BEA's GDP releases, the FOMC statement, the FOMC minutes), and Topstep's Tier 1 windows (help centre article
    13613539, the record `tier1_news_window_bounds` by its loader, `tier1_bounds`: CPI, NFP and PPI at 07:30 CT;
    the FOMC rate decision and press conference on scheduled statement days), and **nothing else**: no BLS-day window
    to 07:35, no 08:30-08:59 closed window, no FOMC day out whole (`OperatorContext`). Entries only: an order going
    live inside a window is refused and a working order does not fill inside one (13613539: "Pending orders ... will
    not fill during the 10-minute window"), but **a position open at a window's start is held** (13613539: positions
    held from before the window "may keep them open and manage them through" it) -- `execute_held` walks each working
    stretch the library cuts to the base walk's end;
  - **`library`, the second reading for comparison:** the trigger library's rules as they stand (`triggers.admit`,
    `triggers.execute`: the BLS-day window to 07:35, the closed window, FOMC days out whole, a position open at a
    window's start closed there, E-223 M-4) with the +-5 windows around BLS 08:30 ET, BEA GDP and the FOMC minutes.

**The schedules** (`SCHEDULES`, the practice round's three): NY AM only; NY AM and NY PM; all five sessions (lever
table T2, `lever_space.session_windows` on each date). An offer belongs to a schedule when its order goes live inside
one of its sessions. **The configurations** (`configs`): 3 schedules x 2 brackets x 2 mixes x 2 news readings = 24.
**The source mixes** (`MIXES`): P-14 alone in every session of the schedule (`p14`); and P-14
with RL3's tickets in NY AM (`p14_rl3`; RL3 is NY AM's only, F-13's draft T1). **The bracket** (`W_READINGS`): k at
the midpoint of S1's range at its declared share (`s1_range.load_range`, each session's [k_lo, k_hi]; NY AM and NY PM
take NY's), w = 1 the reference and w = 2 the second reading.

**Why an account sits idle** (`IDLE_REASONS`). On a day with n trades, 5 - n account-days are idle. The day's offer
groups not traded each carry one reason (`category`): `day_out` (an FOMC statement day or a calendar void), `news` (a
+-5 or Tier 1 window), `bls` (a BLS day's window to 07:35 CT; library reading), `closed` (08:30-08:59 CT, every day;
library reading), `stand_aside` (no stop
inside the caps that day), `order`, `position`, `gap` (the chain's state at its live minute), `unfilled` (placed, never
filled), `other` (a source's own void, an order with no working stretch left), and `accounts_full` (every account has
traded). **The rule, declared:** the idle account-days b = min(5 - n, u) that the day's u untaken groups (all but
`accounts_full`, which never meets an idle account) could have filled are shared among their reasons in proportion to
the groups' counts; the rest, 5 - n - b, is `no_offer`. So `no_offer` is supply alone -- account-days no offer of the
day could have reached under any one rule relaxed -- and the reasons beside it say which rule stood in the way.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field, fields, replace
from datetime import date, datetime
from typing import Any, Callable, Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo

import numpy as np

from extended import components as C
from extended import tier1_window as TW
from extended import trigger_sides as TS
from extended import triggers as T
from extended import walker as W

TASK = "Q-281"
RESULT = "supply_probe"
SCRIPT = "scripts/supply_probe.py"
FIRM = "topstep"
#: the search years (E-208): every day read lies inside them; any session from 2024-01-02 on is refused
SEARCH_START, SEARCH_END = date(2020, 1, 2), date(2023, 12, 29)
HELD_OUT_START = date(2024, 1, 2)
#: the operator's rules (Q-281's brief)
ACCOUNTS = 5
ACCOUNT_IDS = tuple(f"acct{k}" for k in range(1, ACCOUNTS + 1))
GAP_MINUTES = T.GAP_MINUTES
NEWS_BEFORE, NEWS_AFTER = 5, 5
#: the news rule's two readings (the docstring): the operator's ruling first, the library's for comparison
READINGS = ("operator", "library")
#: Topstep's Tier 1 window (help centre 13613539), read from the record as it stands on master f203e48
TIER1_KEY = "tier1_news_window_bounds"
TIER1_ARTICLE = "13613539"
#: the practice round's three schedules (lever table T2's sessions)
SCHEDULES: dict[str, tuple[str, ...]] = {
    "ny_am": ("ny_am",),
    "ny_am_pm": ("ny_am", "ny_pm"),
    "all_five": ("evening", "asia", "london", "ny_am", "ny_pm"),
}
#: the sources each mix offers, and the sessions RL3 may offer in (F-13's draft T1: NY AM only)
MIXES: dict[str, tuple[str, ...]] = {"p14": ("p14",), "p14_rl3": ("p14", "rl3")}
RL3_SESSIONS = ("ny_am",)
#: RL3's draft base cell as F-13's draft fixes it (level kind `pd`, cutoff 14:30 CT); the declared side rules
RL3_KIND = "pd"
RL3_CUTOFF = W.slot(14, 30)
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
#: the bracket readings: w = 1 (the reference) and w = 2; k at the midpoint of S1's range per session
W_READINGS = (1.0, 2.0)
#: S1's session for each lever-table session (`s1_range.LEVER_SESSIONS`, restated here and held equal by a test)
S1_SESSION = {"evening": "evening", "asia": "asia", "london": "london", "ny_am": "ny", "ny_pm": "ny"}
#: the reasons an offer group is not traded, and the idle reasons (the docstring)
CATEGORIES = ("day_out", "news", "bls", "closed", "stand_aside", "order", "position", "gap", "unfilled", "other",
              "accounts_full")
IDLE_REASONS = ("no_offer",) + tuple(c for c in CATEGORIES if c != "accounts_full")
_ADMIT = {"fomc": "day_out", "calendar": "day_out", "news": "news", "unscheduled": "news", "bls": "bls",
          "closed": "closed"}
CHICAGO = ZoneInfo("America/Chicago")
NEW_YORK = ZoneInfo("America/New_York")


class SupplyRefused(ValueError):
    """A day or an input this probe cannot stand behind (a held-out day, a day whose bars end early unvoided)."""


class HeldOutRefused(SupplyRefused):
    """A session from 2024-01-02 on: the probe reads the search years only."""


# ------------------------------------------------------------------------------------------------ the span


def _day(x: Any) -> date:
    return x if isinstance(x, date) and not isinstance(x, datetime) else date.fromisoformat(str(x)[:10])


def check_span(start: Any, end: Any) -> tuple[date, date]:
    """(start, end) as dates inside the search years; a span reaching 2024-01-02 or later is refused."""
    s, e = _day(start), _day(end)
    if e >= HELD_OUT_START or s >= HELD_OUT_START:
        raise HeldOutRefused(f"REFUSED ({TASK}): the span {s} to {e} reaches the held-out years (from "
                             f"{HELD_OUT_START}); the probe reads {SEARCH_START} to {SEARCH_END} only")
    if s < SEARCH_START or e > SEARCH_END or s > e:
        raise SupplyRefused(f"REFUSED ({TASK}): the span {s} to {e} is not inside {SEARCH_START} to {SEARCH_END}")
    return s, e


def check_days(days: Iterable[Any]) -> None:
    """Refuse any session from 2024-01-02 on (and any before the search years)."""
    ds = sorted(_day(d) for d in days)
    late = [d for d in ds if d >= HELD_OUT_START]
    if late:
        raise HeldOutRefused(f"REFUSED ({TASK}): {len(late)} sessions from {late[0]} on are held-out years; the probe "
                             f"reads {SEARCH_START} to {SEARCH_END} only")
    if ds and ds[0] < SEARCH_START:
        raise SupplyRefused(f"REFUSED ({TASK}): a session {ds[0]} before the search years")


# ------------------------------------------------------------------------------------------------ the inputs


def triggers() -> dict[str, Any]:
    """The two sources: P-14's breakout at the reference L, market; RL3's `pd` tickets, cutoff 14:30 CT."""
    return {"p14": T.P14Breakout(latency=T.REFERENCE_L, entry=T.MARKET),
            "rl3": T.RL3Tickets(RL3_KIND, RL3_CUTOFF)}


def side_rule(trigger: Any, source: str) -> Any:
    rule = SIDE_RULES[source]
    return {n: rule for n in TS.rl3_names(trigger)} if source == "rl3" else rule


def trigger_side_of(trigs: Mapping[str, Any]) -> Callable[[str, T.Offer], int]:
    """The side of an offer: its own trigger's, under the declared side rules (`trigger_sides.trigger_side`)."""
    rules = {s: side_rule(t, s) for s, t in trigs.items()}

    def side_of(source: str, offer: T.Offer) -> int:
        return int(TS.trigger_side(trigs[source], rules[source], offer).side)

    return side_of


def k_reference(by_session: Mapping[str, tuple[float, float]]) -> dict[str, float]:
    """k per S1 session at the midpoint of its range [k_lo, k_hi] (`s1_range.load_range`'s `by_session`)."""
    out = {}
    for s, (lo, hi) in by_session.items():
        if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi):
            raise SupplyRefused(f"REFUSED ({TASK}): S1's range for {s} is [{lo}, {hi}]")
        out[s] = (float(lo) + float(hi)) / 2.0
    return out


def caps_alone(caps: Mapping[str, Any]) -> dict[str, Any]:
    """S1's caps with the band set to the caps themselves (`survey_route.at_caps`'s convention): the probe sets no
    dollar risk, so no design band (S3, S4) narrows the stop."""
    return {**caps, "band_lo_ticks": int(caps["floor_ticks"]), "band_hi_ticks": int(caps["cap_ticks"])}


def _ct_slot(d: date, hhmm: str, zone: ZoneInfo) -> int:
    hh, mm = (int(x) for x in str(hhmm).split(":"))
    t = datetime(d.year, d.month, d.day, hh, mm, tzinfo=zone).astimezone(CHICAGO)
    return W.slot(t.hour, t.minute)


@dataclass(frozen=True)
class NewsCalendar:
    """The scheduled releases: trading day -> ((slot, source), ...), slots on the trading-day clock (CT)."""

    releases: Mapping[date, tuple[tuple[int, str], ...]]

    def windows_on(self, d: Any) -> tuple[T.Window, ...]:
        return news_windows(self.releases.get(_day(d), ()))


def news_windows(releases: Iterable[tuple]) -> tuple[T.Window, ...]:
    """A `news` window over the bars stamped `before` minutes before to `after` minutes after each release, given as
    (slot, source) -- `NEWS_BEFORE` and `NEWS_AFTER` -- or (slot, source, before, after)."""
    out = set()
    for r in releases:
        s, src = int(r[0]), str(r[1])
        b, a = (int(r[2]), int(r[3])) if len(r) > 2 else (NEWS_BEFORE, NEWS_AFTER)
        out.add((s, src, b, a))
    return tuple(T.release_window(s, b, a, src, "news") for s, src, b, a in sorted(out))


def news_calendar(*, bls: Iterable[Any], gdp: Iterable[Mapping[str, str]], minutes: Iterable[Mapping[str, str]]
                  ) -> NewsCalendar:
    """The releases inside the search years: every BLS 08:30 ET release day (`day_calendar.Sources.bls`, Stage 2's
    vendored calendar), BEA's GDP releases (`config/calendar_bea_gdp_releases.csv`, its `time_et`) and the FOMC
    minutes (`config/calendar_fomc_minutes.csv`, its `time_et`), each converted to CT on its own date."""
    by: dict[date, set[tuple[int, str]]] = {}

    def add(d: date, hhmm_et: str, src: str) -> None:
        if SEARCH_START <= d <= SEARCH_END:
            by.setdefault(d, set()).add((_ct_slot(d, hhmm_et, NEW_YORK), src))

    for d in bls:
        add(_day(d), "08:30", "bls_0830")
    for r in gdp:
        add(_day(r["release_date"]), r["time_et"], "bea_gdp")
    for r in minutes:
        add(_day(r["release_date"]), r["time_et"], "fomc_minutes")
    return NewsCalendar({d: tuple(sorted(v)) for d, v in by.items()})


#: the Tier 1 events this probe places, each by its name as the record's schedule table holds it (13613539)
TIER1_EVENTS: dict[str, str] = {"cpi": "Consumer Price Index (CPI)",
                                "nfp": "Non Farm Payroll (NFP/Unemployment Rate)",
                                "ppi": "Producer Price Index (PPI)",
                                "fomc_decision": "FOMC rate decision",
                                "fomc_press": "FOMC press conference"}


def tier1_bounds(entry: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Topstep's Tier 1 window from the record `tier1_news_window_bounds` (13613539) through its loader
    `extended.tier1_window.load` (status `changed`, adopted by the lead's rows it names; `entry` a record entry of the
    same shape, the tests' planted defects): the minutes before and after, and the CT announcement times of CPI, NFP,
    PPI, the FOMC rate decision and the FOMC press conference (`TIER1_EVENTS`, by the record's names) as trading-day
    slots. Refuses an event missing from the record, CPI / NFP / PPI at different times (the BLS-day superset places
    one window), or an entry that no longer cites 13613539."""
    w = TW.load(entry)
    if TIER1_ARTICLE not in str(w.article_id):
        raise SupplyRefused(f"REFUSED ({TASK}): {TIER1_KEY} no longer cites {TIER1_ARTICLE}")
    by = {ev.name: ev for ev in w.events}
    missing = sorted(n for n in TIER1_EVENTS.values() if n not in by)
    if missing:
        raise SupplyRefused(f"REFUSED ({TASK}): {TIER1_KEY} has no event {missing}")
    at = {k: W.slot(*divmod(by[n].announcement_min, 60)) for k, n in TIER1_EVENTS.items()}
    if len({at["cpi"], at["nfp"], at["ppi"]}) != 1:
        raise SupplyRefused(f"REFUSED ({TASK}): {TIER1_KEY}: CPI, NFP and PPI are not at one time "
                            f"({[by[TIER1_EVENTS[k]].announcement_ct for k in ('cpi', 'nfp', 'ppi')]}); the BLS-day "
                            f"window assumes they are")
    return {"before": int(w.before_min), "after": int(w.after_min), "cpi_nfp_ppi": at["cpi"],
            "fomc_decision": at["fomc_decision"], "fomc_press": at["fomc_press"], "key": TIER1_KEY,
            "article": str(w.article_id), "status": str(w.status), "adopted_by": str(w.adopted_by),
            "date_read": str(w.date_read), "events": dict(TIER1_EVENTS)}


def tier1_releases(*, bls: Iterable[Any], fomc: Iterable[Any], tier1: Mapping[str, Any]
                   ) -> dict[date, set[tuple[int, str, int, int]]]:
    """The Tier 1 windows inside the search years: 07:30 CT on every BLS 08:30 ET day (CPI, NFP and PPI are among
    them; the whole BLS calendar is the conservative superset), the FOMC rate decision and press conference on every
    scheduled statement day (`day_calendar.Sources.fomc`); each (slot, source, before, after)."""
    by: dict[date, set[tuple[int, str, int, int]]] = {}
    b, a = int(tier1["before"]), int(tier1["after"])
    for d in map(_day, bls):
        if SEARCH_START <= d <= SEARCH_END:
            by.setdefault(d, set()).add((int(tier1["cpi_nfp_ppi"]), "tier1_cpi_nfp_ppi", b, a))
    for d in map(_day, fomc):
        if SEARCH_START <= d <= SEARCH_END:
            by.setdefault(d, set()).update({(int(tier1["fomc_decision"]), "tier1_fomc_decision", b, a),
                                            (int(tier1["fomc_press"]), "tier1_fomc_press", b, a)})
    return by


def operator_calendar(*, bls: Iterable[Any], gdp: Iterable[Mapping[str, str]], minutes: Iterable[Mapping[str, str]],
                      fomc: Iterable[Any], tier1: Mapping[str, Any]) -> NewsCalendar:
    """The operator reading's releases: every scheduled release +-5 (`news_calendar`'s three, and the FOMC statement at
    the Tier 1 record's rate-decision time on each scheduled statement day) and the Tier 1 windows (`tier1_releases`)."""
    bls, fomc = list(bls), list(fomc)
    base = news_calendar(bls=bls, gdp=gdp, minutes=minutes)
    by: dict[date, set] = {d: {(s, src, NEWS_BEFORE, NEWS_AFTER) for s, src, *_ in v} for d, v in base.releases.items()}
    for d in map(_day, fomc):
        if SEARCH_START <= d <= SEARCH_END:
            by.setdefault(d, set()).add((int(tier1["fomc_decision"]), "fomc_statement", NEWS_BEFORE, NEWS_AFTER))
    for d, v in tier1_releases(bls=bls, fomc=fomc, tier1=tier1).items():
        by.setdefault(d, set()).update(v)
    return NewsCalendar({d: tuple(sorted(v)) for d, v in by.items()})


@dataclass(frozen=True)
class OperatorContext(T.DayContext):
    """The operator reading's day (the docstring): its windows are exactly its news windows -- no closed window, no
    BLS-day window -- and it is never an FOMC day out whole (`fomc` False); a calendar void (an early close, a data
    defect, an overnight void for a source reading overnight bars) still voids the day."""

    def all_windows(self) -> tuple[T.Window, ...]:
        return tuple(sorted(self.windows, key=lambda w: (w.first, w.last)))


def operator_context(ctx: T.DayContext, windows: Sequence[T.Window]) -> OperatorContext:
    """The library context `ctx` read under the operator's ruling, with `windows` its news windows."""
    kw = {f.name: getattr(ctx, f.name) for f in fields(T.DayContext)}
    kw.update(bls=False, fomc=False, windows=tuple(windows))
    return OperatorContext(**kw)


def execute_held(offer: T.Offer, side: int, hist: T.History, i: int, ctx: T.DayContext, stop_ticks: int, rr: float,
                 *, rules: W.Rules = T.JOURNEY) -> T.Execution:
    """The operator reading's execution: the working stretches as the library cuts them (`triggers.segments`: no fill
    inside a window, a ticket re-written after a news window), each stretch one `triggers.execute` of the offer at that
    stretch under no window at all -- so a position, once filled, is walked to the base walk's end and **held through
    any window** -- until a stretch fills or voids. The result carries every stretch as an attempt (its busy time
    as `Execution.busy_until` reads them) and the original offer."""
    segs = T.segments(offer, ctx)
    if not segs:
        raise T.TriggerRefused("an offer with no working stretch is not traded (admit refuses it)")
    bare = OperatorContext(**{**{f.name: getattr(ctx, f.name) for f in fields(T.DayContext)}, "windows": (),
                              "bls": False, "fomc": False})
    attempts = []
    ex = None
    for lv, last in segs:
        one = replace(offer, live=int(lv), alert=min(int(offer.alert), int(lv)),
                      expires=None if last is None else int(last), rewrite=False)
        ex = T.execute(one, side, hist, i, bare, stop_ticks, rr, rules=rules)
        attempts.append(ex.trade)
        if ex.trade.fill.status in ("filled", "void"):
            break
    return T.Execution(offer, int(side), ex.order_kind, ex.trade, ex.rules, tuple(attempts),
                       tuple(r for r in [ex.rules] * len(attempts)), rules, -1)


EXECUTORS = {"library": T.execute, "operator": execute_held}


# ------------------------------------------------------------------------------------------------ the day's offers


@dataclass(frozen=True)
class Group:
    """One offer group of the day (a P-14 event alone; RL3's tickets of its kind, one-cancels-other): its source and
    index in the mix, the lever session its order goes live in, the members (admitted ones, else every member), the
    admission's refusal ('' when admitted) and the stop (None with the stand-aside reason)."""

    source: str
    ci: int
    session: str
    offers: tuple[T.Offer, ...]
    refused: str = ""
    stop: int | None = None
    aside: str = ""

    @property
    def live(self) -> int:
        return int(self.offers[0].live)

    @property
    def key(self) -> tuple:
        o = self.offers[0]
        return (self.source, int(o.decision), int(o.sub), o.tag)


def session_of(live: int, sessions: Mapping[str, tuple[int, int]], names: Sequence[str]) -> str | None:
    """The session among `names` whose [start, end) holds the order's live slot, or None."""
    for n in names:
        a, b = sessions[n]
        if int(a) <= int(live) < int(b):
            return n
    return None


def day_groups(hist: T.History, i: int, trigs: Mapping[str, Any], contexts: Mapping[str, T.DayContext],
               sessions: Mapping[str, tuple[int, int]], stops: Mapping[str, tuple[int | None, str]], *,
               schedule: str, mix: str, offers: dict[str, list[T.Offer]] | None = None) -> list[Group]:
    """The day's offer groups for one schedule and mix, in `components._groups`' order (live slot, then the source's
    index in the mix, then the sub-index): each source's offers (`trigger.offers` under its own context), those going
    live inside the schedule's sessions (RL3 inside `RL3_SESSIONS` only), admitted by `triggers.admit`; the stop of
    the group's session (`stops`, keyed by lever session). `offers`, when given, keeps each source's offers of the
    day, so the schedules and mixes share one call of a trigger."""
    names = SCHEDULES[schedule]
    out: list[Group] = []
    for ci, src in enumerate(MIXES[mix]):
        allowed = [n for n in names if src != "rl3" or n in RL3_SESSIONS]
        if not allowed:
            continue
        ctx = contexts[src]
        if offers is not None and src in offers:
            made = offers[src]
        else:
            made = trigs[src].offers(hist, i, ctx)
            if offers is not None:
                offers[src] = made
        offs = []
        for o in made:
            s = session_of(int(o.live), sessions, allowed)
            if s is not None:
                offs.append((s, o))
        kept, refused = T.admit([o for _, o in offs], ctx)
        why = {id(o): r for o, r in refused}
        by: dict[tuple, list[tuple[str, T.Offer]]] = {}
        for k, (s, o) in enumerate(offs):
            key = ("g", o.group) if o.group else ("o", k)
            by.setdefault(key, []).append((s, o))
        for members in by.values():
            ok = [(s, o) for s, o in members if id(o) not in why]
            use = ok or members
            s = use[0][0]
            st, aside = stops.get(s, (None, "no_stop"))
            refused_why = "" if ok else why[id(members[0][1])]
            out.append(Group(src, ci, s, tuple(o for _, o in use), refused_why, st, aside))
    out.sort(key=lambda g: (g.live, g.ci, int(g.offers[0].sub)))
    return out


# ------------------------------------------------------------------------------------------------ the packing


@dataclass
class DayPack:
    """One day's packing: the trades (as `components.ScheduledTrade`), every group not traded with its raw reason,
    and the day's group count."""

    date: str
    session: int
    trades: list[C.ScheduledTrade] = field(default_factory=list)
    untaken: list[tuple[Group, str]] = field(default_factory=list)
    groups: int = 0


def category(reason: str) -> str:
    """A raw reason's idle category (`CATEGORIES`)."""
    if reason in ("order", "position", "gap", "accounts_full", "stand_aside"):
        return reason
    if reason.startswith("stand_aside"):
        return "stand_aside"
    if reason.startswith("unfilled"):
        return "unfilled"
    if reason.startswith("refused:"):
        return _ADMIT.get(reason.split(":", 1)[1], "other")
    return "other"


def _record(ex: T.Execution, g: Group, ctx: T.DayContext, rr: float, *, oco_tie: bool, busy_until: int,
            tie_sides: tuple[int, ...]) -> C.ScheduledTrade:
    off, tr = ex.offer, ex.trade
    ticket = ("break" if ex.order_kind == W.STOP_ENTRY else "fade") if off.entry == T.TICKET else ""
    return C.ScheduledTrade(
        firm=FIRM, component=f"{g.source}@{g.session}", source=off.source, session=int(off.session), date=ctx.date,
        decision=int(off.decision), alert=int(off.alert), live=int(tr.order.live), tag=off.tag,
        order_kind=ex.order_kind, ticket_rule=ticket, side=int(ex.side), side_source="trigger",
        fill_slot=ex.fill_slot, fill_price=float(tr.fill.price), resting=bool(tr.fill.resting),
        stop_ticks=int(g.stop), target_ticks=W.target_ticks(float(rr), int(g.stop)), rr=float(rr),
        exit_slot=ex.exit_slot, exit_kind=W.KIND_CODE[int(tr.rule.kind[0])], flatten_slot=ex.flatten_slot,
        window_flatten=ex.window_flatten, instrument="MNQ", underlying="NQ", gross_ticks=int(tr.rule.gross[0]),
        net_r=None, oco_tie=bool(oco_tie), busy_until=int(busy_until), tie_sides=tuple(int(x) for x in tie_sides))


def _worse(e: T.Execution) -> tuple:
    """`components._worse`'s order (the M-6 ruling): the lower gross, then the later exit, then the lower sub."""
    return int(e.trade.rule.gross[0]), -e.exit_slot, int(e.offer.sub)


def pack_day(groups: Sequence[Group], hist: T.History, i: int, contexts: Mapping[str, T.DayContext], rr: float, *,
             side_of: Callable[[str, T.Offer], int], accounts: int | None = ACCOUNTS, rules: W.Rules = T.JOURNEY,
             cache: dict | None = None, day_ctx: T.DayContext | None = None, reading: str = "library",
             executor: Callable[..., T.Execution] | None = None) -> DayPack:
    """The day's packing (the module docstring): `components.schedule_day`'s chain over `groups` (already in order),
    the side `side_of(source, offer)`, at most `accounts` trades (None: no cap). `cache`, when given, keeps each
    execution by (offer, side, stop, w) for the day, so the schedules and mixes share one walk of an offer.
    `day_ctx` is the day-wide context (a source reading nothing), whose void or FOMC flag excuses a day whose bars end
    before the walk's end (`schedule_day`'s m-3 guard); without it, every source's context must be void. `reading`
    picks the execution (`EXECUTORS`): `library` (`triggers.execute`) or `operator` (`execute_held`); `executor`, when
    given, is used in its place under the label `reading` (Q-300: the survey's hold rule,
    `supply_probe_survey.execute_hold`)."""
    execute = executor if executor is not None else EXECUTORS[reading]
    if not (rules is T.JOURNEY or rules == T.JOURNEY):
        raise SupplyRefused("the probe walks under the library's base walk (triggers.JOURNEY) only")
    day = hist.days[i]
    excused = ((day_ctx.void or day_ctx.fomc) if day_ctx is not None
               else all(c.void or c.fomc for c in contexts.values()))
    if not excused:
        last = W.last_bar(hist.o[i])
        if last is None or last < int(rules.walk_end):
            raise SupplyRefused(f"{day}: the day's bars end at slot {last}, before the walk's end; such a day is voided "
                                "by the calendar (components.DayRefused's rule)")
    out = DayPack(day, int(i), groups=len(groups))
    busy: list[tuple[int, int, str]] = []
    free_at = -1
    for g in groups:
        if g.refused:
            out.untaken.append((g, f"refused:{g.refused}"))
            continue
        if g.stop is None:
            out.untaken.append((g, f"stand_aside:{g.aside}"))
            continue
        live = g.live
        if live < free_at:
            out.untaken.append((g, next(lbl for a, b, lbl in busy if a <= live < b)))
            continue
        if accounts is not None and len(out.trades) >= int(accounts):
            out.untaken.append((g, "accounts_full"))
            continue
        ctx = contexts[g.source]
        exs = []
        for o in g.offers:
            side = int(side_of(g.source, o))
            key = (reading, o.source, int(o.decision), int(o.sub), o.tag, side, int(g.stop), float(rr))
            ex = cache.get(key) if cache is not None else None
            if ex is None:
                ex = execute(o, side, hist, i, ctx, int(g.stop), float(rr), rules=rules)
                if cache is not None:
                    cache[key] = ex
            exs.append(ex)
        filled = [e for e in exs if e.filled]
        if filled:
            first_bar = min(e.trade.fill.bar for e in filled)
            tied = [e for e in filled if e.trade.fill.bar == first_bar]
            win = min(tied, key=_worse)
            end = max(e.exit_slot for e in tied)
            out.trades.append(_record(win, g, ctx, rr, oco_tie=len(tied) > 1, busy_until=end,
                                      tie_sides=tuple(e.side for e in tied) if len(tied) > 1 else ()))
            busy = [(live, first_bar, "order"), (first_bar, end, "position"), (end, end + GAP_MINUTES, "gap")]
            free_at = end + GAP_MINUTES
        else:
            out.untaken.append((g, "unfilled:" + ",".join(f"{e.trade.fill.status}:{e.trade.fill.reason}"
                                                           for e in exs)))
            ends = [b for b in (e.busy_until for e in exs) if b is not None]
            if ends:
                busy = [(live, max(ends), "order")]
                free_at = max(ends)
    for a, b in zip(out.trades, out.trades[1:]):
        if int(b.fill_slot) < int(a.busy_until) + GAP_MINUTES:
            raise SupplyRefused(f"{day}: trades at {a.fill_slot} and {b.fill_slot} break the chain")
    if accounts is not None and len(out.trades) > int(accounts):
        raise SupplyRefused(f"{day}: {len(out.trades)} trades for {accounts} accounts")
    return out


def idle_split(pack: DayPack, accounts: int = ACCOUNTS) -> dict[str, float]:
    """The day's idle account-days by reason (the module docstring's rule); the values sum to accounts - trades."""
    u = int(accounts) - len(pack.trades)
    cats = Counter(category(r) for _, r in pack.untaken if category(r) != "accounts_full")
    n = sum(cats.values())
    out = {r: 0.0 for r in IDLE_REASONS}
    b = min(u, n)
    for c, k in cats.items():
        out[c] += b * k / n
    out["no_offer"] = float(u - b)
    return out


# ------------------------------------------------------------------------------------------------ the tally


@dataclass
class Tally:
    """Per-period sums for one (schedule, bracket, mix): days, groups, trades, untaken groups by category, idle
    account-days by reason, account-days traded per account, and the held minutes and exit kinds of the trades."""

    accounts: tuple[str, ...] = ACCOUNT_IDS
    days: int = 0
    groups: int = 0
    trades: int = 0
    untaken: Counter = field(default_factory=Counter)
    idle: Counter = field(default_factory=Counter)
    per_account: Counter = field(default_factory=Counter)
    held: list[int] = field(default_factory=list)
    flat_1510: int = 0
    flat_window: int = 0

    def add(self, pack: DayPack, routed: Sequence[Any]) -> None:
        if len(routed) != len(pack.trades):
            raise SupplyRefused(f"{pack.date}: {len(routed)} routed trades for {len(pack.trades)} packed")
        accts = [r.account for r in routed]
        if len(set(accts)) != len(accts):
            raise SupplyRefused(f"{pack.date}: an account traded twice in one day: {accts}")
        self.days += 1
        self.groups += pack.groups
        self.trades += len(pack.trades)
        self.untaken.update(category(r) for _, r in pack.untaken)
        for k, v in idle_split(pack, len(self.accounts)).items():
            self.idle[k] += v
        self.per_account.update(accts)
        for t in pack.trades:
            self.held.append(int(t.exit_slot) - int(t.fill_slot))
            if t.exit_kind == "f":
                if t.window_flatten:
                    self.flat_window += 1
                else:
                    self.flat_1510 += 1

    def merge(self, other: "Tally") -> "Tally":
        out = Tally(self.accounts)
        for t in (self, other):
            out.days += t.days
            out.groups += t.groups
            out.trades += t.trades
            out.untaken.update(t.untaken)
            out.idle.update(t.idle)
            out.per_account.update(t.per_account)
            out.held += t.held
            out.flat_1510 += t.flat_1510
            out.flat_window += t.flat_window
        return out


MEASURES = (
    ("days", "count"), ("offers_per_day", "per_day"), ("trades_per_day", "per_day"),
    ("trades_per_account_day", "share"), ("account_trades_per_day_min", "per_day"),
    ("account_trades_per_day_max", "per_day"), ("idle_share", "share"),
) + tuple((f"idle_{r}_share", "share") for r in IDLE_REASONS) + tuple(
    (f"untaken_{c}_per_day", "per_day") for c in CATEGORIES) + (
    ("median_bracket_min", "minutes"), ("flatten_1510_share", "share"), ("flatten_window_share", "share"))


def measures(t: Tally) -> dict[str, float]:
    """The file's measures for one tally (`MEASURES`): per day, per account-day, shares and the median minutes held."""
    n, a = t.days, len(t.accounts)
    nan = float("nan")
    ad = n * a
    out: dict[str, float] = {
        "days": float(n),
        "offers_per_day": t.groups / n if n else nan,
        "trades_per_day": t.trades / n if n else nan,
        "trades_per_account_day": t.trades / ad if ad else nan,
        "account_trades_per_day_min": min(t.per_account.get(x, 0) for x in t.accounts) / n if n else nan,
        "account_trades_per_day_max": max(t.per_account.get(x, 0) for x in t.accounts) / n if n else nan,
        "idle_share": (ad - t.trades) / ad if ad else nan,
    }
    for r in IDLE_REASONS:
        out[f"idle_{r}_share"] = t.idle.get(r, 0.0) / ad if ad else nan
    for c in CATEGORIES:
        out[f"untaken_{c}_per_day"] = t.untaken.get(c, 0) / n if n else nan
    out["median_bracket_min"] = float(np.median(t.held)) if t.held else nan
    out["flatten_1510_share"] = t.flat_1510 / t.trades if t.trades else nan
    out["flatten_window_share"] = t.flat_window / t.trades if t.trades else nan
    return out


COLUMNS = ("section", "schedule", "bracket", "sources", "news_rule", "period", "measure", "unit", "value")
#: measures read for the library reading only (the operator reading holds every position through a window)
LIBRARY_ONLY = ("flatten_window_share",)


def bracket_label(w: float) -> str:
    return f"k_mid_w{float(w):g}"


def rows_for(schedule: str, w: float, mix: str, reading: str, by_year: Mapping[int, Tally]) -> list[dict[str, Any]]:
    """The file's rows for one (schedule, w, mix): each year's and the whole span's measures, long format (one value
    column; the period a label, never a number, so the licence guard's pair rule finds no numeric partner)."""
    units = dict(MEASURES)
    periods: list[tuple[str, Tally]] = [(f"y{y}", by_year[y]) for y in sorted(by_year)]
    total = Tally()
    for _, t in periods:
        total = total.merge(t)
    periods.append(("all", total))
    out = []
    for label, t in periods:
        for m, v in measures(t).items():
            if reading != "library" and m in LIBRARY_ONLY:
                continue
            out.append({"section": "supply", "schedule": schedule, "bracket": bracket_label(w), "sources": mix,
                        "news_rule": reading, "period": label, "measure": m, "unit": units[m], "value": float(v)})
    return out


def probe(hist: T.History, *, trigs: Mapping[str, Any],
          contexts_of: Callable[[int], tuple[T.DayContext, Mapping[str, T.DayContext]]],
          sessions_of: Callable[[int], Mapping[str, tuple[int, int]]],
          stops_of: Callable[[int], Mapping[str, tuple[int | None, str]]],
          operator_windows_of: Callable[[int], Sequence[T.Window]] | None = None,
          progress: Callable[[int, str], None] | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The whole reading over `hist` (search-year days only): for every day, every (schedule, w, mix, news reading) of
    `configs`, the groups, the packing at the trigger's side, the routing (one `longest_waiting` router a
    configuration, kept across days) and the tally by year; then the file's rows. `contexts_of(i)` gives the library
    reading's (day-wide context, each source's), its news windows in them; `operator_windows_of(i)` the operator
    reading's windows (None: the library contexts' own news windows), from which its contexts are made
    (`operator_context`); `sessions_of(i)` the lever sessions; `stops_of(i)` each lever session's (stop, stand-aside
    reason). Returns (rows, checks): the checks count the days, the trades routed and the executions walked."""
    check_days(hist.days)
    side_of = trigger_side_of(trigs)
    cfgs = configs()
    tallies: dict[tuple, dict[int, Tally]] = {c: {} for c in cfgs}
    routers = {c: new_router() for c in cfgs}
    walked = routed_n = 0
    for i, d in enumerate(hist.days):
        day_ctx, ctxs = contexts_of(i)
        ow = tuple(operator_windows_of(i)) if operator_windows_of is not None else tuple(day_ctx.windows)
        by_reading = {"library": (day_ctx, ctxs),
                      "operator": (operator_context(day_ctx, ow), {s: operator_context(c, ow) for s, c in ctxs.items()})}
        sess, st = sessions_of(i), stops_of(i)
        cache: dict = {}
        offers: dict[str, list[T.Offer]] = {}
        groups: dict[tuple[str, str, str], list[Group]] = {}
        year = _day(d).year
        for c in cfgs:
            schedule, w, mix, reading = c
            dctx, rctx = by_reading[reading]
            if (schedule, mix, reading) not in groups:
                groups[(schedule, mix, reading)] = day_groups(hist, i, trigs, rctx, sess, st, schedule=schedule,
                                                              mix=mix, offers=offers)
            pack = pack_day(groups[(schedule, mix, reading)], hist, i, rctx, w, side_of=side_of, cache=cache,
                            day_ctx=dctx, reading=reading)
            routed = route_day(routers[c], pack)
            routed_n += len(routed)
            tallies[c].setdefault(year, Tally()).add(pack, routed)
        walked += len(cache)
        if progress is not None:
            progress(i, str(d))
    rows = [r for c in cfgs for r in rows_for(*c, tallies[c])]
    return rows, {"days": len(hist.days), "trades_routed": routed_n, "executions_walked": walked}


def configs() -> list[tuple[str, float, str, str]]:
    """Every (schedule, w, mix, news reading) the probe reads: 3 x 2 x 2 x 2."""
    return [(s, w, m, r) for s in SCHEDULES for w in W_READINGS for m in MIXES for r in READINGS]


def new_router() -> Any:
    from extended import router as R

    return R.Router(R.Routing("longest_waiting", firm=FIRM))


def route_day(router: Any, pack: DayPack) -> list[Any]:
    """The day's trades to the accounts by the base routing; the router's book refuses any two positions at once."""
    sched = C.DaySchedule(FIRM, pack.session, pack.date, trades=list(pack.trades))
    return router.route([sched], {FIRM: ACCOUNT_IDS}, date=pack.date)


__all__ = ["TASK", "RESULT", "SCRIPT", "FIRM", "SEARCH_START", "SEARCH_END", "HELD_OUT_START", "ACCOUNTS",
           "ACCOUNT_IDS", "GAP_MINUTES", "NEWS_BEFORE", "NEWS_AFTER", "READINGS", "TIER1_KEY", "TIER1_ARTICLE",
           "TIER1_EVENTS", "tier1_bounds", "tier1_releases",
           "operator_calendar", "OperatorContext", "operator_context", "execute_held",
           "EXECUTORS", "LIBRARY_ONLY", "SCHEDULES", "MIXES", "RL3_SESSIONS",
           "RL3_KIND", "RL3_CUTOFF", "SIDE_RULES", "W_READINGS", "S1_SESSION", "CATEGORIES", "IDLE_REASONS",
           "SupplyRefused", "HeldOutRefused", "check_span", "check_days", "triggers", "side_rule", "trigger_side_of",
           "k_reference", "caps_alone", "NewsCalendar", "news_windows", "news_calendar", "Group", "session_of",
           "day_groups", "DayPack", "category", "pack_day", "idle_split", "Tally", "MEASURES", "measures", "COLUMNS",
           "bracket_label", "rows_for", "probe", "configs", "new_router", "route_day"]

"""Q-294b: the trigger screen's news-window loader (F-15 section 5, "The windows"; E-383, E-387 (1)) -- every scheduled
release of the calendars this repository holds, inside the search years only, as `triggers.Window`s of kind `news`,
and the production day context `ts_runner` hands the book.

    from extended import ts_news as NW
    cal = NW.load()                         # NewsCalendar: the windows of every search-year date, parsed from the files
    cal.windows_on("2021-06-02")            # (Window(...), ...) on the trading-day clock (CT slots)
    ctx = NW.context(trigger, sources, "2021-06-02", i, cal)      # triggers.context_for + the day's windows

**The window's minutes are the record's, never typed**: every window spans the bars stamped `before` minutes before a
release to `after` minutes after it, `before` and `after` read from Topstep's Tier 1 record
(`tier1_news_window_bounds`, article 13613539) through `supply_probe.tier1_bounds` (`extended.tier1_window.load`,
which checks every field against the record's quote) -- section 5 (b)'s "the lead's default of the same five minutes
either side". A **span** (E-383 (c): "the whole 10:00 to 12:00 ET span") blocks the bars from `before` minutes before
its first minute to `after` minutes after its last (the union of a release's window at every minute of the span: an
interpretation of "the span blocked").

**The releases** (each ET time converted to CT on its own date):

* (a) Topstep's Tier 1 releases (`supply_probe.tier1_releases`): CPI, NFP and PPI at the record's 07:30 CT on every
  BLS 08:30 ET day (the whole BLS calendar the conservative superset, as `supply_probe` places them), the FOMC rate
  decision and press conference on every scheduled statement day (those days are also out whole: `DayContext.fomc`);
* (b) the BLS schedule's 08:30 and 10:00 ET releases (`vendor/stage2/data/releases_bls_all_2009_2025.csv`; a row of
  another time in the search years refuses: section 5 names those two); the FOMC minutes
  (`config/calendar_fomc_minutes.csv`); BEA's GDP releases (`config/calendar_bea_gdp_releases.csv`); EIA's weekly
  petroleum report on every date of `vendor/stage2/config/sources/eia_wpsr_release_dates.txt` and of E-383's file, at
  E-383's file's time (an `unstated` time, or a date E-383's file lacks: the 10:00 to 12:00 ET span, E-383 (c));
  every publisher's calendar of E-383 (`extended.calendar_releases.SOURCES`, each row's time; `unstated`: the span);
* E-383's and E-387 (1)'s **declared conservative blocks**, each computed from its row's rule (`RULES`, each rule's
  words quoted from its row and held equal to the row by `tests/test_ts_q294b.py`), never typed as dates: ISM, the
  10:00 ET window on each of the first three business days of every month; the Conference Board where its file has no
  row (before its first row and any month without one), the 10:00 ET window on every business day of the month's last
  seven calendar days; NAR's pending home sales, the 10:00 ET window on every business day from the 14th to the last
  business day of each month; EIA's natural gas storage report, the 10:30 ET window on every Thursday that is a
  business day, and in a week with a federal holiday Monday to Thursday the 10:00 to 12:00 ET span on that week's
  Wednesday, Thursday and Friday business days.

**A business day** is a weekday that is not a federal holiday; **the federal holidays** are the BLS schedule's own
holiday rows (the rows of `releases_bls_all_2009_2025.csv` with no release time: New Year's Day, ..., Christmas Day,
2021's Inauguration Day among them) -- a published calendar, never typed. The schedule was published before Juneteenth
became a federal holiday in June 2021, so 2021-06-18 is not among them; it is a Friday, so it moves no ISM, Conference
Board or natural-gas block, and it adds one NAR business day (the conservative side).

**Look-ahead.** Every input is a calendar published in advance of its dates (the release schedules, the holidays); a
date's windows read the rows of its own week and month only (the blocks' rules), never a bar. Nothing here reads a
date outside the search years 2020-01-02 to 2023-12-29 (`SEARCH_START`, `SEARCH_END`; nothing from 2024-01-02 on),
draws randomness or writes a file.
"""
from __future__ import annotations

import calendar
import csv
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo

from extended import ROOT
from extended import triggers as T
from extended import walker as W

TASK = "Q-294b"
SEARCH_START, SEARCH_END = date(2020, 1, 2), date(2023, 12, 29)
CHICAGO, NEW_YORK = ZoneInfo("America/Chicago"), ZoneInfo("America/New_York")
UNSTATED = "unstated"

BLS_ALL_REL = "vendor/stage2/data/releases_bls_all_2009_2025.csv"
BLS_TIMES = {"08:30 AM": "08:30", "10:00 AM": "10:00"}          # section 5 (b): the BLS schedule at 08:30 and 10:00 ET
FOMC_MINUTES_REL = "config/calendar_fomc_minutes.csv"
BEA_GDP_REL = "config/calendar_bea_gdp_releases.csv"
EIA_DATES_REL = "vendor/stage2/config/sources/eia_wpsr_release_dates.txt"
EIA_SLUG = "eia_wpsr"
CB_SLUG = "conference_board_confidence"

#: E-383's and E-387 (1)'s rules, each in its row's words (the test holds each quote to its row) and its parameters
RULES: dict[str, dict[str, Any]] = {
    "ism": {"row": "E-383", "quote": "blocks the 10:00 ET window on each of the first three business days of "
            "every month", "et": "10:00", "first_business_days": 3},
    "conference_board_gap": {"row": "E-383", "quote": "the 10:00 ET window blocked on every business day of the "
                             "month's last seven calendar days", "et": "10:00", "last_calendar_days": 7},
    "unstated": {"row": "E-383", "quote": "the whole 10:00 to 12:00 ET span blocked on that date",
                 "span_et": ("10:00", "12:00")},
    "nar_pending_home_sales": {"row": "E-387", "quote": "the 10:00 ET window is blocked on every business day from the "
                               "14th to the last business day of each month", "et": "10:00", "from_day": 14},
    "eia_natural_gas": {"row": "E-387", "quote": "the 10:30 ET window on every Thursday that is a business day; in a "
                        "week with a federal holiday Monday to Thursday, the 10:00-12:00 ET span (E-383 (c)) is "
                        "blocked on that week's Wednesday, Thursday and Friday business days", "et": "10:30",
                        "weekday": 3, "holiday_weekdays": (0, 1, 2, 3), "span_et": ("10:00", "12:00"),
                        "span_weekdays": (2, 3, 4)},
}


class NewsRefused(ValueError):
    """A calendar row the loader cannot stand behind (a time it does not know, a date outside the search years)."""


def ct_slot(d: date, hhmm_et: str) -> int:
    """The trading-day slot of an ET clock time on date `d`, converted to CT on that date."""
    hh, mm = (int(x) for x in str(hhmm_et).split(":"))
    t = datetime(d.year, d.month, d.day, hh, mm, tzinfo=NEW_YORK).astimezone(CHICAGO)
    return W.slot(t.hour, t.minute)


def _in_search(d: date) -> bool:
    return SEARCH_START <= d <= SEARCH_END


def _day(x: Any) -> date:
    return x if isinstance(x, date) else date.fromisoformat(str(x)[:10])


# ------------------------------------------------------------------------------------------------ the inputs


@dataclass(frozen=True)
class Inputs:
    """Every calendar the loader reads, as rows: (date, ET time or `unstated`, source) releases; the federal holidays;
    the scheduled FOMC statement days; the Conference Board's dated rows; the Tier 1 record's bounds."""

    releases: tuple[tuple[date, str, str], ...]
    holidays: frozenset[date]
    fomc_days: frozenset[date]
    bls_0830_days: frozenset[date]
    cb_days: frozenset[date]
    tier1: Mapping[str, Any] = field(default_factory=dict)

    def upto(self, last: date) -> "Inputs":
        """The inputs as of `last`: every dated row after it dropped (the shift-invariance test's cut)."""
        keep = lambda xs: frozenset(d for d in xs if d <= last)  # noqa: E731
        return Inputs(tuple(r for r in self.releases if r[0] <= last), keep(self.holidays), keep(self.fomc_days),
                      keep(self.bls_0830_days), keep(self.cb_days), self.tier1)


def _bls_rows(path: Path) -> tuple[list[tuple[date, str, str]], set[date]]:
    rel, hol = [], set()
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            d = _day(r["date"])
            if not (date(SEARCH_START.year, 1, 1) <= d <= date(SEARCH_END.year, 12, 31)):
                continue
            t = (r.get("time_et") or "").strip()
            if not t:
                hol.add(d)
                continue
            if t not in BLS_TIMES:
                raise NewsRefused(f"{BLS_ALL_REL}: {d} has a release at {t!r}, not 08:30 or 10:00 ET (section 5 (b))")
            if _in_search(d):
                rel.append((d, BLS_TIMES[t], "bls_" + BLS_TIMES[t].replace(":", "")))
    return rel, hol


def _dated_csv(path: Path, src: str) -> list[tuple[date, str, str]]:
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
    out = []
    for r in csv.DictReader(lines):
        d = _day(r["release_date"])
        if _in_search(d):
            out.append((d, str(r["time_et"]).strip(), src))
    return out


def load_inputs(root: Path | str | None = None, *, tier1: Mapping[str, Any] | None = None) -> Inputs:
    """Read every calendar (the module docstring) inside the search years; `tier1` the record's bounds (default
    `supply_probe.tier1_bounds()`, the record through its loader)."""
    from extended import calendar_releases as CR
    from extended import features as F

    r = Path(root or ROOT)
    if tier1 is None:
        from extended import supply_probe as SP

        tier1 = SP.tier1_bounds()
    bls, hol = _bls_rows(r / BLS_ALL_REL)
    rel = list(bls)
    rel += _dated_csv(r / FOMC_MINUTES_REL, "fomc_minutes")
    rel += _dated_csv(r / BEA_GDP_REL, "bea_gdp")
    cb_days: set[date] = set()
    eia_e383: dict[date, str] = {}
    for slug in CR.SOURCES:
        for row in CR.read_calendar(slug):
            d = _day(row["release_date"])
            if not _in_search(d):
                continue
            rel.append((d, str(row["time_et"]), slug))
            if slug == CB_SLUG:
                cb_days.add(d)
            if slug == EIA_SLUG:
                eia_e383[d] = str(row["time_et"])
    for ln in (r / EIA_DATES_REL).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        d = _day(s)
        if _in_search(d) and d not in eia_e383:          # a date E-383's file lacks: its time unknown, the span
            rel.append((d, UNSTATED, EIA_SLUG + "_dates"))
    c = F.load_calendars()
    fomc = frozenset(d for d, until in c.fomc_scheduled if until is None and _in_search(d))
    b0830 = frozenset(d for d, t, s in bls if t == "08:30")
    return Inputs(tuple(sorted(rel)), frozenset(hol), fomc, b0830, frozenset(cb_days), dict(tier1))


# ------------------------------------------------------------------------------------------------ the rules


def business_days(year: int, month: int, holidays: Iterable[date]) -> list[date]:
    """The weekdays of the month that are not federal holidays, in order."""
    hol = set(holidays)
    n = calendar.monthrange(year, month)[1]
    return [d for d in (date(year, month, k) for k in range(1, n + 1)) if d.weekday() < 5 and d not in hol]


def _months() -> list[tuple[int, int]]:
    out, y, m = [], SEARCH_START.year, SEARCH_START.month
    while (y, m) <= (SEARCH_END.year, SEARCH_END.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def blocks(inp: Inputs) -> list[tuple[date, str, str, str]]:
    """The declared conservative blocks (`RULES`) as (date, first ET time, last ET time, source) spans."""
    out: list[tuple[date, str, str, str]] = []
    ism, cb, nar, ng = (RULES[k] for k in ("ism", "conference_board_gap", "nar_pending_home_sales",
                                           "eia_natural_gas"))
    for y, m in _months():
        bd = business_days(y, m, inp.holidays)
        out += [(d, ism["et"], ism["et"], "ism") for d in bd[:int(ism["first_business_days"])]]
        if not any(d.year == y and d.month == m for d in inp.cb_days):
            last = calendar.monthrange(y, m)[1]
            out += [(d, cb["et"], cb["et"], "conference_board_gap") for d in bd
                    if d.day > last - int(cb["last_calendar_days"])]
        out += [(d, nar["et"], nar["et"], "nar_pending_home_sales") for d in bd if d.day >= int(nar["from_day"])]
    d = SEARCH_START - timedelta(days=SEARCH_START.weekday())             # the Monday of the first week
    while d <= SEARCH_END:
        week = [d + timedelta(days=k) for k in range(5)]
        if any(x in inp.holidays for x in (week[k] for k in ng["holiday_weekdays"])):
            a, b = ng["span_et"]
            out += [(x, a, b, "eia_natural_gas_holiday_week") for x in (week[k] for k in ng["span_weekdays"])
                    if x not in inp.holidays]
        thu = week[int(ng["weekday"])]
        if thu not in inp.holidays:
            out.append((thu, ng["et"], ng["et"], "eia_natural_gas"))
        d += timedelta(days=7)
    return [x for x in out if _in_search(x[0])]


def spans(inp: Inputs) -> dict[date, tuple[tuple[int, int, str], ...]]:
    """Every search-year date's release spans (first CT slot, last CT slot, source): each release a point, an
    `unstated` time and every holiday-week block the 10:00 to 12:00 ET span, the Tier 1 releases at the record's CT
    slots."""
    from extended import supply_probe as SP

    by: dict[date, set[tuple[int, int, str]]] = {}
    a_un, b_un = RULES["unstated"]["span_et"]
    for d, t, src in inp.releases:
        if not _in_search(d):
            continue
        if t == UNSTATED:
            by.setdefault(d, set()).add((ct_slot(d, a_un), ct_slot(d, b_un), src + "_unstated"))
        else:
            s = ct_slot(d, t)
            by.setdefault(d, set()).add((s, s, src))
    for d, a, b, src in blocks(inp):
        by.setdefault(d, set()).add((ct_slot(d, a), ct_slot(d, b), src))
    for d, v in SP.tier1_releases(bls=sorted(inp.bls_0830_days), fomc=sorted(inp.fomc_days),
                                  tier1=inp.tier1).items():
        for s, src, _b, _a in v:
            by.setdefault(d, set()).add((int(s), int(s), src))
    return {d: tuple(sorted(v)) for d, v in sorted(by.items())}


@dataclass(frozen=True)
class NewsCalendar:
    """The search years' news windows by date, every one `before` and `after` the record's minutes."""

    spans: Mapping[date, tuple[tuple[int, int, str], ...]]
    before: int
    after: int

    def windows_on(self, day: Any) -> tuple[T.Window, ...]:
        d = _day(day)
        if not _in_search(d):
            raise NewsRefused(f"{d} lies outside the search years {SEARCH_START}..{SEARCH_END}: no window read")
        return tuple(T.Window(int(a) - self.before, int(b) + self.after, "news", src)
                     for a, b, src in self.spans.get(d, ()))


def calendar_of(inp: Inputs) -> NewsCalendar:
    return NewsCalendar(spans(inp), int(inp.tier1["before"]), int(inp.tier1["after"]))


@lru_cache(maxsize=1)
def load() -> NewsCalendar:
    """The production calendar (read once a process)."""
    return calendar_of(load_inputs())


def context(trigger: Any, sources: Any, day: Any, i: int, cal: NewsCalendar) -> T.DayContext:
    """The day's context: the void calendar through `triggers.context_for` (FOMC statement days out whole, a BLS 08:30
    day's window to 07:35, calendar voids, the closed window 08:30-08:59 in `DayContext.all_windows`) with the day's
    news windows."""
    return T.context_for(trigger, sources, _day(day), int(i), cal.windows_on(day))


__all__ = ["TASK", "SEARCH_START", "SEARCH_END", "RULES", "UNSTATED", "NewsRefused", "Inputs", "load_inputs",
           "business_days", "blocks", "spans", "NewsCalendar", "calendar_of", "load", "context", "ct_slot"]

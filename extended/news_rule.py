"""Q-290 (F-13 text 3's head item 15 (b), section 4's row "the operator's news ruling of 2026-12-07"): the schedule
builder's news rule -- **no entry inside a no-entry window around every release of the declared calendars, nor
inside Topstep's Tier 1 window** -- for every grid cell and every baseline's survey arm alike, on one calendar.

    from extended import news_rule as NR
    rule = NR.load(days)                       # the declared calendars on `days` and the Tier 1 window, or refused
    rule.windows(day)                          # that trading day's no-entry windows (`triggers.Window`, kind `news`)
    fn = rule.news_windows(days)               # the world's `news_windows(i)`: day index -> its windows
    key = rule.key                             # the calendar as a hashed job key (item 14 (vi))
    NR.check_one_calendar({"design": key, "p14": key2})     # refused unless every arm reads the one calendar
    NR.job_diff(registered, survey, named)     # item 14 (vii): the baseline's survey job against its registered job

**The calendars: one entry each in a declared list** (`HELD`, then whatever entries are added beside them, `ADDED`):
each a `Calendar` -- its name, its files (repository-relative) and its reader (`READERS`). `HELD` are the calendars
this repository holds (section 4): every **timed** BLS release of `vendor/stage2/data/releases_bls_all_2009_2025.csv`
(its 08:30 ET and 10:00 ET releases alike; a row with no time is a holiday line, not a release), every **scheduled**
FOMC statement of the three statement files at its page's printed release line (`survey_parts.FOMC_FILES`; an
unscheduled one is out, as `features` reads them), the FOMC minutes (`config/calendar_fomc_minutes.csv`) and BEA's GDP
releases read through their derived file (`survey_parts.BEA_CALENDAR`, the head's item 7; absent until it lands).
**The missing calendars** of the head's item 15 (c) (`PENDING`: the eight named by section 4's list) are added by their
own item under `config/`, each as one `Calendar` entry in `ADDED` with a reader (`dated_et`: a CSV of `date` and
`time_et`, its header's `dated A..B` the span it covers) -- **`load` refuses while any `PENDING` name has no entry**,
so every run refuses until item 15 (c) lands; nothing here invents a calendar.

**The window** (never typed): Topstep's Tier 1 window is read only through `tier1_window.load()` -- its `before_min`,
`after_min` and `events`, never its free text -- and **every other release of the calendars takes the same minutes
before and after** (the operator's "not when they occur", the lead's default of 2026-12-07), **both ends inside**
(each end's inclusion `unstated` in the record; this declaration's own reading: `triggers.Window` counts both ends
inside). Each Tier 1 event is placed on the days of its declared calendar match (`TIER1_MATCH`: CPI, NFP and PPI on the
BLS release days of their titles; the FOMC decision on every scheduled statement day; the press conference on the
statement days with a press conference) at the event's own CT announcement; an event the record lists and
`TIER1_MATCH` does not name refuses (a new event is never guessed). FOMC days are no longer out whole.

**The clock**: a release's ET time is converted to CT on its own date (`zoneinfo`), then to the trading day's slot
(`day_calendar.slot_of`); a window is `triggers.release_window(slot, before, after, source)`.

**Coverage**: each calendar states the span it covers (a BLS file by the years in its name, a statement file by its
header's `dated A..B` and `and C..D`, the minutes by their header's "window, A to B", a derived or added file by its
header's `dated A..B`); a requested day outside a calendar's span refuses. Rows after the last requested day are
dropped as they are parsed and never placed.

**The key** (item 14 (vi)): the rule's name, the Tier 1 key's status and reading date, and the raw sha256 of every
file it reads -- the calendar as a hashed job key; `check_one_calendar` refuses any arm on another.

**The job diff** (item 14 (vii)): `job_diff` compares a baseline's survey job with its registered job key for key
(nested keys dotted), prints the differing keys, and refuses any difference not named on that baseline's rows;
`day_kind_check` refuses a search-year day whose kind (the leaf: the R, the registered plans by day kind,
`h4_coin_source`'s `"b" if ctx.bls else "n"`) differs from the registered arm's unless the day kind is a named changed
key.

Pure: reads the declared calendar files and the record; no bar, no draw.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

TASK = "Q-290"
#: the rule's name in the calendar key: the operator's news ruling of 2026-12-07 (E-372 (6))
RULE_NAME = "operator_news_rule_2026-12-07"
READERS = ("bls_timed", "fomc_statement", "fomc_minutes", "dated_et")
NY, CT = "America/New_York", "America/Chicago"
#: section 4's list of the release calendars the repository does not hold (the head's item 15 (c)): each added as one
#: `Calendar` in `ADDED`, under its own row, before any bar is read; `load` refuses while one is missing
PENDING = (
    "EIA Weekly Petroleum Status Report",
    "ISM manufacturing and services reports",
    "Census Bureau releases (advance retail sales, advance durable goods, new residential construction, new "
    "residential sales, construction spending, factory orders)",
    "Labor Department weekly unemployment insurance claims",
    "BEA personal income and outlays",
    "BEA and Census international trade",
    "University of Michigan consumer sentiment",
    "Conference Board consumer confidence",
)
#: each Tier 1 event of the record, by its name there, placed on its calendar's matching days: (calendar name, the
#: title prefix a BLS release carries, or the statement flag)
TIER1_MATCH: dict[str, tuple[str, str | None]] = {
    "Consumer Price Index (CPI)": ("bls", "Consumer Price Index"),
    "Non Farm Payroll (NFP/Unemployment Rate)": ("bls", "Employment Situation"),
    "Producer Price Index (PPI)": ("bls", "Producer Price Index"),
    "FOMC rate decision": ("fomc_statements", None),
    "FOMC press conference": ("fomc_statements", "press_conference"),
}
_SPAN = re.compile(r"(\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2})")
_WINDOW_SPAN = re.compile(r"window, (\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})")
_YEARS = re.compile(r"_((?:19|20)\d{2})(?:_((?:19|20)\d{2}))?\.csv$")
_AMPM = re.compile(r"^(1[0-2]|0?[1-9]):([0-5]\d) (AM|PM)$")
_HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
_RELEASE = re.compile(r"(\d{1,2}):(\d{2})\s*([ap])\.m\.\s*E[SD]T", re.IGNORECASE)
_NOT_SCHEDULED = ("unscheduled", "notation", "conference call")


class NewsRuleRefused(RuntimeError):
    """The news rule cannot be built as declared: a calendar missing or not covering a day, a Tier 1 event unplaced,
    an arm on another calendar, or a job differing off its named keys."""


def _r(msg: str) -> NewsRuleRefused:
    return NewsRuleRefused(f"REFUSED (F-13 text 3's news rule, Q-290): {msg}")


@dataclass(frozen=True)
class Calendar:
    name: str
    paths: tuple[str, ...]
    reader: str

    def __post_init__(self) -> None:
        if self.reader not in READERS:
            raise _r(f"calendar {self.name!r}: its reader is one of {READERS}, got {self.reader!r}")
        if not self.paths:
            raise _r(f"calendar {self.name!r} names its files")


def _bea_path() -> str:
    from extended import survey_parts as SP

    return SP.BEA_CALENDAR


def _fomc_paths() -> tuple[str, ...]:
    from extended import survey_parts as SP

    return tuple(f"vendor/stage2/{p}" for p in SP.FOMC_FILES)


#: the calendars this repository holds (section 4), in its order
HELD: tuple[Calendar, ...] = (
    Calendar("bls", ("vendor/stage2/data/releases_bls_all_2009_2025.csv",), "bls_timed"),
    Calendar("fomc_statements", _fomc_paths(), "fomc_statement"),
    Calendar("fomc_minutes", ("config/calendar_fomc_minutes.csv",), "fomc_minutes"),
    Calendar("bea_gdp", (_bea_path(),), "dated_et"),
)
#: the calendars added by the head's item 15 (c): (the `PENDING` name it answers, its `Calendar`) -- one entry each
ADDED: tuple[tuple[str, Calendar], ...] = ()


def declared(added: Sequence[tuple[str, Calendar]] | None = None) -> tuple[Calendar, ...]:
    """The declared list: `HELD`, then the added entries; refused while a `PENDING` name has no entry, or an entry
    answers no `PENDING` name, or a name repeats."""
    add = tuple(ADDED if added is None else added)
    unknown = [p for p, _ in add if p not in PENDING]
    if unknown:
        raise _r(f"an added calendar answers no name of section 4's list: {unknown}")
    missing = [p for p in PENDING if p not in {q for q, _ in add}]
    if missing:
        raise _r(f"{len(missing)} release calendar(s) of section 4's list are not added (the head's item 15 (c)): "
                 f"{missing}: every run refuses until they are")
    cals = HELD + tuple(c for _, c in add)
    names = [c.name for c in cals]
    if len(set(names)) != len(names):
        raise _r(f"a calendar name repeats: {names}")
    return cals


# ------------------------------------------------------------------------------------------------ the readers


@dataclass(frozen=True)
class Release:
    day: str               # ISO date (ET), the trading day it falls in
    time_et: str           # HH:MM, 24-hour ET
    source: str            # the calendar's name
    title: str = ""
    flags: frozenset = field(default_factory=frozenset)


def _rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    head = [x for x in lines if x.startswith("#")]
    body = [x for x in lines if x and not x.startswith("#")]
    return head, list(csv.DictReader(body))


def _ampm(s: str) -> str:
    m = _AMPM.fullmatch(s.strip())
    if not m:
        raise _r(f"a time {s!r} is not 'HH:MM AM|PM'")
    h = int(m.group(1)) % 12 + (12 if m.group(3) == "PM" else 0)
    return f"{h:02d}:{m.group(2)}"


def _hhmm(s: str, what: str) -> str:
    if not _HHMM.fullmatch(str(s).strip()):
        raise _r(f"{what}: the time {s!r} is not HH:MM")
    return str(s).strip()


def read_calendar(cal: Calendar, root: Path, until: str, since: str = "0000-00-00"
                  ) -> tuple[list[Release], list[tuple[str, str]]]:
    """(its releases from `since` to `until`, the spans it covers) -- each row parsed by the calendar's reader; a row
    outside them dropped as parsed and never placed (nor its time read)."""
    rel: list[Release] = []
    spans: list[tuple[str, str]] = []
    for p in cal.paths:
        path = Path(root) / p
        if not path.is_file():
            raise _r(f"calendar {cal.name!r}: its file {p} does not exist")
        head, rows = _rows(path)
        htxt = " ".join(head)
        if cal.reader == "bls_timed":
            m = _YEARS.search(path.name)
            if not m:
                raise _r(f"{p} does not name the years it covers")
            a, b = m.group(1), m.group(2) or m.group(1)
            spans.append((f"{a}-01-01", f"{b}-12-31"))
            for r in rows:
                if not since <= str(r["date"]) <= until or not str(r.get("time_et") or "").strip():
                    continue
                rel.append(Release(str(r["date"]), _ampm(r["time_et"]), cal.name, str(r.get("release", ""))))
        elif cal.reader == "fomc_statement":
            got = _SPAN.findall(htxt)
            if not got:
                raise _r(f"{p}: its header states no span it covers")
            spans += got
            for r in rows:
                if not since <= str(r["date"]) <= until or any(w in str(r["meeting"]).lower() for w in _NOT_SCHEDULED):
                    continue
                m = _RELEASE.search(r.get("release_line") or "")
                if not m:
                    raise _r(f"{p}: the scheduled statement of {r['date']} prints no release time; its window cannot "
                             "be placed")
                h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "p" else 0)
                flags = frozenset({"press_conference"}) if str(r.get("press_conference", "")).strip() == "1" else \
                    frozenset()
                rel.append(Release(str(r["date"]), f"{h:02d}:{m.group(2)}", cal.name, str(r["meeting"]), flags))
        elif cal.reader == "fomc_minutes":
            m = _WINDOW_SPAN.search(htxt)
            if not m:
                raise _r(f"{p}: its header states no window it covers")
            spans.append((m.group(1), m.group(2)))
            for r in rows:
                if not since <= str(r["release_date"]) <= until:
                    continue
                rel.append(Release(str(r["release_date"]), _hhmm(r["time_et"], p), cal.name, "FOMC minutes"))
        else:                                               # dated_et
            got = _SPAN.findall(htxt)
            if not got:
                raise _r(f"{p}: its header states no span it covers (`dated A..B`)")
            spans += got
            for r in rows:
                if not since <= str(r["date"]) <= until:
                    continue
                rel.append(Release(str(r["date"]), _hhmm(r["time_et"], p), cal.name, str(r.get("release", ""))))
    return rel, spans


def ct_slot(day: str, time_et: str) -> int:
    """The trading day's slot of a release at `time_et` (ET) on `day`: converted to CT on its own date, then
    `day_calendar.slot_of`."""
    from zoneinfo import ZoneInfo

    from extended import day_calendar as DC

    h, m = (int(x) for x in time_et.split(":"))
    d = date.fromisoformat(day)
    ct = datetime(d.year, d.month, d.day, h, m, tzinfo=ZoneInfo(NY)).astimezone(ZoneInfo(CT))
    if ct.date() != d:
        raise _r(f"a release at {time_et} ET on {day} falls on another CT date")
    return int(DC.slot_of(f"{ct.hour:02d}:{ct.minute:02d}"))


# ------------------------------------------------------------------------------------------------ the rule


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@dataclass(frozen=True)
class NewsRule:
    by_day: Mapping[str, tuple[Any, ...]]
    key: Mapping[str, Any]
    calendars: tuple[str, ...]

    @property
    def digest(self) -> str:
        return key_digest(self.key)

    def windows(self, day: str) -> tuple[Any, ...]:
        return self.by_day.get(str(day), ())

    def news_windows(self, days: Sequence[str]) -> Callable[[int], tuple[Any, ...]]:
        ds = tuple(str(d) for d in days)
        return lambda i: self.windows(ds[int(i)])


def key_digest(key: Mapping[str, Any]) -> str:
    return hashlib.sha256(json.dumps(key, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def load(days: Sequence[str], *, root: Path | None = None, calendars: Sequence[Calendar] | None = None,
         tier1: Any = None) -> NewsRule:
    """The rule on `days` (ISO dates, the trading days a run reads): every release of the declared calendars and the
    Tier 1 events, each a window of the Tier 1 record's minutes before and after, both ends inside. `calendars` and
    `tier1` default to `declared()` and `tier1_window.load()` (a test hands planted ones)."""
    from extended import ROOT
    from extended import day_calendar as DC
    from extended import tier1_window as TW
    from extended import triggers as T

    root = Path(root or ROOT)
    ds = sorted({str(d) for d in days})
    if not ds:
        raise _r("the rule is built on at least one day")
    cals = tuple(declared() if calendars is None else calendars)
    tw = TW.load() if tier1 is None else tier1
    before, after = int(tw.before_min), int(tw.after_min)
    unplaced = [ev.name for ev in tw.events if ev.name not in TIER1_MATCH]
    if unplaced:
        raise _r(f"the Tier 1 record lists events no declared match places: {unplaced} (never guessed)")
    by_day: dict[str, list[Any]] = {d: [] for d in ds}
    files: dict[str, str] = {}
    releases: dict[str, list[Release]] = {}
    for cal in cals:
        rel, spans = read_calendar(cal, root, ds[-1], ds[0])
        for d in ds:
            if not any(a <= d <= b for a, b in spans):
                raise _r(f"calendar {cal.name!r} does not cover {d} (its spans {spans[:3]})")
        for p in cal.paths:
            files[p] = _sha(root / p)
        releases[cal.name] = rel
        for r in rel:
            if r.day in by_day:
                by_day[r.day].append(T.release_window(ct_slot(r.day, r.time_et), before, after, cal.name))
    for ev in tw.events:
        cname, match = TIER1_MATCH[ev.name]
        if cname not in releases:
            raise _r(f"the Tier 1 event {ev.name!r} is placed on the calendar {cname!r}, which is not declared")
        slot = int(DC.slot_of(ev.announcement_ct))
        for r in releases[cname]:
            hit = match is None or (match in r.flags) or r.title.startswith(match)
            if hit and r.day in by_day:
                by_day[r.day].append(T.release_window(slot, before, after, TW.KEY))
    key = {"rule": RULE_NAME, "calendars": [c.name for c in cals],
           "tier1": {"key": TW.KEY, "status": str(getattr(tw, "status", "")), "date_read": str(getattr(tw, "date_read",
                                                                                                         "")),
                     "before_min": before, "after_min": after},
           "files": dict(sorted(files.items()))}
    out = {d: tuple(sorted(set(w), key=lambda x: (x.first, x.last, x.source))) for d, w in by_day.items()}
    return NewsRule(out, key, tuple(c.name for c in cals))


def blocked(rule: NewsRule, day: str, slot: int) -> bool:
    """Whether an entry at `slot` on `day` lies inside a no-entry window (both ends inside)."""
    return any(w.contains(int(slot)) for w in rule.windows(day))


def deciding_files(calendars: Sequence[Calendar] | None = None) -> tuple[str, ...]:
    """Every calendar file the rule reads -- each joins the declaration's deciding-files line."""
    cals = HELD if calendars is None else tuple(calendars)
    return tuple(p for c in cals for p in c.paths)


# ------------------------------------------------------------------------------------------------ (vi), (vii)


def check_one_calendar(arm_keys: Mapping[str, Mapping[str, Any]]) -> str:
    """(vi) Refused unless every arm -- every grid cell and every baseline's survey arm -- reads one calendar (equal
    keys); returns its digest."""
    digests = {a: key_digest(k) for a, k in arm_keys.items()}
    if len(set(digests.values())) != 1:
        first = next(iter(digests.values()))
        off = sorted(a for a, d in digests.items() if d != first)
        raise _r(f"the arms do not read one news calendar: {off} differ from {next(iter(digests))!r} (item 14 (vi))")
    return next(iter(digests.values()))


def _flat(x: Any, pre: str = "") -> dict[str, Any]:
    if isinstance(x, Mapping):
        out: dict[str, Any] = {}
        for k, v in x.items():
            out.update(_flat(v, f"{pre}.{k}" if pre else str(k)))
        return out
    return {pre: x}


def job_diff(registered: Mapping[str, Any], survey: Mapping[str, Any], named: Iterable[str], *,
             printer: Callable[[str], None] | None = print) -> list[str]:
    """(vii) The keys a baseline's survey job differs from its registered job on (nested keys dotted, a key on one side
    only counted), printed; refused when any is not named (a named key covers its nested keys)."""
    a, b = _flat(registered), _flat(survey)
    diff = sorted(k for k in set(a) | set(b) if k not in a or k not in b or not _eq(a[k], b[k]))
    names = tuple(named)
    if printer is not None:
        for k in diff:
            printer(f"job-diff: {k}: registered {a.get(k, '<absent>')!r} -> survey {b.get(k, '<absent>')!r}")
    off = [k for k in diff if not any(k == n or k.startswith(n + ".") for n in names)]
    if off:
        raise _r(f"the baseline's survey job differs from its registered job off its named keys: {off[:5]} (item 14 "
                 "(vii))")
    return diff


def _eq(x: Any, y: Any) -> bool:
    try:
        return bool(x == y)
    except Exception:                                       # noqa: BLE001 -- arrays and the like compare by bytes
        return repr(x) == repr(y)


def day_kind_check(registered: Mapping[str, str], survey: Mapping[str, str], *, day_kind_named: bool) -> list[str]:
    """(vii) The search-year days whose kind differs between the registered arm and the survey arm; refused unless the
    day kind is a named changed key on that baseline's rows. A day on one side only refuses."""
    if set(registered) != set(survey):
        raise _r("the survey arm and the registered arm read other days")
    moved = sorted(d for d in registered if registered[d] != survey[d])
    if moved and not day_kind_named:
        raise _r(f"{len(moved)} day(s) change kind with the calendar, first {moved[0]} ({registered[moved[0]]!r} -> "
                 f"{survey[moved[0]]!r}), and the day kind is not a named changed key (item 14 (vii))")
    return moved


__all__ = ["TASK", "RULE_NAME", "READERS", "PENDING", "TIER1_MATCH", "NewsRuleRefused", "Calendar", "HELD", "ADDED",
           "declared", "Release", "read_calendar", "ct_slot", "NewsRule", "key_digest", "load", "blocked",
           "deciding_files", "check_one_calendar", "job_diff", "day_kind_check"]

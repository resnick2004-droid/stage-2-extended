"""Q-234a (E-313; F-13 item 7): the calendar of the Bureau of Economic Analysis' national "Gross Domestic Product"
release days inside NQ's development window, 2020-01-02 to 2026-07-16, `config/calendar_bea_gdp_releases.csv`, with each
release's time -- a calendar fixed in advance, as E-029 fixed the early closes and Q-79 the FOMC minutes.

    from extended import calendar_bea_gdp as M
    rows = M.read_calendar(M.CALENDAR_CSV)   # [{"release_date", "time_et", "time_ct", "reference", "estimate", ...}]
    days = M.release_days()                  # [date, ...], sorted

The values were read from bea.gov pages fetched raw on 2026-12-01 (the file's header names each source). Nothing loads
this file into any runner: it is verified under its own decision row before it is loaded. The loader REFUSES a file
with a date outside the window or on/after 2026-07-17 (the confirmation window), a weekend day, a duplicate or unsorted
date, a time other than 08:30 ET, an estimate word outside `ESTIMATES`, a non-bea.gov source or another header.

Nothing here draws randomness; nothing reads a bar.
"""
from __future__ import annotations

import csv
import hashlib
import re
from datetime import date
from pathlib import Path

from extended import ROOT
from extended.calendar_early_closes import CONFIRMATION_START, WINDOW_END, WINDOW_START
from extended.calendar_fomc_minutes import et_to_ct

CALENDAR_CSV = ROOT / "config" / "calendar_bea_gdp_releases.csv"
COLUMNS = ("release_date", "time_et", "time_ct", "reference", "estimate", "update", "source_url", "accessed")
#: every release page read prints "8:30 a.m." Eastern: the only time this calendar vouches for
RELEASE_TIME_ET = "08:30"
ESTIMATES = ("advance", "second", "third", "initial", "updated")
UPDATES = ("", "annual update", "comprehensive update")
SOURCE_PREFIX = "https://www.bea.gov/news/"

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_REFERENCE = re.compile(r"^Q[1-4] \d{4}$")


def _iso(s: str, what: str) -> date:
    if not _ISO.match(s):
        raise ValueError(f"{what} is not a YYYY-MM-DD date: {s!r}")
    return date.fromisoformat(s)


def file_sha256(path: Path = CALENDAR_CSV) -> str:
    """The sha256 of the file's LF text."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Refuse what the module docstring lists; return the rows unchanged."""
    if not rows:
        raise ValueError("no rows")
    prev = None
    for r in rows:
        if None in r or None in r.values() or set(r) != set(COLUMNS):
            raise ValueError(f"a row of the wrong width or header: {r}")
        d = _iso(r["release_date"], "release_date")
        _iso(r["accessed"], "accessed")
        if d >= CONFIRMATION_START:
            raise ValueError(f"{d} lies in NQ's reserve (from {CONFIRMATION_START}): never in this calendar")
        if not WINDOW_START <= d <= WINDOW_END:
            raise ValueError(f"{d} lies outside {WINDOW_START}..{WINDOW_END}")
        if d.weekday() > 4:
            raise ValueError(f"{d} is a weekend day")
        if prev is not None and d <= prev:
            raise ValueError(f"release dates not sorted, or a date twice: {prev} then {d}")
        prev = d
        if r["time_et"] != RELEASE_TIME_ET:
            raise ValueError(f"{d}: release time {r['time_et']!r} ET; the pages read print 8:30 a.m. only")
        if r["time_ct"] != et_to_ct(r["release_date"], r["time_et"]):
            raise ValueError(f"{d}: time_ct {r['time_ct']!r} is not the Chicago time of {r['time_et']} ET")
        if not _REFERENCE.match(r["reference"]):
            raise ValueError(f"{d}: reference {r['reference']!r} is not 'Q<n> <year>'")
        if r["estimate"] not in ESTIMATES:
            raise ValueError(f"{d}: estimate {r['estimate']!r} not in {ESTIMATES}")
        if r["update"] not in UPDATES:
            raise ValueError(f"{d}: update {r['update']!r} not in {UPDATES}")
        if not r["source_url"].startswith(SOURCE_PREFIX):
            raise ValueError(f"{d}: {r['source_url']!r} is not a {SOURCE_PREFIX} page")
    return rows


def read_calendar(path: Path = CALENDAR_CSV) -> list[dict[str, str]]:
    """The calendar's rows as dicts of strings, in file order (the '#' header skipped), checked by `check_rows`."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    body = [ln for ln in lines if ln and not ln.startswith("#")]
    if not body or body[0] != ",".join(COLUMNS):
        raise ValueError(f"{path}: header {body[:1]} is not {','.join(COLUMNS)}")
    return check_rows(list(csv.DictReader(body)))


def release_days(path: Path = CALENDAR_CSV) -> list[date]:
    """The release days, sorted."""
    return sorted(date.fromisoformat(r["release_date"]) for r in read_calendar(path))


__all__ = ["WINDOW_START", "WINDOW_END", "CONFIRMATION_START", "CALENDAR_CSV", "COLUMNS", "RELEASE_TIME_ET",
           "ESTIMATES", "UPDATES", "file_sha256", "check_rows", "read_calendar", "release_days"]

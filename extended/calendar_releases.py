"""Q-291 (F-13 head item 15 (c)): the release calendars the repository did not hold, one file per publisher series,
`config/calendar_<slug>_releases.csv`, inside the SEARCH YEARS only, 2020-01-02 to 2023-12-29 (nothing from 2024-01-02 on;
nothing from 2026-07-17, NQ's reserve).

    from extended import calendar_releases as M
    rows = M.read_calendar("eia_wpsr")      # [{"release_date", "time_et", "time_ct", "reference", "time_basis", ...}]
    days = M.release_days("eia_wpsr")       # [date, ...], sorted

Each file's '#' header names every page used and its read date. A row's time is `unstated` where no official page read
states it (never guessed); `time_basis` says where a stated time comes from. Nothing loads these files into any runner:
each is verified under its own decision row first. The loader REFUSES a date outside the search years or in the
reserve, a weekend day, a duplicate or unsorted date, a bad time or a time_ct that is not the Chicago time of time_et,
an unknown time_basis (or `unstated` on one side only), a source on another host than the series' publisher, or another header.

Nothing here draws randomness; nothing reads a bar.
"""
from __future__ import annotations

import csv
import hashlib
import re
from datetime import date
from pathlib import Path

from extended import ROOT
from extended.calendar_early_closes import CONFIRMATION_START
from extended.calendar_fomc_minutes import et_to_ct

SEARCH_START = date(2020, 1, 2)
SEARCH_END = date(2023, 12, 29)
COLUMNS = ("release_date", "time_et", "time_ct", "reference", "time_basis", "source_url", "accessed")
TIME_BASES = ("release_page", "listing", "standard_stated", "unstated")
UNSTATED = "unstated"

#: slug -> the publisher's source host prefix(es)
SOURCES: dict[str, tuple[str, ...]] = {
    "eia_wpsr": ("https://www.eia.gov/",),
    "dol_ui_claims": ("https://oui.doleta.gov/",),
    "census_advance_retail_sales": ("https://www.census.gov/",),
    "census_advance_durable_goods": ("https://www.census.gov/",),
    "census_new_residential_construction": ("https://www.census.gov/",),
    "census_new_residential_sales": ("https://www.census.gov/",),
    "census_construction_spending": ("https://www.census.gov/",),
    "census_factory_orders": ("https://www.census.gov/",),
    "bea_personal_income_outlays": ("https://www.bea.gov/",),
    "bea_intl_trade": ("https://www.bea.gov/",),
    "umich_sentiment": ("https://data.sca.isr.umich.edu/",),
    "conference_board_confidence": ("https://www.conference-board.org/",),
}

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HHMM = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def csv_path(slug: str) -> Path:
    if slug not in SOURCES:
        raise ValueError(f"unknown calendar {slug!r}")
    return ROOT / "config" / f"calendar_{slug}_releases.csv"


def _iso(s: str, what: str) -> date:
    if not _ISO.match(s):
        raise ValueError(f"{what} is not a YYYY-MM-DD date: {s!r}")
    return date.fromisoformat(s)


def file_sha256(slug: str) -> str:
    """The sha256 of the file's LF text."""
    return hashlib.sha256(csv_path(slug).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_rows(rows: list[dict[str, str]], slug: str) -> list[dict[str, str]]:
    """Refuse what the module docstring lists; return the rows unchanged."""
    if slug not in SOURCES:
        raise ValueError(f"unknown calendar {slug!r}")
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
        if not SEARCH_START <= d <= SEARCH_END:
            raise ValueError(f"{d} lies outside the search years {SEARCH_START}..{SEARCH_END}")
        if d.weekday() > 4:
            raise ValueError(f"{d} is a weekend day")
        if prev is not None and d <= prev:
            raise ValueError(f"release dates not sorted, or a date twice: {prev} then {d}")
        prev = d
        if r["time_basis"] not in TIME_BASES:
            raise ValueError(f"{d}: time_basis {r['time_basis']!r} not in {TIME_BASES}")
        if (r["time_basis"] == UNSTATED) != (r["time_et"] == UNSTATED) or (r["time_et"] == UNSTATED) != (r["time_ct"] == UNSTATED):
            raise ValueError(f"{d}: unstated must hold for time_basis, time_et and time_ct together")
        if r["time_et"] != UNSTATED:
            if not _HHMM.match(r["time_et"]):
                raise ValueError(f"{d}: time_et {r['time_et']!r} is not HH:MM")
            if r["time_ct"] != et_to_ct(r["release_date"], r["time_et"]):
                raise ValueError(f"{d}: time_ct {r['time_ct']!r} is not the Chicago time of {r['time_et']} ET")
        if not r["reference"].strip():
            raise ValueError(f"{d}: empty reference")
        if not r["source_url"].startswith(SOURCES[slug]):
            raise ValueError(f"{d}: {r['source_url']!r} is not a page of {SOURCES[slug]}")
    return rows


def read_calendar(slug: str, path: Path | None = None) -> list[dict[str, str]]:
    """The calendar's rows as dicts of strings, in file order (the '#' header skipped), checked by `check_rows`."""
    lines = Path(path or csv_path(slug)).read_text(encoding="utf-8").splitlines()
    body = [ln for ln in lines if ln and not ln.startswith("#")]
    if not body or body[0] != ",".join(COLUMNS):
        raise ValueError(f"{slug}: header {body[:1]} is not {','.join(COLUMNS)}")
    return check_rows(list(csv.DictReader(body)), slug)


def release_days(slug: str, path: Path | None = None) -> list[date]:
    """The release days, sorted."""
    return sorted(date.fromisoformat(r["release_date"]) for r in read_calendar(slug, path))


__all__ = ["SEARCH_START", "SEARCH_END", "CONFIRMATION_START", "COLUMNS", "TIME_BASES", "UNSTATED", "SOURCES",
           "csv_path", "file_sha256", "check_rows", "read_calendar", "release_days"]

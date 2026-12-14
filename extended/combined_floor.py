"""Q-297b fix round 1 (the red team's point 7 note; the lead's ruling: conduct tier 1 is hard): **the combined survey's
major-news floor counts Topstep's Tier 1 events** -- section 4's calendar of release minutes (`survey_parts.load_news`:
BLS 08:30 ET days, scheduled FOMC statements, BEA's GDP releases) with every Tier 1 event of Topstep's record
(`tier1_window.load()`: CPI, the FOMC rate decision and press conference, NFP, PPI) at its announcement minute on the
days its calendar names, so the FOMC press conference minute (13:30 CT) is counted.

    from extended import combined_floor as CF
    cal = CF.floor_calendar()          # the floor's NewsCalendar: load_news's minutes and the Tier 1 events'
    m3 = CF.m3_spec()                  # M3's spec on the same minutes (combined_news.M3Spec)

**The days** (`tier1_minutes`): an FOMC event (its name names the FOMC) on every scheduled FOMC statement day the
vendored statement files list (the New York dates of `survey_parts.fomc_minutes`); every other event (CPI, NFP, PPI,
BLS's releases) on every BLS 08:30 ET release day (`survey_parts.bls_minutes`) -- a superset of each report's own days,
at a minute the floor already counts there (07:30 CT is 08:30 ET; refused were it not), so the BLS rows add nothing and
the FOMC rows add the press conference. The announcement's 24-hour CT clock is read in `America/Chicago`. **The
coverage** is `load_news`'s: an FOMC event's day lies in the FOMC files' spans and a BLS event's in BLS's. **Why
here**, not in `survey_parts`: the floor's module is F-13's too (its deciding files, shelved under E-384 (1)), and this
family's floor is its own; the combined runner's world reads this calendar (`combined_engine.CombinedRunner.world`),
M3 stands aside on its minutes, and `survey.news_check` reads the report built on it. **BEA's landed calendar**
(the red team's m-5, landed in fix round 1): the floor reads it only declared (`survey_parts.BEA_DECLARED`) and only
at its pin (`BEA_SHA256`, the sha256 of its LF text, which `tests/test_combined_floor.py` holds to
`scripts/bea_gdp_derive.py`'s derivation): an absent or edited file refuses (`FloorRefused`). Light: the vendored calendars,
BEA's derived calendar and the Tier 1 record; no bar.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Any

TASK = "Q-297b"
CT_ZONE = "America/Chicago"
#: the Tier 1 events read on the FOMC statement days (their names name the FOMC); every other on BLS 08:30 days
FOMC_WORD = "FOMC"
#: the landed BEA calendar's pin (`survey_parts.BEA_CALENDAR`): the sha256 of its LF text, the derivation's
BEA_SHA256 = "b1834b247f587ad36c00e19e46c98b4787fc75d9b81cfebf67b6c6d101704d15"


class FloorRefused(RuntimeError):
    """A Tier 1 event the floor's calendars cannot place, or a minute the BLS days do not already count."""


def _ct_epoch(d: date, hhmm: str) -> int:
    from zoneinfo import ZoneInfo

    hh, mm = (int(x) for x in str(hhmm).split(":"))
    return int(datetime(d.year, d.month, d.day, hh, mm, tzinfo=ZoneInfo(CT_ZONE)).timestamp())


def _ny_dates(minutes: Any) -> list[date]:
    from extended import survey_parts as SP

    return sorted({SP._ny_date(int(m)) for m in minutes})


def tier1_minutes(window: Any = None, root: Any = None) -> dict[str, tuple[int, ...]]:
    """Each Tier 1 event's minutes on its days (the module docstring), by event name."""
    from pathlib import Path

    from extended import VENDOR_STAGE2
    from extended import survey_parts as SP
    from extended import tier1_window as TW

    w = TW.load() if window is None else window
    base = Path(root) if root is not None else VENDOR_STAGE2
    b_m, _ = SP.bls_minutes([base / x for x in SP.BLS_FILES])
    f_m, _ = SP.fomc_minutes([base / x for x in SP.FOMC_FILES])
    bls_days, fomc_days, bls_set = _ny_dates(b_m), _ny_dates(f_m), set(int(x) for x in b_m)
    out: dict[str, tuple[int, ...]] = {}
    for ev in w.events:
        fomc = FOMC_WORD in str(ev.name)
        mins = tuple(sorted(_ct_epoch(d, ev.announcement_ct) for d in (fomc_days if fomc else bls_days)))
        if not fomc and not set(mins) <= bls_set:
            raise FloorRefused(f"REFUSED: the Tier 1 event {ev.name!r} at {ev.announcement_ct} CT is not the BLS 08:30 "
                               "ET minute the floor counts on its days: its own days are not on the floor's calendars")
        out[str(ev.name)] = mins
    if not any(FOMC_WORD in k for k in out):
        raise FloorRefused("REFUSED: the Tier 1 record names no FOMC event")
    return out


def bea_problem() -> str | None:
    """BEA's landed calendar against its declaration and pin: None when declared, present and at `BEA_SHA256`."""
    import hashlib

    from extended import ROOT
    from extended import survey_parts as SP

    p = ROOT / SP.BEA_CALENDAR
    if not SP.BEA_DECLARED:
        return "BEA's calendar is not declared (survey_parts.BEA_DECLARED False)"
    if not p.is_file():
        return f"{SP.BEA_CALENDAR} is absent"
    got = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if got != BEA_SHA256:
        return f"{SP.BEA_CALENDAR} is not the landed derivation (LF sha256 {got}, pinned {BEA_SHA256})"
    return None


def floor_calendar(root: Any = None, window: Any = None) -> Any:
    """The floor's calendar (`survey_parts.NewsCalendar`): `load_news`'s minutes and every Tier 1 event's, its
    coverage `load_news`'s; refused unless BEA's landed calendar holds (`bea_problem`)."""
    from extended import survey_parts as SP

    why = bea_problem()
    if why is not None:
        raise FloorRefused(f"REFUSED (m-5): the major-news floor's BEA calendar: {why}")
    cal = SP.load_news(root=root)
    extra = set()
    for mins in tier1_minutes(window, root).values():
        extra |= set(mins)
    return SP.NewsCalendar(tuple(sorted(set(int(x) for x in cal.minutes) | extra)), dict(cal.coverage))


def m3_spec(root: Any = None, window: Any = None) -> Any:
    """M3's spec on the floor's minutes (`combined_news.M3Spec.of`)."""
    from extended import combined_news as CN

    return CN.M3Spec.of(floor_calendar(root, window))


__all__ = ["TASK", "CT_ZONE", "FOMC_WORD", "BEA_SHA256", "FloorRefused", "tier1_minutes", "bea_problem",
           "floor_calendar", "m3_spec"]

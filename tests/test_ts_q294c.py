"""Q-294c: F-15 run 1 (clean run f15-run1 of c85d52a) died in stage A's supply ceiling -- `_prod_rank_sessions`
walked the ranking span by weekday arithmetic (`lever_space.trading_dates`) and asked `day_calendar.day_flags` about
Good Friday 2022-04-15, a weekday the exchange did not open and the store does not hold (`KeyError: ... is not a
stored trading day`). The fix counts only the stored trading days (`Sources.days`, the sessions the calendar holds)
and still lets a held-out or confirmation-window day raise.

The synthetic tests (fast tier) build a `day_calendar.Sources` by hand: the weekdays of the ranking span less four
weekday closures (`CLOSED`), two FOMC statement days and one scheduled early close. No bar is read and nothing draws
randomness. `test_the_real_calendar_enumerates_the_search_years` (marked `heavy`: it reads the bar store's manifest,
metadata only, no bar price) runs the fixed count and every calendar read of run 1's and run 2's day loops over the
stored days of 2020-01-02 to 2023-12-29 -- the lead runs it (the hand-back's command).
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from extended import day_calendar as DC
from extended import ts_runner as RN
from extended import ts_screen as TSS

D = date.fromisoformat
#: weekdays the synthetic store does not hold (the exchange shut all day): Good Friday 2022 first
CLOSED = ("2022-04-15", "2022-12-26", "2023-01-02", "2023-12-25")
FOMC = ("2022-03-16", "2023-07-26")
EARLY = "2022-11-25"                    # a scheduled close at 12:15 CT: a day-wide void under the journey's rules
FIRST, LAST = D("2021-11-01"), D(TSS.RANK_END)


def _weekdays(a: date, z: date) -> list[date]:
    out, d = [], a
    while d <= z:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _sources() -> DC.Sources:
    days = [d for d in _weekdays(FIRST, LAST) if d.isoformat() not in CLOSED]
    cal = {D(x): {"date": x, "kind": "holiday", "close_ct": ""} for x in CLOSED}
    cal[D(EARLY)] = {"date": EARLY, "kind": "early_close", "close_ct": "12:15"}
    flags = {d: {"missing_after_reopen": "0", "verdict": "OK", "void": "", "special": ""} for d in days}
    return DC.Sources(days, cal, frozenset(), frozenset(), {d: "15:59" for d in days}, frozenset(),
                      frozenset(D(x) for x in FOMC), flags)


def _expected(a: str, z: str) -> int:
    """The count from the construction alone: the stored days of [a, z] less the FOMC days and the early close."""
    out = {D(x) for x in (*FOMC, EARLY)}
    return sum(1 for d in _weekdays(D(a), D(z)) if d.isoformat() not in CLOSED and d not in out)


def test_the_synthetic_closures_are_what_crashed_run_1():
    """The positive control: each closure is a weekday inside the ranking span, and the calendar refuses it exactly as
    run 1's log shows -- so a count that asked about it would raise."""
    src = _sources()
    for x in CLOSED:
        d = D(x)
        assert d.weekday() < 5 and TSS.RANK_START <= x <= TSS.RANK_END
        with pytest.raises(KeyError, match="is not a stored trading day"):
            DC.day_flags(src, "NQ", d)


def test_run_1s_call_counts_only_stored_sessions(monkeypatch):
    """The call run 1 makes (`production_providers().rank_sessions()`, no argument) on the synthetic calendar: no
    error, and the count is the stored ranking-span days less the FOMC days and the void -- the closures skipped, not
    counted. Fails on c85d52a's code (the KeyError on 2022-04-15)."""
    src = _sources()
    monkeypatch.setattr(DC, "load_sources", lambda *a, **k: src)
    n = RN.production_providers(TSS.ROOT).rank_sessions()
    assert n == _expected(TSS.RANK_START, TSS.RANK_END)
    weekdays = len(_weekdays(D(TSS.RANK_START), D(TSS.RANK_END)))
    assert n == weekdays - len(CLOSED) - len(FOMC) - 1                     # each closure skipped, none counted


def test_a_short_span_around_good_friday():
    src = _sources()
    assert RN._prod_rank_sessions(src, "2022-04-11", "2022-04-22") == _expected("2022-04-11", "2022-04-22") == 9


def test_a_held_out_day_still_raises():
    src = _sources()
    with pytest.raises(DC.HeldOutDay):
        RN._prod_rank_sessions(src, "2023-12-26", "2024-01-03")
    with pytest.raises(DC.ConfirmationDay):
        RN._prod_rank_sessions(src, "2026-07-17", "2026-07-20")


def test_a_day_outside_the_calendars_sources_is_not_swallowed():
    """Only a non-stored day inside the search years is skipped; a span starting before them still raises."""
    src = _sources()
    with pytest.raises(KeyError):
        RN._prod_rank_sessions(src, "2019-12-30", "2020-01-03")


@pytest.mark.heavy
def test_the_real_calendar_enumerates_the_search_years():
    """Real calendar metadata (the bar store's manifest, Q-40's calendar, H2's flags; no bar price): the fixed count
    over the ranking span and over 2020-01-02 to 2023-12-29 runs without error, and every stored day of those years
    answers each calendar read run 1's and run 2's day loops make -- `day_flags` under every source's
    (reads_overnight, reads_0829) (`s1_range.day_table`, `survey_route.day_ranges`, `triggers.context_for`) and the
    news calendar's windows (`ts_news.NewsCalendar.windows_on`)."""
    from extended import s1_range as S1
    from extended import ts_news as NW

    if not DC.MANIFEST.is_file():
        pytest.skip(f"no bar store manifest at {DC.MANIFEST}")
    src = DC.load_sources()
    days = [d for d in src.days if DC.SEARCH_START <= d <= DC.SEARCH_END]
    reads = set(S1.VOID_RULE.values()) | {(False, False), (True, False), (True, True)}
    news = NW.load()
    for d in days:
        for ro, r0829 in sorted(reads):
            DC.day_flags(src, "NQ", d, reads_overnight=ro, reads_0829=r0829)
        news.windows_on(d)
    stored = [d for d in days if D(TSS.RANK_START) <= d <= D(TSS.RANK_END)]
    n = RN._prod_rank_sessions()
    assert 0 < n <= len(stored)
    assert RN._prod_rank_sessions(src, DC.SEARCH_START.isoformat(), DC.SEARCH_END.isoformat()) >= n

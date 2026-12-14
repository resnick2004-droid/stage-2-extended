"""Q-297b fix round 1: the combined survey's major-news floor (`extended/combined_floor.py`) -- the lead's ruling on
the red team's point 7 (conduct tier 1 is hard: the floor counts Topstep's Tier 1 events, the FOMC press conference
minute among them) and the red team's m-5 (BEA's derived calendar landed this round: declared, at its pin, the floor
refusing an absent or edited file). The vendored calendars, the landed BEA file and Topstep's Tier 1 record; no bar,
no outcome, no randomness.
"""
from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import combined_floor as CFL  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import tier1_window as TW  # noqa: E402

CT = ZoneInfo("America/Chicago")
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _ct(d: date, hh: int, mm: int) -> int:
    return int(datetime(d.year, d.month, d.day, hh, mm, tzinfo=CT).timestamp())


def _fomc_day(year: int) -> date:
    """The first scheduled FOMC statement day of `year` on the vendored files (New York date)."""
    f_m, _ = SP.fomc_minutes([_vendor() / x for x in SP.FOMC_FILES])
    return min(d for d in (SP._ny_date(int(m)) for m in f_m) if d.year == year)


def _vendor() -> Path:
    from extended import VENDOR_STAGE2

    return VENDOR_STAGE2


def _trade(entry: int, exit_: int, n: float = 3.0, mx: float = 3.0) -> dict:
    return {"entry_ts": entry, "exit_ts": exit_, "contracts_me": n, "max_me": mx}


@pytest.fixture(scope="module")
def floor():
    return CFL.floor_calendar()


def test_the_record_names_the_press_conference_at_1330_ct():
    evs = {e.name: e.announcement_ct for e in TW.load().events}
    pc = [n for n in evs if "FOMC" in n and "press" in n.lower()]
    assert len(pc) == 1 and evs[pc[0]] == "13:30"
    got = CFL.tier1_minutes()
    assert set(got) == set(evs)
    assert all(len(v) > 10 for v in got.values())


def test_a_full_size_position_into_the_press_conference_is_counted(floor):
    d = _fomc_day(2022)
    plain = SP.load_news()
    pc, stmt = _ct(d, 13, 30), _ct(d, 13, 0)
    assert stmt in plain.minutes and pc not in plain.minutes          # the statement alone before this round
    assert pc in floor.minutes and set(plain.minutes) <= set(floor.minutes)
    held = _trade(_ct(d, 13, 10), _ct(d, 13, 45))                      # full size, held into 13:30 CT
    assert SP.news_violations([held], plain) == []                     # the planted gap: not counted on load_news
    got = SP.news_violations([held], floor)
    assert len(got) == 1 and got[0]["minutes"] == [pc]
    assert SP.news_violations([_trade(_ct(d, 13, 10), _ct(d, 13, 45), n=2.0)], floor) == []   # under the maximum
    assert SP.news_violations([_trade(_ct(d, 13, 31), _ct(d, 13, 45))], floor) == []          # entered after it
    nxt = date.fromordinal(d.toordinal() + 1)                          # the next day, no FOMC: not counted
    assert SP.news_violations([_trade(_ct(nxt, 13, 10), _ct(nxt, 13, 45))], floor) == []
    rep = SP.news_report(floor)
    SP.news_add(rep, [held], floor, "test")
    assert rep["violations"] == 1 and sorted(rep["calendars"]) == sorted(SP.news_sources())


def test_the_bls_tier1_events_add_no_minute_and_an_unplaceable_event_refuses(floor):
    got = CFL.tier1_minutes()
    b_m, _ = SP.bls_minutes([_vendor() / x for x in SP.BLS_FILES])
    for name, mins in got.items():
        if "FOMC" not in name:
            assert set(mins) <= set(b_m), name
    w = TW.load()
    bad_ev = [e for e in w.events if "FOMC" not in e.name][0]           # planted: a BLS event moved off 07:30 CT
    moved = dataclasses.replace(w, events=tuple(dataclasses.replace(e, announcement_ct="09:00") if e is bad_ev else e
                                                for e in w.events))
    with pytest.raises(CFL.FloorRefused, match="not the BLS 08:30"):
        CFL.tier1_minutes(window=moved)
    no_fomc = dataclasses.replace(w, events=tuple(e for e in w.events if "FOMC" not in e.name))
    with pytest.raises(CFL.FloorRefused, match="no FOMC event"):
        CFL.tier1_minutes(window=no_fomc)
    assert floor.coverage == SP.load_news().coverage


def test_m3_reads_the_floors_minutes(floor):
    m3 = CFL.m3_spec()
    assert m3.minutes == tuple(int(x) for x in floor.minutes) and m3.calendars == tuple(sorted(floor.coverage))


# ------------------------------------------------------------------------------------------------ m-5: BEA landed


def test_bea_is_landed_declared_and_at_its_pin():
    assert SP.BEA_DECLARED is True and SP.news_sources() == ("bls", "fomc", "bea")
    p = ROOT / SP.BEA_CALENDAR
    spec = importlib.util.spec_from_file_location("_bea_gdp_derive_floor", ROOT / "scripts" / "bea_gdp_derive.py")
    D = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(D)
    assert hashlib.sha256(D.derive().encode("utf-8")).hexdigest() == CFL.BEA_SHA256
    assert hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == CFL.BEA_SHA256
    assert CFL.bea_problem() is None and "bea" in CFL.floor_calendar().coverage


def test_every_refusal_fires_on_an_absent_or_edited_file(tmp_path, monkeypatch):
    from extended import ROOT as XR

    src = (XR / SP.BEA_CALENDAR).read_bytes()
    fake = tmp_path / "repo"
    (fake / "config").mkdir(parents=True)
    monkeypatch.setattr("extended.ROOT", fake)
    with pytest.raises(CFL.FloorRefused, match="absent"):              # absent: the floor
        CFL.floor_calendar()
    with pytest.raises(SP.NewsRefused, match="does not exist"):        # absent: the loader
        SP.load_news()
    (fake / SP.BEA_CALENDAR).write_bytes(src.replace(b"2020-01-30", b"2020-01-31", 1))
    assert src.count(b"2020-01-30") == 1
    with pytest.raises(CFL.FloorRefused, match="not the landed derivation"):   # edited: the floor
        CFL.floor_calendar()
    (fake / SP.BEA_CALENDAR).write_bytes(src)
    assert CFL.bea_problem() is None                                   # the same bytes hold
    monkeypatch.setattr(SP, "BEA_DECLARED", False)
    with pytest.raises(CFL.FloorRefused, match="not declared"):        # undeclared: the floor
        CFL.floor_calendar()
    with pytest.raises(SP.NewsRefused, match="not declared"):          # present and undeclared: the loader
        SP.load_news()


def test_the_file_is_on_the_combined_drafts_deciding_line():
    from extended import reader as R

    files = set(R._deciding_files(DRAFT.read_text(encoding="utf-8")) or ())
    assert {SP.BEA_CALENDAR, "extended/combined_floor.py", "extended/combined_base.py",
            "extended/tier1_window.py"} <= files

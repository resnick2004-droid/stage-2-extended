"""Q-246 (Q-214's pin round, item 7; E-334 (2)): the major-news floor's BEA calendar, `config/calendar_bea_gdp.csv`,
derived only from the verified `config/calendar_bea_gdp_releases.csv` by `scripts/bea_gdp_derive.py`.

What is asserted (every file written to `tmp_path`; nothing written to `config/`):
- the derivation equals the verified file **row for row** -- each derived (date, time_et) the verified row's
  (release_date, time_et), in order, the count equal, nothing added or dropped;
- its header states the verified calendar's own window as its one span, and the source's sha256;
- `survey_parts.load_news` reads it and its BEA span is the development window, every BEA minute 08:30 ET on a
  verified release day;
- the script writes it, refuses to overwrite a different file and accepts an equal one;
- a positive control: a verified file with one row changed gives a different derivation.

Nothing here reads a bar; nothing draws randomness.
"""
from __future__ import annotations

import importlib.util
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from extended import calendar_bea_gdp as M
from extended import survey_parts as SP

ROOT = Path(__file__).resolve().parent.parent


def _script():
    spec = importlib.util.spec_from_file_location("bea_gdp_derive", ROOT / "scripts" / "bea_gdp_derive.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _rows(text: str) -> list[list[str]]:
    body = [x for x in text.splitlines() if x and not x.startswith("#")]
    assert body[0] == "date,time_et"
    return [x.split(",") for x in body[1:]]


def test_the_derivation_equals_the_verified_file_row_for_row():
    D = _script()
    text = D.derive()
    got = _rows(text)
    want = [[r["release_date"], r["time_et"]] for r in M.read_calendar()]
    assert got == want and len(got) == len(M.read_calendar())
    head = [x for x in text.splitlines() if x.startswith("#")]
    assert SP._SPAN.findall(" ".join(head)) == [(M.WINDOW_START.isoformat(), M.WINDOW_END.isoformat())]
    assert M.file_sha256() in " ".join(head) and "\r" not in text


def test_load_news_reads_the_derived_file_over_the_development_window(tmp_path):
    D = _script()
    p = tmp_path / "calendar_bea_gdp.csv"
    assert D.main(["--out", str(p)]) == 0
    cal = SP.load_news(bea=p)
    assert cal.coverage["bea"] == ((M.WINDOW_START, M.WINDOW_END),)
    assert cal.covers(M.WINDOW_START) and cal.covers(M.WINDOW_END)
    mins, _ = SP.bea_minutes(p)
    ny = ZoneInfo(SP.NEWS_ZONE)
    days = set(M.release_days())
    for t in mins:
        dt = datetime.fromtimestamp(t, tz=ny)
        assert (dt.hour, dt.minute) == (8, 30) and dt.date() in days
        assert t in set(cal.minutes)
    assert len(mins) == len(days)
    assert max(days) < date(2026, 7, 17)


def test_the_script_never_overwrites_a_landed_file(tmp_path):
    D = _script()
    p = tmp_path / "calendar_bea_gdp.csv"
    assert D.main(["--out", str(p)]) == 0
    assert D.main(["--out", str(p)]) == 0                     # equal: accepted, untouched
    p.write_text(p.read_text(encoding="utf-8").replace("08:30\n", "08:31\n", 1), encoding="utf-8", newline="\n")
    before = p.read_bytes()
    assert D.main(["--out", str(p)]) == 2 and p.read_bytes() == before


def test_a_changed_verified_row_changes_the_derivation(tmp_path):
    D = _script()
    src = M.CALENDAR_CSV.read_text(encoding="utf-8").replace("\r\n", "\n")
    first = M.read_calendar()[0]["release_date"]
    moved = date.fromisoformat(first).replace(day=date.fromisoformat(first).day - 1).isoformat()
    assert date.fromisoformat(moved).weekday() < 5
    alt = tmp_path / "releases.csv"
    alt.write_text(src.replace(f"\n{first},", f"\n{moved},", 1), encoding="utf-8", newline="\n")
    assert _rows(D.derive(alt))[0][0] == moved != _rows(D.derive())[0][0]
    with pytest.raises(ValueError):                           # the verified file's own checks run first
        D.derive(_bad(tmp_path, src))


def _bad(tmp_path, src: str) -> Path:
    p = tmp_path / "bad.csv"
    p.write_text(src.replace(",08:30,", ",09:30,", 1), encoding="utf-8", newline="\n")
    return p

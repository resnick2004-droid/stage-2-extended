"""Q-234a (E-313): the calendar of BEA national GDP release days, `config/calendar_bea_gdp_releases.csv`.

* the file against its pin (sha256 of the LF text, row count) and against lists typed from the raw bea.gov pages
  (per-year counts, the Q3 2025 replacement, the unissued 2025-10-30 absent);
* the loader's refusals on synthetic files (a date outside 2020-01-02..2026-07-16, from 2026-07-17, a weekend, a
  duplicate, unsorted, a wrong time, an unknown estimate, a non-bea.gov source, another header);
* a positive control: a good synthetic file loads, and the committed file loads.

Nothing here reads a bar; nothing draws randomness.
"""
from __future__ import annotations

import csv
from collections import Counter
from datetime import date

import pytest

from extended import calendar_bea_gdp as M

#: the file's pin (sha256 of its LF text) and row count
FILE_SHA256 = "87ab91f03b41f320feb30a6d3b32614a41338e6674a0d694e96f687f82d7f7b4"
N_ROWS = 77
#: typed from the raw pages (BEA news archive, schedule pages, 2026-12-01): releases a calendar year in the window
PER_YEAR = {2020: 12, 2021: 12, 2022: 12, 2023: 12, 2024: 12, 2025: 10, 2026: 7}

GOOD = {"release_date": "2024-01-25", "time_et": "08:30", "time_ct": "07:30", "reference": "Q4 2023",
        "estimate": "advance", "update": "", "source_url": "https://www.bea.gov/news/2024/x", "accessed": "2026-12-01"}


def _write(tmp_path, rows, header=M.COLUMNS):
    p = tmp_path / "cal.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        fh.write("# header comment\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r[c] for c in header])
    return p


def test_file_matches_pin_and_count():
    assert M.file_sha256() == FILE_SHA256
    rows = M.read_calendar()
    assert len(rows) == N_ROWS
    assert Counter(int(r["release_date"][:4]) for r in rows) == PER_YEAR


def test_file_content_independent_checks():
    rows = {r["release_date"]: r for r in M.read_calendar()}
    # positive controls typed from the raw pages
    assert rows["2020-01-30"]["estimate"] == "advance" and rows["2020-01-30"]["reference"] == "Q4 2019"
    assert rows["2025-12-23"]["estimate"] == "initial" and rows["2025-12-23"]["reference"] == "Q3 2025"
    assert rows["2026-01-22"]["estimate"] == "updated"
    assert rows["2026-06-25"]["estimate"] == "third" and rows["2026-06-25"]["reference"] == "Q1 2026"
    assert rows["2023-09-28"]["update"] == "comprehensive update"
    # listed on the 2025 schedule, never issued
    assert "2025-10-30" not in rows
    assert all(r["time_et"] == "08:30" and r["time_ct"] == "07:30" for r in rows.values())
    assert all(r["accessed"] == "2026-12-01" for r in rows.values())
    days = M.release_days()
    assert days == sorted(days) and len(set(days)) == len(days)
    assert days[0] == date(2020, 1, 30) and days[-1] == date(2026, 6, 25)
    assert all(d.weekday() < 5 for d in days)
    assert all(M.WINDOW_START <= d <= M.WINDOW_END for d in days) and all(d < M.CONFIRMATION_START for d in days)


def test_positive_control_synthetic_loads(tmp_path):
    rows = M.read_calendar(_write(tmp_path, [GOOD]))
    assert [r["release_date"] for r in rows] == ["2024-01-25"]


@pytest.mark.parametrize("change,fragment", [
    ({"release_date": "2020-01-01"}, "outside"),
    ({"release_date": "2026-07-17"}, "reserve"),
    ({"release_date": "2026-12-23"}, "reserve"),
    ({"release_date": "2024-01-27"}, "weekend"),
    ({"release_date": "2024-1-25"}, "YYYY-MM-DD"),
    ({"time_et": "09:30", "time_ct": "08:30"}, "8:30"),
    ({"time_ct": "08:30"}, "Chicago"),
    ({"estimate": "preliminary"}, "estimate"),
    ({"update": "revision"}, "update"),
    ({"reference": "4Q 2023"}, "reference"),
    ({"source_url": "https://example.com/news/x"}, "bea.gov"),
])
def test_loader_refuses_bad_row(tmp_path, change, fragment):
    with pytest.raises(ValueError, match=fragment):
        M.read_calendar(_write(tmp_path, [{**GOOD, **change}]))


def test_loader_refuses_duplicate_unsorted_header_and_empty(tmp_path):
    later = {**GOOD, "release_date": "2024-02-28"}
    with pytest.raises(ValueError, match="twice"):
        M.read_calendar(_write(tmp_path, [GOOD, GOOD]))
    with pytest.raises(ValueError, match="sorted"):
        M.read_calendar(_write(tmp_path, [later, GOOD]))
    with pytest.raises(ValueError, match="header"):
        M.read_calendar(_write(tmp_path, [GOOD], header=M.COLUMNS[::-1]))
    with pytest.raises(ValueError):
        M.read_calendar(_write(tmp_path, []))

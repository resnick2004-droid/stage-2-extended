"""Q-291: the twelve release-calendar files `config/calendar_<slug>_releases.csv` (search years 2020-01-02..2023-12-29).

* each file against its pin (sha256 of the LF text, row count, rows a year, unstated count);
* controls typed from the raw publisher pages (not from the files): known dates and times, the off-weekday exceptions;
* the loader's refusals on synthetic files (outside the search years, reserve, weekend, duplicate, unsorted, a bad time,
  a time_ct that is not Chicago's, an unknown basis, unstated on one side, a foreign host, another header);
* a positive control: a good synthetic file loads.

Nothing here reads a bar; nothing draws randomness.
"""
from __future__ import annotations

import csv
from collections import Counter
from datetime import date

import pytest

from extended import calendar_releases as M

YEARS4 = {2020: 12, 2021: 12, 2022: 12, 2023: 12}
#: slug -> (sha256 of the LF text, rows, rows a year, rows with an unstated time)
PINS = {
    "eia_wpsr": ("d0400f40a6ba2ca178151b29e981e01dde4ceb977137e6fe808d84110d97fb70", 207, {2020: 53, 2021: 52, 2022: 51, 2023: 51}, 29),
    "dol_ui_claims": ("8e59dc19bab695f2ce7b4962f23b284546b81e45d0a709b71547bc226c02abf0", 209, {2020: 53, 2021: 52, 2022: 52, 2023: 52}, 0),
    "census_advance_retail_sales": ("55d0ca26d79e9adb8f6bab4a9447f50565bafedbd1166711ec2a69ec4235851c", 48, YEARS4, 0),
    "census_advance_durable_goods": ("e5ee3f97a92f6aeaa91fead1787d1424ca79de3ee50979c800f501cc1907cde3", 48, YEARS4, 0),
    "census_new_residential_construction": ("74bd3aee101d7fb97ef091d0de907e4b719a4c16b67d6d368001adfe6b76d175", 48, YEARS4, 0),
    "census_new_residential_sales": ("af53bf73261a825c0bfbd3393ec2efa1162f17b9ac18736f74e42fabb495cb90", 48, YEARS4, 0),
    "census_construction_spending": ("6360e9c40c302be3c6f98fefdbadd274eb5a76b83b6493acf91c058967cfc61d", 48, YEARS4, 0),
    "census_factory_orders": ("a704eb53cd5a51cdef2301b54bd1d9dc72419bf5c6c66124d5fb8c27b096f6e0", 48, YEARS4, 0),
    "bea_personal_income_outlays": ("d66e019fbfd0dbfe75a7135676bddca4b280c100e0234cc238e8200d434c2136", 48, YEARS4, 0),
    "bea_intl_trade": ("9032c898e42349407d4c93b989cca99ac6c726ea8a20a00ed310001619c13646", 48, YEARS4, 0),
    "umich_sentiment": ("116c365efda005adf11094fcf0458e5fbd57d2e34c7eae45130aec7897ee322d", 96, {2020: 24, 2021: 24, 2022: 24, 2023: 24}, 0),
    "conference_board_confidence": ("05da933a959b6288b2576423f62887937946d4328ea566aa209b4bdf8eff4971", 12, {2022: 3, 2023: 9}, 0),
}
#: slug -> {date: time_et} typed from the raw publisher pages / listings / archive (2026-12-08)
CONTROLS = {
    "eia_wpsr": {"2022-01-26": "10:30", "2020-01-03": "unstated", "2022-01-20": "unstated", "2023-12-28": "unstated"},
    "dol_ui_claims": {"2020-01-02": "08:30", "2020-11-25": "08:30", "2022-12-29": "08:30", "2021-11-10": "08:30"},
    "census_advance_retail_sales": {"2020-01-16": "08:30"},
    "census_advance_durable_goods": {"2023-07-27": "08:30"},
    "census_new_residential_construction": {"2023-07-19": "08:30"},
    "census_new_residential_sales": {"2023-07-26": "10:00"},
    "census_construction_spending": {"2022-01-03": "10:00"},
    "census_factory_orders": {"2022-01-06": "10:00"},
    "bea_personal_income_outlays": {"2021-10-29": "08:30", "2020-11-25": "10:00", "2021-11-24": "08:30", "2023-10-27": "08:30"},
    "bea_intl_trade": {"2022-01-06": "08:30", "2023-10-05": "08:30", "2020-06-04": "08:30"},
    "umich_sentiment": {"2022-10-14": "10:00", "2022-10-28": "10:00", "2022-11-23": "10:00"},
    "conference_board_confidence": {"2022-12-21": "10:00", "2023-01-31": "10:00", "2022-11-29": "10:00"},
}
#: a date a series must NOT have (read as not issued that day)
ABSENT = {"eia_wpsr": ["2022-01-19", "2022-01-27"], "umich_sentiment": ["2019-12-20"], "dol_ui_claims": ["2020-11-26"]}

GOOD = {"release_date": "2022-01-26", "time_et": "10:30", "time_ct": "09:30", "reference": "x",
        "time_basis": "standard_stated", "source_url": "https://www.eia.gov/p", "accessed": "2026-12-08"}


def _write(tmp_path, rows, header=M.COLUMNS):
    p = tmp_path / "cal.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        fh.write("# header comment\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r[c] for c in header])
    return p


@pytest.mark.parametrize("slug", sorted(PINS))
def test_file_matches_pin(slug):
    sha, n, per_year, n_unst = PINS[slug]
    assert M.file_sha256(slug) == sha
    rows = M.read_calendar(slug)
    assert len(rows) == n
    assert dict(sorted(Counter(int(r["release_date"][:4]) for r in rows).items())) == per_year
    assert sum(r["time_et"] == "unstated" for r in rows) == n_unst
    days = M.release_days(slug)
    assert days == sorted(days) and len(set(days)) == len(days)
    assert all(M.SEARCH_START <= d <= M.SEARCH_END for d in days) and all(d < M.CONFIRMATION_START for d in days)
    assert all(r["accessed"] == "2026-12-08" for r in rows)


@pytest.mark.parametrize("slug", sorted(CONTROLS))
def test_controls_typed_from_raw_pages(slug):
    by = {r["release_date"]: r for r in M.read_calendar(slug)}
    for d, t in CONTROLS[slug].items():
        assert by[d]["time_et"] == t, (slug, d)
    for d in ABSENT.get(slug, []):
        assert d not in by, (slug, d)


def test_known_time_conversions():
    by = {r["release_date"]: r for r in M.read_calendar("bea_personal_income_outlays")}
    assert by["2020-11-25"]["time_ct"] == "09:00"
    assert by["2021-10-29"]["time_ct"] == "07:30"


def test_every_series_is_covered():
    assert set(PINS) == set(M.SOURCES) == set(CONTROLS)


def test_positive_control_synthetic_loads(tmp_path):
    rows = M.read_calendar("eia_wpsr", _write(tmp_path, [GOOD]))
    assert [r["release_date"] for r in rows] == ["2022-01-26"]
    unst = {**GOOD, "release_date": "2022-01-27", "time_et": "unstated", "time_ct": "unstated", "time_basis": "unstated"}
    assert len(M.read_calendar("eia_wpsr", _write(tmp_path, [GOOD, unst]))) == 2


@pytest.mark.parametrize("change,fragment", [
    ({"release_date": "2020-01-01"}, "outside"),
    ({"release_date": "2024-01-02"}, "outside"),
    ({"release_date": "2026-07-17"}, "reserve"),
    ({"release_date": "2022-01-29"}, "weekend"),
    ({"release_date": "2022-1-26"}, "YYYY-MM-DD"),
    ({"time_et": "9:30"}, "HH:MM"),
    ({"time_ct": "10:30"}, "Chicago"),
    ({"time_basis": "guess"}, "time_basis"),
    ({"time_basis": "unstated"}, "unstated"),
    ({"time_et": "unstated"}, "unstated"),
    ({"reference": " "}, "reference"),
    ({"source_url": "https://example.com/x"}, "not a page"),
])
def test_loader_refuses_bad_row(tmp_path, change, fragment):
    with pytest.raises(ValueError, match=fragment):
        M.read_calendar("eia_wpsr", _write(tmp_path, [{**GOOD, **change}]))


def test_loader_refuses_duplicate_unsorted_header_unknown_and_empty(tmp_path):
    later = {**GOOD, "release_date": "2022-02-02"}
    with pytest.raises(ValueError, match="twice"):
        M.read_calendar("eia_wpsr", _write(tmp_path, [GOOD, GOOD]))
    with pytest.raises(ValueError, match="sorted"):
        M.read_calendar("eia_wpsr", _write(tmp_path, [later, GOOD]))
    with pytest.raises(ValueError, match="header"):
        M.read_calendar("eia_wpsr", _write(tmp_path, [GOOD], header=M.COLUMNS[::-1]))
    with pytest.raises(ValueError):
        M.read_calendar("eia_wpsr", _write(tmp_path, []))
    with pytest.raises(ValueError, match="unknown"):
        M.read_calendar("nope", _write(tmp_path, [GOOD]))

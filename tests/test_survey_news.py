"""Q-234, the build before F-13's pin, item 7 (the draft's section 4, the conduct row): the major-news floor's refusing
count on the taken-trade log -- no position at the full maximum position size of its account's state open across a
declared release minute -- computed from the calendars, refusing any day they do not cover, with a planted violation
that fails it. BEA's GDP calendar is absent from this repository and the vendored tree: the loader refuses until it is
built and verified under its own row; the count's logic is tested here on a synthetic BEA stand-in inside the tests
only (`tmp_path`), never written to `config/`.
"""
from __future__ import annotations

import inspect
import textwrap
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from extended import VENDOR_STAGE2
from extended import survey_parts as SP

NY = ZoneInfo("America/New_York")


def _ts(d: str, hh: int, mm: int) -> int:
    y, m, dd = (int(x) for x in d.split("-"))
    return int(datetime(y, m, dd, hh, mm, tzinfo=NY).timestamp())


def _bea(tmp_path, rows=(("2021-01-28", "08:30"),), span=("2020-01-01", "2026-07-16")):
    p = tmp_path / "bea_stand_in.csv"
    p.write_text(f"# a synthetic stand-in (tests only), dated {span[0]}..{span[1]}\ndate,time_et\n"
                 + "".join(f"{d},{t}\n" for d, t in rows), encoding="utf-8")
    return p


def _first_bls_day(year: int) -> str:
    rows = SP._csv_rows(VENDOR_STAGE2 / SP.BLS_FILES[0])[1]
    return next(r["date"] for r in rows if r["date"].startswith(str(year)))


def _edit(fn_name: str, old: str, new: str):
    orig = getattr(SP, fn_name)
    src = textwrap.dedent(inspect.getsource(orig))
    assert src.count(old) == 1, (fn_name, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SP.__file__, "exec"), SP.__dict__, ns)
    return ns[fn_name]


#: Q-246 (E-334 (2)): False until F-13's pin row lands `config/calendar_bea_gdp.csv` (derived by
#: `scripts/bea_gdp_derive.py` from the verified `config/calendar_bea_gdp_releases.csv`) and flips this to True
BEA_LANDED = False


def test_the_loader_refuses_while_beas_calendar_is_absent():
    """Two states: before the pin row, the derived file is absent and the loader refuses; after it, the landed file is
    byte for byte the derivation from the verified calendar and the loader reads it."""
    from extended import ROOT

    path = ROOT / SP.BEA_CALENDAR
    assert path.is_file() == BEA_LANDED, "the derived BEA calendar lands only with the pin row, flipping BEA_LANDED"
    if not BEA_LANDED:
        with pytest.raises(SP.NewsRefused, match="does not exist"):
            SP.load_news()
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location("bea_gdp_derive", ROOT / "scripts" / "bea_gdp_derive.py")
    D = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(D)
    assert path.read_bytes().replace(b"\r\n", b"\n") == D.derive().encode("utf-8")
    assert SP.load_news().coverage["bea"]


def test_the_vendored_calendars_give_the_declared_minutes_and_cover_the_development_window(tmp_path):
    cal = SP.load_news(bea=_bea(tmp_path))
    mins = set(cal.minutes)
    d = _first_bls_day(2020)
    assert _ts(d, 8, 30) in mins                                         # a BLS day at 08:30 ET
    assert _ts("2020-01-29", 14, 0) in mins                              # the scheduled January 2020 statement
    assert _ts("2020-03-03", 10, 0) not in mins and _ts("2020-03-15", 17, 0) not in mins   # unscheduled: not listed
    assert _ts("2021-01-28", 8, 30) in mins                              # the stand-in's row
    day, end = date(2020, 1, 2), date(2026, 7, 16)
    while day <= end:
        assert cal.covers(day), day
        day = date.fromordinal(day.toordinal() + 1)
    assert not cal.covers(date(2026, 7, 17))                             # past the stand-in's span


def _trade(entry: int, exit_: int, n: float = 3.0, mx: float = 3.0) -> dict:
    return {"entry_ts": entry, "exit_ts": exit_, "contracts_me": n, "max_me": mx}


def test_a_planted_violation_fails_the_count_and_its_neighbours_pass(tmp_path):
    cal = SP.load_news(bea=_bea(tmp_path))
    d = _first_bls_day(2021)
    across = _trade(_ts(d, 8, 25), _ts(d, 8, 40))
    with pytest.raises(SP.NewsRefused, match="conduct tier 1"):
        SP.check_news_floor([_trade(_ts(d, 6, 0), _ts(d, 6, 30)), across], cal)
    assert SP.news_violations([across], cal)[0]["minutes"] == [_ts(d, 8, 30)]
    # below the maximum, closed at the minute, or opened at the minute's end: none is open at full size across it
    assert SP.check_news_floor([_trade(_ts(d, 8, 25), _ts(d, 8, 40), n=2.0),
                                _trade(_ts(d, 8, 0), _ts(d, 8, 30)),
                                _trade(_ts(d, 8, 31), _ts(d, 9, 0))], cal) == 3
    # opened exactly at the minute: open across it
    assert SP.news_violations([_trade(_ts(d, 8, 30), _ts(d, 8, 45))], cal)
    # a scheduled FOMC statement minute
    assert SP.news_violations([_trade(_ts("2020-01-29", 13, 55), _ts("2020-01-29", 14, 10))], cal)


def test_a_day_the_calendars_do_not_cover_refuses(tmp_path):
    cal = SP.load_news(bea=_bea(tmp_path, span=("2020-01-01", "2021-12-31")))
    with pytest.raises(SP.NewsRefused, match="do not cover"):
        SP.check_news_floor([_trade(_ts("2022-03-01", 9, 0), _ts("2022-03-01", 9, 30))], cal)
    with pytest.raises(SP.NewsRefused, match="lacks the fields"):
        SP.check_news_floor([{"entry_ts": 0}], cal)


def test_a_scheduled_statement_with_no_printed_minute_is_a_day_not_covered(tmp_path):
    p = tmp_path / "fomc_stand_in.csv"
    p.write_text("# dated 2021-01-01..2021-12-31\ndate,meeting,press_conference,statement_url,release_line\n"
                 "2021-06-16,June 15-16 Meeting - 2021,1,u,\n", encoding="utf-8")
    mins, spans = SP.fomc_minutes([p])
    assert mins == [] and not any(a <= date(2021, 6, 16) <= b for a, b in spans)
    assert any(a <= date(2021, 6, 15) <= b for a, b in spans) and any(a <= date(2021, 6, 17) <= b for a, b in spans)


MUTANTS = [
    ("news_violations", 'float(r["contracts_me"]) >= float(r["max_me"])', 'float(r["contracts_me"]) > float(r["max_me"])',
     "at_max"),
    ("news_violations", "            if not cal.covers(d):\n", "            if False:\n", "uncovered"),
    ("news_violations", 'int(np.searchsorted(mins, a, "left"))', 'int(np.searchsorted(mins, a, "right"))', "at_open"),
    ("fomc_minutes", "            if any(w in r[\"meeting\"].lower() for w in _NOT_SCHEDULED):\n                continue\n",
     "", "unscheduled"),
    ("bls_minutes", "            mins.append(_epoch(date.fromisoformat(r[\"date\"]), *BLS_MINUTE))",
     "            mins.append(_epoch(date.fromisoformat(r[\"date\"]), 8, 0))", "bls_minute"),
]


@pytest.mark.parametrize("fn,old,new,case", MUTANTS, ids=[m[3] for m in MUTANTS])
def test_a_mutant_count_misses_its_planted_case(tmp_path, monkeypatch, fn, old, new, case):
    d = _first_bls_day(2021)
    planted = {"at_max": ([_trade(_ts(d, 8, 25), _ts(d, 8, 40))], ("2020-01-01", "2026-07-16")),
               "uncovered": ([_trade(_ts("2022-03-01", 9, 0), _ts("2022-03-01", 9, 30))], ("2020-01-01", "2021-12-31")),
               "at_open": ([_trade(_ts(d, 8, 30), _ts(d, 8, 45))], ("2020-01-01", "2026-07-16")),
               "unscheduled": ([_trade(_ts("2020-03-03", 9, 55), _ts("2020-03-03", 10, 5))], ("2020-01-01", "2026-07-16")),
               "bls_minute": ([_trade(_ts(d, 8, 25), _ts(d, 8, 40))], ("2020-01-01", "2026-07-16"))}[case]
    log, span = planted
    bea = _bea(tmp_path, span=span)

    def verdict() -> str:
        try:
            SP.check_news_floor(log, SP.load_news(bea=bea))
            return "passed"
        except SP.NewsRefused as e:
            return "refused: " + str(e)[:60]

    real = verdict()
    monkeypatch.setattr(SP, fn, _edit(fn, old, new))
    mutant = verdict()
    if case == "unscheduled":
        assert real == "passed" and mutant != "passed", (real, mutant)
    else:
        assert real != "passed" and mutant == "passed", (real, mutant)

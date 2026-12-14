"""Q-234, the build before F-13's pin, item 7 (the draft's section 4, the conduct row): the major-news floor's refusing
count on the taken-trade log -- no position at the full maximum position size of its account's state open across a
declared release minute -- computed from the calendars, refusing any day they do not cover, with a planted violation
that fails it. BEA's derived GDP calendar landed with F-16's build (Q-297b fix round 1), which flipped
`survey_parts.BEA_DECLARED` with it: until then the floor read BLS and FOMC (its report said so), and the loader refuses
either half alone (declared and
absent, present and undeclared); the count's logic on BEA is tested here on a synthetic BEA stand-in inside the tests
only (`tmp_path`), never written to `config/`.

Q-246 (the lead's follow-up): **the floor wired into the reading** -- the reading call's per-path log from the
engine's ledger and the race's intervals (`survey_reading.news_log`, `bar_ts`, `max_size_micros`), its report
(`survey_parts.news_report`, `news_add`), and the survey's refusal (`survey.news_check`): a planted maximum-size trade
across a BLS release minute is refused as conduct tier 1; a non-release minute, a smaller trade, a release-free day
pass; a Topstep run without a count, or on other calendars than BEA's declared state reads, refuses as a defect.
(The same on the reading call's real ledger rows: `tests/survey_reading_child.py`'s `news_floor`.)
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


#: Q-246 (E-334 (2)): True since F-16's build (the combined survey, Q-297b fix round 1) landed
#: `config/calendar_bea_gdp.csv` (derived by `scripts/bea_gdp_derive.py` from the verified
#: `config/calendar_bea_gdp_releases.csv`) and flipped this, with `survey_parts.BEA_DECLARED` (the lead's follow-up: the
#: two flip together, `test_beas_two_states_move_together`)
BEA_LANDED = True


def test_beas_two_states_move_together():
    """Two states: before the pin row, the derived file is absent, BEA undeclared, and the loader reads BLS and FOMC
    alone; after it, the landed file is byte for byte the derivation from the verified calendar, BEA declared, and the
    loader reads it with the others."""
    from extended import ROOT

    path = ROOT / SP.BEA_CALENDAR
    assert path.is_file() == BEA_LANDED, "the derived BEA calendar lands only with the pin row, flipping BEA_LANDED"
    assert SP.BEA_DECLARED == BEA_LANDED, "BEA_DECLARED flips with the landed file (the pin row)"
    assert tuple(sorted(SP.load_news().coverage)) == tuple(sorted(SP.news_sources()))
    if not BEA_LANDED:
        assert SP.news_sources() == ("bls", "fomc")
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


# ------------------------------------------------------------------------------------------------ BEA's declared state


def _root_with_bea(tmp_path, monkeypatch, present: bool, declared: bool):
    import extended

    root = tmp_path / "repo"
    (root / "config").mkdir(parents=True)
    if present:
        (root / SP.BEA_CALENDAR).write_text("# a synthetic stand-in (tests only), dated 2020-01-01..2026-07-16\n"
                                            "date,time_et\n2021-01-28,08:30\n", encoding="utf-8")
    monkeypatch.setattr(extended, "ROOT", root)
    monkeypatch.setattr(SP, "BEA_DECLARED", declared)


@pytest.mark.parametrize("present,declared,refused", [(False, True, "is declared"), (True, False, "is not declared")])
def test_the_loader_refuses_either_half_of_beas_landing_alone(tmp_path, monkeypatch, present, declared, refused):
    """Declared and absent refuses (a declared calendar is never skipped); present and undeclared refuses (a calendar
    lands only with its declaration)."""
    _root_with_bea(tmp_path, monkeypatch, present, declared)
    with pytest.raises(SP.NewsRefused, match=refused):
        SP.load_news()


def test_a_bea_minute_is_refused_once_declared_and_read_beside_before(tmp_path, monkeypatch):
    """Declared and present: a maximum-size trade across the BEA stand-in's 08:30 ET minute (on a day with no BLS
    release) is a violation, and the survey refuses a count on BLS and FOMC alone; undeclared and absent: the minute is
    not among the floor's (the report names the two calendars read), the state before the pin row."""
    from types import SimpleNamespace as NS

    from extended import survey as SV

    day = "2021-01-28"
    assert _ts(day, 8, 30) not in set(SP.bls_minutes([VENDOR_STAGE2 / x for x in SP.BLS_FILES])[0])
    across = [_trade(_ts(day, 8, 25), _ts(day, 8, 40))]
    _root_with_bea(tmp_path, monkeypatch, True, True)
    cal = SP.load_news()
    assert set(cal.coverage) == {"bls", "fomc", "bea"} and SP.news_sources() == ("bls", "fomc", "bea")
    rep = SP.news_report(cal)
    SP.news_add(rep, across, cal, "p")
    assert rep["violations"] == 1 and rep["calendars"] == ["bea", "bls", "fomc"]
    ctx = NS(spec=NS(parts={"runner": {"id": SV.TOPSTEP_RUNNER}}))
    old = {"calendars": ["bls", "fomc"], "checked": 1, "violations": 0, "first": []}
    with pytest.raises(SV.SurveyRefused, match="not the declared"):
        SV.news_check(ctx, NS(news=old))                                 # BEA declared: a count without it refuses
    with pytest.raises(SV._Refused):
        SV.news_check(ctx, NS(news=rep))                                 # declared: the BEA minute refuses tier 1
    _root_with_bea(tmp_path / "before", monkeypatch, False, False)
    cal0 = SP.load_news()
    assert set(cal0.coverage) == {"bls", "fomc"} and not SP.news_violations(across, cal0)
    # the red team's m-2: before the pin row a Topstep run refuses (the floor cannot fire without BEA); a tests'
    # runner reads BLS and FOMC
    with pytest.raises(SV.SurveyRefused, match="BEA's GDP calendar is declared"):
        SV.news_check(ctx, NS(news=old))
    with pytest.raises(SV.SurveyRefused, match="BEA's GDP calendar is declared"):
        SV.news_check_arms(ctx, {"worse_1": old})
    with pytest.raises(SV.SurveyRefused, match="BEA's GDP calendar is declared"):
        SV.check_bea_declared(ctx)                                       # at the run's start, before any reading
    tests_ctx = NS(spec=NS(parts={"runner": {"id": "survey_world:make_runner"}}))
    SV.news_check(tests_ctx, NS(news=old))
    SV.check_bea_declared(tests_ctx)
    _root_with_bea(tmp_path / "after", monkeypatch, True, True)
    SV.check_bea_declared(ctx)                                           # declared: the run starts
    # the guard sits in run_survey before the once record and the first draw
    import inspect
    src = inspect.getsource(SV.run_survey)
    assert src.index("check_bea_declared(ctx)") < src.index("record_once(") < src.index("draw_survey(ctx)")


# ------------------------------------------------------------------------------------------------ the reading's log


def test_the_clock_puts_a_bar_at_its_eastern_minute():
    """A bar index is minutes after 17:00 CT of the evening before the trading date (`walker.slot`): 07:30 CT is the
    BLS 08:30 ET minute, on either side of the clock changes."""
    from extended import survey_reading as RD
    from extended import walker as WK

    for d in ("2021-01-08", "2021-03-12", "2021-03-15", "2021-11-05", "2021-11-08", "2023-06-02"):
        assert RD.bar_ts(d, WK.slot(7, 30)) == _ts(d, 8, 30), d
        assert RD.bar_ts(d, WK.slot(13, 0)) == _ts(d, 14, 0), d
    assert RD.bar_ts("2021-03-15", 0) == _ts("2021-03-14", 18, 0)        # the Sunday evening's open, 17:00 CT


def _lane(i: int, fill: float, exit_: float, n: int, cap: int = 5) -> dict:
    return {"_rows": [{"i": i, "j": 0, "fill_bar": fill, "exit_bar_at_R": exit_}],
            "_trades": [{"historical_day": 1, "trade_index": 0, "contracts": n, "cap_micros": cap, "kind": "combine"},
                        {"historical_day": 1, "trade_index": 1, "contracts": 0, "cap_micros": cap}]}   # not booked


def test_the_readings_log_and_a_planted_max_size_trade_refused():
    """The reading's log from a ledger joined to its intervals: a trade at the full maximum (contracts = the cap at
    headroom 1.0) open across the BLS 08:30 ET minute is a violation and the survey refuses the design as conduct
    tier 1; at a non-release minute, below the maximum, or closed at the minute, it passes."""
    from types import SimpleNamespace as NS

    from extended import survey as SV
    from extended import survey_reading as RD
    from extended import walker as WK

    d = _first_bls_day(2021)
    dates = ["2021-01-01", d]
    st = RD.Start(0, dates[0], 2)
    sizing = NS(headroom_frac=1.0)
    cal = SP.load_news()

    def count(lane):
        r = SP.news_report(cal)
        SP.news_add(r, RD.news_log(lane, st, dates, sizing), cal, "p")
        return r

    log = RD.news_log(_lane(1, WK.slot(7, 20), WK.slot(7, 44) + 0.5, 5), st, dates, sizing)
    assert log == [{"entry_ts": _ts(d, 8, 19), "exit_ts": _ts(d, 8, 45), "contracts_me": 5, "max_me": 5,
                    "ref": f"{d}#0"}]                                    # the fill bar's open (m-3)
    bad = count(_lane(1, WK.slot(7, 20), WK.slot(7, 45), 5))
    assert bad["violations"] == 1 and bad["checked"] == 1 and bad["first"][0]["ref"] == f"{d}#0"
    for lane in (_lane(1, WK.slot(9, 0), WK.slot(9, 30), 5), _lane(1, WK.slot(7, 20), WK.slot(7, 45), 4),
                 _lane(1, WK.slot(7, 0), WK.slot(7, 30), 5)):
        assert count(lane)["violations"] == 0
    # the red team's m-3: a market fill at the open of the bar stamped 07:30 CT (its index the bar's end, 07:31) is
    # in the market at 08:30:00 ET, the release instant -- counted; one filled in the next bar is not
    assert count(_lane(1, WK.bar_of(7, 30), WK.slot(7, 45), 5))["violations"] == 1
    assert count(_lane(1, WK.bar_of(7, 31), WK.slot(7, 45), 5))["violations"] == 0
    ctx = NS(spec=NS(parts={"runner": {"id": "survey_world:make_runner"}}))
    with pytest.raises(SV._Refused) as e:
        SV.news_check(ctx, NS(news=bad))
    assert e.value.cls == "tier1" and e.value.reason.startswith("major news: 1 of 1")
    SV.news_check(ctx, NS(news=count(_lane(1, WK.slot(9, 0), WK.slot(9, 30), 5))))
    SV.news_check(ctx, NS(news=None))                                    # a tests' runner may report none
    # the stress arms' reports (m-4): a violation in any arm refuses as tier 1, a clean set passes
    clean = count(_lane(1, WK.slot(9, 0), WK.slot(9, 30), 5))
    with pytest.raises(SV._Refused) as e:
        SV.news_check_arms(ctx, {"worse_1": clean, "missed_0.1": bad})
    assert e.value.cls == "tier1" and "stress arm missed_0.1" in e.value.reason
    SV.news_check_arms(ctx, {"worse_1": clean, "missed_0.1": clean})
    with pytest.raises(SV.SurveyRefused):
        SV.news_check_arms(ctx, {})
    top = NS(spec=NS(parts={"runner": {"id": SV.TOPSTEP_RUNNER}}))
    with pytest.raises(SV.SurveyRefused, match="no major-news count"):
        SV.news_check(top, NS(news=None))


def test_the_maximum_and_the_join_refuse_what_they_cannot_place():
    from types import SimpleNamespace as NS

    from extended import survey_reading as RD

    st, dates = RD.Start(0, "2021-01-04", 2), ["2021-01-04", "2021-01-05"]
    # the maximum: the cap at headroom 1.0; below it ceil(cap / headroom), never above the allowance
    assert RD.max_size_micros({"cap_micros": 50}, NS(headroom_frac=1.0)) == 50
    for allowance in range(1, 60):
        for h in (0.5, 0.75, 0.8, 0.9, 0.95):
            cap = int(allowance * h // 1)
            if cap >= 1:
                assert cap < RD.max_size_micros({"cap_micros": cap}, NS(headroom_frac=h)) <= allowance
    for row, h in (({"cap_micros": None}, 1.0), ({"cap_micros": 5}, 0.0), ({}, 1.0)):
        with pytest.raises(RD.ReadingRefused, match="headroom"):
            RD.max_size_micros(row, NS(headroom_frac=h))
    with pytest.raises(RD.ReadingRefused, match="no interval"):
        RD.news_log({"_rows": [], "_trades": _lane(1, 900, 910, 5)["_trades"]}, st, dates, NS(headroom_frac=1.0))
    with pytest.raises(RD.ReadingRefused, match="no day or index"):
        RD.news_log({"_rows": [], "_trades": [{"contracts": 1}]}, st, dates, NS(headroom_frac=1.0))
    # an interval the ledger does not record (a path read without its ledger): refused, never an empty count
    with pytest.raises(RD.ReadingRefused, match="the ledger does not record"):
        RD.news_log({"_rows": _lane(1, 900, 910, 5)["_rows"], "_trades": []}, st, dates, NS(headroom_frac=1.0))
    assert RD.news_log({"_rows": [], "_trades": []}, st, dates, NS(headroom_frac=1.0)) == []


def test_the_world_carries_its_calendar():
    """A real world without a news calendar, or with other calendars than BEA's declared state reads, refuses; a
    synthetic world may carry none."""
    from types import SimpleNamespace as NS

    from extended import survey_reading as RD

    cal = SP.load_news()
    RD.check_news(NS(news=cal, synthetic=False))
    RD.check_news(NS(news=None, synthetic=True))
    with pytest.raises(RD.ReadingRefused, match="no major-news calendar"):
        RD.check_news(NS(news=None, synthetic=False))
    with pytest.raises(RD.ReadingRefused, match="not the declared"):
        RD.check_news(NS(news=SP.NewsCalendar(cal.minutes, {"bls": cal.coverage["bls"]}), synthetic=False))
    with pytest.raises(RD.ReadingRefused, match="NewsCalendar"):
        RD.check_news(NS(news={"bls": ()}, synthetic=True))


def test_the_screen_applies_the_floor_between_the_book_and_the_gate():
    """`survey.screen`: the book, then the floor, then the gate -- a design with a violation is refused as tier 1
    before its gate is read (a gate that would raise is never reached)."""
    from types import SimpleNamespace as NS

    from extended import survey as SV

    src = inspect.getsource(SV.screen)
    assert src.index("book_check(out)") < src.index("news_check(ctx, out)") < src.index("gate_check(ctx, out)")
    out = NS(positions={}, news={"calendars": ["bls", "fomc"], "checked": 2, "violations": 1, "first": []},
             starts=("2021-01-04",) * 3)

    def gate(view):
        raise AssertionError("the gate was read before the floor")

    ctx = NS(spec=NS(parts={"runner": {"id": "survey_world:make_runner"}}), gate=gate, gate_keys=())
    with pytest.raises(SV._Refused) as e:
        SV.screen(ctx, out)
    assert e.value.cls == "tier1"


def test_a_topstep_run_below_the_gates_fewest_starts_refuses(monkeypatch):
    """The red team's m-5: a Topstep run on fewer starts than `REALISED_STARTS_MIN` refuses before its gate is read;
    at the fewest it reads the gate; a tests' runner is exempt."""
    from types import SimpleNamespace as NS

    from extended import survey as SV

    seen = []
    ctx = NS(spec=NS(parts={"runner": {"id": SV.TOPSTEP_RUNNER}}), gate=lambda v: seen.append(1), gate_keys=())
    with pytest.raises(SV.SurveyRefused, match="m-5"):
        SV.gate_check(ctx, NS(starts=("d",) * (SP.REALISED_STARTS_MIN - 1), arms={SV.DESIGN_ARM: {}}))
    assert not seen
    SV.gate_check(ctx, NS(starts=("d",) * SP.REALISED_STARTS_MIN, arms={SV.DESIGN_ARM: {}}))
    SV.gate_check(NS(spec=NS(parts={}), gate=lambda v: seen.append(2), gate_keys=()),
                  NS(starts=("d",) * 3, arms={SV.DESIGN_ARM: {}}))
    assert seen == [1, 2]

"""Q-290 (F-13 text 3's head item 15 (b)): the schedule builder's news rule -- every release of the declared calendars
and the Tier 1 events, each a window of the Tier 1 record's minutes (read through `tier1_window.load()`, never typed),
both ends inside; one calendar for every arm; a baseline's survey job differing off its named keys refused. The held
calendars are read on a few 2020 days (no bar, nothing from 2024 on); a planted synthetic calendar shows a calendar is
one entry in the declared list. Each rule has a planted control that fails it."""
from __future__ import annotations

import csv
import dataclasses
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from extended import day_calendar as DC
from extended import news_rule as NR
from extended import survey_reading as RD
from extended import tier1_window as TW

ROOT = Path(__file__).resolve().parents[1]
HELD3 = NR.HELD[:3]                                       # the BEA calendar is not held yet (survey_parts.BEA_CALENDAR)
NFP_DAY, FOMC_DAY, PLAIN_DAY = "2020-02-07", "2020-01-29", "2020-02-04"


def _slot_et(day: str, hhmm: str) -> int:
    d = datetime.fromisoformat(f"{day}T{hhmm}").replace(tzinfo=ZoneInfo("America/New_York"))
    ct = d.astimezone(ZoneInfo("America/Chicago"))
    return int(DC.slot_of(f"{ct.hour:02d}:{ct.minute:02d}"))


def _bls_times(day: str) -> list[str]:
    out = []
    with open(ROOT / "vendor/stage2/data/releases_bls_all_2009_2025.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            if r["date"] == day and r["time_et"].strip():
                t = datetime.strptime(r["time_et"].strip(), "%I:%M %p")
                out.append(f"{t.hour:02d}:{t.minute:02d}")
    return out


def test_the_held_calendars_place_each_release_at_the_records_minutes():
    tw = TW.load()
    rule = NR.load([NFP_DAY, FOMC_DAY, PLAIN_DAY], calendars=HELD3)
    b, a = tw.before_min, tw.after_min
    want = {(_slot_et(NFP_DAY, t) - b, _slot_et(NFP_DAY, t) + a) for t in _bls_times(NFP_DAY)}
    nfp = [e for e in tw.events if e.name.startswith("Non Farm")]
    assert len(nfp) == 1 and want
    got = {(w.first, w.last) for w in rule.windows(NFP_DAY)}
    want.add((int(DC.slot_of(nfp[0].announcement_ct)) - b, int(DC.slot_of(nfp[0].announcement_ct)) + a))
    assert got == want
    assert any(w.source == TW.KEY for w in rule.windows(NFP_DAY))
    s = _slot_et(NFP_DAY, "08:30")
    assert NR.blocked(rule, NFP_DAY, s - b) and NR.blocked(rule, NFP_DAY, s + a)     # both ends inside
    assert not NR.blocked(rule, NFP_DAY, s - b - 1) or any(w.first <= s - b - 1 for w in rule.windows(NFP_DAY))
    fomc = {w.source for w in rule.windows(FOMC_DAY)}
    assert {"fomc_statements", TW.KEY} <= fomc
    assert rule.key["tier1"]["before_min"] == b and rule.key["tier1"]["key"] == TW.KEY
    assert set(rule.key["files"]) == set(NR.deciding_files(HELD3))
    nw = rule.news_windows([FOMC_DAY, NFP_DAY])
    assert nw(1) == rule.windows(NFP_DAY)


def test_the_window_minutes_are_the_loaders():
    tw = TW.load()
    planted = dataclasses.replace(tw, before_min=tw.before_min + 7, after_min=tw.after_min + 3)
    a = NR.load([NFP_DAY], calendars=HELD3)
    b = NR.load([NFP_DAY], calendars=HELD3, tier1=planted)
    assert sorted((w.first + 7, w.last - 3) for w in b.windows(NFP_DAY)) == \
        sorted((w.first, w.last) for w in a.windows(NFP_DAY))
    assert a.digest != b.digest                                         # the minutes are in the key


def test_an_unplaced_tier1_event_refuses():
    tw = TW.load()
    ev = dataclasses.replace(tw.events[0], name="Retail Sales")
    with pytest.raises(NR.NewsRuleRefused, match="no declared match"):
        NR.load([NFP_DAY], calendars=HELD3, tier1=dataclasses.replace(tw, events=tw.events + (ev,)))
    with pytest.raises(NR.NewsRuleRefused, match="not declared"):      # its calendar off the list
        NR.load([NFP_DAY], calendars=HELD3[1:])


def test_the_declared_list_refuses_until_section_4s_calendars_are_added():
    with pytest.raises(NR.NewsRuleRefused, match="8 release calendar"):
        NR.declared()
    fake = [(name, NR.Calendar(f"c{i}", (f"config/c{i}.csv",), "dated_et")) for i, name in enumerate(NR.PENDING)]
    got = NR.declared(fake)                                             # the control: all eight entries
    assert len(got) == len(NR.HELD) + 8 and got[:len(NR.HELD)] == NR.HELD
    with pytest.raises(NR.NewsRuleRefused, match="1 release calendar"):
        NR.declared(fake[1:])
    with pytest.raises(NR.NewsRuleRefused, match="answers no name"):
        NR.declared(fake + [("Retail sales", NR.Calendar("x", ("config/x.csv",), "dated_et"))])
    dup = fake[:-1] + [(fake[-1][0], NR.Calendar("c0", ("config/c0.csv",), "dated_et"))]
    with pytest.raises(NR.NewsRuleRefused, match="repeats"):
        NR.declared(dup)
    with pytest.raises(NR.NewsRuleRefused, match="reader"):
        NR.Calendar("x", ("a.csv",), "free_text")


def _planted(tmp: Path, header: str = "# dated 2020-01-01..2020-12-31", rows: str = "2020-02-04,10:00,ISM\n") -> \
        NR.Calendar:
    p = tmp / "config" / "calendar_planted.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"{header}\ndate,time_et,release\n{rows}", encoding="utf-8")
    for c in HELD3:                                       # the held files, read in place under the planted root
        for q in c.paths:
            (tmp / q).parent.mkdir(parents=True, exist_ok=True)
            (tmp / q).write_bytes((ROOT / q).read_bytes())
    return NR.Calendar("planted", ("config/calendar_planted.csv",), "dated_et")


def test_a_planted_calendar_is_one_entry_in_the_list(tmp_path):
    cal = _planted(tmp_path)
    base = NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3)
    rule = NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3 + (cal,))
    added = set(rule.windows(PLAIN_DAY)) - set(base.windows(PLAIN_DAY))
    tw = TW.load()
    s = _slot_et(PLAIN_DAY, "10:00")
    assert {(w.first, w.last, w.source) for w in added} == {(s - tw.before_min, s + tw.after_min, "planted")}
    assert "config/calendar_planted.csv" in rule.key["files"] and rule.digest != base.digest
    assert NR.deciding_files(HELD3 + (cal,))[-1] == "config/calendar_planted.csv"


def test_a_calendar_not_covering_a_day_or_off_its_form_refuses(tmp_path):
    cal = _planted(tmp_path, header="# dated 2020-03-01..2020-12-31")
    with pytest.raises(NR.NewsRuleRefused, match="does not cover 2020-02-04"):
        NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3 + (cal,))
    cal = _planted(tmp_path, header="# a calendar")
    with pytest.raises(NR.NewsRuleRefused, match="no span"):
        NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3 + (cal,))
    cal = _planted(tmp_path, rows="2020-02-04,10 AM,ISM\n")
    with pytest.raises(NR.NewsRuleRefused, match="not HH:MM"):
        NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3 + (cal,))
    gone = NR.Calendar("gone", ("config/calendar_gone.csv",), "dated_et")
    with pytest.raises(NR.NewsRuleRefused, match="does not exist"):
        NR.load([PLAIN_DAY], root=tmp_path, calendars=HELD3 + (gone,))


def test_vi_every_arm_reads_one_calendar():
    rule = NR.load([NFP_DAY], calendars=HELD3)
    assert NR.check_one_calendar({"design": rule.key, "P-14": dict(rule.key)}) == rule.digest
    with pytest.raises(NR.NewsRuleRefused, match=r"\['P-14'\] differ"):
        NR.check_one_calendar({"design": rule.key, "P-14": RD.registered_calendar("P-14")})


def test_vii_a_job_differing_off_its_named_keys_refuses():
    reg = {"news": {"calendar": "registered", "minutes": 5}, "levers": {"A7": 3}, "seed_role": "x"}
    sur = {"news": {"calendar": "rule", "minutes": 5}, "levers": {"A7": 3}, "seed_role": "x"}
    lines = []
    assert NR.job_diff(reg, sur, ["news"], printer=lines.append) == ["news.calendar"]
    assert lines and "news.calendar" in lines[0]
    with pytest.raises(NR.NewsRuleRefused, match="levers.A7"):
        NR.job_diff(reg, {**sur, "levers": {"A7": 5}}, ["news"], printer=None)
    with pytest.raises(NR.NewsRuleRefused, match="extra"):
        NR.job_diff(reg, {**sur, "extra": 1}, ["news"], printer=None)


def test_vii_a_day_changing_kind_must_be_named():
    reg = {"2020-01-02": "trade", "2020-02-07": "trade"}
    sur = {"2020-01-02": "trade", "2020-02-07": "news"}
    assert NR.day_kind_check(reg, sur, day_kind_named=True) == ["2020-02-07"]
    assert NR.day_kind_check(reg, dict(reg), day_kind_named=False) == []
    with pytest.raises(NR.NewsRuleRefused, match="1 day"):
        NR.day_kind_check(reg, sur, day_kind_named=False)
    with pytest.raises(NR.NewsRuleRefused, match="other days"):
        NR.day_kind_check(reg, {"2020-01-02": "trade"}, day_kind_named=True)


def test_the_news_rule_files_join_the_deciding_files_line():
    text = (ROOT / "prereg" / "DRAFT_F-13_topstep_survey.md").read_text(encoding="utf-8")
    line = next(x for x in text.splitlines() if "deciding files" in x.lower() and "extended/news_rule.py" in x)
    for p in ("extended/news_rule.py", "extended/tier1_window.py", "vendor/stage2/data/releases_bls_all_2009_2025.csv"):
        assert p in line

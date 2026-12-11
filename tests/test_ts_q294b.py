"""Q-294b: the trigger screen's production pieces -- the reader's purposes `ts_choose` and `ts_rank` (A1), the news
windows' loader (A2), production k*(1)'s rule (A3), the reporting items (B) and the gap rebook's resting fill (m-3).
Synthetic data and the calendars' own files only; no bar of the history is read here."""
from __future__ import annotations

import dataclasses
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from extended import reader as R
from extended import ts_ceilings as TC
from extended import ts_read as TS
from extended import ts_freeze as FZ
from extended import ts_news as NW
from extended import ts_reader as TR
from extended import ts_runner as RN
from extended import ts_screen as TSS
from extended import walker as W

pytestmark = pytest.mark.records  # reads DECISIONS.md (the pin rows, E-383's and E-387's rows)

ROOT = Path(__file__).resolve().parents[1]
TOKEN = TS._TS_TOKEN


# ------------------------------------------------------------------------------------------------ A1: the purposes


def test_the_purposes_spans_are_the_declarations():
    assert TS.TS_SPANS[TS.TS_CHOOSE] == (date.fromisoformat(TSS.CHOICE_START), date.fromisoformat(TSS.CHOICE_END))
    assert TS.TS_SPANS[TS.TS_RANK] == (date.fromisoformat(TSS.RANK_LOOKBACK_START), date.fromisoformat(TSS.RANK_END))
    assert (TS.TS_CHOOSE, TS.TS_RANK) == (TSS.TS_CHOOSE, TSS.TS_RANK) and TS.TS_DECLARATION == TSS.DECLARATION_REL
    assert all(b < date(2024, 1, 2) for _a, b in TS.TS_SPANS.values())        # no purpose reads the held-out years


@pytest.mark.parametrize("purpose,s,e,ok", [
    ("ts_choose", "2020-01-02", "2021-12-31", True),                       # control: the choice years
    ("ts_choose", "2022-01-03", "2022-01-03", False),                      # the first ranking session
    ("ts_choose", "2021-06-01", "2022-01-03", False),
    ("ts_choose", "2019-12-31", "2020-01-02", False),
    ("ts_rank", "2021-11-01", "2023-12-29", True),                         # control: look-back and ranking years
    ("ts_rank", "2021-10-29", "2021-11-01", False),
    ("ts_rank", "2023-12-29", "2024-01-02", False),                        # the held-out years
    ("ts_rank", "2024-01-02", "2024-01-02", False),
])
def test_each_purpose_reads_its_span_only(purpose, s, e, ok):
    run = lambda: TS.ts_span(purpose, date.fromisoformat(s), date.fromisoformat(e), "t", TOKEN)  # noqa: E731
    if ok:
        run()
    else:
        with pytest.raises(R.JudgedBlockSealed, match="reads"):
            run()


def test_a_purpose_is_read_only_through_the_door():
    d = date(2021, 6, 1)
    TS.ts_span("ts_choose", d, d, "t", TOKEN)                                # control
    with pytest.raises(R.ReadRefused, match="only through the trigger screen's door"):
        TS.ts_span("ts_choose", d, d, "t", None)
    with pytest.raises(R.ReadRefused, match="only through the trigger screen's door"):
        TS.ts_span("ts_rank", d, d, "t", object())
    with pytest.raises(R.ReadRefused, match="reads only under"):
        TS.ts_span("survey_reading", d, d, "t", TOKEN)
    # extended/reader.py is frozen by W42 (tests/test_w42_freeze_on_disk.py): the purposes live beside it, and the
    # reader is unchanged
    assert not hasattr(R, "ts_span") and not hasattr(R, "TSLedger")


def _git(repo: Path, *a: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "core.autocrlf=false", *a],
                          cwd=str(repo), capture_output=True, check=True)


def _tree(tmp: Path, *, freeze: bool = False) -> tuple[Path, str]:
    """A committed tree holding F-15 as pinned (its pin row) and, with `freeze`, a freeze file and its row."""
    repo = tmp / "tree"
    (repo / "prereg").mkdir(parents=True)
    (repo / "results").mkdir()
    (repo / TSS.DECLARATION_REL).write_bytes((ROOT / TSS.DECLARATION_REL).read_bytes())
    log = ["# log", "", f"| E-400 | 2026-12-10 | pinned: `{TSS.DECLARATION_REL}` sha256 `{TSS.DECLARATION_SHA256}` | x |"]
    (repo / "DECISIONS.md").write_text("\n".join(log) + "\n", encoding="utf-8", newline="\n")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "pin")
    fsha = ""
    if freeze:
        fp = repo / "results" / RN.FREEZE_NAME
        fp.write_bytes(b'{"picks": []}\n')
        fsha = FZ.sha256_lf(fp.read_bytes())
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "freeze file")
        with (repo / "DECISIONS.md").open("a", encoding="utf-8", newline="\n") as f:
            f.write(f"| E-999 | 2026-12-12 | freeze: `results/{RN.FREEZE_NAME}` sha256 `{fsha}` | x |\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "freeze row")
    return repo, fsha


@pytest.fixture()
def clean(monkeypatch):
    """A clean run simulated: the reader's clean-run check passes and the run id is `run-t`."""
    monkeypatch.setattr(R, "_clean_run", lambda tree, what: None)
    monkeypatch.setattr(R, "_run", lambda: ("clean-t", "run-t"))


def test_ts_authorise_refuses_outside_a_clean_run(tmp_path):
    repo, _ = _tree(tmp_path)
    with pytest.raises(R.JudgedBlockSealed, match="clean run"):
        TS.ts_authorise("ts_choose", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo)


def test_ts_authorise_grants_and_refuses(tmp_path, clean):
    repo, _ = _tree(tmp_path)
    assert TS.ts_authorise("ts_choose", declaration=TSS.DECLARATION_REL, run="run-t", what="t",
                          repo=repo) == TSS.DECLARATION_SHA256                  # control
    with pytest.raises(R.JudgedBlockSealed, match="not this clean run's id"):
        TS.ts_authorise("ts_choose", declaration=TSS.DECLARATION_REL, run="other", what="t", repo=repo)
    with pytest.raises(R.ReadRefused, match="F-15"):
        TS.ts_authorise("ts_choose", declaration="prereg/F-14_trigger_screen.md", run="run-t", what="t", repo=repo)
    with pytest.raises(R.ReadRefused):
        TS.ts_authorise("survey_reading", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo)
    # ts_rank: never without the freeze row
    with pytest.raises(R.JudgedBlockSealed, match="freeze"):
        TS.ts_authorise("ts_rank", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo)
    with pytest.raises(R.JudgedBlockSealed, match="no freeze row"):
        TS.ts_authorise("ts_rank", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo,
                       freeze_rel=f"results/{RN.FREEZE_NAME}", freeze_sha256="0" * 64)
    # a re-pin of the declaration refuses every grant
    (repo / "DECISIONS.md").write_text((repo / "DECISIONS.md").read_text(encoding="utf-8")
                                       + f"| E-401 | x | `{TSS.DECLARATION_REL}` sha256 `{'1' * 64}` | x |\n",
                                       encoding="utf-8", newline="\n")
    with pytest.raises(R.JudgedBlockSealed, match="not read as pinned"):
        TS.ts_authorise("ts_choose", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo)


def test_ts_rank_is_granted_with_the_freeze_row(tmp_path, clean):
    repo, fsha = _tree(tmp_path, freeze=True)
    TS.ts_authorise("ts_rank", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo,
                   freeze_rel=f"results/{RN.FREEZE_NAME}", freeze_sha256=fsha)
    with pytest.raises(R.JudgedBlockSealed, match="no freeze row"):           # the row's sha must be the one named
        TS.ts_authorise("ts_rank", declaration=TSS.DECLARATION_REL, run="run-t", what="t", repo=repo,
                       freeze_rel=f"results/{RN.FREEZE_NAME}", freeze_sha256="2" * 64)


def _fake_bars(start: str, end: str) -> pd.DataFrame:
    days = pd.bdate_range(start, end)
    return pd.DataFrame({"day": [d.date().isoformat() for d in days], "close": np.arange(len(days), dtype=float)})


def test_the_reader_door_ledgers_and_holds_the_once_rule(tmp_path, clean, monkeypatch):
    """ReaderDoor over the reader's ledger: each grant's line before any bar; run 2's recompute before its ranking
    read; the once rule by declaration across doors (the ledger persists); the read under the door's token."""
    repo, fsha = _tree(tmp_path, freeze=True)
    seen = []

    def read_bars(start, end, *, purpose, declaration, what):
        R.authorise(start, end, purpose=purpose, declaration=declaration, repo=repo, what=what)
        seen.append((purpose, start, end, True))
        return _fake_bars(start, end)

    monkeypatch.setattr(R, "read_bars", read_bars)
    door = TR.ReaderDoor(repo)
    g = door.choose(declaration=TSS.DECLARATION_REL, run="run-t", role="run1", what="run 1")
    assert [x["status"] for x in TS.TSLedger(repo)] == ["start"]                # the line before any bar
    door.bars(g, "2021-06-01", "2021-06-04")
    with pytest.raises(TR.RankingYearsRefused):
        door.bars(g, "2021-12-01", "2022-01-03")
    door._reading = g                                                           # the door's own span check
    with pytest.raises(R.JudgedBlockSealed, match="reads"):
        door._read("2021-12-01", "2022-01-03")
    door._reading = None
    door.finish(g)
    kw = dict(declaration=TSS.DECLARATION_REL, categories=["gap"], run="run-t",
              freeze_rel=f"results/{RN.FREEZE_NAME}", freeze_sha256=fsha, what="run 2")
    with pytest.raises(TR.TSReadRefused, match="recompute is not ledgered"):
        door.rank(**kw)
    gc = door.choose(declaration=TSS.DECLARATION_REL, run="run-t", role="recompute", what="recompute")
    with pytest.raises(TR.TSReadRefused, match="has not finished"):
        door.rank(**kw)
    door.finish(gc)
    gr = door.rank(**kw)
    door.bars(gr, "2021-11-01", "2021-11-05")
    with pytest.raises(TR.RankingYearsRefused):
        door.bars(gr, "2023-12-29", "2024-01-02")
    assert all(tok for *_x, tok in seen) and {p for p, *_x in seen} == {"ts_choose", "ts_rank"}
    with pytest.raises(TR.TSReadRefused, match="once rule"):                   # a second door, the same ledger
        TR.ReaderDoor(repo).rank(**kw)
    led = list(TS.TSLedger(repo))
    assert [(x["purpose"], x["role"], x["status"]) for x in led] == [
        ("ts_choose", "run1", "start"), ("ts_choose", "run1", "done"), ("ts_choose", "recompute", "start"),
        ("ts_choose", "recompute", "done"), ("ts_rank", "run2", "start")]
    lines = R.read_ledger(R.ledger_path(repo))
    assert all(x["what"]["kind"] == TS.TS_LEDGER_KIND and x["purpose"] in TS.TS_PURPOSES for x in lines)
    assert all(x["dates"]["end"] < "2024-01-02" for x in lines)


def test_the_once_rule_by_category_over_the_reader_ledger(tmp_path, clean):
    repo, _ = _tree(tmp_path)
    door = TR.LedgerDoor(_fake_bars, TS.TSLedger(repo))
    gc = door.choose(declaration="prereg/F-90_x.md", run="a", role="recompute", what="r")
    door.finish(gc)
    door.rank(declaration="prereg/F-90_x.md", categories=["gap", "vwap"], run="a", freeze_rel="f", freeze_sha256="0",
              what="rank")
    door2 = TR.LedgerDoor(_fake_bars, TS.TSLedger(repo))
    gc = door2.choose(declaration="prereg/F-91_y.md", run="b", role="recompute", what="r")
    door2.finish(gc)
    with pytest.raises(TR.TSReadRefused, match=r"categories \['vwap'\]"):
        door2.rank(declaration="prereg/F-91_y.md", categories=["vwap", "ext"], run="b", freeze_rel="f",
                   freeze_sha256="0", what="rank")
    door2.rank(declaration="prereg/F-91_y.md", categories=["ext"], run="b", freeze_rel="f", freeze_sha256="0",
               what="rank")                                                      # control: a new category


# ------------------------------------------------------------------------------------------------ B-1: the markers


def _real_refs() -> str:
    return subprocess.run(["git", "for-each-ref", "refs/s2x"], cwd=str(ROOT), capture_output=True, text=True).stdout


def _rank_in(tree: Path, fsha: str, *, cats=("gap",), declaration=TSS.DECLARATION_REL):
    door = TR.ReaderDoor(tree)
    g = door.choose(declaration=TSS.DECLARATION_REL, run="run-t", role="recompute", what="recompute")
    door.finish(g)
    return door.rank(declaration=declaration, categories=list(cats), run="run-t",
                     freeze_rel=f"results/{RN.FREEZE_NAME}", freeze_sha256=fsha, what="run 2")


def test_the_once_rule_holds_across_two_checkouts_of_one_commit(tmp_path, clean):
    """The red team's B-1: two `git worktree`s of the freeze row's commit (two clean checkouts, each with the
    commit's own ledger copy): the first is granted ts_rank, the second is refused by the shared markers."""
    before = _real_refs()
    repo, fsha = _tree(tmp_path, freeze=True)
    second = tmp_path / "second"
    _git(repo, "worktree", "add", "-q", "--detach", str(second), "HEAD")
    _rank_in(repo, fsha)
    assert len(list(TS.TSLedger(second))) == 0                                 # the second copy holds no line
    with pytest.raises(R.JudgedBlockSealed, match="ranking read is spent"):
        _rank_in(second, fsha)
    refs = _git(second, "for-each-ref", "--format=%(refname)", "refs/s2x").stdout.decode().split()
    assert refs == ["refs/s2x/ts-rank/F-15", "refs/s2x/ts-rank/category/gap"]
    assert [x["purpose"] for x in TS.TSLedger(second)] == ["ts_choose", "ts_choose"]   # no ts_rank line written
    assert _real_refs() == before                                              # this repository untouched


@pytest.mark.parametrize("planted,cats,refused", [
    ("refs/s2x/ts-rank/F-15", ("gap",), True),                                 # the declaration's marker
    ("refs/s2x/ts-rank/category/vwap", ("gap", "vwap"), True),                 # a category's marker
    ("refs/s2x/ts-rank/category/vwap", ("gap",), False),                       # control: another category
    ("refs/s2x/ts-rank/F-14", ("gap",), False),                                # control: another declaration
])
def test_a_planted_marker_is_refused(tmp_path, clean, planted, cats, refused):
    repo, fsha = _tree(tmp_path, freeze=True)
    _git(repo, "update-ref", planted, "HEAD")
    if refused:
        with pytest.raises(R.JudgedBlockSealed, match="ranking read is spent"):
            _rank_in(repo, fsha, cats=cats)
        assert len(_git(repo, "for-each-ref", "refs/s2x").stdout.decode().split("\n")) == 2   # nothing created
    else:
        _rank_in(repo, fsha, cats=cats)


def test_the_markers_are_create_only(tmp_path):
    repo, _ = _tree(tmp_path)
    assert TS.take_rank_markers(repo, TSS.DECLARATION_REL, ["ext"]) == ["refs/s2x/ts-rank/F-15",
                                                                         "refs/s2x/ts-rank/category/ext"]
    for decl, cats in ((TSS.DECLARATION_REL, ["vsurge"]), ("prereg/F-99_x.md", ["ext"]),
                       ("PREREG\\F-15_TRIGGER_SCREEN_W1.md", ["vsurge"])):
        with pytest.raises(R.JudgedBlockSealed, match="spent"):
            TS.take_rank_markers(repo, decl, cats)
    assert TS.rank_markers("prereg\\F-15_trigger_screen_w1.md", ["gap"]) == TS.rank_markers(TSS.DECLARATION_REL,
                                                                                                ["gap"])


@pytest.mark.parametrize("var", ["GIT_DIR", "GIT_COMMON_DIR"])
def test_a_planted_git_dir_is_refused(tmp_path, monkeypatch, var):
    """The red team's n-3: an inherited GIT_DIR (or GIT_COMMON_DIR) pointing at another repository is refused, and no
    marker is created in either; one pointing at this repository's own git dir passes."""
    before = _real_refs()
    repo, _ = _tree(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    _git(other, "init", "-q")
    _git(other, "commit", "-q", "--allow-empty", "-m", "x")
    monkeypatch.setenv(var, str(other / ".git"))
    with pytest.raises(R.JudgedBlockSealed, match="common dir"):
        TS.take_rank_markers(repo, TSS.DECLARATION_REL, ["ext"])
    with pytest.raises(R.JudgedBlockSealed, match="common dir"):
        TS.held_markers(repo, TSS.DECLARATION_REL, ["ext"])
    monkeypatch.delenv(var)
    for r in (repo, other):
        assert _git(r, "for-each-ref", "refs/s2x").stdout.decode().strip() == ""
    monkeypatch.setenv("GIT_DIR", str(repo / ".git"))
    assert TS.take_rank_markers(repo, TSS.DECLARATION_REL, ["ext"])[0] == "refs/s2x/ts-rank/F-15"
    monkeypatch.delenv("GIT_DIR")
    assert len(_git(repo, "for-each-ref", "refs/s2x").stdout.decode().split("\n")) == 3
    assert _git(other, "for-each-ref", "refs/s2x").stdout.decode().strip() == ""
    assert _real_refs() == before


def test_the_declaration_is_normalised_in_the_once_rule(tmp_path, clean):
    """The red team's m-10: a backslash and upper-case form of a declaration already ranked is refused."""
    repo, _ = _tree(tmp_path)
    door = TR.LedgerDoor(_fake_bars, TS.TSLedger(repo))
    gc = door.choose(declaration="prereg/F-90_x.md", run="a", role="recompute", what="r")
    door.finish(gc)
    door.rank(declaration="prereg/F-90_x.md", categories=["gap"], run="a", freeze_rel="f", freeze_sha256="0",
              what="rank")
    door2 = TR.LedgerDoor(_fake_bars, TS.TSLedger(repo))
    gc = door2.choose(declaration="prereg/F-90_x.md", run="b", role="recompute", what="r")
    door2.finish(gc)
    with pytest.raises(TR.TSReadRefused, match="once rule"):
        door2.rank(declaration="PREREG\\F-90_X.md", categories=["ext"], run="b", freeze_rel="f",
                   freeze_sha256="0", what="rank")


# ------------------------------------------------------------------------------------------------ A2: the news windows


@pytest.fixture(scope="module")
def inputs() -> NW.Inputs:
    return NW.load_inputs(ROOT)


def _decisions_row(rid: str) -> str:
    text = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
    rows = [ln for ln in text.splitlines() if ln.startswith(f"| {rid} |")]
    assert len(rows) == 1, rid
    return " ".join(rows[0].replace("*", "").split())


def test_each_rule_quotes_its_row():
    for name, r in NW.RULES.items():
        assert " ".join(r["quote"].split()) in _decisions_row(r["row"]), name


def _spans_on(cal: NW.NewsCalendar, d: str) -> set[tuple[int, int, str]]:
    return {(w.first, w.last, w.source) for w in cal.windows_on(d)}


def _w(d: str, a_et: str, b_et: str, src: str, cal: NW.NewsCalendar) -> tuple[int, int, str]:
    x = date.fromisoformat(d)
    return (NW.ct_slot(x, a_et) - cal.before, NW.ct_slot(x, b_et) + cal.after, src)


def test_hand_picked_days(inputs):
    cal = NW.calendar_of(inputs)
    assert (cal.before, cal.after) == (int(inputs.tier1["before"]), int(inputs.tier1["after"]))
    assert NW.ct_slot(date(2021, 6, 1), "10:00") == W.slot(9, 0)               # EDT to CDT
    assert NW.ct_slot(date(2021, 1, 5), "10:00") == W.slot(9, 0)               # EST to CST
    # ISM: the first three business days of June 2021 (1, 2, 3), not the 4th
    for d in ("2021-06-01", "2021-06-02", "2021-06-03"):
        assert _w(d, "10:00", "10:00", "ism", cal) in _spans_on(cal, d), d
    assert not any(s == "ism" for *_x, s in _spans_on(cal, "2021-06-04"))
    # ISM after a holiday: 2021-01-01 is New Year's Day, so January's first three are the 4th, 5th and 6th
    assert date(2021, 1, 1) in inputs.holidays
    assert any(s == "ism" for *_x, s in _spans_on(cal, "2021-01-06"))
    assert not any(s == "ism" for *_x, s in _spans_on(cal, "2021-01-07"))
    # NAR: from the 14th (Monday 2021-06-14), not Friday the 11th
    assert _w("2021-06-14", "10:00", "10:00", "nar_pending_home_sales", cal) in _spans_on(cal, "2021-06-14")
    assert not any(s == "nar_pending_home_sales" for *_x, s in _spans_on(cal, "2021-06-11"))
    # EIA natural gas: Thursday 10:30 ET; the holiday week of Monday 2021-07-05: Wednesday to Friday 10:00-12:00 ET
    assert _w("2021-06-03", "10:30", "10:30", "eia_natural_gas", cal) in _spans_on(cal, "2021-06-03")
    assert date(2021, 7, 5) in inputs.holidays
    for d in ("2021-07-07", "2021-07-08", "2021-07-09"):
        assert _w(d, "10:00", "12:00", "eia_natural_gas_holiday_week", cal) in _spans_on(cal, d), d
    assert not any(s == "eia_natural_gas_holiday_week" for *_x, s in _spans_on(cal, "2021-07-06"))
    # Memorial Day (Monday 2021-05-31): that week's Wednesday 2021-06-02 carries the holiday-week span; a Wednesday of
    # a week with no holiday (2021-06-09) carries no natural gas window, and its Thursday the 10:30 ET one
    assert _w("2021-06-02", "10:00", "12:00", "eia_natural_gas_holiday_week", cal) in _spans_on(cal, "2021-06-02")
    assert not any(s.startswith("eia_natural_gas") for *_x, s in _spans_on(cal, "2021-06-09"))
    assert {s for *_x, s in _spans_on(cal, "2021-06-10") if s.startswith("eia_natural_gas")} == {"eia_natural_gas"}


def test_the_conference_board_gap(inputs):
    cal = NW.calendar_of(inputs)
    months = [(y, m) for y in (2020, 2021) for m in range(1, 13)
              if not any(d.year == y and d.month == m for d in inputs.cb_days)]
    assert months, "every choice-year month has a Conference Board row: the gap rule is untested"
    y, m = months[0]
    bd = NW.business_days(y, m, inputs.holidays)
    last = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).day
    for d in bd:
        got = any(s == "conference_board_gap" for *_x, s in _spans_on(cal, d.isoformat()))
        assert got == (d.day > last - 7), d
    covered = [d for d in sorted(inputs.cb_days) if d.year in (2020, 2021)]
    if covered:
        assert not any(s == "conference_board_gap" for *_x, s in _spans_on(cal, covered[0].isoformat()))


def test_unstated_and_tier1_releases(inputs):
    cal = NW.calendar_of(inputs)
    un = [(d, s) for d, t, s in inputs.releases if t == NW.UNSTATED and date(2020, 1, 2) <= d <= date(2021, 12, 31)]
    assert un
    d, src = un[0]
    assert _w(d.isoformat(), "10:00", "12:00", src + "_unstated", cal) in _spans_on(cal, d.isoformat())
    b = sorted(x for x in inputs.bls_0830_days if x.year == 2021)[0]
    got = _spans_on(cal, b.isoformat())
    assert any(a == W.slot(7, 30) - cal.before and z == W.slot(7, 30) + cal.after for a, z, _s in got), got


def test_no_window_outside_the_search_years(inputs):
    cal = NW.calendar_of(inputs)
    for d in ("2019-12-31", "2024-01-02"):
        with pytest.raises(NW.NewsRefused):
            cal.windows_on(d)


def _month_end(d: date) -> date:
    return date(d.year + (d.month == 12), d.month % 12 + 1, 1) - timedelta(days=1)


def _all_windows(cal: NW.NewsCalendar, last: date) -> dict[str, set]:
    out, d = {}, NW.SEARCH_START
    while d <= last:
        if d.weekday() < 5:
            out[d.isoformat()] = _spans_on(cal, d.isoformat())
        d += timedelta(days=1)
    return out


CUTS = (date(2020, 3, 17), date(2020, 11, 25), date(2021, 7, 2), date(2021, 12, 31))


def test_shift_invariance(inputs):
    """No day's windows depend on a calendar row of a later month: the calendar cut at the end of each cut's month
    gives every day up to the cut the windows the whole calendar gives (the calendars are published schedules; the
    Conference Board gap and the holiday week read their own month and week -- an interpretation)."""
    full = NW.calendar_of(inputs)
    for cut in CUTS:
        part = NW.calendar_of(inputs.upto(_month_end(cut)))
        assert _all_windows(part, cut) == _all_windows(full, cut), cut


def test_shift_invariance_kills_a_planted_look_ahead(inputs, monkeypatch):
    """The mutant: a block on each day that exists only when a later month's release is on record. The cut test sees
    it."""
    real = NW.blocks

    def leaky(inp):
        out = real(inp)
        nxt = sorted(d for d, _t, _s in inp.releases)
        for d, *_x in list(out)[:400]:
            later = [x for x in nxt if (x.year, x.month) > (d.year, d.month)]
            if later:
                out.append((d, "11:00", "11:00", "leak"))
        return out

    monkeypatch.setattr(NW, "blocks", leaky)
    full = NW.calendar_of(inputs)
    bad = [cut for cut in CUTS
           if _all_windows(NW.calendar_of(inputs.upto(_month_end(cut))), cut) != _all_windows(full, cut)]
    assert bad, "the shift test did not see a planted look-ahead"


def test_the_production_context_carries_the_windows():
    from extended import day_calendar as DC

    cal = NW.load()
    ctx = NW.context(None, DC.load_sources(), "2021-06-03", 0, cal)
    assert set(cal.windows_on("2021-06-03")) <= set(ctx.windows)


# ------------------------------------------------------------------------------------------------ A3: k*(1)


def _counts(table):
    return lambda ls, k: table(ls, k)


def test_k_ceiling_hand_computed():
    """Per lever session, as `resolution_range`'s rule computes it and its `narrowed` applies it (the lead's rulings on
    m-2 and n-1: not pooled, no minimum across lever sessions). k range (1, 2^23): the grid is 2^0 ... 2^23. ny_am
    flattens 4 of 100 in 2020 from k = 8 (0.04, at most 0.05: its ceiling 2^23); ny_pm 12 of 100 in 2021 from k = 16
    (0.12: its ceiling 8). Each keeps its own. A 2022 count never enters."""
    def table(ls, k):
        if ls == "ny_am":
            return {"2020": [100, 4 if k >= 8 else 0], "2021": [100, 0], "2022": [100, 100]}
        return {"2020": [100, 0], "2021": [100, 12 if k >= 16 else 0], "2022": [100, 100]}

    assert set(TC.lever_sessions("ny")) == {"ny_am", "ny_pm"}
    got = TC.ceilings({"ny": (1.0, 2.0 ** 23)}, _counts(table), line=0.05)
    assert got[("ny_am", 1.0)] == pytest.approx(2.0 ** 23)
    assert got[("ny_pm", 1.0)] == pytest.approx(8.0)
    assert set(got) == {(ls, float(w)) for ls in ("ny_am", "ny_pm") for w in TSS.WS}

    # the pooling mutant: ny_pm flattens 7 of 100 in 2020 from k = 4, ny_am never. Per lever session ny_pm's ceiling
    # is 2; the two pooled would read 7 / 200 = 0.035 and give 2^23
    def table2(ls, k):
        return {"2020": [100, 7 if (ls == "ny_pm" and k >= 4) else 0], "2021": [100, 0]}

    got2 = TC.ceilings({"ny": (1.0, 2.0 ** 23)}, _counts(table2), line=0.05)
    assert got2[("ny_pm", 1.0)] == pytest.approx(2.0) and got2[("ny_am", 1.0)] == pytest.approx(2.0 ** 23)

    # a lever session with no ceiling (its least k above the line) is none; the other keeps its own
    def table3(ls, k):
        return {"2020": [100, 10 if ls == "ny_pm" else 0], "2021": [100, 0]}

    got3 = TC.ceilings({"ny": (1.0, 2.0 ** 23)}, _counts(table3), line=0.05)
    assert got3[("ny_pm", 1.0)] is None and got3[("ny_am", 1.0)] == pytest.approx(2.0 ** 23)
    with pytest.raises(TC.CeilingRefused):
        TC.ceilings({"ny": (1.0, 2.0)}, _counts(table), years=("2022", "2023"))
    assert TC.ceilings({"ny": (1.0, 2.0)}, _counts(table), available=("london",)) == {}


DAY = "2021-03-03"
AM, PM = 17 * 60, 20 * 60                       # 10:00 and 13:00 CT, minutes after the 17:00 CT reopen


def _order_k(k_values, live, kn, w=1.0, day=DAY):
    """The k an order going live at `live` takes, as `book_variant`'s `stop_of` reads it."""
    return k_values.get(RN.k_key(RN.lever_of(live, day), kn, w))


def _min_across(k_range, ceil):
    """The mutant the lead names: each lever session capped by the least ceiling of its S1 session's lever sessions
    (a lever session with none stands the whole S1 session aside)."""
    from extended import s1_range as S1

    least = {}
    for (ls, w), c in ceil.items():
        key = (S1.LEVER_SESSIONS[ls], w)
        least[key] = None if (c is None or least.get(key, 0.0) is None) else min(c, least.get(key, c))
    return RN.k_values_of(k_range, {(ls, w): least.get((S1.LEVER_SESSIONS[ls], w), None)
                                    for ls in RN.LEVER_SESSIONS for w in TSS.WS if (S1.LEVER_SESSIONS[ls], w) in least})


def _per_order_holds(fn) -> bool:
    """n-1's check: k range (1, 64), k_1 = 4 and k_2 = 16. ny_am's k*(1) 2^23 and ny_pm's 8: a 10:00 CT order keeps
    k_2 = 16, a 13:00 CT order is capped to 8. ny_pm with none: only the 13:00 order holds off."""
    kr = {"ny": [1.0, 64.0], "london": None}
    ceil = {(ls, float(w)): c for ls, c in (("ny_am", 2.0 ** 23), ("ny_pm", 8.0)) for w in TSS.WS}
    _c, kv = fn(kr, ceil)
    ok = (_order_k(kv, AM, "k1") == pytest.approx(4.0) and _order_k(kv, AM, "k2") == pytest.approx(16.0)
          and _order_k(kv, PM, "k1") == pytest.approx(4.0) and _order_k(kv, PM, "k2") == pytest.approx(8.0))
    _c, kv2 = fn(kr, {**ceil, **{("ny_pm", float(w)): None for w in TSS.WS}})
    ok = ok and _order_k(kv2, PM, "k2") is None and _order_k(kv2, AM, "k2") == pytest.approx(16.0)
    return bool(ok)


def test_each_order_is_capped_by_its_own_lever_session():
    """The lead's ruling on n-1 (the declaration's literal text, as `resolution_range.narrowed` applies it): k_j' =
    min(k_j, k*(1) of the lever session the order goes live in). The mutant that takes the minimum across lever
    sessions is killed."""
    assert RN.lever_of(AM, DAY) == "ny_am" and RN.lever_of(PM, DAY) == "ny_pm"
    from extended import lever_space as LS
    b = LS.ny_boundary(date.fromisoformat(DAY))
    assert (RN.lever_of(b - 1, DAY), RN.lever_of(b, DAY)) == ("ny_am", "ny_pm")    # session_windows' [ny_start, b)
    assert RN.lever_of(60, DAY) == RN.session_of(60, DAY) != "ny"
    assert _per_order_holds(RN.k_values_of)
    assert not _per_order_holds(_min_across), "the min-across-lever-sessions mutant was not killed"
    c, kv = RN.k_values_of({"ny": [1.0, 64.0]}, {})
    assert all(x is None for x in kv.values()) and set(c) == {f"{ls}|{TSS.W_LABELS[w]}" for ls in RN.LEVER_SESSIONS
                                                               for w in TSS.WS}


def test_bracket_collapse_is_counted():
    """Reporting only: k_1' = k_2' when both are capped at the lever session's ceiling (ny_pm at 3: 3 and 3)."""
    kr = {"ny": [1.0, 64.0]}
    ceil = {(ls, float(w)): c for ls, c in (("ny_am", 100.0), ("ny_pm", 3.0)) for w in TSS.WS}
    _c, kv = RN.k_values_of(kr, ceil)
    vs = TSS.variants()
    got = RN.bracket_collapse(kv, vs)
    w0 = TSS.W_LABELS[TSS.WS[0]]
    assert got["by_lever_session"][f"ny_pm|{w0}"] is True and got["by_lever_session"][f"ny_am|{w0}"] is False
    assert got["by_lever_session"][f"london|{w0}"] is None
    pairs = {(v.setting_id, float(v.w)) for v in vs}
    assert got["settings"] == len(pairs) and got["settings_by_lever_session"]["ny_pm"] == len(pairs)
    assert got["settings_by_lever_session"]["ny_am"] == 0 and got["settings_collapsed"] == 0
    _c, kv1 = RN.k_values_of(kr, {k: (3.0 if k[0] == "ny_pm" else None) for k in ceil})
    assert RN.bracket_collapse(kv1, vs)["settings_collapsed"] == len(pairs)


def test_run2_checks_each_lever_sessions_ceiling():
    """The red team's n-2: run 1's manifest and the freeze file carry each lever session's k*(1); run 2 refuses a
    difference from its recompute, and a manifest without them."""
    c, _kv = RN.k_values_of({"ny": [1.0, 64.0]}, {("ny_pm", float(w)): 8.0 for w in TSS.WS})
    sa = {"ceilings": c}
    RN.check_lever_ceilings(sa, {"stage_a": {"ceilings": dict(c)}}, {"lever_ceilings": dict(c)})
    k = f"ny_pm|{TSS.W_LABELS[TSS.WS[0]]}"
    for fz, m in (({**c, k: 4.0}, c), (c, {**c, k: None}), (c, None)):
        with pytest.raises(RN.RunRefused, match="n-2"):
            RN.check_lever_ceilings(sa, {"stage_a": {"ceilings": fz}}, {"lever_ceilings": m})


@dataclasses.dataclass(frozen=True)
class _Slot:
    source: str
    entry: str
    latency: int
    k: float


@dataclasses.dataclass(frozen=True)
class _Route:
    slots: tuple


def test_with_k_refuses_all_but_the_reference_cell():
    ok = _Route((_Slot("p14", "market", 5, 1.0),))
    assert TC.with_k(ok, 3.5).slots[0].k == 3.5
    for bad in (_Route((_Slot("rl3", "market", 5, 1.0),)), _Route((_Slot("p14", "stop", 5, 1.0),)),
                _Route((_Slot("p14", "market", 3, 1.0),)), _Route(ok.slots * 2)):
        with pytest.raises(TC.CeilingRefused):
            TC.with_k(bad, 3.5)


def test_production_ceilings_refuse_a_ranking_year_day():
    class D:
        class hist:
            days = ("2021-12-31", "2022-01-03")

    with pytest.raises(TR.RankingYearsRefused):
        RN._prod_ceilings(str(ROOT), D, {"ny": (1.0, 2.0)}, pd.DataFrame({"date": [], "day_kind": []}))


def test_production_ceilings_end_to_end_on_synthetic_bars():
    """The red team's m-8: `_prod_ceilings` itself (the blob check, the choice-year check, the day kinds from the
    table, the trailing ranges, `counts_on`, `with_k` on a real one-component p14 route, the rule) on the synthetic
    route world (tests/survey_route_world.py, 2021), against `resolution_range` read directly."""
    import sys
    from types import SimpleNamespace

    sys.path.insert(0, str(ROOT / "tests"))
    import survey_route_world as RW

    from extended import resolution_range as RES
    from extended import survey_route as SR
    from extended import triggers as T

    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    kw = RW.build_kw(hist, cal)
    sp = RW.space()

    def base_route():
        d = RW.base_point(sp)
        d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=0, last=300, S1=1.0, S2=1.0)
        for name in sp.names():
            d.setdefault(name, None)
        with RW.s1_loaded():
            return SR.route(sp, d, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})

    rt0 = base_route()
    ref = SimpleNamespace(route=lambda ls, k: TC.with_k(rt0, k), sessions=lambda: ("london",))
    table = pd.DataFrame({"date": list(kw["day_kinds"]), "day_kind": list(kw["day_kinds"].values())})
    kr = {"london": (0.5, 3.0)}
    got = RN._prod_ceilings(str(ROOT), SimpleNamespace(hist=hist), kr, table, reference=ref, cal=cal,
                            fee=kw["fee_for_stop"])
    trail = SR.trailing(hist, day_kinds=kw["day_kinds"], cal=cal)
    pts = []
    for k in RES.k_grid(*kr["london"]):
        c = RES.session_counts(TC.with_k(rt0, k), hist, trail=trail, ws=(1.0,), **kw)[1.0]
        pts.append((k, RES.unresolved_share(c, TSS.CHOICE_YEARS)))
    want = RES.k_ceiling(pts, TSS.K2_FLAT_MAX)
    assert got[("london", 1.0)] == want
    assert any(s is not None for _k, s in pts), "no trade on the grid: the check would be vacuous"
    with pytest.raises(RN.RunRefused, match="day kinds"):
        RN._prod_ceilings(str(ROOT), SimpleNamespace(hist=hist), kr, table.drop(columns="day_kind"), reference=ref,
                          cal=cal, fee=kw["fee_for_stop"])


def test_the_reference_identity_is_checked():
    ident = RN.reference_identity(ROOT)
    assert set(ident["files"]) == set(RN.REFERENCE_FILES) and all(ident["files"].values())
    assert ident["files"]["extended/resolution_range.py"] == RN.REFERENCE_BLOBS["extended/resolution_range.py"]
    RN.check_reference({"reference": ident}, json.loads(json.dumps(ident)))
    bad = json.loads(json.dumps(ident))
    bad["files"]["scripts/f13_pilot.py"] = "0" * 40
    with pytest.raises(RN.RunRefused, match="reference route"):
        RN.check_reference({"reference": ident}, bad)
    with pytest.raises(RN.RunRefused, match="reference route"):
        RN.check_reference({"reference": ident}, None)


# ------------------------------------------------------------------------------------------------ B: reporting items


TERMS = {"MNQ": (0.5, 1.0), "NQ": (5.0, 2.0)}


def test_trade_dollars_hand_computed():
    t = {"gross_ticks": 40, "order_kind": W.MARKET, "kind": "t"}
    assert RN.trade_dollars(t, TERMS) == {"usd_mnq": (40 - 1 - 0) * 0.5 - 1.0, "usd_nq": (40 - 1 - 0) * 5.0 - 2.0}
    t = {"gross_ticks": -40, "order_kind": W.STOP_ENTRY, "kind": "s"}
    assert RN.trade_dollars(t, TERMS) == {"usd_mnq": (-40 - 0 - 1) * 0.5 - 1.0, "usd_nq": (-40 - 0 - 1) * 5.0 - 2.0}
    t = {"gross_ticks": 3, "order_kind": W.MARKET, "kind": "f"}
    assert RN.trade_dollars(t, TERMS)["usd_nq"] == (3 - 1 - 2) * 5.0 - 2.0
    from extended import modes_terms as MT

    tv, rt = MT.tick_values(), MT.topstep_round_turn()
    assert RN.contract_terms() == {"MNQ": (tv["MNQ"], rt[0]), "NQ": (tv["NQ"], rt[1])}


def test_dollar_columns_recompute_from_the_trades():
    tr = [{"usd_mnq": 1.0, "usd_nq": 10.0, "year": "2020"}, {"usd_mnq": -3.0, "usd_nq": -30.0, "year": "2021"},
          {"usd_mnq": 5.0, "usd_nq": 50.0, "year": "2021"}]
    got = RN._dollar_cols(tr, "")
    assert got == {"usd_mnq": 1.0, "usd_mnq_sum": 3.0, "usd_nq": 10.0, "usd_nq_sum": 30.0}
    assert RN._dollar_cols([x for x in tr if x["year"] == "2021"], "_2021")["usd_nq_sum_2021"] == 20.0


def _closes(n: int = 700, shift: float = 0.0) -> np.ndarray:
    k = np.arange(n, dtype=float)
    return 100.0 + W.TICK * np.round(8 * np.sin(k / 3.0) + 5 * np.cos(k / 7.0) + shift)


def test_walk_net_sits_between_r0_and_r0_less_the_dearest_exit():
    """A driftless walk at w = 1 has zero gross expectation: walk_net's net R is r0 less the expected exit cost above
    the least (between 0 and the flatten's 2 ticks over S)."""
    c = _closes()
    costs = W.Costs(1.2)
    for S, kind in ((8, W.MARKET), (40, W.STOP_ENTRY), (120, W.MARKET)):
        t = {"stop_ticks": S, "target_ticks": W.target_ticks(1.0, S), "fill_slot": 600, "alert": 599,
             "order_kind": kind}
        x = RN.walk_net_r(t, c, costs)
        from extended import ts_book as TB

        r0 = TB.r0(S, kind, costs)
        assert r0 - 2.0 / S - 1e-9 <= x <= r0 + 1e-9, (S, x, r0)


def test_walk_net_reads_no_bar_after_the_alert():
    c = _closes()
    t = {"stop_ticks": 20, "target_ticks": 20, "fill_slot": 600, "alert": 599, "order_kind": W.MARKET}
    a = RN.walk_net_r(t, c, W.Costs(1.2))
    c2 = c.copy()
    c2[600:] += 37 * W.TICK * np.arange(1, c2.size - 599)
    assert RN.walk_net_r(t, c2, W.Costs(1.2)) == a                             # after the alert: unchanged
    c3 = c.copy()
    c3[560:600] += W.TICK * 9 * np.arange(40)
    assert RN.walk_net_r(t, c3, W.Costs(1.2)) != a                             # control: the lookback is read


def test_variant_rows_and_the_trade_file_columns():
    vs = TSS.variants()[:3]
    rows = RN.variant_rows(vs, run="r", role="run1", years=TSS.CHOICE_YEARS, block=12345678)
    assert [r["params"]["variant"] for r in rows] == [v.id for v in vs]
    assert all(r["prereg_id"] == "F-15" and r["label"] == RN.EXPOSED_LABEL and r["params"]["exposed"] for r in rows)
    trades = [{"date": "2021-06-01", "fill_price": 100.25, "excess": 0.1, "usd_mnq": 1.0}]
    f = RN.trades_frame([(vs[0], trades)])
    assert "fill_price" not in f.columns and "w" not in f.columns and list(f["variant"]) == [vs[0].id]


# ------------------------------------------------------------------------------------------------ C: m-3


def test_the_gap_rebook_leaves_out_a_resting_fills_own_bar():
    """A buy stop entry filled at e on bar 11 (fill_slot 10) whose bar opened 20 ticks below e and traded to the stop
    (S = 8): the walk books the stop on its fill bar; no gap is rebooked (the bar opened before the position). The
    same open on a later bar is a gap of 12 ticks (the control)."""
    n = 20
    e = 100.0
    o = np.full(n, e)
    h = np.full(n, e + 2 * W.TICK)
    lo = np.full(n, e - 2 * W.TICK)
    o[11], lo[11], h[11] = e - 20 * W.TICK, e - 21 * W.TICK, e
    o[13], lo[13] = e - 20 * W.TICK, e - 21 * W.TICK
    base = {"stop_ticks": 8, "target_ticks": 8, "side": 1, "fill_price": e, "fill_slot": 10, "kind": "s",
            "window_flatten": False, "resting": True, "live": 5, "excess": -1.0}
    own = RN.trade_extras({**base, "exit_slot": 11}, o, h, lo, None)
    assert own["gap_over"] == 0 and own["fill_touch"] and own["excess_gap"] == -1.0
    later = RN.trade_extras({**base, "exit_slot": 13}, o, h, lo, None)
    assert later["gap_over"] == 12 and later["excess_gap"] == pytest.approx(-1.0 - 12 / 8)
    market = RN.trade_extras({**base, "resting": False, "exit_slot": 11}, o, h, lo, None)
    assert market["gap_over"] == 12


# ------------------------------------------------------------------------------------------------ m-1: the wiring


def test_the_script_passes_no_gate():
    import ast

    tree = ast.parse((ROOT / "scripts" / "ts_screen.py").read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr in ("run1", "run2", "freeze_check")]
    assert {c.func.attr for c in calls} >= {"run1", "run2", "freeze_check"}
    assert not any(k.arg == "gate" for c in calls for k in c.keywords)


def test_a_test_gate_is_refused_in_a_clean_run(monkeypatch):
    from extended import CLEAN_RUN_ENV

    assert RN._gate_of(lambda: {"sha256": "a"}) == {"sha256": "a"}            # control: outside a clean run
    monkeypatch.setenv(CLEAN_RUN_ENV, "clean-t")
    with pytest.raises(RN.RunRefused, match="inside a clean run"):
        RN._gate_of(lambda: {"sha256": "a"})


def test_the_same_calibration():
    RN.check_same_calibration({"calibration": {"sha256": "a" * 64}}, {"sha256": "a" * 64})
    for params, got in (({"calibration": {"sha256": "a" * 64}}, {"sha256": "b" * 64}),
                        ({"calibration": {"calibration": "x"}}, {"sha256": "b" * 64}),
                        ({"calibration": "a string"}, {"sha256": "a"}), ({}, {"sha256": "a"}),
                        ({"calibration": {"sha256": "a"}}, {})):
        with pytest.raises(RN.RunRefused, match="by sha256"):
            RN.check_same_calibration(params, got)


def test_freeze_check(tmp_path):
    (tmp_path / "m.json").write_text(json.dumps({"parameters": {"calibration": {"sha256": "c" * 64}}}),
                                     encoding="utf-8")
    rp = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))["parameters"]  # noqa: E731
    assert RN.freeze_check(tmp_path, "m.json", rp, gate=lambda: {"sha256": "c" * 64})["sha256"] == "c" * 64
    with pytest.raises(RN.RunRefused):
        RN.freeze_check(tmp_path, "m.json", rp, gate=lambda: {"sha256": "d" * 64})


# ------------------------------------------------------------------------------------------------ n-2, n-3


def test_every_form_of_the_pin_row():
    p, h, o = TSS.DECLARATION_REL, TSS.DECLARATION_SHA256, "e" * 64
    assert TSS.pin_shas(f"| E-1 | x | `{p}` sha256 `{h}` | y |") == {h}
    assert TSS.pin_shas(f"| E-1 | x | `{p}` (LF sha256 `{o}`) | y |") == {o}
    assert TSS.pin_shas(f"| E-1 | x | {p} sha256 {o} | y |") == {o}
    assert TSS.pin_shas(f"| E-1 | x | `{p}` at `{h}`; `prereg/F-14_trigger_screen.md` sha256 `{o}` | y |") == {h}
    assert TSS.pin_shas(f"| E-1 | `{p}` | the result sha256 `{o}` |") == set()     # another cell
    assert TSS.pin_shas((ROOT / "DECISIONS.md").read_text(encoding="utf-8")) == {h}


def test_the_declaration_is_read_once_while_unchanged(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text("a", encoding="utf-8")
    assert TSS.read_cached(f) == "a"
    info = TSS._read_at.cache_info()
    assert TSS.read_cached(f) == "a" and TSS._read_at.cache_info().hits == info.hits + 1
    f.write_text("bb", encoding="utf-8")
    assert TSS.read_cached(f) == "bb"
    assert TSS.read_cached(tmp_path / "absent") is None

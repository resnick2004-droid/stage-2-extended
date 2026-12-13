"""Q-297b part 3b (the combined survey's draft, section 1's baselines under the head's items 6 and 12): the registered
baselines' bundles under the combined family's news rule (`scripts/h4_rebaseline.py` `registered_parts`, the rule's
`registered_cut` and `baseline_facts`), the naive coin's day context under it (`coin_context_fn`), and the baselines'
flatten stress (`combined_news.rule_baseline_job`, `baseline_flatten_stress`). Synthetic bars only
(`tests/combined_news_fixtures.py`; the vendored block builder and the toy world's race in child processes). Every
check has a planted change that fails it."""
from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import combined_news_fixtures as F  # noqa: E402

from extended import combined_news as CN  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402
from scripts import h4_rebaseline as H4R  # noqa: E402

#: the house's tail of a registered bundle (`_build_facts_for_trades` on the fixture's registered-shaped table, the
#: coin's under the house's context) at aa3a68b, before this build: kept trades, facts and statistics
GOLDEN_TAIL = "0e63ea4a899dd4247afa27aed32135f642d17df5fbd997d437c5d887a99db3db"
RR = (1.0, 1.5)


class _Cal:
    """A stand-in for `ts_news.NewsCalendar`: the fixture's windows by date."""

    def windows_on(self, day):
        return F.NEWS.get(F.DAYS.index(str(day)[:10]), ())


def rule(mode=CN.HOLD) -> CN.NewsRule:
    return CN.NewsRule(_Cal(), mode, {"mode": mode, "files": {}})


def _digest(kept, facts, st) -> str:
    rows = [[k, repr(v)] for k, v in sorted(facts.items())]
    return F._h(F._frame_bytes(kept), json.dumps(rows).encode(), json.dumps(st, sort_keys=True, default=str).encode())


def _house_table() -> pd.DataFrame:
    """The golden's table: the coin's under the house's fixture context."""
    return F.coin_out().trades


def _bare_table() -> pd.DataFrame:
    """A registered-shaped table built with no news window and no FOMC day out (only the closed window): the table a
    registered baseline brings, from which the rule's windows remove rows."""
    return F.coin_out(lambda d, i: T.DayContext(i, d.isoformat())).trades


class _Gate:
    """A stand-in for the vendored `score_fv3_grid.gate_blocks` (its own test is the child's): records its calls."""

    def __init__(self):
        self.calls = []

    def __call__(self, trades, days, tv, rr, **kw):
        self.calls.append(len(trades))
        return [("block", len(trades))], len(trades)


def _parts(table, news_rule=None, design="p14", gate=None):
    return H4R.registered_parts(table, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR,
                                gate_blocks=gate or _Gate(), design=design, news_rule=news_rule)


# ------------------------------------------------------------------------------------------------ the house's path


def test_the_house_path_is_byte_identical():
    """Under the house's calendar (`news_rule` None, every H4 and survey run) the registered tail builds exactly what it
    built before this change (the golden digest from aa3a68b), keeps the registered blocks, adds no key."""
    g = _Gate()
    kept, facts, blocks, st = _parts(_house_table(), None, gate=g)
    assert _digest(kept, facts, st) == GOLDEN_TAIL
    assert blocks == ["raw"] and g.calls == [] and "news_rule" not in st
    ref = H4R._build_facts_for_trades(_house_table(), list(F.DAYS), F.arrays(), tick_value=0.5, entry_ticks=1.0,
                                      rr_cols=RR)
    assert _digest(*ref) == GOLDEN_TAIL


def test_the_golden_check_can_fail():
    """Positive control: one trade fewer moves the digest."""
    kept, facts, _b, st = _parts(_house_table().iloc[1:].reset_index(drop=True), None)
    assert _digest(kept, facts, st) != GOLDEN_TAIL


def test_a_non_rule_is_refused():
    with pytest.raises(Exception, match="NewsRule"):
        _parts(_house_table(), SimpleNamespace(mode="hold"))
    with pytest.raises(Exception, match="NewsRule"):
        H4R.coin_context_fn(None, SimpleNamespace())
    with pytest.raises(Exception, match="NewsRule"):
        H4R.build_rule_bundle("p14", news_rule=SimpleNamespace(mode="hold"))
    with pytest.raises(Exception, match="build_bundle"):                 # the house's path is build_bundle, pinned
        H4R.build_rule_bundle("p14", news_rule=None)
    with pytest.raises(Exception, match="with its facts"):
        H4R.build_registered_bundle("p14", with_facts=False, news_rule=rule())


# ------------------------------------------------------------------------------------------------ under the rule


@pytest.mark.parametrize("mode", [CN.HOLD, CN.FLATTEN])
def test_only_what_the_rule_names_changes(mode):
    """Under the rule (hold, and the flatten stress): the rows `registered_removals` names are gone, every other row and
    its facts are the house's (re-keyed), only the stress's limits are cut, and the blocks are rebuilt on what is left;
    `check_rule_bundle` holds."""
    t = _bare_table()
    r = rule(mode)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    g = _Gate()
    ruled = _parts(t, r, gate=g)
    gone = CN.registered_removals(house[0], r, latency=lat)
    assert gone, "the fixture's windows remove some rows"
    st = ruled[3]
    assert st["rule_removed"] == len(CN.registered_removals(t, r, latency=lat)) > 0
    assert st["news_rule"] == {"mode": mode, "files": {}}
    assert set(st["rule_removed_rows"][0]) == {"date", "decision_slot_minutes"}      # never a price
    assert len(ruled[0]) == len(house[0]) - len(gone) and g.calls == [len(ruled[0])]
    assert CN.check_rule_bundle(house[:2], ruled[:2], r, F.DAYS, latency=lat) == []
    if mode == CN.HOLD:
        assert st["rule_limits_cut"] == 0
    else:
        assert st["rule_limits_cut"] > 0
        cut = [f for f in ruled[1].values() if f.limit < max(int(f.entry), int(W.FLAT_ENTRY))]
        assert len(cut) == st["rule_limits_cut"]
        for f in cut:                                   # cut at a window's flatten bar, never before the fill
            d = F.DAYS[[k for k, v in ruled[1].items() if v is f][0][0]]
            assert any(w.flatten_index == f.limit for w in r.day_windows(d)) and f.entry <= f.limit


def test_no_kept_registered_entry_falls_inside_a_window():
    t = _bare_table()
    r = rule()
    kept = _parts(t, r)[0]
    for p in range(len(kept)):
        d = str(kept["date"].iloc[p])
        live = int(kept["decision_slot_minutes"].iloc[p]) + int(H4R.BASELINE_LATENCY["p14"])
        stamp = int(kept["entry_t"].iloc[p]) - 1
        assert not any(w.contains(live) or w.contains(stamp) or live < w.first <= stamp for w in r.day_windows(d))


@pytest.mark.parametrize("plant", ["extra_row", "limit", "kind", "kept_removed"])
def test_a_planted_extra_change_is_caught(plant):
    """`check_rule_bundle` catches a change the rule does not name: one more row gone, a limit moved, a kind changed,
    a row the rule removes kept."""
    t = _bare_table()
    r = rule(CN.FLATTEN)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf = _parts(t, r)[:2]
    if plant == "extra_row":
        kt2 = kt.iloc[1:].reset_index(drop=True)
        kf2 = {k: v for k, v in kf.items() if k != min(kf)}
        kt, kf = kt2, kf2
    elif plant == "limit":
        k = sorted(kf)[3]
        kf = {**kf, k: dataclasses.replace(kf[k], limit=int(kf[k].limit) + 1)}
    elif plant == "kind":
        k = sorted(kf)[4]
        R = next(iter(kf[k].kinds))
        kf = {**kf, k: dataclasses.replace(kf[k], kinds={**kf[k].kinds, R: "s" if kf[k].kinds[R] != "s" else "t"})}
    else:
        kt, kf = house[0], dict(house[1])
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat)


def test_the_hold_rule_keeps_every_limit_and_the_stress_guards_breakeven():
    """Under hold, `baseline_facts` returns every fact unchanged; under the stress a historical breakeven exit whose
    move bar is no longer before the cut limit reads as a flatten (the builder's own guard), and one whose move bar is
    still before it stays a breakeven."""
    _kt, kf, _b, _s = _parts(_bare_table(), rule())
    same, n = rule().baseline_facts(kf, F.DAYS, latency=5)
    assert n == 0 and all(same[k] is kf[k] for k in kf)
    k0 = next(k for k in sorted(kf) if kf[k].be_open is not None and kf[k].be_open + 3 < kf[k].limit
              and (kf[k].decision > T.CLOSED_LAST or kf[k].be_open + 8 < T.CLOSED_FIRST))   # no closed window between
    f = dataclasses.replace(kf[k0], kinds={R: "b" for R in kf[k0].kinds})
    day = F.DAYS[k0[0]]
    for first, want in ((int(f.entry), "f"), (int(f.be_open) + 2, "b")):
        win = T.Window(first, first + 5, "news", "planted")
        rb = CN.NewsRule(SimpleNamespace(windows_on=lambda d, w=win: (w,) if str(d)[:10] == day else ()),
                         CN.FLATTEN, {"mode": CN.FLATTEN, "files": {}})
        got, n = rb.baseline_facts({k0: f}, F.DAYS, latency=0)
        assert n == 1 and got[k0].limit == win.flatten_index
        assert set(got[k0].kinds.values()) == {want}


# ------------------------------------------------------------------------------------------------ the naive coin


def test_the_coin_context_is_the_houses_without_a_rule(monkeypatch):
    """`coin_context_fn(src, None)` is the house's day context, call for call; with the rule it is the rule's on it."""
    from extended import day_calendar as DC

    seen = []

    def fake(src, market, d, i, *, reads_overnight, rules):
        seen.append((src, market, d, i, reads_overnight, rules.name))
        return T.DayContext(i, d.isoformat(), bls=True, fomc=(i == 2))

    monkeypatch.setattr(DC, "day_context", fake)
    d = date.fromisoformat(F.DAYS[2])
    a = H4R.coin_context_fn("src", None)(d, 2)
    assert a == T.DayContext(2, F.DAYS[2], bls=True, fomc=True)
    assert seen == [("src", "NQ", d, 2, True, W.STAGE2.name)]
    b = H4R.coin_context_fn("src", rule())(d, 2)
    assert b == rule().apply(a) and not b.fomc and not b.bls and b.hold


def test_no_naive_coin_entry_falls_inside_a_window_under_the_rule():
    """The coin under the rule's context: no entry (its order's live minute or its fill bar) inside any window, FOMC
    day traded; under the house's context the golden coin is unchanged (tests/test_combined_news.py's digest)."""
    base = {i: c for i, c in F.contexts().items()}
    r = rule()
    res = F.coin_out(lambda d, i: r.apply(base[i]))
    t = res.trades
    assert len(t) and F.DAYS[2] in set(t["date"].astype(str))
    for p in range(len(t)):
        d = str(t["date"].iloc[p])
        live = int(t["decision_slot_minutes"].iloc[p]) + 5
        stamp = int(t["entry_t"].iloc[p]) - 1
        assert not any(w.contains(live) or w.contains(stamp) for w in r.day_windows(d)), (d, live, stamp)
    house = F.coin_out().trades
    assert F.DAYS[2] not in set(house["date"].astype(str))        # control: the house's FOMC day is out


# ------------------------------------------------------------------------------------------------ the children


def _child(section: str) -> dict:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "combined_rebaseline_child.py"), section], cwd=ROOT,
                       capture_output=True, text=True, timeout=1500, env=env)
    lines = [x for x in r.stdout.splitlines() if x.startswith("{")]
    assert lines, f"no output: {r.stdout[-2000:]} {r.stderr[-4000:]}"
    out = json.loads(lines[-1])
    assert r.returncode == 0 and out.get("ok"), out
    return out


def test_the_vendored_blocks_are_rebuilt_on_the_rules_rows():
    """With the vendored `gate_blocks` (its own process): the house's path keeps the registered blocks; the rule's
    rebuilds them on exactly the kept rows."""
    out = _child("blocks")
    assert out["house_rebuilt"] is False and out["rule_used"] == out["rule_kept"] < out["house_kept"]


def test_the_baselines_flatten_stress_is_keyed_apart():
    """Item 12 for the baselines on the toy world: a baseline's job from a bundle under the flatten stress runs through
    the baseline race under its own arm name, beside only, its major-news count read; a job under hold or the house's
    is refused, and a bundle not built under the rule is refused."""
    out = _child("bstress")
    assert out["arm"] == CN.STRESS_ARM and out["deciding"] is False and out["cut"] > 0
    assert out["refused"] == ["house_bundle", "hold_job", "other_rule"]
    assert out["job_diff"] == [["m3"], ["news_rule"], ["path", "max_total_accounts"]]

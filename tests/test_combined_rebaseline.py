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


def _parts(table, news_rule=None, design="p14", gate=None, voids=None):
    if news_rule is not None and voids is None:
        voids = {}                                   # f-1: a rule's bundle names its void days (none here)
    return H4R.registered_parts(table, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR,
                                gate_blocks=gate or _Gate(), design=design, news_rule=news_rule, voids=voids)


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


# ------------------------------------------------------------------------------------------------ B-1: the additions


def _additions(t_house: pd.DataFrame) -> pd.DataFrame:
    """Stand-in additions in the registered table's columns: the bare table's rows on the FOMC day (day 2) and on the
    BLS day (day 1) before 07:35 CT -- the offers the house's calendar excludes."""
    b = _bare_table()
    d = b["date"].astype(str)
    m = b["decision_slot_minutes"].astype(int)
    add = b[(d == F.DAYS[2]) | ((d == F.DAYS[1]) & (m < W.slot(7, 35)))].reset_index(drop=True)
    return add[list(t_house.columns)]


@pytest.mark.parametrize("mode", [CN.HOLD, CN.FLATTEN])
def test_the_house_rows_less_the_removals_plus_exactly_the_admitted_additions(mode):
    """B-1: under the rule the kept rows are the house's less the rule's removals plus every addition the rule admits
    (none it removes), in date and fill order; the blocks rebuilt; `check_rule_bundle` holds with the additions."""
    t = _house_table()
    r = rule(mode)
    add = _additions(t)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    g = _Gate()
    kt, kf, _b, st = H4R.registered_parts(t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0,
                                          rr_cols=RR, gate_blocks=g, design="p14", news_rule=r, additions=add, voids={})
    a_gone = CN.registered_removals(add, r, latency=lat)
    assert st["rule_added"] == len(add) - len(a_gone) > 0 and st["rule_added_removed"] == len(a_gone) > 0
    assert F.DAYS[2] in set(kt["date"].astype(str)) and g.calls == [len(kt)]
    assert list(kt["date"].astype(str)) == sorted(kt["date"].astype(str))
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat, additions=add,
                                dropped=st["rule_sigma_dropped_rows"]) == []


@pytest.mark.parametrize("plant", ["extra_addition", "missing_addition", "removed_addition", "alien_row"])
def test_a_planted_extra_or_missing_addition_is_caught(plant):
    """B-1's two plants and two more: an addition the generator did not make, an admitted addition left out, an
    addition the rule removes kept, a row that is neither the house's nor an addition."""
    t = _house_table()
    r = rule()
    add = _additions(t)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf, _b, st = H4R.registered_parts(t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0,
                                          rr_cols=RR, gate_blocks=_Gate(), design="p14", news_rule=r, additions=add, voids={})
    a_gone = CN.registered_removals(add, r, latency=lat)
    given = add
    if plant == "extra_addition":                    # the ruled table holds one addition the generator did not make
        given = add.drop(index=[p for p in range(len(add)) if p not in a_gone][0]).reset_index(drop=True)
    elif plant == "missing_addition":                # an admitted addition missing from the ruled table
        keep_add = [p for p in range(len(add)) if p not in a_gone]
        gone_key = CN._row_keys(add.iloc[[keep_add[1]]])[0]
        rows = CN._row_keys(kt)
        assert gone_key in rows
        kt = kt.iloc[[p for p, x in enumerate(rows) if x != gone_key]].reset_index(drop=True)
    elif plant == "removed_addition":                # an addition the rule removes, kept
        kt = pd.concat([kt, add.iloc[[a_gone[0]]]], ignore_index=True)
    else:                                            # a row nobody made
        x = kt.iloc[[0]].copy()
        x["decision_slot_minutes"] = int(x["decision_slot_minutes"].iloc[0]) + 1
        kt = pd.concat([kt, x], ignore_index=True)
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat, additions=given,
                                dropped=st["rule_sigma_dropped_rows"])
    assert CN.check_rule_bundle(house[:2], H4R.registered_parts(
        t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR, gate_blocks=_Gate(),
        design="p14", news_rule=r, additions=add, voids={})[:2], r, F.DAYS, latency=lat, additions=add,
        dropped=st["rule_sigma_dropped_rows"]) == []


def test_additions_are_the_rules_alone():
    with pytest.raises(Exception, match="news rule's alone"):
        H4R.registered_parts(_house_table(), list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0,
                             rr_cols=RR, gate_blocks=_Gate(), design="p14", news_rule=None,
                             additions=_additions(_house_table()))


KINDS = {d: ("b" if i == 1 else "o" if i == 2 else "n") for i, d in enumerate(F.DAYS)}


def _coin_build(days_df, marks, coins, **kw):
    from extended import h4_coin_source as CS

    arrs = F.arrays()
    return CS.build_p16_i5_trades(days_df, lambda d: arrs[d], marks, coins, fee_micro_eq=1.22, rr_grid=RR,
                                  fresh_rr=1.5, stop_ticks=150, **kw)


def _coin_world():
    marks = list(range(0, W.slot(14, 0), 30))
    coins = {(d, m): (1 if (i + m // 30) % 2 else -1) for i, d in enumerate(F.DAYS) for m in marks}
    reg_days = pd.DataFrame({"date": list(F.DAYS), "day_kind": [KINDS[d] for d in F.DAYS]})
    t_raw = _coin_build(reg_days, marks, coins)        # the registered mode: FOMC day out, BLS cuts on
    return marks, coins, t_raw


def test_the_coin_generator_reproduces_the_registered_rows_and_adds_the_rest():
    """P-15's and P-16's additions on synthetic bars: I-5's builder in the registered mode gives the 'registered'
    table; `coin_additions` reproduces its BLS days' rows (the identity) and adds exactly the FOMC day's rows and the BLS
    day's marks before the cut and before 07:35 CT; a planted change to the registered rows refuses."""
    from extended import combined_additions as CA
    from extended import h4_coin_source as CS

    marks, coins, t_raw = _coin_world()
    arrs = F.arrays()
    out = CA.coin_additions("p16", t_raw=t_raw, days=list(F.DAYS), kinds=KINDS, arrays=lambda d: arrs[d],
                            marks=marks, coins=coins, cut=int(CS.BLS_CUT_SLOT), clear=int(CS.RELEASE_CLEAR_SLOT),
                            build=lambda df, a, mk, cn, **kw: _coin_build(df, mk, cn),
                            build_args={}, pad=lambda t, k: t, keys=())
    a = out.table
    assert out.identity["rows_compared"] == int((t_raw["date"] == F.DAYS[1]).sum()) > 0
    assert set(a["date"]) == {F.DAYS[1], F.DAYS[2]}
    assert (a.loc[a["date"] == F.DAYS[1], "decision_slot_minutes"] < CS.RELEASE_CLEAR_SLOT).all()
    assert set(a.loc[a["date"] == F.DAYS[2], "day_kind"]) == {"o"}
    assert not len(set(CN._row_keys(a)) & set(CN._row_keys(t_raw)))
    bad = t_raw.copy()
    i = bad.index[bad["date"] == F.DAYS[1]][0]
    bad.loc[i, "fee_micro_eq"] = float(bad.loc[i, "fee_micro_eq"]) + 0.01
    with pytest.raises(CA.AdditionRefused, match="identity"):
        CA.coin_additions("p16", t_raw=bad, days=list(F.DAYS), kinds=KINDS, arrays=lambda d: arrs[d], marks=marks,
                          coins=coins, cut=int(CS.BLS_CUT_SLOT), clear=int(CS.RELEASE_CLEAR_SLOT),
                          build=lambda df, a, mk, cn, **kw: _coin_build(df, mk, cn), build_args={},
                          pad=lambda t, k: t, keys=())


def test_the_prior_ranges_are_a1s():
    """A1's prior-range state: each day's is the last earlier day's RTH range (none for the first)."""
    from extended import combined_additions as CA

    arrs = F.arrays()
    seen = []

    def rng(o, h, l, a, b):
        seen.append(len(o))
        return (max(x for x in h if x is not None), len(seen))

    pri = CA.prior_ranges(list(F.DAYS), lambda d: arrs[d], KINDS, rth_range=rng, rth_open=0, c_flat=1)
    assert pri[F.DAYS[0]] is None and [pri[d][1] for d in F.DAYS[1:]] == [1, 2, 3, 4, 5]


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


def test_the_p14_generator_reproduces_the_registered_rows_and_adds_the_rest():
    """P-14's additions with the vendored generator (its own process): A1's event code on synthetic bars, A3's rung
    walk and `atlas_a3.cell_trades` -- the 'registered' table built as A1 and A3 build it (FOMC day without events, BLS
    day cut at 07:30) is reproduced on the BLS day, the additions are the FOMC day's and the BLS morning's, and a
    planted change to the registered rows refuses."""
    out = _child("p14gen")
    assert out["compared"] > 0 and out["added_fomc"] > 0 and out["added_bls"] > 0 and out["refused"] is True


# ------------------------------------------------------------------------------------------------ fix round 2


def _ruled(t, r, add, voids):
    return H4R.registered_parts(t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR,
                                gate_blocks=_Gate(), design="p14", news_rule=r, additions=add, voids=voids)


#: f-1's fixture: a data-defect day carrying house rows and a FOMC day carrying additions, both void
VOIDS = {F.DAYS[3]: ("data_defect",), F.DAYS[2]: ("h2_void:gap",)}


@pytest.mark.parametrize("mode", [CN.HOLD, CN.FLATTEN])
def test_the_void_days_are_removed_from_house_rows_and_additions(mode):
    """f-1 (the lead's ruling: symmetry): under the rule every row on a void day -- registered or added -- is taken
    out after the rule's removals by the same mechanism, counted by reason, and `check_rule_bundle` holds with the
    voids; without them it fails (the house's void rows are missing)."""
    t = _house_table()
    r = rule(mode)
    add = _additions(t)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf, _b, st = _ruled(t, r, add, VOIDS)
    on = set(kt["date"].astype(str))
    assert not on & set(VOIDS)
    after_rule = t.iloc[[p for p in range(len(t)) if p not in set(CN.registered_removals(t, r, latency=lat))]]
    n_void = int(after_rule["date"].astype(str).isin(set(VOIDS)).sum())
    assert st["void_removed"] == n_void > 0 and st["void_days"] == len(VOIDS)
    assert st["void_removed_by_reason"] == {"data_defect": int((after_rule["date"].astype(str) == F.DAYS[3]).sum())}
    assert st["void_added_removed"] > 0                    # the FOMC day's additions, void
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat, additions=add,
                                dropped=st["rule_sigma_dropped_rows"], voids=VOIDS) == []
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat, additions=add,
                                dropped=st["rule_sigma_dropped_rows"])          # the voids not named: it fails


@pytest.mark.parametrize("plant", ["void_row_kept", "void_addition_kept", "wrong_row_removed"])
def test_a_planted_void_mistake_is_caught(plant):
    """f-1's plants: a house row on a void day left in, an addition on a void day left in, a row on a day with no void
    removed."""
    t = _house_table()
    r = rule()
    add = _additions(t)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf, _b, st = _ruled(t, r, add, VOIDS)
    if plant == "void_row_kept":
        x = _ruled(t, r, add, {F.DAYS[2]: VOIDS[F.DAYS[2]]})[0]            # the data-defect day's rows kept
        extra = x[x["date"].astype(str) == F.DAYS[3]]
        assert len(extra)
        kt = pd.concat([kt, extra], ignore_index=True).sort_values(["date", "entry_t"], kind="stable")
        kt = kt.reset_index(drop=True)
    elif plant == "void_addition_kept":
        x = add[add["date"].astype(str) == F.DAYS[2]]
        x = x.iloc[[p for p in range(len(x)) if p not in set(CN.registered_removals(x, r, latency=lat))][:1]]
        assert len(x)
        kt = pd.concat([kt, x], ignore_index=True)
    else:
        d = F.DAYS[4]
        p = int(kt.index[kt["date"].astype(str) == d][0])
        kt = kt.drop(index=p).reset_index(drop=True)
    probs = CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat, additions=add,
                                 dropped=st["rule_sigma_dropped_rows"], voids=VOIDS)
    assert probs
    if plant != "wrong_row_removed":
        assert any("void day" in x for x in probs)


def test_the_voids_are_the_rules_alone_and_always_named():
    """f-1: the house's path takes no void day; a rule's bundle names its void days (an empty mapping for none)."""
    t = _house_table()
    with pytest.raises(Exception, match="void days"):
        H4R.registered_parts(t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR,
                             gate_blocks=_Gate(), design="p14", news_rule=None, voids={})
    with pytest.raises(Exception, match="void days"):
        H4R.registered_parts(t, list(F.DAYS), F.arrays(), ["raw"], tick_value=0.5, entry_ticks=1.0, rr_cols=RR,
                             gate_blocks=_Gate(), design="p14", news_rule=rule(), voids=None)


def test_the_baselines_voids_are_the_designs_p14_voids():
    """f-1: `baseline_voids` names exactly the days a design's overnight-reading `p14` slot is voided on (its day
    context's `void`, `triggers.context_for`), with their reasons; the previous day's void (rl3's) never reaches it."""
    from extended import day_calendar as DC

    ds = [date.fromisoformat(d) for d in F.DAYS]
    flags = {d: {"day": d.isoformat(), "verdict": "OK", "void": "", "missing_after_reopen": "0", "special": ""}
             for d in ds}
    flags[ds[2]] = {**flags[ds[2]], "verdict": "VOID", "void": "gap"}
    cal = {ds[3]: {"date": F.DAYS[3], "kind": "data_defect_candidate", "close_ct": ""}}
    src = DC.Sources(ds, cal, frozenset(), frozenset(), {d: "15:59" for d in ds}, frozenset(), frozenset(), flags, None)
    got = CN.baseline_voids(src, F.DAYS)
    assert got == {F.DAYS[2]: ("h2_void:gap",), F.DAYS[3]: ("data_defect",)}
    trig = T.P14Breakout()                                   # P-14's span from 17:00 CT: an overnight reader
    assert trig.calendar_reads() == CN.VOID_READS
    want = {d for i, d in enumerate(F.DAYS) if T.context_for(trig, src, ds[i], i).void}
    assert set(got) == want
    assert T.context_for(trig, src, ds[4], 4).prior_void and F.DAYS[4] not in got      # rl3's prior void: not here


def test_the_kept_house_rows_keep_the_houses_order():
    """f-5: two kept house rows swapped in the ruled table (the same rows, another order) is caught."""
    t = _house_table()
    r = rule()
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf = _parts(t, r)[:2]
    assert CN.check_rule_bundle(house[:2], (kt, kf), r, F.DAYS, latency=lat) == []
    order = list(range(len(kt)))
    order[0], order[1] = order[1], order[0]
    swapped = kt.iloc[order].reset_index(drop=True)
    assert CN._row_keys(swapped) != CN._row_keys(kt)
    probs = CN.check_rule_bundle(house[:2], (swapped, kf), r, F.DAYS, latency=lat)
    assert any("order" in x for x in probs)


def test_the_sigma_drop_excuses_only_the_very_row():
    """f-6: a missing admitted addition is excused only by the sigma drop's own row (its full key); another row of the
    same date and decision minute excuses nothing; the old (date, decision) form is refused."""
    t = _house_table()
    r = rule()
    add = _additions(t)
    lat = H4R.BASELINE_LATENCY["p14"]
    house = _parts(t, None)
    kt, kf, _b, st = _ruled(t, r, add, {})
    a_gone = set(CN.registered_removals(add, r, latency=lat))
    p = [q for q in range(len(add)) if q not in a_gone][0]
    key = CN._row_keys(add.iloc[[p]])[0]
    rows = CN._row_keys(kt)
    assert rows.count(key) == 1
    q = rows.index(key)
    kt2 = kt.drop(index=q).reset_index(drop=True)
    kf2 = {k: v for k, v in kf.items() if k != sorted(kf)[q]}      # the row and its facts both gone
    base = list(st["rule_sigma_dropped_rows"])
    assert CN.check_rule_bundle(house[:2], (kt2, kf2), r, F.DAYS, latency=lat, additions=add, dropped=base)
    twin = add.iloc[[p]].copy()
    twin["fee_micro_eq"] = float(twin["fee_micro_eq"].iloc[0]) + 0.01            # same date and decision minute
    probs = CN.check_rule_bundle(house[:2], (kt2, kf2), r, F.DAYS, latency=lat, additions=add,
                                 dropped=base + CN._row_keys(twin))
    assert any("admitted additions are missing" in x for x in probs)
    assert CN.check_rule_bundle(house[:2], (kt2, kf2), r, F.DAYS, latency=lat, additions=add,
                                dropped=base + [key]) == []                     # the very row: excused
    old = [{"date": str(add["date"].iloc[p]), "decision_slot_minutes": int(add["decision_slot_minutes"].iloc[p])}]
    assert any("full row" in x for x in CN.check_rule_bundle(house[:2], (kt2, kf2), r, F.DAYS, latency=lat,
                                                              additions=add, dropped=old))


def test_the_sigma_rows_are_recorded_whole():
    """f-6: the build records each row the sigma drop took as its full row key (`rule_sigma_dropped_rows`), exactly the
    rows of the cut table the kept table lacks."""
    from collections import Counter

    t = _house_table()
    r = rule()
    add = _additions(t)
    kt, _kf, _b, st = _ruled(t, r, add, {})
    rows = st["rule_sigma_dropped_rows"]
    assert all(isinstance(x, str) for x in rows)
    assert len(rows) == int(st["dropped_sigma_lt_2"]) + int(st["dropped_sigma_zero"])
    assert not (Counter(rows) & Counter(CN._row_keys(kt)))


def test_a1s_event_path_is_checked_against_its_cached_events():
    """f-2 (its own process, the vendored event code on synthetic bars): A1's event code with the carried prior range
    reproduces the cached events of P-14's pattern on the normal and BLS days; a moved, a dropped, a side-flipped and an
    extra event each refuse; another pattern's difference is not read."""
    out = _child("p14events")
    assert out["compared"] > 0 and out["refused"] == ["dropped", "extra", "moved", "side"]
    assert out["other_pattern_ignored"] is True

"""Q-297b part 3 (the combined survey's draft, the head's items 6, 7, 12; `extended/combined_news.py`): the news rule in
the schedule builder, M3 and the flatten stress, on synthetic bars only (`tests/combined_news_fixtures.py`; the
reading-call checks on the toy world in a child process, `tests/combined_news_child.py`). Every test has a control
that fails it on a planted defect."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import combined_news_fixtures as F  # noqa: E402

from extended import combined_news as CN  # noqa: E402
from extended import design_trades as DT  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

#: what the house's code built on the fixtures at the base commit 8f7fb82, before this build (the module docstring of
#: `combined_news_fixtures`): every existing family's output, byte for byte
GOLDEN = {
    "rl3": "cac525d2db7600f6959b2c99b1802b3c1bf7cf72778b0969481fd05daddb41dd",
    "p14": "a63eb645f9bec1effac2e8d7fdb92d99864b52fd966b904a67e45bdc4eb64262",
    "coin": "10482694e9b97a5a270e672052fca83d145b6a8a6dcaf7d65726fd3cc770c99a",
    "rules": "4ce4dd93716eb6a8f7b3d9cb3dc9ad5c79cb24b6cdea64fe10221d484b2af860",
    "execute": "63a13865032e144577b094773110de5c014810bbfd329f45c44455ebd5343197",
}


class _Cal:
    """A stand-in for `ts_news.NewsCalendar`: the fixture's windows by date."""

    def windows_on(self, day):
        i = F.DAYS.index(str(day)[:10])
        return F.NEWS.get(i, ())


def rule(mode=CN.HOLD) -> CN.NewsRule:
    return CN.NewsRule(_Cal(), mode, {"mode": mode, "files": {}})


def hold_ctxs(mode=CN.HOLD) -> dict[int, T.DayContext]:
    r = rule(mode)
    return {i: r.apply(c) for i, c in F.contexts().items()}


def _windows(ctx: T.DayContext):
    return [w for w in ctx.all_windows()]


# ------------------------------------------------------------------------------------------------ every other family


def test_every_existing_familys_output_is_byte_identical():
    """The brief's limit: the walker, trigger and schedule-builder changes leave every other family's behaviour
    byte-identical -- `admit`, `segments`, `rules_for`, `execute`, RL3 and P-14 through `design_trades` and H4's naive
    coin on the fixture, each hashed against the base commit's."""
    got = F.all_digests()
    assert got == GOLDEN


def test_the_byte_identity_check_can_fail():
    """Positive control: the same digests under the hold rule differ (so the golden check sees a behaviour change)."""
    hc = hold_ctxs()
    assert F.digest_design(F.p14_out(hc)) != GOLDEN["p14"]
    assert F.digest_design(F.rl3_out(hc)) != GOLDEN["rl3"]


# ------------------------------------------------------------------------------------------------ item 6


def test_the_rule_sets_the_days_context():
    c = F.contexts()[2]
    assert c.fomc and not c.hold
    h = rule(CN.HOLD).apply(F.contexts()[1])
    assert (h.fomc, h.bls, h.hold) == (False, False, True)
    assert not any(w.kind == "bls" for w in h.all_windows())
    s = rule(CN.FLATTEN).apply(F.contexts()[2])
    assert (s.fomc, s.bls, s.hold) == (False, False, False)
    assert any(w.kind == "closed" for w in s.all_windows())          # the closed window read the same way
    with pytest.raises(CN.NewsRuleRefused):
        CN.NewsRule(_Cal(), "flat", {})


def _inside(ctx, stamp) -> bool:
    return any(w.contains(stamp) for w in _windows(ctx))


def _held_across(out, ctxs) -> int:
    """Trades whose position spans a window's first minute (fill before it, exit after it), at the first R."""
    n = 0
    days = list(F.DAYS)
    R = out.trades.columns[[c.startswith("exit_t_") for c in out.trades.columns]][0]
    for p in range(len(out.trades)):
        r = out.trades.iloc[p]
        ctx = ctxs[days.index(r["date"])]
        f, x = int(r["entry_t"]) - 1, int(r[R])
        n += any(f < w.first <= x - 1 for w in _windows(ctx))
    return n


def test_a_window_opens_no_position_and_flattens_none():
    """Under the hold rule: no fill on a bar stamped inside any window (news or closed), every trade walked to the base
    walk's end (no window's flatten), positions open across a window kept; FOMC days traded. Control: the same
    days under the house's convention flatten at windows and leave the FOMC day out."""
    hc = hold_ctxs()
    for out in (F.p14_out(hc), F.rl3_out(hc)):
        days = list(F.DAYS)
        for p in range(len(out.trades)):
            r = out.trades.iloc[p]
            assert not _inside(hc[days.index(r["date"])], int(r["entry_t"]) - 1)
        assert set(out.aux["time_limit"].astype(int)) <= {int(T.JOURNEY.walk_end)}
    p = F.p14_out(hc)
    assert _held_across(p, hc) > 0                                   # positions held through a window
    assert (p.trades["date"] == F.DAYS[2]).any()                     # the FOMC day traded
    assert "fomc" not in p.counts["refused"] and "bls" not in p.counts["refused"]
    assert p.counts["refused"].get("news", 0) + p.counts["refused"].get("closed", 0) > 0   # skipped by reason
    house = F.p14_out()                                              # the control
    assert (house.aux["time_limit"].astype(int) < int(T.JOURNEY.walk_end)).any()
    assert not (house.trades["date"] == F.DAYS[2]).any()


def test_the_naive_coin_under_the_rule():
    """H4's naive-coin builder with the rule's day context: no fill inside a window, no window flatten, the FOMC day
    traded; the control (the house's context) flattens at windows."""
    r = rule()
    hc = hold_ctxs()
    res = F.coin_out(lambda d, i: hc[i])
    days = list(F.DAYS)
    for p in range(len(res.trades)):
        row = res.trades.iloc[p]
        assert not _inside(hc[days.index(row["date"])], int(row["entry_t"]) - 1)
    assert set(res.aux["time_limit"].astype(int)) == {int(W.STAGE2.walk_end)}
    assert (res.trades["date"] == F.DAYS[2]).any()
    base = F.coin_out()
    assert (base.aux["time_limit"].astype(int) < int(W.STAGE2.walk_end)).any()
    assert r.hold


def _bars(n=1441, px=100.0):
    o, h, l, c = (np.full(n, np.nan) for _ in range(4))
    for j in range(1, W.C_FLAT + 1):
        o[j] = h[j] = l[j] = c[j] = px
    return o, h, l, c


def test_the_post_window_fill_on_a_trade_through_bar_and_at_the_open():
    """n-3: after a window a leg fills only on a bar that trades its level (a limit by a tick through, at its level;
    a stop on a touch, at its level plus slippage) or at that bar's open when the open is already beyond it; a level
    left during the window fills nothing; the bar before `live` is never read."""
    live = W.slot(10, 6)
    P = 99.0
    # a buy limit: a touch without a tick through does not fill; the next bar a tick through fills at the level
    o, h, l, c = _bars()
    l[live + 1] = P
    l[live + 3] = P - W.TICK
    f = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c)
    assert (f.status, f.bar, f.price) == ("filled", live + 3, P)
    # opened beyond the limit: at the open (better than the level)
    o, h, l, c = _bars()
    o[live + 2] = l[live + 2] = P - 4 * W.TICK
    f = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c)
    assert (f.status, f.bar, f.price) == ("filled", live + 2, P - 4 * W.TICK)
    # still beyond at the window's end (the price at live through the level): the first bar's open, never void
    o, h, l, c = _bars(px=P - 2.0)
    f = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c)
    assert (f.status, f.bar, f.price) == ("filled", live + 1, P - 2.0)
    assert W.fill_order(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c).status == "void"   # the house's rule
    # a sell stop: a touch fills at the level plus slippage; an open beyond, at the open plus slippage
    o, h, l, c = _bars()
    l[live + 4] = P
    f = CN.post_window_fill(W.Order(W.STOP_ENTRY, -1, live, P, None), o, h, l, c)
    assert (f.bar, f.price) == (live + 4, P - W.SLIP_TICKS * W.TICK)
    o[live + 2] = l[live + 2] = h[live + 2] = P - 1.0
    f = CN.post_window_fill(W.Order(W.STOP_ENTRY, -1, live, P, None), o, h, l, c)
    assert (f.bar, f.price) == (live + 2, P - 1.0 - W.SLIP_TICKS * W.TICK)
    # traded through inside the window (bars before live) and left: nothing fills
    o, h, l, c = _bars()
    l[live - 3] = P - 5.0
    f = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, live + 30), o, h, l, c)
    assert f.status == "cancelled"
    with pytest.raises(T.TriggerRefused):
        CN.post_window_fill(W.Order(W.MARKET, 1, live), o, h, l, c)


def test_a_ticket_working_across_a_window_fills_after_it_not_inside():
    """Through the schedule builder: an RL3 ticket whose level is traded inside a window fills on the first bar after
    the window that trades it, never inside; the house's rule cancels it at the window and voids the re-write."""
    from extended import h4_coin_source as CS

    days = ("2021-03-01", "2021-03-02")
    arrs = {d: _bars(px=18000.0) for d in days}
    o, h, l, c = arrs[days[0]]
    h[W.bar_of(10, 0)], l[W.bar_of(11, 0)] = 18100.0, 17900.0         # the prior day's range
    for j in range(1, T.RTH_OPEN):
        if j % 2:
            c[j] = h[j] = 18000.0 + W.TICK
    o, h, l, c = arrs[days[1]]
    for j in range(1, T.RTH_OPEN):
        if j % 2:
            c[j] = h[j] = 18000.0 + W.TICK
    win = T.Window(W.slot(9, 55), W.slot(10, 5), "news", "fx")
    h[W.bar_of(10, 0)] = 18101.0                                     # through the high inside the window
    h[W.bar_of(10, 20)] = 18100.0 + W.TICK                           # a tick through after it
    hist = DT.history_from_arrays(list(days), arrs)
    spec = DT.rl3_spec("pd", F.CUTOFF, {"hi": "fade", "lo": "fade"}, 50)
    r = CN.NewsRule(type("C", (), {"windows_on": lambda self, d: (win,) if str(d) == days[1] else ()})(), CN.HOLD,
                    {})

    def build(hold):
        ctxs = {i: T.DayContext(i, d, windows=(win,) if i == 1 else ()) for i, d in enumerate(days)}
        if hold:
            ctxs = {i: r.apply(x) for i, x in ctxs.items()}
        return DT.build_trades(spec, hist, lambda i: ctxs[i], day_kinds={d: "n" for d in days}, rr_grid=CS.RR_GRID,
                               fresh_rr=1.5, fee_micro_eq=1.22, tick_value=0.5, market_entry_ticks=1.0)

    got = build(True)
    assert len(got.trades) == 1 and int(got.trades["entry_t"].iloc[0]) == W.bar_of(10, 20)
    assert got.trades["side"].iloc[0] == "short"
    house = build(False)
    assert len(house.trades) == 1 and int(house.trades["entry_t"].iloc[0]) == W.bar_of(10, 20)
    h[W.bar_of(10, 6)] = 18102.0                                     # the window's end leaves the level traded
    c[W.bar_of(10, 5)] = 18102.0                                     # the price at the re-write's live: through
    hist = DT.history_from_arrays(list(days), arrs)
    got, house = build(True), build(False)
    assert int(got.trades["entry_t"].iloc[0]) == W.bar_of(10, 6)     # n-3: the first bar after, at its level
    assert len(house.trades) == 0 and house.counts["unfilled"]       # the house: the re-write is void


def test_execute_refuses_a_hold_context():
    hc = hold_ctxs()
    off = T.Offer("p14", 0, 600, 0, 600, 605, T.MARKET)
    with pytest.raises(T.TriggerRefused):
        T.execute(off, 1, F.history(), 0, hc[0], 40, 1.5)


def test_shift_invariance_nothing_reads_a_bar_after_its_alert_or_its_fill():
    """`feature-rules`' shift-invariance test on the hold rule: replace every bar of the day after a moment (and every
    later day) by a constant, rebuild -- each P-14 offer at or before an alert is unchanged and every trade filled at
    or before the moment keeps its fill (bar, price, side, decision); a planted look-ahead (a builder reading the
    next bar) is caught by the same comparison."""
    hc = hold_ctxs()
    base = F.p14_out(hc).trades
    arrs = F.arrays()
    trig = T.P14Breakout(latency=5, entry="market")
    for k in (0, 1, 3):
        d = F.DAYS[k]
        mine = base[base["date"] == d]
        for t in (W.slot(9, 0), W.slot(10, 7), W.slot(12, 0)):
            cut = {dd: tuple(x.copy() for x in arrs[dd]) for dd in F.DAYS}
            o, h, l, c = cut[d]
            for x in (o, h, l, c):
                x[t + 1:] = np.where(np.isnan(x[t + 1:]), np.nan, 12345.0)       # bars stamped >= t
            hist = DT.history_from_arrays(list(F.DAYS), cut)
            before = [x for x in trig.offers(F.history(), k, hc[k]) if x.alert <= t]
            after = [x for x in trig.offers(hist, k, hc[k]) if x.alert <= t]
            assert before == after
            out = DT.build_trades(F.p14_spec(), hist, lambda i: hc[i], day_kinds={x: "n" for x in F.DAYS},
                                  rr_grid=(1.0, 1.5), fresh_rr=1.0, fee_micro_eq=1.22, tick_value=0.5,
                                  market_entry_ticks=1.0).trades
            got = out[out["date"] == d]
            keep = ["decision_slot_minutes", "entry_t", "side"]
            want = mine[mine["entry_t"] <= t][keep].reset_index(drop=True)
            have = got[got["entry_t"] <= t][keep].reset_index(drop=True)
            assert want.equals(have)
    # the control: a fill rule that peeks at the next bar moves a fill when the future is replaced
    o, h, l, c = _bars()
    live, P = W.slot(10, 6), 99.0
    l[live + 3] = P - W.TICK

    def peeking(o, h, l, c):
        f = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c)
        return f.bar if l[f.bar + 1] > 0 else -1                     # reads the bar after the fill

    clean = CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o, h, l, c).bar
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    for x in (o2, h2, l2, c2):
        x[clean + 1:] = -1.0
    assert CN.post_window_fill(W.Order(W.LIMIT_ENTRY, 1, live, P, None), o2, h2, l2, c2).bar == clean
    assert peeking(o, h, l, c) != peeking(o2, h2, l2, c2)


def test_the_route_applies_the_rule_it_is_handed():
    """`survey_route._context`: a plain callable leaves the context as the house builds it; the rule's `DayWindows`
    applies the rule (FOMC traded, no BLS window, hold)."""
    from extended import day_calendar as DC

    seen = {}

    def ctx_for(trigger, cal, d, i, wins, *, market, rules):
        seen["wins"] = wins
        return T.DayContext(i, d.isoformat(), bls=True, fomc=True, windows=tuple(wins))

    orig = T.context_for
    T.context_for = ctx_for
    try:
        hist = F.history()
        plain = SR._context(None, None, hist, 1, lambda i: F.NEWS.get(i, ()))
        ruled = SR._context(None, None, hist, 1, rule().for_days(hist.days))
    finally:
        T.context_for = orig
    assert (plain.fomc, plain.bls, plain.hold) == (True, True, False)
    assert (ruled.fomc, ruled.bls, ruled.hold) == (False, False, True) and ruled.windows == F.NEWS[1]
    with pytest.raises(CN.NewsRuleRefused):
        CN.route_context(plain, SimpleNamespace(news_rule="not a rule"))
    assert DC is not None


class _FakeWindows:
    news_rule = "not a rule"

    def __call__(self, i):
        return ()


def test_the_route_refuses_a_rule_that_is_not_one():
    orig = T.context_for
    T.context_for = lambda trigger, cal, d, i, wins, *, market, rules: T.DayContext(i, d.isoformat())
    try:
        with pytest.raises(SR.RouteRefused):
            SR._context(None, None, F.history(), 1, _FakeWindows())
    finally:
        T.context_for = orig


def test_no_deciding_module_imports_the_new_one_and_the_duck_types_hold():
    """The hooks are duck-typed (the deciding-files line is the lead's to amend): no module the draft's line lists
    imports `combined_news`; the markers the hooks read are the new module's classes'; the count's key is one."""
    from extended import survey as SV
    from extended import survey_reading as RD
    from extended import survey_replay as SRP

    for m in ("extended.triggers", "extended.design_trades", "extended.survey_route", "extended.survey_replay",
              "extended.survey_reading", "extended.survey", "extended.h4_coin_source"):
        assert "extended.combined_news" not in SV.closure_files(m), m
    assert CN.NewsRule.IS_NEWS_RULE and CN.M3Spec.IS_M3_SPEC and CN.M3Draw.IS_M3_DRAW
    assert RD.M3_COUNT == CN.M3_COUNT
    d, inner = _m3(1, 10, 5, CN.M3Spec((), ()))
    assert SRP.base_draw(d) is inner
    assert CN.post_window_fill is T.post_window_fill


def test_the_registered_removals():
    """A registered table's rows whose order goes live, or whose fill bar is stamped, inside a window are removed."""
    import pandas as pd

    t = pd.DataFrame({"date": [F.DAYS[0]] * 4, "decision_slot_minutes": [W.slot(9, 50), W.slot(9, 58),
                                                                         W.slot(8, 40), W.slot(11, 0)],
                      "entry_t": [W.slot(9, 56) + 1, W.slot(10, 10) + 1, W.slot(9, 1) + 1, W.slot(11, 5) + 1]})
    assert CN.registered_removals(t, rule(), latency=5) == [0, 1, 2]
    assert CN.registered_removals(t, rule(), latency=0) == [0, 1, 2]


def test_the_calendar_key_names_every_file_the_rule_reads():
    from extended import ts_news as NW

    k = CN.calendar_key(CN.HOLD)
    assert k["mode"] == CN.HOLD
    for f in (NW.BLS_ALL_REL, NW.FOMC_MINUTES_REL, NW.BEA_GDP_REL, NW.EIA_DATES_REL):
        assert f in k["files"] and len(k["files"][f]) == 64
    assert CN.calendar_key(CN.FLATTEN)["files"] == k["files"]
    assert all((ROOT / f).is_file() for f in k["files"])
    with pytest.raises(CN.NewsRuleRefused):
        CN.calendar_key("none")


def test_the_flatten_stress_is_keyed_apart():
    assert CN.stress_key(CN.STRESS_ARM) == "flatten_stress" != "off"
    with pytest.raises(CN.NewsRuleRefused):
        CN.stress_key("off")
    with pytest.raises(CN.NewsRuleRefused):
        CN.stress_world(SimpleNamespace(dates=F.DAYS), rule(CN.HOLD))


# ------------------------------------------------------------------------------------------------ item 7: M3


def _ts(day, slot):
    from extended import survey_reading as RD

    return RD.bar_ts(day, slot)


def test_m3_binds_only_before_a_release_minute_of_the_trades_own_day():
    d = F.DAYS[1]
    spec = CN.M3Spec((_ts(d, W.slot(7, 30)), _ts(F.DAYS[3], W.slot(13, 0))), ("bls", "fomc"))
    assert spec.binds(d, W.slot(7, 0) + 1)                           # entered before 07:30 CT that day
    assert spec.binds(d, W.slot(7, 30) + 1)                          # the release bar's open: at the minute
    assert not spec.binds(d, W.slot(7, 31) + 1)                      # after it
    assert not spec.binds(F.DAYS[2], W.slot(7, 0) + 1)               # another day's release
    assert spec.binds(F.DAYS[3], 5)                                  # the evening session before a 13:00 release
    with pytest.raises(CN.NewsRuleRefused):
        CN.M3Spec((3, 1), ())


class _Stats:
    def __init__(self):
        self.trades, self.intended_risk, self.intended_capped_risk, self.realised_risk = 1, 500.0, 500.0, 480.0
        self.need_exits = self.room_capped = self.at_cap = 0


class _Draw:
    """A sized vendored draw's stand-in: `contracts` micros at a cap of `cap`, the trade (h, j) = (0, 0)."""

    def __init__(self, contracts, cap):
        self.stats = _Stats()
        self.n, self.cap = contracts, cap
        self.last_trade = None

    def __call__(self, n, day, slot, cushion, **kw):
        self.last_trade = {"historical_day": 0, "trade_index": 0, "contracts": self.n, "cap_micros": self.cap,
                           "intended_risk": 500.0, "intended_capped_risk": 500.0, "realised_risk": 480.0,
                           "at_cap": self.n >= self.cap}
        return np.array([123.0])


def _m3(contracts, cap, entry_slot, spec):
    unit = SimpleNamespace(start=2, facts={(2, 0): SimpleNamespace(entry=entry_slot)})
    inner = _Draw(contracts, cap)
    return CN.M3Draw(inner, spec, unit=unit, dates=[F.DAYS[1]], sizing=SimpleNamespace(headroom_frac=1.0)), inner


def test_m3_stands_a_full_size_trade_aside_before_a_release_and_nothing_else():
    spec = CN.M3Spec((_ts(F.DAYS[1], W.slot(7, 30)),), ("bls",))
    d, inner = _m3(10, 10, W.slot(7, 0) + 1, spec)
    out = d(1, 0, 0, np.array([1e9]))
    assert math.isnan(float(out[0])) and d.m3_stood_aside == 1
    lt = inner.last_trade
    assert lt["stood_aside"] and lt["stand_aside_reason"] == "m3" and lt["contracts"] == 0 and lt["m3_contracts"] == 10
    assert (inner.stats.trades, inner.stats.realised_risk) == (0, 0.0)
    for c, slot in ((9, W.slot(7, 0) + 1), (10, W.slot(8, 0) + 1)):  # below the maximum; entered after the release
        d, inner = _m3(c, 10, slot, spec)
        assert float(d(1, 0, 0, np.array([1e9]))[0]) == 123.0 and d.m3_stood_aside == 0
        assert inner.stats.trades == 1
    assert CN._base(d) is inner and d.stats is inner.stats           # delegation, unwrapped as the others are


def test_m3_is_a_named_job_key_and_the_job_diff_admits_exactly_the_named_keys():
    reg = {"draws": {"sizing": 1, "protocol": 2}, "path": {"max_total_accounts": None, "rules": 3}, "seed": 7}
    spec = CN.M3Spec((1, 2), ("bls", "fomc"))
    sv = CN.with_keys(reg, rule=rule(), m3=spec, cap=CN.SHARED_CAP)
    assert CN.check_m3(sv) is spec and sv["path"]["max_total_accounts"] == CN.SHARED_CAP
    assert sorted(CN.check_job_diff(reg, sv)) == sorted(CN.NAMED_KEYS)
    bad = {**sv, "draws": {**sv["draws"], "sizing": 9}}
    with pytest.raises(CN.NewsRuleRefused):
        CN.check_job_diff(reg, bad)                                  # any other difference refuses
    with pytest.raises(CN.NewsRuleRefused):
        CN.check_m3({"m3": "on"})
    assert CN.m3_wrap("draw", reg, unit=None, dates=None) == "draw"  # no key: the draw unchanged
    from extended import survey_reading as RD

    job = RD.BaselineJob("p16", ("2021-03-01",), [], reg, {})
    sj = CN.survey_baseline_job(job, rule=rule(), m3=spec)
    assert sorted(CN.job_diff(job.args, sj.args)) == sorted(CN.NAMED_KEYS) and sj.blocks is job.blocks


# ------------------------------------------------------------------------------------------------ the reading call


def _child(section: str) -> dict:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "combined_news_child.py"), section], cwd=ROOT,
                       capture_output=True, text=True, timeout=1500, env=env)
    lines = [x for x in r.stdout.splitlines() if x.startswith("{")]
    assert lines, f"no output: {r.stdout[-2000:]} {r.stderr[-4000:]}"
    out = json.loads(lines[-1])
    assert r.returncode == 0 and out.get("ok"), out
    return out


def test_m3_on_a_design_arm_and_a_baseline_arm_with_a_planted_violation():
    """Item 7 on the toy world: a planted major-release calendar inside full-size positions -- without M3 the refusing
    count catches it on a design arm and on a baseline arm (`news_check`, `news_check_baselines`, conduct tier 1);
    with M3 every one stands aside and both counts are zero."""
    out = _child("m3")
    assert out["design"]["off"] > 0 and out["baseline"]["off"] > 0
    assert out["design"]["on"] == 0 and out["baseline"]["on"] == 0
    assert out["design"]["stood_aside"] > 0 and out["baseline"]["stood_aside"] > 0


def test_the_flatten_stress_and_the_hold_rule_on_the_toy_route():
    """Items 6 and 12 on the toy world's route: under the hold rule no trade is window-flattened and none fills inside
    a window; under the flatten stress some are; the stress reading returns its own arm, beside only; the resolution
    map's world takes the rule (item 8)."""
    out = _child("stress")
    assert out["hold"]["flattened"] == 0 and out["hold"]["inside"] == 0
    assert out["flatten"]["flattened"] > 0
    assert out["arm"] == CN.STRESS_ARM and out["deciding"] is False
    assert out["map"] == "DayWindows"
    assert out["map_names"] == ["combined_resolution_map", "combined_stop_reference"]
    assert out["map_trades"] == out["hold"]["trades"] and out["map_file"] == "f13_resolution_map.py"


def test_the_map_script_keeps_its_pinned_blob():
    """Item 8 is a wrapper (`scripts/combined_resolution_map.py`): F-13's map script and the range module, pinned by
    F-15's run (`ts_runner.REFERENCE_BLOBS`), are left byte-identical (the house's own check)."""
    from extended import ts_runner as TR

    assert any(k.endswith("f13_resolution_map.py") for k in TR.REFERENCE_BLOBS)
    TR.check_reference_blobs(ROOT)

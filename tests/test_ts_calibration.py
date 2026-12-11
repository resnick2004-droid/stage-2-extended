"""Q-294, Q-296: the calibration of the trigger screen's deciding statistic and the positive control (`extended/
ts_calibration.py`, F-15 section 17), at a small R only -- the R = 2,000 record is the lead's clean run.

What is held:
* the worlds' shapes: W1's 500 sessions, its two-state regime (the stressed sigma twice the calm), its one coin a
  session; W2's 104 weeks of five sessions, one trade a session, one coin a week; W3's 10 weeks; **W4's 500 sessions,
  the calm sigma, its drift +0.2 ticks a minute in 2020 and -0.2 in 2021, its side long at 0.7 in 2020 and 0.3 in
  2021, one draw a session** (planted: an unflipped drift or lean is caught); every world's bars on the tick grid; the
  bracket of 20 ticks at w = 1 only; the keys `[block, stream, i]` of section 14 (a world drawn twice at one key is the
  same, at another i it differs; the stream enters the key; stream 8 is W4's, a ninth refused);
* section 14's three null-mean cells (a fourth refused by the calibration before any draw);
* the one-way random-effects share against its hand formula on a balanced table;
* the pass line's band edges by hand, its excluded replicates set aside and counted; the verdict passes the declared
  statistic in W1 and W2 (rates and mean) and W4 (mean) and refuses when a mutation passes (each of the six planted in
  turn), when the declared statistic fails in W1, W2 or W4, or when a line is unreadable;
* each mutation moves the statistic the way section 17 argues, on one world (no rate read): the unclustered SE below
  the clustered one in W1; the shifted week key moves a Monday into the previous ISO week; the normal z below
  Student's t on W3's clusters; r0 charged twice lifts e_bal by -r0; (v) reads the pooled e_bar and (vi) e_bal
  balanced over the half, each its own value on a W4 world;
* the pilot refuses outside its tolerance after its 20 steps (nothing retuned);
* a whole calibration at a small R runs end to end, every world and mutation in its table (no verdict read at that R);
* **the positive control's power half**: a drift in the trigger's direction gives LB > 0 on e_bal.

Seeds: stream 1 only (section 14's tests' stream), never a production stream. Each test case has its own disjoint
index range on stream 1 (the red team's m-5):
* 1000 to 1007: the worlds of the shape and mutation tests (W1 1000, W2 1001, W3 1006, W4 1007), the positive control
  (1002, its planted and null halves paired on one draw), the key test (1004, 1005);
* 100 000 x (k + 1) + i: the small calibrations, every role k of `CAL.ROLES` on its own base (`TEST_ROLES`; the last
  base 700 000, and i stays below 100 000);
* 900 000 + j: the pool's pilot units compared at one and two processes.
The other modules' stream-1 cases lie outside these: tests/test_ts_sources.py 0 and 10 000 to about 46 000,
tests/test_ts_runner.py 2000 and 2001, scripts/ts_screen.py's measurement 3000 and 3100 up.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from extended import ts_book as TB
from extended import ts_calibration as CAL
from extended import ts_screen as TSS
from extended import ts_stats as ST
from extended import walker as W

pytestmark = pytest.mark.records  # reads DECISIONS.md: every draw keys on the block, read after its pin check (m-6)

FEE = 1.2                                   # a stand-in fee for the tests (the clean run reads Stage 2's: stage2_fee)
I_W1, I_W2, I_POS, I_W3, I_W4 = 1000, 1001, 1002, 1006, 1007
I_POOL = 900_000
# Every calibration role on stream 1 (the tests'), at disjoint bases above the indices above and the runner tests'.
TEST_ROLES = {r: (TSS.STREAM_TESTS, 100_000 * (k + 1)) for k, r in enumerate(CAL.ROLES)}


@pytest.fixture(scope="module")
def w1():
    return CAL.make_world("W1", TSS.rng(TSS.STREAM_TESTS, I_W1), drift_sd=1.0)


@pytest.fixture(scope="module")
def w2():
    return CAL.make_world("W2", TSS.rng(TSS.STREAM_TESTS, I_W2), s_w=0.8)


@pytest.fixture(scope="module")
def w4():
    return CAL.make_world("W4", TSS.rng(TSS.STREAM_TESTS, I_W4))


def test_world_shapes(w1, w2):
    assert len(w1.dates) == CAL.W1_SESSIONS and len(w2.dates) == 5 * CAL.W2_WEEKS
    w3 = CAL.make_world("W3", TSS.rng(TSS.STREAM_TESTS, I_W3), s_w=0.8)
    assert len(w3.dates) == 5 * CAL.W3_WEEKS
    assert set(np.unique(w1.sides)) == {-1, 1} and set(np.unique(w2.sides)) == {-1, 1}
    assert (w2.sides.reshape(-1, 5) == w2.sides.reshape(-1, 5)[:, :1]).all()      # one coin a week
    for wd in (w1, w2):
        x = wd.hist.c[np.isfinite(wd.hist.c)]
        assert np.allclose(np.round(x / W.TICK) * W.TICK, x)
    rng_sd = np.nanstd(np.diff(w1.hist.c, axis=1), axis=1)
    calm, stress = np.min(rng_sd), np.max(rng_sd)
    assert 1.6 < stress / calm < 2.5                                     # the stressed state twice the calm
    assert all(pd.Timestamp(d).weekday() < 5 for d in w2.dates)
    assert TB.week_key(w2.dates[0]) == TB.week_key(w2.dates[4]) != TB.week_key(w2.dates[5])


def test_keys_by_stream():
    a = CAL.make_world("W3", TSS.rng(TSS.STREAM_TESTS, 1004), s_w=0.5)      # stream 1 only: no production draw
    b = CAL.make_world("W3", TSS.rng(TSS.STREAM_TESTS, 1004), s_w=0.5)
    c = CAL.make_world("W3", TSS.rng(TSS.STREAM_TESTS, 1005), s_w=0.5)
    assert np.array_equal(a.hist.c, b.hist.c, equal_nan=True)
    assert not np.array_equal(a.hist.c, c.hist.c, equal_nan=True)
    assert TSS.key(TSS.STREAM_W1, 0) != TSS.key(TSS.STREAM_W3, 0) != TSS.key(TSS.STREAM_TESTS, 0)   # keys, not draws
    assert TSS.STREAMS == tuple(range(1, 9)) and TSS.STREAM_W4 == 8 and CAL.ROLES["W4"] == (TSS.STREAM_W4, 0)
    TSS.key(TSS.STREAM_W4, 0)
    with pytest.raises(TSS.ScreenRefused):
        TSS.key(9, 0)


def _w4_flips(w) -> tuple[bool, bool]:
    """(the drift flips sign at the year boundary, the lean flips): the mean session move (08:30 to 15:20) above +40
    ticks in 2020 and below -40 in 2021; the long share within (0.62, 0.78) in 2020 and (0.22, 0.38) in 2021."""
    y = np.array([d[:4] for d in w.dates])
    mv = (w.hist.c[:, CAL.LAST_IDX] - w.hist.o[:, CAL.FIRST_IDX]) / W.TICK
    long20, long21 = (w.sides[y == "2020"] > 0).mean(), (w.sides[y == "2021"] > 0).mean()
    return (bool(mv[y == "2020"].mean() > 40 and mv[y == "2021"].mean() < -40),
            bool(0.62 < long20 < 0.78 and 0.22 < long21 < 0.38))


def test_w4_drift_and_lean_flip_at_the_year_boundary(w4):
    """Section 17's W4: the drift +0.2 ticks a minute in 2020 and -0.2 in 2021, the calm sigma; the side long with
    probability 0.7 in 2020 and 0.3 in 2021, one draw a session; its sessions W1's."""
    assert len(w4.dates) == CAL.W4_SESSIONS == CAL.W1_SESSIONS and w4.dates[0] == "2020-01-06"
    assert {d[:4] for d in w4.dates} == {"2020", "2021"}
    assert CAL.W4_DRIFT == pytest.approx(0.2) == pytest.approx(CAL.SIGMA_CALM / 20) and CAL.W4_LONG == 0.7
    y = np.array([d[:4] for d in w4.dates])
    long20, long21 = (w4.sides[y == "2020"] > 0).mean(), (w4.sides[y == "2021"] > 0).mean()
    assert 0.62 < long20 < 0.78 and 0.22 < long21 < 0.38                # about 0.7 and 0.3 (about 260 and 240 draws)
    # the drift's sign by year, read from the bars: the mean session move (08:30 to 15:20, 410 minutes) about
    # +-82 ticks against a session sd of about 81, so the years' means lie about 10 sd either side of zero
    mv = (w4.hist.c[:, CAL.LAST_IDX] - w4.hist.o[:, CAL.FIRST_IDX]) / W.TICK
    assert mv[y == "2020"].mean() > 40 and mv[y == "2021"].mean() < -40
    sd = np.nanstd(np.diff(w4.hist.c, axis=1), axis=1)
    assert sd.max() / sd.min() < 1.5                                     # no stressed state
    assert _w4_flips(w4) == (True, True)


def test_the_w4_checks_refuse_an_unflipped_world(monkeypatch):
    """The red team's m-5: an unflipped W4 (2021's sign that of 2020: the same drift and lean all through), built on the
    same draw, is refused by the checks the flipped one passes."""
    monkeypatch.setattr(CAL, "W4_SIGN", {"2020": 1, "2021": 1})
    flat = CAL.make_world("W4", TSS.rng(TSS.STREAM_TESTS, I_W4))
    assert _w4_flips(flat) == (False, False)


def test_null_mean_cells_are_section_14s_three():
    assert TSS.NULL_MEAN_CELLS == (("W1", 1.0), ("W2", 1.0), ("W3", 1.0)) == TSS.declared_null_cells()
    with pytest.raises(CAL.CalibrationRefused):
        CAL.null_mean(3, fee=FEE, R0=1, spreads={"W1": 1.0, "W2": 0.8}, roles=TEST_ROLES)
    with pytest.MonkeyPatch.context() as mp:                            # a fourth cell (F-14's W1 at w = 2) refused
        mp.setattr(TSS, "NULL_MEAN_CELLS", TSS.NULL_MEAN_CELLS + (("W1", 2.0),))
        with pytest.raises(TSS.ScreenRefused):
            CAL.calibrate(R=2, R0=1, RP=1, fee=FEE, pilots=_PILOTS, roles=TEST_ROLES)


def test_trades_go_through_the_screens_book(w1, w4):
    t = CAL.trades_of(w1, 1.0, FEE)
    per = t.groupby("date").size()
    assert per.max() <= TSS.ACCOUNTS and per.mean() > 4.0                 # the five-a-session book
    assert np.allclose(t["r0"], TB.r0(CAL.CAL_STOP, W.MARKET, CAL.costs_of(FEE)))
    assert np.allclose(t["excess"], t["net_r"] - t["r0"])
    assert (t["year"] == t["date"].str[:4]).all() and set(t["side"]) == {-1, 1}
    sides = dict(zip(w1.dates, w1.sides))
    assert (t["side"] == t["date"].map(sides)).all()                     # the session's coin, every trade
    t4 = CAL.trades_of(w4, 1.0, FEE)
    assert t4.groupby("date").size().max() <= TSS.ACCOUNTS and t4.groupby("date").size().mean() > 4.0
    assert CAL.BRACKETS == {"W1": (1.0,), "W2": (1.0,), "W3": (1.0,), "W4": (1.0,)}


def test_one_way_share_by_hand():
    x = np.array([1.0, 2.0, 3.0, 5.0, 6.0, 7.0, 0.0, 1.0, 2.0])
    g = [0, 0, 0, 1, 1, 1, 2, 2, 2]
    means = np.array([2.0, 6.0, 1.0])
    msb = 3 * ((means - x.mean()) ** 2).sum() / 2
    msw = ((x - np.repeat(means, 3)) ** 2).sum() / 6
    assert CAL.one_way_share(x, g) == pytest.approx((msb - msw) / (msb + 2 * msw))


def test_pass_line_band_and_verdict():
    assert CAL.band_hi(0.05, 2000) == pytest.approx(0.05 + 2.576 * math.sqrt(0.05 * 0.95 / 2000))
    reads = [{"excluded": False, "rej_0.05": k < 6, "rej_0.01": False, "low_0.05": False, "low_0.01": False,
              "rej_0.00625": False, "mean_stat": -0.06 + 0.001 * k, "e_bar": 0.0, "g_first": 0.0, "g_later": 0.0}
             for k in range(100)]
    pl = CAL.pass_line(reads)
    assert pl["rates"][0.05] == 0.06 and pl["rate_ok"] and pl["mean_ok"] and pl["R"] == 100 and pl["excluded"] == 0
    lifted = [dict(r, mean_stat=r["mean_stat"] + 0.07) for r in reads]   # a mean above zero by many sd: refused
    assert not CAL.pass_line(lifted)["mean_ok"]
    # an excluded replicate (no e_bal) is set aside and counted; the band is read at the replicates kept
    ex = CAL.pass_line(reads + [{"excluded": True}] * 3)
    assert ex["R"] == 100 and ex["excluded"] == 3 and ex["rates"] == pl["rates"]
    assert not CAL.pass_line([{"excluded": True}] * 5)["passes"]           # nothing kept: never a pass
    good = {"R": 2000, "rates": {0.05: 0.05, 0.01: 0.01}, "rate_ok": True, "mean_ok": True, "passes": True}
    bad = {"R": 2000, "rates": {0.05: 0.2, 0.01: 0.1}, "rate_ok": False, "mean_ok": False, "passes": False}
    lines = {(wd, "declared", 1.0): good for wd in CAL.WORLDS}
    for m, (wd, ws) in CAL.MUTATIONS.items():
        for w in ws:
            lines[(wd, m, w)] = bad
    assert CAL.verdict(lines)
    assert set(CAL.MUTATIONS) == {"unclustered", "week_shift", "normal_z", "r0_twice", "pooled", "half_balanced"}
    assert {m: wd for m, (wd, _) in CAL.MUTATIONS.items()} == {
        "unclustered": "W1", "week_shift": "W2", "normal_z": "W3", "r0_twice": "W1", "pooled": "W4",
        "half_balanced": "W4"}
    for m, (wd, ws) in CAL.MUTATIONS.items():                           # each mutation with no teeth, in turn
        planted = dict(lines)
        planted[(wd, m, 1.0)] = good
        assert not CAL.verdict(planted), m
    # (v) and (vi) are read by the mean check: a rate failing alone gives them no teeth
    for m in ("pooled", "half_balanced"):
        planted = dict(lines)
        planted[("W4", m, 1.0)] = dict(bad, mean_ok=True)
        assert not CAL.verdict(planted), m
    for wd in ("W1", "W2", "W4"):                                       # the declared statistic failing
        planted = dict(lines)
        planted[(wd, "declared", 1.0)] = bad
        assert not CAL.verdict(planted), wd
    planted = dict(lines)
    planted[("W4", "declared", 1.0)] = dict(bad, mean_ok=True)          # W4 reads the mean check only
    assert CAL.verdict(planted)
    planted = dict(lines)
    planted[("W1", "declared", 1.0)] = dict(good, rate_ok=False, passes=False)   # W1 reads its rates too
    assert not CAL.verdict(planted)
    planted = dict(lines)
    planted[("W3", "declared", 1.0)] = bad                               # W3's declared rates: beside only
    assert CAL.verdict(planted)
    planted = dict(lines)
    del planted[("W4", "pooled", 1.0)]                                   # a mutation not read: refused
    assert not CAL.verdict(planted)
    planted = dict(lines)
    planted[("W2", "declared", 1.0)] = dict(good, R=1)                   # an unreadable line: refused
    assert not CAL.verdict(planted)


def test_each_mutation_moves_the_statistic_as_argued(w1, w2):
    t1 = CAL.trades_of(w1, 1.0, FEE)
    e = t1["excess"].to_numpy()
    sess, weeks = list(t1["date"]), [TB.week_key(d) for d in t1["date"]]
    dec, unc = ST.clustered(e, sess, weeks), ST.clustered(e, sess, weeks, unclustered=True)
    assert unc.se < dec.se                                                # (i): understated
    t2 = CAL.trades_of(w2, 1.0, FEE)
    mondays = [d for d in t2["date"] if pd.Timestamp(d).weekday() == 0]
    assert all(TB.week_key(d, -1) != TB.week_key(d) for d in mondays)    # (ii): a Monday keyed a week early
    assert ST.t_star(10, alpha=0.05, normal=True) < ST.t_star(10, alpha=0.05)   # (iii): smaller on W3's ten weeks
    a = CAL.statistics(t1, 0.0, CAL.years_of(w1))
    b = CAL.statistics(t1, 0.0, CAL.years_of(w1), mutation="r0_twice")
    assert b["mean_stat"] - a["mean_stat"] == pytest.approx(-float(t1["r0"].iloc[0]))   # (iv): e_bal lifted by -r0
    bal = ST.balanced(e, t1["side"].to_numpy(), list(t1["year"]), sess, weeks, Y=CAL.years_of(w1))
    assert a["mean_stat"] == pytest.approx(bal.e_bal) and a["G"] == bal.G           # the declared statistic: e_bal
    # centring shifts e_bal by mu0 and leaves mean_stat (uncentred) where it was
    c = CAL.statistics(t1, 0.05, CAL.years_of(w1))
    assert c["mean_stat"] == pytest.approx(a["mean_stat"])
    un = CAL.statistics(t1, 0.0, CAL.years_of(w1), mutation="unclustered")
    assert un["G"] == len(t1) and un["mean_stat"] == pytest.approx(a["mean_stat"])


def test_mutations_v_and_vi_read_their_own_statistics(w4):
    t = CAL.trades_of(w4, 1.0, FEE)
    Y = CAL.years_of(w4)
    e, sd, yr = t["excess"].to_numpy(), t["side"].to_numpy(), list(t["year"])
    sess, weeks = list(t["date"]), [TB.week_key(d) for d in t["date"]]
    v = CAL.statistics(t, 0.0, Y, mutation="pooled")
    assert v["mean_stat"] == pytest.approx(ST.clustered(e, sess, weeks).e_bar) == pytest.approx(v["e_bar"])
    vi = CAL.statistics(t, 0.0, Y, mutation="half_balanced")
    assert vi["mean_stat"] == pytest.approx(ST.balanced(e, sd, yr, sess, weeks, by_year=False).e_bal)
    dec = CAL.statistics(t, 0.0, Y)
    assert dec["mean_stat"] == pytest.approx(ST.balanced(e, sd, yr, sess, weeks, Y=Y).e_bal)
    assert len({round(x["mean_stat"], 12) for x in (v, vi, dec)}) == 3          # three different statistics
    # W4's replicate unit reads it uncentred (no mu0), with exactly the declared statistic and (v), (vi)
    out = CAL._replicate_unit(None, ("W4", TSS.STREAM_TESTS, I_W4, {"W1": 1.0, "W2": 0.8}, FEE, {}, None))
    assert [k for k, _ in out] == [("W4", "declared", 1.0), ("W4", "pooled", 1.0), ("W4", "half_balanced", 1.0)]
    assert out[0][1]["mean_stat"] == pytest.approx(dec["mean_stat"])


def test_a_replicate_without_a_side_in_a_year_is_excluded():
    t = pd.DataFrame({"date": ["2020-01-06", "2020-01-07", "2021-01-05"], "year": ["2020", "2020", "2021"],
                      "side": [1, -1, 1], "order_kind": W.MARKET, "gross_ticks": [20, -20, 20],
                      "net_r": [0.9, -1.1, 0.9], "r0": [-0.1] * 3, "excess": [1.0, -1.0, 1.0]})
    assert CAL.statistics(t, 0.0, ("2020", "2021"))["excluded"]           # no short in 2021
    assert not CAL.statistics(t, 0.0, ("2020", "2021"), mutation="pooled")["excluded"]   # the pooled mean exists ...
    # ... but the unit excludes the replicate from every statistic of its world (one conditioning)
    assert not CAL.statistics(t.iloc[:2], 0.0, ("2020",))["excluded"]


def test_the_pilot_refuses_outside_its_tolerance():
    with pytest.raises(CAL.CalibrationRefused):
        CAL.pilot("W2", fee=FEE, RP=1, lo=0.0, hi=1e-6, roles=TEST_ROLES)


def test_a_small_calibration_runs_end_to_end():
    pilots = {"W1": {"spread": 1.0, "share": float("nan"), "steps": 0, "trace": []},
              "W2": {"spread": 0.8, "share": float("nan"), "steps": 0, "trace": []}}
    rec = CAL.calibrate(R=3, R0=1, RP=1, fee=FEE, pilots=pilots, roles=TEST_ROLES)
    f = rec.frame()
    assert set(f["section"]) == {"rate", "mean", "rate_list", "mu0", "spread", "excluded", "pooled_mean", "g_first",
                                 "g_later"}
    keys = {(r.world, r.statistic, r.w) for r in f[f["section"] == "rate"].itertuples()}
    want = {(wd, "declared", 1.0) for wd in CAL.WORLDS} | {(wd, m, 1.0) for m, (wd, _) in CAL.MUTATIONS.items()}
    assert keys == want and len(want) == 4 + 6                           # four worlds, six mutations' reads
    assert set(f["w"]) == {1.0}
    assert len(rec.mu0) == len(TSS.NULL_MEAN_CELLS) == 3 and ("W4", 1.0) not in rec.mu0
    assert isinstance(rec.passed, bool)


def test_positive_control_power_half():
    pos = CAL.positive_control(fee=FEE, sessions=60, planted=1.0, index=I_POS)
    assert pos["lb"] > 0 and pos["e_bal"] > 0
    nul = CAL.positive_control(fee=FEE, sessions=60, planted=0.0, index=I_POS)
    assert nul["lb"] < pos["lb"]


def test_the_calibration_is_byte_identical_at_one_and_two_workers():
    """The lead's addition (2): the replicates spread over two processes give the same record (its result frame's
    bytes) as one process, mu0 and the replicates included (the pilots given: their search is slow; its units are
    compared below, one process against two); each worker's peak is read."""
    frames, peaks = {}, {}
    for w in (1, 2):
        pk: dict[int, float] = {}
        rec = CAL.calibrate(R=4, R0=2, RP=2, fee=FEE, workers=w, peaks=pk, roles=TEST_ROLES, pilots=_PILOTS)
        frames[w] = rec.frame().to_csv(index=False, lineterminator="\n").encode("utf-8")
        peaks[w] = pk
    assert frames[1] == frames[2]
    assert len(peaks[2]) == 2 and all(math.isfinite(v) and v > 0 for v in peaks[2].values())
    with CAL.TP.Pool(2) as pool:
        a = [CAL._pilot_unit(None, ("W2", TSS.STREAM_TESTS, I_POOL + j, j, 0.3, FEE, None)) for j in range(3)]
        b = pool.map(CAL._pilot_unit, [("W2", TSS.STREAM_TESTS, I_POOL + j, j, 0.3, FEE, None) for j in range(3)])
    assert all(np.array_equal(x[0], y[0]) and x[1] == y[1] for x, y in zip(a, b))       # the pilot's units too


_PILOTS = {"W1": {"spread": 1.0, "share": float("nan"), "steps": 0, "trace": []},
           "W2": {"spread": 0.8, "share": float("nan"), "steps": 0, "trace": []}}

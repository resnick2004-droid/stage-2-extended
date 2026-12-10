"""Q-294: the calibration of the trigger screen's deciding statistic and the positive control (`extended/
ts_calibration.py`, F-14 section 17), at a small R only -- the R = 2,000 record is the lead's clean run.

What is held:
* the worlds' shapes: W1's 500 sessions, its two-state regime (the stressed sigma twice the calm), its one coin a
  session; W2's 104 weeks of five sessions, one trade a session, one coin a week; W3's 10 weeks; every world's bars on
  the tick grid; the bracket of 20 ticks at w = 1 and 2; the keys `[block, stream, i]` of section 14 (a world drawn
  twice at one key is the same, at another i it differs; the stream enters the key);
* the one-way random-effects share against its hand formula on a balanced table;
* the pass line's band edges by hand; the verdict refuses when a mutation passes (a planted defect) or when the
  declared statistic fails;
* each mutation moves the statistic the way section 17 argues, on one world (no rate read): the unclustered SE below
  the clustered one in W1; the shifted week key moves a Monday into the previous ISO week; the normal z below
  Student's t on W3's clusters; r0 charged twice lifts every excess by -r0;
* the pilot refuses outside its tolerance after its 20 steps (nothing retuned);
* a whole calibration at R = 3 runs end to end and writes its table (no verdict read at that R);
* **the positive control's power half**: a drift in the trigger's direction gives LB > 0.

Seeds: stream 1 only (section 14's tests' stream), never a production stream. Each test case has its own disjoint
index range on stream 1 (the red team's m-5):
* 1000 to 1006: the worlds of the shape and mutation tests (W1 1000, W2 1001, W3 1006), the positive control (1002,
  its planted and null halves paired on one draw), the key test (1004, 1005);
* 100 000 x (k + 1) + i: the small calibrations, every role k of `CAL.ROLES` on its own base (`TEST_ROLES`; the last
  base 600 000, and i stays below 100 000);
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
I_W1, I_W2, I_POS, I_W3 = 1000, 1001, 1002, 1006
I_POOL = 900_000
# Every calibration role on stream 1 (the tests'), at disjoint bases above the indices above and the runner tests'.
TEST_ROLES = {r: (TSS.STREAM_TESTS, 100_000 * (k + 1)) for k, r in enumerate(CAL.ROLES)}


@pytest.fixture(scope="module")
def w1():
    return CAL.make_world("W1", TSS.rng(TSS.STREAM_TESTS, I_W1), drift_sd=1.0)


@pytest.fixture(scope="module")
def w2():
    return CAL.make_world("W2", TSS.rng(TSS.STREAM_TESTS, I_W2), s_w=0.8)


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
    with pytest.raises(TSS.ScreenRefused):
        TSS.key(8, 0)


def test_trades_go_through_the_screens_book(w1):
    t = CAL.trades_of(w1, 1.0, FEE)
    per = t.groupby("date").size()
    assert per.max() <= TSS.ACCOUNTS and per.mean() > 4.0                 # the five-a-session book
    assert np.allclose(t["r0"], TB.r0(CAL.CAL_STOP, W.MARKET, CAL.costs_of(FEE)))
    assert np.allclose(t["excess"], t["net_r"] - t["r0"])


def test_one_way_share_by_hand():
    x = np.array([1.0, 2.0, 3.0, 5.0, 6.0, 7.0, 0.0, 1.0, 2.0])
    g = [0, 0, 0, 1, 1, 1, 2, 2, 2]
    means = np.array([2.0, 6.0, 1.0])
    msb = 3 * ((means - x.mean()) ** 2).sum() / 2
    msw = ((x - np.repeat(means, 3)) ** 2).sum() / 6
    assert CAL.one_way_share(x, g) == pytest.approx((msb - msw) / (msb + 2 * msw))


def test_pass_line_band_and_verdict():
    assert CAL.band_hi(0.05, 2000) == pytest.approx(0.05 + 2.576 * math.sqrt(0.05 * 0.95 / 2000))
    reads = [{"rej_0.05": k < 6, "rej_0.01": False, "low_0.05": False, "low_0.01": False,
              "rej_0.00625": False, "e_bar": -0.06 + 0.001 * k} for k in range(100)]
    pl = CAL.pass_line(reads)
    assert pl["rates"][0.05] == 0.06 and pl["rate_ok"] and pl["mean_ok"]
    lifted = [dict(r, e_bar=r["e_bar"] + 0.07) for r in reads]           # a mean above zero by many sd: refused
    assert not CAL.pass_line(lifted)["mean_ok"]
    good = {"rates": {0.05: 0.05, 0.01: 0.01}, "rate_ok": True, "mean_ok": True, "passes": True}
    bad = {"rates": {0.05: 0.2, 0.01: 0.1}, "rate_ok": False, "mean_ok": False, "passes": False}
    lines = {(wd, "declared", w): good for wd in ("W1", "W2", "W3") for w in CAL.BRACKETS[wd]}
    for m, (wd, ws) in CAL.MUTATIONS.items():
        for w in ws:
            lines[(wd, m, w)] = bad
    assert CAL.verdict(lines)
    planted = dict(lines)
    planted[("W2", "week_shift", 1.0)] = good                            # a mutation with no teeth
    assert not CAL.verdict(planted)
    planted = dict(lines)
    planted[("W1", "declared", 2.0)] = bad                               # the declared statistic failing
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
    a = CAL.statistics(t1, 0.0)
    b = CAL.statistics(t1, 0.0, mutation="r0_twice")
    assert b["e_bar"] - a["e_bar"] == pytest.approx(-float(t1["r0"].iloc[0]))   # (iv): lifted by -r0


def test_the_pilot_refuses_outside_its_tolerance():
    with pytest.raises(CAL.CalibrationRefused):
        CAL.pilot("W2", fee=FEE, RP=1, lo=0.0, hi=1e-6, roles=TEST_ROLES)


def test_a_small_calibration_runs_end_to_end():
    pilots = {"W1": {"spread": 1.0, "share": float("nan"), "steps": 0, "trace": []},
              "W2": {"spread": 0.8, "share": float("nan"), "steps": 0, "trace": []}}
    rec = CAL.calibrate(R=3, R0=1, RP=1, fee=FEE, pilots=pilots, roles=TEST_ROLES)
    f = rec.frame()
    assert set(f["section"]) == {"rate", "mean", "rate_list", "mu0", "spread"}
    keys = {(r.world, r.statistic, r.w) for r in f[f["section"] == "rate"].itertuples()}
    assert ("W1", "unclustered", 2.0) in keys and ("W3", "normal_z", 1.0) in keys and ("W2", "week_shift", 1.0) in keys
    assert len(rec.mu0) == len(TSS.NULL_MEAN_CELLS)
    assert isinstance(rec.passed, bool)


def test_positive_control_power_half():
    pos = CAL.positive_control(fee=FEE, sessions=60, planted=1.0, index=I_POS)
    assert pos["lb"] > 0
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

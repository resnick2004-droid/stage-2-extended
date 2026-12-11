"""Q-296: F-15's build items beside the statistic (`prereg/F-15_trigger_screen_w1.md` section 17a items 5, 8 and the
calibration gate), each on hand-built days or a temporary tree -- never a real bar, never `results/`.

What is held (section 17's tests, written before their code):
* **the gap rebook** (section 12): a market trade stopped on a bar opening beyond its stop books -S on the walker
  (unchanged: `gross_ticks` is -S) and its open's distance in the rebook, its excess lower by the overshoot over S; a
  stop touched within a bar, a target on a gapping bar and a 15:10 flatten are not rebooked; a stop booked by a
  window's flatten is a flatten (not rebooked); the count and share of gapped stops and e_bal under the rebook on a
  planted set of trades;
* **the unread flatten bar** (section 9 (d) 1): a 15:10 flatten whose bar ending 15:09 opened beyond the target, and a
  window's flatten bar that opened beyond the stop, are counted with their summed excess; a flatten whose unread bars
  open inside is not;
* **the exposure columns** (section 12, the red team's n-1): minutes held from the fill to the exit, over the stop, per
  side and year; each year's drift mu_y from the bars alone (08:30's open to the close of the bar ending 15:10, over
  the minutes), a session missing either bar left out;
* **the result names** tied to F-15 (`ts15_screen_*`; F-14's never written);
* **the calibration gate before run 1** (the red team's n-4), in a process of its own (it imports the vendored
  writer's reader): a planted failed record (a verifying manifest with `passed` false) is refused; so are no record,
  F-14's record under its own name only, another declaration's record, a record on another seed, and a record edited
  after it was written; a passed F-15 record on the block verifies.

Seeds: none drawn here (hand-built bars; the gate's records carry the block read from the pinned text).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pytest

from extended import triggers as T
from extended import ts_book as TB
from extended import ts_runner as RN
from extended import ts_screen as TSS
from extended import ts_stats as ST
from extended import walker as W

pytestmark = pytest.mark.records  # the gate reads the pinned declaration's seed block (its pin row check)

ROOT = Path(__file__).resolve().parents[1]
P = 13000.0
FEE = 1.2
COSTS = W.Costs(FEE, 0.5, 1.0)
S = 4                                                    # the stop (and, at w = 1, the target) in ticks
TK = T.TICK
FILL = W.slot(9, 5) + 1                                  # the bar a 09:00 alert's market order fills on (live 09:05)
J = W.slot(9, 20) + 1                                    # the bar that decides the trade


def flat_day(price: float = P) -> list[np.ndarray]:
    a = np.full(1441, price)
    a[0] = np.nan
    return [a.copy(), a.copy(), a.copy(), a.copy()]


def bar(d, j, o, h, l, c):
    d[0][j], d[1][j], d[2][j], d[3][j] = P + o * TK, P + h * TK, P + l * TK, P + c * TK


def hist_of(*days, dates=None) -> T.History:
    dates = dates or [f"2021-03-{3 + k:02d}" for k in range(len(days))]
    return T.History.from_arrays(dates, ["NQH1"] * len(days), *[np.stack([d[q] for d in days]) for q in range(4)])


@dataclass(frozen=True)
class Marks:
    alerts: tuple[int, ...]
    source: str = field(default="hand", init=False)

    def offers(self, data, i, ctx):
        return [T.Offer("p16", ctx.session, a, 0, a, a + 5, T.MARKET, tag="hand") for a in self.alerts]


def one_trade(day, side=1, ctx=None, i=0):
    """The 09:00 alert's market trade on `day` at stop S, w = 1, with `trade_extras` added as the runner adds them."""
    hist = hist_of(day)
    ctx = ctx or T.DayContext(0, hist.days[0])
    d = TB.book_day(Marks((W.slot(9, 0),)), lambda o: side, hist, i, ctx, w=1.0, costs=COSTS, book=TB.Book(), stop=S)
    assert len(d.trades) == 1
    t = d.trades[0]
    o, h, l, _ = hist.day(i)
    t.update(RN.trade_extras(t, o, h, l, ctx))
    return t


# ------------------------------------------------------------------------------------------------ the gap rebook


def test_a_stop_on_a_bar_opening_beyond_it_is_rebooked_at_the_open():
    day = flat_day()
    for j in range(J, len(day[0])):
        bar(day, j, -7, -7, -7, -7)
    bar(day, J, -7, -6, -8, -7)                          # opens 7 ticks below the fill: 3 past the stop
    t = one_trade(day)
    assert t["kind"] == "s" and t["gross_ticks"] == -S and int(t["exit_slot"]) == J      # the walker: -S, unchanged
    assert not t["window_booked"] and t["gap_over"] == 3
    assert t["excess_gap"] == pytest.approx(t["excess"] - 3 / S)
    # the same move short: the open 7 ticks above the fill
    day = flat_day()
    for j in range(J, len(day[0])):
        bar(day, j, 7, 7, 7, 7)
    bar(day, J, 7, 8, 6, 7)
    t = one_trade(day, side=-1)
    assert t["kind"] == "s" and t["gross_ticks"] == -S and t["gap_over"] == 3


def test_what_is_not_rebooked():
    # a stop touched within a bar (the bar opened inside)
    day = flat_day()
    bar(day, J, -2, -1, -5, -3)
    t = one_trade(day)
    assert t["kind"] == "s" and t["gap_over"] == 0 and t["excess_gap"] == pytest.approx(t["excess"])
    # a stop exactly at the open (not beyond it): nothing to rebook
    day = flat_day()
    bar(day, J, -4, -4, -6, -5)
    t = one_trade(day)
    assert t["kind"] == "s" and t["gap_over"] == 0
    # a target on a gapping bar: never rebooked (a resting target fills at its price or better)
    day = flat_day()
    for j in range(J, len(day[0])):
        bar(day, j, 9, 9, 9, 9)
    bar(day, J, 9, 10, 8, 9)
    t = one_trade(day)
    assert t["kind"] == "t" and t["gap_over"] == 0 and t["excess_gap"] == pytest.approx(t["excess"])
    # a 15:10 flatten
    t = one_trade(flat_day())
    assert t["kind"] == "f" and t["gap_over"] == 0 and not t["unread_beyond"]


def test_the_unread_flatten_bar():
    # the bar ending 15:09 opens beyond the target: the walk did not read it
    day = flat_day()
    for j in (W.FLAT_ENTRY + 1, W.FLAT_ENTRY + 2):
        bar(day, j, 10, 11, 9, 10)
    t = one_trade(day)
    assert t["kind"] == "f" and t["unread_beyond"] and t["gap_over"] == 0
    # inside the barriers: not counted
    day = flat_day()
    bar(day, W.FLAT_ENTRY + 1, 3, 3, 2, 3)
    assert not one_trade(day)["unread_beyond"]


def test_a_windows_flatten_is_a_flatten_not_a_rebooked_stop():
    """A news window after the fill: the position is booked at the window's flatten bar -- at the stop where that bar
    reaches it (`window_flatten_trade`) -- so it is a flatten for the rebook, and an unread bar beyond the stop."""
    win = T.Window(W.slot(10, 0), W.slot(10, 10), "news", "test")
    probe = T.DayContext(0, "2021-03-03", windows=(win,))
    er = T.rules_for(W.slot(9, 5), probe, T.JOURNEY)
    fb = T.flatten_bar(flat_day()[0], er, T.JOURNEY)
    assert fb is not None and fb > FILL
    day = flat_day()
    for j in range(fb, len(day[0])):
        bar(day, j, -9, -9, -9, -9)
    bar(day, fb, -9, -8, -10, -9)                        # the window's flatten bar opens 9 ticks down: beyond the stop
    t = one_trade(day, ctx=probe)
    assert t["window_flatten"] and t["window_booked"] and int(t["exit_slot"]) == fb
    assert t["kind"] == "s" and t["gross_ticks"] == -S                     # booked at the stop by the window's rule
    assert t["gap_over"] == 0 and t["unread_beyond"]                      # not rebooked; counted as an unread bar


# ------------------------------------------------------------------------------------------------ the columns


def _t(date, side, kind, excess, *, over=0, held=10, stop=S, unread=False, trail=1.0, resting=False, touch=False):
    return {"date": date, "year": date[:4], "side": side, "kind": kind, "excess": excess, "net_r": excess - 0.1,
            "excess_gap": excess - over / stop, "gap_over": over, "window_booked": False, "unread_beyond": unread,
            "held": held, "stop_ticks": stop, "unresolved": kind == "f", "risk_ok": True, "trail_ny": trail,
            "resting": resting, "fill_touch": touch}


def test_the_summary_columns_on_planted_trades():
    v = next(x for x in TSS.variants() if x.id == "gap:0.25:fill:k1:1")
    tr = [_t("2020-03-02", 1, "s", -1.05, over=2, held=20, trail=1.0),
          _t("2020-03-02", -1, "t", 0.95, held=10, stop=5, trail=1.0),
          _t("2020-03-03", 1, "t", 0.95, held=30, trail=3.0, resting=True, touch=True),
          _t("2020-03-04", -1, "s", -1.05, held=6, trail=5.0, resting=True),
          _t("2021-03-02", 1, "f", 0.10, held=40, unread=True, trail=5.0),
          _t("2021-03-03", -1, "s", -1.05, over=4, held=8, trail=3.0),
          _t("2021-03-04", 1, "s", -1.05, held=12, trail=1.0),
          _t("2021-03-04", -1, "t", 0.95, held=16, trail=1.0)]
    row = RN.summary(v, tr, ("2020", "2021"), terciles=(2.0, 4.0), drift={"2020": 0.5, "2021": -0.25})
    stops = [t for t in tr if t["kind"] == "s"]
    assert row["gap_stops"] == 2 and row["gap_share"] == pytest.approx(2 / len(stops))
    gap = ST.balanced([t["excess_gap"] for t in tr], [t["side"] for t in tr], [t["year"] for t in tr],
                      [t["date"] for t in tr], [TB.week_key(t["date"]) for t in tr], Y=("2020", "2021"))
    assert row["e_bal_gap"] == pytest.approx(gap.e_bal) and row["e_bal_gap"] < row["e_bal"]
    dec = ST.balanced([t["excess"] for t in tr], [t["side"] for t in tr], [t["year"] for t in tr],
                      [t["date"] for t in tr], [TB.week_key(t["date"]) for t in tr], Y=("2020", "2021"))
    assert row["e_bal"] == pytest.approx(dec.e_bal) and row["se"] == pytest.approx(dec.se)
    # the pooled e_bar beside equals F-14's ratio form on the same trades
    pooled = ST.clustered([t["excess"] for t in tr], [t["date"] for t in tr], [TB.week_key(t["date"]) for t in tr])
    assert row["e_bar"] == pytest.approx(pooled.e_bar) and row["se_pooled"] == pytest.approx(pooled.se)
    assert row["unread_flat_n"] == 1 and row["unread_flat_excess"] == pytest.approx(0.10)
    assert row["held_long_2020"] == pytest.approx(25.0) and row["held_short_2020"] == pytest.approx(8.0)
    assert row["held_per_stop_short_2020"] == pytest.approx((10 / 5 + 6 / 4) / 2)
    assert row["trades_long_2021"] == 2 and row["trades_short_2021"] == 2 and row["e_long_2021"] == pytest.approx(
        (0.10 - 1.05) / 2)
    assert row["mu_2020"] == 0.5 and row["mu_2021"] == -0.25
    assert row["trades_t1"] == 4 and row["trades_t2"] == 2 and row["trades_t3"] == 2
    assert row["fill_touch_share"] == pytest.approx(0.5)
    assert row["trades_single"] == 6 and row["k1"] is False                 # K1 at its declared lines
    assert row["p_lb"] == pytest.approx(ST.p_value(dec.e_bal, dec.se, dec.G))


def test_year_drift_from_the_bars_alone():
    a, z = W.slot(8, 30) + 1, W.slot(15, 10)
    d1, d2, d3, d4 = flat_day(), flat_day(), flat_day(), flat_day()
    d1[0][a], d1[3][z] = P, P + 40 * TK                  # 2020: +40 ticks
    d2[0][a], d2[3][z] = P, P + 20 * TK                  # 2020: +20
    d3[0][a], d3[3][z] = P, P - 30 * TK                  # 2021: -30
    d4[3][z] = np.nan                                    # 2021: the bar ending 15:10 missing, left out
    h = hist_of(d1, d2, d3, d4, dates=["2020-06-01", "2020-06-02", "2021-06-01", "2021-06-02"])
    mins = z - (a - 1)
    assert mins == 400
    got = RN.year_drift(h, range(4))
    assert got == {"2020": pytest.approx(60 / (2 * mins)), "2021": pytest.approx(-30 / mins)}


def test_the_result_names_are_f15s():
    assert (RN.RUN1_NAME, RN.RUN2_NAME, RN.FREEZE_NAME, RN.CALIBRATION_NAME) == (
        "ts15_screen_run1", "ts15_screen_run2", "ts15_screen_freeze.json", "ts15_screen_calibration")
    assert (TSS.DECLARATION_REL, TSS.DECLARATION_ID) == ("prereg/F-15_trigger_screen_w1.md", "F-15")
    assert TSS.lf_sha256(TSS.declaration_text()) == TSS.DECLARATION_SHA256
    src = (ROOT / "scripts" / "ts_screen.py").read_text(encoding="utf-8")
    assert "RN.CALIBRATION_NAME" in src and '"ts_screen_calibration"' not in src


# ------------------------------------------------------------------------------------------------ the gate

_GATE = textwrap.dedent('''
    import json, shutil, subprocess, sys
    from pathlib import Path
    root, tmp = Path(sys.argv[1]), Path(sys.argv[2])
    sys.path.insert(0, str(root))
    import pandas as pd
    from extended import results as RES
    from extended import ts_calibration as CAL
    from extended import ts_runner as RN
    from extended import ts_screen as TSS

    block = TSS.seed_block()
    out = {}

    def git(t, *a):
        return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a],
                              cwd=str(t), capture_output=True, text=True, check=True).stdout.strip()

    def line(ok_rate=True, ok_mean=True):
        return {"R": 2000, "excluded": 0, "rates": {a: (a / 2 if ok_rate else 3 * a) for a in CAL.LEVELS},
                "rate_ok": ok_rate, "mean": 0.0 if ok_mean else 1.0, "mean_sd": 1.0, "mean_ok": ok_mean,
                "passes": ok_rate and ok_mean, "rate_list": 0.0, "low": {a: 0.0 for a in CAL.LEVELS},
                "pooled_mean": 0.0, "g_first": 1.0, "g_later": 1.0}

    def frame(lie=False):
        # a synthetic record in the calibration's own form: the declared lines pass (unless `lie`), every mutation
        # fails its check -- so its rows give a pass, and a lie (a declared rate above its band) gives none
        lines = {}
        for wd in CAL.DECLARED_CHECKS:
            for w in CAL.BRACKETS[wd]:
                lines[(wd, "declared", w)] = line(ok_rate=not lie)
        for m, (wd, ws) in CAL.MUTATIONS.items():
            for w in ws:
                lines[(wd, m, w)] = line(ok_rate=False, ok_mean=False)
        return CAL.Record(spreads={"W1": 1.0, "W2": 0.3}, pilots={"W1": {"share": 0.3}, "W2": {"share": 0.5}},
                          mu0={}, lines=lines, passed=True, seconds=0.0).frame()

    GOOD = {"R": 2000, "R0": 2000, "RP": 200, "passed": True, "declaration_sha256": TSS.DECLARATION_SHA256}

    def tree(name, plant=None, edit=False, params=None, lie=False, after=None, commit=None):
        t = tmp / name
        for rel in [TSS.DECLARATION_REL, *RN.CALIBRATED_CODE]:
            (t / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / rel, t / rel)
        (t / "results").mkdir()
        git(t, "init", "-q")
        git(t, "add", "-A")
        git(t, "commit", "-q", "-m", "code")
        c1 = git(t, "rev-parse", "HEAD")
        if plant is not None:
            rname, passed, prereg, seed = plant
            p = dict(GOOD, passed=passed, **(params or {}))
            csv, _ = RES.write_result(frame(lie), rname, script="tests/test_ts15_build.py", seed=seed,
                                      parameters=p, prereg_id=prereg, results_dir=t / "results")
            m = RES.manifest_path_for(csv)
            d = json.loads(Path(m).read_text(encoding="utf-8"))
            d["git_commit"] = commit or c1                   # the record names the tree's commit
            Path(m).write_text(json.dumps(d, indent=1), encoding="utf-8")
            if edit:
                Path(csv).write_bytes(Path(csv).read_bytes() + b"x,1\\n")
        if after is not None:
            f = t / after[0]
            f.write_bytes(f.read_bytes() + b"\\n# changed after the calibration\\n")
            if after[1]:
                git(t, "add", "-A")
                git(t, "commit", "-q", "-m", "a change after the calibration")
        try:
            out[name] = ["ok", RN.check_calibration(t)]
        except RN.RunRefused as e:
            out[name] = ["refused", str(e)]

    ok = (RN.CALIBRATION_NAME, True, TSS.DECLARATION_ID, block)
    tree("none")
    tree("failed", (RN.CALIBRATION_NAME, False, TSS.DECLARATION_ID, block))
    tree("f14_name_only", ("ts_screen_calibration", True, TSS.DECLARATION_ID, block))
    tree("other_prereg", (RN.CALIBRATION_NAME, True, "F-14", block))
    tree("other_seed", (RN.CALIBRATION_NAME, True, TSS.DECLARATION_ID, 7))
    tree("edited", ok, edit=True)
    tree("R_small", ok, params={"R": 200})
    tree("R0_small", ok, params={"R0": 1000})
    tree("RP_small", ok, params={"RP": 20})
    tree("other_declaration", ok, params={"declaration_sha256": "0" * 64})
    tree("rows_lie", ok, lie=True)
    tree("stats_changed", ok, after=("extended/ts_stats.py", True))
    tree("book_changed", ok, after=("extended/ts_book.py", True))
    tree("walker_dirty", ok, after=("extended/walker.py", False))
    tree("unknown_commit", ok, commit="0" * 40)
    tree("passed", ok)
    print("GATE " + json.dumps(out))
''')


def test_the_calibration_gate_refuses_a_failed_record(tmp_path):
    """The red team's n-4 and m-2: run 1's gate, in a process of its own (the vendored writer and reader), on planted
    records -- one a check: failed, absent, F-14's name, another declaration id or block, edited, below section 17's
    sizes (R, R_0, R_P), another declaration sha256, rows that do not give a pass, the calibrated code changed after the
    record (committed or in the tree) or its commit unknown -- and the control that passes."""
    script = tmp_path / "gate.py"
    script.write_text(_GATE, encoding="utf-8")
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    r = subprocess.run([sys.executable, str(script), str(ROOT), str(tmp_path / "trees")], capture_output=True,
                       text=True, timeout=600, env=env, cwd=str(tmp_path))
    line = next((ln for ln in r.stdout.splitlines() if ln.startswith("GATE ")), None)
    assert r.returncode == 0 and line, r.stderr[-3000:]
    out = json.loads(line[5:])
    assert out["failed"][0] == "refused" and "did not pass" in out["failed"][1]        # the planted failed record
    assert out["none"][0] == "refused" and "does not verify" in out["none"][1]
    assert out["f14_name_only"][0] == "refused"                                        # F-14's name never stands in
    assert out["other_prereg"][0] == "refused" and "F-14" in out["other_prereg"][1]
    assert out["other_seed"][0] == "refused" and "block" in out["other_seed"][1]
    assert out["edited"][0] == "refused" and "does not verify" in out["edited"][1]
    for k, name in (("R", "R_small"), ("R0", "R0_small"), ("RP", "RP_small")):          # m-2 (1)
        assert out[name][0] == "refused" and f"has {k} = " in out[name][1], name
    assert out["other_declaration"][0] == "refused" and "declaration sha256" in out["other_declaration"][1]
    assert out["rows_lie"][0] == "refused" and "own rows" in out["rows_lie"][1]         # m-2 (4)
    for name in ("stats_changed", "book_changed", "walker_dirty", "unknown_commit"):     # m-2 (3)
        assert out[name][0] == "refused" and "did not validate this code" in out[name][1], name
    assert out["passed"][0] == "ok" and out["passed"][1]["calibration"] == f"results/{RN.CALIBRATION_NAME}.csv"
    assert math.isfinite(len(out))

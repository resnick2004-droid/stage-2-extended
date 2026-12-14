"""Q-300 item 3: the supply probe at the combined survey's conditions (`extended/supply_probe_survey.py`,
`scripts/supply_probe_survey.py`) on synthetic data only -- never a real bar.

What is held:
* **the survey's slot**: `slot_trigger` is the route's own trigger (`survey_route.SlotRoute.trigger` inside
  `survey_route.Windowed`) at the declared L and entry, and its side the route's (`SlotRoute.side_of`) on every offer
  of synthetic days; the declared levers are `combined_base.DECLARED_FIXED`'s;
* **the stop**: `stops_on` is `survey_route.stop_on` session by session (`ny_am`, `ny_pm` on `ny`'s range), a session
  held off `held_off`; `k_table`'s 3/6 column is `combined_base.s1_stop`;
* **the hold rule** on a hand-built day: an order going live inside a window refused (`news`), a position open at a
  window's start held to its target (a positive control: without the hold rule it is flattened at the window);
* **the probe's sums**: on hand-built days with a stub M3, trades a day by session sum to trades a day, M3's exposed
  share is the hand count, a held-off session's offers are `stand_aside`; 7 x 4 = 28 configurations; on synthetic bars
  with every session's real P-14, the per-account cap and the shares' identities hold;
* **the trailing-range check**: equal arrays hold, a planted difference refuses;
* **the held-out refusal**: a 2024 day refused by `probe`; the script refuses a span reaching 2024-01-02 before
  reading anything (its own process).

Seeds fixed for this file (its own, used nowhere else): 20261301 (the synthetic series).
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from extended import combined_base as CBS  # noqa: E402
from extended import components as C  # noqa: E402
from extended import q300_fill as QF  # noqa: E402
from extended import s1_range as S1R  # noqa: E402
from extended import supply_probe as SP  # noqa: E402
from extended import supply_probe_survey as SPS  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import synthetic_bars as sb  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

SEED_SERIES = 20261301
P = 13000.0
DAY = "2021-03-03"


@pytest.fixture(scope="module")
def hist() -> T.History:
    return T.History.from_bars(sb.generate(sb.Spec(date(2021, 3, 1), date(2021, 3, 19), seed=SEED_SERIES)))


def flat_day(price: float = P) -> list[np.ndarray]:
    a = np.full(1441, price)
    a[0] = np.nan
    return [a.copy(), a.copy(), a.copy(), a.copy()]


def set_bar(day, stamped, o, h, lo, c):
    j = int(stamped) + 1
    day[0][j], day[1][j], day[2][j], day[3][j] = o, h, lo, c


def spike(day, stamped):
    set_bar(day, stamped, P, P + 20.0, P, P)


def one_day(day, when=DAY) -> T.History:
    return T.History.from_arrays([when], ["NQH1"], *[x[None, :] for x in day])


class Marks:
    """A hand-built source: a market order live at each given minute (alert L = 5 before)."""

    source = "p14"

    def __init__(self, lives):
        self.lives = tuple(int(m) for m in lives)

    def calendar_reads(self):
        return False, False

    def offers(self, hist, i, ctx):
        return [T.Offer("p14", ctx.session, m - 5, 0, m - 5, m, T.MARKET, tag=f"m{m}") for m in self.lives]


@pytest.fixture
def hand(monkeypatch):
    """Every slot's trigger a `Marks` source inside the slot's window; every side a buy."""

    def use(lives):
        monkeypatch.setattr(SPS, "slot_trigger", lambda a, b, **kw: SR.Windowed(Marks(lives), a, b))
        monkeypatch.setattr(SPS, "side_fn", lambda trig: (lambda o: 1))

    return use


def windows(day=DAY, sessions=("ny_am", "ny_pm")):
    w = C.session_windows_of(date.fromisoformat(day))
    return {s: (int(w[s][0]), int(w[s][1]) - 1) for s in sessions}


def _pack(h, ctx, stops, w=1.0, sessions=("ny_am", "ny_pm")):
    """The day packed as the probe packs it: the survey's hold executor under a hold context, the library's
    (`triggers.execute`) otherwise (the positive control)."""
    offs = SPS.day_offers(h, 0, windows(h.days[0], sessions), lambda trig: ctx, latency=5, entry=T.MARKET,
                          sessions=sessions)
    groups = SPS.groups_at(offs, stops)
    kw = dict(reading=SPS.NEWS_RULE, executor=SPS.execute_hold) if ctx.hold else {}
    return SP.pack_day(groups, h, 0, offs.contexts, w, side_of=lambda s, o: offs.sides[s](o), day_ctx=ctx, **kw)


# ------------------------------------------------------------------------------------------------ the survey's slot


def test_the_declared_levers_and_the_side_rule():
    d = SPS.declared()
    assert d == {"sessions": tuple(CBS.DECLARED_FIXED["T2"]), "latency": CBS.DECLARED_FIXED["T4"],
                 "entry": CBS.DECLARED_FIXED["T5"]}
    assert d["entry"] == T.MARKET and SPS.SIDE_RULE == SP.SIDE_RULES["p14"] and SPS.SOURCE == CBS.DECLARED_FIXED["T1"]
    assert SPS.W_SURVEY == (1.0, 1.5, 2.0, 3.0)


def test_slot_trigger_and_side_are_the_routes(hist):
    d = SPS.declared()
    checked = 0
    for i in range(len(hist)):
        for s, (a, b) in windows(hist.days[i], d["sessions"]).items():
            sl = SR.SlotRoute(f"{s}.0", s, 0, "p14", d["latency"], d["entry"], a, b, 1.0, 1.0, SPS.SIDE_RULE)
            want = SR.Windowed(sl.trigger(a, b), a, b)
            got = SPS.slot_trigger(a, b, latency=d["latency"], entry=d["entry"])
            for f in ("latency", "entry", "first", "last", "k"):
                assert getattr(got.trigger, f) == getattr(want.trigger, f), (s, f)
            assert (got.first, got.last) == (want.first, want.last)
            ctx = T.DayContext(i, hist.days[i])
            offs = got.offers(hist, i, ctx)
            assert offs == want.offers(hist, i, ctx)
            side, side2 = SPS.side_fn(got), sl.side_of(want.trigger)
            for o in offs:
                assert side(o) == side2(o)
                checked += 1
    assert checked > 20


def test_stops_and_the_k_table():
    from test_q300_fill import _region

    reg = _region()
    ks = SPS.k_table(reg)
    assert list(ks) == [QF.coord_label(c) for c in QF.COORDS]
    for s in SPS.declared()["sessions"]:
        assert ks["3/6"][s] == CBS.s1_stop(reg, s)
    n = 30
    trail = {x: np.linspace(5.0, 900.0, n) for x in S1R.SESSIONS}
    trail["ny"][0] = np.nan
    caps = QF.one_band_caps()
    for c, by in ks.items():
        for i in range(n):
            st = SPS.stops_on(i, trail, by, caps)
            for s, k in by.items():
                want = (None, "held_off") if k is None else SR.stop_on(k, trail[S1R.LEVER_SESSIONS[s]][i], caps)
                assert st[s] == want
    assert any(v is None for v in ks["3/6"].values())          # the hand region holds `asia` off


def test_execute_hold_is_the_routes_table_trade_for_trade(hist):
    """Every offer of every session on synthetic days, under a hold context with news windows inside the sessions:
    `execute_hold`'s fill bar, exit, kind and side equal `design_trades.build_trades`' row (the route's table) at
    several stops and w; the sigma drop equal to the table's count."""
    from extended import design_trades as DT

    sessions = SPS.declared()["sessions"]
    wins = tuple(T.release_window(m, 5, 5, "test") for m in (200, 700, 1000, 1150))

    def ctx_of(i):
        return T.DayContext(i, hist.days[i], windows=wins, hold=True)

    closes = [hist.c[j] for j in range(len(hist))]
    compared = 0
    for stop, w in ((40, 1.0), (120, 1.5), (300, 3.0)):
        for s in sessions:
            for i in range(len(hist)):
                a, b = windows(hist.days[i], (s,))[s]
                trig = SPS.slot_trigger(a, b, latency=5, entry=T.MARKET)
                side = SPS.side_fn(trig)
                spec = DT.DesignSpec("x", trig, side, stop, T.JOURNEY, "journey", True, "market")
                out = DT.build_trades(spec, hist, ctx_of, day_kinds={}, rr_grid=(w,), fresh_rr=w, fee_micro_eq=0.0,
                                      tick_value=0.5, market_entry_ticks=1.0, days=[i])
                ctx = ctx_of(i)
                kept, _ = T.admit(trig.offers(hist, i, ctx), ctx)
                mine = []
                for o in kept:
                    ex = SPS.execute_hold(o, side(o), hist, i, ctx, stop, w)
                    if ex.filled and SPS.sigma_ok(closes, i, o):
                        mine.append(ex)
                assert out.counts["dropped_sigma_lt_2"] == sum(1 for o in kept if not SPS.sigma_ok(closes, i, o)
                                                               and SPS.execute_hold(o, side(o), hist, i, ctx, stop,
                                                                                    w).filled)
                t = out.trades
                assert len(t) == len(mine), (stop, w, s, i)
                order = sorted(mine, key=lambda e: (e.trade.fill.bar, int(e.offer.decision)))
                for r, ex in zip(t.itertuples(index=False), order):
                    assert int(r.entry_t) == int(ex.trade.fill.bar)
                    assert int(getattr(r, "decision_slot_minutes")) == int(ex.offer.decision)
                    assert int(t.loc[t["entry_t"] == r.entry_t, f"exit_t_{w:g}"].iloc[0]) == ex.exit_slot
                    assert str(t.loc[t["entry_t"] == r.entry_t, f"o_{w:g}"].iloc[0]) == \
                        W.KIND_CODE[int(ex.trade.rule.kind[0])]
                    assert (r.side == "long") == (ex.side == 1)
                    compared += 1
    assert compared > 50


# ------------------------------------------------------------------------------------------------ the hold rule


def test_the_hold_rule_refuses_entries_in_a_window_and_holds_a_position(hand):
    day = flat_day()
    spike(day, 1002)                                           # the 1000 order: filled at 1001, target at 1002
    spike(day, 1070)                                           # the 1040 order: held through 1050-1060, target at 1070
    h = one_day(day)
    hand((1000, 1028, 1040))
    wins = (T.release_window(1030, 5, 5, "test"), T.release_window(1055, 5, 5, "test"))
    held = T.DayContext(0, DAY, windows=wins, hold=True)
    stops = {"ny_am": (40, ""), "ny_pm": (40, "")}
    p = _pack(h, held, stops)
    assert [t.live for t in p.trades] == [1000, 1040]
    assert {g.live: r for g, r in p.untaken} == {1028: "refused:news"}
    t = p.trades[1]
    assert t.exit_slot > 1060 and t.exit_kind == "t" and not t.window_flatten
    # the positive control: without the hold rule the same position is flattened at the window's start
    flat = T.DayContext(0, DAY, windows=wins, hold=False)
    q = _pack(h, flat, stops)
    u = [x for x in q.trades if x.live == 1040][0]
    assert u.window_flatten and u.exit_kind == "f" and u.exit_slot == 1051   # the bar stamped 1050 (window's first), its end


# ------------------------------------------------------------------------------------------------ the probe's sums


class StubM3:
    """M3 bound on any trade entering at or before minute 1045 of the day (a stand-in for the release calendar)."""

    def __init__(self):
        self.seen = []

    def binds(self, day, entry_bar):
        self.seen.append((day, entry_bar))
        return math.floor(entry_bar) - 1 <= 1045


def test_the_probe_sums_m3_and_a_held_off_session(hand):
    day = flat_day()
    for m in (1000, 1020, 1060, 1100, 1140):
        spike(day, m + 2)
    h = one_day(day)
    hand((1000, 1020, 1060, 1100, 1140))
    ctx = T.DayContext(0, DAY, hold=True)
    trail = {x: np.array([200.0]) for x in S1R.SESSIONS}
    ks = {"0/6": {"ny_am": 0.05, "ny_pm": 0.05}, "6/6": {"ny_am": 0.05, "ny_pm": None}}
    m3 = StubM3()
    rows, checks = SPS.probe(h, windows_of=lambda i: windows(DAY), contexts_of=lambda i, trig: ctx,
                             day_context_of=lambda i: ctx, trail=trail, ks=ks, caps=QF.one_band_caps(), m3=m3,
                             sessions=("ny_am", "ny_pm"), sigma_drop=False)
    assert checks["configurations"] == 2 * 4 and checks["days"] == 1

    def get(coord, w, m):
        (v,) = [r["value"] for r in rows if (r["coordinate"], r["bracket"], r["period"], r["measure"])
                == (coord, f"w{w:g}", "all", m)]
        return v

    # k 0.05 on 200 points: 40 ticks, below the one band's low end -- every session stands aside
    assert get("0/6", 1.0, "trades_per_day") == 0.0 and get("0/6", 1.0, "untaken_stand_aside_per_day") == 5.0
    ks2 = {"0/6": {"ny_am": 0.5, "ny_pm": 0.5}, "6/6": {"ny_am": 0.5, "ny_pm": None}}
    rows, _ = SPS.probe(h, windows_of=lambda i: windows(DAY), contexts_of=lambda i, trig: ctx,
                        day_context_of=lambda i: ctx, trail=trail, ks=ks2, caps=QF.one_band_caps(), m3=m3,
                        sessions=("ny_am", "ny_pm"), sigma_drop=False)
    for w in SPS.W_SURVEY:
        n = get("0/6", w, "trades_per_day")
        assert get("0/6", w, "trades_per_day_ny_am") + get("0/6", w, "trades_per_day_ny_pm") == n
        assert get("6/6", w, "trades_per_day_ny_pm") == 0.0
        assert get("6/6", w, "untaken_stand_aside_per_day") == 2.0            # ny_pm's 1100 and 1140, held off
    # w = 1 at a 400-tick stop: a 20-point spike reaches no target; every trade at w = 1 is open past 1045?
    #   the trades and the stub's rule by hand: count the trades entering at or before 1045 from the rows' own pack
    for w in SPS.W_SURVEY:
        n = get("0/6", w, "trades_per_day")
        if n:
            assert 0.0 <= get("0/6", w, "m3_exposed_share") <= 1.0
    assert {r["section"] for r in SPS.k_rows(ks2)} == {"k"} and len(SPS.k_rows(ks2)) == 4


def test_m3_exposure_is_the_hand_count(hand):
    day = flat_day()
    for m in (1000, 1020, 1060):
        spike(day, m + 2)
    h = one_day(day)
    hand((1000, 1020, 1060))
    ctx = T.DayContext(0, DAY, hold=True)
    stops = {"ny_am": (40, ""), "ny_pm": (40, "")}
    p = _pack(h, ctx, stops)
    e = SPS.Extra()
    m3 = StubM3()
    e.add(p, m3)
    want = sum(1 for t in p.trades if int(t.fill_slot) <= 1045)
    assert e.trades == len(p.trades) >= 2 and e.m3 == want and 0 < want < e.trades
    assert all(b == int(t.fill_slot) + 1 for (_, b), t in zip(m3.seen, p.trades))
    assert sum(e.by_session.values()) == e.trades


def test_the_probe_on_synthetic_bars_with_the_real_trigger(hist):
    sessions = SPS.declared()["sessions"]
    trail = {x: np.full(len(hist), 60.0) for x in S1R.SESSIONS}
    ks = {"a": {s: 0.5 for s in sessions}, "b": {s: 1.0 for s in sessions}}
    rows, checks = SPS.probe(hist, windows_of=lambda i: windows(hist.days[i], sessions),
                             contexts_of=lambda i, trig: T.DayContext(i, hist.days[i], hold=True),
                             day_context_of=lambda i: T.DayContext(i, hist.days[i], hold=True), trail=trail, ks=ks,
                             caps=QF.one_band_caps(), m3=None)
    assert checks["trades_routed"] > 0 and checks["configurations"] == 8
    by = {}
    for r in rows:
        if r["period"] == "all":
            by[(r["coordinate"], r["bracket"], r["measure"])] = r["value"]
    for c in ks:
        for w in SPS.W_SURVEY:
            k = (c, f"w{w:g}")
            assert math.isclose(sum(by[k + (f"trades_per_day_{s}",)] for s in sessions), by[k + ("trades_per_day",)])
            assert by[k + ("trades_per_account_day",)] <= 1.0
            assert by[k + ("flatten_window_share",)] in (0.0,) or math.isnan(by[k + ("flatten_window_share",)])
            idle = sum(by[k + (f"idle_{r}_share",)] for r in SP.IDLE_REASONS)
            assert math.isclose(idle, by[k + ("idle_share",)], abs_tol=1e-12)


# ------------------------------------------------------------------------------------------------ the checks


def test_check_trail_holds_equal_and_refuses_a_planted_difference():
    from extended import resolution_range as RES

    days = [f"2021-03-{d:02d}" for d in (1, 2, 3, 4, 5)]
    tr = {x: np.array([np.nan, 10.0, 20.0, 30.0, 40.0]) for x in S1R.SESSIONS}
    ref = RES.StopReference(days, tr)
    assert SPS.check_trail({x: v[1:].copy() for x, v in tr.items()}, ref, days[1:]) == 4
    bad = {x: v.copy() for x, v in tr.items()}
    bad["london"][3] += 0.25
    with pytest.raises(SPS.SurveyProbeRefused):
        SPS.check_trail(bad, ref, days)
    with pytest.raises(SPS.SurveyProbeRefused):
        SPS.check_trail(tr, ref, days + ["2021-03-08"])


def test_a_held_out_day_is_refused(hand):
    day = flat_day()
    h = one_day(day, when="2024-01-02")
    hand((1000,))
    ctx = T.DayContext(0, "2024-01-02", hold=True)
    with pytest.raises(SP.HeldOutRefused):
        SPS.probe(h, windows_of=lambda i: windows("2024-01-02"), contexts_of=lambda i, trig: ctx,
                  day_context_of=lambda i: ctx, trail={x: np.array([200.0]) for x in S1R.SESSIONS},
                  ks={"a": {"ny_am": 0.5}}, caps=QF.one_band_caps(), sessions=("ny_am",))


@pytest.mark.parametrize("args", [["--end", "2024-01-02"], ["--start", "2024-03-01", "--end", "2024-03-05"],
                                  ["--start", "2019-12-31"]])
def test_the_script_refuses_a_span_outside_the_search_years_before_reading(args, tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "supply_probe_survey.py"), *args, "--results-dir",
                        str(tmp_path)], cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 2 and "REFUSED" in r.stdout and "read" not in r.stdout.split("REFUSED")[0]
    assert list(tmp_path.iterdir()) == []

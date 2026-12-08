"""Q-281: the supply probe (`extended/supply_probe.py`, `scripts/supply_probe.py`) on synthetic data only -- never a
real bar.

What is held:
* **the packing** on hand-built days: one trade per account per day (the sixth offer of a day `accounts_full`, five
  distinct accounts), no two positions at once (`position`), five minutes flat (`gap`: the offer four minutes after an
  exit refused, the one five minutes after taken), the +-5 news window (an order live at release - 5 .. release + 5
  refused `news`, one at release + 6 taken; a position open at the window's start closed there), the 15:10 CT flatten
  (an unresolved trade exits by the walk's end, counted `flatten_1510`), and the idle rule (`idle_split`);
* **the base routing**: `longest_waiting` gives a day's trades to accounts that have not traded that day, and the next
  day's first trades to the accounts that waited longest;
* **the identity with the existing chain**: under the coin and with the cap open, `pack_day` is
  `components.schedule_day` trade for trade (fill, exit, kind, side, gross, busy) and skip for skip, on synthetic
  days with a news window; with the cap at 5, its trades are `schedule_day`'s first five (a positive control: the
  uncapped chain differs on a day of more than five);
* **the held-out refusal**: a span or a day from 2024-01-02 on is refused by `check_span`, `check_days` and `probe`,
  and the script exits with a refusal before reading anything (in its own process);
* **look-ahead**: every offer at its alert t (P-14's events, RL3's levels and the trigger's side) is unchanged when
  every bar stamped at or after t is replaced; the trailing range of day d is unchanged when day d's and later days'
  ranges are; every decision of the packing (placed, or its reason) is unchanged when the bars from its live minute
  on are replaced or deleted.

Seeds fixed for this file (its own, used nowhere else): 20261281 (the synthetic series), 20261282 (the coin unit's
role seed, for the identity only), 20261283 (the shift test's replacement walks; each cut a child
`SeedSequence(20261283, spawn_key=(day, cut))`).
"""
from __future__ import annotations

import copy
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

from extended import components as C
from extended import firm_terms as FT
from extended import s1_range as S1R
from extended import supply_probe as SP
from extended import synthetic_bars as sb
from extended import tier1_window as TW
from extended import trigger_sides as TS
from extended import triggers as T
from extended import walker as W

#: reads a record through package code: P-14's overnight events need H2's row in DECISIONS.md (`triggers.H2_ROW`)
pytestmark = pytest.mark.records

ROOT = Path(__file__).resolve().parent.parent
SEED_SERIES, SEED_COIN, SEED_SHIFT = 20261281, 20261282, 20261283
UNIT = T.CoinUnit(SEED_COIN, 0, 0, 0, 0)
P = 13000.0
TK = T.TICK
UP = lambda source, offer: 1          # noqa: E731  (the hand-built days' side: a buy)


@pytest.fixture(scope="module")
def hist() -> T.History:
    return T.History.from_bars(sb.generate(sb.Spec(date(2021, 3, 1), date(2021, 3, 19), seed=SEED_SERIES)))


# ------------------------------------------------------------------------------------------------ hand-built days


def flat_day(price: float = P) -> list[np.ndarray]:
    a = np.full(1441, price)
    a[0] = np.nan
    return [a.copy(), a.copy(), a.copy(), a.copy()]


def set_bar(day, stamped, o, h, lo, c):
    j = int(stamped) + 1
    day[0][j], day[1][j], day[2][j], day[3][j] = o, h, lo, c


def spike(day, stamped):
    """The bar stamped `stamped` trades 20 points above P: a buy filled at P (plus a tick) reaches a 40-tick target."""
    set_bar(day, stamped, P, P + 20.0, P, P)


def one_day(day, when="2021-03-03") -> T.History:
    return T.History.from_arrays([when], ["NQH1"], *[x[None, :] for x in day])


class Marks:
    """A hand-built source: a market order live at each given minute, its alert L = 5 minutes before (no bar read)."""

    source = "p14"

    def __init__(self, lives):
        self.lives = tuple(int(m) for m in lives)

    def offers(self, hist, i, ctx):
        return [T.Offer("p14", ctx.session, m - 5, 0, m - 5, m, T.MARKET, tag=f"m{m}") for m in self.lives]


def marks_trig(marks) -> Marks:
    return Marks(marks)


def pack(h, marks, *, ctx=None, accounts=SP.ACCOUNTS, stop=40, rr=1.0, schedule="ny_am_pm", i=0, reading="library"):
    """The hand-built day packed under one news reading; `ctx` the library's context (the operator's is made from it,
    its news windows the operator's)."""
    ctx = ctx if ctx is not None else T.DayContext(i, h.days[i])
    if reading == "operator":
        ctx = SP.operator_context(ctx, ctx.windows)
    trigs = {"p14": marks_trig(marks)}
    sessions = C.session_windows_of(date.fromisoformat(h.days[i]))
    stops = {s: (stop, "") for s in SP.S1_SESSION}
    groups = SP.day_groups(h, i, trigs, {"p14": ctx}, sessions, stops, schedule=schedule, mix="p14")
    return SP.pack_day(groups, h, i, {"p14": ctx}, rr, side_of=UP, accounts=accounts, day_ctx=ctx, reading=reading)


def reasons(p: SP.DayPack) -> dict[int, str]:
    return {g.live: r for g, r in p.untaken}


def test_declared_constants_are_the_librarys():
    assert SP.S1_SESSION == S1R.LEVER_SESSIONS
    assert SP.GAP_MINUTES == T.GAP_MINUTES == 5 and SP.ACCOUNTS == 5 and len(SP.ACCOUNT_IDS) == 5
    from extended import lever_space as LS
    declared = set(LS.declared("sessions"))
    assert all(set(v) <= declared for v in SP.SCHEDULES.values()) and SP.SCHEDULES["all_five"] == tuple(
        LS.declared("sessions"))
    trig = SP.triggers()
    assert (trig["p14"].latency, trig["p14"].entry) == (T.REFERENCE_L, T.MARKET) and T.REFERENCE_L == 5
    assert trig["rl3"].latency_free and trig["rl3"].cutoff in T.RL3_CUTOFFS and trig["rl3"].kind == "pd"
    for s, t in trig.items():
        TS.check_rule(t, SP.side_rule(t, s))
    assert len(SP.configs()) == 24 and SP.READINGS == ("operator", "library") and set(SP.IDLE_REASONS) == {"no_offer"} | set(SP.CATEGORIES) - {"accounts_full"}


def test_one_trade_per_account_per_day_and_five_distinct_accounts():
    day = flat_day()
    marks = tuple(range(1000, 1080, 10))                      # eight offers, each resolved a minute after its fill
    for m in marks:
        spike(day, m + 1)
    h = one_day(day)
    open_ = pack(h, marks, accounts=None)
    assert [t.fill_slot for t in open_.trades] == list(marks) and all(t.exit_kind == "t" for t in open_.trades)
    capped = pack(h, marks)
    assert [t.fill_slot for t in capped.trades] == list(marks[:5])
    assert reasons(capped) == {m: "accounts_full" for m in marks[5:]}
    routed = SP.route_day(SP.new_router(), capped)
    assert sorted(r.account for r in routed) == list(SP.ACCOUNT_IDS)
    assert SP.idle_split(capped) == {r: 0.0 for r in SP.IDLE_REASONS}


def test_five_minutes_flat_and_one_position_at_a_time():
    day = flat_day()
    spike(day, 1001)                                          # 1000's trade exits at the end of 1001's bar: 1002
    spike(day, 1031)                                          # the 1007 trade waits flat until a spike at 10:31 CT
    spike(day, 1038)                                          # the 1037 trade resolves a minute after its fill
    h = one_day(day)
    p = pack(h, (1000, 1006, 1007, 1020, 1033, 1036, 1037))
    assert [(t.fill_slot, t.exit_slot) for t in p.trades] == [(1000, 1002), (1007, 1032), (1037, 1039)]
    assert reasons(p) == {1006: "gap", 1020: "position", 1033: "gap", 1036: "gap"}
    split = SP.idle_split(p)                                  # 2 idle accounts, 4 untaken: 3 gap and 1 position
    assert split["gap"] == pytest.approx(2 * 3 / 4) and split["position"] == pytest.approx(2 * 1 / 4)
    assert split["no_offer"] == 0.0 and sum(split.values()) == pytest.approx(2.0)


def test_the_news_window_blocks_entries_and_closes_an_open_position():
    rel = 1050
    wins = SP.news_windows([(rel, "test_release")])
    assert [(w.first, w.last, w.kind) for w in wins] == [(rel - 5, rel + 5, "news")]
    day = flat_day()
    h = one_day(day)
    ctx = T.DayContext(0, h.days[0], windows=wins)
    p = pack(h, (rel - 7, rel - 5, rel, rel + 5, rel + 6), ctx=ctx)
    # rel - 7 fills and is open at the window's start: closed there; rel + 6 is the next entry the window allows
    assert reasons(p) == {rel - 5: "refused:news", rel: "refused:news", rel + 5: "refused:news"}
    first, second = p.trades
    assert first.fill_slot == rel - 7 and first.window_flatten and first.exit_kind == "f"
    assert first.exit_slot == rel - 5 + 1                     # the bar stamped at the window's first minute
    assert second.fill_slot == rel + 6
    t = SP.Tally()
    t.add(p, SP.route_day(SP.new_router(), p))
    assert t.flat_window == 1 and t.untaken["news"] == 3


def test_the_1510_flatten_and_the_idle_rule():
    h = one_day(flat_day())
    p = pack(h, (1250,))                                      # never reaches a barrier
    (tr,) = p.trades
    assert tr.exit_kind == "f" and not tr.window_flatten and tr.exit_slot <= T.JOURNEY.walk_end
    t = SP.Tally()
    t.add(p, SP.route_day(SP.new_router(), p))
    m = SP.measures(t)
    assert m["flatten_1510_share"] == 1.0 and m["trades_per_day"] == 1.0 and m["idle_share"] == pytest.approx(0.8)
    assert m["idle_no_offer_share"] == pytest.approx(0.8)
    assert m["median_bracket_min"] == float(tr.exit_slot - tr.fill_slot)
    none = pack(h, ())
    assert SP.idle_split(none)["no_offer"] == 5.0
    # 5 idle accounts and 7 groups refused: the 5 shared in proportion, nothing left for `no_offer`
    fake = SP.DayPack("2021-03-03", 0, untaken=[(None, "refused:closed")] * 4 + [(None, "position")] * 3, groups=7)
    s = SP.idle_split(fake)
    assert s["closed"] == pytest.approx(5 * 4 / 7) and s["position"] == pytest.approx(5 * 3 / 7)
    assert s["no_offer"] == 0.0


# ------------------------------------------------------------------------------------------------ the operator's ruling


def test_the_tier1_window_is_read_from_the_record():
    """Through `tier1_window.load` (Q-284): the minutes and the five events by the record's own names."""
    t1 = SP.tier1_bounds()
    assert (t1["before"], t1["after"]) == (SP.NEWS_BEFORE, SP.NEWS_AFTER) == (5, 5)
    assert (t1["cpi_nfp_ppi"], t1["fomc_decision"], t1["fomc_press"]) == (W.slot(7, 30), W.slot(13, 0),
                                                                         W.slot(13, 30))
    assert t1["key"] == "tier1_news_window_bounds" and "13613539" in t1["article"]
    w = TW.load()
    assert (t1["status"], t1["adopted_by"], t1["article"]) == (w.status, str(w.adopted_by), w.article_id)
    assert set(SP.TIER1_EVENTS.values()) <= {ev.name for ev in w.events}
    fomc, bls = date(2021, 3, 17), date(2021, 3, 10)
    cal = SP.operator_calendar(bls=[bls], gdp=[], minutes=[], fomc=[fomc], tier1=t1)
    got = {(w.first, w.last, w.kind) for w in cal.windows_on(fomc)}
    assert got == {(W.slot(12, 55), W.slot(13, 5), "news"), (W.slot(13, 25), W.slot(13, 35), "news")}
    assert {(w.first, w.last) for w in cal.windows_on(bls)} == {(W.slot(7, 25), W.slot(7, 35))}
    lib = SP.news_calendar(bls=[bls], gdp=[], minutes=[])
    assert lib.windows_on(fomc) == () and {(w.first, w.last) for w in lib.windows_on(bls)} == {(W.slot(7, 25),
                                                                                               W.slot(7, 35))}


@pytest.mark.parametrize("name", sorted(SP.TIER1_EVENTS.values()))
def test_a_tier1_event_missing_from_the_record_refuses(name):
    """The planted-defect control: drop one event from a copy of the record entry -- the loader still loads it (each
    event is checked against the quote, not the list's completeness), and `tier1_bounds` refuses."""
    e = copy.deepcopy(FT.record_entry(SP.TIER1_KEY))
    assert SP.tier1_bounds(e)["cpi_nfp_ppi"] == W.slot(7, 30)          # the unplanted copy loads
    e["value"]["events"] = [ev for ev in e["value"]["events"] if ev["name"] != name]
    assert name not in {ev.name for ev in TW.load(e).events}
    with pytest.raises(SP.SupplyRefused, match="has no event"):
        SP.tier1_bounds(e)


def test_a_tier1_entry_citing_another_article_refuses():
    e = copy.deepcopy(FT.record_entry(SP.TIER1_KEY))
    e["article_id"] = "18515544"
    with pytest.raises(SP.SupplyRefused, match="no longer cites"):
        SP.tier1_bounds(e)


def test_an_fomc_day_trades_outside_its_windows_under_the_operators_ruling():
    """Operator: the statement day is not out whole; only its +-5 windows refuse. Library: the whole day is out.
    Catches the FOMC whole-day exclusion left on under the operator's reading (the planted defect)."""
    day = flat_day()
    for m in (1100, 1190, 1240):
        spike(day, m + 1)
    h = one_day(day, "2021-03-17")
    t1 = SP.tier1_bounds()
    wins = SP.operator_calendar(bls=[], gdp=[], minutes=[], fomc=[date(2021, 3, 17)], tier1=t1).windows_on(
        "2021-03-17")
    ctx = T.DayContext(0, h.days[0], fomc=True, windows=wins)
    marks = (1100, 1190, 1195, 1200, 1205, 1230, 1240)
    op = pack(h, marks, ctx=ctx, reading="operator")
    assert [t.fill_slot for t in op.trades] == [1100, 1190, 1240]
    assert reasons(op) == {1195: "refused:news", 1200: "refused:news", 1205: "refused:news", 1230: "refused:news"}
    lib = pack(h, marks, ctx=T.DayContext(0, h.days[0], fomc=True), reading="library")
    assert lib.trades == [] and set(reasons(lib).values()) == {"refused:fomc"}
    assert SP.idle_split(lib)["day_out"] == 5.0


def test_a_bls_day_and_the_closed_window_under_each_reading():
    """A BLS day: an entry at 07:00 CT and one at 08:40 CT (inside the library's closed window) are taken under the
    operator's ruling and refused under the library's (`bls`, `closed`); 07:30 +-5 is refused under both."""
    day = flat_day()
    for m in (W.slot(7, 0), W.slot(8, 40)):
        spike(day, m + 1)
    h = one_day(day, "2021-03-10")
    t1 = SP.tier1_bounds()
    wins = SP.operator_calendar(bls=[date(2021, 3, 10)], gdp=[], minutes=[], fomc=[], tier1=t1).windows_on(
        "2021-03-10")
    ctx = T.DayContext(0, h.days[0], bls=True, windows=wins)
    marks = (W.slot(7, 0), W.slot(7, 30), W.slot(8, 40))
    op = pack(h, marks, ctx=ctx, reading="operator", schedule="all_five")
    assert [t.fill_slot for t in op.trades] == [W.slot(7, 0), W.slot(8, 40)]
    assert reasons(op) == {W.slot(7, 30): "refused:news"}
    lib = pack(h, marks, ctx=ctx, reading="library", schedule="all_five")
    assert lib.trades == []
    assert reasons(lib) == {W.slot(7, 0): "refused:bls", W.slot(7, 30): "refused:bls", W.slot(8, 40): "refused:closed"}


def test_a_position_open_at_a_windows_start_is_held_under_the_operators_ruling():
    rel = 1050
    wins = SP.news_windows([(rel, "test_release")])
    day = flat_day()
    spike(day, rel + 40)                                      # the target is reached well after the window
    h = one_day(day)
    ctx = T.DayContext(0, h.days[0], windows=wins)
    op = pack(h, (rel - 7, rel, rel + 30), ctx=ctx, reading="operator")
    (held,) = op.trades                                       # held through the window: busy past rel + 30
    assert held.fill_slot == rel - 7 and not held.window_flatten and held.exit_kind == "t"
    assert held.exit_slot == rel + 41
    assert reasons(op) == {rel: "refused:news", rel + 30: "position"}
    lib = pack(h, (rel - 7, rel, rel + 30), ctx=ctx, reading="library")
    assert lib.trades[0].window_flatten and lib.trades[0].exit_slot == rel - 5 + 1
    assert [t.fill_slot for t in lib.trades] == [rel - 7, rel + 30]
    # the minute before a window: the library cancels the order there (it never opens on the bar it would flatten
    # on); the operator's ruling restricts entries inside the window only, so it fills
    assert pack(h, (rel - 6,), ctx=ctx, reading="operator").trades[0].fill_slot == rel - 6
    assert pack(h, (rel - 6,), ctx=ctx, reading="library").trades == []


def test_longest_waiting_routes_across_days():
    day = flat_day()
    for m in (1000, 1010, 1020, 1030, 1040):
        spike(day, m + 1)
    h = T.History.from_arrays(["2021-03-03", "2021-03-04"], ["NQH1"] * 2, *[np.stack([x, x]) for x in day])
    router = SP.new_router()
    d1 = pack(h, (1000, 1010), i=0)
    r1 = SP.route_day(router, d1)
    d2 = pack(h, (1000, 1010, 1020), i=1)
    r2 = SP.route_day(router, d2)
    assert [r.account for r in r1] == ["acct1", "acct2"]
    assert [r.account for r in r2] == ["acct3", "acct4", "acct5"]      # never used first, in account order


# ------------------------------------------------------------------------------------------------ the identity


def _decisions_of_schedule(s: C.DaySchedule) -> dict:
    out = {(t.decision, t.tag): ("trade", t.fill_slot, t.exit_slot, t.exit_kind, t.side, t.gross_ticks, t.busy_until)
           for t in s.trades}
    out.update({(o.decision, o.tag): ("skip", r) for o, r in s.skipped})
    out.update({(o.decision, o.tag): ("unfilled", r) for o, r in s.unfilled})
    out.update({(o.decision, o.tag): ("refused", r) for o, r in s.refused})
    return out


def _decisions_of_pack(p: SP.DayPack) -> dict:
    out = {(t.decision, t.tag): ("trade", t.fill_slot, t.exit_slot, t.exit_kind, t.side, t.gross_ticks, t.busy_until)
           for t in p.trades}
    for g, r in p.untaken:
        kind = r.split(":", 1)[0] if r.startswith(("refused:", "unfilled:")) else "skip"
        out[(g.offers[0].decision, g.offers[0].tag)] = (kind, r.split(":", 1)[1] if kind != "skip" else r)
    return out


def test_the_packing_is_schedule_days_chain_under_the_coin(hist):
    """Identity: with the coin's side and no cap, the probe's packing is `components.schedule_day` decision for
    decision on synthetic days with a news window; with the cap at 5, the first five trades. Positive control: on a
    day of more than five trades the capped packing differs from the uncapped chain."""
    trig = T.P14Breakout(latency=5)
    coin = lambda source, offer: T.coin_side(UNIT, offer)     # noqa: E731
    wins = (T.Window(1000, 1010, "news", "test"),)
    compared = more_than_five = 0
    for i in range(1, len(hist)):
        d = date.fromisoformat(hist.days[i])
        b = C.session_bounds(d)["ny"]
        design = C.Design("topstep", (C.Component("brk", "ny", b[0], 1328, trig, 60, 1.5),), day=d)
        ctx = T.DayContext(i, hist.days[i], windows=wins)
        ref = C.schedule_day(design, hist, i, ctx, UNIT)
        groups = SP.day_groups(hist, i, {"p14": trig}, {"p14": ctx}, C.session_windows_of(d),
                               {s: (60, "") for s in SP.S1_SESSION}, schedule="ny_am_pm", mix="p14")
        mine = SP.pack_day(groups, hist, i, {"p14": ctx}, 1.5, side_of=coin, accounts=None, day_ctx=ctx)
        assert _decisions_of_pack(mine) == _decisions_of_schedule(ref), hist.days[i]
        capped = SP.pack_day(groups, hist, i, {"p14": ctx}, 1.5, side_of=coin, day_ctx=ctx)
        key = lambda t: (t.decision, t.fill_slot, t.exit_slot, t.side, t.gross_ticks)   # noqa: E731
        assert [key(t) for t in capped.trades] == [key(t) for t in ref.trades[:5]]
        if len(ref.trades) > 5:
            more_than_five += 1
            assert [key(t) for t in capped.trades] != [key(t) for t in ref.trades]
            assert any(r == "accounts_full" for _, r in capped.untaken)
        compared += len(ref.trades) + len(ref.skipped) + len(ref.refused)
    assert compared > 100
    assert more_than_five > 0


# ------------------------------------------------------------------------------------------------ the held-out years


def test_the_held_out_years_are_refused():
    assert SP.check_span("2020-01-02", "2023-12-29") == (date(2020, 1, 2), date(2023, 12, 29))
    for s, e in (("2020-01-02", "2024-01-02"), ("2024-01-02", "2024-03-01"), ("2023-06-01", "2026-07-17")):
        with pytest.raises(SP.HeldOutRefused):
            SP.check_span(s, e)
    with pytest.raises(SP.SupplyRefused):
        SP.check_span("2019-12-31", "2020-03-01")
    SP.check_days(["2020-01-02", "2023-12-29"])
    with pytest.raises(SP.HeldOutRefused):
        SP.check_days(["2023-12-29", "2024-01-02"])
    late = T.History.from_arrays(["2023-12-29", "2024-01-02"], ["NQH4"] * 2, *[np.stack([x, x]) for x in flat_day()])
    called = []
    with pytest.raises(SP.HeldOutRefused):
        SP.probe(late, trigs=SP.triggers(), contexts_of=lambda i: called.append(i),
                 sessions_of=lambda i: called.append(i), stops_of=lambda i: called.append(i))
    assert called == []                                       # refused before any day is touched


def test_the_script_refuses_a_held_out_span_before_reading(tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    for args in (["--end", "2024-01-02"], ["--start", "2024-01-02", "--end", "2024-02-01"]):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "supply_probe.py"), *args, "--results-dir",
                            str(tmp_path)], cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=300)
        assert r.returncode == 2 and "REFUSED" in r.stdout and "held-out" in r.stdout, (r.stdout, r.stderr)
        assert "read " not in r.stdout and not list(tmp_path.iterdir())


# ------------------------------------------------------------------------------------------------ look-ahead


def shifted(h: T.History, i: int, t: int, mode: str, seed: np.random.SeedSequence) -> T.History:
    """Every bar of day i stamped at or after slot t, and every bar of every later day, replaced by a seeded walk at
    another level (`replace`) or deleted (`delete`, keeping day i's bars from the walk's end on, so the day still ends
    where it did -- `tests/test_components.py`'s convention)."""
    arrs = [x.copy() for x in (h.o, h.h, h.l, h.c)]
    mask = np.zeros(arrs[0].shape, dtype=bool)
    mask[i, t + 1:] = True
    mask[i + 1:, 1:] = True
    mask &= ~np.isnan(arrs[0])
    if mode == "delete":
        mask[i, W.FLAT_ENTRY:] = False
        for a in arrs:
            a[mask] = np.nan
    else:
        rng = np.random.default_rng(seed)
        k = int(mask.sum())
        walk = 13000.0 + TK * (rng.integers(-1600, 1600) + np.cumsum(rng.integers(-12, 13, k)))
        wid = TK * rng.integers(0, 30, (k, 2))
        o = walk + TK * rng.integers(-8, 9, k)
        arrs[0][mask], arrs[3][mask] = o, walk
        arrs[1][mask] = np.maximum(o, walk) + wid[:, 0]
        arrs[2][mask] = np.minimum(o, walk) - wid[:, 1]
    return T.History(h.days, h.contract, *arrs)


def offer_keys(trig, h, i, ctx, side_rule) -> dict:
    out = {}
    for o in trig.offers(h, i, ctx):
        side = TS.trigger_side(trig, side_rule, o).side if not o.void else 0
        out[(o.decision, o.sub, o.tag)] = (o.alert, o.live, o.level if o.level == o.level else None, side, o.void)
    return out


def test_every_offer_reads_only_bars_closed_by_its_alert(hist):
    trigs = SP.triggers()
    n = 0
    for i in range(1, 7):
        ctx = T.DayContext(i, hist.days[i])
        for src, trig in trigs.items():
            rule = SP.side_rule(trig, src)
            base = offer_keys(trig, hist, i, ctx, rule)
            assert base, (src, hist.days[i])
            for c, t in enumerate(sorted({v[0] for v in base.values()})):
                got = offer_keys(trig, shifted(hist, i, t, "replace", np.random.SeedSequence(SEED_SHIFT,
                                                                                             spawn_key=(i, c))),
                                 i, ctx, rule)
                for k, v in base.items():
                    if v[0] <= t:
                        n += 1
                        assert got.get(k) == v, (src, hist.days[i], t, k)
    assert n > 100


def test_the_trailing_range_reads_earlier_days_only():
    rng = np.random.default_rng(np.random.SeedSequence(SEED_SHIFT, spawn_key=(999, 0)))
    vals = rng.uniform(50, 300, 60)
    ok = rng.uniform(0, 1, 60) > 0.1
    base = S1R.trailing_ranges(vals, ok)
    assert np.isfinite(base).sum() > 20
    for d in (25, 40, 59):
        v2 = vals.copy()
        v2[d:] = rng.uniform(1000, 2000, len(v2) - d)
        got = S1R.trailing_ranges(v2, ok)
        assert np.array_equal(got[: d + 1], base[: d + 1], equal_nan=True)
    v3 = vals.copy()
    v3[30] = 1e6                                              # a positive control: an earlier day moves day 31's mean
    assert S1R.trailing_ranges(v3, ok)[31] != base[31]


def pack_decisions(h, i, ctx, trigs, mix="p14_rl3", reading="library") -> dict:
    d = date.fromisoformat(h.days[i])
    if reading == "operator":
        ctx = SP.operator_context(ctx, ctx.windows)
    groups = SP.day_groups(h, i, trigs, {s: ctx for s in trigs}, C.session_windows_of(d),
                           {s: (60, "") for s in SP.S1_SESSION}, schedule="all_five", mix=mix)
    p = SP.pack_day(groups, h, i, {s: ctx for s in trigs}, 1.0, side_of=SP.trigger_side_of(trigs), day_ctx=ctx,
                    reading=reading)
    moment = {(g.offers[0].source, g.offers[0].decision): g.live for g in groups}
    out = {}                                                  # keyed by group (source, decision), at its live minute
    for t in p.trades:
        out[(t.source, t.decision)] = (moment[(t.source, t.decision)], "placed")
    for g, r in p.untaken:
        o = g.offers[0]
        out[(o.source, o.decision)] = (int(o.live), "placed" if r.startswith("unfilled") else r)
    return out


@pytest.mark.parametrize("reading", SP.READINGS)
def test_every_packing_decision_is_shift_invariant(hist, reading):
    """M-5's test on the probe, under each news reading: placed, or why not, never depends on bars from the decision's
    live minute on -- with P-14 in every session and RL3's tickets in NY AM, news windows (one inside RL3's working
    stretch, so a ticket is cancelled and re-written, and under the operator's reading a position held through it),
    a BLS day, the cap at five."""
    trigs = SP.triggers()
    wins = SP.news_windows([(W.slot(7, 30), "t1"), (W.slot(10, 40), "t2")])
    key = {"library": 100, "operator": 200}[reading]
    total = 0
    full = placed = 0
    for i in range(1, 6):
        ctx = T.DayContext(i, hist.days[i], windows=wins, bls=(i == 3))
        base = pack_decisions(hist, i, ctx, trigs, reading=reading)
        full += sum(1 for _, v in base.values() if v == "accounts_full")
        placed += sum(1 for _, v in base.values() if v == "placed")
        for c, t in enumerate(sorted({m for m, _ in base.values()})):
            for mode in ("replace", "delete"):
                seed = np.random.SeedSequence(SEED_SHIFT, spawn_key=(key + i, c))
                got = pack_decisions(shifted(hist, i, t, mode, seed), i, ctx, trigs, reading=reading)
                for k, (m, v) in base.items():
                    if m <= t:
                        total += 1
                        assert got.get(k) == (m, v), (mode, hist.days[i], t, k, (m, v), got.get(k))
    assert total > 500 and placed > 0 and full > 0


# ------------------------------------------------------------------------------------------------ the script's wiring

DRIVER = r'''
import hashlib, json, sys, importlib.util
from datetime import date
from pathlib import Path
import pandas as pd
root, out = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("supply_probe_script", root / "scripts" / "supply_probe.py")
script = importlib.util.module_from_spec(spec); spec.loader.exec_module(script)
from extended import day_calendar as DC, lever_space as LS, s1_range as S1R, supply_probe as SP, synthetic_bars as sb
from extended import triggers as T, calendar_bea_gdp as GDP, calendar_fomc_minutes as FM, price_levels as PL
from extended import results as XR
cal = DC.load_sources()
bars = sb.generate(sb.Spec(date(2021, 1, 4), date(2021, 3, 31), seed=int(sys.argv[3])))
bars = bars[bars["day"].map(lambda d: date.fromisoformat(d) in cal._index)]
hist = T.History.from_bars(bars)
kinds = {d: "n" for d in hist.days}
caps = LS.stop_caps()
rows = [{"section": "days", "session": s, "count_kind": "population", "count": 100} for s in S1R.SESSIONS]
rows += [{"section": "range_k", "session": s, "share": S1R.SHARE, "k_lo": 0.1, "k_hi": 0.3, "contiguous": True}
         for s in S1R.SESSIONS]
s1 = out / "s1_range.csv"
pd.DataFrame(rows, columns=list(S1R.COLUMNS)).to_csv(s1, index=False)
raw = s1.read_bytes()
man = {"git_commit": "0" * 40, "git_dirty": False, "script": S1R.SCRIPT, "sha256": hashlib.sha256(raw).hexdigest(),
       "provenance": {"clean_run": {"name": "stand-in"}},
       "parameters": S1R.manifest_parameters(caps, identities={"q121": "HELD", "a1_days": "HELD"},
                                             span=(S1R.SEARCH_START, S1R.SEARCH_END))}
Path(str(s1) + ".manifest.json").write_text(json.dumps(man), encoding="utf-8")
S1R.PINNED_SHA256 = man["sha256"]                 # the stand-in's own pin (tests/test_s1_range.py's convention)
news = SP.news_calendar(bls=cal.bls, gdp=GDP.read_calendar(), minutes=FM.read_calendar())
op = SP.operator_calendar(bls=cal.bls, gdp=GDP.read_calendar(), minutes=FM.read_calendar(), fomc=cal.fomc,
                          tier1=SP.tier1_bounds())
fns, k, extra = script.build(hist, kinds=kinds, cal=cal, s1_path=s1, news=news, operator_news=op)
assert fns["operator_windows_of"] is not None
assert k == {s: 0.2 for s in S1R.SESSIONS}, k
got, checks = SP.probe(hist, **fns)
frame = pd.DataFrame(got, columns=list(SP.COLUMNS))
res = out / "res"; res.mkdir()
paths = XR.write_result(frame, SP.RESULT, script=SP.SCRIPT, seed=None, require_seed=False, parameters=checks,
                        results_dir=res, exploratory=True, variant_count=len(SP.configs()), description="wiring test")
findings = PL.scan_path(paths[0], schema=False)
by_rule = {r: float(frame.loc[(frame.period == "all") & (frame.measure == "trades_per_day") & (frame.news_rule == r),
                               "value"].sum()) for r in SP.READINGS}
print(json.dumps({"rows": len(frame), "checks": checks, "findings": [str(f) for f in findings], "by_rule": by_rule,
                  "trades": float(frame.loc[(frame.period == "all") & (frame.measure == "trades_per_day"),
                                            "value"].sum()),
                  "aside": float(frame.loc[(frame.period == "all") & (frame.measure == "untaken_stand_aside_per_day"),
                                           "value"].sum())}))
'''


@pytest.mark.skipif(not __import__("extended.day_calendar", fromlist=["MANIFEST"]).MANIFEST.is_file(),
                    reason="the bar store's manifest (metadata the void calendar reads) is absent: a data-less tree")
def test_the_scripts_wiring_on_synthetic_bars_and_the_real_calendar(tmp_path):
    """The script's `build` -- S1's loader (a stand-in file under its own pin), the trailing range, the stops at the
    caps alone, each day's contexts from the void calendar with the news windows, the sessions -- through `probe` and
    `write_result` into a temporary folder, in a process of its own (the script puts the vendored tree on the path):
    the rows are every configuration's, trades are made, the first 20 days stand aside (no trailing range), and the
    licence guard finds nothing in the file. Seed 20261281 (this file's series). It reads the bar store's manifest
    (metadata, never a bar) through `day_calendar.load_sources`, so it is skipped in a tree without the data."""
    drv = tmp_path / "driver.py"
    drv.write_text(DRIVER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run([sys.executable, str(drv), str(ROOT), str(tmp_path), str(SEED_SERIES)], cwd=str(ROOT), env=env,
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, (r.stdout[-2000:], r.stderr[-3000:])
    import json
    got = json.loads(r.stdout.strip().splitlines()[-1])
    per = {r: sum(1 for c in SP.configs() if c[3] == r) for r in SP.READINGS}
    assert got["rows"] == 2 * (per["library"] * len(SP.MEASURES)                 # one year and the whole span
                               + per["operator"] * (len(SP.MEASURES) - len(SP.LIBRARY_ONLY)))
    assert all(v > 0 for v in got["by_rule"].values())
    assert got["findings"] == [] and got["trades"] > 0 and got["aside"] > 0
    assert got["checks"]["trades_routed"] > 0

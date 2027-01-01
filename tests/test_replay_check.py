"""The separate replay (`extended/replay_sim.py`) and its comparison (`extended/replay_compare.py`): every rule by hand on
made-up prices, every planted fault found on a made-up world, the vendored classes in a child process. No market data."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from extended import replay_compare as C, replay_sim as S

ROOT = Path(__file__).resolve().parents[1]
FINALISTS = ROOT / "config" / "replay_finalists_lucid_v1.json"
PLANS = C.load_plans(FINALISTS)
D17, PLAIN = PLANS["D17"].first
MIX, LIMITED = PLANS["mix"].first
HABIT = S.Conduct()
P0 = 40_000                                                            # the made-up price, in ticks


def hm(h, m=0):
    return h * 60 + m


# ------------------------------------------------------------------------------------------------------- made-up worlds
def flat(**at):
    """One day's bars at P0, 09:30 to 16:59; `at` is minute -> (high, low, close) in ticks over P0."""
    m = np.arange(hm(9, 30), hm(17))
    o, h, lo, c = (np.full(len(m), P0) for _ in range(4))
    for k, (a, b, z) in at.items():
        i = int(k[1:]) - hm(9, 30)
        h[i], lo[i], c[i] = P0 + a, P0 + b, P0 + z
    return m, o, h, lo, c


def one_day(bars, releases=(), end=hm(16, 45), c=HABIT, clocks=(90, 120, 240, S.NEVER)):
    return S.build_table([S.Session("2020-03-02", end, tuple(releases))], {"2020-03-02": bars}, c, clocks, 61, 126)


def world(sessions=300, seed=11):
    """A random walk with some news, short, shut and damaged days: what makes every rule show in a few users' years."""
    g = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(7,)))
    days = np.arange(np.datetime64("2020-01-02"), np.datetime64("2023-12-29"), np.timedelta64(4, "D"))[:sessions].astype(str).tolist()
    bars, out = {}, []
    for i, d in enumerate(days):
        m = np.arange(hm(9, 30), hm(17))
        step = np.rint(g.normal(0, 22, (len(m), 3))).astype(np.int64).cumsum(axis=1)
        o = P0 + np.concatenate([[0], step[:-1, 2].cumsum()])
        path = o[:, None] + step
        bars[d] = (m, o, np.maximum(path.max(1), o), np.minimum(path.min(1), o), path[:, 2])
        news = {0: (hm(14), hm(14, 30)), 1: (hm(10),), 2: (hm(8, 30),), 3: (hm(10, 30), hm(11))}.get(i % 6, ())
        out.append((d, hm(12, 55) if i % 25 == 24 else None, news, i % 40 == 39, i % 6 == 3))
    return bars, out


def table(w, plans):
    c = plans[0].conduct
    ss = [S.Session(d, min(c.day_end, c.day_end if short is None else short + 5 - c.short_day_before),
                    tuple(news if not oil else c.oil_hours), shut) for d, short, news, shut, oil in w[1]]
    br = [b for p in plans for x in (p.first, p.then) if x for b in (x[0].evaluation, x[0].days_only, x[0].big, x[0].small, x[0].catch_up)]
    return S.build_table(ss, w[0], c, sorted({S.NEVER if b.minutes is None else b.minutes for b in br}),
                         max(b.stop for b in br) + 1, max(b.target for b in br) + 1)


@pytest.fixture(scope="module")
def made():
    w = world()
    tab = table(w, list(PLANS.values()))
    coins = np.random.default_rng(np.random.SeedSequence(11, spawn_key=(8,))).random((6, 252, 5, 2))
    years = {(n, u): S.simulate(tab, p, 8 * u, coins[u], books=True) for n, p in PLANS.items() for u in range(6)}
    return w, tab, coins, years


# ---------------------------------------------------------------------------------------- when a trade may open and close
def test_the_quarter_hours_of_a_plain_day():
    m = S.entry_marks(S.Session("2020-03-02", hm(16, 45), ()), HABIT)
    assert m[0] == hm(9, 30) and m[-1] == hm(14, 45) and len(m) == 22


def test_no_entry_an_hour_before_or_half_an_hour_after_news():
    m = S.entry_marks(S.Session("2020-03-02", hm(16, 45), (hm(14),)), HABIT)
    assert hm(12, 45) in m and not {hm(13), hm(13, 45), hm(14), hm(14, 15), hm(14, 30)} & set(m) and hm(14, 45) in m


def test_a_short_day_and_a_shut_day():
    assert S.entry_marks(S.Session("2020-11-27", hm(12, 55), ()), HABIT)[-1] == hm(10, 45)
    assert S.entry_marks(S.Session("2020-11-27", hm(16, 45), (), True), HABIT) == []


def test_closed_two_minutes_before_the_next_release_or_at_the_days_end():
    s = S.Session("2020-03-02", hm(16, 45), (hm(10), hm(14)))
    assert S.close_moment(s, hm(11), HABIT) == (hm(13, 58), "news")
    assert S.close_moment(s, hm(14, 45), HABIT) == (hm(16, 45), "end")


def test_the_calendar_reads_halves_oil_hours_and_damaged_days(tmp_path):
    files = {"vendor/stage2/data/releases_bls_0830_2009_2025.csv": "date,time_et\n2020-03-06,08:30 AM\n",
             "vendor/stage2/config/sources/fomc_statements_2020_2024q1.csv":
                 "meeting,date,release_line,press_conference\nJan,2020-01-29,For release at 2:00 p.m. EST,1\n"
                 "Mar (unscheduled),2020-03-03,For release at 10:00 a.m. EST,0\n",
             "config/calendar_fomc_minutes.csv": "release_date,time_et\n2020-02-19,14:00\n",
             "config/calendar_eia_releases.csv": "release_date,time_et\n2020-03-04,\n",
             "config/calendar_ism_releases.csv": "release_date,time_et\n2020-03-05,\n",
             "config/calendar_early_closes.csv": "date,kind,close_ct\n2020-11-27,half,12:15\n2020-03-16,data_defect_candidate,\n"}
    for k, v in files.items():
        (tmp_path / k).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / k).write_text("# a comment\n" + v, encoding="utf-8")
    days = ["2020-01-29", "2020-02-19", "2020-03-03", "2020-03-04", "2020-03-05", "2020-03-06", "2020-03-16", "2020-11-27"]
    s = {x.day: x for x in S.calendar(tmp_path, HABIT, days)}
    assert s["2020-01-29"].releases == (hm(14), hm(14, 30)) and s["2020-02-19"].releases == (hm(14),)
    assert s["2020-03-03"].releases == () and s["2020-03-04"].releases == (hm(10, 30), hm(11))
    assert s["2020-03-05"].closed and s["2020-03-16"].closed and not s["2020-03-06"].closed
    assert s["2020-11-27"].end == hm(13, 10) and s["2020-03-06"].end == hm(16, 45)


@pytest.mark.parametrize("day", ["2019-12-31", "2024-01-02", "2025-09-15"])
def test_a_day_outside_the_four_years_is_refused(day):
    with pytest.raises(ValueError, match="outside"):
        S.build_table([S.Session(day, hm(16, 45), ())], {day: flat()}, HABIT, (90,), 61, 126)


# ------------------------------------------------------------------------------------------------------ fills and the end
BR = S.Bracket(1, 0, 10.0, 15.0, 90)


def end(bars, side=1, b=BR, level=None, why="stop", u=0.0, ends="real", **kw):
    tab = one_day(bars, **kw)
    return S.end_of_trade(tab, tab.marks[0][hm(9, 30)] + (side < 0), b, b.stop if level is None else level, why, HABIT, PLAIN, ends, u)


def test_a_target_needs_a_tick_through():
    # bought a tick worse, at +1; the target is 60 ticks on, at +61
    assert end(flat(m580=(61, 0, 0)))[0] == "clock"
    assert end(flat(m580=(62, 0, 0))) == ("target", 11, 15 * 20 - 3.5)


def test_a_stop_is_lost_when_touched_and_fills_two_ticks_worse():
    assert end(flat(m580=(0, -38, 0)))[0] == "clock"
    assert end(flat(m580=(0, -39, 0))) == ("stop", 11, -(10 * 20 + 2 * 5 + 3.5))


def test_a_minute_that_reaches_both_is_lost():
    assert end(flat(m580=(90, -90, 0)))[0] == "stop"


def test_a_short_trade_is_the_mirror():
    assert end(flat(m580=(0, -62, 0)), side=-1)[0] == "target" and end(flat(m580=(39, 0, 0)), side=-1)[0] == "stop"


def test_the_clock_the_news_and_the_days_end_fill_a_tick_worse():
    b = flat(m659=(8, 0, 8))                                            # the last minute before 11:00
    assert end(b) == ("clock", 90, (8 - 1 - 1) * 5 - 3.5)
    late = flat(m717=(4, 0, 4))                                         # 11:57, the last minute before 11:58
    assert end(late, b=replace(BR, minutes=None), releases=(hm(12),)) == ("news", hm(11, 58) - hm(9, 30), (4 - 2) * 5 - 3.5)
    assert end(flat(), b=replace(BR, minutes=None))[:2] == ("end", hm(16, 45) - hm(9, 30))


def test_the_accounts_limit_ends_the_trade_before_its_stop():
    kind, _, result = end(flat(m580=(0, -23, 0)), level=6.0, why="account_limit")
    assert kind == "account_limit" and result == -(6 * 20 + 10 + 3.5)


def test_even_odds_take_what_the_clock_costs():
    bars = flat(m580=(62, 0, 0))
    tab = one_day(bars)
    # of the two sides the bought trade reaches its target; the sold one is closed by the clock at its fill, 1 tick down,
    # and a tick more to close: (-1 + 1) / 1 = 0 for each trade that reached an end
    assert tab.clock_cost(0, 40, 61, 90) == 0.0
    p = (40 - 1 - 0) / (40 + 60 + 1)
    assert end(bars, u=p - 1e-6, ends="fair")[0] == "target" and end(bars, u=p + 1e-6, ends="fair")[0] == "stop"


# --------------------------------------------------------------------------------------------- what the sheets say to trade
def account(design, rules, funded=True, **kw):
    a = S.Account(0, 0, design, rules, 0, funded=funded)
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def test_the_evaluations_targets_and_the_pass():
    a = account(D17, PLAIN, funded=False)
    seen = []
    for _ in range(3):
        role, b = a.order()
        assert role == "evaluation"
        seen.append(b.target)
        a.book(b.win(PLAIN), "target")
        a.evening()
        if len(seen) < 3:
            assert not a.passed()
    assert seen == [23.5, 23.5, 12.0] and a.passed()


def test_a_best_day_over_two_fifths_raises_the_goal():
    a = account(D17, PLAIN, funded=False, balance=3000.0, best=1300.0, traded=5)
    assert a.goal() == 3250.0 and not a.passed()
    a.balance = 3250.0
    assert a.passed()
    a.traded = 2
    assert not a.passed()


@pytest.mark.parametrize("missing, target", [(1, 5), (173, 5), (173.01, 5.5), (2373, 60), (2400, 60)])
def test_d17_catch_up_covers_what_is_missing(missing, target):
    a = account(D17, PLAIN, balance=2500.0 - missing, left=2500.0, payouts=1, wins=5)
    role, b = a.order()
    assert (role, b.target) == (("catch_up", target) if 2500 - missing >= 1000 else ("big", 125))
    assert target >= 60 or b.win(PLAIN, b.target - 0.5) >= missing - 1e-9


def test_the_mix_catch_up_and_its_level():
    a = account(MIX, LIMITED, balance=1381.5, left=1500.0, payouts=1, wins=5)
    assert a.order()[1].target == 5
    assert account(MIX, LIMITED, balance=1249.99).order()[0] == "big" and account(MIX, LIMITED, balance=1250.0).order()[0] == "small"
    assert account(D17, PLAIN, balance=999.99).order()[0] == "big"


def test_catch_up_only_with_five_winning_days_and_nothing_made_since():
    a = account(D17, PLAIN, balance=1500.0, left=1500.0, payouts=1, wins=5)
    assert a.order()[0] == "catch_up"
    for k, v in (("wins", 4), ("payouts", 0), ("balance", 1500.5)):
        assert account(D17, PLAIN, **({"balance": 1500.0, "left": 1500.0, "payouts": 1, "wins": 5} | {k: v})).order()[0] == "small"


def test_the_ladder_of_sizes():
    for ahead, most in ((-500, 2), (0, 2), (999, 2), (1000, 3), (2000, 4)):
        assert account(D17, PLAIN, balance=float(ahead)).most_minis() == most


def test_the_loss_level():
    a = account(D17, PLAIN, balance=-1000.0, floor=-2000.0)
    assert a.loss_level(D17.big) == ((1000 - 7) / 40, "account_limit")
    b = S.Bracket(2, 0, 60.0, 108.0, None)
    assert account(MIX, LIMITED, floor=-2000.0).loss_level(b) == ((1200 - 7) / 40, "day_limit")
    a = account(MIX, LIMITED, balance=-1995.5, floor=-2000.0)
    assert a.loss_level(MIX.big)[0] == 0.0                              # costs alone are over the room: never a gain


# --------------------------------------------------------------------------------------------- the account's evening, payouts
def test_the_loss_limit_follows_the_closed_day_and_stops():
    a = account(D17, PLAIN, floor=-2000.0)
    a.book(1500.0, "target"); a.evening()
    assert a.floor == -500.0
    a.book(-300.0, "stop"); a.evening()
    assert a.floor == -500.0 and not a.lost
    a.book(2000.0, "target"); a.evening()
    assert a.floor == 100.0
    a.book(100.0 - a.balance, "stop")
    assert a.lost                                                       # a limit that is touched is lost


def test_a_payout_half_of_the_balance_at_most_2000_at_least_500():
    ready = dict(wins=5, left=0.0)
    assert account(D17, PLAIN, balance=3000.0, **ready).may_ask() == 1500.0
    assert account(D17, PLAIN, balance=9000.0, **ready).may_ask() == 2000.0
    assert account(D17, PLAIN, balance=999.0, **ready).may_ask() == 0.0 and account(D17, PLAIN, balance=1000.0, **ready).may_ask() == 500.0
    assert account(D17, PLAIN, balance=3000.0, wins=4).may_ask() == 0.0
    assert account(D17, PLAIN, balance=3000.0, wins=5, left=3000.0, payouts=1).may_ask() == 0.0


def test_a_winning_day_is_150_dollars():
    a = account(D17, PLAIN, floor=-2000.0)
    for x in (149.99, 150.0, -10.0):
        a.book(x, "target"); a.evening()
    assert a.wins == 1


def test_the_daily_limit_ends_the_day_or_the_account():
    soft, hard = account(MIX, LIMITED, floor=-2000.0), account(MIX, replace(LIMITED, day_limit_hard=True), floor=-2000.0)
    for a in (soft, hard):
        a.book(-1210.0, "day_limit")
    assert not soft.lost and hard.lost


def winners(plan, days, sessions=60, late=0):
    """Every trade reaches its target (the last place loses for the first `late` days): what the payouts, their waiting days and the last one do is plain to see."""
    def up(d):
        m = np.arange(hm(9, 30), hm(17))
        o = P0 + 40 * np.arange(len(m))
        return m, o, o + 40, o - 1, o + 40
    ds = np.arange(np.datetime64("2020-03-02"), np.datetime64("2020-06-30")).astype(str)[:sessions].tolist()
    p = replace(plan, conduct=replace(plan.conduct, days=days))
    tab = S.build_table([S.Session(d, hm(16, 45), ()) for d in ds], {d: up(d) for d in ds}, p.conduct, (90, 120, 240, S.NEVER), 61, 126)
    coins = np.zeros((days, 5, 2))
    coins[:late, 4, 0] = 0.9                                            # sold into a rise
    return S.simulate(tab, p, 0, coins, books=True), p


def test_an_account_stands_aside_two_days_and_is_paid_nine_tenths():
    y, _ = winners(PLANS["D17"], 20)
    day, slot, acct, _, _, amount = y.event_list("payout")[0]
    mine = [t[0] for t in y.trades if t[2] == acct]
    assert day in mine and not {day + 1, day + 2} & set(mine) and day + 3 in mine
    paid = [e for e in y.event_list("arrived") if e[2] == acct][0]
    assert paid[0] == day + 2 and paid[5] == pytest.approx(0.9 * amount)
    after = next(b for b in y.books if b[0] == day and b[1] == slot)
    assert after[10] == 100.0 and after[11] == 0 and after[12] == 1


def test_the_fifth_payout_waits_for_the_others_then_closes_all():
    y, p = winners(PLANS["D17"], 60, late=10)
    ended = y.event_list("ended", "closed")
    assert y.event_list("held") and ended
    first = ended[0][0]
    per = {}
    for e in y.event_list("payout"):
        if e[0] <= first:
            per[e[2]] = per.get(e[2], 0) + 1
    assert max(per.values()) == 5 and min(per.values()) >= 4            # held until every other account had four
    bought = [e for e in y.event_list("buy") if e[0] == first + 1]
    assert len(bought) == len([e for e in ended if e[0] == first])      # the places are filled the next morning
    alone, _ = winners(replace(p, first=(replace(D17, wait_last=False), PLAIN)), 60, late=10)
    assert not alone.event_list("held")


def test_the_turn_moves_on_and_one_position_at_a_time(made):
    _, _, _, years = made
    y = years["D17", 0]
    first = {}
    for a, b in zip(y.trades, y.trades[1:]):
        first.setdefault(a[0], a[1])
        assert a[0] != b[0] or b[5] >= a[14]
    assert [first[d] for d in range(5)] == [0, 1, 2, 3, 4]


def test_the_switch_keeps_old_accounts_and_replaces_a_lost_evaluation(made):
    _, _, _, years = made
    seen = 0
    for u in range(6):
        y = years["switch", u]
        for day, *_ in y.event_list("switch"):
            assert day and y.cash[day - 1] >= 4500 and y.event_list("arrived")[0][0] < day
            assert all(e[3] == (e[0] >= day) for e in y.event_list("buy"))
            assert all(e[3] == 1 for e in y.event_list("reset") if e[0] >= day)
            seen += sum(e[0] >= day and e[3] == 0 for e in y.trades)
    assert seen                                                         # accounts of the first design ran on


def test_a_size_over_the_ladder_is_refused(made):
    _, tab, coins, _ = made
    with pytest.raises(ValueError, match="over the firm's limit"):
        big = replace(D17, big=replace(D17.big, minis=3))
        S.simulate(tab, replace(PLANS["D17"], first=(big, PLAIN)), 0, coins[0])


# ------------------------------------------------------------------------------------------------------------ the comparison
def test_equal_runs_have_no_difference(made):
    _, tab, coins, years = made
    for (n, u), y in years.items():
        assert C.compare(S.simulate(tab, PLANS[n], 8 * u, coins[u]), y) is None


def test_every_planted_fault_is_found(made):
    w, tab, coins, years = made
    missed = []
    for what, f in C.FAULTS.items():
        t = table(w, [f.change(p) for p in PLANS.values()]) if f.table else tab
        for n, u in [(n, u) for n in (f.only or PLANS) for u in range(6)]:
            try:
                if C.compare(S.simulate(t, f.change(PLANS[n]), 8 * u, coins[u]), years[n, u]) is not None:
                    break
            except ValueError:                                          # a size over the firm's limit
                break
        else:
            missed.append(what)
    assert missed == []


def test_the_first_difference_has_its_day_and_its_rule(made):
    y = made[3]["D17", 0]
    i = 100
    t = list(y.trades[i])
    t[S.TRADE.index("target")] += 0.5
    d = C.compare(y, replace(y, trades=[*y.trades[:i], tuple(t), *y.trades[i + 1:]]))
    assert (d.day, d.slot, d.field) == (t[0], t[1], "target") and "target" in d.rule
    assert C.compare(y, replace(y, trades=y.trades[:-1])).field in ("trade", "entry", "slot")
    cash = y.cash.copy()
    cash[40] += 1
    assert C.compare(y, replace(y, cash=cash)).field == "cash"


def test_an_export_is_read_in_these_words(tmp_path):
    trade = ["user", "day", "slot", "account", "sheet", "role", "entry", "side", "minis", "micros", "stop", "target", "minutes",
             "level", "kind", "exit", "result", "balance", "lost", "race"]
    rows = [[0, 0, 1, 2, 0, 0, 570, 1, 2, 6, 40, 23.5, 240, 40, 0, 600, 1200.0, 1200.0, 0, 1],
            [0, 0, 2, 3, 0, 1, 600, -1, 2, 0, 50, 125, 1440, 50, 4, 1006, 30.0, 30.0, 0, 0]]
    np.savez(tmp_path / "D17_real.npz", trades=np.array(rows, float), events=np.array([[0, 0, -1, -1, 1, 900.0]]),
             coins=np.zeros((1, 1, 5, 2)), cash=np.array([[0.0, 5.0]]), switch_day=np.array([-1]))
    meta = {"starts": [3], "trade": trade, "roles": ["evaluation", "big"], "kinds": ["target", "stop", "same_minute", "news", "end"],
            "events": ["buy", "payout_cleared"],
            "files": {"D17_real.npz": hashlib.sha256((tmp_path / "D17_real.npz").read_bytes()).hexdigest()}}
    (tmp_path / "meta.json").write_text(json.dumps(meta))
    _, years, _, starts = C.years_of_export(tmp_path, "D17", "real")
    a, b = years[0].trades
    assert (a[4], a[13], a[14]) == ("evaluation", "won", 600) and (b[4], b[11], b[13], b[14]) == ("big", 0, "closed", 1005)
    assert years[0].events[0][4:] == ("arrived", 900.0) and years[0].cash.tolist() == [5.0] and starts.tolist() == [3]
    (tmp_path / "meta.json").write_text(json.dumps(meta | {"files": {"D17_real.npz": "0"}}))
    with pytest.raises(ValueError, match="not the file"):
        C.years_of_export(tmp_path, "D17", "real")


# ------------------------------------------------------------------------------------------------------- files and the rules
def leaf(v):
    return {"v": v, "s": "made up"}


def rules_table():
    pay = {k: leaf(None) for k in ("min_days", "buffer", "min_balance", "step", "exclude_request_day", "profit_only", "first_exempt",
                                   "consistency_share", "close_at_request")}
    pay |= {"win_days": leaf(5), "win_day_min": leaf(150), "frac_of_balance": leaf(0.5), "caps": leaf([2000]), "payout_min": leaf(500),
            "require_profit_since": leaf(True), "profit_since_min": leaf(0), "split": leaf(0.9), "floor_after_payout": leaf(100),
            "max_payouts": leaf(5), "close_all_on_final": leaf(True)}
    limit = {"type": leaf("eod"), "amount": leaf(2000), "lock": leaf(100)}
    return {"plan": "made_up", "touch_breaches": leaf(True),
            "eval": {"price": leaf(125), "reset_fee": leaf(123), "target": leaf(3000), "min_days": leaf(3), "contracts": leaf(4),
                     "billing": leaf("one_time"), "min_day_profit": leaf(None), "purchases_per_month": leaf(None),
                     "resets_per_account_per_day": leaf(None), "consistency": {"type": leaf("target_rises"), "share": leaf(0.4)},
                     "loss_limit": limit, "dll": {"amount": leaf(None)}},
            "funded": {"loss_limit": limit, "dll": {"amount": leaf(None)}, "contract_tiers": leaf([[0, 2], [1000, 3], [2000, 4]]),
                       "activation_fee": leaf(0), "payout_fee": leaf(0), "close_on_day_profit": leaf(None),
                       "payout_lag_days": leaf(2), "payout_paths": {"default": pay}},
            "options": {"dll": {"type": leaf("soft"), "amount": leaf(1200), "cap_multiplier": leaf(1), "eval_price": leaf(90), "reset_price": leaf(88)}},
            "costs": {"commission_rt_mini": leaf(3.5), "commission_rt_micro": leaf(1)}}


def test_a_rules_table_is_read_and_an_unplayed_rule_refused():
    assert S.rules_from_table(rules_table(), day_limit=False) == PLAIN
    assert S.rules_from_table(rules_table(), day_limit=True) == LIMITED
    for path, v in ((("eval", "billing"), "monthly"), (("funded", "loss_limit", "type"), "intraday"), (("funded", "payout_fee"), 20),
                    (("funded", "payout_paths", "default", "buffer"), 2000), (("touch_breaches",), False),
                    (("funded", "payout_paths", "default", "caps"), [1000, 2000])):
        t = json.loads(json.dumps(rules_table()))
        x = t
        for p in path[:-1]:
            x = x[p]
        x[path[-1]] = leaf(v)
        with pytest.raises(NotImplementedError):
            S.rules_from_table(t, day_limit=False)


def test_the_finalists_file_says_what_is_open():
    f = json.loads(FINALISTS.read_text(encoding="utf-8"))
    assert [k for k, p in f["plans"].items() if p["approved"]] == ["D17"] and f["years"] == [S.FIRST_DAY, S.LAST_DAY]
    assert PLANS["switch"].then == (D17, PLAIN) and PLANS["switch"].switch_cash == 4500 and len(f["unconfirmed"]) == 5
    assert MIX.evaluation.stop * MIX.evaluation.point + MIX.evaluation.cost(LIMITED) < LIMITED.day_limit


# ------------------------------------------------------------------------------------------------ the vendored classes, apart
CHILD = """
import sys
sys.path.insert(0, {root!r})
from extended import use_vendored_stage2
use_vendored_stage2()
import numpy as np
sys.path.insert(0, {tests!r})
import test_replay_check as T
from extended import replay_compare as C, replay_sim as S
from dataclasses import replace
w = T.world()
for name in ("D17", "switch", "mix"):
    tab = T.table(w, list(T.PLANS.values()))
    coins = np.random.default_rng(np.random.SeedSequence(11, spawn_key=(8,))).random((3, 252, 5, 2))
    n = bad = 0
    for u in range(3):
        a, b = C.tie(S.simulate(tab, T.PLANS[name], 8 * u, coins[u], books=True), T.PLANS[name])
        n += a; bad += len(b)
    print(name, n > 0, bad)
for what in ("the limit after a payout", "five winning days", "half of the balance at most", "the funded limit stops rising",
             "the evaluation's loss limit", "the best day at most 40 % of the goal", "an account ends with its fifth payout"):
    p = C.FAULTS[what].change(T.PLANS["D17"])
    print("fault", any(C.tie(S.simulate(tab, p, 8 * u, coins[u], books=True), p)[1] for u in range(3)))
y, p = T.winners(T.PLANS["D17"], 60, late=10)
print("winners", len(C.tie(y, p)[1]))
"""


def test_the_vendored_account_classes_keep_the_same_books():
    r = subprocess.run([sys.executable, "-c", CHILD.format(root=str(ROOT), tests=str(ROOT / "tests"))], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    assert r.stdout.split("\n")[:3] == ["D17 True 0", "switch True 0", "mix False 0"]
    assert r.stdout.count("fault True") == 7 and "fault False" not in r.stdout and "winners 0" in r.stdout

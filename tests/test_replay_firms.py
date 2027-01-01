"""The replay for every firm (`extended/replay_firms.py`) and its comparison: on Lucid's plans it is `replay_sim`, each rule
Lucid does not have by hand on made-up prices, every planted fault found on a made-up world, Topstep's accounts through
the vendored classes in a child process. No market data."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from dataclasses import fields, replace
from pathlib import Path

import numpy as np
import pytest

from extended import replay_compare as C, replay_firms as F, replay_firms_compare as K, replay_sim as S
from test_replay_check import P0, PLANS as LUCID, hm, leaf, rules_table, table as lucid_table, world

ROOT = Path(__file__).resolve().parents[1]
FILE = K.load(ROOT / "config" / "replay_finalists_firms_v1.json")
PLANS = {firm: K.plans_of(FILE, firm) for firm in FILE["firms"]}
TOP, APEX, TRADEIFY, MFFU, TRADEDAY, TPT, DAYTRADERS = (next(iter(PLANS[n].values())) for n in PLANS)


def day_table(w, plans):
    c = plans[0].conduct
    return F.table_for([S.Session(d, min(c.day_end, c.day_end if short is None else short + 5 - c.short_day_before),
                                  tuple(news if not oil else c.oil_hours), shut) for d, short, news, shut, oil in w[1]], w[0], plans)


def book(p, funded=True, **kw):
    a = F.Book(0, 0, p.design, p.rules, 0, funded)
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def days(a, *results):
    for x in results:
        a.trade(float(x))
        a.evening()
    return a


@pytest.fixture(scope="module")
def made():
    w = world()
    coins = np.random.default_rng(np.random.SeedSequence(12, spawn_key=(9,))).random((6, 252, 5, 2))
    tabs = {firm: day_table(w, list(ps.values())) for firm, ps in PLANS.items()}
    years = {(firm, n, u): F.simulate(tabs[firm], p, 8 * u, coins[u], books=True) for firm, ps in PLANS.items() for n, p in ps.items() for u in range(6)}
    return w, tabs, coins, years


# ------------------------------------------------------------------------------------------------- the same as the first replay
@pytest.mark.parametrize("ends", ["real", "fair"])
@pytest.mark.parametrize("name", ["D17", "mix", "mix_first_written"])
def test_on_lucids_plans_it_is_the_first_replay(made, name, ends):
    w, _, coins, _ = made
    tab = lucid_table(w, list(LUCID.values()))
    d, r = LUCID[name].first
    plan = F.FirmPlan(name, F.FirmDesign(**{f.name: getattr(d, f.name) for f in fields(d)}), F.of_lucid(r))
    for u in range(3):
        a, b = S.simulate(tab, LUCID[name], 8 * u, coins[u], ends=ends, books=True), F.simulate(tab, plan, 8 * u, coins[u], ends=ends, books=True)
        assert C.compare(b, a) is None and a.books == b.books


# --------------------------------------------------------------------------------------------------- one account, rule by rule
def test_the_goal_by_the_best_day_and_the_least_days():
    a = days(book(TOP, False), 1700)
    assert a.goal() == pytest.approx(1700 / 0.55) and days(a, 1300).balance == 3000 and not a.passed()
    assert days(a, 91).passed()
    assert not days(book(TOP, False), 3100).passed()                    # two days at least, and a best day of 55 %


def test_a_day_counts_in_an_evaluation_only_from_its_least_profit():
    p = K._rule(eval_day_min=50.0, eval_min_days=3)(TOP)
    assert days(book(p, False), 49.99, 50, -10).traded == 1


@pytest.mark.parametrize("kind, before, lost", [("ends_day", -1, False), ("ends_account", 500, True), ("ends_account_below_start", 500, True),
                                                ("ends_account_below_start", 1200, False)])
def test_what_a_daily_limit_ends(kind, before, lost):
    p = K._rule(funded_day_limit=1000.0, funded_day_kind=kind)(TPT)
    a = book(p, balance=float(before), floor=-2000.0)
    a.trade(-1003.5)
    assert a.lost is lost
    b = book(p, balance=float(before), floor=-2000.0)
    b.trade(-999.0)
    assert not b.lost


def test_the_daily_limit_is_a_loss_level():
    cost = TPT.design.big.cost(TPT.rules)
    assert book(K._rule(funded_day_limit=300.0)(TPT), balance=900.0).loss_level(TPT.design.big) == ((300 - cost) / 44, "day_limit")


def test_a_size_once_reached_is_kept_or_lost_again():
    for p, most in ((TRADEIFY, 4), (TOP, 2)):
        assert days(book(p), 2500, -1500).most_minis() == most


def test_a_size_over_the_limit_is_cut():
    role, b = book(APEX, balance=2000.0).order()
    small = APEX.design.small
    assert role == "small" and (b.minis, b.micros) == (small.minis, small.micros)
    p = K._rule(tiers=((0.0, 1.5),))(APEX)
    assert (book(p, balance=2000.0).order()[1].minis, book(p, balance=2000.0).order()[1].micros) == (1, 5)


def test_what_may_be_asked_for():
    def ask(p, **kw):
        return book(p, **({"wins": 9, "days": 9, "best": 1.0, "best_ever": 1.0} | kw)).may_ask()
    assert ask(TOP, balance=3000.0) == 1500 and ask(TOP, balance=9000.0) == 2000 and ask(TOP, balance=200.0) == 0
    assert ask(MFFU, balance=2599.0) == 0 and ask(MFFU, balance=2600.0) == 500                      # only what is over the buffer
    assert ask(MFFU, balance=3100.0, left=2600.0, payouts=1) == 0 and ask(MFFU, balance=3101.0, left=2600.0, payouts=1) == 1001
    assert ask(MFFU, balance=3000.0, days=1) == 0                                                   # two traded days
    assert ask(DAYTRADERS, balance=3449.0) == 1400 and ask(DAYTRADERS, balance=2999.0) == 0         # in steps of 50; the sheet's least
    assert ask(DAYTRADERS, balance=3400.0, best=1020.0) == 1400 and ask(DAYTRADERS, balance=3400.0, best=1021.0) == 0
    assert ask(TPT, balance=2000.0) == 0 and ask(TPT, balance=2001.0) == 1


def test_the_best_day_since_the_last_payout_or_of_all_profit():
    a = book(TRADEDAY, wins=5, payouts=1, paid=1500.0, left=1500.0, balance=1900.0, best=300.0, best_ever=1300.0)
    assert a.may_ask() == 950                                           # 1,300 is at most 45 % of 3,400
    assert book(K._rule(best_base="cycle")(TRADEDAY), wins=5, payouts=1, paid=1500.0, left=1500.0, balance=1900.0, best=300.0, best_ever=1300.0).may_ask() == 0
    assert replace_best(a, 1531).may_ask() == 0


def replace_best(a, x):
    a.best_ever = float(x)
    return a


def test_a_request_day_may_not_count():
    p = K._rule(not_request_day=True)(TOP)
    a = days(book(p), *[300] * 5)
    assert a.wins == 5 and a.may_ask() == 0 and days(a, 300).may_ask() == 900
    assert days(book(TOP), *[300] * 5).may_ask() == 750


def test_payouts_that_grow():
    p = K._rule(caps=(1500.0, 2000.0), pay_share=None, buffer=0.0)(APEX)
    got = [book(p, wins=9, days=9, balance=9000.0, payouts=n, best=1.0).may_ask() for n in (0, 1, 7)]
    assert got == [1500, 2000, 2000]


def test_the_fee_on_a_small_payout():
    assert [book(TPT).fee(x) for x in (40.0, 250.0, 250.01)] == [50, 50, 0]


# -------------------------------------------------------------------------------------------------- how a month is counted
def test_three_ways_to_count_a_month():
    d = np.arange(np.datetime64("2021-01-04"), np.datetime64("2021-05-01")).astype(str)
    d = [x for x in d if np.is_busday(x)]
    a, b, c = (F.Month(how, d) for how in ("blocks", "rolling", "calendar"))
    for m in (a, b, c):
        m.at = [18, 18]                                                 # 28 January
    at = {x: [m.free(x, 2) for m in (a, b, c)] for x in (19, 20, 21, 39, 40)}
    assert d[20] == "2021-02-01" and d[39] == "2021-02-26" and d[40] == "2021-03-01"
    assert at == {19: [False, False, False], 20: [False, False, True], 21: [True, False, True], 39: [True, False, True], 40: [True, True, True]}
    assert a.free(18, None) and not a.free(18, 2) and a.free(18, 3)
    with pytest.raises(ValueError):
        F.Month("moon", d)


# ------------------------------------------------------------------------------------------- a user's year, where all is plain
def plain(p, n_days, up=True, ends="real"):
    """Every trade is bought into a steady rise and reaches its target, or (up=False) into a fall and is stopped."""
    def bars():
        m = np.arange(hm(9, 30), hm(17))
        o = P0 + (40 if up else -40) * np.arange(len(m))
        return (m, o, o + 40, o - 1, o + 40) if up else (m, o, o + 1, o - 40, o - 40)
    ds = [str(x) for x in np.arange(np.datetime64("2020-03-02"), np.datetime64("2020-12-30")) if np.is_busday(x)][:n_days]
    p = replace(p, conduct=replace(p.conduct, days=n_days))
    tab = F.table_for([S.Session(d, p.conduct.day_end, ()) for d in ds], {d: bars() for d in ds}, [p])
    return F.simulate(tab, p, 0, np.zeros((n_days, 5, 2)), ends=ends, books=True)


def test_the_monthly_bill_runs_through_a_reset_and_stops_with_the_pass():
    lost = plain(TOP, 50, up=False)
    assert lost.event_list("reset")[0][5] == 49 and not lost.event_list("again")
    assert {e[0] for e in lost.event_list("bill")} == {21, 42} and len(lost.event_list("bill")) == 10
    assert lost.cash[-1] == -49 * (5 + 10 + len(lost.event_list("reset")))
    assert not plain(TOP, 30).event_list("bill")


def test_the_funded_accounts_fee_is_paid_the_morning_after_the_pass():
    y = plain(TOP, 10)
    first, paid = y.event_list("pass")[0], y.event_list("activation")[0]
    assert paid[0] == first[0] + 1 and paid[5] == 149 and y.cash[paid[0]] == -5 * (49 + 149)


def test_a_lost_evaluation_is_bought_again_where_no_reset_is_sold():
    p = K._rule(reset_price=None, monthly=False, buys_a_month=None)(TOP)
    y = plain(p, 30, up=False)
    assert y.event_list("again") and not y.event_list("reset") and {e[5] for e in y.event_list("again", "buy")} == {49.0}


def test_the_purchases_of_a_month_run_out_and_come_back():
    p = K._rule(reset_price=None, monthly=False, buys_a_month=7)(TOP)
    bought = [e[0] for e in plain(p, 60, up=False).event_list("buy", "again")]
    assert [sum(x // 21 == k for x in bought) for k in range(3)] == [7, 7, 7] and bought.count(21) >= 5 - 2
    counted = plain(K._rule(resets_count=True, buys_a_month=7)(TOP), 21, up=False)
    free = plain(K._rule(buys_a_month=7)(TOP), 21, up=False)
    assert len(counted.event_list("buy", "reset")) == 7 < len(free.event_list("buy", "reset"))


def test_new_funded_accounts_wait_for_the_next_month():
    y = plain(K._rule(passes_a_month=2, activation=1.0)(TOP), 30)
    at = [e[0] for e in y.event_list("activation")]
    assert len(y.event_list("pass")) == 5 and len([x for x in at if x < 21]) == 2 and at[2:4] == [21, 21]
    waiting = y.event_list("pass")[-1]
    assert not [t for t in y.trades if t[1] == waiting[1] and waiting[0] < t[0] < 21]               # it does not trade meanwhile


def test_a_payouts_fee_may_take_all_of_it():
    p = replace(TPT, design=replace(TPT.design, big=replace(TPT.design.big, target=47.0, stop=20.0), step_from=1e6, least_ask=0.0))
    asked = plain(p, 12).event_list("payout")
    fee = plain(p, 12).event_list("payout_fee")
    assert [e[5] for e in asked if e[5] <= 250] and {e[5] for e in fee} == {50.0}
    small = [e for e in asked if e[5] * TPT.rules.split <= 50]
    assert len(plain(replace(p, ask_at_a_loss=False), 12).event_list("payout")) < len(asked) if small else True


def test_a_closing_profit_is_refused():
    with pytest.raises(NotImplementedError, match="closes an account"):
        plain(K._rule(day_profit_closes=1000.0)(TOP), 10)


# ------------------------------------------------------------------------------------------------------------ the comparison
def test_every_planted_fault_is_found(made):
    w, tabs, coins, years = made
    missed = {}
    for what, f in K.FAULTS.items():
        who = [(firm, n) for firm, ps in PLANS.items() for n, p in ps.items() if f.has(p)]
        for firm, n in who:
            p = f.change(PLANS[firm][n])
            tab = day_table(w, [p]) if f.table else tabs[firm]
            if any(C.compare(F.simulate(tab, p, 8 * u, coins[u]), years[firm, n, u]) is not None for u in range(6)):
                break
        else:
            missed[what] = who
    # no design has these: a day's least profit in an evaluation, a request day that does not count, a first payout that could
    # come before the profit the later ones need
    assert [k for k, v in missed.items() if not v] == [k for k, f in K.FAULTS.items() if not any(f.has(p) for ps in PLANS.values() for p in ps.values())]
    # Tradeify keeps a size once it is reached, and who has had a payout has nearly always reached it: no made-up user shows the cut
    assert {k: v for k, v in missed.items() if v} == {"a size is cut to the firm's limit": [("Tradeify", "D12")]}


def test_two_words_of_ours_are_one_there(made):
    y = made[3]["Apex", "D37", 0]
    z = K.spelled(y)
    assert {e[4] for e in z.events} & {"again"} == set() and {t[4] for t in z.trades} <= {"evaluation", "big", "small", "catch_up"}
    assert C.compare(z, K.spelled(z)) is None and len(z.trades) == len(y.trades)


def test_an_export_is_read_in_these_words(tmp_path):
    trade = ["user", "day", "slot", "account", "role", "entry", "side", "minis", "micros", "stop", "target", "minutes", "level", "kind", "exit",
             "result", "balance", "lost", "race"]
    rows = [[0, 0, 1, 2, 0, 570, 1, 3, 0, 35, 50.5, 240, 35, 0, 600, 1200.0, 1200.0, 0, 1],
            [0, 0, 2, 3, 1, 780, -1, 2, 0, 60, 36.5, 240, 60, 4, 1020, 30.0, 30.0, 0, 0]]
    words = ["month", "payout_fee", "activation", "payout_request"]
    np.savez(tmp_path / "D37_real.npz", trades=np.array(rows, float), coins=np.zeros((1, 1, 5, 2)), cash=np.array([[0.0, 5.0]]),
             events=np.array([[0, 0, 1, 2, 0, 49.0], [0, 0, 1, 2, 1, 0.0], [0, 0, 1, 2, 2, 0.0], [0, 0, 1, 2, 3, 500.0]]))
    meta = {"starts": [3], "trade": trade, "roles": ["evaluation", "big"], "kinds": ["target", "stop", "same_minute", "news", "end"], "events": words,
            "files": {"D37_real.npz": hashlib.sha256((tmp_path / "D37_real.npz").read_bytes()).hexdigest()}}
    (tmp_path / "meta.json").write_text(json.dumps(meta))
    _, years, _, starts = K.years_of_export(tmp_path, "D37", "real", hm(16, 59))
    a, b = years[0].trades
    assert (a[4], a[13], a[14]) == ("evaluation", "won", 600) and (b[13], b[14]) == ("closed", 1019)      # 17:00 there is free at 16:59
    assert [e[4:] for e in years[0].events] == [("bill", 49.0), ("payout", 500.0)] and starts.tolist() == [3]


def test_an_account_exactly_on_its_limit_is_lost_and_told_apart():
    a = book(TOP, balance=2409.3200000000006, floor=0.0)
    a.trade(-2409.32)
    assert 0 < a.balance < 1e-9 and a.lost
    d = C.Difference(3, 1, "lost_funded", 0.0, None, "")
    row = (3, 1, 7, 0, True, -1.0, True, 0.0, False)
    assert K.by_rounding(S.Year([], [], np.zeros(1), [(*row, a.balance, 0.0, 0, 0)]), d)
    assert not K.by_rounding(S.Year([], [], np.zeros(1), [(*row, 0.01, 0.0, 0, 0)]), d)


def test_what_a_strict_reading_costs():
    x = K.cost(np.array([0.0, 100.0, 200.0]), np.array([0.0, 70.0, 200.0]))
    assert x["users whose year changes"] == 1 and x["typical"] == [100, 70] and x["mean change"] == -10
    for firm, xs in K.STRICT.items():
        for s in xs.values():
            assert any(s.has(p) for p in PLANS[firm].values()) and (s.table or s.change(PLANS[firm]["D1"]) != PLANS[firm]["D1"])


def test_the_holidays_are_the_days_the_stock_market_is_shut():
    h = K.holidays(ROOT / "config" / "calendar_early_closes.csv")
    assert {"2020-11-26", "2021-07-05", "2023-06-19"} <= h and not {"2020-11-27", "2020-12-24", "2020-03-16"} & h


def test_a_release_of_unstated_hour_shuts_the_day_for_these_firms():
    for c, shut in ((TOP.conduct, True), (S.Conduct(), False)):
        a, b = S.calendar(ROOT, c, ["2020-01-22", "2020-01-23"])        # the second has an oil report whose hour no page states
        assert not a.closed and b.closed is shut


def test_days_shut_by_hand_have_no_entry(tmp_path, monkeypatch, made):
    w = made[0]
    d = [x[0] for x in w[1]][:4]
    monkeypatch.setattr(S, "calendar", lambda root, c, ds: [S.Session(x, c.day_end, ()) for x in ds])
    tab = K.day_table(tmp_path, [TOP], w[0], shut={d[1]}, sessions=4)
    assert [bool(m) for m in tab.marks] == [True, False, True, True] and len(tab.sessions) == 4


# ------------------------------------------------------------------------------------------------------- files and the rules
def test_a_rules_file_is_read_and_an_unplayed_rule_refused():
    def full():
        t = json.loads(json.dumps(rules_table()))
        for phase in ("eval", "funded"):
            t[phase]["dll"]["type"] = leaf(None)
        t["eval"]["resets_count_toward_cap"] = leaf(False)
        pay = t["funded"]["payout_paths"]["default"]
        pay |= {"consistency_base": leaf("cycle"), "buffer": leaf(0), "min_days": leaf(0), "min_balance": leaf(0), "step": leaf(0)}
        return t
    got, lucid = F.rules_from_file(full()), F.of_lucid(LUCID["D17"].first[1])
    assert got == lucid
    for path, v in ((("touch_breaches",), False), (("funded", "loss_limit", "type"), "intraday"), (("eval", "billing"), "weekly"),
                    (("eval", "consistency", "type"), "other"), (("funded", "payout_paths", "default", "close_at_request"), True),
                    (("funded", "payout_paths", "default", "profit_only"), True), (("eval", "dll", "type"), "other")):
        t = full()
        x = t
        for p in path[:-1]:
            x = x[p]
        x[path[-1]] = leaf(v)
        with pytest.raises(NotImplementedError):
            F.rules_from_file(t)
    t = full()
    t["funded"]["payout_paths"]["flex"] = t["funded"]["payout_paths"]["default"]
    with pytest.raises(NotImplementedError, match="paths"):
        F.rules_from_file(t)
    assert F.rules_from_file(t, "flex") == lucid


def test_the_finalists_file_names_seven_firms_and_its_open_points():
    assert FILE["years"] == [S.FIRST_DAY, S.LAST_DAY] and len(PLANS) == 7
    for firm, ps in PLANS.items():
        assert len(ps) == 2 and FILE["firms"][firm]["unconfirmed"] and len({p.conduct.day_end for p in ps.values()}) == 1
        for p in ps.values():
            assert p.conduct.accounts in (3, 5) and p.conduct.news_before == 120 and p.design.evaluation.stop <= 50
    assert {n: p.conduct.day_end for n, (p, _) in ((n, tuple(x.values())) for n, x in PLANS.items())} == {
        "Topstep": 970, "Apex": 970, "Tradeify": 970, "MFFU": 970, "TradeDay": 1010, "Take Profit Trader": 1015, "DayTraders": 1019}


# ------------------------------------------------------------------------------------------- Topstep's vendored classes, apart
CHILD = """
import sys
sys.path.insert(0, {root!r})
from extended import use_vendored_stage2
use_vendored_stage2()
sys.path.insert(0, {tests!r})
import numpy as np
import test_replay_firms as T
from extended import replay_firms as F, replay_firms_compare as K
w, ps = T.world(), T.PLANS["Topstep"]
tab = T.day_table(w, list(ps.values()))
coins = np.random.default_rng(np.random.SeedSequence(12, spawn_key=(9,))).random((3, 252, 5, 2))
def tied(p):
    got = [K.tie_topstep(F.simulate(tab, p, 8 * u, coins[u], books=True), p) for u in range(3)]
    return sum(n for n, _ in got), sum(len(b) for _, b in got)
for name, p in ps.items():
    n, bad = tied(p)
    print(name, n > 0, bad, K.topstep_terms_beside(p.rules))
wide = K._sheet(evaluation={{"target": 30.0}})(ps["D1"])                # a day over 55 % of the goal: the goal rises
print("fault", tied(wide)[1] == 0 and tied(K._rule(eval_best_share=0.6)(wide))[1] > 0, "the best day")
print("fault", tied(K._rule(eval_target=2900.0)(ps["D1"]))[1] > 0, "the goal")
for what in ("the evaluation's loss limit", "where the evaluation's limit stops", "the funded loss limit",
             "where the funded limit stops", "the limit after a payout", "the winning days", "what a winning day is", "the share of the balance", "a payout's most"):
    print("fault", tied(K.FAULTS[what].change(ps["D1"]))[1] > 0, what)
print("terms", K.topstep_terms_beside(K._rule(activation=150.0)(ps["D1"]).rules))
"""


def test_topsteps_vendored_account_classes_keep_the_same_books():
    r = subprocess.run([sys.executable, "-c", CHILD.format(root=str(ROOT), tests=str(ROOT / "tests"))], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    assert r.stdout.split("\n")[:2] == ["D1 True 0 []", "D20 True 0 []"], r.stdout
    assert r.stdout.count("fault True") == 11 and "fault False" not in r.stdout and "funded account's fee" in r.stdout, r.stdout


# ------------------------------------------------------------------------------------------------------ the runner, without data
@pytest.fixture()
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import replay_firms_check as R
    return R


def test_the_lock_is_waited_for_and_given_back(runner, monkeypatch):
    calls, taken = [], iter([3, 3, 0])

    def run(cmd, **_):
        calls.append(cmd[2])
        return subprocess.CompletedProcess(cmd, next(taken) if cmd[2] == "take" else 0, "held", "")
    monkeypatch.setattr(runner.subprocess, "run", run)
    monkeypatch.setattr(runner.time, "sleep", lambda s: calls.append(s))
    assert runner.locked("x", 5, lambda: 7) == 7 and calls == ["take", 60, "take", 60, "take", "set-pid", "release"]
    calls.clear()
    monkeypatch.setattr(runner.subprocess, "run", lambda cmd, **_: subprocess.CompletedProcess(cmd, 3, "held", ""))
    assert runner.locked("x", -1, lambda: pytest.fail("ran without the lock")) == 3


@pytest.mark.parametrize("firm", ["Topstep", "DayTraders"])
def test_the_whole_comparison_on_a_made_up_world(runner, monkeypatch, tmp_path, made, firm):
    w, tabs, coins, _ = made
    starts = np.array([0, 8, 16])
    there = {(n, e): {u: K.spelled(F.simulate(tabs[firm], p, int(starts[u]), coins[u], ends=e)) for u in range(3)} for n, p in PLANS[firm].items() for e in ("real", "fair")}
    meta = {"finalists_sha256_lf": FILE["source"]["finalists"]["sha256_lf"], "seed": FILE["firms"][firm]["seed"], "firm": firm, "commit": "x", "dirty": False,
            "practice": True, "against the study": {}, "sessions": [s.day for s in tabs[firm].sessions]}
    (tmp_path / "meta.json").write_text(json.dumps(meta))

    def days_of(root, plans, bars, *, shut=frozenset(), sessions=None):
        part = [(d, short, news, x or d in shut, oil) for d, short, news, x, oil in w[1]][:sessions]
        return day_table((bars, part), plans)
    monkeypatch.setattr(K, "tie_topstep", lambda y, p: (len(y.books), []))            # the vendored classes have their own process, above
    monkeypatch.setattr(K, "topstep_terms_beside", lambda r: [])
    monkeypatch.setattr(S, "read_days", lambda: w[0])
    monkeypatch.setattr(K, "day_table", days_of)
    monkeypatch.setattr(K, "years_of_export", lambda folder, n, e, end: (meta, dict(there[n, e]), coins, starts))
    out = runner.comparison(tmp_path, True, 3, 1)
    assert out["sessions equal"] and [r["users that differ"] for r in out["compared"].values()] == [0] * 4
    assert set(out["strict"]) == {*K.STRICT[firm], *K.FOR_ALL} and all(x["users"] == 3 for v in out["strict"].values() for x in v.values())
    assert ("vendored classes" in out) == (firm == "Topstep")
    hit = [k for k, v in out["found"].items() if any(v.values())]
    assert len(hit) > 0.8 * len(out["found"]) and runner.report(tmp_path, out) == (len(hit) < len(out["found"]))
    there["D1", "fair"][1].cash[200] += 1
    bad = runner.comparison(tmp_path, False, 3, 0)
    assert bad["compared"]["D1, fair"]["users that differ"] == 1 and runner.report(tmp_path, bad) == 1
    (tmp_path / "meta.json").write_text(json.dumps(meta | {"seed": 1}))
    with pytest.raises(SystemExit, match="another seed"):
        runner.comparison(tmp_path, False, 3, 0)

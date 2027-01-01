"""The replay against another program's trades: trade by trade, the first difference named with the rule behind it; one
deliberate fault for each rule; and the same trades through the vendored account classes (stage 6's preparation).

    plans = load_plans(path)                         # config/replay_finalists_*.json
    diffs = compare(year, other)                     # [] or the user's first difference
    for name, fault in FAULTS.items(): ...           # a changed rule, design or habit, which `compare` must find
    tie(year, plan)                                  # CombineAccount and LucidFundedAccount; accounts without a daily limit

`other` is a `Year` too: `years_of_export` makes one of each user's rows in prop-fastlane's export
(research/replay_check/export_trades.py there), in this file's words. Nothing here reads a price.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Callable, Iterable

import numpy as np

from extended.replay_sim import TICK, TRADE, Bracket, Conduct, Design, Plan, Rules, Year

#: what a difference in a field means, in the order in which one causes the next
FIELD_RULES = {
    "trade": "a trade that only one program took: the turn, the payout's waiting days, the last entry, or the day's hours",
    "slot": "the order of the turns",
    "sheet": "which design the account was bought for (the switch)",
    "role": "which trade is due: the evaluation, the switch level, or the catch-up trade's condition",
    "entry": "when a trade may be opened: the quarter hours, the news pause, the day's end, or when the last trade closed",
    "side": "the coin", "minis": "the trade's size", "micros": "the trade's size", "stop": "the trade's stop",
    "target": "the trade's target (by what is missing, or the sheet's)", "minutes": "the trade's time limit",
    "level": "where the account's loss limit or the daily limit ends the trade before its stop",
    "kind": "how the trade ended: the bars, the clock, the news or the day's end",
    "exit": "the minute the trade ended", "result": "the trade's money: fills and costs", "balance": "the account's balance"}
EVENT_RULES = {
    "buy": "the price of an account and when one is bought", "reset": "the price of a reset and when one is paid",
    "pass": "the evaluation's goal, its best-day rule and its least days", "lost_evaluation": "the evaluation's loss limit",
    "lost_funded": "the funded account's loss limit", "payout": "when a payout may be asked for, and how much",
    "held": "the last payout waits while another funded account runs", "closed": "what the last payout closes",
    "arrived": "when a payout arrives, and the user's share", "switch": "the day of the switch"}
ENDS = {"target": "won", "stop": "lost", "account_limit": "lost", "day_limit": "lost", "clock": "closed", "news": "closed",
        "end": "closed", "won": "won", "lost": "lost", "closed": "closed"}
CENT = 0.005
WHOLE_DAY = 1440


@dataclass(frozen=True)
class Difference:
    day: int
    slot: int
    field: str
    ours: Any
    theirs: Any
    rule: str


# --------------------------------------------------------------------------------------------------- designs from a file
def _plan(f: dict, name: str, **conduct) -> Plan:
    def one(key: str) -> tuple[Design, Rules]:
        s = f["sheets"][key]
        r = dict(f["rules"][s["rules"]])
        r["tiers"] = tuple((float(a), float(b)) for a, b in r["tiers"])
        b = {k: Bracket(**s[k]) for k in ("evaluation", "days_only", "big", "small", "catch_up")}
        return Design(name=key, step_from=float(s["step_from"]), **b), Rules(**r)

    p = (f["plans"] | f.get("checks", {}))[name]
    return Plan(name, one(p["first"]), one(p["then"]) if "then" in p else None, float(p.get("switch_cash", "inf")),
                Conduct(**conduct))


def load_plans(path: Path | str) -> dict[str, Plan]:
    """The finalists, then the designs that are there for the check alone."""
    f = json.loads(Path(path).read_text(encoding="utf-8"))
    return {k: _plan(f, k) for k in (*f["plans"], *f.get("checks", {}))}


# ------------------------------------------------------------------------------------------------ the other side's trades
def years_of_export(folder: Path | str, name: str, ends: str) -> tuple[dict, dict[int, Year], np.ndarray, np.ndarray]:
    """(meta, a `Year` for each user, coins, start sessions) of one design's export, its hash checked first.

    Two spellings are translated, nothing else. No time limit is written as a whole day there, 0 here. A trade closed at
    the day's end or before news is free from that minute here, and one minute later there; a new trade starts on a
    quarter hour, and neither moment is ever one (news closes at two minutes to, the day's end has no entry), so the
    minute cannot move a trade."""
    folder = Path(folder)
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    f = folder / f"{name}_{ends}.npz"
    if hashlib.sha256(f.read_bytes()).hexdigest() != meta["files"][f.name]:
        raise ValueError(f"{f.name} is not the file its meta.json names")
    with np.load(f, allow_pickle=False) as z:
        x = {k: z[k] for k in z.files}
    T = {k: i for i, k in enumerate(meta["trade"])}
    n = len(meta["starts"])
    trades: list[list[tuple]] = [[] for _ in range(n)]
    tr = x["trades"]
    order = np.lexsort((tr[:, T["entry"]], tr[:, T["day"]], tr[:, T["user"]]))
    for r in tr[order].tolist():
        g = dict(zip(meta["trade"], r))
        kind = meta["kinds"][int(g["kind"])]
        net = g["result"]
        if kind == "end":
            word = "lost" if g["race"] else "closed"
        elif ends == "real":
            word = "won" if kind == "target" else "lost"
        else:                                          # drawn at even odds: the money says which
            word = "won" if net > 0 else "lost"
        clock, out_at = int(g["minutes"]), int(g["exit"])
        if kind == "end" and out_at - int(g["entry"]) < clock:
            out_at -= 1
        trades[int(g["user"])].append((
            int(g["day"]), int(g["slot"]), int(g["account"]), int(g["sheet"]) if name == "switch" else 0,
            meta["roles"][int(g["role"])], int(g["entry"]), int(g["side"]), int(g["minis"]), int(g["micros"]), g["stop"],
            g["target"], 0 if clock == WHOLE_DAY else clock, g["level"], word, out_at, net, g["balance"]))
    words = {"eval_fail": "lost_evaluation", "funded_blown": "lost_funded", "payout_request": "payout",
             "last_payout_held": "held", "closed_final": "closed", "payout_cleared": "arrived"}
    events: list[list[tuple]] = [[] for _ in range(n)]
    for u, day, slot, acct, k, amount in x["events"].tolist():
        w = meta["events"][int(k)]
        events[int(u)].append((int(day), int(slot), int(acct), 0, words.get(w, w), amount))
    for u, d in enumerate(x["switch_day"].tolist()):
        if d >= 0:
            events[u].append((int(d), -1, -1, 1, "switch", 0.0))
    return meta, {u: Year(trades[u], events[u], x["cash"][u, 1:]) for u in range(n)}, x["coins"], np.array(meta["starts"])


# --------------------------------------------------------------------------------------------------------- the comparison
def _events(y: Year) -> dict[int, dict[tuple, float]]:
    """day -> {(what, slot): amount}; cash that arrives is the user's, whatever account it came from."""
    out: dict[int, dict[tuple, float]] = {}
    for day, slot, _, _, what, amount in y.events:
        what = "closed" if what == "ended" else what
        key = (what, -1 if what in ("arrived", "switch") else slot)
        d = out.setdefault(day, {})
        d[key] = d.get(key, 0.0) + (0.0 if what == "switch" else amount)
    return out


def _trade_difference(a: tuple, b: tuple) -> Difference | None:
    for i, f in enumerate(TRADE):
        if f in ("day", "account"):
            continue
        x, y = a[i], b[i]
        if f == "kind":
            x, y = ENDS[x], ENDS[y]
        same = abs(x - y) <= (1e-6 if f == "level" else CENT) if isinstance(x, float) or isinstance(y, float) else x == y
        if not same:
            rule = FIELD_RULES[f]
            level = b[TRADE.index("level")]
            if f in ("kind", "exit") and level < b[TRADE.index("stop")] and abs(level * 2 - round(level * 2)) > 1e-9:
                rule += "; the account's loss level lies between two half points here"
            return Difference(a[0], a[1], f, a[i], b[i], rule)
    return None


def compare(ours: Year, theirs: Year) -> Difference | None:
    """The user's first difference, or None: every trade in its order, every event of the day, the cash each evening."""
    A, B = {}, {}
    for side, y in ((A, ours), (B, theirs)):
        for t in y.trades:
            side.setdefault(t[0], []).append(t)
    ea, eb = _events(ours), _events(theirs)
    for day in range(max(len(ours.cash), len(theirs.cash))):
        for what in ("switch", "buy"):                              # the morning
            d = _event_difference(day, ea.get(day, {}), eb.get(day, {}), (what,))
            if d:
                return d
        a, b = A.get(day, []), B.get(day, [])
        for x, y in zip(a, b):
            d = _trade_difference(x, y)
            if d:
                return d
        if len(a) != len(b):
            x = (a if len(a) > len(b) else b)[min(len(a), len(b))]
            return Difference(day, x[1], "trade", len(a), len(b), FIELD_RULES["trade"])
        d = _event_difference(day, ea.get(day, {}), eb.get(day, {}), tuple(EVENT_RULES))
        if d:
            return d
        if abs(ours.cash[day] - theirs.cash[day]) > CENT:
            return Difference(day, -1, "cash", float(ours.cash[day]), float(theirs.cash[day]), "the user's cash in the evening")
    return None


def _event_difference(day: int, a: dict, b: dict, kinds: Iterable[str]) -> Difference | None:
    for what in kinds:
        for key in sorted(k for k in {*a, *b} if k[0] == what):
            x, y = a.get(key), b.get(key)
            if x is None or y is None or abs(x - y) > CENT:
                return Difference(day, key[1], what, x, y, EVENT_RULES[what])
    return None


# --------------------------------------------------------------------------------------- one deliberate fault for each rule
def _rule(**kw) -> Callable[[Plan], Plan]:
    def change(p: Plan) -> Plan:
        two = lambda x: None if x is None else (x[0], replace(x[1], **kw))  # noqa: E731
        return replace(p, first=two(p.first), then=two(p.then))
    return change


def _sheet(**kw) -> Callable[[Plan], Plan]:
    def change(p: Plan) -> Plan:
        def two(x):
            if x is None:
                return None
            d = x[0]
            return replace(d, **{k: replace(getattr(d, k), **v) if isinstance(v, dict) else v for k, v in kw.items()}), x[1]
        return replace(p, first=two(p.first), then=two(p.then))
    return change


def _habit(**kw) -> Callable[[Plan], Plan]:
    return lambda p: replace(p, conduct=replace(p.conduct, **kw))


def _plan_fault(**kw) -> Callable[[Plan], Plan]:
    return lambda p: replace(p, **kw)


@dataclass(frozen=True)
class Fault:
    """A wrong rule. `table`: it changes the day table too. `only`: the plans it can show on (empty: every one)."""
    change: Callable[[Plan], Plan]
    table: bool = False
    only: tuple[str, ...] = ()


FAULTS: dict[str, Fault] = {
    # the firm's rules
    "the price of an evaluation": Fault(_rule(eval_price=126.0)),
    "the price of a reset": Fault(_rule(reset_price=122.0)),
    "the evaluation's profit goal": Fault(_rule(eval_target=3100.0)),
    "the best day at most 40 % of the goal": Fault(_rule(eval_best_share=0.5)),
    "the evaluation's loss limit": Fault(_rule(eval_loss=1900.0)),
    "the evaluation's limit stops rising": Fault(_rule(eval_lock=-500.0)),
    "the funded loss limit": Fault(_rule(funded_loss=2100.0)),
    "the funded limit stops rising": Fault(_rule(funded_lock=None)),
    "the limit after a payout": Fault(_rule(floor_after_payout=0.0)),
    "five winning days": Fault(_rule(win_days=4)),
    "a winning day is 150 dollars": Fault(_rule(win_day_min=175.0)),
    "half of the balance at most": Fault(_rule(pay_share=0.6)),
    "a payout's most": Fault(_rule(pay_cap=2500.0)),
    "a payout's least": Fault(_rule(pay_min=700.0)),
    "a profit since the last payout": Fault(_rule(profit_since_over=-10000.0)),
    "the user's share": Fault(_rule(split=1.0)),
    "an account ends with its fifth payout": Fault(_rule(max_payouts=6)),
    "the fifth payout closes every funded account": Fault(_rule(last_closes_all=False)),
    "two days aside after a payout": Fault(_rule(payout_lag=1)),
    "a mini's commission": Fault(_rule(cost_mini=4.5)),
    "a micro's commission": Fault(_rule(cost_micro=0.5)),
    "the daily loss limit": Fault(_rule(day_limit=1300.0), only=("mix_first_written",)),
    "the daily limit ends only the day": Fault(_rule(day_limit_hard=True), only=("mix_first_written",)),
    # the sheet
    "the evaluation's size": Fault(_sheet(evaluation={"micros": 5})),
    "the evaluation's stop": Fault(_sheet(evaluation={"stop": 25.0})),
    "the evaluation's largest target": Fault(_sheet(evaluation={"target": 22.5})),
    "the evaluation's target by what is missing": Fault(_sheet(need_target=False)),
    "the evaluation's time limit": Fault(_sheet(evaluation={"minutes": 90}), table=True),
    "the big trade's size": Fault(_sheet(big={"minis": 1, "micros": 9})),
    "the big trade's stop": Fault(_sheet(big={"stop": 20.0})),
    "the big trade's target": Fault(_sheet(big={"target": 100.0})),
    "the big trade has no time limit": Fault(_sheet(big={"minutes": 90}), table=True),
    "the level for the small trade": Fault(_sheet(step_from=1500.0)),
    "the small trade's size": Fault(_sheet(small={"minis": 1, "micros": 1})),
    "the small trade's stop": Fault(_sheet(small={"stop": 20.0})),
    "the small trade's target": Fault(_sheet(small={"target": 20.0})),
    "the small trade's time limit": Fault(_sheet(small={"minutes": 30}), table=True),
    "the catch-up trade's size": Fault(_sheet(catch_up={"minis": 1, "micros": 6})),
    "the catch-up trade's stop": Fault(_sheet(catch_up={"stop": 20.0})),
    "the catch-up trade's target by what is missing": Fault(_sheet(catch_by_need=False)),
    "half a point to spare in the catch-up trade": Fault(_sheet(spare_points=0.0)),
    "the catch-up trade's time limit": Fault(_sheet(catch_up={"minutes": 30}), table=True),
    "the last payout waits": Fault(_sheet(wait_last=False)),
    # the user's habits and the fills
    "the first turn moves on by one a day": Fault(_habit(turn=0)),
    "entries on the quarter hours": Fault(_habit(mark_every=30), table=True),
    "the first entry": Fault(_habit(first_entry=9 * 60 + 45), table=True),
    "the last entry": Fault(_habit(last_entry_before=60), table=True),
    "the pause before news": Fault(_habit(news_before=120), table=True),
    "the pause after news": Fault(_habit(news_after=29), table=True),
    "closed before news": Fault(_habit(news_close=0), table=True),
    "the day's close": Fault(_habit(day_end=16 * 60), table=True),
    "a short day's close": Fault(_habit(short_day_before=30), table=True),
    "an oil report of unstated hour": Fault(_habit(oil_hours=()), table=True),
    "the entry fills a tick worse": Fault(_habit(entry_slip=0), table=True),
    "a stop fills two ticks worse": Fault(_habit(stop_slip=1)),
    "a close by the clock fills a tick worse": Fault(_habit(clock_slip=0)),
    "a target needs a tick through": Fault(_habit(through=0), table=True),
    # the switch
    "the switch's cash": Fault(_plan_fault(switch_cash=2000.0), only=("switch",)),
    "no reset after the switch": Fault(_plan_fault(reset_after_switch=True), only=("switch",)),
    "an account keeps its own design": Fault(_plan_fault(keep_design=False), only=("switch",)),
}


# ------------------------------------------------------------------------------------------- the vendored account classes
class _Told:
    """A draw that hands out the trade's result as it is told (the vendored engine's `final` settlement)."""
    settlement = "final"

    def __init__(self):
        self.next = float("nan")

    def __call__(self, n, day, slot, cushion, **_):
        return np.array([self.next])


def terms_beside(r: Rules) -> list[tuple[str, Any, Any]]:
    """(rule, ours, the vendored ledger's) where the two are not the same. Needs the vendored tree on the path."""
    from propedge.contract.lucid import lucid_price, lucid_terms

    t, p = lucid_terms(), lucid_price()
    comm = dict(t.commissions_per_side)
    pairs = [("goal", r.eval_target, t.eval_target), ("evaluation loss limit", r.eval_loss, t.eval_mll),
             ("evaluation lock", r.eval_lock, t.eval_lock), ("best day", r.eval_best_share, t.eval_consistency),
             ("least days", r.eval_min_days, t.eval_min_days), ("evaluation size", r.eval_minis * 10, t.eval_position_micros),
             ("funded loss limit", r.funded_loss, t.funded_mll), ("funded lock", r.funded_lock, t.funded_lock),
             ("limit after a payout", r.floor_after_payout, t.funded_lock), ("ladder", r.tiers, t.funded_ladder),
             ("winning days", r.win_days, t.winning_days), ("winning day", r.win_day_min, t.winning_day_min),
             ("share of the balance", r.pay_share, t.payout_frac_of_profit), ("most", r.pay_cap, t.request_cap),
             ("least", r.pay_min, t.payout_min), ("split", r.split, t.split), ("payouts", r.max_payouts, t.max_payouts),
             ("days until paid", r.payout_lag, t.payout_processing_days), ("mini", r.cost_mini, 2 * comm["NQ"]),
             ("micro", r.cost_micro, 2 * comm["MNQ"]), ("profit since the last payout, at least", r.profit_since_over, t.cycle_net_min),
             ("price", r.eval_price, p.eval_fee), ("reset", r.reset_price, p.reset_fee)]
    return [x for x in pairs if x[1] != x[2]]


def tie(year: Year, plan: Plan) -> tuple[int, list[str]]:
    """Every evening of every account of `year` (made with books=True) through the vendored `CombineAccount` and
    `LucidFundedAccount`: balance, loss limit, pass, loss, winning days, payout and its amount, the end. Returns
    (evenings compared, differences). The vendored funded class refuses a daily limit, so an account with one is left
    out: nothing of the mix is tied, and of the switch only the accounts bought after it."""
    from types import SimpleNamespace

    from propedge.campaign.lockstep import CombineAccount
    from propedge.contract.lucid import LUCID_PAYOUT_TIMING, LucidFundedAccount, lucid_rules

    rules, accounts, bad, n = lucid_rules(open_rows="upper_bound"), {}, [], 0
    passed = {(e[0], e[1]) for e in year.events if e[4] == "pass"}
    for day, slot, number, sheet, funded, made, lost, asked, held, balance, floor, wins, payouts in year.books:
        own = (plan.then if sheet else plan.first)[1]
        if own.day_limit is not None:
            continue
        key = (number, funded)
        if key not in accounts:
            draw = _Told()
            accounts[key] = (draw, LucidFundedAccount(
                index=number, activation_day=day - 1, draw=draw, horizon_days=10**6, floor_start=rules.xfa_mll_start,
                payout_timing=LUCID_PAYOUT_TIMING) if funded else CombineAccount(
                index=number, purchase_day=day - 1, draw=draw, floor_start=-rules.mll))
        draw, a = accounts[key]
        draw.next = float("nan") if made is None else float(made)
        policy = SimpleNamespace(trades_per_day=1, stop_day_on_win=False, stop_day_on_loss=False, payout_path="standard",
                                 payout_frac=0.0 if held else 1.0, keep_balance=0.0)      # a payout held back is not asked for
        where = f"day {day}, place {slot}"
        n += 1
        if not funded:
            a.trade_day(rules, policy, day - a.start_day, day)
            got, want = (a.failed, a.passed), (lost, (day, slot) in passed)
        else:
            paid = a.trade_day(rules, policy, rules.std_cap, day - a.start_day, day)
            got, want = (a.closed, round(paid or 0.0, 6)), (lost, round(asked * rules.profit_split, 6))
        if got != want:
            bad.append(f"{where}: {'lost, paid' if funded else 'lost, passed'} {got} there, {want} here")
        elif not lost:
            here = (balance, floor, wins, payouts) if funded else (balance, floor)
            there = (a.B, a.F, a.win_days, a.n_payouts) if funded else (a.B, a.F)
            if max(abs(x - y) for x, y in zip(here, there)) > 1e-6:
                bad.append(f"{where}: {there} there, {here} here")
            if funded and a.moved_live != (payouts == own.max_payouts):
                bad.append(f"{where}: the account's end after its last payout")
    return n, bad


def summary(diffs: dict[int, Difference | None], years: dict[int, Year]) -> dict:
    """Counts only: users, trades, users that differ, and how many of the first differences each rule has."""
    found = [d for d in diffs.values() if d is not None]
    why: dict[str, int] = {}
    for d in found:
        why[f"{d.field}: {d.rule}"] = why.get(f"{d.field}: {d.rule}", 0) + 1
    seen: dict[str, int] = {}
    role, kind, level, stop = (TRADE.index(k) for k in ("role", "kind", "level", "stop"))
    for y in years.values():
        for t in y.trades:
            for w in (t[role], f"ended by {t[kind]}"):
                seen[w] = seen.get(w, 0) + 1
            if t[level] < t[stop] and abs(t[level] * 2 % 1 - 0.5) < 1e-9:
                seen["loss level exactly between two half points"] = seen.get("loss level exactly between two half points", 0) + 1
        for e in y.events:
            seen[e[4]] = seen.get(e[4], 0) + 1
    return {"what was played": dict(sorted(seen.items())), "users": len(diffs), "trades": sum(len(y.trades) for y in years.values()),
            "events": sum(len(y.events) for y in years.values()), "users that differ": len(found),
            "first differences by rule": dict(sorted(why.items(), key=lambda x: -x[1]))}


assert TICK == 0.25

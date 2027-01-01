"""The separate replay for every firm (stage 6's preparation, part 2): `extended/replay_sim.py`'s day table, brackets and
trade ends, with a book that plays the rules Lucid does not have: a monthly bill, no reset, a cap on purchases or on new
funded accounts a month, an activation fee, daily limits of three kinds, a buffer, best-day limits once funded, rising
payout caps, steps, fees on small payouts, sizes cut to the firm's limit.

Written from each firm's rules file and bracket sheet before prop-fastlane's own simulation of them was opened; what
changed after the comparison is listed in the commit. On Lucid's plans it gives `replay_sim.simulate`'s year
(tests/test_replay_firms.py). Units as there: dollars over the account's start, points, minutes after midnight New York.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, fields, replace
from typing import Any, Mapping, Sequence

import numpy as np

from extended import replay_sim as S
from extended.replay_sim import EPS, NEVER, Bracket, Conduct, DayTable, Design, Year, end_of_trade

MONTH = 21                                # trading days: how the rules files say a month is counted
DAY_KINDS = ("ends_day", "ends_account", "ends_account_below_start")


@dataclass(frozen=True)
class FirmRules:
    """One firm's account. None: the firm has no such rule."""
    eval_price: float
    monthly: bool                         # the price is due again every month while the evaluation runs
    reset_price: float | None             # None: a lost evaluation is bought again
    eval_target: float
    eval_min_days: int
    eval_day_min: float                   # a day counts toward the least days from this profit on (0: every traded day)
    eval_best_share: float | None
    eval_loss: float
    eval_lock: float | None
    eval_minis: float
    eval_day_limit: float | None
    eval_day_kind: str
    buys_a_month: int | None
    resets_count: bool                    # a reset uses one of the month's purchases
    passes_a_month: int | None            # new funded accounts a month
    activation: float
    funded_loss: float
    funded_lock: float | None
    funded_day_limit: float | None
    funded_day_kind: str
    tiers: tuple[tuple[float, float], ...]
    tiers_keep: bool                      # a size once reached is kept
    day_profit_closes: float | None       # a day's profit that closes the account; no design may reach it
    win_days: int
    win_day_min: float
    pay_days: int                         # traded days since the last payout (or since funded)
    not_request_day: bool                 # the evening's own day does not count toward the winning days
    buffer: float                         # only what is above it can be paid
    least_balance: float
    profit_since: bool
    profit_since_over: float
    first_exempt: bool
    best_share: float | None              # the best day at most this share ...
    best_base: str                        # ... of the profit since the last payout ("cycle"), or of all profit ("gross")
    pay_share: float | None
    caps: tuple[float, ...]               # by payout; the last one stays
    pay_min: float
    step: float
    split: float
    floor_after_payout: float | None
    max_payouts: int | None
    last_closes_all: bool
    payout_lag: int
    payout_fee: float
    payout_fee_up_to: float               # the fee is taken from payouts up to this amount
    cost_mini: float
    cost_micro: float


@dataclass(frozen=True)
class FirmDesign(Design):
    """`catch_up` None: the small trade is placed there too. `least_ask`: a payout is asked for from this amount on."""
    least_ask: float = 0.0


@dataclass(frozen=True)
class FirmPlan:
    name: str
    design: FirmDesign
    rules: FirmRules
    conduct: Conduct = field(default_factory=Conduct)
    month: str = "blocks"                 # how a month's cap is counted: see `Month`
    ask_at_a_loss: bool = True            # a payout is asked for even where the firm's fee on it takes all of it


class Month:
    """Purchases or new accounts in "a month": "blocks" of 21 trading days from the user's start (how the workshop plays
    every cap), or as the firm writes it: "rolling", any 30 days on the calendar, or "calendar", from the first of the month."""
    def __init__(self, how: str, days: Sequence[str]):
        if how not in ("blocks", "rolling", "calendar"):
            raise ValueError(f"no month is counted as {how!r}")
        self.how, self.days, self.at = how, [np.datetime64(d, "D") for d in days], []

    def free(self, day: int, most: int | None) -> bool:
        if most is None:
            return True
        now = self.days[day]
        if self.how == "blocks":
            used = sum(x // MONTH == day // MONTH for x in self.at)
        elif self.how == "calendar":
            used = sum(self.days[x].astype("M8[M]") == now.astype("M8[M]") for x in self.at)
        else:
            used = sum((now - self.days[x]).astype(int) < 30 for x in self.at)
        return used < most


def of_lucid(r: S.Rules) -> FirmRules:
    """Lucid's rules in this file's words."""
    kind = "ends_account" if r.day_limit_hard else "ends_day"
    return FirmRules(
        eval_price=r.eval_price, monthly=False, reset_price=r.reset_price, eval_target=r.eval_target, eval_min_days=r.eval_min_days,
        eval_day_min=0.0, eval_best_share=r.eval_best_share, eval_loss=r.eval_loss, eval_lock=r.eval_lock, eval_minis=r.eval_minis,
        eval_day_limit=r.day_limit, eval_day_kind=kind, buys_a_month=None, resets_count=False, passes_a_month=None, activation=0.0,
        funded_loss=r.funded_loss, funded_lock=r.funded_lock, funded_day_limit=r.day_limit, funded_day_kind=kind, tiers=r.tiers,
        tiers_keep=False, day_profit_closes=None, win_days=r.win_days, win_day_min=r.win_day_min, pay_days=0, not_request_day=False,
        buffer=0.0, least_balance=0.0, profit_since=True, profit_since_over=r.profit_since_over, first_exempt=False, best_share=None,
        best_base="cycle", pay_share=r.pay_share, caps=(r.pay_cap,), pay_min=r.pay_min, step=0.0, split=r.split,
        floor_after_payout=r.floor_after_payout, max_payouts=r.max_payouts, last_closes_all=r.last_closes_all, payout_lag=r.payout_lag,
        payout_fee=0.0, payout_fee_up_to=0.0, cost_mini=r.cost_mini, cost_micro=r.cost_micro)


def rules_from_file(t: Mapping[str, Any], path: str | None = None) -> FirmRules:
    """A rules file as `FirmRules`; what is not played here is refused by name."""
    def v(*keys, default=...):
        x = t
        for k in keys:
            if default is not ... and k not in x:
                return default
            x = x[k]
        return None if x["v"] in ("none", None) else x["v"]

    def only(ok, what):
        if not ok:
            raise NotImplementedError(f"{t.get('plan')}: {what} is not played by the replay")

    paths = t["funded"]["payout_paths"]
    only(path is not None or list(paths) == ["default"], "a choice of payout paths without one being named")
    pay = ("funded", "payout_paths", path or "default")
    kinds = {None: "ends_day", "soft": "ends_day", "hard": "ends_account", "soft_above_start_hard_below": "ends_account_below_start"}
    for phase in ("eval", "funded"):
        only(v(phase, "loss_limit", "type") == "eod", f"the {phase} loss limit's type")
        only(v(phase, "dll", "type") in kinds, f"the {phase} daily limit's type")
    only(v("touch_breaches") is True, "a loss limit that may be touched")
    only(v("eval", "billing") in ("one_time", "monthly"), "the billing")
    only(v("eval", "consistency", "type") in (None, "target_rises"), "the evaluation's consistency type")
    only("dll" not in paths[path or "default"], "a daily limit that belongs to a payout path")
    only(not v(*pay, "profit_only"), "payouts of profit only")
    only(v(*pay, "close_at_request") is None, "an account that closes at a request")
    only(v(*pay, "consistency_base") in ("cycle", "gross"), "the funded consistency's base")
    only(v(*pay, "since_mult_from_second", default=None) is None, "a payout held to a multiple of the profit since")
    only((v("eval", "resets_per_account_per_day") or 2) >= 1, "no reset a day")
    num = lambda x: None if x is None else float(x)  # noqa: E731
    return FirmRules(
        eval_price=float(v("eval", "price")), monthly=v("eval", "billing") == "monthly", reset_price=num(v("eval", "reset_fee")),
        eval_target=float(v("eval", "target")), eval_min_days=int(v("eval", "min_days")), eval_day_min=float(v("eval", "min_day_profit") or 0),
        eval_best_share=num(v("eval", "consistency", "share")), eval_loss=float(v("eval", "loss_limit", "amount")),
        eval_lock=num(v("eval", "loss_limit", "lock")), eval_minis=float(v("eval", "contracts")),
        eval_day_limit=num(v("eval", "dll", "amount") or None), eval_day_kind=kinds[v("eval", "dll", "type")],
        buys_a_month=v("eval", "purchases_per_month"), resets_count=bool(v("eval", "resets_count_toward_cap")),
        passes_a_month=v("funded", "activations_per_month", default=None), activation=float(v("funded", "activation_fee") or 0),
        funded_loss=float(v("funded", "loss_limit", "amount")), funded_lock=num(v("funded", "loss_limit", "lock")),
        funded_day_limit=num(v("funded", "dll", "amount") or None), funded_day_kind=kinds[v("funded", "dll", "type")],
        tiers=tuple((float(a), float(b)) for a, b in v("funded", "contract_tiers")),
        tiers_keep=bool(v("funded", "contract_tiers_cumulative", default=False)),
        day_profit_closes=num(min((x for x in (v("funded", "close_on_day_profit"), v("funded", "day_profit_cap", default=None)) if x), default=None)),
        win_days=int(v(*pay, "win_days")), win_day_min=float(v(*pay, "win_day_min")), pay_days=int(v(*pay, "min_days")),
        not_request_day=bool(v(*pay, "exclude_request_day")), buffer=float(v(*pay, "buffer")), least_balance=float(v(*pay, "min_balance")),
        profit_since=bool(v(*pay, "require_profit_since")), profit_since_over=float(v(*pay, "profit_since_min")),
        first_exempt=bool(v(*pay, "first_exempt")), best_share=num(v(*pay, "consistency_share")), best_base=v(*pay, "consistency_base"),
        pay_share=num(v(*pay, "frac_of_balance")), caps=tuple(float(x) for x in v(*pay, "caps")), pay_min=float(v(*pay, "payout_min")),
        step=float(v(*pay, "step")), split=float(v(*pay, "split")), floor_after_payout=num(v(*pay, "floor_after_payout")),
        max_payouts=v(*pay, "max_payouts"), last_closes_all=bool(v(*pay, "close_all_on_final")), payout_lag=int(v("funded", "payout_lag_days")),
        payout_fee=float(v("funded", "payout_fee") or 0), payout_fee_up_to=float(v("funded", "payout_fee_max_amount", default=None) or (v(*pay, "caps")[-1] if v("funded", "payout_fee") else 0)),
        cost_mini=float(v("costs", "commission_rt_mini")), cost_micro=float(v("costs", "commission_rt_micro")))


@dataclass
class Book:
    """One account, evaluation or funded."""
    number: int
    slot: int
    design: Design
    rules: FirmRules
    bought: int                           # the day its subscription began
    funded: bool = False
    balance: float = 0.0
    floor: float = 0.0
    high: float = 0.0                     # the highest day's end
    best: float = 0.0                     # the best day, since the last payout once funded
    best_ever: float = 0.0
    traded: int = 0                       # days that count toward the evaluation's least days
    wins: int = 0
    days: int = 0                         # traded days since the last payout
    left: float = 0.0
    paid: float = 0.0
    payouts: int = 0
    aside: int = 0
    today: float | None = None
    lost: bool = False
    waits: str = ""                       # "pass": passed, opened as a funded account the next morning the month allows

    def __post_init__(self):
        self.floor = -(self.rules.funded_loss if self.funded else self.rules.eval_loss)

    def goal(self) -> float:
        r = self.rules
        return max(r.eval_target, self.best / r.eval_best_share if r.eval_best_share else 0.0)

    def most_minis(self) -> float:
        if not self.funded:
            return self.rules.eval_minis
        at = self.high if self.rules.tiers_keep else self.balance
        return [n for a, n in self.rules.tiers if at >= a or a <= 0][-1]

    def order(self) -> tuple[str, Bracket]:
        role, b = self._order()
        most, size = int(round(self.most_minis() * 10)), b.minis * 10 + b.micros
        return role, b if size <= most else replace(b, minis=most // 10, micros=most % 10)     # cut to the firm's limit

    def _order(self) -> tuple[str, Bracket]:
        d = self.design
        if not self.funded:
            need = self.goal() - self.balance
            if need <= EPS:
                return "days_only", d.days_only
            b = d.evaluation
            return "evaluation", replace(b, target=self._least(b, need, 0.0)) if d.need_target else b
        if self.balance < d.step_from:
            return "big", d.big
        if d.catch_up is not None and self.payouts and self.wins >= self.rules.win_days and self.balance <= self.left:
            b = d.catch_up
            return "catch_up", replace(b, target=self._least(b, self.left - self.balance, d.spare_points)) if d.catch_by_need else b
        return "small", d.small

    def _least(self, b: Bracket, need: float, spare: float) -> float:
        t = self.design.least_target
        while t < b.target and b.win(self.rules, t - spare) < need - EPS:
            t += 0.5
        return t

    def day_limit(self) -> tuple[float | None, str]:
        r = self.rules
        return (r.funded_day_limit, r.funded_day_kind) if self.funded else (r.eval_day_limit, r.eval_day_kind)

    def loss_level(self, b: Bracket) -> tuple[float, str]:
        cost = b.cost(self.rules)
        out = [(b.stop, "stop"), ((self.balance - self.floor - cost) / b.point, "account_limit")]
        if self.day_limit()[0] is not None:
            out.append(((self.day_limit()[0] - cost) / b.point, "day_limit"))
        level, why = min(out, key=lambda x: x[0])
        return max(level, 0.0), why

    def trade(self, result: float):
        self.today = result
        self.balance += result
        limit, kind = self.day_limit()
        reached = limit is not None and result <= -limit + EPS
        self.lost = self.balance <= self.floor + EPS or (reached and (kind == "ends_account" or (
            kind == "ends_account_below_start" and self.balance < -EPS)))

    def evening(self):
        r, day = self.rules, self.today
        if day is not None:
            self.days += 1
            self.traded += r.eval_day_min <= 0 or day >= r.eval_day_min - EPS
            self.wins += self.funded and day >= r.win_day_min - EPS
            self.best, self.best_ever = max(self.best, day), max(self.best_ever, day)
        self.high = max(self.high, self.balance)
        loss, lock = (r.funded_loss, r.funded_lock) if self.funded else (r.eval_loss, r.eval_lock)
        up = self.balance - loss
        self.floor = max(self.floor, up if lock is None else min(up, lock))

    def passed(self) -> bool:
        return not self.funded and not self.lost and self.traded >= self.rules.eval_min_days and self.balance >= self.goal() - EPS

    def fee(self, ask: float) -> float:
        return self.rules.payout_fee if ask <= self.rules.payout_fee_up_to + EPS else 0.0

    def may_ask(self) -> float:
        """What may be asked for this evening, 0 if nothing."""
        r = self.rules
        if not self.funded or self.lost:
            return 0.0
        wins = self.wins - (r.not_request_day and self.today is not None and self.today >= r.win_day_min - EPS)
        ask = min(self.balance - r.buffer, r.caps[min(self.payouts, len(r.caps) - 1)])
        if r.pay_share is not None:
            ask = min(ask, r.pay_share * self.balance)
        if r.step:
            ask = math.floor(ask / r.step + EPS) * r.step
        ok = wins >= r.win_days and self.days >= r.pay_days and self.balance >= r.least_balance - EPS
        if r.profit_since and (self.payouts or not r.first_exempt):
            ok = ok and self.balance - self.left > r.profit_since_over + EPS
        if r.best_share is not None:
            day, of = (self.best, self.balance - self.left) if r.best_base == "cycle" else (self.best_ever, self.balance + self.paid)
            ok = ok and day <= r.best_share * of + EPS
        return ask if ok and ask > EPS and ask >= max(r.pay_min, getattr(self.design, "least_ask", 0.0)) - EPS else 0.0


#: as `replay_sim.BOOK`, for the vendored tie
BOOK = S.BOOK


def simulate(tab: DayTable, plan: FirmPlan, start: int, coins: np.ndarray, *, ends: str = "real", books: bool = False) -> Year:
    """One user from session `start`; `coins[day, slot]` = (the side's uniform, the outcome's)."""
    c, n, r = plan.conduct, plan.conduct.accounts, plan.rules
    if ends not in ("real", "fair"):
        raise ValueError(f"ends is 'real' or 'fair', not {ends!r}")
    if start < 0 or start + c.days > len(tab.sessions):
        raise ValueError(f"a year from session {start} does not fit in {len(tab.sessions)} sessions")
    d = plan.design
    if r.day_profit_closes is not None and max(b.target * b.point for b in (d.big, d.small, d.catch_up) if b) >= r.day_profit_closes:
        raise NotImplementedError(f"{plan.name}: a target reaches the day's profit that closes an account")
    seats: list[Book | None] = [None] * n
    trades, events, kept, cash = [], [], [], np.zeros(c.days)
    coming: list[tuple[int, float, Book]] = []
    money, count = 0.0, 0
    dates = [s.day for s in tab.sessions[start:start + c.days]]
    bought, opened = Month(plan.month, dates), Month(plan.month, dates)

    def note(day, a, what, amount=0.0):
        events.append((day, a.slot, a.number, 0, what, amount))

    def new(day, slot, what, price, began=None) -> Book:
        nonlocal money, count
        a = Book(count, slot, d, r, day if began is None else began)
        count += 1
        money -= price
        if what != "reset" or r.resets_count:
            bought.at.append(day)
        note(day, a, what, price)
        return a

    def again(day, a) -> Book | None:
        """A lost evaluation, the same evening: reset where the firm sells one (the monthly bill runs on), else bought again.
        Where the month's purchases are used up its place stays empty, and a new one is bought when the next month begins."""
        if (r.resets_count or r.reset_price is None) and not bought.free(day, r.buys_a_month):
            return None
        return new(day, a.slot, "again", r.eval_price) if r.reset_price is None else new(day, a.slot, "reset", r.reset_price, a.bought)

    for day in range(c.days):
        for s in range(n):                                             # the morning: a passed account is opened
            a = seats[s]
            if a is not None and a.waits and opened.free(day, r.passes_a_month):
                opened.at.append(day)
                money -= r.activation
                if r.activation:
                    note(day, a, "activation", r.activation)
                seats[s] = Book(a.number, s, d, r, a.bought, funded=True)
        for s in range(n):                                             # empty places buy, and the month's bills come
            a = seats[s]
            if a is None:
                if bought.free(day, r.buys_a_month):
                    seats[s] = new(day, s, "buy", r.eval_price)
            elif r.monthly and not a.funded and not a.waits and day > a.bought and (day - a.bought) % MONTH == 0:
                money -= r.eval_price
                note(day, a, "bill", r.eval_price)
        here = tab.marks[start + day]
        free = 0
        for k in range(n):
            a = seats[(day * c.turn + k) % n]
            if a is None or a.waits:
                continue
            a.today = None
            if a.aside:
                continue
            t = min((m for m in here if m >= free), default=None)
            if t is None:
                continue
            side = 1 if coins[day, a.slot, 0] < 0.5 else -1
            role, b = a.order()
            level, why = a.loss_level(b)
            kind, minutes, result = end_of_trade(tab, here[t] + (side < 0), b, level, why, c, r, ends, coins[day, a.slot, 1])
            free = t + minutes
            a.trade(result)
            trades.append((day, a.slot, a.number, 0, role, t, side, b.minis, b.micros, b.stop, b.target, b.minutes or 0, level, kind,
                           free, result, a.balance))
        live = [a for a in seats if a is not None and not a.waits]     # the evening
        standing = {a.slot for a in live if a.aside}
        for a in live:
            if a.slot not in standing:
                a.evening()
        most = math.inf if r.max_payouts is None else r.max_payouts
        running = {a.slot for a in live if a.funded and not a.lost and a.balance >= -EPS and a.payouts < most - 1}
        last, gone, first_row = False, {a.slot for a in live if a.lost}, len(kept)
        for a in live:
            if a.slot in standing:
                a.aside -= 1
                continue
            ask = a.may_ask()
            if ask and not plan.ask_at_a_loss and ask * r.split <= a.fee(ask):
                ask = 0.0
            if books:
                kept.append([day, a.slot, a.number, 0, a.funded, a.today, a.lost, 0.0, False])
            if not ask:
                continue
            final = a.payouts == most - 1
            if final and r.last_closes_all and d.wait_last and running - {a.slot}:
                note(day, a, "held")
                if books:
                    kept[-1][8] = True
                continue
            a.balance -= ask
            a.left, a.wins, a.days, a.best = a.balance, 0, 0, 0.0
            a.paid += ask
            a.payouts += 1
            a.aside = r.payout_lag
            if r.floor_after_payout is not None:
                a.floor = r.floor_after_payout
            note(day, a, "payout", ask)
            if a.fee(ask):
                money -= a.fee(ask)
                note(day, a, "payout_fee", a.fee(ask))
            if books:
                kept[-1][7] = ask
            coming.append((day + r.payout_lag, ask * r.split, a))
            if final:
                gone.add(a.slot)
                last = last or r.last_closes_all
        for row in kept[first_row:]:
            a = seats[row[1]]
            row += [a.balance, a.floor, a.wins, a.payouts]
        for a in live:
            if a.lost and not a.funded:
                note(day, a, "lost_evaluation")
                seats[a.slot] = again(day, a)
            elif a.passed():
                note(day, a, "pass")
                a.waits = "pass"
            elif a.funded and (a.slot in gone or last):
                note(day, a, "lost_funded" if a.lost else "ended" if a.slot in gone else "closed")
                seats[a.slot] = None
        for when, amount, a in [x for x in coming if x[0] == day]:
            money += amount
            note(day, a, "arrived", amount)
        cash[day] = money
    return Year(trades, events, cash, [tuple(x) for x in kept])


def table_for(sessions, bars, plans: Sequence[FirmPlan]) -> DayTable:
    """One day table for plans of one conduct (the number of accounts apart)."""
    same = {tuple(getattr(p.conduct, f.name) for f in fields(Conduct) if f.name not in ("accounts", "turn", "days", "level")) for p in plans}
    if len(same) != 1:
        raise ValueError("one table serves one conduct")
    bs = [b for p in plans for b in (p.design.evaluation, p.design.days_only, p.design.big, p.design.small, p.design.catch_up) if b]
    return S.build_table(sessions, bars, plans[0].conduct, sorted({NEVER if b.minutes is None else b.minutes for b in bs}),
                         max(b.stop for b in bs) + 1, max(b.target for b in bs) + 1)

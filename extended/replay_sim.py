"""A second, separate simulator of a user's prop-firm year (stage 6's preparation): the replay.

It is written from the firm's rules file, the design's sheet and the plans that declared them -- never from
prop-fastlane's simulation code -- so that the two programs can be compared trade for trade (`extended/replay_compare.py`,
`scripts/replay_check.py`). A rule misread in one of them shows as a first difference with a name.

What it does, in order: a day table from the minute bars (`DayTable`), each account's own book (`Account`), and a
user's year (`simulate`). Money is in dollars over the account's start, prices in ticks, times in minutes after midnight
New York. Everything a firm decides is a value of `Rules`; everything a design decides is a value of `Design`; what
belongs to the user's conduct and to the fill model is a value of `Conduct`. Another firm is another `Rules`; a rule this
file does not play yet is refused by name (`rules_from_table`), never skipped.

Two kinds of trade ends, on the same coins: `real` (the bars decide, a minute that reaches both ends is lost) and
`fair` (a trade that reached either end is drawn again at even odds after the clock's share, with the uniform given).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any, Mapping, Sequence

import numpy as np

TICK = 0.25
NEVER = 32767
EPS = 1e-9
FIRST_DAY, LAST_DAY = "2020-01-02", "2023-12-29"          # nothing outside is read or accepted


# ------------------------------------------------------------------------------------------------ the firm, the design
@dataclass(frozen=True)
class Rules:
    """One firm's account, as the rules file has it. Amounts are dollars over the account's start."""
    eval_price: float
    reset_price: float
    eval_target: float
    eval_min_days: int
    eval_best_share: float                # a pass needs best day <= this share of the profit: the target rises
    eval_loss: float
    eval_lock: float | None               # where the trailing limit stops; None: it never does
    eval_minis: float
    funded_loss: float
    funded_lock: float | None
    tiers: tuple[tuple[float, float], ...]     # (ahead at the day's start, most minis)
    win_days: int
    win_day_min: float
    pay_share: float
    pay_cap: float
    pay_min: float
    profit_since_over: float              # the profit since the last payout must be above this
    split: float
    floor_after_payout: float
    max_payouts: int
    last_closes_all: bool
    payout_lag: int
    day_limit: float | None               # the optional daily loss limit, costs included
    day_limit_hard: bool                  # reaching it loses the account (False: it ends the day only)
    cost_mini: float
    cost_micro: float


@dataclass(frozen=True)
class Bracket:
    minis: int
    micros: int
    stop: float                           # points
    target: float
    minutes: int | None                   # closed by the clock after so many minutes; None: at the day's end

    @property
    def point(self) -> float:
        return 20.0 * self.minis + 2.0 * self.micros

    def cost(self, r: Rules) -> float:
        return r.cost_mini * self.minis + r.cost_micro * self.micros

    def win(self, r: Rules, target: float | None = None) -> float:
        return (self.target if target is None else target) * self.point - self.cost(r)


@dataclass(frozen=True)
class Design:
    """A design's sheet. `step_from` is how far ahead an account starts the day for the small trade."""
    name: str
    evaluation: Bracket
    days_only: Bracket                    # the money is made, only trading days are missing
    big: Bracket
    small: Bracket
    catch_up: Bracket                     # its `target` is the most it may be; what is missing decides
    step_from: float
    least_target: float = 5.0
    spare_points: float = 0.5             # the catch-up trade covers what is missing with this to spare
    need_target: bool = True              # the evaluation's target by what is missing
    catch_by_need: bool = True
    wait_last: bool = True                # the last payout waits while another funded account runs


@dataclass(frozen=True)
class Conduct:
    """The user's own rules and the fills."""
    accounts: int = 5
    turn: int = 1                         # the first turn moves on by so many accounts a day
    days: int = 252
    mark_every: int = 15
    first_entry: int = 9 * 60 + 30
    last_entry_before: int = 120          # before the day's end
    news_before: int = 60
    news_after: int = 30
    news_close: int = 2
    day_end: int = 16 * 60 + 45
    short_day_before: int = 5
    oil_hours: tuple[int, ...] = (10 * 60 + 30, 11 * 60)     # an oil report of unstated hour; (): no entry that day
    entry_slip: int = 1                   # ticks
    stop_slip: int = 2
    clock_slip: int = 1
    through: int = 1
    level: str = "half"                   # the account's own loss level in time: "half" point (declared) or "tick"


@dataclass(frozen=True)
class Plan:
    """What the user does: one design, or a start design and another for every account bought after the switch."""
    name: str
    first: tuple[Design, Rules]
    then: tuple[Design, Rules] | None = None
    switch_cash: float = math.inf
    conduct: Conduct = field(default_factory=Conduct)
    reset_after_switch: bool = False      # a lost account of the first design is replaced, not reset, after the switch
    keep_design: bool = True              # an account keeps the sheet it was bought for


def rules_from_table(t: Mapping[str, Any], *, day_limit: bool) -> Rules:
    """A rules file (every leaf {v: value, s: source, ...}) as `Rules`. A rule that is not played here is refused."""
    def v(*path):
        x = t
        for p in path:
            x = x[p]
        return None if x["v"] in ("none", None) else x["v"]

    def only(ok: bool, what: str):
        if not ok:
            raise NotImplementedError(f"{t.get('plan')}: {what} is not played by the replay yet")

    pay = ("funded", "payout_paths", "default")
    only(list(t["funded"]["payout_paths"]) == ["default"], "a second payout path")
    for phase in ("eval", "funded"):
        only(v(phase, "loss_limit", "type") == "eod", f"the {phase} loss limit's type")
        only(not v(phase, "dll", "amount"), f"a {phase} daily limit that is not the option")
    only(v("touch_breaches") is True, "a loss limit that may be touched")
    only(v("eval", "billing") == "one_time", "monthly billing")
    only(not v("eval", "min_day_profit"), "a least profit a day in the evaluation")
    only(v("eval", "consistency", "type") == "target_rises", "the evaluation's consistency type")
    only(v("eval", "purchases_per_month") is None, "a cap on purchases")
    only(v("eval", "resets_per_account_per_day") is None, "a cap on resets")
    for k in ("activation_fee", "payout_fee"):
        only(not v("funded", k), k)
    only(v("funded", "close_on_day_profit") is None, "an account closed on a day's profit")
    for k in ("min_days", "buffer", "min_balance", "step", "exclude_request_day", "profit_only", "first_exempt",
              "consistency_share", "close_at_request"):
        only(not v(*pay, k), f"payout rule {k}")
    only(v(*pay, "require_profit_since") is True, "a payout without profit since the last one")
    only(len(v(*pay, "caps")) == 1, "a payout cap that grows")
    opt = t["options"]["dll"]
    if day_limit:
        only(v("options", "dll", "type") in ("soft", "hard") and v("options", "dll", "cap_multiplier") == 1, "the daily limit's type")
    return Rules(
        eval_price=float((opt["eval_price"] if day_limit else t["eval"]["price"])["v"]),
        reset_price=float((opt["reset_price"] if day_limit else t["eval"]["reset_fee"])["v"]),
        eval_target=float(v("eval", "target")), eval_min_days=int(v("eval", "min_days")),
        eval_best_share=float(v("eval", "consistency", "share")), eval_loss=float(v("eval", "loss_limit", "amount")),
        eval_lock=v("eval", "loss_limit", "lock"), eval_minis=float(v("eval", "contracts")),
        funded_loss=float(v("funded", "loss_limit", "amount")), funded_lock=v("funded", "loss_limit", "lock"),
        tiers=tuple((float(a), float(b)) for a, b in v("funded", "contract_tiers")),
        win_days=int(v(*pay, "win_days")), win_day_min=float(v(*pay, "win_day_min")),
        pay_share=float(v(*pay, "frac_of_balance")), pay_cap=float(v(*pay, "caps")[0]), pay_min=float(v(*pay, "payout_min")),
        profit_since_over=float(v(*pay, "profit_since_min")), split=float(v(*pay, "split")),
        floor_after_payout=float(v(*pay, "floor_after_payout")), max_payouts=int(v(*pay, "max_payouts")),
        last_closes_all=bool(v(*pay, "close_all_on_final")), payout_lag=int(v("funded", "payout_lag_days")),
        day_limit=float(opt["amount"]["v"]) if day_limit else None,
        day_limit_hard=day_limit and opt["type"]["v"] == "hard",
        cost_mini=float(v("costs", "commission_rt_mini")), cost_micro=float(v("costs", "commission_rt_micro")))


# ------------------------------------------------------------------------------------------------------- the day table
@dataclass(frozen=True)
class Session:
    day: str                              # the trading day (YYYY-MM-DD)
    end: int                              # when every trade is closed
    releases: tuple[int, ...]             # scheduled releases of the day, minutes after midnight
    closed: bool = False                  # no entry that day: a release of unstated hour, or damaged prices


def entry_marks(s: Session, c: Conduct) -> list[int]:
    """The quarter hours at which a trade may be opened."""
    if s.closed:
        return []
    return [t for t in range(c.first_entry, s.end - c.last_entry_before + 1, c.mark_every)
            if not any(t - c.news_after <= r <= t + c.news_before for r in s.releases)]


def close_moment(s: Session, t: int, c: Conduct) -> tuple[int, str]:
    """When a trade opened at t is closed at the latest, and why: the day's end or the next release."""
    nxt = min((r for r in s.releases if r > t), default=None)
    return (nxt - c.news_close, "news") if nxt is not None and nxt - c.news_close < s.end else (s.end, "end")


@dataclass
class DayTable:
    """For every entry (session, mark, side): the minute after which each distance from the fill was first reached.
    `against[e, k]` k ticks against the trade, `with_it[e, k]` k ticks with it; NEVER if not before `limit[e]`, the
    minutes until the trade is closed anyway. Made from licensed prices: it lives in memory only."""
    sessions: list[Session]
    marks: list[dict[int, int]]           # session -> mark -> row of the long entry (the short one is the next row)
    against: np.ndarray
    with_it: np.ndarray
    limit: np.ndarray
    why: list[str]
    move: dict[int, np.ndarray]           # clock minutes -> ticks from the fill when the trade is closed by then
    group: np.ndarray                     # year * 10000 + mark: the entries whose even odds are figured together

    def __post_init__(self):
        self._odds: dict[tuple, float] = {}
        self._rows = {int(g): np.flatnonzero(self.group == g) for g in np.unique(self.group)}

    def clock_cost(self, e: int, stop: int, target: int, minutes: int) -> float:
        """r (m + 1): what the trades closed by the clock are worth, for each trade that reached its stop or target,
        over every entry of this quarter hour and year, both sides (`DECL_lucid_timed_v1`, "Fair odds")."""
        key = (int(self.group[e]), stop, target, minutes)
        if key not in self._odds:
            rows = self._rows[key[0]]
            first = np.minimum(self.against[rows, stop], self.with_it[rows, target])
            done = first < np.minimum(self.limit[rows], minutes)
            n, still = int(done.sum()), self.move[minutes][rows][~done].astype(float)
            self._odds[key] = math.nan if n == 0 else float((still + 1.0).sum() / n)
        return self._odds[key]


def build_table(sessions: Sequence[Session], bars: Mapping[str, tuple[np.ndarray, ...]], c: Conduct,
                clocks: Sequence[int], most_against: float, most_with: float) -> DayTable:
    """`bars[day]` is (minute, open, high, low, close), prices in ticks, minutes after midnight, ascending."""
    ks = np.arange(0, int(round(most_against / TICK)) + 1)
    kt = np.arange(0, int(round(most_with / TICK)) + 1 + c.through)
    A, W, L, why, grp = [], [], [], [], []
    mv: dict[int, list[int]] = {n: [] for n in clocks}
    marks = []
    for s in sessions:
        if not FIRST_DAY <= s.day <= LAST_DAY:
            raise ValueError(f"session {s.day} is outside {FIRST_DAY} to {LAST_DAY}")
        m, o, h, lo, cl = bars[s.day]
        here: dict[int, int] = {}
        for t in entry_marks(s, c):
            i = int(np.searchsorted(m, t))
            if i == len(m) or m[i] != t:
                continue                                          # no price in that minute, no entry
            off, reason = close_moment(s, t, c)
            j = int(np.searchsorted(m, off))
            after = (m[i:j] - t).astype(np.int64)
            here[t] = len(L)
            for side in (1, -1):
                fill = int(o[i]) + side * c.entry_slip
                up, down = h[i:j] - fill, fill - lo[i:j]
                good, bad = (up, down) if side == 1 else (down, up)
                for ks_, x, out in ((ks, bad, A), (kt, good, W)):
                    at = np.searchsorted(np.maximum.accumulate(x), ks_)
                    out.append(np.where(at < len(after), after[np.minimum(at, len(after) - 1)], NEVER).astype(np.int16))
                for n in clocks:
                    last = int(np.searchsorted(m, min(off, t + n))) - 1
                    mv[n].append(side * (int(cl[last]) - fill))
                L.append(off - t)
                why.append(reason)
                grp.append(int(s.day[:4]) * 10000 + t)
        marks.append(here)
    return DayTable(list(sessions), marks, np.array(A, np.int16), np.array(W, np.int16), np.array(L, np.int64), why,
                    {n: np.array(x, np.int64) for n, x in mv.items()}, np.array(grp, np.int64))


# ---------------------------------------------------------------------------------------------------- an account's book
@dataclass
class Account:
    number: int                           # the user's n-th account
    slot: int
    design: Design
    rules: Rules
    sheet: int                            # 0 the first design, 1 the one after the switch
    funded: bool = False
    balance: float = 0.0
    floor: float = 0.0
    best: float = 0.0
    traded: int = 0
    wins: int = 0
    left: float = 0.0                     # the balance the last payout left
    payouts: int = 0
    aside: int = 0                        # days still to stand aside
    today: float | None = None
    lost: bool = False

    def __post_init__(self):
        self.floor = -self.rules.eval_loss

    def goal(self) -> float:
        return max(self.rules.eval_target, self.best / self.rules.eval_best_share)

    def most_minis(self) -> float:
        if not self.funded:
            return self.rules.eval_minis
        return [n for a, n in self.rules.tiers if self.balance >= a or a <= 0][-1]

    def order(self) -> tuple[str, Bracket]:
        """Which trade is due today, by the sheet, from the balance at the start of the day."""
        d, r = self.design, self.rules
        if not self.funded:
            need = self.goal() - self.balance
            if need <= EPS:
                return "days_only", d.days_only
            b = d.evaluation
            return "evaluation", replace(b, target=self._least(b, need, 0.0)) if d.need_target else b
        if self.balance < d.step_from:
            return "big", d.big
        if self.payouts and self.wins >= r.win_days and self.balance <= self.left + r.profit_since_over:
            b = d.catch_up
            return "catch_up", replace(b, target=self._least(b, self.left - self.balance, d.spare_points)) \
                if d.catch_by_need else b
        return "small", d.small

    def _least(self, b: Bracket, need: float, spare: float) -> float:
        """The smallest half-point target whose win after costs covers `need` with `spare` points to spare."""
        t = self.design.least_target
        while t < b.target and b.win(self.rules, t - spare) < need - EPS:
            t += 0.5
        return t

    def loss_level(self, b: Bracket) -> tuple[float, str]:
        """Points from the fill at which the trade is lost, and what ends it there: the stop, the account's loss limit
        or the daily limit. Both limits count the costs of the trade."""
        room = (self.balance - self.floor - b.cost(self.rules)) / b.point
        out = [(b.stop, "stop"), (room, "account_limit")]
        if self.rules.day_limit is not None:
            out.append(((self.rules.day_limit - b.cost(self.rules)) / b.point, "day_limit"))
        level, why = min(out, key=lambda x: x[0])
        return max(level, 0.0), why           # costs alone may be more than the room: then it is lost at the fill, not better

    def book(self, result: float, kind: str):
        self.today = result
        self.balance += result
        self.traded += 1
        self.lost = self.balance <= self.floor + EPS or (kind == "day_limit" and self.rules.day_limit_hard)

    def evening(self):
        """The day's end: the best day, winning days and the loss limit. An account that stood aside is left alone."""
        r, day = self.rules, self.today or 0.0
        if self.funded:
            self.wins += self.today is not None and day >= r.win_day_min - EPS
        self.best = max(self.best, day)
        loss, lock = (r.funded_loss, r.funded_lock) if self.funded else (r.eval_loss, r.eval_lock)
        up = self.balance - loss
        self.floor = max(self.floor, up if lock is None else min(up, lock))

    def passed(self) -> bool:
        return not self.funded and not self.lost and self.traded >= self.rules.eval_min_days \
            and self.balance >= self.goal() - EPS

    def may_ask(self) -> float:
        """The payout that may be asked for this evening, 0 if none."""
        r = self.rules
        ask = min(r.pay_share * self.balance, r.pay_cap)
        ok = self.funded and not self.lost and self.wins >= r.win_days \
            and self.balance - self.left > r.profit_since_over + EPS and ask >= r.pay_min - EPS
        return ask if ok else 0.0


# --------------------------------------------------------------------------------------------------------- a user's year
TRADE = ("day", "slot", "account", "sheet", "role", "entry", "side", "minis", "micros", "stop", "target", "minutes",
         "level", "kind", "exit", "result", "balance")
EVENT = ("day", "slot", "account", "sheet", "event", "amount")
#: an account's evening: what it made (None: no trade), then its book after any payout
BOOK = ("day", "slot", "account", "sheet", "funded", "made", "lost", "asked", "held", "balance", "floor", "wins", "payouts")


@dataclass
class Year:
    trades: list[tuple]
    events: list[tuple]
    cash: np.ndarray                      # payouts arrived less fees paid, at the end of each day
    books: list[tuple] = field(default_factory=list)     # every account each evening, if asked for: BOOK

    def event_list(self, *kinds: str) -> list[tuple]:
        return [e for e in self.events if e[4] in kinds]


def end_of_trade(tab: DayTable, e: int, b: Bracket, level: float, why: str, c: Conduct, r: Rules, ends: str,
                 u: float) -> tuple[str, int, float]:
    """(how it ended, minutes after the entry at which the user is free again, result after costs)."""
    half = round(level * 2) * 2                # ticks, to the nearest half point; exactly between two, to the even one: the
    #                                            plan names no tie, and this is how the workshop's tables are read
    at = max(2, half) if c.level == "half" else max(1, math.ceil(level / TICK - EPS))
    goal = int(round(b.target / TICK)) + c.through
    clock = NEVER if b.minutes is None else b.minutes
    limit = min(int(tab.limit[e]), clock)
    against, with_it = int(tab.against[e, at]), int(tab.with_it[e, goal])
    first = min(against, with_it)
    cost, point = b.cost(r), b.point
    loss = -(level + c.stop_slip * TICK) * point - cost
    if first < limit:
        if ends == "real":
            won = with_it < against                                    # the same minute for both: lost
        else:
            D, T = level / TICK, b.target / TICK
            p = (D - c.entry_slip - tab.clock_cost(e, max(2, half), goal, clock)) / (D + T + c.through)
            won = u < p
        return ("target", first + 1, b.target * point - cost) if won else (why, first + 1, loss)
    moved = int(tab.move[clock][e])
    kind = "clock" if clock < tab.limit[e] else tab.why[e]
    if moved * TICK <= -level + EPS:
        return why, limit, loss                                        # it stands past its own loss level
    return kind, limit, (moved - c.clock_slip) * TICK * point - cost


def simulate(tab: DayTable, plan: Plan, start: int, coins: np.ndarray, *, ends: str = "real", books: bool = False) -> Year:
    """One user from session `start`. `coins[day, slot]` = (the side's uniform, the outcome's uniform); long below 0.5."""
    c, n = plan.conduct, plan.conduct.accounts
    if ends not in ("real", "fair"):
        raise ValueError(f"ends is 'real' or 'fair', not {ends!r}")
    if start < 0 or start + c.days > len(tab.sessions):
        raise ValueError(f"a year from session {start} does not fit in {len(tab.sessions)} sessions")
    seats: list[Account | None] = [None] * n
    trades, events, kept, cash = [], [], [], np.zeros(c.days)
    coming: list[tuple[int, float, Account]] = []                      # (arrives at the end of day, amount, account)
    money, arrived, switched, count = 0.0, False, False, 0

    def note(day, a, what, amount=0.0):
        events.append((day, a.slot, a.number, a.sheet, what, amount))

    def buy(day, slot) -> Account:
        nonlocal money, count
        sheet = 1 if switched else 0
        design, rules = plan.then if switched else plan.first
        a = Account(count, slot, design, rules, sheet)
        count += 1
        money -= rules.eval_price
        note(day, a, "buy", rules.eval_price)
        return a

    for day in range(c.days):
        # the morning: what has arrived decides the switch, then every empty place is filled
        if plan.then is not None and not switched and arrived and money >= plan.switch_cash - EPS:
            switched = True
            events.append((day, -1, -1, 1, "switch", money))
        for s in range(n):
            if seats[s] is None:
                seats[s] = buy(day, s)
            if not plan.keep_design and switched:
                seats[s].design, seats[s].rules = plan.then
        # the day: the accounts in turn, one position at a time
        here = tab.marks[start + day]
        free = 0
        for k in range(n):
            a = seats[(day * c.turn + k) % n]
            a.today = None
            if a.aside:
                continue
            t = min((m for m in here if m >= free), default=None)
            if t is None:
                continue
            side = 1 if coins[day, a.slot, 0] < 0.5 else -1
            role, b = a.order()
            if b.minis + b.micros / 10 > a.most_minis() + EPS:
                raise ValueError(f"{plan.name}: {role} of {b.minis} minis and {b.micros} micros is over the firm's limit")
            level, why = a.loss_level(b)
            e = here[t] + (side < 0)
            kind, minutes, result = end_of_trade(tab, e, b, level, why, c, a.rules, ends, coins[day, a.slot, 1])
            free = t + minutes
            a.book(result, kind)
            trades.append((day, a.slot, a.number, a.sheet, role, t, side, b.minis, b.micros, b.stop, b.target,
                           b.minutes or 0, level, kind, free, result, a.balance))
        # the evening: books, then payouts (all from the same balances), then who leaves and who comes
        standing = [a.aside > 0 for a in seats]
        for a, stood in zip(seats, standing):
            if not stood:
                a.evening()
        running = [a.funded and not a.lost and a.balance >= -EPS and a.payouts < a.rules.max_payouts - 1 for a in seats]
        last = False
        gone = [a.lost for a in seats]
        for a, stood in zip(seats, standing):
            if stood:
                a.aside -= 1
                continue
            ask = a.may_ask()
            if books:
                kept.append([day, a.slot, a.number, a.sheet, a.funded, a.today, a.lost, 0.0, False])
            if not ask:
                continue
            final = a.payouts == a.rules.max_payouts - 1
            if final and a.design.wait_last and any(x for s, x in enumerate(running) if s != a.slot):
                note(day, a, "held")
                if books:
                    kept[-1][8] = True
                continue
            a.balance -= ask
            a.left, a.wins, a.floor = a.balance, 0, a.rules.floor_after_payout
            a.payouts += 1
            a.aside = a.rules.payout_lag
            note(day, a, "payout", ask)
            if books:
                kept[-1][7] = ask
            coming.append((day + a.rules.payout_lag, ask * a.rules.split, a))
            if final:
                gone[a.slot] = True
                last = last or a.rules.last_closes_all
        if books:
            for row in kept[len(kept) - sum(not x for x in standing):]:
                a = seats[row[1]]
                row += [a.balance, a.floor, a.wins, a.payouts]
        for s, a in enumerate(seats):
            if a.lost and not a.funded:
                note(day, a, "lost_evaluation")
                if switched and not a.sheet and not plan.reset_after_switch:
                    seats[s] = buy(day, s)
                else:
                    money -= a.rules.reset_price
                    fresh = Account(count, s, a.design, a.rules, a.sheet)
                    count += 1
                    note(day, fresh, "reset", a.rules.reset_price)
                    seats[s] = fresh
            elif a.passed():
                note(day, a, "pass")
                seats[s] = Account(a.number, s, a.design, a.rules, a.sheet, funded=True)
                seats[s].floor = -a.rules.funded_loss
            elif a.funded and (gone[s] or last):
                note(day, a, "lost_funded" if a.lost else "ended" if gone[s] else "closed")
                seats[s] = None
        for when, amount, a in [x for x in coming if x[0] == day]:
            money += amount
            arrived = True
            note(day, a, "arrived", amount)
        cash[day] = money
    return Year(trades, events, cash, [tuple(x) for x in kept])


# ------------------------------------------------------------------------------------------------ the Vault's own inputs
def _minutes(text: str) -> int | None:
    """'08:30 AM', 'For release at 2:00 p.m. EST' or '14:00' as minutes after midnight; None without an hour."""
    import re

    m = re.search(r"(\d{1,2}):(\d{2})(?:\s*([ap])\.?m)?", text.lower())
    if m is None:
        return None
    h = int(m.group(1))
    if m.group(3):
        h = h % 12 + (12 if m.group(3) == "p" else 0)
    return h * 60 + int(m.group(2))


def calendar(root, c: Conduct, days: Sequence[str]) -> list[Session]:
    """The sessions of `days` with their ends and scheduled releases, from the calendars under config/ and vendor/.

    A day whose prices are damaged stays a session without an entry: the market was open, so the user's year and a
    payout's waiting days run on, and only our prices are missing (the brackets' plan, DECL_lucid_brackets_v5, leaves
    such a day out of its measurements; the accounts' tests count it)."""
    import csv
    from pathlib import Path

    root = Path(root)

    def rows(p):
        with open(root / p, encoding="utf-8") as fh:
            yield from csv.DictReader(x for x in fh if not x.startswith("#"))

    at: dict[str, set[int]] = {}
    shut: set[str] = set()

    def add(day, minute, oil=False):
        if minute is not None:
            at.setdefault(day, set()).add(minute)
        elif oil and c.oil_hours:
            at.setdefault(day, set()).update(c.oil_hours)
        else:
            shut.add(day)

    for r in rows("vendor/stage2/data/releases_bls_0830_2009_2025.csv"):
        add(r["date"], _minutes(r["time_et"]))
    for r in rows("vendor/stage2/config/sources/fomc_statements_2020_2024q1.csv"):
        if "(unscheduled)" in r["meeting"] or "(notation vote)" in r["meeting"]:
            continue                                                   # nobody could know of it beforehand
        t = _minutes(r["release_line"])
        add(r["date"], t)
        if r["press_conference"] == "1" and t is not None:
            add(r["date"], t + 30)
    for r in rows("config/calendar_fomc_minutes.csv"):
        add(r["release_date"], _minutes(r["time_et"]))
    for p in sorted((root / "config").glob("calendar_*_releases.csv")):
        for r in rows(p.relative_to(root)):
            add(r["release_date"], _minutes(r["time_et"]), oil="eia" in p.name)
    ends, defect = {}, set()
    for r in rows("config/calendar_early_closes.csv"):
        if r["close_ct"].strip():
            ends[r["date"]] = _minutes(r["close_ct"]) + 60 - c.short_day_before
        elif r["kind"] == "data_defect_candidate":
            defect.add(r["date"])
    return [Session(d, min(ends.get(d, c.day_end), c.day_end), tuple(sorted(at.get(d, ()))), d in shut or d in defect)
            for d in days]


def read_days() -> dict[str, tuple[np.ndarray, ...]]:
    """The minute bars of 2020-01-02 to 2023-12-29 through the Vault's own reader, by trading day, from 09:30 New York of
    the day itself. Heavy: under the run lock only."""
    import pandas as pd

    from extended import reader

    df = reader.read_bars(FIRST_DAY, LAST_DAY, columns=["ts", "day", "open", "high", "low", "close"],
                          what="replay check: day table")
    et = pd.to_datetime(df["ts"], unit="s", utc=True).dt.tz_convert("America/New_York")
    day = pd.to_datetime(df["day"]).dt.strftime("%Y-%m-%d")
    minute = et.dt.hour * 60 + et.dt.minute
    keep = (et.dt.strftime("%Y-%m-%d") == day) & (minute >= 9 * 60 + 30)
    px = {k: np.rint(df.loc[keep, k].to_numpy() / TICK).astype(np.int64) for k in ("open", "high", "low", "close")}
    frame = pd.DataFrame({"day": day[keep].to_numpy(), "m": minute[keep].to_numpy(), **px}).sort_values(["day", "m"])
    out = {d: tuple(g[k].to_numpy() for k in ("m", "open", "high", "low", "close")) for d, g in frame.groupby("day")}
    empty = tuple(np.zeros(0, np.int64) for _ in range(5))
    return {d: out.get(d, empty) for d in sorted(day.unique())}


def halt_removed(bars: dict, until: str = "2021-06-28", halt: tuple[int, int] = (16 * 60 + 15, 16 * 60 + 30)) -> dict:
    """The exchange's daily halt, in force before `until`: bars stamped inside it are set aside."""
    return {d: tuple(x[~((b[0] >= halt[0]) & (b[0] < halt[1]))] for x in b) if d < until else b for d, b in bars.items()}


def real_table(root, plans: Sequence[Plan], bars: dict | None = None) -> DayTable:
    """The day table of the real bars for these plans (one conduct for all of them). `bars`: `read_days()`, if read."""
    c = plans[0].conduct
    if any(p.conduct != c for p in plans):
        raise ValueError("one table serves one conduct")
    bars = halt_removed(read_days() if bars is None else bars)
    brackets = [b for p in plans for d, _ in filter(None, (p.first, p.then))
                for b in (d.evaluation, d.days_only, d.big, d.small, d.catch_up)]
    clocks = sorted({NEVER if b.minutes is None else b.minutes for b in brackets})
    return build_table(calendar(root, c, list(bars)), bars, c, clocks, max(b.stop for b in brackets) + 1,
                       max(b.target for b in brackets) + 1)

"""The other firms' half of `extended/replay_compare.py`: their designs from a file, prop-fastlane's export of them in this
repository's words, one deliberate fault for each rule, Topstep's trades through the vendored Topstep classes, and the
places where a rules file's words and the workshop's engine are not the same thing.

Agreement of the two programs is not a proof of a firm's rule: both read the same rules file."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

import numpy as np

from extended import replay_compare as C, replay_sim as S
from extended.replay_firms import FirmDesign, FirmPlan, FirmRules, table_for
from extended.replay_sim import Bracket, Conduct, Year

#: events Lucid does not have
C.EVENT_RULES.update({"activation": "the fee for a funded account, and the month's cap on new ones",
                      "bill": "the evaluation's monthly bill", "payout_fee": "the firm's fee on a small payout"})
WORDS = {"month": "bill", "eval_fail": "lost_evaluation", "funded_blown": "lost_funded", "payout_request": "payout",
         "closed_final": "closed", "payout_cleared": "arrived"}
SAME = {"again": "reset", "days_only": "evaluation"}                 # one word there for two of ours


def load(path: Path | str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rules_of(x: dict) -> FirmRules:
    return FirmRules(**x | {"tiers": tuple(map(tuple, x["tiers"])), "caps": tuple(x["caps"])})


def plans_of(f: dict, firm: str) -> dict[str, FirmPlan]:
    """The designs of one firm in a finalists file."""
    x, out = f["firms"][firm], {}
    for name, d in x["designs"].items():
        b = {k: None if d[k] is None else Bracket(**d[k]) for k in ("evaluation", "days_only", "big", "small", "catch_up")}
        out[name] = FirmPlan(name, FirmDesign(name=name, step_from=float(d["step_from"]), catch_by_need=False, least_ask=float(d["least_ask"]), **b),
                             rules_of(x["rules"]), Conduct(accounts=d["accounts"], news_before=x["news_before"], day_end=x["day_end"], oil_hours=(),
                                                           short_day_before=x["short_day_before"]))
    return out


def spelled(y: Year) -> Year:
    """Our year with the two words the other program does not tell apart."""
    i = C.TRADE.index("role")
    return Year([(*t[:i], SAME.get(t[i], t[i]), *t[i + 1:]) for t in y.trades], [(*e[:4], SAME.get(e[4], e[4]), e[5]) for e in y.events], y.cash, y.books)


def years_of_export(folder: Path | str, name: str, ends: str, day_end: int) -> tuple[dict, dict[int, Year], np.ndarray, np.ndarray]:
    """(meta, a `Year` a user, coins, start sessions). Spellings as in `replay_compare.years_of_export`: a whole day there is no
    time limit here, and a trade closed at the day's end or before news is free one minute later there."""
    folder = Path(folder)
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    f = folder / f"{name}_{ends}.npz"
    if hashlib.sha256(f.read_bytes()).hexdigest() != meta["files"][f.name]:
        raise ValueError(f"{f.name} is not the file its meta.json names")
    with np.load(f, allow_pickle=False) as z:
        x = {k: z[k] for k in z.files}
    T = {k: i for i, k in enumerate(meta["trade"])}
    n = len(meta["starts"])
    trades: list[list] = [[] for _ in range(n)]
    tr = x["trades"]
    for g in tr[np.lexsort((tr[:, T["entry"]], tr[:, T["day"]], tr[:, T["user"]]))].tolist():
        kind, net, clock = meta["kinds"][int(g[T["kind"]])], g[T["result"]], int(g[T["minutes"]])
        entry, out_at = int(g[T["entry"]]), int(g[T["exit"]])
        word = ("lost" if g[T["race"]] else "closed") if kind == "end" else ("won" if kind == "target" else "lost") if ends == "real" else "won" if net > 0 else "lost"
        if kind == "end" and (out_at - entry < clock or out_at > day_end):
            out_at -= 1
        trades[int(g[0])].append((int(g[T["day"]]), int(g[T["slot"]]), int(g[T["account"]]), 0, meta["roles"][int(g[T["role"]])], entry, int(g[T["side"]]),
                                  int(g[T["minis"]]), int(g[T["micros"]]), g[T["stop"]], g[T["target"]], 0 if clock == C.WHOLE_DAY else clock,
                                  g[T["level"]], word, out_at, net, g[T["balance"]]))
    events: list[list] = [[] for _ in range(n)]
    for u, day, slot, acct, k, amount in x["events"].tolist():
        w = meta["events"][int(k)]
        if w in ("payout_fee", "activation") and not amount:
            continue                                                  # a fee of nothing, noted there
        events[int(u)].append((int(day), int(slot), int(acct), 0, WORDS.get(w, w), amount))
    return meta, {u: Year(trades[u], events[u], x["cash"][u, 1:]) for u in range(n)}, x["coins"], np.array(meta["starts"])


def by_rounding(year: Year, d: C.Difference) -> bool:
    """The first difference comes from an account of `year` (made with books=True) that stood exactly on its loss limit that
    evening. A limit that is touched is lost, so the replay closes it; the workshop compares two binary numbers that may be
    a billionth of a cent apart, and closes it a day later. The replay keeps to the rule; the difference stays counted."""
    return any(b[0] == d.day and b[1] == d.slot and abs(b[9] - b[10]) < 1e-6 for b in year.books)


# --------------------------------------------------------------------------------------- one deliberate fault for each rule
def _rule(**kw):
    return lambda p: replace(p, rules=replace(p.rules, **kw))


def _sheet(**kw):
    def change(p):
        d = p.design
        return replace(p, design=replace(d, **{k: replace(getattr(d, k), **v) if isinstance(v, dict) else v for k, v in kw.items()}))
    return change


def _habit(**kw):
    return lambda p: replace(p, conduct=replace(p.conduct, **kw))


@dataclass(frozen=True)
class Fault:
    change: Callable[[FirmPlan], FirmPlan]
    has: Callable[[FirmPlan], bool]                                   # the plan has such a rule
    table: bool = False


def _always(p):
    return True


def _cut(p: FirmPlan) -> bool:
    """A size of the sheet is over the firm's limit at a balance where the sheet says to trade it."""
    d, t = p.design, p.rules.tiers
    at = [n for a, n in t if d.step_from >= a or a <= 0][-1]
    return any(b and b.minis + b.micros / 10 > most for b, most in ((d.big, t[0][1]), (d.small, at), (d.catch_up, at)))


def _smaller(b: Bracket) -> dict:
    n = b.minis * 10 + b.micros - 1
    return {"minis": n // 10, "micros": n % 10}


FAULTS: dict[str, Fault] = {
    # rules the replay did not play for Lucid
    "the evaluation is billed every month": Fault(_rule(monthly=False), lambda p: p.rules.monthly),
    "a lost evaluation is bought again at the full price": Fault(_rule(reset_price=50.0), lambda p: p.rules.reset_price is None),
    "the purchases of a month": Fault(lambda p: _rule(buys_a_month=p.rules.buys_a_month - 1)(p), lambda p: p.rules.buys_a_month is not None),
    "what counts as one of the month's purchases": Fault(lambda p: _rule(resets_count=not p.rules.resets_count)(p), lambda p: p.rules.buys_a_month is not None),
    "the new funded accounts of a month": Fault(lambda p: _rule(passes_a_month=p.rules.passes_a_month // 2)(p), lambda p: p.rules.passes_a_month is not None),
    "the fee for a funded account": Fault(lambda p: _rule(activation=p.rules.activation + 1)(p), lambda p: p.rules.activation > 0),
    "a day that counts in the evaluation": Fault(_rule(eval_day_min=1550.0), lambda p: p.rules.eval_day_min > 0),
    "the evaluation's daily limit": Fault(lambda p: _rule(eval_day_limit=p.rules.eval_day_limit + 50)(p), lambda p: p.rules.eval_day_limit is not None),
    "what the evaluation's daily limit ends": Fault(lambda p: _rule(eval_day_kind="ends_day" if p.rules.eval_day_kind != "ends_day" else "ends_account")(p),
                                                    lambda p: p.rules.eval_day_limit is not None),
    "the funded account's daily limit": Fault(lambda p: _rule(funded_day_limit=p.rules.funded_day_limit + 50)(p), lambda p: p.rules.funded_day_limit is not None),
    "what the funded account's daily limit ends": Fault(lambda p: _rule(funded_day_kind="ends_account")(p), lambda p: p.rules.funded_day_limit is not None),
    "a size once reached is kept": Fault(_rule(tiers_keep=False), lambda p: p.rules.tiers_keep),
    "a size is cut to the firm's limit": Fault(_rule(tiers=((0.0, 99.0),)), lambda p: _cut(p)),
    "the days between payouts": Fault(lambda p: _rule(pay_days=p.rules.pay_days + 1)(p), lambda p: p.rules.pay_days > 0),
    "the day of the request does not count": Fault(_rule(not_request_day=False), lambda p: p.rules.not_request_day),
    "only what is above the buffer is paid": Fault(lambda p: _rule(buffer=p.rules.buffer - 100)(p), lambda p: p.rules.buffer > 0),
    "the least balance for a payout": Fault(_rule(least_balance=3500.0), lambda p: p.rules.least_balance > 0),
    "the first payout needs no profit since": Fault(lambda p: _rule(first_exempt=not p.rules.first_exempt)(p), lambda p: p.rules.profit_since and
                                                     p.rules.profit_since_over > p.rules.buffer + max(p.rules.pay_min, p.design.least_ask)),
    "the profit since the last payout": Fault(lambda p: _rule(profit_since_over=p.rules.profit_since_over + 300)(p), lambda p: p.rules.profit_since),
    "the best day once funded": Fault(_rule(best_share=None), lambda p: p.rules.best_share is not None),
    "what the best day is measured against": Fault(lambda p: _rule(best_base="cycle" if p.rules.best_base == "gross" else "gross")(p), lambda p: p.rules.best_share is not None),
    "payouts that may grow": Fault(lambda p: _rule(caps=p.rules.caps[:1])(p), lambda p: len(p.rules.caps) > 1),
    "a payout's steps": Fault(_rule(step=0.0), lambda p: p.rules.step > 0),
    "the fee on a small payout": Fault(lambda p: _rule(payout_fee=p.rules.payout_fee + 1)(p), lambda p: p.rules.payout_fee > 0),
    "which payouts are small": Fault(_rule(payout_fee_up_to=600.0), lambda p: p.rules.payout_fee > 0),
    "the least payout the user asks for": Fault(_sheet(least_ask=0.0), lambda p: p.design.least_ask > p.rules.pay_min),
    "an account ends with its last payout": Fault(lambda p: _rule(max_payouts=p.rules.max_payouts - 1)(p), lambda p: p.rules.max_payouts is not None),
    # the rules Lucid has too, at this firm's values
    "the price of an evaluation": Fault(lambda p: _rule(eval_price=p.rules.eval_price + 1)(p), _always),
    "the price of a reset": Fault(lambda p: _rule(reset_price=p.rules.reset_price + 1)(p), lambda p: p.rules.reset_price is not None),
    "the evaluation's profit goal": Fault(_rule(eval_target=3100.0), _always),
    "the evaluation's best day": Fault(lambda p: _rule(eval_best_share=p.rules.eval_best_share - 0.05)(p), lambda p: p.rules.eval_best_share is not None),
    "the evaluation's least days": Fault(lambda p: _rule(eval_min_days=p.rules.eval_min_days + 2)(p), _always),
    "the evaluation's loss limit": Fault(_rule(eval_loss=1900.0), _always),
    "where the evaluation's limit stops": Fault(_rule(eval_lock=-700.0), _always),
    "the funded loss limit": Fault(_rule(funded_loss=2100.0), _always),
    "where the funded limit stops": Fault(lambda p: _rule(funded_lock=p.rules.funded_lock + 200)(p), _always),
    "the limit after a payout": Fault(lambda p: _rule(floor_after_payout=p.rules.floor_after_payout + 100)(p), lambda p: p.rules.floor_after_payout is not None),
    "the winning days": Fault(lambda p: _rule(win_days=p.rules.win_days - 1)(p), lambda p: p.rules.win_days > 0),
    "what a winning day is": Fault(lambda p: _rule(win_day_min=3 * p.rules.win_day_min)(p), lambda p: p.rules.win_days > 0),
    "the share of the balance": Fault(lambda p: _rule(pay_share=p.rules.pay_share + 0.1)(p), lambda p: p.rules.pay_share is not None),
    "a payout's most": Fault(lambda p: _rule(caps=tuple(x - 100 for x in p.rules.caps))(p), lambda p: p.rules.caps[0] < 1e5),
    "a payout's least": Fault(lambda p: _rule(pay_min=p.rules.pay_min + 1000)(p), lambda p: p.rules.pay_min >= p.design.least_ask and p.rules.pay_min > 0),
    "the user's share": Fault(lambda p: _rule(split=p.rules.split - 0.1)(p), _always),
    "the days aside after a payout": Fault(lambda p: _rule(payout_lag=p.rules.payout_lag + 1)(p), _always),
    "a mini's commission": Fault(lambda p: _rule(cost_mini=p.rules.cost_mini + 0.5)(p), _always),
    "a micro's commission": Fault(lambda p: _rule(cost_micro=p.rules.cost_micro + 0.1)(p), lambda p: any(b and b.micros for b in (p.design.evaluation, p.design.big, p.design.small, p.design.catch_up))),
    # the sheet, the user's habits and the fills
    "the evaluation's size": Fault(_sheet(evaluation={"minis": 1}), lambda p: p.design.evaluation.minis > 1),
    "the evaluation's stop": Fault(_sheet(evaluation={"stop": 15.0}), _always),
    "the evaluation's target by what is missing": Fault(_sheet(need_target=False), _always),
    "the evaluation's time limit": Fault(_sheet(evaluation={"minutes": 60}), _always, True),
    "the big trade's size": Fault(lambda p: _sheet(big=_smaller(p.design.big))(p), _always),
    "the big trade's stop": Fault(_sheet(big={"stop": 15.0}), _always),
    "the big trade's target": Fault(_sheet(big={"target": 25.0}), _always),
    "the big trade's time limit": Fault(_sheet(big={"minutes": 60}), _always, True),
    "the level for the small trade": Fault(lambda p: _sheet(step_from=p.design.step_from + 300)(p), _always),
    "the small trade's size": Fault(lambda p: _sheet(small=_smaller(p.design.small))(p), _always),
    "the small trade's stop": Fault(_sheet(small={"stop": 20.0}), _always),
    "the small trade's target": Fault(_sheet(small={"target": 20.0}), _always),
    "the small trade's time limit": Fault(_sheet(small={"minutes": 60}), _always, True),
    "the catch-up trade": Fault(_sheet(catch_up=None), lambda p: p.design.catch_up is not None),
    "the number of accounts": Fault(lambda p: _habit(accounts=p.conduct.accounts - 1)(p), _always),
    "the first turn moves on by one a day": Fault(_habit(turn=0), _always),
    "entries on the quarter hours": Fault(_habit(mark_every=30), _always, True),
    "the first entry": Fault(_habit(first_entry=9 * 60 + 45), _always, True),
    "the last entry": Fault(_habit(last_entry_before=180), _always, True),
    "the pause before news": Fault(_habit(news_before=60), _always, True),
    "the pause after news": Fault(_habit(news_after=29), _always, True),
    "closed before news": Fault(_habit(news_close=5), _always, True),
    "the day's close": Fault(lambda p: _habit(day_end=p.conduct.day_end - 30)(p), _always, True),
    "a short day's close": Fault(_habit(short_day_before=40), _always, True),
    "the entry fills a tick worse": Fault(_habit(entry_slip=0), _always, True),
    "a stop fills two ticks worse": Fault(_habit(stop_slip=1), _always),
    "a close by the clock fills a tick worse": Fault(_habit(clock_slip=0), _always),
    "a target needs a tick through": Fault(_habit(through=0), _always, True),
}


# ------------------------------------------------------------------ the places where the words and the engine differ in meaning
@dataclass(frozen=True)
class Strict:
    """The firm's words played to the letter, beside how the workshop plays them."""
    change: Callable[[FirmPlan], FirmPlan]
    has: Callable[[FirmPlan], bool] = _always
    table: bool = False                                               # needs a day table of its own
    no_holidays: bool = False


STRICT: dict[str, dict[str, Strict]] = {
    "Topstep": {"purchases counted by the calendar month": Strict(lambda p: replace(p, month="calendar")),
                "flat 15 minutes before a short day's close": Strict(_habit(short_day_before=15), table=True)},
    "TradeDay": {"flat 10 minutes before a short day's close": Strict(_habit(short_day_before=10), table=True)},
    "Tradeify": {"purchases counted in any 30 days": Strict(lambda p: replace(p, month="rolling"))},
    "Take Profit Trader": {"new funded accounts counted in any 30 days": Strict(lambda p: replace(p, month="rolling")),
                           "no payout asked for that the fee takes whole": Strict(lambda p: replace(p, ask_at_a_loss=False),
                                                                                  lambda p: p.design.least_ask <= p.rules.payout_fee / p.rules.split)},
    "DayTraders": {"no trade on an exchange holiday": Strict(lambda p: p, table=True, no_holidays=True)},
}
FOR_ALL = {"the account's loss level to the tick": Strict(_habit(level="tick"))}


def holidays(path: Path | str) -> set[str]:
    """The days `config/calendar_early_closes.csv` calls a holiday: the stock market is shut, the futures close at 13:00."""
    import csv

    with open(path, encoding="utf-8") as fh:
        return {r["date"] for r in csv.DictReader(x for x in fh if not x.startswith("#")) if r["kind"] == "holiday"}


def day_table(root: Path, plans: list[FirmPlan], bars: dict, *, shut: set[str] = frozenset(), sessions: int | None = None) -> S.DayTable:
    """The day table of the real bars for these plans; `shut`: days without an entry; `sessions`: the first so many only."""
    days = list(bars)[:sessions]
    ss = [replace(s, closed=True) if s.day in shut else s for s in S.calendar(root, plans[0].conduct, days)]
    return table_for(ss, S.halt_removed({d: bars[d] for d in days}), plans)


def cost(played: np.ndarray, strict: np.ndarray) -> dict:
    """What the strict reading costs, from the same users' cash at 12 months: the typical user (the middle one), the unlucky
    one (one in ten does worse), and the mean change with its standard error. Dollars."""
    d = strict - played
    return {"users whose year changes": int((np.abs(d) > 0.005).sum()), "users": len(d),
            "typical": [round(float(np.median(x))) for x in (played, strict)], "unlucky": [round(float(np.quantile(x, 0.1))) for x in (played, strict)],
            "mean": [round(float(x.mean())) for x in (played, strict)], "mean change": round(float(d.mean())),
            "its standard error": round(float(d.std(ddof=1) / len(d) ** 0.5)) if len(d) > 1 else None}


# --------------------------------------------------------------------------------------------- Topstep's vendored account classes
def topstep_terms_beside(r: FirmRules) -> list[tuple[str, object, object]]:
    """(rule, ours, the vendored ledger's) where the two are not the same. Needs the vendored tree on the path."""
    import yaml
    from propedge.campaign.payout_method import payout_method_terms, rules_for_method
    from propedge.contract.rules import load_rules

    t, led, pay = rules_for_method("aeropay"), load_rules(), payout_method_terms("aeropay")
    fills = yaml.safe_load((Path(__file__).resolve().parents[1] / "vendor/stage2/config/fills.yaml").read_text(encoding="utf-8"))
    comm = fills["round_turn_by_instrument"]["values"]
    pairs = [("goal", r.eval_target, t.profit_target), ("evaluation loss limit", r.eval_loss, t.mll), ("evaluation lock", r.eval_lock, t.combine_mll_lock_at),
             ("best day", r.eval_best_share, t.consistency_max_day_frac), ("evaluation size", r.eval_minis, float(led.value("combine_position_size_limit"))),
             ("ladder", r.tiers, tuple(tuple(map(float, x.split(":"))) for x in str(led.value("funded_scaling_plan")).split(","))),
             ("funded loss limit", -r.funded_loss, t.xfa_mll_start), ("funded lock", r.funded_lock, t.xfa_lock_at), ("limit after a payout", r.floor_after_payout, t.xfa_lock_at),
             ("winning days", r.win_days, t.std_winning_days), ("winning day", r.win_day_min, t.std_winning_day_min), ("share of the balance", r.pay_share, t.payout_max_frac_of_balance),
             ("most", r.caps, (t.std_cap,)), ("least", r.pay_min, t.payout_min), ("split", r.split, t.profit_split), ("profit since the last payout", r.profit_since, t.require_profit_since_payout),
             ("price a month", r.eval_price, t.subscription), ("trading days in a month", 21, t.billing_days), ("reset", r.reset_price, t.reset_fee), ("funded account's fee", r.activation, t.activation),
             ("payout fee", r.payout_fee, pay.fee), ("days until paid", r.payout_lag, pay.lag_days), ("mini", r.cost_mini, comm["NQ"]), ("micro", r.cost_micro, comm["MNQ"])]
    return [x for x in pairs if x[1] != x[2]]


def tie_topstep(year: Year, plan: FirmPlan) -> tuple[int, list[str]]:
    """Every evening of every account of `year` (made with books=True) through the vendored `CombineAccount` and
    `FundedAccount` at their own rules: balance, loss limit, pass, loss, winning days, payout and its amount. The days an
    account stands aside are stepped there too, without a trade: the first of them is that engine's payout request day."""
    from types import SimpleNamespace

    from propedge.campaign.lockstep import CombineAccount, FundedAccount
    from propedge.campaign.payout_method import rules_for_method

    rules, accounts, bad, n = rules_for_method("aeropay"), {}, [], 0
    policy = SimpleNamespace(trades_per_day=1, stop_day_on_win=False, stop_day_on_loss=False, payout_path="standard", payout_frac=1.0, keep_balance=0.0)
    passed = {(e[0], e[1]) for e in year.events if e[4] == "pass"}
    for day, slot, number, _, funded, made, lost, asked, _, balance, floor, wins, payouts in year.books:
        key = (number, funded)
        if key not in accounts:
            draw = C._Told()
            accounts[key] = [draw, FundedAccount(index=number, activation_day=day - 1, draw=draw, horizon_days=10**6, floor_start=rules.xfa_mll_start) if funded
                             else CombineAccount(index=number, purchase_day=day - 1, draw=draw, floor_start=-rules.mll), day - 1]
        draw, a, last = accounts[key]
        where = f"day {day}, place {slot}"
        n += 1
        for d in range(last + 1, day):                                # the days aside
            draw.next = float("nan")
            if not funded or a.trade_day(rules, policy, rules.std_cap, d - a.start_day, d) is not None:
                bad.append(f"{where}: a day without the account")
        accounts[key][2] = day
        draw.next = float("nan") if made is None else float(made)
        if not funded:
            a.trade_day(rules, policy, day - a.start_day, day)
            got, want = (a.failed, a.passed), (lost, (day, slot) in passed)
        else:
            paid = a.trade_day(rules, policy, rules.std_cap, day - a.start_day, day)
            got, want = (a.closed, round(paid or 0.0, 6)), (lost, round(asked * rules.profit_split, 6))
        if got != want:
            bad.append(f"{where}: {'lost, paid' if funded else 'lost, passed'} {got} there, {want} here")
        elif not lost:
            here, there = ((balance, floor, wins, payouts), (a.B, a.F, a.win_days, a.n_payouts)) if funded else ((balance, floor), (a.B, a.F))
            if max(abs(x - y) for x, y in zip(here, there)) > 1e-6:
                bad.append(f"{where}: {there} there, {here} here")
    return n, bad

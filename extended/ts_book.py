"""Q-294, Q-296: the trigger screen's book, its walk, costs and zero-edge value (F-15 sections 5 and 9) -- one variant's
trades of one session.

    from extended import ts_book as TB
    book = TB.Book()                                           # the five accounts' rotation, kept across sessions
    day = TB.book_day(trigger, side_of, data, i, ctx, stop=..., w=1.0, costs=costs, book=book)
    day.trades                                                 # rows: fill, exit, kind, net R, r0, the excess, ...

**The book** (section 5, the operator's rules): a session's admitted offers (`triggers.admit`) are taken in order of
their live slot, one group at a time (an offer alone, or a one-cancels-other group, `components._groups`); a group is
placed only when no position is open, no order of the variant is working, at least `triggers.GAP_MINUTES` have passed
since the last exit **and an account is free**: five accounts in all, each trading at most once a session, each taken
trade going to the next account in rotation that has not traded that session (the rotation kept across sessions by
`Book`); so at most five trades a session and never two positions at once, same or opposite side. An offer arriving
while busy is skipped (`position`, `order`, `gap`, or `accounts` when all five have traded), counted. An unfilled group
keeps the variant busy until its last working stretch ends (`Execution.busy_until`); a group's members filling on one
bar book the worse walked trade (`components._worse`) and stay busy to the later exit -- the library's own chain rules
(`components.schedule_day`, E-223 M-6, B-1), with the side from the variant's own rule (`side_of`), never the coin.
**Accounts are a counting device only**: no balance, rule or payout. A filled group uses an account; an unfilled one
uses none (an interpretation: the declaration's "each taken trade goes to the next account").

**The stop** (section 5): k x T_s(d) through `survey_route.stop_on` -- the caps checked unrounded, whole ticks half up
(`vol_descriptive.band_ticks`) -- with the caps `lever_space.stop_caps()` and, the screen having no state risks, the
band set to the caps themselves (an interpretation: `stop_on` needs a band, the declaration names only the caps); a
stop refused (`no_trail`, `below_floor`, `above_cap`) stands the offer aside, counted, using nothing. The target is
floor(w x stop) ticks (`walker.target_ticks`). **The walk** is `triggers.JOURNEY` through `triggers.execute` (windows
cancel working orders, a position open at a window's start booked by `window_flatten_trade`).

**r0, the zero-edge value at the least cost** (section 9, the lead's RB-2 ruling): gross zero, less the entry ticks
(one on a market fill, none on a resting fill, `walker.Costs`), the fee at the stop and the least exit ticks
(`walker.EXIT_TICKS`: the target's, none), over the stop in R -- `-cost_r(TARGET, ...)`; no volatility, no walk. The
excess is e = net R - r0.

**K3's realised risk** (an interpretation: Stage 2 D-308 is cited without a formula for a one-contract screen): the
rounded stop S ticks against the intended k x T_s(d), within 10 % when |S x tick - k T| <= 0.1 k T.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import date
from typing import Any, Callable, Mapping, Sequence

from extended import components as C
from extended import triggers as T
from extended import walker as W

TASK = "Q-296"
SKIPS = ("position", "order", "gap", "accounts")


@dataclass
class Book:
    """The five accounts' rotation, kept across a variant's sessions (a counting device only)."""

    accounts: int = 5
    next_account: int = 0

    def take(self, used: set[int]) -> int | None:
        for k in range(self.accounts):
            a = (self.next_account + k) % self.accounts
            if a not in used:
                self.next_account = (a + 1) % self.accounts
                return a
        return None


@dataclass
class Day:
    date: str
    session: int
    trades: list[dict[str, Any]] = field(default_factory=list)
    refused: list[tuple[T.Offer, str]] = field(default_factory=list)
    skipped: list[tuple[T.Offer, str]] = field(default_factory=list)
    unfilled: list[tuple[T.Offer, str]] = field(default_factory=list)
    stood_aside: list[tuple[T.Offer, str]] = field(default_factory=list)
    admitted: int = 0


def r0(stop_ticks: int, order_kind: str, costs: W.Costs) -> float:
    """Section 9's zero-edge value at the least cost a trade can pay (the module docstring)."""
    return -float(W.cost_r([W.TARGET], int(stop_ticks), entry_ticks=costs.entry_ticks(order_kind), costs=costs)[0])


def r0_twice(stop_ticks: int, order_kind: str, costs: W.Costs) -> float:
    """Mutation (iv) of section 17 (the calibration's only): r0 charging the costs twice."""
    return 2.0 * r0(stop_ticks, order_kind, costs)


def stop_for(k: float, trail_pts: float, caps: Mapping[str, Any]) -> tuple[int | None, str]:
    """(stop ticks, '') or (None, the stand-aside reason): `survey_route.stop_on` with the caps as the band."""
    from extended import survey_route as SR

    c = dict(caps)
    c.setdefault("band_lo_ticks", int(c["floor_ticks"]))
    c.setdefault("band_hi_ticks", int(c["cap_ticks"]))
    return SR.stop_on(float(k), float(trail_pts), c)


def week_key(day: str, shift_days: int = 0) -> tuple[int, int]:
    """The ISO week (year, week) of a session's trading date (section 9); `shift_days` the calibration's mutation (ii)."""
    d = date.fromordinal(date.fromisoformat(str(day)).toordinal() + int(shift_days))
    y, w, _ = d.isocalendar()
    return int(y), int(w)


def _row(variant: str, ex: T.Execution, ctx: T.DayContext, account: int, stop: int, w: float, costs: W.Costs | None,
         tie: bool, intended_pts: float | None, rule: str) -> dict[str, Any]:
    tr = ex.trade
    kind = int(tr.rule.kind[0])
    net = None if tr.rule.net_r is None else float(tr.rule.net_r[0])
    z = r0(stop, tr.order.kind, costs) if costs is not None else None
    risk_ok = (True if intended_pts is None else
               abs(int(stop) * W.TICK - float(intended_pts)) <= 0.1 * float(intended_pts) + 1e-12)
    resting = bool(tr.fill.resting)
    return {"variant": variant, "date": ctx.date, "year": ctx.date[:4], "session": int(ctx.session),
            "account": int(account), "source": ex.offer.source, "tag": ex.offer.tag, "rule": rule,
            "alert": int(ex.offer.alert), "live": int(tr.order.live), "order_kind": tr.order.kind,
            "side": int(ex.side), "fill_slot": ex.fill_slot, "fill_price": float(tr.fill.price), "resting": resting,
            "stop_ticks": int(stop), "w": float(w), "target_ticks": W.target_ticks(w, stop), "kind": W.KIND_CODE[kind],
            "exit_slot": ex.exit_slot, "window_flatten": bool(ex.window_flatten), "unresolved": kind == W.FLATTEN,
            "gross_ticks": int(tr.rule.gross[0]), "net_r": net, "r0": z,
            "excess": None if net is None or z is None else net - z, "oco_tie": bool(tie), "risk_ok": bool(risk_ok)}


def book_day(trigger: Any, side_of: Callable[[T.Offer], int], data: Any, i: int, ctx: T.DayContext, *,
             w: float, costs: W.Costs | Callable[[int], W.Costs] | None, book: Book, variant: str = "", stop: int | None = None,
             stop_of: Callable[[T.Offer], tuple[int | None, str, float | None]] | None = None,
             rules: W.Rules = T.JOURNEY, rule: str = "") -> Day:
    """One variant's session under the book (the module docstring). The stop is `stop` (fixed ticks, the
    calibration's) or `stop_of(offer) -> (ticks or None, reason, intended points)` (the screen's k x T_s(d))."""
    hist = data.hist if hasattr(data, "hist") else data
    if hist.days[i] != ctx.date:
        raise ValueError(f"the day's context is {ctx.date}, the history's day {i} is {hist.days[i]}")
    out = Day(ctx.date, int(ctx.session))
    if not (ctx.void or ctx.fomc):                       # the library's m-3 guard (components.schedule_day)
        last = W.last_bar(hist.o[i])
        if last is None or last < int(rules.walk_end):
            raise C.DayRefused(f"{ctx.date}: the day's last bar ends at slot {last}, before the walk's end; such a day "
                               "is voided by the calendar")
    offers = trigger.offers(data, i, ctx)
    kept, refused = T.admit(offers, ctx)
    out.refused += refused
    out.admitted = len(kept)
    for o in kept:
        T.check_latency(o, T.REFERENCE_L)               # section 5: never live less than five minutes after its alert
    used: set[int] = set()
    busy: list[tuple[int, int, str]] = []
    free_at = -1
    for grp in C._groups([(0, o) for o in kept]):
        offs = [o for _, o in grp]
        live = int(offs[0].live)
        if live < free_at:
            reason = next(lbl for a, b, lbl in busy if a <= live < b)
            out.skipped += [(o, reason) for o in offs]
            continue
        if len(used) >= book.accounts:
            out.skipped += [(o, "accounts") for o in offs]
            continue
        if stop is not None:
            S, why, want = int(stop), "", None
        else:
            S, why, want = stop_of(offs[0])
        if S is None:
            out.stood_aside += [(o, why) for o in offs]
            continue
        cst = costs(int(S)) if callable(costs) else costs
        exs = [T.execute(o, int(side_of(o)), hist, i, ctx, int(S), float(w), rules=rules, costs=cst) for o in offs]
        filled = [e for e in exs if e.filled]
        if filled:
            first_bar = min(e.trade.fill.bar for e in filled)
            tied = [e for e in filled if e.trade.fill.bar == first_bar]
            win = min(tied, key=C._worse)
            end = max(e.exit_slot for e in tied)
            acct = book.take(used)
            used.add(acct)
            out.trades.append(_row(variant, win, ctx, acct, int(S), float(w), cst, len(tied) > 1, want, rule))
            for e in exs:
                if e is not win:
                    out.unfilled.append((e.offer, "oco_tie_cancelled" if any(e is x for x in tied) else "oco_cancelled"))
            busy = [(live, first_bar, "order"), (first_bar, end, "position"), (end, end + T.GAP_MINUTES, "gap")]
            free_at = end + T.GAP_MINUTES
        else:
            out.unfilled += [(e.offer, f"{e.trade.fill.status}:{e.trade.fill.reason}") for e in exs]
            ends = [b for b in (e.busy_until for e in exs) if b is not None]
            if ends:
                busy = [(live, max(ends), "order")]
                free_at = max(ends)
    for a, b in zip(out.trades, out.trades[1:]):
        if int(b["fill_slot"]) < int(a["exit_slot"]) + T.GAP_MINUTES:
            raise C.OverlapRefused(f"{ctx.date}: two positions of variant {variant} overlap")
    if len({t["account"] for t in out.trades}) != len(out.trades) or len(out.trades) > book.accounts:
        raise C.OverlapRefused(f"{ctx.date}: an account traded twice in one session")
    return out


__all__ = ["TASK", "SKIPS", "Book", "Day", "r0", "r0_twice", "stop_for", "week_key", "book_day"]

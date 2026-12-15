"""Q-282 (E-372 (7), E-384 (1); ROADMAP Stage 2): Topstep's daily loss limit **election**, modelled on the survey's
path -- the $1,000 daily loss limit chosen at Combine checkout, carried into the funded account (XFA), fixed for the
account's life, with both payout caps doubled.

    from extended import dll_election as DE
    e = DE.election_terms(rules)                 # the verified entry, the ledger's amount, the quoted caps
    rules2 = DE.elected_rules(rules, e)          # the payout caps doubled -- read only at a payout request
    C = DE.elected_class(CombineAccount, e.dll)  # every evaluation bought carries the limit from its first session
    F = DE.elected_class(FundedAccount, e.dll)   # every funded account (an activation, a Back2Funded reactivation)
    draw = DE.ElectedDraw(draw, e)               # the account's draw under the election (the day's end, below)

**The rule's one source** is the verified entry `dll_offer_status` of this repository's record
(`config/rules_extended.yaml`; articles 8284233, 10490293, 14289835, read 2026-12-06), loaded through
`levers_terms.record_value` (which refuses an entry not `verified`). Its value must carry the terms
`offered_at_combine_checkout_only` and `doubles_both_payout_caps`, or the election refuses. The limit's amount is
Stage 2's verified `dll_amount_50k` (10490293), held equal to the entry's quoted "$50K Account: $1,000"; the doubled
caps are the entry's quoted 50K rows ("Standard | $2,000 | $4,000", "Consistency | $3,000 | $6,000"), each row's
current cap held equal to the engine's (`rules.std_cap`, `rules.cons_cap`, Stage 2's verified `xfa_std_cap` and
`xfa_cons_cap`) and its "With DLL" cap held to twice it ("doubles"). Nothing is typed: a changed page or ledger
refuses here.

**What the election changes, and nothing else** (the vendored engine's own DLL mechanics, `lockstep.py` 455-500,
708-760; the RTP's limit uses the same fields):

* **the limit on every account** -- an evaluation from its purchase (a reset keeps it: `CombineAccount.reset` with no
  RTP limit leaves `dll` as it was), a funded account from its activation (the limit "is fixed and carried into your
  XFA"), a Back2Funded reactivation (the copied path's reactivation passes `dll=a.dll`). The engine then hands each
  draw the nearer barrier -- min(the cushion to the trailing floor, the limit less the day's realised loss) --
  liquidates a trade at the limit, and **ends the session** once the day has lost the limit: not a violation, the
  account trades again the next session ("Triggering it is not a rule violation"; "No new trades until 5 PM CT next
  session");
* **the payout cap** -- both paths' per-request caps doubled (`elected_rules`): the engine reads the cap only at a
  payout request (`FundedAccount.trade_day`'s `min(payout_max_frac_of_balance x B, cap)`);
* **a trade sized to zero where the day's room binds ends the day** (`ElectedDraw`): where the room the sizing cuts to
  (the evaluation's D-313 room cap; A17's funded cut, `survey_replay.StateSizedDraw`) is the day's room and it buys no
  micro, no later slot of that session is offered to the account -- the day stops, never the account. Where the
  floor's room binds, the vendored rules stand (D-318's out-of-room end on an evaluation).

**The redraw's barrier** is unchanged in kind (`three_way_baseline.RaceOver._law`): the race's loss barrier
L = min(l, c - e - x_stop), fractional, never rounded (E-237), with c the room the engine hands the draw -- the binding
one, the floor's or the day's -- so no exit books past the day's limit or the floor; a fill whose L_fill is not above
`EPS` fails the account where the floor binds and ends the day where the limit binds (`day_end`).

**Not modelled** (recorded, not chosen): the Responsible Trading Advantage's discount on the No Activation Fee Combine
(the entry's note: "$10 off" the 50K NAF Combine, "Discount recurs monthly"; no verified key of its own, and
`back2funded_dll_discount` is never loaded, `levers_terms.NEVER_LOADED`) -- the election runs at the path's undiscounted
prices, the conservative side; and the offer's "limited time" with no published end date (the record's value).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Any

import numpy as np

TASK = "Q-282"
#: the verified entry of this repository's record (config/rules_extended.yaml), the election's one rule source
RULE_KEY = "dll_offer_status"
#: Stage 2's verified ledger key of the 50K limit's amount (10490293), held to the entry's quote
AMOUNT_KEY = "dll_amount_50k"
#: the terms the entry's value must carry
TERMS = ("offered_at_combine_checkout_only", "doubles_both_payout_caps")
#: "doubles": the "With DLL" cap over the current one, held on both quoted 50K rows
DOUBLES = 2.0
#: the design's key for the election (the lever space's A14, "daily-loss-limit election", `lever_space.py` 910) and
#: its levels: `none` (the base: nothing elected, the path unchanged) and `elected`
DESIGN_KEY = "A14"
BASE = "none"
ELECTED = "elected"
LEVELS = (BASE, ELECTED)
#: the tolerance of the binding test (the day's room is the nearer barrier when the cushion exceeds it by more)
EPS = 1e-9
TEXT = ("the $1,000 daily loss limit elected at Combine checkout, carried into the funded account and fixed for its "
        "life; both payout caps doubled; a day that reaches the limit stops trading to the next session (not a "
        "violation); a trade sized to zero against the day's room ends the day")


class ElectionRefused(ValueError):
    """The election cannot be stood behind: the entry is not verified, its terms or quotes changed, or a draw, an
    account or a job does not carry it consistently."""


def level(cell: Any) -> str:
    """A14's level from a design's cell (a 1-tuple a fixed cell; None the base), refused unless one of `LEVELS`."""
    cell = cell[0] if isinstance(cell, (tuple, list)) and len(cell) == 1 else cell
    cell = BASE if cell is None else cell
    if cell not in LEVELS:
        raise ElectionRefused(f"REFUSED (Q-282): A14 is one of {LEVELS}, got {cell!r}")
    return str(cell)


@dataclass(frozen=True)
class Election:
    """The election's terms: the daily loss limit, both doubled caps, and where each was read."""

    dll: float
    std_cap: float
    cons_cap: float
    source: str

    def cap(self, payout_path: str) -> float:
        if payout_path == "standard":
            return float(self.std_cap)
        if payout_path == "consistency":
            return float(self.cons_cap)
        raise ElectionRefused(f"REFUSED (Q-282): no payout path {payout_path!r}")


def _money(s: str) -> float:
    return float(s.replace(",", ""))


def _row(quote: str, path: str) -> tuple[float, float]:
    m = re.search(r'"\$50K \| ' + path + r' \| \$([\d,]+) \| \$([\d,]+)"', quote)
    if m is None:
        raise ElectionRefused(f"REFUSED (Q-282): the entry {RULE_KEY} quotes no 50K {path} row of the cap table")
    return _money(m.group(1)), _money(m.group(2))


def check_terms(value: Any, quote: str, *, amount: float, std_cap: float, cons_cap: float) -> Election:
    """The election from the entry's value and quote, the ledger's amount and the engine's current caps -- refused
    (`ElectionRefused`) on any term missing or any quote disagreeing (the module docstring)."""
    terms = [t.strip() for t in str(value).split(";")]
    missing = [t for t in TERMS if t not in terms]
    if missing:
        raise ElectionRefused(f"REFUSED (Q-282): the entry {RULE_KEY}'s value {value!r} lacks the terms {missing}")
    m = re.search(r'"\$50K Account: \$([\d,]+)"', quote)
    if m is None or _money(m.group(1)) != float(amount):
        raise ElectionRefused(f"REFUSED (Q-282): the ledger's {AMOUNT_KEY} {amount!r} is not the entry's quoted 50K "
                              f"limit {None if m is None else m.group(1)!r}")
    out = {}
    for path, cur in (("Standard", std_cap), ("Consistency", cons_cap)):
        now, with_dll = _row(quote, path)
        if now != float(cur):
            raise ElectionRefused(f"REFUSED (Q-282): the entry quotes the 50K {path} cap {now!r}, the engine's is "
                                  f"{cur!r}")
        if with_dll != DOUBLES * now:
            raise ElectionRefused(f"REFUSED (Q-282): the entry's 50K {path} cap with the limit {with_dll!r} is not "
                                  f"double {now!r} ({TERMS[1]})")
        out[path] = with_dll
    if not (math.isfinite(float(amount)) and float(amount) > 0):
        raise ElectionRefused(f"REFUSED (Q-282): the limit is a positive amount, got {amount!r}")
    return Election(float(amount), out["Standard"], out["Consistency"],
                    f"{RULE_KEY} (config/rules_extended.yaml, verified); {AMOUNT_KEY} (Stage 2's ledger, verified)")


def election_terms(rules: Any) -> Election:
    """The election on the engine's `rules`: the record's verified entry, the ledger's amount (the vendored tree on
    the path), the quoted caps against `rules.std_cap` and `rules.cons_cap`."""
    from extended import levers_terms as LT
    from extended import use_vendored_stage2

    use_vendored_stage2()
    value = LT.record_value(RULE_KEY)
    quote = str(LT.record_entry(RULE_KEY).get("quote") or "")
    return check_terms(value, quote, amount=LT.stage2_number(AMOUNT_KEY), std_cap=float(rules.std_cap),
                       cons_cap=float(rules.cons_cap))


def elected_rules(rules: Any, e: Election) -> Any:
    """The engine's rules with both payout caps doubled (the election's), every other field the same object's."""
    if float(rules.std_cap) * DOUBLES != e.std_cap or float(rules.cons_cap) * DOUBLES != e.cons_cap:
        raise ElectionRefused(f"REFUSED (Q-282): the rules' caps ({rules.std_cap}, {rules.cons_cap}) are not the "
                              f"election's halves ({e.std_cap}, {e.cons_cap}): the rules were elected already, or "
                              "are another firm's")
    return replace(rules, std_cap=float(e.std_cap), cons_cap=float(e.cons_cap))


# ------------------------------------------------------------------------------------------------ the accounts


@lru_cache(maxsize=None)
def elected_class(base: type, dll: float) -> type:
    """`base` (the vendored `CombineAccount` or `FundedAccount`, or a subclass: A18's `PPLock`) with the election:
    every instance carries the limit `dll` from its construction (one the path passed -- the Responsible Trading
    Program's -- must equal it), and binds itself to its draw (`bind_account`, the election's draw; a draw without it
    runs the engine's limit alone). Made once a (base, dll), so a job's class is one object."""
    dll = float(dll)
    if not (math.isfinite(dll) and dll > 0):
        raise ElectionRefused(f"REFUSED (Q-282): the limit is a positive amount, got {dll!r}")
    if getattr(base, "Q282_ELECTED_DLL", None) is not None:
        raise ElectionRefused(f"REFUSED (Q-282): {base.__qualname__} is elected already")

    def __post_init__(self) -> None:
        base.__post_init__(self)
        if self.dll is None:
            self.dll = dll
        elif float(self.dll) != dll:
            raise ElectionRefused(f"REFUSED (Q-282): an account handed the limit {self.dll!r}, the election's is {dll!r}")
        bind = getattr(self.draw, "bind_account", None)
        if bind is not None:
            bind(self)

    name = f"Elected{base.__name__}"
    return type(name, (base,), {"__post_init__": __post_init__, "Q282_ELECTED_DLL": dll, "__module__": __name__,
                                "__qualname__": name, "__doc__": f"{base.__qualname__} under the election (Q-282)"})


def is_elected(cls: Any) -> bool:
    return isinstance(cls, type) and getattr(cls, "Q282_ELECTED_DLL", None) is not None


# ------------------------------------------------------------------------------------------------ the draw


def base_of(draw: Any) -> Any:
    """The vendored draw under every wrapper that names it (`wrapped_draw`)."""
    seen = 0
    while hasattr(type(draw), "wrapped_draw"):
        draw = draw.wrapped_draw
        seen += 1
        if seen > 8:
            raise ElectionRefused("REFUSED (Q-282): a draw wrapped more than eight deep")
    return draw


def _registers_below(inner: Any) -> bool:
    """Whether a wrapper under the election's handles the router's question with the election itself: A17's
    (`survey_replay.StateSizedDraw`, bound to the elected account through `bind_elected`). Q-304 #6: M3's wrapper sits
    under both and registers itself too, but knows nothing of the day's limit, so over the vendored draw or over M3's
    alone the election's wrapper registers (as it did over the vendored draw before)."""
    seen = 0
    while True:
        if getattr(type(inner), "bind_elected", None) is not None:
            return True
        if not hasattr(type(inner), "wrapped_draw"):
            return False
        inner = inner.wrapped_draw
        seen += 1
        if seen > 8:
            raise ElectionRefused("REFUSED (Q-282): a draw wrapped more than eight deep")


def room_made_zero(before: Any, after: Any) -> bool:
    """Q-297b item 4, E-405 (4) m-1: whether an unsized trade's zero was made by the room it was handed (the day's room,
    where it binds) -- the vendored draw's own record of the call (`sizing.py`: a tiered size writes a fresh
    `last_trade` whose `room_capped` is true exactly when the room cut the contracts, here to none; a stop whose risk a
    micro exceeds the dollar risk at any room writes `room_capped` false) -- never a zero the trade's own stop made.
    A fixed-dollar size writes no record when unsized, and is unsized only by the room (its risk the room's, at most
    zero): no fresh record counts as the room's zero."""
    if after is before or not isinstance(after, dict):
        return after is before
    return bool(after.get("room_capped")) and not int(after.get("contracts") or 0) > 0


class ElectedDraw:
    """One account's draw under the election (the module docstring): every attribute and call its own; bound to its
    account at the account's construction (`bind_account`); on each call the binding barrier read from the room the
    engine hands (`cushion`) against the account's own cushion to its floor -- the day's room binds where the cushion
    exceeds it by more than `EPS` -- written beside the trade (`dll_day_binds`, `dll_cushion`); a trade the sizing
    leaves at zero micros where the day's room binds ends the account's session (`day_ends`); later calls that session
    return no trade without asking the draw. A17's wrapper inside it is bound to the account too
    (`bind_elected`), so it reads the account's balance and cushion, not the barrier. The router asks this wrapper's
    `can_take` when it wraps the vendored draw directly (the room at the session's start: min(cushion, the limit))."""

    def __init__(self, inner: Any, election: Election):
        if not isinstance(election, Election):
            raise ElectionRefused(f"REFUSED (Q-282): an elected draw takes an Election, got {type(election).__name__}")
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "_e", election)
        object.__setattr__(self, "_acct", None)
        object.__setattr__(self, "_ended", False)
        object.__setattr__(self, "day_ends", 0)
        object.__setattr__(self, "ended_calls", 0)
        b = base_of(inner)
        router, key = getattr(b, "router", None), getattr(b, "key", None)
        register = getattr(router, "register", None)
        if register is not None and key is not None and not _registers_below(inner):
            register(key, self)              # the router asks this `can_take`; A17's wrapper registers itself

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        if name in ("day_ends", "ended_calls"):
            object.__setattr__(self, name, value)
            return
        setattr(object.__getattribute__(self, "_inner"), name, value)

    @property
    def wrapped_draw(self) -> Any:
        return object.__getattribute__(self, "_inner")

    @property
    def election(self) -> Election:
        return object.__getattribute__(self, "_e")

    @property
    def account(self) -> Any:
        return object.__getattribute__(self, "_acct")

    def bind_account(self, acct: Any) -> None:
        e = object.__getattribute__(self, "_e")
        held = object.__getattribute__(self, "_acct")
        if held is not None and held is not acct:
            raise ElectionRefused("REFUSED (Q-282): one elected draw, one account: the draw is bound already")
        if acct.dll is None or float(acct.dll) != e.dll:
            raise ElectionRefused(f"REFUSED (Q-282): the account carries the limit {acct.dll!r}, the election's is "
                                  f"{e.dll!r}")
        object.__setattr__(self, "_acct", acct)
        inner = object.__getattribute__(self, "_inner")
        bind = getattr(type(inner), "bind_elected", None)
        if bind is not None:
            bind(inner, acct, e.dll)

    def begin_session(self, balance: float, floor: float) -> None:
        object.__setattr__(self, "_ended", False)
        begin = getattr(object.__getattribute__(self, "_inner"), "begin_session", None)
        if begin is not None:
            begin(balance=balance, floor=floor)

    def __call__(self, n: int, day: int, slot: int, cushion: Any, **kw: Any) -> Any:
        inner = object.__getattribute__(self, "_inner")
        acct = object.__getattribute__(self, "_acct")
        if acct is None:
            raise ElectionRefused("REFUSED (Q-282): an elected draw was called before its account bound it")
        if kw.get("stretch"):
            raise ElectionRefused("REFUSED (Q-282): the election takes no D-368 second trade (no survey design uses it)")
        b = base_of(inner)
        if object.__getattribute__(self, "_ended"):
            object.__setattr__(self, "ended_calls", self.ended_calls + 1)
            if hasattr(b, "last_trade"):
                b.last_trade = None
            return np.array([math.nan])
        room = float(np.asarray(cushion, dtype=float).ravel()[0])
        c = float(acct.B) - float(acct.F)
        binds = c > room + EPS
        st = getattr(b, "stats", None)
        u0 = int(getattr(st, "unsized", 0))
        lt0 = getattr(b, "last_trade", None)
        out = inner(n, day, slot, cushion, **kw)
        lt = getattr(b, "last_trade", None)
        if isinstance(lt, dict):
            lt["dll_day_binds"] = bool(binds)
            lt["dll_cushion"] = c
        if int(getattr(st, "unsized", 0)) > u0 and binds and room_made_zero(lt0, lt):
            object.__setattr__(self, "_ended", True)
            object.__setattr__(self, "day_ends", self.day_ends + 1)
        return out

    def can_take(self, h: int, j: int, balance: float, floor: float) -> bool:
        """The vendored question at the session's start, at the room the session starts with: min(the cushion, the
        limit) -- nothing is lost yet today."""
        e = object.__getattribute__(self, "_e")
        inner = object.__getattribute__(self, "_inner")
        c = float(balance) - float(floor)
        f = float(floor) if c <= e.dll + EPS else float(balance) - e.dll
        return bool(inner.can_take(h, j, balance, f))

    def can_stretch(self, *a: Any, **k: Any) -> bool:
        raise ElectionRefused("REFUSED (Q-282): the election takes no D-368 second trade or collect phase")

    def trade_dollars(self, *a: Any, **k: Any) -> float | None:
        raise ElectionRefused("REFUSED (Q-282): the election takes no D-368 second trade")


__all__ = ["TASK", "RULE_KEY", "AMOUNT_KEY", "TERMS", "DOUBLES", "DESIGN_KEY", "BASE", "ELECTED", "LEVELS", "EPS",
           "TEXT", "ElectionRefused", "level", "Election", "check_terms", "election_terms", "elected_rules",
           "elected_class", "is_elected", "base_of", "ElectedDraw"]

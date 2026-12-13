"""Q-297b item 3 (E-411 (2), E-412 (3), E-412 (5); the combined survey's draft, section 3's S4 row and the head's item
3): **the funded dollars by phase, set by S4's rule on P-16's registered state table** -- contract arithmetic on the
registered plan, no outcome read.

    from extended import combined_funded as CF
    rule = CF.s4_rule()                   # the opening's and the after-opening's dollars and R, from the table
    d = CF.s4_design_keys(rule)           # {S4: the opening's, S4_after: the after's, S4_paid: "table"}

**The table** is P-16's policy `state_dp_e-0.050_lamstar_noclose` (`survey_runner.registered_table`: the vendored
`RiskPolicy.from_dict` on the file D-509 fixes by LF sha256). **The rule** (section 3, S4), each decision the vendored
`RiskPolicy.decide` at a declared state:
- **the funded opening** -- its decision at a fresh funded account (`fresh_state`: balance $0, the cushion the whole
  drawdown, no winning day, not a request day);
- **after the opening** -- its decision at every state a won opening enters (`won_states`: the balance the opening's
  win at its R less any cost up to $500, on $50 steps and the win itself; the cushion the drawdown or the balance; zero
  or one winning day; not a request day), refused unless one leaf answers at every such state; that figure for every
  funded trade after the opening until the account's first payout;
- **a paid account** -- the table's leaf at its own paid state, read live each session by the engine through
  `risk_policy.account_state` (`survey_runner.paid_node`: the registered paid branch, its dollars and its no-trade
  leaves kept, its R replaced by S2's third w -- the leaf's R not read).

**The checks against the engine** (E-412 (5), the red team's n-5; `paid_states`, `decide_problems`): at the fresh
state, every won-opening state and every paid state of `paid_states` (the first payout's states -- the floor at $0, so
the cushion the balance; no profit since the payout; the request day and the days after -- crossed with every winning
day count and a balance grid over the paid branch's range), the design's own policy (`survey_runner.policy_for` as the
job builds it) asks the dollars and the trade limit the registered table's `RiskPolicy.decide` asks, at the phase's w.

Nothing here reads a bar, an outcome or a result file.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from extended import survey_parts as SP
from extended import survey_runner as RN

TASK = "Q-297b"
#: the cost a won opening may carry (section 3: "less any cost up to $500"), its balance grid's step, and the paid
#: branch's balance grid (the table's own range, from $0 to its top tier and beyond)
WON_COST_MAX, WON_STEP = 500.0, 50.0
PAID_BALANCES = tuple(float(b) for b in range(0, 6501, 125))
PAID_WIN_DAYS = (0, 1, 2, 3, 4, 5)
PAID_LINE_GAPS = (0.0,)


class FundedRefused(ValueError):
    """S4's rule cannot be read from the registered table as declared."""


@dataclass(frozen=True)
class S4Rule:
    """S4's dollars and the table's R at each funded phase (the R's for the `table` archetype only, S2's row)."""

    opening: float
    opening_rr: float
    after: float
    after_rr: float


def _consts() -> tuple[float, float]:
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import MLL, NO_LINE

    return float(MLL), float(NO_LINE)


def fresh_state() -> dict[str, Any]:
    """A fresh funded account at a session's start, as `risk_policy.account_state` builds it: balance $0, the cushion
    the whole drawdown, no winning day, no payout line, not a request day."""
    mll, no_line = _consts()
    return {"phase": "funded", "balance": 0.0, "cushion": mll, "cushion_frac": 1.0, "days_in_state": 0, "day": 0,
            "win_days": 0, "line_gap": no_line, "request_day": 0}


def won_states(opening: float, opening_rr: float) -> list[dict[str, Any]]:
    """Every state a won opening enters (the module docstring)."""
    mll, _ = _consts()
    won = float(opening_rr) * float(opening)
    bals = sorted({won - k * WON_STEP for k in range(int(WON_COST_MAX / WON_STEP) + 1)} | {won - WON_COST_MAX, won})
    out = []
    for bal in bals:
        for cushion in (mll, bal):
            for wd in (0, 1):
                out.append(dict(fresh_state(), balance=float(bal), cushion=float(cushion),
                                cushion_frac=float(cushion) / mll, days_in_state=1, day=1, win_days=wd))
    return out


def paid_states(balances: Iterable[float] = PAID_BALANCES) -> list[dict[str, Any]]:
    """The paid states the route reads: the floor at $0 (the cushion the balance), no profit since the payout, the
    request day and the days after, every winning day count of `PAID_WIN_DAYS`, every balance of the grid."""
    mll, _ = _consts()
    out = []
    for bal in balances:
        for rd in (1, 0):
            for wd in PAID_WIN_DAYS:
                for gap in PAID_LINE_GAPS:
                    out.append({"phase": "paid", "balance": float(bal), "cushion": float(bal),
                                "cushion_frac": float(bal) / mll, "days_in_state": 1 - rd, "day": 20,
                                "win_days": wd, "line_gap": gap, "request_day": rd})
    return out


def s4_rule(table: Any = None) -> S4Rule:
    """S4's rule read through the vendored `RiskPolicy.decide` on the registered table (the module docstring)."""
    table = RN.registered_table() if table is None else table
    fresh = table.decide(fresh_state())
    if fresh.rr is None or not float(fresh.risk) > 0 or fresh.max_trades == 0:
        raise FundedRefused(f"REFUSED: the table trades no funded opening at a fresh account ({fresh.regime!r})")
    afters = set()
    for st in won_states(float(fresh.risk), float(fresh.rr)):
        d = table.decide(st)
        afters.add((float(d.risk), None if d.rr is None else float(d.rr), d.max_trades))
    if len(afters) != 1:
        raise FundedRefused(f"REFUSED: the after-opening decision is not one leaf over the declared states: {afters}")
    after, after_rr, mt = afters.pop()
    if after_rr is None or not after > 0 or mt == 0:
        raise FundedRefused("REFUSED: the table trades nothing after a won opening")
    return S4Rule(float(fresh.risk), float(fresh.rr), after, after_rr)


def s4_design_keys(rule: S4Rule) -> dict[str, Any]:
    """The design's S4 keys by the rule: S4 the opening's dollars, the after-opening's (`survey_parts.
    FUNDED_AFTER_KEY`), and the paid accounts' read of the table (`survey_parts.PAID_KEY`)."""
    return {"S4": float(rule.opening), SP.FUNDED_AFTER_KEY: float(rule.after), SP.PAID_KEY: RN.PAID_TABLE}


def decide_problems(policy: Any, table: Any, rule: S4Rule, w: Mapping[str, float], funded_start: float = 0.0
                    ) -> list[str]:
    """E-412 (5): the design's policy against the registered table's own `decide` at the declared states -- the fresh
    state (at the funded class's start balance) the opening's dollars at the opening's w; every won-opening state the
    after's dollars at the after's w; every paid state the table's dollars and trade limit at the after's w. Empty when
    all hold."""
    out: list[str] = []
    fresh = dict(fresh_state(), balance=float(funded_start))
    d = policy.decide(fresh)
    if (float(d.risk), float(d.rr)) != (rule.opening, float(w["funded_open"])):
        out.append(f"fresh: the policy asks ({d.risk}, {d.rr}), the rule ({rule.opening}, {w['funded_open']})")
    if float(table.decide(fresh_state()).risk) != rule.opening:
        out.append("fresh: the table's own decision is not the rule's opening")
    for st in won_states(rule.opening, rule.opening_rr):
        mine = policy.decide(dict(st, balance=float(funded_start) + st["balance"]))
        reg = table.decide(st)
        if float(mine.risk) != float(reg.risk) or float(mine.rr) != float(w["funded_after"]) \
                or (mine.max_trades == 0) != (reg.max_trades == 0):
            out.append(f"won {st['balance']:g}/{st['cushion']:g}/{st['win_days']}: the policy ({mine.risk}, "
                       f"{mine.rr}, {mine.max_trades}), the table ({reg.risk}, {reg.rr}, {reg.max_trades})")
    for st in paid_states():
        mine, reg = policy.decide(st), table.decide(st)
        if float(mine.risk) != float(reg.risk) or (mine.max_trades == 0) != (reg.max_trades == 0) \
                or float(mine.rr) != float(w["funded_after"]):
            out.append(f"paid {st['balance']:g} rd {st['request_day']} wd {st['win_days']}: the policy "
                       f"({mine.risk}, {mine.rr}, {mine.max_trades}), the table ({reg.risk}, {reg.rr}, "
                       f"{reg.max_trades})")
    return out


def paid_dollars(table: Any = None) -> set[tuple[float, int]]:
    """The (dollars, trade limit) pairs the table's paid leaves ask over `paid_states` (each limit 0 or 1)."""
    table = RN.registered_table() if table is None else table
    out = set()
    for st in paid_states():
        d = table.decide(st)
        out.add((float(d.risk), 0 if d.max_trades == 0 else 1))
    return out


def finite(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


__all__ = ["TASK", "WON_COST_MAX", "WON_STEP", "PAID_BALANCES", "PAID_WIN_DAYS", "PAID_LINE_GAPS", "FundedRefused",
           "S4Rule", "fresh_state", "won_states", "paid_states", "s4_rule", "s4_design_keys", "decide_problems",
           "paid_dollars", "finite"]

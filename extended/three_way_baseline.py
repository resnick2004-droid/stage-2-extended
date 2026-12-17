"""Q-185c: the firm path's **baseline mode** -- a registered baseline (P-14, P-15, P-16) replayed over start days under
the martingale-outcome reading, everything but each trade's outcome the vendored engine's (the lead's rulings of
2026-11-21 on H4's RC-1 and rc-4, and on BUILD_FIRMPATH_c2). Explicit and separate: the design mode
(`extended.three_way_firm.simulate`) is unchanged.

    from extended import three_way_baseline as TB
    rec = TB.simulate(job_blocks, job_args, facts, start, seed_indices, horizon, seed=..., part=..., history=...,
                      block_sessions=..., dates=..., outcome="race")
    # outcome="vendored": the identity; "rebooked": the costs' identity; "as_walked": the reflected path, beside

**Where the outcome is replaced (ruling 1).** A unit is U1's start replay (`customer_slices.replay`'s call, ruling 2):
the vendored `SharedDayDraws` over the job's blocks in replay with the job's draw arguments -- its sizing
(`TierSizedDraw`), its risk policy, its routing (`TradeRouter`: the strict rule at each account's own R, `can_take`),
its settlement -- and the vendored `simulate_lockstep_path`. Each account's draw is the vendored one wrapped
(`RaceOver`): every attribute and call is the vendored draw's, called with the engine's own keywords (a need-aware or
consistency-cap exit's `need`, so its state is the engine's), and **only the P&L it returns is replaced**.

**The trade the engine hands out**, from the vendored draw's report (`last_trade`): its block day and index, its
realised risk, its contracts, **its fee at those contracts** (`fee`, D-324: as many minis as fit, the rest in micros;
C2-2) and **the R it was read at, `rr`: the state's R** (C2-1, C2-6). Never `rr_used`: on a need-aware exit
`sizing._need_exit` picks it from the trade's historical net outcomes (look-ahead). A trade without an R is refused (no
fallback; the registered tables' leaves without an R are abandon leaves, which take no trade). Its facts
(`TradeFacts`, the schedule builder's) are checked against it: the stop's dollars a micro against the draw's
`risk_per_contract`, the fill against the block's `entry_t`, the alert at or before the fill (C2-8); a mismatch is
refused. **Two trades at one moment** (P-14's rungs from one alert; the lead's amendment replacing C2-9) take
`sub` 0, 1, ... in the schedule's index order, and the coin key carries it: each trade draws its own uniform.

**The law at R**, in dollars, `d` = realised risk / stop ticks the position's dollars a tick:
- the costs: the entry e = its spread ticks x d + the fee; the exits' ticks x d by kind (`xt`, `xs` for a stop or a
  breakeven, `xf` for a flatten); a worse fill's ticks on each (measure 29);
- the target: FV3's at R, floor(R x stop + 1e-9) ticks -- **with a need** (a need-aware exit, or the consistency cap at
  its cap level: the engine's `need`) the `profit_level` race's as-placed target, min(G, (need + e + x_t) / d), the
  need booked as the engine books it (a win nets exactly the need; m-3);
- the take at the fill (E-247): L_fill = min(stop d, room - e - max(x_s, x_f)) above `EPS`, else a floor-bound
  account fails at the fill (the room booked) and a limit-bound day ends -- no later slot that session;
- **every trade whose move bar comes before its limit** (whatever its historical kind; C2-4): the time-limited move
  law (`extended.three_way_move`), phase 1's step from the time to the move bar (C2-5), phase 2 to the limit (N-3);
- otherwise by the historical kind at R: `t` or `s` the race at L = min(stop d, room - e - x_s) against G; `f` R-10's
  walk to the limit known at the fill (`walk_step`, `walk_steps`); P3's plant on the race only (N-7).
Every walk's steps are at most `WALK_MAX` by the step rule, and refused otherwise (C2-10). Same-bar exits are admitted;
the admission boundary is the vendored router's, untouched.

**The ledger and the draw's statistics (C2-7).** On a replaced trade the report's historical `u` and `mae` are set to
None (not applicable), the history's `rr_used` set to None and `at_need` to the race's own (so the engine's `exit_kind` is the
race's; C3-3), and the race's own fields added: `race_law`, `race_kind`, `race_R`, `race_u` (the booked P&L over the
risk), `race_need` (whether it closed at the need). A trade the race leaves untaken (a missed signal, a day
ended) is taken back out of the draw's statistics; its need exits count the race's. `extended.firm_reading`'s trade
check refuses a historical outcome on a race-arm row.

**The facts (ruling 3)** per block day and trade: the alert minute (the coin key's moment), the fill bar's end, the
stop, the tick value, the costs' ticks and the fee a contract (used only where the draw reports no fee), the kind at
every R (the dispatch of trades without a move, and FV3's historical `b` share beside), the time limit known at the
fill, **the volatility at the alert -- from bars closed at or before it: bar end index <= the alert, open stamp <= the
alert - 1** (N-6; `alert_sigma`), and **`be_open`, the move bar's END index on Stage 2's bar-end clock: s + 1, s FV3's
next session open (17:00, 19:00, 08:30, 13:00 CT; `FV3_OPENS`, held equal to the vendored `fv3_rung_walk.SESSION_OPENS`)
after the fill bar** (N-1) -- **refused otherwise** (C3-10); None only for a trade whose walk has no move. A missing bar is voided only by Q-197's
pinned calendar (`extended/search_calendar.py`), never by data; the vendored move bar (`be_vendored`, the first
recorded bar within five minutes) is counted beside where it differs from s + 1. `be_open` at or after the limit: no
move (C2-10).

**The outcomes beside the race.** `vendored` passes the vendored P&L through (the identity). `rebooked` books each
trade's historical gross at its R with the race arm's costs, deterministic (C2-2's identity: it equals the vendored
P&L wherever the room does not bind). `as_walked` is H4's as-walked reading, **the reflected path**: the trade's
historical gross at its R on the side the unit's side coin draws (`K.SIDE`, +1 below one half), the stop side's cost
on every exit (n-5), as the design mode reads it -- beside only, never deciding.

**A known difference from the playbook (the lead's ruling, applying to every baseline alike):** a missed signal
(measure 28's `missed` response) keeps the vendored router's hold -- the account it was dealt to stays busy to the
trade's historical exit at its R -- where the playbook frees the account at once. The router routes the session before
any account trades, so freeing it would mean subclassing `TradeRouter.begin_day` or editing its time arrays, which the
pass-through identity forbids.

**Rungs of one alert (the lead's ruling on BUILD_FIRMPATH_c4: C3-2's common path withdrawn).** The CHARTER's
convention governs: **each outcome is redrawn independently at its bracket's driftless odds** -- every trade, a rung
of a multi-rung alert included, books on its own single-trade law above, keyed at its own sub. An alert is the trades
at one moment (block day, alert minute) on one market, the market the coin key's underlying code
(`three_way_keys.UNDERLYING`: NQ and MNQ are one; N-2). **One side per alert**: `as_walked`'s side coin is keyed at
the alert's sub 0 (tier 1: no opposite positions). **A lane handed a second rung of one alert is refused, never
booked**: under Stage 2's strict rule (`one_at_a_time`, every registered baseline; vendored `shared_days.py` 357-359)
the router takes at most one rung of an alert, so this cannot happen there. The schedule's alerts with two or more
trades in the window are counted beside (`rung_alerts`).

**Overlapping positions (N-5), counted beside and never deciding.** Per lane, the positions entered on a market while
another of the lane's positions on that market is still held (any account, any alert; held to the router's hold, the
trade's historical exit at its R) are counted (`overlaps`): a known limit of the independent-redraw convention, which
redraws each such position on its own path though their windows share market time. Zero under the strict rule.

**Beside every reading** (`BaselineRecords`): per lane the trades given the move law, the `b` exits it redrew, FV3's
historical `b` exits among the same trades, and the trades whose vendored move bar differs from s + 1.

**What the runner (wt/wt-three) must add** for the design mode: `EXIT_LAW["breakeven"] = "move"` read for every trade
with a move bar before its limit; on `three_way_journey.Trade` `be_open` (the end index), the volatility at the alert
and the time limit; `Trade.__post_init__` admitting `entry <= exit`; `_trade_mc` / `_trade_dp` dispatching to
`three_way_move.move_outcomes` / `move_law`; a need-aware exit as the `profit_level` race at min(G, need).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np

from extended import three_way_firm as TF
from extended import three_way_journey as J
from extended import three_way_keys as K
from extended import three_way_move as MV
from extended import three_way_redraw as RD

TASK = "Q-185c"
EPS = J.EPS
OUTCOMES = ("race", "vendored", "rebooked", "as_walked")
KINDS = ("t", "s", "f", "b")
#: FV3's session opens on the bar-end clock (17:00, 19:00, 08:30, 13:00 CT) -- the vendored `fv3_rung_walk.SESSION_OPENS`,
#: held equal by `tests/three_way_baseline_checks.py`
FV3_OPENS = (0, 120, 930, 1200)


def move_bar(entry: int) -> int | None:
    """N-1: the move bar's end index for a fill bar ending at `entry` -- s + 1, s the next FV3 open after it."""
    s = next((o for o in FV3_OPENS if o > int(entry)), None)
    return None if s is None else s + 1


@dataclass(frozen=True)
class TradeFacts:
    """One baseline trade's facts known at the fill (the schedule builder's, ruling 3). Minutes on Stage 2's bar-end
    clock (after 17:00 CT)."""

    decision: int                         # the alert minute: the coin key's moment, with the block's session
    entry: int                            # the fill bar's end
    stop_ticks: int
    tick_value: float                     # a contract's (a micro's: the sizing's unit)
    kinds: Mapping[float, str]            # the historical kind at every R of the job's table: t, s, f or b
    limit: int                            # the time limit known at the fill (the flatten bar, a news window, a max hold)
    sigma: float                          # ticks per sqrt minute, from bars closed at or before the alert (N-6)
    be_open: int | None = None            # the move bar's END index: s + 1 (N-1); None, or >= limit: no move
    be_vendored: int | None = None        # the vendored walk's move bar (first recorded within five minutes), beside
    e_ticks: float = 0.0                  # the entry's spread, in ticks
    xt_ticks: float = 0.0                 # the target exit's ticks
    xs_ticks: float = 0.0                 # a stop's and a breakeven's
    xf_ticks: float = 0.0                 # a flatten's
    fee_per_contract: float | None = None  # the round turn a contract, only where the draw reports no fee
    walked: Mapping[float, float] | None = None   # the historical gross ticks at every R (the as-walked arm, beside)
    walked_mirror: Mapping[float, float] | None = None  # rc-11: mirror walk gross ticks at every R, bounded in [-S, +G]
    underlying: str = "NQ"

    def __post_init__(self) -> None:
        if not (0 <= self.decision <= self.entry <= self.limit):
            raise ValueError(f"the alert, the fill and the limit are in order (a same-bar fill admitted): {self}")
        if self.stop_ticks <= 0 or self.tick_value <= 0 or not self.sigma > 0:
            raise ValueError("the stop, the tick value and the volatility are positive")
        bad = [k for k in self.kinds.values() if k not in KINDS]
        if bad:
            raise ValueError(f"REFUSED: exit kinds {bad} are not in {KINDS}")
        if self.be_open is not None and not self.entry < self.be_open:
            raise ValueError("the move bar comes after the fill bar")
        if self.be_open is not None and int(self.be_open) != move_bar(self.entry):
            raise ValueError(f"REFUSED (C3-10): the move bar {self.be_open} is not s + 1 for the fill at {self.entry} "
                             f"({move_bar(self.entry)})")
        if any(k == "b" for k in self.kinds.values()) and not self.has_move:
            raise ValueError("a historical breakeven exit has a move bar before its limit")
        if min(self.e_ticks, self.xt_ticks, self.xs_ticks, self.xf_ticks) < 0 or (
                self.fee_per_contract is not None and self.fee_per_contract < 0):
            raise ValueError("costs are non-negative")

    @property
    def has_move(self) -> bool:
        """A move bar before the limit (C2-10: one at or after the limit is no move)."""
        return self.be_open is not None and self.entry < self.be_open < self.limit


@dataclass(frozen=True)
class _Key:
    """The coin key's stand-in for one trade (what `CoinLanes.coin` reads)."""

    moment: int
    underlying: str


def target_ticks(R: float, stop: int) -> int:
    """FV3's target in ticks at R: floor(R x stop + 1e-9) (`fv3_rung_walk.target_ticks`)."""
    return int(math.floor(float(R) * int(stop) + 1e-9))


# ------------------------------------------------------------------------------------------------ Q-306d: the table mode

#: Q-306d: the job key a solved state table's race mode rides on (`checkpoint_table.install`; absent: the race unchanged)
TABLE_KEY = "state_table_race"
#: the race log's law for a collect trade whose whole-tick target lies beyond the menu's widest (the solve's
#: `traded = g <= floor(max(rrs) x stop)`), and for a room-sized trade the solve's room sizing leaves no micro: booked
#: nothing (a stand-aside), so not `taken`
TABLE_COLLECT_OUT = "collect_out_of_menu"
TABLE_ROOM_UNSIZED = "room_sized_unsized"
TABLE_LAWS = (TABLE_COLLECT_OUT, TABLE_ROOM_UNSIZED)
_TABLE_TOL = 1e-9


@dataclass(frozen=True)
class TableCosts:
    """Q-306d fix round (B-1): the solve's cost a micro, as the solve priced it -- `state_solve.spec_from_inputs` on the
    verified input file (`results/state_solve_inputs.csv`, its sha256 the solve's manifest's `inputs_sha256` and the
    config's; `checkpoint_table.table_costs`): per tier (the Combine's, then the funded ladder's, `tiers` (name, phase,
    cap)) and per rung (K, its stop in real ticks and its tick scale), the target side (round turn and entry slippage:
    `Cost.target_side`) and the stop side (plus the stop's slippage: `Cost.stop_side`), dollars a micro.

    A trade reads the rung whose dollars at the stop a micro (stop_ticks x tick value x tick scale) lie nearest its own
    risk a contract (the lower rung on a tie: the rungs are quantiles of exactly that product, `quantile_rungs`), and the
    tier of its phase: the Combine's on an evaluation, on a funded account the funded tier whose cap is the draw's
    `cap_micros` (one, or refused). The engine's own costs still price the trade's P&L; these two numbers only size a
    room-sized trade (`table_room_n`) and place a collect target (`table_collect`), as the solve did."""

    stop_ticks: tuple[int, ...]
    tick_scales: tuple[float, ...]
    tick_value: float
    tiers: tuple[tuple[str, str, int], ...]
    target_side: tuple[tuple[float, ...], ...]       # [tier][rung]
    stop_side: tuple[tuple[float, ...], ...]
    source: str = ""

    def __post_init__(self) -> None:
        K = len(self.stop_ticks)
        if not K or len(self.tick_scales) != K:
            raise ValueError("REFUSED (Q-306d): one tick scale a rung, at least one rung")
        if len(self.target_side) != len(self.tiers) or len(self.stop_side) != len(self.tiers) or any(
                len(x) != K for x in (*self.target_side, *self.stop_side)):
            raise ValueError("REFUSED (Q-306d): one cost a rung at each tier")
        for v in (*self.tick_scales, self.tick_value, *(c for x in self.target_side for c in x),
                  *(c for x in self.stop_side for c in x)):
            if isinstance(v, bool) or not (math.isfinite(float(v)) and float(v) >= 0):
                raise ValueError(f"REFUSED (Q-306d): a cost or scale is finite and non-negative, got {v!r}")
        if sum(1 for _, ph, _c in self.tiers if ph == "combine") != 1:
            raise ValueError("REFUSED (Q-306d): one Combine tier")

    def rung(self, rpc: float) -> int:
        key = float(rpc) / float(self.tick_value)
        gaps = [abs(key - float(s) * float(c)) for s, c in zip(self.stop_ticks, self.tick_scales)]
        return int(gaps.index(min(gaps)))

    def tier(self, kind: str, cap: Any) -> int:
        if str(kind) == "combine":
            return next(i for i, (_n, ph, _c) in enumerate(self.tiers) if ph == "combine")
        if str(kind) != "funded":
            raise ValueError(f"REFUSED (Q-306d): no cost tier for an account of kind {kind!r}")
        hit = [i for i, (_n, ph, c) in enumerate(self.tiers) if ph == "funded" and cap is not None and int(c) == int(cap)]
        if len(hit) != 1:
            raise ValueError(f"REFUSED (Q-306d): the funded cap {cap!r} names {len(hit)} of the solve's tiers "
                             f"{[t for t in self.tiers if t[1] == 'funded']}")
        return hit[0]

    def cost(self, kind: str, cap: Any, rpc: float) -> dict[str, Any]:
        """The solve's {target_side, stop_side} a micro for a trade of `kind` at `cap` and risk a contract `rpc`, with
        the rung and tier read."""
        k, t = self.rung(rpc), self.tier(kind, cap)
        return {"target_side": float(self.target_side[t][k]), "stop_side": float(self.stop_side[t][k]),
                "rung": k + 1, "tier": self.tiers[t][0]}


@dataclass(frozen=True)
class TableMode:
    """Q-306d: the race under a solved state table (`extended/state_solve.py`'s, installed by
    `checkpoint_table.install`). Absent (every job but a `--table` checkpoint's), `RaceOver` is unchanged to the bit.

    - `sentinel`: a room-sized leaf's risk (the config's `room_sized_sentinel`): a trade whose intended risk is it is
      sized as the solve sizes it (`table_room_n`), never the engine's floor(room / rpc);
    - `r_max`: the widest R of the solve's menu (the config's `funded_menu.rrs`): a collect trade is taken only where
      its whole-tick target lies at or inside floor(r_max x stop) (`StateFundedDP.bracket`'s `gmax`);
    - `rs`: the table's carried R (`checkpoint_table.table_rs`): a collect trade races by the kind of the least of them
      whose full target holds its whole-tick target (the audit reads the same grid; m-10); a collect trade refuses
      unless r_max is among them (`checkpoint_table.table_mode` refuses such a table first);
    - `costs` (fix round, B-1): the solve's cost a micro (`TableCosts`), the room-sized count's and the collect target's
      cost -- never the engine's fee."""

    sentinel: float
    r_max: float
    table_id: str = ""
    rs: tuple[float, ...] = ()
    costs: TableCosts | None = None

    def __post_init__(self) -> None:
        for name in ("sentinel", "r_max"):
            v = getattr(self, name)
            if isinstance(v, bool) or not (math.isfinite(float(v)) and float(v) > 0):
                raise ValueError(f"REFUSED (Q-306d): the table mode's {name} is positive and finite, got {v!r}")
        if not isinstance(self.costs, TableCosts):
            raise ValueError("REFUSED (Q-306d, B-1): the table mode carries the solve's cost a micro (TableCosts)")
        if not self.rs or any(isinstance(r, bool) or not (math.isfinite(float(r)) and float(r) > 0) for r in self.rs):
            raise ValueError(f"REFUSED (Q-306d): the table's carried R are positive and finite, got {self.rs!r}")

    def room_sized(self, intended: Any) -> bool:
        return intended is not None and abs(float(intended) - float(self.sentinel)) <= _TABLE_TOL * float(self.sentinel)


def table_room_n(room: Any, rpc: Any, stop_side: Any, cap: Any = None) -> int:
    """Q-306d: a room-sized leaf's whole micros -- the solve's `n_room` (`state_solve.py`: the most whole micros n with
    n x (rpc + the stop side's cost a micro) strictly inside the room, ceil(room / unit - 1e-12) - 1, at least 0), under
    the cap. Exact on `fractions.Fraction` inputs (the tolerance then exact too)."""
    unit = rpc + stop_side
    if not unit > 0:
        raise ValueError("REFUSED (Q-306d): a micro's stop and stop-side cost are positive")
    tol = _TABLE_TOL * 1e-3 if isinstance(room, float) or isinstance(unit, float) else 0
    n = max(math.ceil(room / unit - tol) - 1, 0)
    return int(n if cap is None else min(n, int(cap)))


def table_collect(need: Any, d: Any, e: Any, xt: Any, xs: Any, xf: Any, room: Any, stop: int, r_max: float,
                  target_cost: Any = None) -> dict[str, Any]:
    """Q-306d: a collect trade's bracket as the solve prices it (`StateFundedDP.bracket` at `COLLECT_R`) and the race
    plays it (E-237): the target the shortfall's whole tick, g = max(ceil((need + ct) / d - 1e-9), 1) -- ct the
    solve's target-side cost of the position (`target_cost`: n x `Cost.target_side`, B-1; e + x_t, the race's own,
    where none is given) -- taken only where g <= floor(r_max x stop + 1e-9) (`traded`); the stop at L = min(stop x d,
    room - e - x_s) at the race's own costs, fractional, never rounded (`L_fill` the fill's, as the race's); p =
    L / (L + g d): the gross is zero, the net minus the race's costs, and a loss never past the floor; the win nets
    g d - e - x_t (the engine's costs: under the solve's ct it reaches the need less any excess of e + x_t over ct).
    Exact on `fractions.Fraction` inputs (the tolerance then exact)."""
    ct = e + xt if target_cost is None else target_cost
    exact = not any(isinstance(x, float) for x in (need, d, e, xt, xs, xf, room, ct))
    tol = 0 if exact else _TABLE_TOL
    g = max(math.ceil((need + ct) / d - tol), 1)
    g_max = int(math.floor(float(r_max) * int(stop) + 1e-9))
    L_fill = min(int(stop) * d, room - e - max(xs, xf))
    L = min(int(stop) * d, room - e - xs)
    out: dict[str, Any] = {"g": int(g), "g_max": g_max, "traded": bool(g <= g_max), "L_fill": L_fill, "L": L}
    if L > 0:
        p = L / (L + g * d)
        out.update(p=p, win=-e + g * d - xt, loss=-e - L - xs)
    return out


def alert_sigma(bar_end: Sequence[int], closes: Sequence[float], decision: int, lookback: int, tick: float) -> float:
    """N-6: the volatility at the alert, ticks per sqrt minute -- the root mean square of the one-minute close changes
    over the bars whose END index lies in (decision - lookback, decision]: bars closed at or before the alert, nothing
    after it read. Refused with fewer than two such bars."""
    e = np.asarray(bar_end, int)
    c = np.asarray(closes, float)
    keep = (e <= int(decision)) & (e > int(decision) - int(lookback))
    ee, cc = e[keep], c[keep]
    if ee.size < 2:
        raise ValueError("the volatility at the alert needs two bars closed at or before it")
    order = np.argsort(ee)
    ee, cc = ee[order], cc[order]
    dt = np.diff(ee).astype(float)
    dx = np.diff(cc) / float(tick)
    return float(math.sqrt(float(np.sum(dx * dx)) / float(np.sum(dt))))


class _Unit:
    """One start's coin field (`three_way_journey.CoinLanes`), the trades' facts and the job's blocks, for its lanes."""

    def __init__(self, facts: Mapping[tuple[int, int], TradeFacts], blocks: Sequence[Any], start: int, coins: Any,
                 arm: J.ArmSpec):
        self.facts, self.blocks, self.start, self.coins, self.arm = facts, blocks, int(start), coins, arm
        self.cache: dict[tuple[int, int], np.ndarray] = {}
        # two trades at one moment take sub 0, 1, ... in the schedule's index order (the lead's amendment to C2-9)
        self.subs: dict[tuple[int, int], int] = {}
        self.alerts: dict[tuple[int, int, int], list[tuple[int, int]]] = {}
        at: dict[tuple[int, int], int] = {}
        for (i, j) in sorted(facts):
            f = facts[(i, j)]
            m = (int(i), int(f.decision))
            self.subs[(int(i), int(j))] = at.get(m, 0)
            at[m] = at.get(m, 0) + 1
            if at[m] > K.MOMENT_SUBS:
                raise ValueError(f"REFUSED: more than {K.MOMENT_SUBS} trades at one moment ({m})")
            self.alerts.setdefault(self.alert(int(i), f), []).append((int(i), int(j)))

    @staticmethod
    def market(f: TradeFacts) -> int:
        """N-2: the trade's market, the coin key's underlying code (NQ and MNQ are one)."""
        code = K.UNDERLYING.get(f.underlying)
        if code is None:
            raise ValueError(f"REFUSED: the underlying {f.underlying!r} has no key code ({sorted(K.UNDERLYING)})")
        return int(code)

    def alert(self, i: int, f: TradeFacts) -> tuple[int, int, int]:
        """The alert a trade belongs to: (block day, alert minute, market)."""
        return int(i), int(f.decision), self.market(f)

    def rung_alerts(self, start: int, horizon: int) -> int:
        """The schedule's alerts in the window [start, start + horizon) with two or more trades (beside)."""
        return sum(1 for (i, _, _), ij in self.alerts.items() if start <= i < start + horizon and len(ij) >= 2)

    def key(self, h: int, j: int, lt: Mapping[str, Any]) -> tuple[_Key, TradeFacts]:
        i = self.start + int(h)
        f = self.facts.get((i, int(j)))
        if f is None:
            raise ValueError(f"REFUSED: no facts for the block day {i}'s trade {j}")
        rpc = lt.get("risk_per_contract")                # C2-8: the facts against the trade the engine handed out
        if rpc is not None and abs(float(rpc) - f.stop_ticks * f.tick_value) > 1e-9:
            raise ValueError(f"REFUSED (C2-8): the trade ({i}, {j})'s stop is {rpc} a contract, its facts "
                             f"{f.stop_ticks * f.tick_value}")
        et = getattr(self.blocks[i], "entry_t", None)
        if et is not None and abs(float(et[int(j)]) - float(f.entry)) > 1e-9:
            raise ValueError(f"REFUSED (C2-8): the trade ({i}, {j}) fills at {float(et[int(j)])}, its facts at "
                             f"{f.entry}")
        return _Key(K.moment(i, int(f.decision), self.subs[(i, int(j))]), f.underlying), f

    def alert_key(self, i: int, f: TradeFacts) -> _Key:
        """The alert's sub-0 key: its one side (tier 1)."""
        return _Key(K.moment(int(i), int(f.decision), 0), f.underlying)

    def hold(self, i: int, j: int, f: TradeFacts, R: float | None) -> tuple[float, float]:
        """The position's window as the router holds it: the fill, and the trade's historical exit at its R (the block's
        `exit_by_rr`, else its `exit_t`, else the fill)."""
        b = self.blocks[int(i)]
        ex = getattr(b, "exit_by_rr", None)
        if R is not None and ex is not None and float(R) in ex:
            val = float(ex[float(R)][int(j)])
            if math.isfinite(val):
                return float(f.entry), val
        et = getattr(b, "exit_t", None)
        return float(f.entry), (float(et[int(j)]) if et is not None else float(f.entry))

    def uniform(self, k: _Key, kind: int, lane: int) -> float:
        u = self.cache.get((k.moment, int(kind)))
        if u is None:
            u = self.coins.coin(k, kind)[:, 0]
            self.cache[(k.moment, int(kind))] = u
        return float(u[lane])


_STATS = (("trades", None), ("intended_risk", "intended_risk"), ("intended_capped_risk", "intended_capped_risk"),
          ("realised_risk", "realised_risk"))


def _walk_one(us: np.ndarray, first: int, n: int, G: float, L: float, s: float) -> tuple[float, int]:
    """Single-lane R-10 stopped walk bit-for-bit identical to `RD.walk_run` / `RD.walk_outcome` without per-step
    1-element NumPy array dispatch overhead."""
    G_f, L_f, s_f = float(G), float(L), float(s)
    d = max(int(math.ceil(L_f / s_f - RD.SNAP)) - 1, 0)
    rho_d = L_f - d * s_f
    u_ = max(int(math.ceil(G_f / s_f - RD.SNAP)) - 1, 0)
    rho_u = G_f - u_ * s_f
    qt = s_f / (s_f + rho_u)
    qb = rho_d / (s_f + rho_d)
    qbb = rho_d / (rho_u + rho_d)
    i = 0
    for u in us[int(first):int(first) + int(n)].tolist():
        top = i == u_
        bot = i == -d
        if top:
            if bot:
                return (G_f, 1) if u < qbb else (-L_f, -1)
            if u < qt:
                return G_f, 1
            i -= 1
        elif bot:
            if u < qb:
                i += 1
            else:
                return -L_f, -1
        else:
            if u < 0.5:
                i += 1
            else:
                i -= 1
    return i * s_f, 0


def _base_draw(draw: Any) -> Any:
    """Q-306d: the vendored draw under its wrappers (each exposing `wrapped_draw`; at most eight deep)."""
    for _ in range(9):
        if not hasattr(type(draw), "wrapped_draw"):
            return draw
        draw = draw.wrapped_draw
    raise ValueError("REFUSED (Q-306d): a draw wrapped more than eight deep")


class RaceOver:
    """A vendored per-account draw, every attribute and call its own, its returned P&L replaced (ruling 1)."""

    def __init__(self, inner: Any, unit: _Unit | None, lane: int, outcome: str, log: list | None,
                 counts: dict | None, book: dict | None = None):
        object.__setattr__(self, "_inner", inner)
        object.__setattr__(self, "_unit", unit)
        object.__setattr__(self, "_lane", int(lane))
        object.__setattr__(self, "_mode", outcome)
        object.__setattr__(self, "_log", log)
        object.__setattr__(self, "_counts", counts)
        object.__setattr__(self, "_state", [0.0, 0.0, False])     # the floor's room at the start, today's net, ended
        # the lane's book, shared by its accounts' draws: the alerts handed out, the positions held by (day, market)
        object.__setattr__(self, "_book", book if book is not None else {"alerts": set(), "held": {}})
        object.__setattr__(self, "_table", None)                 # Q-306d: no table, the race unchanged

    def set_table(self, mode: TableMode) -> None:
        """Q-306d: this account's race under a solved state table (`TableMode`): a room-sized leaf sized as the solve
        sizes it, and the collect leaf's stretch admitted at the solve's whole-tick target. Set once, before any trade."""
        if not isinstance(mode, TableMode):
            raise ValueError(f"REFUSED (Q-306d): the table mode is a TableMode, got {type(mode).__name__}")
        if object.__getattribute__(self, "_table") is not None:
            raise ValueError("REFUSED (Q-306d): the race carries a table mode already")
        if object.__getattribute__(self, "_mode") != "race":
            raise ValueError("REFUSED (Q-306d): a solved table is read on the race outcome only")
        object.__setattr__(self, "_table", mode)

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_inner"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(self._inner, name, value)

    def begin_session(self, balance: float, floor: float) -> None:
        st = object.__getattribute__(self, "_state")
        st[0], st[1], st[2] = float(balance) - float(floor), 0.0, False
        begin = getattr(self._inner, "begin_session", None)
        if begin is not None:
            begin(balance=balance, floor=floor)

    def __call__(self, n: int, day: int, slot: int, cushion: np.ndarray, **kw: Any) -> np.ndarray:
        out = self._inner(n, day, slot, cushion, **kw)       # the engine's own keywords: its state is the engine's
        if self._mode == "vendored":
            if self._unit is not None and not math.isnan(float(np.asarray(out)[0])):
                lt = getattr(self._inner, "last_trade", None)
                if lt and not lt.get("stood_aside") and lt.get("realised_risk", lt.get("risk")):
                    self._hand_out(lt)
                    self._held(lt)
            return out
        table = object.__getattribute__(self, "_table")
        if kw.get("stretch") and table is None:
            raise ValueError("REFUSED: the baseline race takes no stretch exit (D-368; no registered baseline uses it)")
        pnl = float(np.asarray(out)[0])
        if math.isnan(pnl):
            return out
        lt = getattr(self._inner, "last_trade", None)
        if not lt or lt.get("stood_aside") or not lt.get("realised_risk", lt.get("risk")):
            return out
        if table is not None and bool(kw.get("stretch")) != bool(lt.get("stretch")):
            raise ValueError("REFUSED (Q-306d): the draw's report and the engine's call disagree on the stretch exit")
        self._hand_out(lt)                                    # refused before anything is booked
        st = object.__getattribute__(self, "_state")
        room = float(np.asarray(cushion)[0])
        if st[2]:
            self._uncount(lt)
            return np.array([math.nan])
        if table is not None and not self._table_size(lt, room, table):
            self._uncount(lt)                                 # Q-306d: the solve's room sizing leaves no micro
            return np.array([math.nan])
        risk = float(lt.get("realised_risk", lt.get("risk")))
        new, info = self._law(int(lt["historical_day"]), int(lt["trade_index"]), risk, lt, room, st, pnl)
        if math.isnan(new):
            self._uncount(lt)
        else:
            self._held(lt)
            st[1] += max(new, -room)
            stats = getattr(self._inner, "stats", None)
            if stats is not None and hasattr(stats, "need_exits"):
                stats.need_exits += int(info.get("need_hit", False)) - int(bool(lt.get("at_need")))
        lt.update({"u": None, "mae": None, "rr_used": None, "at_need": bool(info.get("need_hit", False)),
                   "race_law": info["law"], "race_kind": info["kind"], "race_R": info["R"],
                   "race_u": (new / risk) if not math.isnan(new) else None,
                   "race_need": bool(info.get("need_hit", False))})
        return np.array([new])

    def _hand_out(self, lt: Mapping[str, Any]) -> None:
        """The lead's ruling on C3-2: a lane handed a second rung of one alert is refused, never booked."""
        u = self._unit
        i, j = u.start + int(lt["historical_day"]), int(lt["trade_index"])
        f = u.facts.get((i, j))
        if f is None:
            raise ValueError(f"REFUSED: no facts for the block day {i}'s trade {j}")
        a = u.alert(i, f)
        alerts = object.__getattribute__(self, "_book")["alerts"]
        if a in alerts:
            raise ValueError(f"REFUSED (the lead's ruling on C3-2): lane {self._lane} is handed a second rung of the "
                             f"alert {a} (trade ({i}, {j})); each outcome is redrawn independently only where a lane "
                             "holds one rung of an alert -- the strict rule's case")
        alerts.add(a)

    def _held(self, lt: Mapping[str, Any]) -> None:
        """N-5, beside: a booked position entered while another of the lane's on its market is held -- some other
        position entered before it (at the same fill, the lower index) and not yet out. Independent of the order the
        engine books the accounts in: each position is counted once, when the later of the two is booked."""
        u = self._unit
        i, j = u.start + int(lt["historical_day"]), int(lt["trade_index"])
        f = u.facts[(i, j)]
        enter, leave = u.hold(i, j, f, lt.get("rr"))
        day = object.__getattribute__(self, "_book")["held"].setdefault((i, u.market(f)), {"pos": [], "over": set()})
        me = (enter, j)
        if any(o < me and x > enter for o, x in day["pos"]):
            day["over"].add(me)
        for o, x in day["pos"]:                           # a position booked earlier but entered after this one
            if me < o and leave > o[0]:
                day["over"].add(o)
        day["pos"].append((me, leave))
        c = object.__getattribute__(self, "_counts")
        if c is not None:
            c["overlaps"] = c.get("overlaps", 0) - day.get("n", 0) + len(day["over"])
        day["n"] = len(day["over"])

    def _uncount(self, lt: Mapping[str, Any]) -> None:
        """A trade the race leaves untaken, taken back out of the vendored draw's statistics."""
        stats = getattr(self._inner, "stats", None)
        if stats is None or not hasattr(stats, "trades"):
            return
        stats.trades -= 1
        for name, key in _STATS[1:]:
            if lt.get(key) is not None:
                setattr(stats, name, getattr(stats, name) - float(lt[key]))
        stats.need_exits -= int(bool(lt.get("at_need")))
        stats.room_capped -= int(bool(lt.get("room_capped")))
        stats.at_cap -= int(bool(lt.get("at_cap")))

    # -- Q-306d: the table mode (`TableMode`; never reached without one)

    def _solve_cost(self, lt: Mapping[str, Any], table: TableMode) -> dict[str, Any]:
        """Q-306d (B-1): the solve's cost a micro for this trade (`TableCosts.cost`: its rung by its risk a contract,
        its tier by the account's kind and the draw's cap)."""
        kind = str(getattr(_base_draw(object.__getattribute__(self, "_inner")), "kind", ""))
        if lt.get("risk_per_contract") is None:
            raise ValueError("REFUSED (Q-306d): a table trade needs its risk a contract (the tier sizing)")
        return table.costs.cost(kind, lt.get("cap_micros"), float(lt["risk_per_contract"]))

    def _micro_stop_side(self, lt: Mapping[str, Any], f: "TradeFacts") -> float:
        """Q-306d: the engine's own stop-side cost one micro pays (the entry's ticks and the round turn, the stop's
        ticks, a worse fill's on each), at the trade's own dollars a tick a micro (rpc / stop) and one micro's fee --
        the draw's fee schedule's (`SizingRule.fee_dollars(1)`) where it reports a fee, else the facts'. Logged beside
        the solve's (`TableCosts`), never sized on (B-1)."""
        rpc = float(lt["risk_per_contract"])
        d1 = rpc / float(f.stop_ticks)
        rule = getattr(_base_draw(object.__getattribute__(self, "_inner")), "rule", None)
        if lt.get("fee") is not None and rule is not None and getattr(rule, "fee_schedule", None) is not None:
            fee1 = float(rule.fee_dollars(1))
        elif f.fee_per_contract is not None:
            fee1 = float(f.fee_per_contract)
        else:
            raise ValueError("REFUSED (Q-306d): a micro's fee is unknown (no fee schedule, no fee a contract)")
        worse = float(self._unit.arm.worse_ticks) * d1
        return f.e_ticks * d1 + fee1 + worse + f.xs_ticks * d1 + worse

    def _table_size(self, lt: dict, room: float, table: TableMode) -> bool:
        """Q-306d: a room-sized leaf's trade (its intended risk the sentinel) cut to the solve's room sizing
        (`table_room_n`: n x (rpc + the solve's stop-side cost a micro, `TableCosts`, B-1) strictly inside the room),
        never more than the engine sized it (the vendored floor(room / rpc) and the cap); its record and the draw's
        statistics at that count. A dollar leaf's trade unchanged. False where no micro fits (logged
        `TABLE_ROOM_UNSIZED`, booked nothing: a stand-aside, counted beside the trades, m-5). An evaluation's only:
        a funded or paid room-sized leaf is refused until tested (m-4)."""
        if not table.room_sized(lt.get("intended_risk")):
            return True
        kind = str(getattr(_base_draw(object.__getattribute__(self, "_inner")), "kind", ""))
        if kind != "combine":
            raise ValueError(f"REFUSED (Q-306d, m-4): a room-sized leaf on a {kind} account is not tested")
        u = self._unit
        h, j = int(lt["historical_day"]), int(lt["trade_index"])
        _key, f = u.key(h, j, lt)
        n0 = lt.get("contracts")
        if n0 is None or lt.get("risk_per_contract") is None:
            raise ValueError("REFUSED (Q-306d): a room-sized trade needs whole contracts (the tier sizing)")
        n0 = int(n0)
        rpc = float(lt["risk_per_contract"])
        sc = self._solve_cost(lt, table)
        unit = sc["stop_side"]
        n = min(n0, table_room_n(room, rpc, unit))
        lt["table_room_sized"] = True
        lt["table_unit_cost"], lt["contracts_engine"] = unit, n0
        lt["table_unit_cost_engine"] = self._micro_stop_side(lt, f)
        lt["table_rung"], lt["table_tier"] = sc["rung"], sc["tier"]
        if n < 1:
            info = {"law": TABLE_ROOM_UNSIZED, "kind": None, "R": None, "G": float("nan"), "table_unit_cost": unit,
                    "table_unit_cost_engine": lt["table_unit_cost_engine"], "table_rung": sc["rung"],
                    "table_tier": sc["tier"], "contracts_engine": n0,
                    "rr_asked": None if lt.get("rr") is None else float(lt["rr"])}
            self._note(h, j, room, info, math.nan)
            return False
        if n != n0:
            old = float(lt.get("realised_risk") or n0 * rpc)
            lt["contracts"] = n
            lt["realised_risk"] = n * rpc
            if lt.get("fee") is not None:
                rule = _base_draw(object.__getattribute__(self, "_inner")).rule
                lt["fee"] = float(rule.fee_dollars(n))
            stats = getattr(_base_draw(object.__getattribute__(self, "_inner")), "stats", None)
            if stats is not None and hasattr(stats, "realised_risk"):
                stats.realised_risk += n * rpc - old
            if lt.get("at_cap") and lt.get("cap_micros") is not None and n < int(lt["cap_micros"]):
                lt["at_cap"] = False
                if stats is not None and hasattr(stats, "at_cap"):
                    stats.at_cap -= 1
        return True

    def _law(self, h: int, j: int, risk: float, lt: Mapping[str, Any], room: float, st: list, vend: float
             ) -> tuple[float, dict]:
        u, arm = self._unit, self._unit.arm
        key, f = u.key(h, j, lt)
        R = lt.get("rr")
        if R is None:
            raise ValueError("REFUSED (C2-6): the vendored draw read the trade at no R (no fallback; an abandon leaf "
                             "takes no trade)")
        R = float(R)
        kind = f.kinds.get(R)
        if kind is None:
            raise ValueError(f"REFUSED: the trade ({u.start + h}, {j}) carries no kind at R = {R}")
        d = risk / float(f.stop_ticks)                        # the position's dollars a tick
        fee = lt.get("fee")                                   # D-324: the engine's fee at the contracts held
        if fee is None:                                       # no fee schedule: the facts' a contract, at the contracts
            n_c = lt.get("contracts")
            if f.fee_per_contract is None or n_c is None:
                raise ValueError("REFUSED (C2-2): the draw reports no fee, and the facts no fee a contract or the draw "
                                 "no contracts")
            fee = float(f.fee_per_contract) * int(n_c)
        fee = float(fee)
        extra = float(arm.worse_ticks) * d
        e = f.e_ticks * d + fee + extra
        xt, xs, xf = f.xt_ticks * d + extra, f.xs_ticks * d + extra, f.xf_ticks * d + extra
        need = lt.get("need")
        table = object.__getattribute__(self, "_table")
        collect = None
        if table is not None and lt.get("stretch"):           # Q-306d: the collect leaf's stretch (D-379)
            if need is None or not (math.isfinite(float(need)) and float(need) > EPS):
                raise ValueError("REFUSED (Q-306d): a collect trade carries the engine's shortfall (need)")
            if lt.get("contracts") is None:
                raise ValueError("REFUSED (Q-306d): a collect trade needs whole contracts (the tier sizing)")
            if not any(abs(float(x) - float(table.r_max)) <= _TABLE_TOL for x in table.rs):
                raise ValueError(f"REFUSED (Q-306d, m-10): the table's carried R {table.rs} lack the menu's widest "
                                 f"{table.r_max}")
            sc = self._solve_cost(lt, table)                  # B-1: the solve's target side, never the engine's fee
            ct = int(lt["contracts"]) * sc["target_side"]
            collect = table_collect(float(need), d, e, xt, xs, xf, room, int(f.stop_ticks), table.r_max, ct)
            # m-10: the table's carried R, the audit's grid too (each carried by the route: `with_table`)
            Rs = sorted(float(x) for x in table.rs if target_ticks(x, f.stop_ticks) >= collect["g"])
            if any(x not in f.kinds for x in Rs):
                raise ValueError(f"REFUSED (Q-306d): the trade carries no kind at the table's R {Rs}")
            if not collect["traded"] or not Rs:              # the solve's `traded`: beyond the menu's widest
                info = {"law": TABLE_COLLECT_OUT, "R": None, "kind": None, "G": float(collect["g"]), "fee": fee,
                        "d": d, "need": need, "collect": True, "g_max": collect["g_max"], "stretch_rr": R,
                        "collect_ct": ct, "collect_ct_engine": e + xt, "table_rung": sc["rung"],
                        "table_tier": sc["tier"],
                        "hist_pnl": vend, "hist_rr_used": lt.get("rr_used"), "hist_at_need": bool(lt.get("at_need"))}
                self._note(h, j, room, info, math.nan)
                return math.nan, info
            stretch_rr, R = R, Rs[0]                          # the law by the kind of the bracket holding the target
            kind = f.kinds[R]
            G = float(collect["g"])                           # the shortfall's whole tick, the solve's (never rounded
            capped = False                                    # again, never the need cut's fraction)
        else:
            G = float(target_ticks(R, f.stop_ticks))
            capped = (need is not None and np.isfinite(float(need)) and float(need) > EPS
                      and (float(need) + e + xt) / d < G)
        if capped:
            G = (float(need) + e + xt) / d                    # the profit_level race: a win nets exactly the need
        info: dict[str, Any] = {"R": R, "kind": kind, "G": G, "fee": fee, "d": d, "need": need, "hist_pnl": vend,
                                "hist_rr_used": lt.get("rr_used"), "hist_at_need": bool(lt.get("at_need"))}
        if table is not None:                                 # Q-306d: the table's sizing notes, beside
            info.update({k: lt[k] for k in ("table_unit_cost", "table_unit_cost_engine", "contracts_engine",
                                            "table_rung", "table_tier") if k in lt})
        if collect is not None:
            info.update(collect=True, g_max=collect["g_max"], stretch_rr=stretch_rr, collect_ct=ct,
                        collect_ct_engine=e + xt, table_rung=sc["rung"], table_tier=sc["tier"])
            capped = True                                     # a win closes at the shortfall's whole tick (the solve's)
        if self._mode == "rebooked":
            out = self._rebooked(f, R, kind, d, fee, lt)
            info["law"] = "rebooked"
            self._note(h, j, room, info, out)
            return out, info
        if self._mode == "as_walked":
            if f.walked is None or R not in f.walked:
                raise ValueError("the as-walked reading needs each trade's historical gross at its R")
            side = 1.0 if u.uniform(u.alert_key(u.start + h, f), K.SIDE, self._lane) < 0.5 else -1.0  # sub 0
            if side > 0:
                gross_t = float(f.walked[R])
            elif f.walked_mirror is not None and R in f.walked_mirror:
                gross_t = float(f.walked_mirror[R])
            else:
                gross_t = -float(f.walked[R])
            if f.walked_mirror is not None:
                gross_t = max(-float(f.stop_ticks), min(float(G), gross_t))  # rc-11: bounded within [-stop, +target]
            out = -e + gross_t * d - xs     # the reflected path; the stop side's cost (n-5)
            info.update(law="as_walked", side=side, gross_ticks=gross_t)
            self._note(h, j, room, info, out)
            return out, info
        floor_room = st[0] + st[1]
        if arm.missed_q > 0 and u.uniform(key, K.MISSED, self._lane) < arm.missed_q:
            info["law"] = "missed"
            self._note(h, j, room, info, math.nan)
            return math.nan, info
        L_fill = min(f.stop_ticks * d, room - e - max(xs, xf))
        if not L_fill > EPS:
            if floor_room <= room + EPS:
                info["law"] = "fill_fail"
                self._note(h, j, room, info, -room)
                return -room, info
            st[2] = True
            info["law"] = "day_end"
            self._note(h, j, room, info, math.nan)
            return math.nan, info
        L = min(f.stop_ticks * d, room - e - xs)
        info.update(L=L, L_ticks=L / d)
        if f.has_move:
            d1 = float(int(f.be_open) - int(f.entry))
            d2 = float(int(f.limit) - int(f.be_open))
            s1 = RD.walk_step(float(f.sigma), d1, J.WALK_MAX)
            n1 = RD.walk_steps(float(f.sigma), d1, s1)
            s2 = RD.walk_step(float(f.sigma), d2, J.WALK_MAX)
            n2 = RD.walk_steps(float(f.sigma), d2, s2)
            if max(n1, n2) > J.WALK_MAX:
                raise ValueError("REFUSED (C2-10): a phase of the move reads past WALK_MAX")
            L_t = L / d
            us = self._walk_uniforms(key, n1 + n2)
            v1, k1 = _walk_one(us, 0, n1, G, L_t, float(s1))
            if k1 == 0:
                x = float(v1)
                moved = x >= MV.FAVOUR
                down2 = x if moved else (x + L_t)
                G2 = G - x
                v2, k2 = _walk_one(us, n1, n2, G2, down2, float(s2))
                if k2 == 1:
                    gross_t, kc = G, MV.TARGET
                elif k2 == -1:
                    gross_t, kc = (0.0, MV.BREAKEVEN) if moved else (-L_t, MV.STOP)
                else:
                    gross_t, kc = x + v2, MV.TIME
                info.update(move_x=x, move_moved=bool(moved), move_G2=float(G2), move_down2=float(down2))
            else:
                gross_t = G if k1 == 1 else -L_t
                kc = MV.TARGET if k1 == 1 else MV.STOP
                info.update(move_x=float("nan"), move_moved=False, move_G2=float("nan"), move_down2=float("nan"))
            cost = xt if kc == MV.TARGET else xs if kc in (MV.STOP, MV.BREAKEVEN) else xf
            out = -e + float(gross_t) * d - cost
            info.update(law="move", exit=kc, s1=s1, n1=n1, s2=s2, n2=n2, need_hit=bool(capped and kc == MV.TARGET))
            self._count(f, R, kc == MV.BREAKEVEN)
            self._note(h, j, room, info, out)
            return out, info
        if kind in ("t", "s"):
            p = L / (L + G * d)
            w = bool(RD.race_outcome(np.array([u.uniform(key, K.RACE, self._lane)]), np.array([p]), arm.plant_eps)[0])
            out = (-e + G * d - xt) if w else (-e - L - xs)
            info.update(law="race", p=p, exit=1 if w else -1, need_hit=bool(capped and w))
            self._note(h, j, room, info, out)
            return out, info
        T = float(max(1, int(f.limit) - int(f.entry)))
        s = RD.walk_step(float(f.sigma), T, J.WALK_MAX)
        n = RD.walk_steps(float(f.sigma), T, s)
        if n > J.WALK_MAX:
            raise ValueError("REFUSED (C2-10): the walk reads past WALK_MAX")
        us = self._walk_uniforms(key, n)
        v_t, kc = _walk_one(us, 0, n, G, L / d, float(s))
        cost = xt if kc == 1 else xs if kc == -1 else xf
        out = -e + float(v_t) * d - cost                     # a flatten past the floor: the engine clips it
        info.update(law="walk", exit=kc, s=s, n=n, need_hit=bool(capped and kc == 1))
        self._note(h, j, room, info, out)
        return out, info

    def _walk_uniforms(self, key: _Key, total: int) -> np.ndarray:
        """Draw `total` walk uniforms for this single lane in one C-level Philox call (bit-for-bit identical to
        `coins.coin(key, K.WALK, ...)` while recording the key in `KeyGuard`)."""
        coins, lane = self._unit.coins, self._lane
        coins.record(key, K.WALK, [lane])
        if hasattr(coins, "units") and hasattr(coins, "twin"):
            ukey = coins.units[lane].coin_key(key.moment, K.WALK, key.underlying)
            return K.uniforms(ukey, int(total), twin=coins.twin)
        return coins.coin(key, K.WALK, int(total), np.asarray([lane]), first=0, record=False)[0]

    def _reader(self, key: _Key):
        coins, lane = self._unit.coins, self._lane
        coins.record(key, K.WALK, [lane])

        def read(rows, first, count):
            return coins.coin(key, K.WALK, count, np.asarray([lane])[rows], first=first, record=False)

        return read

    def _rebooked(self, f: TradeFacts, R: float, kind: str, d: float, fee: float, lt: Mapping[str, Any]) -> float:
        """The costs' identity: the trade's historical gross at R re-booked with the race arm's costs (C2-2's test)."""
        if lt.get("at_need"):
            return float(lt["need"])
        if f.walked is None or R not in f.walked:
            raise ValueError("the rebooked arm needs each trade's historical gross at its R")
        ex = {"t": f.xt_ticks, "s": f.xs_ticks, "b": f.xs_ticks, "f": f.xf_ticks}[kind]
        return float(f.walked[R]) * d - f.e_ticks * d - fee - ex * d

    def _count(self, f: TradeFacts, R: float, redrawn_b: bool) -> None:
        c = object.__getattribute__(self, "_counts")
        if c is None:
            return
        c["move_trades"] += 1
        c["b_redrawn"] += int(redrawn_b)
        c["b_historical"] += int(f.kinds.get(R) == "b")
        c["be_differs"] += int(f.be_vendored is not None and int(f.be_vendored) != int(f.be_open))
        c["be_unrecorded"] += int(f.be_vendored is None)         # a move, but no recorded vendored move bar

    def _note(self, h, j, room, info, out) -> None:
        log = object.__getattribute__(self, "_log")
        if log is not None:
            log.append({"i": self._unit.start + h, "j": j, "lane": self._lane, "acct": getattr(self._inner, "key", None),
                        "room": room, "out": out, **info})


def replay(blocks: Sequence[Any], args: Mapping[str, Any], horizon: int, *, unit: _Unit | None = None, lane: int = 0,
           outcome: str = "race", log: list | None = None, counts: dict | None = None) -> Any:
    """`customer_slices.replay`'s call (the vendored `SharedDayDraws` over the blocks in replay, the job's draw and
    path arguments, the vendored `simulate_lockstep_path`), each account's draw wrapped in `RaceOver`."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import simulate_lockstep_path
    from propedge.campaign.shared_days import SharedDayDraws

    if outcome not in OUTCOMES:
        raise ValueError(f"outcome is one of {OUTCOMES}, got {outcome!r}")
    if outcome != "vendored" and unit is None:
        raise ValueError("the race needs the unit's coin field and the trades' facts")
    n = int(horizon)
    sd = SharedDayDraws({0: list(blocks[:n])}, seed=args["seed"], replay=True, **args["draws"])
    kw = sd.lockstep_kwargs()
    if "flip" in kw:
        raise ValueError("REFUSED: a flip stream is not read on the baseline mode")
    cf, ff = kw["combine_draw_factory"], kw["funded_draw_factory"]
    book: dict = {"alerts": set(), "held": {}}             # the lane's: its accounts' draws share it
    kw["combine_draw_factory"] = lambda i, d: RaceOver(cf(i, d), unit, lane, outcome, log, counts, book)
    kw["funded_draw_factory"] = lambda i, d: RaceOver(ff(i, d), unit, lane, outcome, log, counts, book)
    return simulate_lockstep_path(args["draws"]["protocol"], seed=args["seed"], horizon_days=n + 1, **args["path"],
                                  **kw)


@dataclass
class BaselineRecords(J.Records):
    """`three_way_journey.Records` on the baseline mode, with the counts printed beside (C2-4, N-1) and the paths and
    laws' logs when kept."""

    move_trades: np.ndarray | None = None     # trades given the move law
    b_redrawn: np.ndarray | None = None       # the `b` exits the move law redrew among them
    b_historical: np.ndarray | None = None    # FV3's historical `b` exits among the same trades
    be_differs: np.ndarray | None = None      # those whose vendored move bar differs from s + 1
    be_unrecorded: np.ndarray | None = None   # those with a move but no recorded vendored move bar (C3-10)
    overlaps: np.ndarray | None = None        # N-5: positions entered while another on the market was held (beside,
    #                                           a known limit of the independent redraw; never deciding)
    rung_alerts: int = 0                      # the window's schedule alerts with two or more trades (beside)
    paths: tuple = ()
    logs: tuple = ()
    outcome: str = "race"


def simulate(blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], TradeFacts], start: int,
             seed_indices: Sequence[int], horizon: int, *, seed: int, part: int, history: int, block_sessions: int,
             dates: Any = None, arm: J.ArmSpec = J.ArmSpec(), budget: float | None = None,
             guard: K.KeyGuard | None = None, outcome: str = "race", keep_paths: bool = False, log: bool = False,
             calendar: frozenset | None = None) -> BaselineRecords:
    """The units (start, c), c in `seed_indices`: each U1's replay of the job's blocks from `start` for `horizon`
    sessions, its trades' outcomes redrawn on the unit's coin field (`outcome="race"`), passed through (`"vendored"`,
    the identity), re-booked as walked (`"rebooked"`, the costs' identity) or reflected (`"as_walked"`, beside)."""
    J.check_window(start, horizon, block_sessions)
    TF.check_dates(dates, start, horizon, block_sessions, seed=seed, calendar=calendar)
    idx = [int(c) for c in seed_indices]
    if len(set(idx)) != len(idx):
        raise ValueError("REFUSED: a seed index repeats (two lanes would read one coin field)")
    if arm.enforcement_q > 0 or arm.reading != "martingale":
        raise ValueError("REFUSED: the baseline mode reads the martingale outcome at 0 % denial (the vendored outcome "
                         "is `outcome='vendored'`, the reflected one `outcome='as_walked'`)")
    if len(blocks) < start + horizon:
        raise ValueError("the job's blocks end before the window")
    coins = J.CoinLanes(seed, part, history, start, idx, guard, arm.twin)
    unit = _Unit(facts, blocks, start, coins, arm)
    path_kw = args["path"]
    bankroll, lag = float(path_kw["initial_bankroll"]), int(path_kw["payout_lag_days"])
    out = {k: [] for k in ("rel", "first_pass", "first_pay", "ahead", "accounts", "balance", "arrivals")}
    names = ("move_trades", "b_redrawn", "b_historical", "be_differs", "be_unrecorded", "overlaps")
    side = {k: [] for k in names}
    paths, logs, fills = [], [], []
    for j in range(len(idx)):
        lg: list = []
        cnt = {k: 0 for k in names}
        p = replay(blocks[start:start + horizon], args, horizon, unit=unit, lane=j, outcome=outcome, log=lg,
                   counts=cnt)
        r = TF.records_of(p, bankroll=bankroll, lag=lag, horizon=horizon, budget=budget)
        for k in out:
            out[k].append(r[k])
        for k in names:
            side[k].append(cnt[k])
        fills.append(sum(1 for x in lg if x["law"] == "fill_fail"))
        if keep_paths:
            paths.append(p)
        if log:
            logs.append(lg)
    n = len(idx)
    return BaselineRecords(start=int(start), seed_indices=tuple(idx),
                           rel=np.asarray(out["rel"]).reshape(n, horizon + 1),
                           first_pass=np.asarray(out["first_pass"], np.int64),
                           first_pay=np.asarray(out["first_pay"], np.int64), ahead=np.asarray(out["ahead"], np.int64),
                           arrivals=out["arrivals"], accounts=np.asarray(out["accounts"], np.int64), budget=budget,
                           balance=np.asarray(out["balance"], float), fill_failures=np.asarray(fills, np.int64),
                           **{k: np.asarray(v, np.int64) for k, v in side.items()},
                           rung_alerts=unit.rung_alerts(start, horizon),
                           paths=tuple(paths), logs=tuple(logs), outcome=outcome)


__all__ = ["TASK", "EPS", "OUTCOMES", "KINDS", "FV3_OPENS", "move_bar", "TradeFacts", "target_ticks", "alert_sigma", "RaceOver", "replay",
           "BaselineRecords", "simulate", "TABLE_KEY", "TABLE_COLLECT_OUT", "TABLE_ROOM_UNSIZED", "TABLE_LAWS",
           "TableMode", "TableCosts", "table_room_n", "table_collect"]

"""Q-237 (E-319 (2)) step (a): a PROTOTYPE vectorised Topstep path -- many lanes at once, numpy arrays over lanes, one
Python loop over the sessions and, inside a session, over the day's trades in the router's order.

    from extended import topstep_fast as TF2
    out = TF2.simulate(blocks, args, facts, start, seed_indices, horizon, seed=..., part=..., history=...)
    out.lanes[j]   # lane j's summary: the cash series, the path's totals, every Combine and funded account's record,
                   # and (log=True) every trade the race booked

**Not admitted (E-319 (2)(b)).** Nothing is read on this path until a tolerance-zero, path-for-path identity to TB
(`extended/three_way_baseline.py`, `outcome="race"`) admits it, with branch fixtures, a mutant for each rule, a standing
sampled TB audit and the red team's read. Step (a) is the prototype and its rate on a synthetic Topstep fixture.

**What it implements** -- TB's reading of a registered baseline on Topstep's rules, `vendor/stage2/propedge/campaign/
lockstep.py`'s `simulate_lockstep_path` with `shared_days.SharedDayDraws(replay=True, mode="rotation")`, its
`TradeRouter` and `sizing.TierSizedDraw`, every draw's P&L replaced by `three_way_baseline.RaceOver._law`:
- the calendar (calendar day 0 the purchase day; day t trades the window's block t - 1) and the purchases: the
  subscription at purchase and each rebill, a Combine abandoned when a rebill is unaffordable, the concurrent and
  total caps, no purchase while a pass waits (`stop_buying_when_queued`), ruin;
- the Combine: its session's slots, the need-aware exit (D-306) and the consistency-capped exit (D-313), the floor's
  liquidation clip, a breach, the 16:00 CT lock (the trailing floor and its lock at the start), the
  consistency-raised target and the pass, `combine_max_days`;
- the hold queue, the activation fee at activation, the seat freed the day after a funded account ends -- or at that
  close under `seat_frees = "same_evening"` (D-339);
- the funded account: the trailing floor and its lock, a breach, the Standard path's winning days or the Consistency
  path, the request day left out of the cycle (8284233), the payout (its cap, share of the balance, keep balance,
  minimum, split and fee; the floor hardened at the lock), the payout's arrival after the lag, `funded_horizon_days`;
- the risk policy (Phase / Tiers / Leaf: risk, R, max_trades, abandon; the inputs to the cent where declared), read at
  each session's start and at the close for the next session (D-334, D-335), the abandon at both;
- the sizing: whole micros under the tier's headroom cap (the Combine's limit; the funded ladder at the session's
  balance, or its entry tier), the stand-aside (D-301), the room cap (D-313) and out of room (D-318), the fee at size
  (D-324);
- the router: the longest-waiting account (D-216's stamps; ties by the day's key order), `can_take` (D-318), each
  account's session cap (D-162), the cross-account rule (D-339: a trade refused while a position on the opposite side
  is open on any of the lane's accounts, its sides required, D-348), the strict rule (D-429), each position held to its
  exit at its account's R whenever the holding is on in effect -- its switch, the cross-account rule or the strict rule
  (D-349, D-351, `SharedDayDraws`' own reading) -- or flat-account routing by the log's exit without them;
- the race (`RaceOver._law`): the take at the fill (a fill failure at the floor, a day ended at a daily limit), the
  need-capped target, the race by kind, R-10's walk, the time-limited move law (two phases), measure 28's missed
  share, measure 29's worse fill, P3's plant, the antithetic twin -- on the unit's coin field, the same uniforms
  (`three_way_fastkeys.coin_uniforms`, admitted bit-identical to the scalar key path).

**Refused, not covered** (each raises): the Responsible Trading Program and tier 3's denial (a `ConductModel` with
`rtp` or `enforcement_p`), resets, the Focused Trader Program, the D-630 entry options, flips,
the XFA second trade and collect phase, a household rule, another account class (a daily loss limit's fixture class
included), activation on pass, `stop_day_on_win/loss`, a routing rule, `max_attempts`, `reinvest=False`, a shared
wallet, the KeyGuard's records, `fixed_risk` sizing, a policy node other than Phase / Tiers / Leaf, a leaf sourcing a
flip or a collect; a room-capped job outside the registered baselines' and the tests' coin fields (E-323 m-5: D-318's
end reads a look-ahead, `topstep_coverage.ROOM_CAP_ROLES`).

**The guard (E-323 B-1)**: `simulate` is admitted first (`extended.topstep_audit.admit_fast`): only inside an open
`topstep_audit.Audit`'s run or under a named exemption; its body `_simulate` refuses outside that admission.

**Step (b)** (E-319 (2)(b), E-320 (3)): every option is held to `extended/topstep_coverage.py`'s table (implemented,
inert, supplied or refused by name); D-501's purchase budget is implemented; TB's own refusals are repeated here (the
window's block bound, the dates, a lane handed a second rung of one alert, the protocol's slots below the busiest day,
the policy's tier-1 validation); `logic_mutant` compiles in one named defect (`LOGIC_MUTANTS`) for the identity's
positive controls only. `extended/topstep_audit.py` is the standing sampled TB audit every run on this path carries.

**Q-238 (E-326 (3), E-330): F-13's design options.** With `levers` (an `extended.levers_path.Levers`) the reference is
no longer TB's own replay but F-13's (`extended/survey_replay.simulate`: TB with RD-03's re-composed path,
`levers_path.simulate_lockstep_path(..., levers=lv)`), and the path reproduces its marked additions:
- **A10, house money** (`Levers.house`, `LeverState`'s (c)): the trigger at the first close whose cash, after the day's
  payout arrivals, is above the initial bankroll by more than EPS; after it, under `stop` every evaluation purchase and
  rebill withheld, under `zero` one that would leave net cash at or below zero; an activation withheld under either
  rule when it would (the pass waits). A rebill withheld abandons its evaluation at the start of its billing day
  (U-2), not counted with the cash abandons (`combines_abandoned`), as the lever path counts it;
- **A12, Back2Funded** (`Levers.reactivations`, (a)): at each evening's seat step, first, every funded account lost
  today by a breach (closed, not abandoned, no payout in its life) is offered a reactivation up to its XFA's limit;
  one the cash cannot pay, or (a later evening) one with no free seat, is offered again each evening until its window
  -- calendar days on the run's dates -- lapses; a reactivation pays its fee, takes the lost account's seat (or a free
  one), and is a new funded account (a new index, its Combine's index and purchase day the lost account's);
- **the causal out-of-room threshold** (`min_rpc`, E-321 ruling 1): D-318's end reads the declared least risk a micro
  at every R the policy asks for (`survey_replay.causal_offered`), never the log's minimum; a lookup at another R
  refuses, as `survey_replay.check_offered` refuses the run. Under it the room cap runs under any issued coin role
  (no look-ahead is read); D-318's log minimum (`min_rpc = survey_replay.VENDORED_D318`) keeps E-323 m-5's roles.
A9 at `exp_none` only (the expiry refused), and the levers' seat and price keywords (read by `levers_args`, never by
the path) refused; the counters are records (not emitted). A18's `lock` (a funded class) stays refused.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

from extended import three_way_baseline as TB
from extended import three_way_fastkeys as F
from extended import three_way_journey as J
from extended import three_way_keys as K
from extended import three_way_move as MV
from extended import three_way_redraw as RD
from extended import topstep_coverage as COV

TASK = "Q-237"
EPS_RACE = TB.EPS                       # RaceOver's (the journey's) 1e-6
NONE = -1
#: law codes of a booked (or refused) trade, as TB's log names them
LAWS = ("none", "race", "walk", "move", "fill_fail", "day_end", "missed")
L_NONE, L_RACE, L_WALK, L_MOVE, L_FILL, L_DAYEND, L_MISSED = range(7)
_KIND_CODE = {"t": 0, "s": 1, "f": 2, "b": 3}

Refused = COV.Refused
#: E-323 m-5: the coin fields a room-capped job runs under (`topstep_coverage.ROOM_CAP_ROLES`, checked there)
ROOM_CAP_ROLES = COV.ROOM_CAP_ROLES

#: the logic mutants (positive controls of the identity, never a run's): name -> the defect compiled in
LOGIC_MUTANTS: dict[str, str] = {
    "pass_strict": "the Combine passes only strictly above its target (no EPS)",
    "floor_not_trailing": "the Combine's floor never trails the balance",
    "combine_lock_ignored": "the Combine floor's lock ignored",
    "consistency_target_flat": "the consistency-raised target never raised",
    "funded_lock_ignored": "the funded floor's lock ignored",
    "payout_floor_soft": "the funded floor not hardened at a payout",
    "winning_day_any_gain": "a winning day any day with a gain (the minimum ignored)",
    "request_day_counted": "the Payout request day counted in the new cycle",
    "consistency_share_ignored": "the Consistency path's best-day share ignored",
    "payout_cap_ignored": "the payout's cap ignored",
    "keep_balance_ignored": "the keep balance ignored",
    "lag_short": "a payout arrives a day early",
    "rebill_late": "the rebill a day late",
    "activation_free": "the activation fee not charged",
    "seat_rule_flipped": "the seat-freeing rule flipped (the same evening for the next session, and back)",
    "queue_ignored": "purchases made while a pass waits",
    "total_cap_no_queue": "the accounts in all counted without the hold queue",
    "budget_window_short": "the purchase budget's window a day short",
    "need_ignored": "the need-aware exit's need ignored (the full target)",
    "allowance_ignored": "the consistency cap's allowance never stops the day",
    "stand_aside_ignored": "the stand-aside's share ignored",
    "room_cap_ignored": "the room cap ignored",
    "oor_close_skipped": "out of room not read at the close (D-335)",
    "router_tie_reversed": "the router's ties broken Combine first",
    "strict_gap_ignored": "the strict rule's gap ignored (only the open position)",
    "fee_log": "the log's fee kept in place of the fee at size",
    "clip_off": "a loss past the floor not liquidated there",
    "funded_horizon_late": "the funded horizon a day late",
    "tier_previous": "the funded ladder read a tier low",
    "close_policy_skipped": "the next session's decision not read at the close (D-334, D-335)",
    "race_p_stop": "the race's odds at the stop, not the room-capped loss",
    "breakeven_as_stop": "a move's breakeven booked as a stop",
    "fill_floor_room": "a fill failure read against the floor's room only",
    "ruin_no_queue": "ruin read without the hold queue",
    "cross_account_ignored": "the cross-account rule's opposite position not refused (D-339)",
    "cross_same_side": "the cross-account rule refuses a trade on the same side, not the opposite (D-339)",
    "cross_hold_not_implied": "the cross-account rule without the holding it implies (D-351): positions held to the "
                              "log's single exit",
    "cross_open_inclusive": "a position counted open at its own exit minute by the cross-account rule",
    # ---- Q-238: F-13's design options (the lever path's A10 and A12, the causal threshold)
    "house_trigger_before_arrivals": "house money's trigger read before the day's payout arrivals",
    "house_zero_as_stop": "house money's `zero` rule read as `stop`",
    "house_rebill_ignored": "house money never withholds a rebill",
    "house_activation_ignored": "house money never withholds an activation",
    "house_purchase_ignored": "house money never withholds an evaluation purchase",
    "reactivation_window_sessions": "a reactivation's wait counted in sessions against its window in calendar days",
    "reactivation_limit_ignored": "a reactivation's per-XFA limit ignored",
    "reactivation_fee_free": "a reactivation's fee not charged",
    "reactivation_paid_eligible": "a loss after a payout offered a reactivation",
    "reactivation_seat_not_kept": "a reactivation does not take its lost account's seat (it needs a free one)",
    "causal_threshold_log": "D-318's log minimum read in place of the declared causal threshold",
}


def pymax(a, b):
    """Python's `max(a, b)` elementwise: `a` unless `b > a` (np.maximum may pick the other signed zero)."""
    return np.where(b > a, b, a)


def pymin(a, b):
    """Python's `min(a, b)` elementwise: `a` unless `b < a`."""
    return np.where(b < a, b, a)


# ------------------------------------------------------------------------------------------------ the job, compiled


@dataclass
class _Trade:
    """One trade of the window, its facts compiled (everything the race and the router read)."""

    h: int
    j: int
    i: int                       # the absolute block day (the coin key's session)
    entry: float                 # the block's entry_t
    exit_t: float
    exit_by_rr: dict             # R -> exit time (NaN where none)
    u_by_rr: dict                # R -> the log's net outcome in R (NaN: no outcome at that R)
    rpc: float
    log_fee: float | None        # the block's fee a micro-equivalent (D-324), None where the block has none
    moment: int
    underlying: str
    f: Any                       # the TradeFacts
    kind_by_rr: dict             # R -> kind code
    G_by_rr: dict                # R -> FV3's target ticks, float
    walk: tuple | None = None    # (s, n) of the walk without a move
    move: tuple | None = None    # (s1, n1, s2, n2) of the move law
    side: int = 0                # D-339: the trade's side (+1 / -1; 0 where the log carries none)


@dataclass
class _Job:
    trades_by_day: list           # h -> list of _Trade in the router's event order
    n_blocks: int
    rr_menu: tuple
    min_rpc: dict                 # R (or None) -> the least rpc offering it (D-318)


def _compile(blocks: Sequence[Any], facts: Mapping[tuple[int, int], Any], start: int, horizon: int) -> _Job:
    win = list(blocks[start:start + horizon])
    carried = [set(float(r) for r in b.r_by_rr) for b in win if b.r_by_rr is not None]
    rr_menu = tuple(sorted(set.intersection(*carried))) if carried else ()
    out = []
    for h, b in enumerate(win):
        i = start + h
        m = len(np.asarray(b.pnl))
        if m and (b.entry_t is None or b.exit_t is None):
            raise Refused("flat routing needs every trade day's entry and exit times")
        entry = np.asarray(b.entry_t if b.entry_t is not None else [], float)
        exit_t = np.asarray(b.exit_t if b.exit_t is not None else [], float)
        rpc = np.asarray(b.risk_per_contract, float) if m else np.zeros(0)
        fee = getattr(b, "fee", None)
        sides = np.asarray(b.sides, int) if (m and getattr(b, "sides", None) is not None) else None
        subs: dict[int, int] = {}
        day = []
        for j in range(m):
            f = facts.get((i, j))
            if f is None:
                raise Refused(f"no facts for the block day {i}'s trade {j}")
            if abs(float(rpc[j]) - f.stop_ticks * f.tick_value) > 1e-9:
                raise Refused(f"(C2-8) the trade ({i}, {j})'s stop is {rpc[j]} a contract, its facts "
                              f"{f.stop_ticks * f.tick_value}")
            if abs(float(entry[j]) - float(f.entry)) > 1e-9:
                raise Refused(f"(C2-8) the trade ({i}, {j}) fills at {entry[j]}, its facts at {f.entry}")
            sub = subs.get(int(f.decision), 0)
            subs[int(f.decision)] = sub + 1
            if sub + 1 > K.MOMENT_SUBS:
                raise Refused("more than MOMENT_SUBS trades at one moment")
            ex_rr = {float(R): float(v[j]) for R, v in (b.exit_by_rr or {}).items()}
            u_rr = {float(R): float(v[j]) for R, v in (b.r_by_rr or {}).items()}
            kinds = {float(R): _KIND_CODE[k] for R, k in f.kinds.items()}
            G = {float(R): float(TB.target_ticks(float(R), f.stop_ticks)) for R in rr_menu}
            t = _Trade(h=h, j=j, i=i, entry=float(entry[j]), exit_t=float(exit_t[j]), exit_by_rr=ex_rr, u_by_rr=u_rr,
                       rpc=float(rpc[j]), log_fee=(None if fee is None else float(np.asarray(fee, float)[j])),
                       moment=K.moment(i, int(f.decision), sub), underlying=f.underlying, f=f, kind_by_rr=kinds,
                       G_by_rr=G, side=(int(sides[j]) if sides is not None and len(sides) > j else 0))
            K.UNDERLYING[f.underlying]                      # an unknown underlying refuses here (KeyError)
            if f.has_move:
                d1 = float(int(f.be_open) - int(f.entry))
                d2 = float(int(f.limit) - int(f.be_open))
                s1 = RD.walk_step(float(f.sigma), d1, J.WALK_MAX)
                n1 = RD.walk_steps(float(f.sigma), d1, s1)
                s2 = RD.walk_step(float(f.sigma), d2, J.WALK_MAX)
                n2 = RD.walk_steps(float(f.sigma), d2, s2)
                if max(n1, n2) > J.WALK_MAX:
                    raise Refused("(C2-10) a phase of the move reads past WALK_MAX")
                t.move = (s1, n1, s2, n2)
            else:
                T = float(max(1, int(f.limit) - int(f.entry)))
                s = RD.walk_step(float(f.sigma), T, J.WALK_MAX)
                n = RD.walk_steps(float(f.sigma), T, s)
                if n > J.WALK_MAX:
                    raise Refused("(C2-10) the walk reads past WALK_MAX")
                t.walk = (s, n)
            day.append(t)
        order = np.argsort(entry, kind="stable") if m else []     # the router's events: (entry, 0, j), stable
        out.append([day[int(q)] for q in order])
    min_rpc: dict = {}
    for R in list(rr_menu) + [None]:
        vals = []
        for day in out:
            for t in day:
                if R is None or (R in t.u_by_rr and np.isfinite(t.u_by_rr[R])):
                    vals.append(t.rpc)
        min_rpc[R] = float(min(vals)) if vals else math.inf
    return _Job(trades_by_day=out, n_blocks=len(win), rr_menu=rr_menu, min_rpc=min_rpc)


# ------------------------------------------------------------------------------------------------ the risk policy


class _Policy:
    """`RiskPolicy`'s Phase / Tiers / Leaf tree read over arrays: (risk, R, max_trades, abandon) per row."""

    def __init__(self, policy: Any, rr_menu: tuple):
        from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

        if type(policy) is not RiskPolicy:
            raise Refused(f"the prototype reads a plain RiskPolicy, not {type(policy).__name__}")
        self.Leaf, self.Phase, self.Tiers = Leaf, Phase, Tiers
        self.root = policy.root
        self._check(self.root, rr_menu)

    def _check(self, node: Any, rr_menu: tuple) -> None:
        if type(node) is self.Leaf:
            if node.source != "strategy":
                raise Refused(f"a leaf sourcing a {node.source!r} is not covered")
            if not node.abandon and node.rr is None:
                raise Refused("(C2-6) a trading leaf without an R: TB refuses a trade read at no R")
            if node.rr is not None and float(node.rr) not in rr_menu:
                raise Refused(f"the leaf's R {node.rr} is not carried by every day of the log")
            return
        if type(node) is self.Phase:
            for n in (node.combine, node.funded) + ((node.paid,) if node.paid is not None else ()):
                self._check(n, rr_menu)
            return
        if type(node) is self.Tiers:
            for _, n in node.tiers:
                self._check(n, rr_menu)
            return
        raise Refused(f"a policy node {type(node).__name__} is not covered")

    def decide(self, st: Mapping[str, np.ndarray], n: int) -> tuple[np.ndarray, ...]:
        risk = np.full(n, np.nan)
        rr = np.full(n, np.nan)
        mt = np.full(n, NONE, np.int64)
        ab = np.zeros(n, bool)
        self._eval(self.root, np.ones(n, bool), st, (risk, rr, mt, ab))
        return risk, rr, mt, ab

    def _eval(self, node: Any, mask: np.ndarray, st: Mapping[str, np.ndarray], out: tuple) -> None:
        if not mask.any():
            return
        if type(node) is self.Leaf:
            risk, rr, mt, ab = out
            risk[mask] = float(node.risk)
            rr[mask] = np.nan if node.rr is None else float(node.rr)
            mt[mask] = NONE if node.max_trades is None else int(node.max_trades)
            ab[mask] = bool(node.abandon)
            return
        if type(node) is self.Phase:
            ph = st["phase"]
            self._eval(node.combine, mask & (ph == 0), st, out)
            if node.paid is not None:
                self._eval(node.funded, mask & (ph == 1), st, out)
                self._eval(node.paid, mask & (ph == 2), st, out)
            else:
                self._eval(node.funded, mask & (ph >= 1), st, out)
            return
        v = np.asarray(st[node.on], float)
        if np.isnan(v[mask]).any():
            raise Refused("a policy input is NaN")
        froms = np.asarray([float(f) for f, _ in node.tiers])
        k = np.maximum(np.searchsorted(froms, v, side="right") - 1, 0)    # bisect_right, else the first tier
        for q, (_, child) in enumerate(node.tiers):
            self._eval(child, mask & (k == q), st, out)


def _cents_py(x: np.ndarray) -> np.ndarray:
    """D-328: `float(round(float(x) + 0.0, 2))` elementwise -- Python's correctly rounded decimal rounding (the
    reference `_cents` is held to, bit for bit, `tests/test_topstep_levers.py`)."""
    return np.asarray([float(round(float(v) + 0.0, 2)) for v in np.asarray(x, float).ravel()]).reshape(np.shape(x))


#: Q-238's rate diagnostic: `_cents` vectorised exactly. Within |x| < CENTS_BOUND the product 100 x is computed with an
#: error under 2e-6 (its ulp's half), so wherever it lies more than CENTS_TIE from a half-integer its rint is the exact
#: decimal rounding's integer k, and k / 100 (an exact integer divided exactly once) is the double nearest k / 100 --
#: Python's `round(x, 2)` exactly, the sign of a zero included; every other element (near a half-cent, large, not
#: finite) is rounded by Python itself
CENTS_BOUND = 1e8
CENTS_TIE = 1e-4


def _cents(x: np.ndarray) -> np.ndarray:
    """D-328: `float(round(float(x) + 0.0, 2))` elementwise, equal to `_cents_py` bit for bit (the sign of zero
    included) at a fraction of its cost (Q-238's rate diagnostic)."""
    v = np.asarray(x, float) + 0.0
    y = v * 100.0
    k = np.rint(y)
    with np.errstate(invalid="ignore"):
        near = ~(np.abs(v) < CENTS_BOUND) | (np.abs(np.abs(y - np.floor(y)) - 0.5) < CENTS_TIE)
    out = k / 100.0
    if near.any():
        out = np.where(near, 0.0, out)
        out[near] = _cents_py(v[near])
    return out.reshape(np.shape(x))


# ------------------------------------------------------------------------------------------------ the walk's draws


class _Streams:
    """One numpy Philox a lane, re-keyed for each walk: the declared law's stream (`three_way_keys.uniforms`: the
    key's SeedSequence state is the Philox key, counter zero, buffer empty) read in C, `pos` outputs read so far."""

    def __init__(self, n: int, twin: bool):
        self.twin = bool(twin)
        self.bg = [None] * n
        self.pos = np.zeros(n, np.int64)
        self._st = None

    def seed(self, lanes: np.ndarray, state32: np.ndarray) -> None:
        keys = np.ascontiguousarray(state32).view(np.uint64)
        for r, ln in enumerate(lanes.tolist()):
            bg = self.bg[ln]
            if bg is None:
                bg = self.bg[ln] = np.random.Philox(key=keys[r])
                if self._st is None:
                    self._st = bg.state
            else:
                st = self._st
                st["state"]["counter"] = np.zeros(4, np.uint64)
                st["state"]["key"] = keys[r]
                st["buffer"] = np.zeros(4, np.uint64)
                st["buffer_pos"] = 4
                st["has_uint32"] = 0
                st["uinteger"] = 0
                bg.state = st
        self.pos[lanes] = 0

    def check(self, lanes: np.ndarray, first: int) -> None:
        if not (self.pos[lanes] == int(first)).all():
            raise RuntimeError("a continued walk's streams are not at its first output")

    def read(self, lanes: np.ndarray, count: int) -> np.ndarray:
        raw = np.empty((lanes.size, int(count)), np.uint64)
        bgs = self.bg
        for r, ln in enumerate(lanes.tolist()):
            raw[r] = bgs[ln].random_raw(int(count))
        self.pos[lanes] += int(count)
        return K.to_uniform(raw >> np.uint64(12), self.twin)


#: the chunks a walk reads (steps), growing: an early absorption reads little, a long walk few calls
_CHUNKS = (48, 96, 192, 384, 768)


def _walk_block(U: np.ndarray, i0: np.ndarray, u_: np.ndarray, d: np.ndarray, qt: np.ndarray, qb: np.ndarray,
                qbb: np.ndarray):
    """`three_way_redraw._walk_lanes` over a block of steps at once, exactly: the walk moves up where u < 1/2 except at
    its two last lattice points, where `RD._walk_lanes` reads q_top / q_bot / q_both. Before the first step taken from
    a last point whose move is not the plain one (an absorption, or -- only with a residual off the lattice by SNAP --
    a move the other way), the walk is the plain cumulated walk. Returns (i, kind, absorbed, the step's index, the
    rows whose first special step is a turn, not an absorption: walked again step by step by the caller)."""
    rows, c = U.shape
    up = U < 0.5
    P = i0[:, None] + np.cumsum(np.where(up, 1, -1), axis=1)
    Pp = np.empty_like(P)
    Pp[:, 0] = i0
    Pp[:, 1:] = P[:, :-1]
    top = Pp == u_[:, None]
    bot = Pp == -d[:, None]
    both = top & bot
    tq = top & ~bot
    bq = bot & ~top
    a_top = (tq & (U < qt[:, None])) | (both & (U < qbb[:, None]))
    a_bot = (bq & ~(U < qb[:, None])) | (both & ~(U < qbb[:, None]))
    turn = (tq & ~(U < qt[:, None]) & up) | (bq & (U < qb[:, None]) & ~up)      # the true move against the plain one
    ev = a_top | a_bot | turn
    has = ev.any(axis=1)
    k = np.argmax(ev, axis=1)
    r = np.arange(rows)
    is_turn = has & turn[r, k]
    absorbed = has & ~is_turn
    kind = np.where(absorbed, np.where(a_top[r, k], 1, -1), 0)
    i_end = np.where(has, Pp[r, k], P[:, -1])
    return i_end, kind, absorbed, is_turn


def _walk_streams(streams: _Streams, lanes: np.ndarray, G, L, s: float, n: int) -> tuple[np.ndarray, np.ndarray]:
    """`RD.walk_run`'s outcome (values in ticks, kinds 1 / -1 / 0) for the lanes, reading their streams by chunks."""
    return _walk_read(lambda rows, pos, c: streams.read(lanes[rows], c), lanes.size, G, L, s, n)


def _walk_read(read, m: int, G, L, s: float, n: int) -> tuple[np.ndarray, np.ndarray]:
    """The block walk on `read(rows, first, count)`'s uniforms (rows of 0 .. m - 1, steps first .. first + count - 1;
    every row read in order, only while it walks)."""
    G, L, u_, d, qt, qb, qbb = RD._ends_lanes(G, L, s, m)
    i = np.zeros(m, np.int64)
    kind = np.zeros(m, np.int64)
    alive = np.ones(m, bool)
    pos, ci = 0, 0
    while pos < n and alive.any():
        c = min(_CHUNKS[min(ci, len(_CHUNKS) - 1)], n - pos)
        ci += 1
        rows = np.flatnonzero(alive)
        U = read(rows, pos, c)
        ii, kk, ab, tr = _walk_block(U, i[rows], u_[rows], d[rows], qt[rows], qb[rows], qbb[rows])
        if tr.any():                                   # a turn: these rows step by step, exactly as RD walks them
            q = np.flatnonzero(tr)
            rq = rows[q]
            i2, k2, al2 = RD._walk_lanes(U[q], i[rq], kind[rq], alive[rq], u_[rq], d[rq], qt[rq], qb[rq], qbb[rq], c)
            ii[q], kk[q], ab[q] = i2, k2, ~al2
        i[rows], kind[rows] = ii, kk
        alive[rows] = ~ab
        pos += c
    val = np.where(kind == -1, -L, np.where(kind == 1, G, i * float(s))).astype(float)
    return val, kind


# ------------------------------------------------------------------------------------------------ the result


@dataclass
class FastResult:
    lanes: list                                   # one summary dict a lane (`summary_keys`)
    branches: dict                                # branch -> times it fired, summed over lanes
    seconds: float = 0.0
    lane_sessions: int = 0
    lane_trades: int = 0                          # trades booked (a law row), summed over lanes
    timers: dict = field(default_factory=dict)


class _Table:
    """A (lanes x accounts) record table grown as accounts are made (one row per lane, one column per index)."""

    def __init__(self, n: int, names: Sequence[str], cap: int = 8):
        self.n, self.cap = n, cap
        self.cols = {k: np.full((n, cap), np.nan) for k in names}

    def ensure(self, need: int) -> None:
        if need > self.cap:
            new = max(need, 2 * self.cap)
            for k, a in self.cols.items():
                b = np.full((self.n, new), np.nan)
                b[:, :self.cap] = a
                self.cols[k] = b
            self.cap = new

    def put(self, lanes: np.ndarray, idx: np.ndarray, **vals: Any) -> None:
        if lanes.size == 0:
            return
        self.ensure(int(idx.max()) + 1)
        for k, v in vals.items():
            self.cols[k][lanes, idx] = v


_C_FIELDS = ("index", "purchase_day", "resolved_on", "passed", "failed", "unresolved", "abandoned", "pass_day",
             "fail_day", "days", "trades", "balance", "floor", "subscriptions_paid", "out_of_room",
             "abandoned_by_policy")
_F_FIELDS = ("index", "activation_day", "ended_on", "closed", "days", "trades", "balance", "floor", "n_payouts",
             "first_payout_day", "gross_paid", "cash", "abandoned", "combine_index", "combine_purchase_day",
             "peak_before_payout", "balance_at_first_payout", "credited")
_C_INT = {"index", "purchase_day", "resolved_on", "pass_day", "fail_day", "days", "trades", "subscriptions_paid"}
_C_BOOL = {"passed", "failed", "unresolved", "abandoned", "out_of_room", "abandoned_by_policy"}
_F_INT = {"index", "activation_day", "ended_on", "days", "trades", "n_payouts", "first_payout_day", "combine_index",
          "combine_purchase_day"}
_F_BOOL = {"closed", "abandoned", "credited"}
PATH_FIELDS = ("final_cash", "total_fees", "total_payouts", "attempts_started", "accounts_funded",
               "accounts_ever_paid", "days_to_first_payout", "peak_queue_length", "passes_on_hold_at_end",
               "passes_forfeited", "combines_abandoned", "combines_out_of_room", "combines_abandoned_by_policy",
               "funded_abandoned", "ruined", "ruin_day", "initial_bankroll", "max_drawdown", "max_drawdown_frac",
               "payout_gaps")


# ------------------------------------------------------------------------------------------------ the simulation


def _validate(args: Mapping[str, Any], tb_kw: Mapping[str, Any], arm: J.ArmSpec, blocks: Sequence[Any],
              start: int, horizon: int, seed: Any) -> None:
    """Every option against the coverage table and the refusals that read options alone (`topstep_coverage.check_job`:
    the table, rotation, the payout timing, D-501's budget, the policy's tier 1, the bankroll, the room cap's roles),
    then the vendored refusals that read the blocks (so the fast path refuses where TB refuses, never runs what TB
    would not)."""
    COV.check_job(args, tb_kw, arm, seed)
    dr = args["draws"]
    proto = dr["protocol"]
    busiest = max((len(np.asarray(b.pnl)) for b in blocks[start:start + horizon]), default=0)
    if int(proto.trades_per_day) < busiest:
        raise Refused(f"(SharedDayDraws) the protocol's trades_per_day ({proto.trades_per_day}) is below the window's "
                      f"busiest day ({busiest} trades)")


def simulate(blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], Any], start: int,
             seed_indices: Sequence[int], horizon: int, *, seed: Any, part: int, history: int,
             arm: J.ArmSpec = J.ArmSpec(), log: bool = False, rules: Any = None, kernel: str = "numpy",
             kernel_mutant: int = 0, block_sessions: int | None = None, dates: Any = None,
             calendar: frozenset | None = None, budget: float | None = None, guard: Any = None,
             outcome: str = "race", logic_mutant: str | None = None, levers: Any = None,
             min_rpc: Any = None) -> FastResult:
    """The fast path, **admitted first** (E-323 B-1, `extended.topstep_audit.admit_fast`): only inside an open
    `topstep_audit.Audit`'s run or under a named exemption (pytest; the identity script; the bench on synthetic
    fixtures), a planted defect (`logic_mutant`, `kernel_mutant`, a mutant ledger `rules`) only under pytest; refused
    (`topstep_audit.GuardRefused`) otherwise, before anything is read. Then `_simulate`, its kernel calls admitted.
    `levers` and `min_rpc` (Q-238): F-13's replay (`survey_replay.simulate`'s keywords; the module docstring)."""
    from extended import topstep_audit as TA

    TA.admit_fast(seed=seed, part=part, logic_mutant=logic_mutant, kernel_mutant=kernel_mutant, rules_override=rules)
    with TA._fast_body():
        return _simulate(blocks, args, facts, start, seed_indices, horizon, seed=seed, part=part, history=history,
                         arm=arm, log=log, rules=rules, kernel=kernel, kernel_mutant=kernel_mutant,
                         block_sessions=block_sessions, dates=dates, calendar=calendar, budget=budget, guard=guard,
                         outcome=outcome, logic_mutant=logic_mutant, levers=levers, min_rpc=min_rpc)


def _lever_options(levers: Any, min_rpc: Any, args: Mapping[str, Any], dates: Any) -> tuple[Any, float | None, tuple]:
    """Q-238: (the levers, the declared causal threshold or None, the R values it is declared at) -- refused where
    `survey_replay.simulate` refuses (a min_rpc neither a declared threshold nor `VENDORED_D318`, a reactivation without
    dates, a policy without a trading leaf at an R, the vendored cache's source changed) and where the fast path does
    not reach (`topstep_coverage.check_levers`)."""
    if levers is None:
        if min_rpc is not None:
            raise Refused("REFUSED (Q-238): min_rpc is read on F-13's lever path only (survey_replay); TB's replay reads "
                          "D-318's log minimum")
        return None, None, ()
    from extended import levers_path as LP
    from extended import survey_replay as SRP

    try:
        lv = LP.check_levers(levers)
    except TypeError as e:
        raise Refused(f"REFUSED (Q-238): {e}") from None
    COV.check_levers(lv)
    if min_rpc is None or isinstance(min_rpc, bool) or (isinstance(min_rpc, str) and min_rpc != SRP.VENDORED_D318):
        raise Refused(f"REFUSED (E-323 m2-2): min_rpc is the declared threshold or {SRP.VENDORED_D318!r}, got "
                      f"{min_rpc!r}")
    if lv.reactivations and dates is None:
        raise Refused("REFUSED: a reactivation's window is read in calendar days: the replay needs its dates")
    if isinstance(min_rpc, str):
        return lv, None, ()
    try:
        v = float(min_rpc)
    except (TypeError, ValueError):
        v = math.nan
    if not (v > 0 and math.isfinite(v)):
        raise Refused(f"REFUSED: the causal threshold is a positive risk a micro, got {min_rpc!r}")
    bad = SRP.cache_source_problems()
    if bad:
        raise Refused(f"REFUSED: the vendored offered cache's source changed: {bad}")
    try:
        rrs = SRP.policy_rrs(args)
    except SRP.ReplayRefused as e:
        raise Refused(str(e)) from None
    return lv, v, tuple(float(r) for r in rrs)


def _simulate(blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], Any], start: int,
              seed_indices: Sequence[int], horizon: int, *, seed: Any, part: int, history: int,
              arm: J.ArmSpec = J.ArmSpec(), log: bool = False, rules: Any = None, kernel: str = "numpy",
              kernel_mutant: int = 0, block_sessions: int | None = None, dates: Any = None,
              calendar: frozenset | None = None, budget: float | None = None, guard: Any = None,
              outcome: str = "race", logic_mutant: str | None = None, levers: Any = None,
              min_rpc: Any = None) -> FastResult:
    """TB's units (start, c), c in `seed_indices`, all at once. `rules` replaces the job's rules (a mutant's ledger,
    for the positive controls only); None reads the job's own. `kernel` (E-320 (2)): "numpy", the reference, or
    "numba", the compiled draws and walk (`extended.topstep_kernel`), refused when numba is missing -- never a silent
    fallback. `kernel_mutant`: a defect compiled into the kernel (its identity's positive controls only).
    `block_sessions`, `dates`, `calendar`, `budget`, `guard`, `outcome`: TB's keywords, checked as TB checks them
    (`block_sessions` None: the blocks' length); `budget`, `guard` and any outcome but "race" refused (coverage).
    `logic_mutant`: one of `LOGIC_MUTANTS`, a defect compiled into the path (the identity's positive controls only).
    Refused unless `simulate` admitted the call (E-323 B-1)."""
    import time

    from extended import topstep_audit as TA

    TA.require_body()

    from extended import three_way_firm as TFM
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import EPS, check_purchase_budget
    from propedge.campaign.risk_policy import MLL, NO_LINE
    from propedge.campaign.sizing import ENTRY_TIER, MICROS_PER_MINI
    from propedge.contract.payout_timing import DEFAULT_PAYOUT_TIMING, request_day_excluded

    t_all = time.perf_counter()
    if kernel not in ("numpy", "numba"):
        raise Refused(f"kernel is 'numpy' or 'numba', got {kernel!r}")
    if logic_mutant is not None and logic_mutant not in LOGIC_MUTANTS:
        raise Refused(f"unknown logic mutant {logic_mutant!r}")
    LM = logic_mutant
    compiled = kernel == "numba"
    if compiled:
        from extended import topstep_kernel as KN

        KN.require()
    bs = len(blocks) if block_sessions is None else int(block_sessions)
    try:                                              # TB's own refusals first, in TB's order
        J.check_window(start, horizon, bs)
        TFM.check_dates(dates, start, horizon, bs, seed=seed, calendar=calendar)
    except ValueError as e:
        raise Refused(str(e)) from None
    idx = np.asarray([int(c) for c in seed_indices], np.int64)
    if len(set(idx.tolist())) != len(idx):
        raise Refused("a seed index repeats")
    if arm.enforcement_q > 0 or arm.reading != "martingale":
        raise Refused("REFUSED (Q-237 coverage): arm.enforcement_q / arm.reading -- the martingale outcome at 0 % denial "
                      "only (TB refuses any other)")
    if len(blocks) < start + horizon:
        raise Refused("the job's blocks end before the window")
    tb_kw = {"block_sessions": block_sessions, "dates": dates, "calendar": calendar, "budget": budget, "guard": guard,
             "outcome": outcome, "log": log}
    if levers is not None or min_rpc is not None:           # Q-238: F-13's replay's keywords
        tb_kw.update(levers=levers, min_rpc=min_rpc)
    lv, causal, causal_rrs = _lever_options(levers, min_rpc, args, dates)
    _validate(args, tb_kw, arm, blocks, start, horizon, seed)
    COV.check_facts(facts)
    dr, pk = args["draws"], args["path"]
    proto, sizing = dr["protocol"], dr["sizing"]
    R_ = pk["rules"] if rules is None else rules
    if not R_.liquidate_at_floor:
        raise Refused("floor_mode 'none' (rejected by propsim D-04)")
    bud = pk.get("purchase_budget")
    budget_on = bud is not None
    bud_k, bud_w = check_purchase_budget(bud) if budget_on else (0, 0)
    if LM == "budget_window_short":
        bud_w = max(1, bud_w - 1)
    params = getattr(proto, "params", None) or {}
    need_aware = bool(params.get("need_aware_exits", False))
    cons_cap = bool(params.get("consistency_cap_exits", False))
    cents = bool(params.get("decision_inputs_cents", False))
    cpol, fpol = proto.combine_policy(), proto.funded_policy()
    tpd_c, tpd_f = int(cpol.trades_per_day), int(fpol.trades_per_day)
    standard = fpol.payout_path == "standard"
    cap_pay = float(R_.std_cap if standard else R_.cons_cap)
    excl_next = bool(request_day_excluded(pk.get("payout_timing", DEFAULT_PAYOUT_TIMING)))
    gap = dr.get("one_at_a_time")
    gap = None if gap is None else float(gap)
    cross = bool(dr.get("cross_account", False))                  # D-339: the cross-account rule
    # D-351 / D-429: the holding to each position's own exit, as SharedDayDraws turns it on -- its switch, the
    # cross-account rule (which implies it) or the strict rule
    hold_own = bool(dr.get("hold_to_own_exit")) or (cross and LM != "cross_hold_not_implied") or gap is not None
    same_evening = str(params.get("seat_frees", "next_session")) == "same_evening"     # D-339: the seat's freeing
    if LM == "seat_rule_flipped":
        same_evening = not same_evening
    able = bool(dr.get("route_able", False))
    stop_q = bool(pk.get("stop_buying_when_queued", True))
    sub_fee, act_fee = float(pk["subscription"]), float(pk["activation"])
    billing, lag = int(pk["billing_days"]), int(pk["payout_lag_days"])
    Cc, Cf = int(pk.get("max_concurrent_combines", 1)), int(pk["max_concurrent_accounts"])
    tot = pk.get("max_total_accounts")
    tot = None if tot is None else int(tot)
    cmax_days, fhor = int(pk.get("combine_max_days", 2000)), int(pk.get("funded_horizon_days", 504))
    mll, target, frac = float(R_.mll), float(R_.profit_target), float(R_.consistency_max_day_frac)
    c_lock = R_.combine_mll_lock_at
    x_lock, x_start = float(R_.xfa_lock_at), float(R_.xfa_mll_start)
    win_min = float(R_.std_winning_day_min)
    # sizing
    ladder_th = np.asarray(sizing.ladder.thresholds, float)
    ladder_mi = np.asarray(sizing.ladder.minis, np.int64) * int(sizing.ladder.micros_per_mini)
    entry_tier = sizing.mode == ENTRY_TIER
    hf = float(sizing.headroom_frac)
    c_cap_micros = int(math.floor(hf * int(sizing.combine_limit_micros)))
    first_cap = int(math.floor(hf * int(ladder_mi[0])))           # the funded ladder's first tier, in micros
    sa = {k: sizing.stand_aside_for(k) for k in ("combine", "funded")}
    rcap = {k: sizing.room_capped(k) for k in ("combine", "funded")}
    fee_sched = sizing.fee_schedule
    win = list(blocks[start:start + horizon])                     # SharedDayDraws' route blocks (TB's window)
    if cross and any(len(np.asarray(b.pnl)) and getattr(b, "sides", None) is None for b in win):
        raise Refused("(SharedDayDraws) the cross-account rule needs each trade's side on every trade day (D-339, "
                      "D-348)")
    if hold_own and any(len(np.asarray(b.pnl)) and b.exit_by_rr is None for b in win):
        raise Refused("(SharedDayDraws) holding a position to its own exit (and the cross-account rule, which implies "
                      "it) needs each trade's exit time at every R on every trade day (D-349, D-351)")
    job = _compile(blocks, facts, start, horizon)
    policy = _Policy(pk["risk_policy"], job.rr_menu)
    H = int(horizon) + 1
    n = len(idx)
    lanes = np.arange(n)
    extra_ticks = float(arm.worse_ticks)
    coin_args = (seed, int(part), int(history))
    br = {}                                       # branch -> times fired

    def fire(name: str, k) -> None:
        k = int(np.count_nonzero(k)) if not isinstance(k, (int, np.integer)) else int(k)
        if k:
            br[name] = br.get(name, 0) + k

    # ---- lane state
    cash = np.full(n, float(pk["initial_bankroll"]))
    tick = np.zeros(n, np.int64)
    attempts = np.zeros(n, np.int64)
    nfund = np.zeros(n, np.int64)
    ever_paid = np.zeros(n, np.int64)
    fees_tot = np.zeros(n)
    pays_tot = np.zeros(n)
    peak_q = np.zeros(n, np.int64)
    forfeited = np.zeros(n, np.int64)
    c_aband_n = np.zeros(n, np.int64)
    c_oor_n = np.zeros(n, np.int64)
    c_abpol_n = np.zeros(n, np.int64)
    f_ab_n = np.zeros(n, np.int64)
    first_arr = np.full(n, NONE, np.int64)
    bought = np.zeros((n, H), np.int64) if budget_on else None      # D-501: Combine purchases a day
    ruined = np.zeros(n, bool)
    ruin_day = np.full(n, NONE, np.int64)
    cash_series = np.zeros((n, H))
    active_series = np.zeros((n, H), np.int64)        # funded accounts held at each close (CampaignPath's)
    arrivals: list = []                               # (lanes, day) of every payout's arrival (the campaign's gaps)
    trades_by_day = np.zeros((n, H), np.int64)
    # ---- Combine slots
    zc = lambda dt=float, v=0: np.full((n, Cc), v, dt)                         # noqa: E731
    c_occ, c_idx, c_pday = zc(bool, False), zc(np.int64, NONE), zc(np.int64, NONE)
    c_B, c_F, c_best = zc(), zc(), zc()
    c_days, c_trades, c_subs = zc(np.int64), zc(np.int64), zc(np.int64)
    c_passed, c_failed, c_unres, c_aband, c_abpol, c_oor = (zc(bool, False) for _ in range(6))
    c_pass_day, c_fail_day, c_res = zc(np.int64, NONE), zc(np.int64, NONE), zc(np.int64, NONE)
    c_astart = zc(np.int64, NONE)
    c_risk, c_rr = zc(), zc(float, np.nan)
    c_mt, c_dab = zc(np.int64, NONE), zc(bool, False)
    c_stamp = zc(np.int64, NONE)
    # ---- funded slots
    zf = lambda dt=float, v=0: np.full((n, Cf), v, dt)                         # noqa: E731
    f_occ, f_idx, f_aday = zf(bool, False), zf(np.int64, NONE), zf(np.int64, NONE)
    f_B, f_F = zf(), zf()
    f_days, f_trades = zf(np.int64), zf(np.int64)
    f_closed, f_aband = zf(bool, False), zf(bool, False)
    f_ended = zf(np.int64, NONE)
    f_win, f_wd = zf(np.int64), zf(np.int64)
    f_wp, f_wb, f_since = zf(), zf(), zf()
    f_paid_once, f_req_next = zf(bool, False), zf(bool, False)
    f_cash, f_gross = zf(), zf()
    f_np, f_first = zf(np.int64), zf(np.int64, NONE)
    f_peak, f_bfirst = zf(), zf(float, np.nan)
    f_cidx, f_cpday = zf(np.int64, NONE), zf(np.int64, NONE)
    f_risk, f_rr = zf(), zf(float, np.nan)
    f_mt, f_dab = zf(np.int64, NONE), zf(bool, False)
    f_stamp = zf(np.int64, NONE)
    # ---- the hold queue (passed Combines waiting for a seat), FIFO
    QN = max(Cc + (tot or 0) + 4, 8)
    q_cidx, q_cpday = np.full((n, QN), NONE, np.int64), np.full((n, QN), NONE, np.int64)
    q_len = np.zeros(n, np.int64)
    # ---- requests by arrival day, in request order (amount, mask) per funded rank
    pend: dict[int, list] = {}
    pay_events: list = []                          # (lanes, funded index, rel day, net)
    crec = _Table(n, _C_FIELDS)
    frec = _Table(n, _F_FIELDS)
    rows: list = []                                # trade log rows (log=True): arrays per event
    n_rows = 0
    timers = {"route": 0.0, "trade": 0.0, "law": 0.0, "walk": 0.0, "close": 0.0, "other": 0.0}
    # ---- Q-238: the lever path's options (A10 house money, A12 Back2Funded; `levers_path.LeverState`)
    bank_init = float(pk["initial_bankroll"])
    house = "off" if lv is None else str(lv.house)
    if house == "zero" and LM == "house_zero_as_stop":
        house = "stop"
    h_on = house != "off"
    h_trig = np.full(n, NONE, np.int64)                # the day of each lane's trigger (NONE: not yet)
    react = lv is not None and int(lv.reactivations) > 0
    r_limit = int(lv.reactivations) if react else 0
    r_fee = 0.0 if not react or LM == "reactivation_fee_free" else float(lv.reactivation_fee)
    r_wait: list = [[] for _ in range(n)]              # per lane: (index, slot, closed on, root, Combine idx, its day)
    r_root: dict = {}                                  # (lane, funded index) -> its XFA's first index
    r_used: dict = {}                                  # (lane, root) -> reactivations so far
    r_refused: dict = {"limit": set(), "cash": set(), "seat": set()}    # (lane, index): LeverState's refusal sets
    if react:
        from datetime import date as _date

        wd = list(dates)[int(start):int(start) + int(horizon)]
        ords = [_date.fromisoformat(str(d)[:10]).toordinal() for d in wd]
        day_ord = [ords[0], *ords] if ords else []
        r_window = int(lv.reactivation_window_days)
        if LM == "reactivation_window_sessions":
            day_ord = None

        def elapsed(d0: int, d1: int) -> int:
            """`LeverState.elapsed`: calendar days from engine day d0 to d1 on the run's dates."""
            if day_ord is None:
                return int(d1) - int(d0)
            k = len(day_ord) - 1
            return int(day_ord[min(int(d1), k)]) - int(day_ord[min(int(d0), k)])

    def house_net_after(c: np.ndarray, fee: float) -> np.ndarray:
        """`LeverState._net(cash - fee) <= EPS`: net cash after the fee not above zero."""
        return (c - float(fee)) - bank_init <= EPS

    def withholds_purchase(c: np.ndarray) -> np.ndarray:
        if not h_on or LM == "house_purchase_ignored":
            return np.zeros(n, bool)
        on = h_trig != NONE
        return on & (np.ones(n, bool) if house == "stop" else house_net_after(c, sub_fee))

    def withholds_activation(c: np.ndarray) -> np.ndarray:
        if not h_on or LM == "house_activation_ignored":
            return np.zeros(n, bool)
        return (h_trig != NONE) & house_net_after(c, act_fee)

    def withholds_rebill(c: np.ndarray) -> np.ndarray:
        if not h_on or LM == "house_rebill_ignored":
            return np.zeros(n, bool)
        on = h_trig != NONE
        return on & (np.ones(n, bool) if house == "stop" else house_net_after(c, sub_fee))

    def house_trigger(day: int) -> None:
        """`LeverState.after_arrivals`: the first close whose net cash is above zero."""
        if h_on:
            t = (h_trig == NONE) & (cash - bank_init > EPS)
            if t.any():
                h_trig[t] = day
                fire("house money triggered", t)

    def put_c(ln: np.ndarray, sl: np.ndarray) -> None:
        crec.put(ln, c_idx[ln, sl], index=c_idx[ln, sl], purchase_day=c_pday[ln, sl], resolved_on=c_res[ln, sl],
                 passed=c_passed[ln, sl], failed=c_failed[ln, sl], unresolved=c_unres[ln, sl],
                 abandoned=c_aband[ln, sl], pass_day=c_pass_day[ln, sl], fail_day=c_fail_day[ln, sl],
                 days=c_days[ln, sl], trades=c_trades[ln, sl], balance=c_B[ln, sl], floor=c_F[ln, sl],
                 subscriptions_paid=c_subs[ln, sl], out_of_room=c_oor[ln, sl], abandoned_by_policy=c_abpol[ln, sl])

    def put_f(ln: np.ndarray, sl: np.ndarray) -> None:
        frec.put(ln, f_idx[ln, sl], index=f_idx[ln, sl], activation_day=f_aday[ln, sl], ended_on=f_ended[ln, sl],
                 closed=f_closed[ln, sl], days=f_days[ln, sl], trades=f_trades[ln, sl], balance=f_B[ln, sl],
                 floor=f_F[ln, sl], n_payouts=f_np[ln, sl], first_payout_day=f_first[ln, sl],
                 gross_paid=f_gross[ln, sl], cash=f_cash[ln, sl], abandoned=f_aband[ln, sl],
                 combine_index=f_cidx[ln, sl], combine_purchase_day=f_cpday[ln, sl], peak_before_payout=f_peak[ln, sl],
                 balance_at_first_payout=f_bfirst[ln, sl])

    def new_funded(a: np.ndarray, s_: np.ndarray, cidx: np.ndarray, cpday: np.ndarray) -> None:
        """A funded account made tonight in the seats `s_` of the lanes `a` (an activation, or Q-238's reactivation):
        the next index, its Combine's index and purchase day, the funded leg's risk at activation."""
        f_occ[a, s_] = True
        f_idx[a, s_] = nfund[a]
        f_aday[a, s_] = day
        f_B[a, s_] = 0.0
        f_F[a, s_] = x_start
        for arr, v in ((f_days, 0), (f_trades, 0), (f_win, 0), (f_wd, 0), (f_np, 0)):
            arr[a, s_] = v
        for arr in (f_wp, f_wb, f_since, f_cash, f_gross, f_peak):
            arr[a, s_] = 0.0
        for arr in (f_closed, f_aband, f_paid_once, f_req_next, f_dab):
            arr[a, s_] = False
        f_ended[a, s_] = NONE
        f_first[a, s_] = NONE
        f_bfirst[a, s_] = np.nan
        f_cidx[a, s_] = cidx
        f_cpday[a, s_] = cpday
        f_risk[a, s_] = float(proto.funded_risk)
        f_rr[a, s_] = np.nan
        f_mt[a, s_] = NONE
        f_stamp[a, s_] = NONE
        nfund[a] += 1

    def c_alive() -> np.ndarray:
        return c_occ & ~(c_passed | c_failed | c_unres | c_aband)

    def state(kind: str, day: int, ln: np.ndarray, sl: np.ndarray) -> dict:
        money = _cents if cents else (lambda x: np.asarray(x, float))
        if kind == "combine":
            B, Fl = c_B[ln, sl], c_F[ln, sl]
            phase = np.zeros(ln.size, np.int64)
            since = c_astart[ln, sl]
            win = np.zeros(ln.size, np.int64)
            gapv = np.full(ln.size, NO_LINE)
            req = np.zeros(ln.size, np.int64)
        else:
            B, Fl = f_B[ln, sl], f_F[ln, sl]
            paid = f_np[ln, sl] > 0
            phase = np.where(paid, 2, 1)
            sd = f_aday[ln, sl] + 1
            fp = f_first[ln, sl]
            since = np.where(paid & (fp >= 0), sd + fp + 1, sd)
            win = f_win[ln, sl]
            gapv = np.where(paid, money(f_since[ln, sl]), NO_LINE)
            req = f_req_next[ln, sl].astype(np.int64)
        bal = money(B)
        cush = money(B - Fl)
        return {"phase": phase, "balance": bal, "cushion": cush, "cushion_frac": cush / MLL,
                "days_in_state": np.maximum(0, int(day) - since), "win_days": win, "line_gap": gapv,
                "request_day": req}

    def cap_micros(kind_c: bool, B: np.ndarray) -> np.ndarray:
        """`SizingRule.cap_micros` at the session's balance: the Combine's limit, the funded ladder's tier."""
        if kind_c:
            return np.full(B.shape, c_cap_micros, np.int64)
        if entry_tier:
            allow = np.full(B.shape, int(ladder_mi[0]), np.int64)
        else:
            k = np.maximum(np.searchsorted(ladder_th, B, side="right") - 1 - (LM == "tier_previous"), 0)
            allow = ladder_mi[k]
        return np.floor(hf * allow).astype(np.int64)

    def size(kind: str, t: _Trade, risk: np.ndarray, cap: np.ndarray, room: np.ndarray | None):
        """`size_trade`, the stand-aside and the room cap: (contracts, stood aside, at the tier's cap). `room` None: not
        capped."""
        rpc = t.rpc
        nn = np.floor(risk / rpc).astype(np.int64)
        at_cap = nn >= cap                                   # size_trade's at_cap: the uncapped count reached it
        nn = np.where(nn > cap, cap, nn)
        stood = np.zeros(nn.shape, bool)
        s_ = sa[kind]
        if s_ is not None:
            share = 0.0 if LM == "stand_aside_ignored" else s_[0]
            stood = (nn * rpc + 1e-9 < share * risk) | (rpc + 1e-9 < s_[1])
        if room is not None and rcap[kind] and LM != "room_cap_ignored":
            nr = np.floor(np.maximum(room, 0.0) / rpc + 1e-9).astype(np.int64)
            nn = np.where(nr < nn, nr, nn)
        return nn, stood, at_cap

    def u_at(t: _Trade, rr: np.ndarray) -> np.ndarray:
        out = np.full(rr.shape, np.nan)
        for R in np.unique(rr[~np.isnan(rr)]):
            m = rr == R
            out[m] = t.u_by_rr.get(float(R), np.nan)
        return out

    def oor(kind_rr: np.ndarray, B: np.ndarray, Fl: np.ndarray) -> np.ndarray:
        """D-318 for a room-capped Combine: its room buys no micro at the least stop offering its R."""
        if not rcap["combine"]:
            return np.zeros(B.shape, bool)
        m = np.empty(B.shape)
        nanr = np.isnan(kind_rr)
        if causal is not None and LM != "causal_threshold_log":
            # Q-238 (E-321 ruling 1): the declared threshold at the declared R values only; a lookup elsewhere is the
            # log's minimum read, which `survey_replay.check_offered` refuses after the path
            other = nanr | ~np.isin(np.where(nanr, 0.0, kind_rr), np.asarray(causal_rrs, float))
            if other.any():
                raise Refused("REFUSED: the out-of-room threshold left its declared value: an account's R is not one "
                              f"the policy declares ({list(causal_rrs)}) -- the log's smallest stop would be read")
            m[:] = float(causal)
            return B - Fl + 1e-9 < m
        m[nanr] = job.min_rpc[None]
        for R in np.unique(kind_rr[~nanr]):
            m[kind_rr == R] = job.min_rpc.get(float(R), math.inf)
        return B - Fl + 1e-9 < m

    streams = _Streams(n, arm.twin)
    kcache = np.zeros((n, 2), np.uint64)              # the compiled walk's keys of each lane's current trade

    def keys_of(t: _Trade, rows_lane: np.ndarray, draw_kind: int) -> np.ndarray:
        M = F.key_matrix(seed, "coin", part=int(part), history=int(history), seed_index=idx[rows_lane],
                         start=int(start), underlying=K.UNDERLYING[t.underlying], moment=int(t.moment),
                         draw_kind=int(draw_kind))
        return F.seed_state32(M, 4)

    def coin1(t: _Trade, rows_lane: np.ndarray, draw_kind: int) -> np.ndarray:
        """One uniform of each lane's coin key (the race's, the missed share's)."""
        if compiled:
            ks = np.ascontiguousarray(keys_of(t, rows_lane, draw_kind)).view(np.uint64)
            return KN.uniforms(ks, 0, 1, arm.twin, kernel_mutant)[:, 0]
        return F.coin_uniforms(*coin_args, idx[rows_lane], int(start), t.moment, draw_kind, 1, arm.twin,
                               t.underlying)[:, 0]

    def walk(t: _Trade, rows_lane: np.ndarray, G: np.ndarray, Lt: np.ndarray, s: int, nst: int, first: int):
        """R-10's walk of the lanes `rows_lane` (lane numbers) on trade t's WALK uniforms from output `first`: a
        fresh stream at 0 (the key derived as `three_way_fastkeys` derives it), else the streams continued (a move's
        second phase reads on exactly where its first ended: only lanes that walked all of it get there)."""
        tw = time.perf_counter()
        if compiled:
            if first == 0:
                kcache[rows_lane] = np.ascontiguousarray(keys_of(t, rows_lane, K.WALK)).view(np.uint64)
            v, kc, _ = KN.walk(kcache[rows_lane], int(first), int(nst), G, Lt, float(s), arm.twin, kernel_mutant)
            timers["walk"] += time.perf_counter() - tw
            return v, kc
        if first == 0:
            M = F.key_matrix(seed, "coin", part=int(part), history=int(history), seed_index=idx[rows_lane],
                             start=int(start), underlying=K.UNDERLYING[t.underlying], moment=int(t.moment),
                             draw_kind=K.WALK)
            streams.seed(rows_lane, F.seed_state32(M, 4))
        else:
            streams.check(rows_lane, first)
        out = _walk_streams(streams, rows_lane, G, Lt, float(s), int(nst))
        timers["walk"] += time.perf_counter() - tw
        return out

    def law(t: _Trade, ln: np.ndarray, R: np.ndarray, risk: np.ndarray, fee: np.ndarray, room: np.ndarray,
            floor_room: np.ndarray, need: np.ndarray | None):
        """`RaceOver._law` over the lanes `ln` holding trade t: (P&L, law code, day ended). NaN: no trade booked."""
        f = t.f
        k = ln.size
        out = np.full(k, np.nan)
        code = np.zeros(k, np.int64)
        xc = np.zeros(k, np.int64)                       # the exit: race +1 / -1, a walk's or a move's kind
        ended = np.zeros(k, bool)
        d = risk / float(f.stop_ticks)
        extra = extra_ticks * d
        e = f.e_ticks * d + fee + extra
        xt, xs, xf = f.xt_ticks * d + extra, f.xs_ticks * d + extra, f.xf_ticks * d + extra
        G = np.empty(k)
        kind = np.empty(k, np.int64)
        for Rv in np.unique(R):
            m = R == Rv
            if float(Rv) not in t.kind_by_rr:
                raise Refused(f"the trade ({t.i}, {t.j}) carries no kind at R = {Rv}")
            G[m] = t.G_by_rr[float(Rv)]
            kind[m] = t.kind_by_rr[float(Rv)]
        if need is not None:
            with np.errstate(invalid="ignore"):
                ok = np.isfinite(need) & (need > EPS_RACE)
                gcap = (need + e + xt) / d
            capped = ok & (gcap < G)
            G = np.where(capped, gcap, G)
        live = np.ones(k, bool)
        if arm.missed_q > 0:
            um = coin1(t, ln, K.MISSED)
            miss = um < arm.missed_q
            code[miss] = L_MISSED
            live &= ~miss
        Lfill = pymin(f.stop_ticks * d, room - e - pymax(xs, xf))
        bad = live & ~(Lfill > EPS_RACE)
        if bad.any():
            ff = bad & ((floor_room <= room + EPS_RACE) if LM != "fill_floor_room" else (floor_room > room + EPS_RACE))
            out[ff] = -room[ff]
            code[ff] = L_FILL
            de = bad & ~ff
            ended[de] = True
            code[de] = L_DAYEND
            live &= ~bad
        L = pymin(f.stop_ticks * d, room - e - xs)
        if t.move is not None:
            m = live
            if m.any():
                s1, n1, s2, n2 = t.move
                rs = ln[m]
                Lt = L[m] / d[m]
                Gm = G[m]
                v1, k1 = walk(t, rs, Gm, Lt, s1, n1, 0)
                gross = np.where(k1 == 1, Gm, -Lt)
                kc = np.where(k1 == 1, MV.TARGET, MV.STOP)
                go = k1 == 0
                if go.any():
                    x = v1[go].astype(float)
                    moved = x >= MV.FAVOUR
                    down2 = np.where(moved, x, x + Lt[go])
                    G2 = Gm[go] - x
                    v2, k2 = walk(t, rs[go], G2, down2, s2, n2, n1)
                    mv = moved & (LM != "breakeven_as_stop")
                    g2 = np.where(k2 == 1, Gm[go], np.where(k2 == -1, np.where(mv, 0.0, -Lt[go]), x + v2))
                    c2 = np.where(k2 == 1, MV.TARGET, np.where(k2 == -1, np.where(moved, MV.BREAKEVEN, MV.STOP),
                                                                 MV.TIME))
                    gross[go] = g2
                    kc[go] = c2
                cost = np.where(kc == MV.TARGET, xt[m], np.where((kc == MV.STOP) | (kc == MV.BREAKEVEN), xs[m],
                                                                  xf[m]))
                out[m] = -e[m] + gross * d[m] - cost
                code[m] = L_MOVE
                xc[m] = kc
                for nm, cc in (("target", MV.TARGET), ("stop", MV.STOP), ("breakeven", MV.BREAKEVEN),
                               ("time", MV.TIME)):
                    fire(f"law move {nm}", kc == cc)
            return out, code, ended, xc
        race = live & ((kind == 0) | (kind == 1))
        if race.any():
            u = coin1(t, ln[race], K.RACE)
            Lr, dr_ = L[race], d[race]
            p = (f.stop_ticks * dr_ if LM == "race_p_stop" else Lr) / (Lr + G[race] * dr_)
            w = RD.race_outcome(u, p, arm.plant_eps)
            out[race] = np.where(w, -e[race] + G[race] * dr_ - xt[race], -e[race] - Lr - xs[race])
            code[race] = L_RACE
            xc[race] = np.where(w, 1, -1)
            fire("law race win", w)
            fire("law race loss", ~w)
        wk = live & (kind == 2)
        if kind[live].max(initial=0) == 3:
            raise Refused("a historical breakeven without a move (the facts refuse it)")
        if wk.any():
            s, nst = t.walk
            v, kc = walk(t, ln[wk], G[wk], L[wk] / d[wk], s, nst, 0)
            cost = np.where(kc == 1, xt[wk], np.where(kc == -1, xs[wk], xf[wk]))
            out[wk] = -e[wk] + v.astype(float) * d[wk] - cost
            code[wk] = L_WALK
            xc[wk] = kc
            for nm, cc in (("target", 1), ("stop", -1), ("time", 0)):
                fire(f"law walk {nm}", kc == cc)
        return out, code, ended, xc

    # ================================================================================================ the days
    for day in range(H):
        t0 = time.perf_counter()
        # 1. subscriptions due (D-34's rebill), each Combine in purchase order
        rel = day - c_pday
        due = np.where(c_occ, 1 + np.maximum(0, (rel - 1 - (LM == "rebill_late")) // billing), 0)
        owe = np.where(c_occ, np.maximum(due - c_subs, 0), 0)
        if owe.any():
            order = np.argsort(np.where(c_occ, c_idx, np.iinfo(np.int64).max), axis=1, kind="stable")
            for q in range(Cc):
                sl = order[:, q]
                for _ in range(int(owe[lanes, sl].max())):
                    o = owe[lanes, sl] > 0
                    pay = o & ~(cash < sub_fee)
                    quit_ = o & (cash < sub_fee)
                    if h_on:                            # Q-238: house money withholds the rebill (U-2)
                        hw = pay & withholds_rebill(cash)
                        if hw.any():
                            pay &= ~hw
                            ln = np.flatnonzero(hw)
                            s_ = sl[ln]
                            c_aband[ln, s_] = True
                            c_res[ln, s_] = day
                            fire("house money withholds a rebill", ln.size)
                            put_c(ln, s_)
                            c_occ[ln, s_] = False
                            owe[ln, s_] = 0
                    cash = np.where(pay, cash - sub_fee, cash)
                    fees_tot = np.where(pay, fees_tot + sub_fee, fees_tot)
                    c_subs[lanes, sl] += pay
                    owe[lanes, sl] -= pay
                    fire("rebill", pay)
                    if quit_.any():
                        ln = np.flatnonzero(quit_)
                        s_ = sl[ln]
                        c_aband[ln, s_] = True
                        c_res[ln, s_] = day
                        c_aband_n[ln] += 1
                        fire("combine abandoned at a rebill", ln.size)
                        put_c(ln, s_)
                        c_occ[ln, s_] = False
                        owe[ln, s_] = 0
        # 2. the session
        h = day - 1
        trading_c = c_occ & c_alive() & (day >= c_pday + 1)
        trading_f = f_occ & ~f_closed & (f_ended == NONE) & (day >= f_aday + 1)
        for kind, tr, (risk_a, rr_a, mt_a, ab_a) in (("combine", trading_c, (c_risk, c_rr, c_mt, c_dab)),
                                                     ("funded", trading_f, (f_risk, f_rr, f_mt, f_dab))):
            ln, sl = np.nonzero(tr)
            if ln.size:
                rk, rv, mt, ab = policy.decide(state(kind, day, ln, sl), ln.size)
                mt_a[ln, sl] = mt
                ab_a[ln, sl] = ab
                keep = ~ab                                   # an abandon decision sets nothing on the draw
                risk_a[ln[keep], sl[keep]] = rk[keep]
                rr_a[ln[keep], sl[keep]] = rv[keep]
        # D-318 out of room at the session's start (a room-capped Combine)
        ln, sl = np.nonzero(trading_c)
        if ln.size and rcap["combine"]:
            o = oor(c_rr[ln, sl], c_B[ln, sl], c_F[ln, sl])
            if o.any():
                a, b = ln[o], sl[o]
                c_failed[a, b] = True
                c_oor[a, b] = True
                c_fail_day[a, b] = day - (c_pday[a, b] + 1)
                c_res[a, b] = day
                np.add.at(c_oor_n, a, 1)
                fire("combine out of room (session start)", a.size)
        # D-329 the abandon read at the session's start
        ab = trading_c & c_alive() & c_dab
        if ab.any():
            a, b = np.nonzero(ab)
            c_aband[a, b] = True
            c_abpol[a, b] = True
            c_res[a, b] = day
            np.add.at(c_abpol_n, a, 1)
            fire("combine abandoned by the policy (session start)", a.size)
        ab = trading_f & ~f_closed & f_dab
        if ab.any():
            a, b = np.nonzero(ab)
            f_closed[a, b] = True
            f_aband[a, b] = True
            f_ended[a, b] = day
            np.add.at(f_ab_n, a, 1)
            fire("funded abandoned by the policy (session start)", a.size)
        trading_c &= c_alive()
        trading_f &= ~f_closed
        # the router's view: unified accounts u = combine slots then funded slots
        live_u = np.concatenate([trading_c, trading_f], axis=1)
        stamp_u = np.concatenate([c_stamp, f_stamp], axis=1)
        newk = live_u & (stamp_u == NONE)
        stamp_u = np.where(newk, tick[:, None], stamp_u)              # first seen today: waiting since today
        sd_u = np.concatenate([c_pday + 1, f_aday + 1], axis=1)
        kf_u = np.concatenate([np.ones((n, Cc), np.int64), np.zeros((n, Cf), np.int64)], axis=1)
        if LM == "router_tie_reversed":
            kf_u = 1 - kf_u
        ix_u = np.concatenate([c_idx, f_idx], axis=1)
        tie = (sd_u * 2 + kf_u) * (1 << 20) + ix_u                     # the day's key order: start, funded first, index
        mt_u = np.concatenate([c_mt, f_mt], axis=1)
        tpd_u = np.concatenate([np.full((n, Cc), tpd_c), np.full((n, Cf), tpd_f)], axis=1)
        cap_u = np.where((mt_u == NONE) | (mt_u >= tpd_u), tpd_u, np.minimum(mt_u, tpd_u))
        B_u = np.concatenate([c_B, f_B], axis=1)
        F_u = np.concatenate([c_F, f_F], axis=1)
        risk_u = np.concatenate([c_risk, f_risk], axis=1)
        rr_u = np.concatenate([c_rr, f_rr], axis=1)
        trades = job.trades_by_day[h] if 0 <= h < job.n_blocks else []
        U = Cc + Cf
        assign = np.full((n, len(trades)), NONE, np.int64)
        timers["other"] += time.perf_counter() - t0
        t0 = time.perf_counter()
        if trades and live_u.any():
            open_until = np.full((n, U), -np.inf)
            open_side = np.zeros((n, U), np.int64)
            anyl = live_u.any(axis=1)
            nass = np.zeros((n, U), np.int64)
            capm = np.concatenate([np.broadcast_to(cap_micros(True, c_B), (n, Cc)), cap_micros(False, f_B)], axis=1)
            for q, t in enumerate(trades):
                te = t.entry
                if cross and t.side != 0 and LM != "cross_account_ignored":
                    # D-339: refused while a position on the opposite side is open on any of the lane's accounts
                    want = t.side if LM == "cross_same_side" else -t.side
                    held = (open_until >= te) if LM == "cross_open_inclusive" else (open_until > te)
                    opp = (live_u & held & (open_side == want)).any(axis=1)
                    fire("router opposite (cross-account)", opp & anyl)
                else:
                    opp = np.zeros(n, bool)
                if gap is not None:
                    g_ = 0.0 if LM == "strict_gap_ignored" else gap
                    busy = ~opp & (live_u & (open_until + g_ > te)).any(axis=1)
                    fire("router busy (strict rule)", busy & anyl)
                else:
                    busy = np.zeros(n, bool)
                blocked = opp | busy
                el = live_u & ~blocked[:, None] & (nass < cap_u) & (open_until < te)
                if able and el.any():
                    ok = np.isfinite(u_at(t, rr_u)) | np.isnan(rr_u)
                    roomu = B_u - F_u
                    nc_c, st_c, _ = size("combine", t, risk_u[:, :Cc], capm[:, :Cc], roomu[:, :Cc])
                    nc_f, st_f, _ = size("funded", t, risk_u[:, Cc:], capm[:, Cc:], roomu[:, Cc:])
                    take = np.concatenate([(nc_c >= 1) & ~st_c, (nc_f >= 1) & ~st_f], axis=1)
                    passed_over = el & ~(ok & take)
                    el &= ok & take
                    fire("router passed over (can_take)", passed_over)
                key = np.where(el, stamp_u * (1 << 42) + tie, np.iinfo(np.int64).max)
                k = np.argmin(key, axis=1)
                got = el[lanes, k]
                fire("router no account", ~got & ~blocked & anyl)
                if got.any():
                    a = np.flatnonzero(got)
                    kk = k[a]
                    assign[a, q] = kk
                    nass[a, kk] += 1
                    if hold_own:
                        rrk = rr_u[a, kk]
                        ex = np.full(a.size, t.exit_t)
                        for Rv in np.unique(rrk[~np.isnan(rrk)]):
                            v = t.exit_by_rr.get(float(Rv))
                            if v is not None and np.isfinite(v):
                                ex[rrk == Rv] = v
                    else:
                        ex = np.full(a.size, t.exit_t)
                    open_until[a, kk] = ex
                    open_side[a, kk] = t.side
                    tick[a] += 1
                    stamp_u[a, kk] = tick[a]
                    fire("router routed", a.size)
        c_stamp[:] = stamp_u[:, :Cc]
        f_stamp[:] = stamp_u[:, Cc:]
        timers["route"] += time.perf_counter() - t0
        t0 = time.perf_counter()
        # begin_session: the cap from the session's balance, RaceOver's room at the start
        ccap = np.broadcast_to(cap_micros(True, c_B), (n, Cc))
        fcap = cap_micros(False, f_B)
        c_st0, f_st0 = c_B - c_F, f_B - f_F
        c_st1, f_st1 = np.zeros((n, Cc)), np.zeros((n, Cf))
        c_st2, f_st2 = np.zeros((n, Cc), bool), np.zeros((n, Cf), bool)
        c_act, f_act = trading_c.copy(), trading_f.copy()
        c_dp, f_dp = np.zeros((n, Cc)), np.zeros((n, Cf))
        f_traded = np.zeros((n, Cf), bool)
        handed: dict = {}
        for q, t in enumerate(trades):
            col = assign[:, q]
            for kind in ("combine", "funded"):
                if kind == "combine":
                    a = np.flatnonzero((col >= 0) & (col < Cc))
                    if not a.size:
                        continue
                    s_ = col[a]
                    act = c_act[a, s_]
                    B, Fl, dp = c_B[a, s_], c_F[a, s_], c_dp[a, s_]
                    cushion = B - Fl
                    room = cushion
                    need = None
                    if (need_aware or cons_cap) and LM != "need_ignored":
                        need = np.full(a.size, np.nan)
                        if need_aware:
                            x = pymax(target, c_best[a, s_] / frac) - B
                            okn = ~(x <= EPS)
                            if frac < 1.0:
                                okn &= ~(dp + x > frac * (B + x) + EPS)
                            need = np.where(okn, x, np.nan)
                        if cons_cap:
                            nn_ = np.isnan(need)
                            allow = frac * pymax(target, c_best[a, s_] / frac) - dp
                            brk = act & nn_ & (allow <= EPS) & (LM != "allowance_ignored")
                            if brk.any():
                                fire("combine consistency allowance used (no trade)", brk)
                                c_act[a[brk], s_[brk]] = False
                                act = act & ~brk
                            need = np.where(nn_, allow, need)
                    risk, rr, capv, st0, st1, st2 = (c_risk[a, s_], c_rr[a, s_], ccap[a, s_], c_st0[a, s_],
                                                     c_st1[a, s_], c_st2[a, s_])
                else:
                    a = np.flatnonzero(col >= Cc)
                    if not a.size:
                        continue
                    s_ = col[a] - Cc
                    act = f_act[a, s_]
                    B, Fl, dp = f_B[a, s_], f_F[a, s_], f_dp[a, s_]
                    cushion = B - Fl
                    room = cushion
                    need = None
                    risk, rr, capv, st0, st1, st2 = (f_risk[a, s_], f_rr[a, s_], fcap[a, s_], f_st0[a, s_],
                                                     f_st1[a, s_], f_st2[a, s_])
                # the vendored draw: an outcome at the state's R, the size, the stand-aside, the room cap, the fee
                u = u_at(t, rr)
                go = act & np.isfinite(u)
                fire(f"{kind} no outcome at R", act & ~np.isfinite(u))
                nc, stood, atc = size(kind, t, risk, capv, room)
                fire(f"{kind} stood aside", go & stood)
                go &= ~stood
                fire(f"{kind} unsized", go & (nc < 1))
                go &= nc >= 1
                if go.any():                      # TB's _hand_out: one rung of an alert a lane (the lead's C3-2)
                    akey = (int(t.f.decision), int(K.UNDERLYING[t.underlying]))
                    prev = handed.setdefault(akey, np.zeros(n, bool))
                    hl = a[go]
                    if prev[hl].any():
                        raise Refused("REFUSED (the lead's ruling on C3-2): a lane is handed a second rung of the alert "
                                      f"({t.i}, {akey[0]}, {akey[1]}) (trade ({t.i}, {t.j}))")
                    prev[hl] = True
                fire(f"{kind} sized at the tier's cap", go & atc)
                if kind == "funded":
                    fire("funded sized above the first tier", go & (capv > first_cap))
                if rcap[kind]:
                    fire(f"{kind} room capped", go & (nc < np.minimum(np.floor(risk / t.rpc).astype(np.int64), capv)))
                fire(f"{kind} after the day ended (RaceOver)", go & st2)
                go &= ~st2
                if not go.any():
                    continue
                g = np.flatnonzero(go)
                ag, sg = a[g], s_[g]
                ncg = nc[g]
                realised = ncg * t.rpc
                if fee_sched is not None and t.log_fee is not None and LM != "fee_log":
                    minis = ncg // MICROS_PER_MINI
                    fee = minis * float(fee_sched[1]) + (ncg - minis * MICROS_PER_MINI) * float(fee_sched[0])
                    fire("fee at size with a mini", minis > 0)
                elif LM == "fee_log" and t.log_fee is not None:
                    fee = float(t.log_fee) * ncg
                else:
                    if t.f.fee_per_contract is None:
                        raise Refused("(C2-2) no fee at size and no fee a contract")
                    fee = float(t.f.fee_per_contract) * ncg
                tl = time.perf_counter()
                new, code, ended, xc = law(t, ag, rr[g], realised, np.asarray(fee, float), room[g], st0[g] + st1[g],
                                       None if need is None else need[g])
                timers["law"] += time.perf_counter() - tl
                for c_, nm in ((L_FILL, "fill failure"), (L_DAYEND, "day ended at the take"), (L_MISSED, "missed")):
                    fire(f"law {nm}", code == c_)
                if log:
                    rows.append((ag.copy(), np.full(g.size, t.i), np.full(g.size, t.j),
                                 np.full(g.size, 0 if kind == "combine" else 1),
                                 (c_idx[ag, sg] if kind == "combine" else f_idx[ag, sg]), room[g].copy(), new.copy(),
                                 code.copy(), xc.copy(), rr[g].copy(), np.broadcast_to(np.asarray(fee, float),
                                                                                       (g.size,)).copy()))
                n_rows += g.size
                if kind == "combine":
                    c_st2[ag[ended], sg[ended]] = True
                else:
                    f_st2[ag[ended], sg[ended]] = True
                bk = ~np.isnan(new)
                if not bk.any():
                    continue
                ab_, sb_ = ag[bk], sg[bk]
                nw = new[bk]
                rm = room[g][bk]
                cu = cushion[g][bk]
                if kind == "combine":
                    c_st1[ab_, sb_] += pymax(nw, -rm)
                else:
                    f_st1[ab_, sb_] += pymax(nw, -rm)
                pnl = nw if LM == "clip_off" else pymax(nw, -cu)    # liquidated at the floor
                fire(f"{kind} liquidated at the floor", nw < -cu)
                if kind == "combine":
                    c_B[ab_, sb_] += pnl
                    c_dp[ab_, sb_] += pnl
                    c_trades[ab_, sb_] += 1
                    trades_by_day[ab_, day] += 1
                    br_ = c_B[ab_, sb_] <= c_F[ab_, sb_] + EPS
                    if br_.any():
                        c_failed[ab_[br_], sb_[br_]] = True
                        c_fail_day[ab_[br_], sb_[br_]] = day - (c_pday[ab_[br_], sb_[br_]] + 1)
                        c_res[ab_[br_], sb_[br_]] = day
                        c_act[ab_[br_], sb_[br_]] = False
                        fire("combine breach", br_)
                    still = ~br_
                    if need_aware:
                        best = pymax(c_best[ab_, sb_], c_dp[ab_, sb_])
                        atp = c_B[ab_, sb_] >= pymax(target, best / frac) - EPS
                        hit = still & atp
                        fire("combine at a pass (need-aware stop)", hit)
                        c_act[ab_[hit], sb_[hit]] = False
                    if cons_cap and LM != "allowance_ignored":
                        allow = frac * pymax(target, c_best[ab_, sb_] / frac) - c_dp[ab_, sb_]
                        hit = still & (allow <= EPS) & c_act[ab_, sb_]
                        fire("combine consistency allowance used (stop)", hit)
                        c_act[ab_[hit], sb_[hit]] = False
                else:
                    f_B[ab_, sb_] += pnl
                    f_dp[ab_, sb_] += pnl
                    f_trades[ab_, sb_] += 1
                    f_traded[ab_, sb_] = True
                    trades_by_day[ab_, day] += 1
                    br_ = f_B[ab_, sb_] <= f_F[ab_, sb_] + EPS
                    if br_.any():
                        f_closed[ab_[br_], sb_[br_]] = True
                        f_ended[ab_[br_], sb_[br_]] = day
                        f_act[ab_[br_], sb_[br_]] = False
                        fire("funded breach", br_)
        timers["trade"] += time.perf_counter() - t0
        t0 = time.perf_counter()
        # the 16:00 CT lock -- the Combine
        ln, sl = np.nonzero(trading_c)
        if ln.size:
            c_days[ln, sl] += 1
            ok = ~c_failed[ln, sl]
            a, b = ln[ok], sl[ok]
            c_best[a, b] = pymax(c_best[a, b], c_dp[a, b])
            nf = c_F[a, b] if LM == "floor_not_trailing" else pymax(c_F[a, b], c_B[a, b] - mll)
            if c_lock is not None and LM != "combine_lock_ignored":
                fire("combine floor at its lock", nf > float(c_lock))
                nf = pymin(float(c_lock), nf)
            c_F[a, b] = nf
            teff = np.full(a.size, target) if LM == "consistency_target_flat" else pymax(target, c_best[a, b] / frac)
            ps = (c_B[a, b] > teff) if LM == "pass_strict" else (c_B[a, b] >= teff - EPS)
            if ps.any():
                c_passed[a[ps], b[ps]] = True
                c_pass_day[a[ps], b[ps]] = day - (c_pday[a[ps], b[ps]] + 1)
                c_res[a[ps], b[ps]] = day
                fire("combine pass", ps)
                fire("combine pass at a raised target (consistency)", ps & (teff > target + EPS))
            al = c_alive()[ln, sl] & (c_days[ln, sl] >= cmax_days)
            if al.any():
                c_unres[ln[al], sl[al]] = True
                c_res[ln[al], sl[al]] = day
                fire("combine unresolved (max days)", al)
        # the 16:00 CT lock and the payout window -- the funded account
        ln, sl = np.nonzero(trading_f)
        req_today = np.zeros((n, Cf))
        req_mask = np.zeros((n, Cf), bool)
        if ln.size:
            f_days[ln, sl] += 1
            pre = f_np[ln, sl] == 0
            f_peak[ln[pre], sl[pre]] = pymax(f_peak[ln[pre], sl[pre]], f_B[ln[pre], sl[pre]])
            ok = ~f_closed[ln, sl]
            a, b = ln[ok], sl[ok]
            hz = f_days[a, b] >= fhor + (LM == "funded_horizon_late")
            f_ended[a[hz], b[hz]] = day
            fire("funded horizon end", hz)
            trail = pymax(f_F[a, b], f_B[a, b] - mll)
            fire("funded floor at its lock", trail > x_lock)
            f_F[a, b] = trail if LM == "funded_lock_ignored" else pymin(x_lock, trail)
            excl = f_req_next[a, b].copy() & (LM != "request_day_counted")
            f_req_next[a, b] = False
            fire("funded request day excluded", excl)
            ne = ~excl
            dp = f_dp[a, b]
            f_wd[a[ne], b[ne]] += f_traded[a[ne], b[ne]]
            f_wp[a[ne], b[ne]] += dp[ne]
            f_wb[a[ne], b[ne]] = pymax(f_wb[a[ne], b[ne]], dp[ne])
            f_since[a, b] += dp
            wd = ne & ((dp > 0.0) if LM == "winning_day_any_gain" else (dp >= win_min - EPS))
            f_win[a[wd], b[wd]] += 1
            fire("funded winning day", wd)
            if standard:
                elig = f_win[a, b] >= int(R_.std_winning_days)
                if R_.require_profit_since_payout:
                    ok_since = (~f_paid_once[a, b]) | (f_since[a, b] > EPS)
                    fire("funded standard eligibility held by no profit since the payout", elig & ~ok_since)
                    elig &= ok_since
            else:
                base_c = (f_wd[a, b] >= int(R_.cons_min_days)) & (f_wp[a, b] > 0)
                share_ok = f_wb[a, b] <= float(R_.cons_max_day_frac) * f_wp[a, b] + EPS
                fire("funded consistency share blocks the payout", base_c & ~share_ok)
                elig = base_c if LM == "consistency_share_ignored" else (base_c & share_ok)
            Bv = f_B[a, b]
            allowed = (float(R_.payout_max_frac_of_balance) * Bv if LM == "payout_cap_ignored"
                       else pymin(float(R_.payout_max_frac_of_balance) * Bv, cap_pay))
            fire("funded payout at its cap", elig & (float(R_.payout_max_frac_of_balance) * Bv > cap_pay))
            request = float(fpol.payout_frac) * allowed
            if fpol.keep_balance > 0 and LM != "keep_balance_ignored":
                kept = pymax(Bv - float(fpol.keep_balance), 0.0)
                fire("funded request held to the keep balance", elig & (kept < request))
                request = pymin(request, kept)
            pay = elig & (request >= float(R_.payout_min) - EPS)
            fire("funded eligible, request under the minimum", elig & ~pay)
            if pay.any():
                pa, pb, rq = a[pay], b[pay], request[pay]
                net = float(R_.profit_split) * rq - float(R_.payout_fee)
                first = f_np[pa, pb] == 0
                f_bfirst[pa[first], pb[first]] = f_B[pa[first], pb[first]]
                f_B[pa, pb] -= rq
                f_gross[pa, pb] += rq
                f_cash[pa, pb] += net
                f_np[pa, pb] += 1
                f_since[pa, pb] = 0.0
                f_paid_once[pa, pb] = True
                fz = f_first[pa, pb] < 0
                f_first[pa[fz], pb[fz]] = day - (f_aday[pa[fz], pb[fz]] + 1)
                if LM != "payout_floor_soft":
                    f_F[pa, pb] = x_lock
                f_win[pa, pb] = 0
                f_wd[pa, pb] = 0
                f_wp[pa, pb] = 0.0
                f_wb[pa, pb] = 0.0
                f_req_next[pa, pb] = excl_next
                pay_events.append((pa.copy(), f_idx[pa, pb].copy(), day - (f_aday[pa, pb] + 1), net.copy()))
                req_today[pa, pb] = net
                req_mask[pa, pb] = True
                fire("funded payout", pa.size)
        # D-334 / D-335: the next session's decision read at this close
        if day + 1 < H and LM != "close_policy_skipped":
            ln, sl = np.nonzero(trading_c & c_alive())
            if ln.size:
                rk, rv, mt, ab = policy.decide(state("combine", day + 1, ln, sl), ln.size)
                if ab.any():
                    a, b = ln[ab], sl[ab]
                    c_aband[a, b] = True
                    c_abpol[a, b] = True
                    c_res[a, b] = day
                    np.add.at(c_abpol_n, a, 1)
                    fire("combine abandoned by the policy (close)", a.size)
                keep = ~ab
                c_risk[ln[keep], sl[keep]] = rk[keep]
                c_rr[ln[keep], sl[keep]] = rv[keep]
            ln, sl = np.nonzero(trading_f & ~f_closed & (f_ended == NONE))
            if ln.size:
                rk, rv, mt, ab = policy.decide(state("funded", day + 1, ln, sl), ln.size)
                if ab.any():
                    a, b = ln[ab], sl[ab]
                    f_closed[a, b] = True
                    f_aband[a, b] = True
                    f_ended[a, b] = day
                    np.add.at(f_ab_n, a, 1)
                    fire("funded abandoned by the policy (close)", a.size)
            if rcap["combine"] and LM != "oor_close_skipped":
                ln, sl = np.nonzero(trading_c & c_alive())
                if ln.size:
                    o = oor(c_rr[ln, sl], c_B[ln, sl], c_F[ln, sl])
                    if o.any():
                        a, b = ln[o], sl[o]
                        c_failed[a, b] = True
                        c_oor[a, b] = True
                        c_fail_day[a, b] = day - (c_pday[a, b] + 1)
                        c_res[a, b] = day
                        np.add.at(c_oor_n, a, 1)
                        fire("combine out of room (close)", a.size)
        # the requests of today, by arrival, in the funded list's order (activation index)
        if req_mask.any():
            order = np.argsort(np.where(f_occ, f_idx, np.iinfo(np.int64).max), axis=1, kind="stable")
            pend.setdefault(day + lag - (LM == "lag_short"), []).append((np.take_along_axis(req_today, order, 1),
                                                   np.take_along_axis(req_mask, order, 1),
                                                   np.take_along_axis(f_idx, order, 1)))
        # 3. payouts arriving today, in the order they were requested
        if LM == "house_trigger_before_arrivals":
            house_trigger(day)
        for amt, msk, fi in pend.pop(day, []):
            for r in range(amt.shape[1]):
                m = msk[:, r]
                if not m.any():
                    continue
                cash = np.where(m, cash + amt[:, r], cash)
                pays_tot = np.where(m, pays_tot + amt[:, r], pays_tot)
                fz = m & (first_arr == NONE)
                first_arr[fz] = day
                ln = np.flatnonzero(m)
                frec.ensure(int(fi[ln, r].max()) + 1)
                cr = frec.cols["credited"]
                newc = ~(cr[ln, fi[ln, r]] == 1)
                ever_paid[ln[newc]] += 1
                cr[ln, fi[ln, r]] = 1
                arrivals.append((ln.copy(), day))
                fire("payout arrived", ln.size)
        if LM != "house_trigger_before_arrivals":
            house_trigger(day)                          # Q-238: `LeverState.after_arrivals`
        # 4. Combines resolved today: a pass to the hold queue (purchase order), anything else finished
        res = c_occ & (c_res != NONE)
        if res.any():
            order = np.argsort(np.where(c_occ, c_idx, np.iinfo(np.int64).max), axis=1, kind="stable")
            for q in range(Cc):
                s_ = order[:, q]
                m = res[lanes, s_]
                if not m.any():
                    continue
                a = np.flatnonzero(m)
                put_c(a, s_[a])
                ps = c_passed[a, s_[a]]
                pa = a[ps]
                if pa.size:
                    if (q_len[pa] >= QN).any():          # Q-238: the queue grows (F-13 lifts the joint cap, and A8
                        grow = np.full((n, QN), NONE, np.int64)      # `on` buys while a pass waits)
                        q_cidx = np.concatenate([q_cidx, grow], axis=1)
                        q_cpday = np.concatenate([q_cpday, grow.copy()], axis=1)
                        QN *= 2
                    q_cidx[pa, q_len[pa]] = c_idx[pa, s_[pa]]
                    q_cpday[pa, q_len[pa]] = c_pday[pa, s_[pa]]
                    q_len[pa] += 1
                c_occ[a, s_[a]] = False
        # 5. funded accounts that ended before today free their seat; the queue fills a free seat
        # Q-238 (A12, `LeverState.reactivate`): first in the seat step, every funded account lost today by a breach is
        # offered a reactivation, and every waiting one is offered again, in the order they were lost
        if react:
            el = f_occ & (f_ended == day) & f_closed & ~f_aband
            if LM != "reactivation_paid_eligible":
                el &= f_np == 0
            todo = sorted(set(np.flatnonzero(el.any(axis=1)).tolist()) | {q for q in range(n) if r_wait[q]})
            for q in todo:
                for s in sorted(np.flatnonzero(el[q]).tolist(), key=lambda x: int(f_idx[q, x])):
                    fi = int(f_idx[q, s])
                    root = r_root.get((q, fi), fi)
                    fire("reactivation: an eligible loss", 1)
                    if r_used.get((q, root), 0) >= r_limit and LM != "reactivation_limit_ignored":
                        r_refused["limit"].add((q, fi))
                        continue
                    r_wait[q].append((fi, int(s), int(day), root, int(f_cidx[q, s]), int(f_cpday[q, s])))
                keep = []
                for w_ in r_wait[q]:
                    fi, s, closed_on, root, ci, cp = w_
                    if elapsed(closed_on, day) > r_window:
                        fire("reactivation lapsed", 1)
                        continue
                    present = bool(f_occ[q, s]) and int(f_idx[q, s]) == fi and LM != "reactivation_seat_not_kept"
                    if not present and int(f_occ[q].sum()) >= Cf:
                        r_refused["seat"].add((q, fi))
                        keep.append(w_)
                        continue
                    if cash[q] < float(lv.reactivation_fee):
                        r_refused["cash"].add((q, fi))
                        keep.append(w_)
                        continue
                    cash[q] -= r_fee
                    fees_tot[q] += r_fee
                    qa = np.asarray([q])
                    if present:                          # it leaves the funded list now; its seat is the new one's
                        put_f(qa, np.asarray([s]))
                        f_occ[q, s] = False
                        slot = s
                    else:
                        slot = int(np.argmin(f_occ[q]))
                    j = int(nfund[q])
                    new_funded(qa, np.asarray([slot]), np.asarray([ci]), np.asarray([cp]))
                    r_used[(q, root)] = r_used.get((q, root), 0) + 1
                    r_root[(q, j)] = root
                    fire("reactivation", 1)
                    fire(f"reactivation {'first' if r_used[(q, root)] == 1 else 'second or later'}", 1)
                r_wait[q] = keep
        # D-339: under `seat_frees = "same_evening"` a funded account frees its seat at the close it ended on, else
        # the day after
        endd = f_occ & (f_ended != NONE) & ((f_ended <= day) if same_evening else (f_ended < day))
        if endd.any():
            a, b = np.nonzero(endd)
            put_f(a, b)
            f_occ[a, b] = False
        stopped = np.zeros(n, bool)                       # the queue's loop broke for the lane this evening
        for _ in range(Cf):
            nocc = f_occ.sum(axis=1)
            want = (q_len > 0) & (nocc < Cf) & ~stopped
            if not want.any():
                break
            short = want & (cash < act_fee)
            fire("activation unaffordable (pass waits)", short)
            go = want & ~short
            if h_on:                                      # Q-238: house money withholds the activation
                hw = go & withholds_activation(cash)
                fire("house money withholds an activation", hw)
                go &= ~hw
                stopped |= hw
            stopped |= short
            if not go.any():
                break
            a = np.flatnonzero(go)
            if LM != "activation_free":
                cash[a] -= act_fee
                fees_tot[a] += act_fee
            s_ = np.argmin(f_occ[a], axis=1)                  # a free seat
            new_funded(a, s_, q_cidx[a, 0], q_cpday[a, 0])
            q_cidx[a, :-1] = q_cidx[a, 1:]
            q_cpday[a, :-1] = q_cpday[a, 1:]
            q_len[a] -= 1
            fire("activation", a.size)
        peak_q = np.maximum(peak_q, q_len)
        fire("pass waiting in the hold queue", q_len > 0)
        # 6. new Combines
        spend = cash.copy()
        stop_now = stop_q and LM != "queue_ignored"

        def spent_() -> np.ndarray:
            """D-501: the purchases in the last `bud_w` days (today's so far included) have reached K."""
            if not budget_on:
                return np.zeros(n, bool)
            return bought[:, max(0, day - bud_w + 1):day + 1].sum(axis=1) >= bud_k

        def others_() -> np.ndarray:
            nrun = c_occ.sum(axis=1)
            nf_ = f_occ.sum(axis=1)
            q_tot = np.zeros(n, np.int64) if LM == "total_cap_no_queue" else q_len
            cond = ~(stop_now & (q_len > 0)) & (nrun < Cc) & (spend >= sub_fee)
            if tot is not None:
                cond &= nrun + nf_ + q_tot < tot
            return cond

        for _ in range(Cc):
            cond = others_() & ~spent_() & ~withholds_purchase(cash)
            if not cond.any():
                break
            a = np.flatnonzero(cond)
            cash[a] -= sub_fee
            spend[a] -= sub_fee
            fees_tot[a] += sub_fee
            s_ = np.argmin(c_occ[a], axis=1)
            c_occ[a, s_] = True
            c_idx[a, s_] = attempts[a]
            c_pday[a, s_] = day
            c_astart[a, s_] = day + 1
            for arr in (c_B, c_best):
                arr[a, s_] = 0.0
            c_F[a, s_] = -mll
            for arr, v in ((c_days, 0), (c_trades, 0), (c_subs, 1)):
                arr[a, s_] = v
            for arr in (c_passed, c_failed, c_unres, c_aband, c_abpol, c_oor, c_dab):
                arr[a, s_] = False
            for arr in (c_pass_day, c_fail_day, c_res, c_mt, c_stamp):
                arr[a, s_] = NONE
            c_risk[a, s_] = float(proto.combine_risk)
            c_rr[a, s_] = np.nan
            attempts[a] += 1
            if budget_on:
                bought[a, day] += 1
            fire("purchase", a.size)
            fire("purchase while a pass waits", q_len[a] > 0)          # A8 `on` acting (a count only)
        if budget_on:
            fire("purchase refused: the budget alone", spent_() & others_() & ~withholds_purchase(cash))
        if h_on:                                          # Q-238: `LeverState.purchase_step`'s day withheld
            nrun_, nf_ = c_occ.sum(axis=1), f_occ.sum(axis=1)
            allow = ~(stop_q & (q_len > 0)) & (nrun_ < Cc) & ~spent_()
            if tot is not None:
                allow &= nrun_ + nf_ + q_len < tot
            fire("house money withholds a purchase day", allow & withholds_purchase(cash))
        fire("purchase refused: the bankroll", (spend < sub_fee) & (c_occ.sum(axis=1) < Cc)
             & ~(stop_q & (q_len > 0)))
        # 7. ruin
        nothing = ~c_occ.any(axis=1) & ~f_occ.any(axis=1)
        stuck = np.where((q_len > 0) & (LM != "ruin_no_queue"), (cash < act_fee) & (stop_q | (cash < sub_fee)),
                         cash < sub_fee)
        rn = ~ruined & nothing & stuck
        if rn.any():
            ruined |= rn
            ruin_day[rn] = day
            fire("ruin", rn)
        cash_series[:, day] = cash
        active_series[:, day] = f_occ.sum(axis=1)
        timers["close"] += time.perf_counter() - t0

    if react:                                         # LeverState's refusal sets, each an account counted once
        for k_, v_ in r_refused.items():
            fire(f"reactivation refused: {k_} (accounts)", len(v_))
    # the end: accounts still live, passes still waiting
    ln, sl = np.nonzero(c_occ)
    put_c(ln, sl)
    ln, sl = np.nonzero(f_occ)
    put_f(ln, sl)
    nocc = f_occ.sum(axis=1)
    hold_end = np.where(q_len > 0, np.where(nocc < Cf, 0, q_len), 0)
    forfeited = forfeited + np.where((q_len > 0) & (nocc < Cf), q_len, 0)
    seconds = time.perf_counter() - t_all
    # ---- per-lane summaries
    pays: dict = {}
    for pa, fi, rd, net in pay_events:
        for l_, f_, r_, v_ in zip(pa.tolist(), fi.tolist(), np.atleast_1d(rd).tolist(), net.tolist()):
            pays.setdefault((l_, f_), []).append((int(r_), float(v_)))
    if log:
        cat = [np.concatenate([r[k] for r in rows]) if rows else np.zeros(0) for k in range(11)]
    arr_days: dict = {}
    for ln_, d_ in arrivals:
        for l_ in ln_.tolist():
            arr_days.setdefault(l_, []).append(int(d_))
    bank0 = float(pk["initial_bankroll"])
    lanes_out = []
    for l_ in range(n):
        combs = []
        for c in range(int(attempts[l_])):
            d_ = {}
            for k in _C_FIELDS:
                v = crec.cols[k][l_, c]
                d_[k] = (None if (k == "resolved_on" and v == NONE) else int(v)) if k in _C_INT else (
                    bool(v) if k in _C_BOOL else float(v))
            combs.append(d_)
        funds = []
        for c in range(int(nfund[l_])):
            d_ = {}
            for k in _F_FIELDS:
                if k == "credited":
                    continue
                v = frec.cols[k][l_, c]
                d_[k] = (None if (k == "ended_on" and v == NONE) else int(v)) if k in _F_INT else (
                    bool(v) if k in _F_BOOL else float(v))
            pp = pays.get((l_, c), [])
            d_["payout_days"] = tuple(p[0] for p in pp)
            d_["payout_cash"] = tuple(p[1] for p in pp)
            funds.append(d_)
        path = {"final_cash": float(cash[l_]), "total_fees": float(fees_tot[l_]), "total_payouts": float(pays_tot[l_]),
                "attempts_started": int(attempts[l_]), "accounts_funded": int(nfund[l_]),
                "accounts_ever_paid": int(ever_paid[l_]),
                "days_to_first_payout": None if first_arr[l_] == NONE else int(first_arr[l_]),
                "peak_queue_length": int(peak_q[l_]), "passes_on_hold_at_end": int(hold_end[l_]),
                "passes_forfeited": int(forfeited[l_]), "combines_abandoned": int(c_aband_n[l_]),
                "combines_out_of_room": int(c_oor_n[l_]), "combines_abandoned_by_policy": int(c_abpol_n[l_]),
                "funded_abandoned": int(f_ab_n[l_]), "ruined": bool(ruined[l_]),
                "ruin_day": None if ruin_day[l_] == NONE else int(ruin_day[l_])}
        # CampaignPath's derived totals, as the vendored loop folds them day by day: the peak from the bankroll, the
        # largest fall from it, its share of the last peak; the gaps between successive payout arrivals
        peak, mdd = bank0, 0.0
        for c_ in cash_series[l_].tolist():
            peak = max(peak, c_)
            mdd = max(mdd, peak - c_)
        ad = arr_days.get(l_, [])
        path.update(initial_bankroll=bank0, max_drawdown=float(mdd), max_drawdown_frac=float(mdd / peak) if peak else 0.0,
                    payout_gaps=tuple(int(b - a) for a, b in zip(ad, ad[1:])))
        lane = {"cash": cash_series[l_].copy(), "active_funded": active_series[l_].copy(),
                "trades_by_day": trades_by_day[l_].copy(), "path": path, "combines": combs, "funded": funds}
        if log:
            m = cat[0] == l_
            lane["trades"] = sorted(zip(cat[1][m].astype(int).tolist(), cat[2][m].astype(int).tolist(),
                                        cat[3][m].astype(int).tolist(), cat[4][m].astype(int).tolist(),
                                        cat[5][m].tolist(), cat[6][m].tolist(),
                                        [LAWS[int(c)] for c in cat[7][m]], cat[8][m].astype(int).tolist(),
                                        cat[9][m].tolist(), cat[10][m].tolist()))
        lanes_out.append(lane)
    return FastResult(lanes=lanes_out, branches=br, seconds=seconds, lane_sessions=n * int(horizon),
                      lane_trades=int(n_rows), timers=timers)


__all__ = ["TASK", "LAWS", "Refused", "FastResult", "PATH_FIELDS", "LOGIC_MUTANTS", "ROOM_CAP_ROLES", "simulate"]

"""Q-306 A1 (E-422 (5), rulings (a)-(f)): the state-by-state account-management solve -- an adapter that IMPORTS Stage
2's vendored solver unchanged (`vendor/stage2/propedge/campaign/state_policy.py`: `Rungs`, `Menu`, `CombineDP`,
`FundedDP`, `export_policy`; `vendor/stage2/scripts/state_policy_dp.py`: `solve_rent`, `cycle_rate`) and adds, by
subclass, what the lead's design note (STATE_SOLVE_DESIGN_2026-12-15, sections 2.1-2.5) asks for:

    from extended import state_solve as SS                   # puts the vendored tree on sys.path: its own process
    prob = SS.problem(cfg, rules, spec)                       # one table's settings (A14, the dial's rungs)
    lam, objs, rounds = SS.solve_rent(prob)                   # Stage 2's D-329 / D-331 fixed point, reused
    pol, info, payload = SS.export(prob, objs, "state_solve_...")

**Neutral mode** (`NEUTRAL`): every override off -- the subclasses ARE the vendored classes (each overridden method
calls the vendored one), so a table solved through them is Stage 2's to the bit (the small-state twin,
`tests/test_state_solve.py`; the full v12-noclose identity, marked heavy).

**Active mode** (`Overrides(active=True)`), each item of the brief's A1:

1. **Lottery rounding.** Each net outcome x (the balance after a win or a loss, costs included) lands on the $50 grid
   at its two neighbours lo <= x <= hi with P(lo) = (hi - x) / step, so E[landing] = x exactly. **A lower point at or
   below the floor** (`floor_point`): `alive`, the brief's rule, clips it to the alive side with its mass moved up --
   a favourable departure of P(lo) x step a trade, which the room-sized ask meets on nearly every loss near the floor
   and which lifts the zero-edge P(pass) above Stage 2's ceiling (`tests/state_solve_synthetic.py` `oracle`); `stuck`,
   the family's rule (E-427), keeps the mass at the floor point, read as the failed state (an
   account left with less room than a micro's stop is worth what a failed one is), so the mean stays exact. The four
   landings of a rung (win lo / hi, loss lo / hi) are held compactly (`ActiveCombineDP`, `ActiveFundedDP`): a trade
   action's arrays only over the states it is offered in, int32 indices and (optionally) float32 weights; the loss
   landings once per risk (they do not depend on R) and gathered once a day per risk and rung. Only the day step
   (`_action_value`) and the forward step (`_push`) are replaced; the vendored `_day_values_ruled`, `solve`, `forward`,
   `solve_rent` and `export_policy` run as written. (Carrying them as three alias columns of the vendored two-branch
   machinery, the first build, needed about 6.6 GB at the full state space -- the vendored plan's indices are intp.)
2. **Driftless bracket odds on gross whole ticks.** p = l / (l + g), l the rung's stop and g its target in whole ticks
   (floor(R x stop), or the need / consistency / collect exit's whole ticks); the gross expectation is zero and the net
   is minus the costs (the draft's section 5; `BracketOutcomes`).
3. **Per-rung costs.** Whole micros from the vendored sizing at the rung's stop and the tier's cap (`Rungs.realised`'s
   arithmetic, `sizing.size_trade` at headroom 1), each paying its tier's target-side cost on a win and stop-side cost
   on a loss (`Cost`).
4. **The room cap in both tables (ruling (a)).** No offered action's stop plus its stop-side cost reaches the room:
   realised risk + x_stop + e < room, the room the cushion to the floor (under A14 `elected`, the nearer of it and the
   daily loss limit, one trade a day). An ask beyond it is not offered (`allowed`); `check_room_cap` refuses a table
   that offers one (a planted one included). The Combine's room-sized ask (the most whole micros strictly inside the
   room, up to the allowance) is its own action.
5. **The consistency cap with the margin (ruling (b)).** A Combine day's win closes at the allowance
   (consistency_max_day_frac - m) x target net of costs (whole ticks, rounded down); the pass day's profit is held to
   the same share of the balance it passes at.
6. **The payout set (ruling (d)).** At an eligible close: none, half or max -- max the base's request
   min(payout_max_frac_of_balance x B, cap) (`payout_policy.base_request`), half its half; at least `payout_min`; the
   balance left on the grid by the lottery. Fixed controls: `elig_max`, `lock_max` (no first request before the floor
   has locked: `PPLock`), `elig_half`, `lock_half`.
7. **`collect`** (D-379) in the funded menu: a take-profit at the winning-day minimum net of costs (whole ticks,
   rounded up), offered where that target lies within the R grid's widest multiple of the stop; its availability the
   grid's smallest R's (the vendored `_set_availability`'s rule).
8. **Combine abandon** (D-329): the vendored ABANDON action, worth 0 net of rent.

Plus the five-choice readout (`readout`), the model's comparison rows (`comparisons`: the four S2 archetypes, elig,
lock, "close it"), purchases per 21 sessions (`purchases_per`), the room and allowance checks, and the zero-edge
oracles on this model (`oracles`). Nothing here draws randomness and nothing reads a bar or an outcome.
"""
from __future__ import annotations

import contextlib
import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from extended import ROOT, VENDOR_STAGE2, use_vendored_stage2

use_vendored_stage2()

import numpy as np  # noqa: E402
import yaml  # noqa: E402

import state_policy_dp as dp  # noqa: E402  (the vendored driver, scripts/state_policy_dp.py)
from propedge.campaign import state_policy as sp  # noqa: E402

TASK = "Q-306"
CONFIG_REL = "config/state_solve_v1.yaml"
EPS = sp.EPS
PAYOUT_MODES = ("optimal", "elig_max", "lock_max", "elig_half", "lock_half")
PAYOUT_CODES = {0: "none", 1: "half", 2: "max"}


class StateSolveRefused(RuntimeError):
    """A setting, an input or a table the solve refuses."""


class RoomCapViolation(StateSolveRefused):
    """Ruling (a): an offered action whose stop plus its stop-side cost reaches the room."""


def config(path: Path | str | None = None) -> dict:
    return yaml.safe_load(Path(path or ROOT / CONFIG_REL).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ settings


@dataclass(frozen=True)
class Overrides:
    """The adapter's switches. `active` False is the vendored solver to the bit (every other field ignored)."""
    active: bool = True
    lottery: bool = True                 # 1: mean-preserving two-point rounding (False: nearest grid point)
    payout_set: bool = True              # 6: {none, half, max} (False: the vendored payout grid)
    margin: float = 0.0                  # 5: the consistency margin m (the config's `combine_rules.consistency_margin`)
    dll: float | None = None             # 4: A14 `elected`'s daily loss limit -- the room is min(cushion, dll)
    float32: bool = False                # the note's memory redesign (i): the transition weights as float32
    floor_point: str = "stuck"           # 1: a lottery point at or below the floor -- 'stuck' (the failed state, the
                                         # mass kept: mean exact) or 'alive' (the brief's clip, the mass moved up)
    room_sized_sentinel: float = 100000.0

    def __post_init__(self) -> None:
        if self.floor_point not in ("stuck", "alive"):
            raise StateSolveRefused("floor_point is 'stuck' or 'alive'")


NEUTRAL = Overrides(active=False)


@dataclass(frozen=True)
class Cost:
    """Dollars a micro pays: on a target exit (`target_side`: the round turn and the entry's slippage) and on a stop
    exit (`stop_side`: the same plus the stop's slippage). e + x_t and e + x_s of the draft's section 5."""
    target_side: float
    stop_side: float

    def __post_init__(self) -> None:
        if not (self.target_side >= 0 and self.stop_side >= 0):
            raise StateSolveRefused("costs are non-negative")


@dataclass(frozen=True)
class RungSpec:
    """The real rungs: stops in whole ticks, shares, the allowances, the R grid the availability is given at, the
    availability per rung ((R, share) pairs; () = every R every day), and the cost a micro pays per rung at the
    Combine's tier and at each funded tier (aligned with `funded_caps`)."""
    stop_ticks: tuple[int, ...]
    shares: tuple[float, ...]
    tick_value: float
    combine_cap: int
    funded_caps: tuple[tuple[float, int], ...]
    rrs: tuple[float, ...]
    combine_costs: tuple[Cost, ...]
    funded_costs: tuple[tuple[Cost, ...], ...]
    availability: tuple[tuple[tuple[float, float], ...], ...] = ()
    #: Q-306b (E-433): each rung's regime scale (Q-304's s: its dollars a tick are the tick value x s, its stop stays
    #: in real ticks); () = one at every rung, the unscaled tables (the identity's)
    tick_scales: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        K = len(self.stop_ticks)
        if self.tick_scales and (len(self.tick_scales) != K
                                 or any(not (math.isfinite(float(s)) and float(s) > 0) for s in self.tick_scales)):
            raise StateSolveRefused("one positive, finite tick scale per rung")
        if not K or len(self.shares) != K or len(self.combine_costs) != K:
            raise StateSolveRefused("one share and one Combine cost per rung")
        if len(self.funded_costs) != len(self.funded_caps) or any(len(c) != K for c in self.funded_costs):
            raise StateSolveRefused("one funded cost per rung at each funded tier")
        if any(int(s) != s or s <= 0 for s in self.stop_ticks):
            raise StateSolveRefused("a rung's stop is a positive whole number of ticks")
        if self.availability and len(self.availability) != K:
            raise StateSolveRefused("availability needs one table per rung")

    @property
    def K(self) -> int:
        return len(self.stop_ticks)

    def tv(self, k: int) -> float:
        """Rung k's dollars a tick a micro: the tick value at the rung's regime scale (Q-304 #13: the tick value
        scales, not the distance)."""
        return float(self.tick_value) * (float(self.tick_scales[k]) if self.tick_scales else 1.0)

    def rpc(self, k: int) -> float:
        return float(self.stop_ticks[k]) * self.tv(k)

    def without_costs(self) -> "RungSpec":
        z = Cost(0.0, 0.0)
        return replace(self, combine_costs=tuple(z for _ in self.stop_ticks),
                       funded_costs=tuple(tuple(z for _ in self.stop_ticks) for _ in self.funded_caps))


def vendored_rungs(spec: RungSpec) -> sp.Rungs:
    """The vendored `Rungs` the tables carry: the real rungs (their shares weigh a day's value, their availability
    gives the D-318 mix, `funded_cap` the tier ladder), the exit grid the R grid (it prices nothing here: the exits
    are whole ticks; it sets the collect action's availability, the grid's smallest R's)."""
    return sp.Rungs(risk_per_contract=tuple(spec.rpc(k) for k in range(spec.K)), shares=tuple(spec.shares),
                    combine_cap=int(spec.combine_cap),
                    funded_caps=tuple((float(a), int(b)) for a, b in spec.funded_caps),
                    exit_grid=tuple(sorted(float(r) for r in spec.rrs)),
                    availability=tuple(spec.availability) if spec.availability else ())


# ------------------------------------------------------------------------------------------------ the arithmetic


def lottery(x: np.ndarray, step: float, floor: np.ndarray | None = None, on: bool = True, clip: bool = True
            ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Two-point rounding of `x` to the grid: (lo, hi, P(lo), clipped). E[landing] = x exactly. Where lo lies at or
    below `floor` and hi above it (`clipped` marks them): with `clip` (the brief's rule, `floor_point: alive`) all the
    mass goes to hi -- E[landing] then exceeds x by P(lo) x step; without it (`floor_point: stuck`) the mass stays at lo,
    which the caller maps to the failed state, and E[landing] is x exactly. `on` False: the nearest grid point."""
    x = np.asarray(x, float)
    if on:
        lo = np.floor(x / step + 1e-9) * step
        q = np.clip((lo + step - x) / step, 0.0, 1.0)
        exact = np.abs(x - lo) <= 1e-9 * max(1.0, step)
        q = np.where(exact, 1.0, q)
        hi = np.where(exact, lo, lo + step)
    else:
        lo = np.rint(x / step) * step
        hi, q = lo.copy(), np.ones_like(x)
    clipped = np.zeros(x.shape, bool)
    if floor is not None:
        f = np.broadcast_to(np.asarray(floor, float), x.shape)
        dead_lo = lo <= f + EPS
        move = dead_lo & (hi > f + EPS) & (q > 0)
        clipped = move
        if clip:
            q = np.where(move, 0.0, q)
        if not on and clip:                                        # nearest point at the floor: the next one up
            up = dead_lo & (x > f + EPS)
            lo = np.where(up, f + step, lo)
            hi = np.where(up, f + step, hi)
            clipped = up
    return lo, hi, q, clipped


def n_room(room: np.ndarray, unit: float | np.ndarray) -> np.ndarray:
    """The most whole micros n with n x unit strictly inside `room` (0 when none)."""
    return np.maximum(np.ceil(np.asarray(room, float) / np.asarray(unit, float) - 1e-12) - 1.0, 0.0)


class BracketOutcomes(sp.Outcomes):
    """Item 2: driftless first-exit odds on gross whole ticks -- p = l / (l + g); the gross expectation of a bracket
    is p g - (1 - p) l = 0, so its net is minus its costs. A subclass of the vendored `Outcomes` at zero edge: where the
    room exceeds the stop (ruling (a) makes that every offered trade) the vendored race is p = l / (l + R l), the same
    number (`p_win` below; checked against the vendored class in `tests/state_solve_synthetic.py` `ev`); the tables
    read it on whole ticks through `p`."""

    def __init__(self, rules):
        super().__init__(0.0, rules)

    @staticmethod
    def p(l: float | np.ndarray, g: float | np.ndarray) -> np.ndarray:
        l, g = np.asarray(l, float), np.asarray(g, float)
        return l / (l + g)

    def p_win(self, room: np.ndarray, risk: float, rr: float) -> np.ndarray:
        """The vendored signature: a stop of `risk` and a target of `rr` x it, every state's room strictly beyond the
        stop (refused otherwise: a stop that reaches the room is never offered, ruling (a))."""
        room = np.asarray(room, float)
        if np.any(room <= float(risk) + EPS):
            raise RoomCapViolation("REFUSED (ruling (a)): a bracket whose stop reaches the room")
        return np.broadcast_to(self.p(float(risk), float(risk) * float(rr)), room.shape).copy()


# ------------------------------------------------------------------------------------------------ the mixin


class _Active:
    """What both tables share in active mode."""

    _ov: Overrides
    _spec: RungSpec | None

    def _init_active(self, spec: RungSpec | None, ov: Overrides) -> None:
        self._ov, self._spec = ov, spec
        self._legal: dict[tuple[float, float], np.ndarray] = {}
        self._clip: dict[tuple[float, float], float] = {}
        if ov.active and spec is None:
            raise StateSolveRefused("active mode needs the real rungs (RungSpec)")

    @property
    def active(self) -> bool:
        return bool(self._ov.active)

    @property
    def room(self) -> np.ndarray:
        """The room a trade's stop must lie strictly inside: the cushion, under A14 `elected` the nearer of it and the
        day's limit (one trade a day: the day opens with the whole limit)."""
        r = getattr(self, "_room", None)
        if r is None:
            r = np.maximum(self.cushion, 0.0)
            if self._ov.dll is not None:
                r = np.minimum(r, float(self._ov.dll))
            self._room = r
        return r

    def _lot(self, x: np.ndarray, floor: np.ndarray):
        return lottery(x, self.step, floor, self._ov.lottery, self._ov.floor_point == "alive")

    def is_room_sized(self, r: float) -> bool:
        return self.active and abs(float(r) - float(self._ov.room_sized_sentinel)) < 1e-9

    def _day_values(self, ext, daily):
        self._ext0, self._daily0 = ext, daily              # after the solve: day 0's (the readout reads them)
        return sp._DP._day_values(self, ext, daily)

    # -- the compact transitions (active mode)

    def _legal_only(self, r: float, R: float):
        """Active mode, a trade: the transition is not stacked -- only its legality per state is noted (`allowed`);
        `_build_compact` lays out its landings once `allowed` is final."""
        legal_k = [self.bracket(r, R, k)["legal"] for k in range(self._spec.K) if self._spec.shares[k] > 0]
        self._legal_note(r, R, legal_k, 0.0)
        return None

    def _same(self) -> np.ndarray:
        raise NotImplementedError

    def _points(self, br: dict) -> tuple[np.ndarray, ...]:
        """Full-state landings of one bracket: (win lo, win hi, P(win lo), loss lo, loss hi, P(loss lo), clipped)."""
        raise NotImplementedError

    def _build_compact(self) -> None:
        """Each trade action's landings over the states it is offered in (alive and `allowed`): per real rung the win's
        two points and the win probability and lottery weight; the loss's two points and weight once per risk, over the
        union of that risk's actions' states (`pos` maps an action's states into it). A rung the state does not trade
        lands on the no-trade state with certainty (p = 1, the win's points the no-trade state's)."""
        wdt = np.float32 if self._ov.float32 else np.float64
        same = self._same()
        alw = self.allowed
        self._act: dict[int, tuple] = {}
        self._loss: dict[float, tuple] = {}
        self._lcache: tuple = (None, {})
        self._sub_checked: Any = None
        for r in sorted({float(r) for r, _ in self.actions if r > 0}):
            acts = [a for a, (ar, _) in enumerate(self.actions) if float(ar) == r]
            on = [self.alive & (np.ones(self.nS, bool) if alw is None else alw[a]) for a in acts]
            rsub = np.flatnonzero(np.logical_or.reduce(on)).astype(np.int32)
            R0 = float(self.actions[acts[0]][1])
            loss = []
            for k in range(self._spec.K):
                pts = self._points(self.bracket(r, R0, k))      # the loss's landing depends on the risk, not the R
                loss.append((pts[3][rsub].astype(np.int32), pts[4][rsub].astype(np.int32), pts[5][rsub].astype(wdt)))
            self._loss[r] = (rsub, loss)
            for a, m in zip(acts, on):
                sub = np.flatnonzero(m).astype(np.int32)
                pos = None if sub.shape == rsub.shape else np.searchsorted(rsub, sub).astype(np.int32)
                rungs, clipped = [], 0.0
                for k in range(self._spec.K):
                    br = self.bracket(r, self.actions[a][1], k)
                    tr = br["traded"]
                    wlo, whi, qw, _, _, _, clip = self._points(br)
                    clipped += float(self._spec.shares[k]) * float(np.mean(clip & tr))
                    rungs.append((np.where(tr, wlo, same)[sub].astype(np.int32),
                                  np.where(tr, whi, same)[sub].astype(np.int32),
                                  np.where(tr, br["p"], 1.0)[sub].astype(wdt), np.where(tr, qw, 1.0)[sub].astype(wdt)))
                self._act[a] = (sub, pos, rungs)
                self._clip[(r, float(self.actions[a][1]))] = clipped

    def compact_bytes(self) -> int:
        """The bytes the compact landings hold (the memory the redesign is for; reported by the probe)."""
        n = 0
        for sub, pos, rungs in self._act.values():
            n += sub.nbytes + (0 if pos is None else pos.nbytes) + sum(x.nbytes for rg in rungs for x in rg)
        for rsub, loss in self._loss.values():
            n += rsub.nbytes + sum(x.nbytes for lo in loss for x in lo)
        return int(n)

    def landing(self, a: int, k: int) -> dict[str, np.ndarray]:
        """Action `a`'s landings at real rung `k` at the states it is offered in (the checks' view): the states, the
        win's two points, P(win), P(win lo), the loss's two points, P(loss lo)."""
        sub, pos, rungs = self._act[a]
        rsub, loss = self._loss[float(self.actions[a][0])]
        j = slice(None) if pos is None else pos
        wlo, whi, p, qw = rungs[k]
        llo, lhi, ql = loss[k]
        return {"states": sub.astype(np.int64), "wlo": wlo, "whi": whi, "p": p.astype(float), "qw": qw.astype(float),
                "llo": llo[j], "lhi": lhi[j], "ql": ql[j].astype(float)}

    def _check_sub(self) -> None:
        """Refusing: a state an action is allowed in (and alive) lies among its compact states -- `allowed` changed
        after the build (a forced policy) may only narrow it."""
        if self._sub_checked is self.allowed:
            return
        for a, (sub, _, _) in self._act.items():
            m = self.alive if self.allowed is None else (self.allowed[a] & self.alive)
            have = np.zeros(self.nS, bool)
            have[sub] = True
            if np.any(m & ~have):
                raise StateSolveRefused(f"action {self.actions[a]} is allowed at states its landings were not built for")
        self._sub_checked = self.allowed

    def _loss_value(self, r: float, k: int, ext: np.ndarray) -> np.ndarray:
        """The loss's expected close value at risk `r`, rung `k`, over the risk's states -- once a day."""
        held, cache = self._lcache
        if held is not ext:
            cache = {}
            self._lcache = (ext, cache)
        v = cache.get((r, k))
        if v is None:
            llo, lhi, ql = self._loss[r][1][k]
            q = ql.astype(np.float64, copy=False)
            v = q * np.take(ext, llo) + (1.0 - q) * np.take(ext, lhi)
            cache[(r, k)] = v
        return v

    def _finish_allowed(self) -> None:
        """Ruling (a): an action is offered in a state only where, at every rung it trades, its stop plus costs lies
        inside the room; ANDed with the vendored rules' (D-325's cap)."""
        if not self.active:
            return
        rows = []
        for r, R in self.actions:
            leg = self._legal.get((float(r), float(R)))
            rows.append(np.ones(self.nS, bool) if leg is None else leg)
        mine = np.stack(rows)
        self.allowed = mine if self.allowed is None else (self.allowed & mine)

    def _legal_note(self, r: float, R: float, legal_k: list[np.ndarray], clipped: float) -> None:
        self._legal[(float(r), float(R))] = np.logical_and.reduce(legal_k) if legal_k else np.ones(self.nS, bool)
        self._clip[(float(r), float(R))] = clipped


class _Compact:
    """The active tables' day step and forward step on the compact landings (`_Active._build_compact`). Only
    `ActiveCombineDP` and `ActiveFundedDP` carry it: a class that overrides `_action_value` leaves the vendored fast
    path (`_DP._fast`), which the neutral tables keep, to the bit."""

    def _action_value(self, a: int, ext: np.ndarray, ext_stay: np.ndarray | None, daily: float) -> np.ndarray:
        """Action `a`'s value in every state (-inf where it is not offered); the vendored `_action_value`'s arithmetic
        with the four landings: -daily + sum_k w_k [A_k (p E_win + (1 - p) E_loss) + (1 - A_k) V(no trade)]."""
        act = self._act.get(a)
        if act is None:                                           # no trade or abandon: the vendored stacks
            return sp._DP._action_value(self, a, ext, ext_stay, daily)
        self._check_sub()
        sub, pos, rungs = act
        r = float(self.actions[a][0])
        A = None if self.avail is None else self.avail[a]
        es = None if ext_stay is None else ext_stay[sub]
        val = np.full(sub.shape[0], -daily)
        for k, (wlo, whi, p, qw) in enumerate(rungs):
            L = self._loss_value(r, k, ext)
            if pos is not None:
                L = L[pos]
            q, pk = qw.astype(np.float64, copy=False), p.astype(np.float64, copy=False)
            x = pk * (q * np.take(ext, wlo) + (1.0 - q) * np.take(ext, whi)) + (1.0 - pk) * L
            if A is not None and A[k] < 1.0:                      # D-318: the R not offered today -- no trade
                x = A[k] * x + (1.0 - A[k]) * es
            val += self.w[k] * x
        out = np.full(self.nS, -np.inf)
        out[sub] = val
        return out

    def _push(self, dist: np.ndarray, pol: np.ndarray, vis: np.ndarray) -> np.ndarray:
        """One day's trades (the vendored `_push`'s form): the mass at each state moved to its action's landings."""
        n = self.nS + 3
        new = np.zeros(n)
        acc = self._scatter_acc(n)
        held = np.flatnonzero(dist > 0)
        for a, grp in sp._groups(pol[held]):
            a = int(a)
            A = None if self.avail is None else self.avail[a]
            s = held[grp]
            m = dist[s]
            vis[s, a] += m
            act = self._act.get(a)
            if act is None:                                       # no trade or abandon: the vendored stacks
                iw, il, p = self.trans[a]
                for k in range(self.nR):
                    mk = m * self.w[k]
                    if A is not None and A[k] < 1.0:
                        sp._scatter_add(new, acc, self.stay[s], mk * (1.0 - A[k]))
                        mk = mk * A[k]
                    pk = p[k][s]
                    sp._scatter_add(new, acc, iw[k][s], mk * pk)
                    sp._scatter_add(new, acc, il[k][s], mk * (1.0 - pk))
                continue
            sub, pos, rungs = act
            i = np.searchsorted(sub, s)
            if np.any(i >= sub.shape[0]) or np.any(sub[np.minimum(i, sub.shape[0] - 1)] != s):
                raise StateSolveRefused(f"mass at a state action {self.actions[a]} is not offered in")
            j = i if pos is None else pos[i]
            loss = self._loss[float(self.actions[a][0])][1]
            for k, (wlo, whi, p, qw) in enumerate(rungs):
                mk = m * self.w[k]
                if A is not None and A[k] < 1.0:
                    sp._scatter_add(new, acc, self.stay[s], mk * (1.0 - A[k]))
                    mk = mk * A[k]
                pk, q = p[i].astype(np.float64), qw[i].astype(np.float64)
                llo, lhi, ql = loss[k]
                qlj = ql[j].astype(np.float64)
                sp._scatter_add(new, acc, wlo[i], mk * pk * q)
                sp._scatter_add(new, acc, whi[i], mk * pk * (1.0 - q))
                sp._scatter_add(new, acc, llo[j], mk * (1.0 - pk) * qlj)
                sp._scatter_add(new, acc, lhi[j], mk * (1.0 - pk) * (1.0 - qlj))
        return new


# ------------------------------------------------------------------------------------------------ the Combine


class StateCombineDP(_Active, sp.CombineDP):
    """The Combine's table (see the module): the vendored `CombineDP`; in active mode an `ActiveCombineDP` (its
    transitions compact, its day and forward steps `_Compact`'s)."""

    def __new__(cls, *args, ov: Overrides = NEUTRAL, **kw):
        if ov.active and cls is StateCombineDP:
            cls = ActiveCombineDP
        return object.__new__(cls)

    def __init__(self, rules, menu: sp.Menu, horizon: int, lam: float = 0.0, *, spec: RungSpec | None = None,
                 ov: Overrides = NEUTRAL, edge: float = 0.0, room_cap: bool = True, consistency_cap: bool = True,
                 tie_break_tol: float | None = None, tie_prefer: str = "high_rr"):
        self._init_active(spec, ov)
        if ov.active:
            room_cap = consistency_cap = True                  # the vendored validation; the transitions are ours
            self._margin = float(ov.margin)
        super().__init__(rules, menu, edge, horizon, lam, room_cap=room_cap, consistency_cap=consistency_cap,
                         tie_break_tol=tie_break_tol, tie_prefer=tie_prefer)
        if ov.active:
            if self.nR != spec.K:
                raise StateSolveRefused("the menu's rungs are not the spec's (vendored_rungs(spec))")
            self._finish_allowed()
            check_room_cap(self)
            self._build_compact()

    @property
    def allowance(self) -> float:
        """Ruling (b): the day's consistency allowance, (frac - m) x the target."""
        return (self.frac - self._margin) * float(self.target_eff[0])

    def bracket(self, r: float, R: float, k: int) -> dict[str, np.ndarray]:
        """Action (r, R) at real rung k, per state: contracts, legality, the whole-tick target used, p, the net win and
        loss, and which exit."""
        spec, nS = self._spec, self.nS
        tv, stop = spec.tv(k), float(spec.stop_ticks[k])         # Q-306b: the rung's scaled tick
        rpc = stop * tv
        cost = spec.combine_costs[k]
        unit = rpc + cost.stop_side
        room = self.room
        cap = float(spec.combine_cap)
        if self.is_room_sized(r):
            n = np.minimum(cap, n_room(room, unit))
        else:
            n = np.full(nS, float(min(math.floor(float(r) / rpc + 1e-9), cap)))
        legal = (n <= 0) | (n * unit < room - EPS)
        traded = self.alive & (n > 0) & legal
        d = n * tv
        sd = np.where(d > 0, d, 1.0)
        ct, cs = n * cost.target_side, n * cost.stop_side
        g_full = float(math.floor(float(R) * stop + 1e-9))
        tgt = self.target_eff[self.K]
        need = tgt - self.B
        fr = self.frac - self._margin
        allow = fr * float(self.target_eff[0])
        net_full = g_full * d - ct
        reach = traded & (net_full >= need - EPS)
        g_need = np.clip(np.ceil((need + ct) / sd - 1e-9), 1.0, g_full)
        net_need = g_need * d - ct
        at_need = reach & (net_need <= fr * (self.B + net_need) + EPS)
        over = traded & ~at_need & (net_full > allow + EPS)
        g_cap = np.floor((allow + ct) / sd + 1e-9)
        out = over & (g_cap < 1.0)                                # no whole tick fits the allowance: no trade
        at_cap = over & ~out
        traded = traded & ~out
        g = np.where(at_need, g_need, np.where(at_cap, g_cap, g_full))
        return {"n": n, "legal": legal, "traded": traded, "l": np.full(nS, stop), "g": g,
                "p": BracketOutcomes.p(stop, g), "net_win": g * d - ct, "net_loss": stop * d + cs,
                "at_need": at_need, "at_cap": at_cap, "cost_target": ct, "cost_stop": cs, "unit": unit}

    def _transition(self, r: float, R: float):
        if not self.active or r <= 0:
            return super()._transition(r, R)
        return self._legal_only(r, R)

    def _same(self) -> np.ndarray:
        return np.where(self.alive, np.arange(self.nS), self.DEAD).astype(np.int64)

    def _points(self, br: dict) -> tuple[np.ndarray, ...]:
        """A win: the pass (the need exit, or a balance at the target) or the balance after it on the grid's two
        points; a loss: the balance after it on its two points; a point at or below the floor the failed state."""
        B, P, F = self.B, self.P, self.F
        Bw = B + br["net_win"]
        passed = br["at_need"] | (Bw >= self.target_eff[self.K] - EPS)
        wlo, whi, wq, wc = self._lot(np.where(passed, B, Bw), F)
        iw_lo = np.where(wlo <= F + EPS, self.DEAD, self.index(wlo, np.maximum(P, wlo), self.K))
        iw_hi = np.where(whi <= F + EPS, self.DEAD, self.index(whi, np.maximum(P, whi), self.K))
        iw_lo = np.where(passed, self.PASS, iw_lo)
        iw_hi = np.where(passed, self.PASS, iw_hi)
        wq = np.where(passed, 1.0, wq)
        llo, lhi, lq, lc = self._lot(B - br["net_loss"], F)
        il_lo = np.where(llo <= F + EPS, self.DEAD, self.index(llo, P, self.K))
        il_hi = np.where(lhi <= F + EPS, self.DEAD, self.index(lhi, P, self.K))
        return iw_lo, iw_hi, wq, il_lo, il_hi, lq, (lc | (wc & ~passed))


# ------------------------------------------------------------------------------------------------ the XFA


class StateFundedDP(_Active, sp.FundedDP):
    """The funded (XFA) table (see the module): the vendored `FundedDP`, its transitions, payout options, close step and
    forward pass replaced in active mode (an `ActiveFundedDP`: its day and forward steps `_Compact`'s)."""

    def __new__(cls, *args, ov: Overrides = NEUTRAL, **kw):
        if ov.active and cls is StateFundedDP:
            cls = ActiveFundedDP
        return object.__new__(cls)

    def __init__(self, rules, menu: sp.Menu, horizon: int, lam: float = 0.0, *, spec: RungSpec | None = None,
                 ov: Overrides = NEUTRAL, edge: float = 0.0, balance_cap: float = 6000.0,
                 payout_grid_step: float | None = None, payout_mode: str = "optimal",
                 tie_break_tol: float | None = None, profit_risk_cap: float | None = None,
                 tie_prefer: str = "small_risk"):
        self._init_active(spec, ov)
        if payout_mode not in PAYOUT_MODES + ("max",):
            raise StateSolveRefused(f"payout_mode is one of {PAYOUT_MODES}")
        if not ov.active and payout_mode not in ("optimal", "max"):
            raise StateSolveRefused("the vendored table's payout choice is 'optimal' or 'max'")
        self.payout_mode = payout_mode
        super().__init__(rules, menu, edge, horizon, lam, balance_cap=balance_cap, payout_grid_step=payout_grid_step,
                         payout_choice=("max" if payout_mode == "max" else "optimal"), tie_break_tol=tie_break_tol,
                         profit_risk_cap=profit_risk_cap, tie_prefer=tie_prefer)
        if ov.active:
            if self.nR != spec.K:
                raise StateSolveRefused("the menu's rungs are not the spec's (vendored_rungs(spec))")
            self._finish_allowed()
            check_room_cap(self)
            self._build_compact()

    # -- the trades

    def _tier(self) -> np.ndarray:
        """Each state's funded tier (the ladder's index by the balance at the session's start, as `funded_cap`)."""
        t = getattr(self, "_tier_c", None)
        if t is None:
            t = np.zeros(self.nS, np.int64)
            for j, (lo, _) in enumerate(self._spec.funded_caps[1:], start=1):
                t = np.where(self.B >= float(lo) - EPS, j, t)
            self._tier_c = t
        return t

    def bracket(self, r: float, R: float, k: int) -> dict[str, np.ndarray]:
        spec, nS = self._spec, self.nS
        tv, stop = spec.tv(k), float(spec.stop_ticks[k])         # Q-306b: the rung's scaled tick
        rpc = stop * tv
        tier = self._tier()
        ct1 = np.array([spec.funded_costs[j][k].target_side for j in range(len(spec.funded_caps))])[tier]
        cs1 = np.array([spec.funded_costs[j][k].stop_side for j in range(len(spec.funded_caps))])[tier]
        unit = rpc + cs1
        room = self.room
        cap = self.rungs.funded_cap(self.B)
        if self.is_room_sized(r):
            n = np.minimum(cap, n_room(room, unit))
        else:
            n = np.minimum(float(math.floor(float(r) / rpc + 1e-9)), cap)
        legal = (n <= 0) | (n * unit < room - EPS)
        traded = self.alive & (n > 0) & legal
        d = n * tv
        sd = np.where(d > 0, d, 1.0)
        ct, cs = n * ct1, n * cs1
        wmin = float(self.rules.std_winning_day_min)
        if R == sp.COLLECT_R:
            g = np.maximum(np.ceil((wmin + ct) / sd - 1e-9), 1.0)
            gmax = float(math.floor(max(spec.rrs) * stop + 1e-9))
            traded = traded & (g <= gmax)
        else:
            g = np.full(nS, float(math.floor(float(R) * stop + 1e-9)))
        return {"n": n, "legal": legal, "traded": traded, "l": np.full(nS, stop), "g": g,
                "p": BracketOutcomes.p(stop, g), "net_win": g * d - ct, "net_loss": stop * d + cs,
                "cost_target": ct, "cost_stop": cs, "unit": unit}

    def _transition(self, r: float, R: float, flip: bool = False, flip_out=None):
        if not self.active or r <= 0:
            return super()._transition(r, R, flip=flip, flip_out=flip_out)
        if flip:
            raise StateSolveRefused("the state solve's menus carry no flip action")
        return self._legal_only(r, R)

    def _same(self) -> np.ndarray:
        no_win = np.zeros(self.nS, bool)
        return np.where(self.alive, self._close(self.B, no_win), self.DEAD).astype(np.int64)

    def _points(self, br: dict) -> tuple[np.ndarray, ...]:
        """A win: the balance after it (at most the cap) on its two points, the close's winning day where the net win
        reaches the minimum; a loss: the balance after it on its two points; a point at or below the floor the failed
        state."""
        B, F = self.B, self.F
        no_win = np.zeros(self.nS, bool)
        wd = br["net_win"] >= float(self.rules.std_winning_day_min) - EPS
        wlo, whi, wq, wc = self._lot(np.minimum(B + br["net_win"], self.cap), F)
        iw_lo = np.where(wlo <= F + EPS, self.DEAD, self._close(wlo, wd))
        iw_hi = np.where(whi <= F + EPS, self.DEAD, self._close(whi, wd))
        llo, lhi, lq, lc = self._lot(B - br["net_loss"], F)
        il_lo = np.where(llo <= F + EPS, self.DEAD, self._close(llo, no_win))
        il_hi = np.where(lhi <= F + EPS, self.DEAD, self._close(lhi, no_win))
        return iw_lo, iw_hi, wq, il_lo, il_hi, lq, (lc | wc)

    # -- the payout

    def request(self, which: str) -> np.ndarray:
        """Each state's request under `which` ('max': the base's, min(frac x B, cap); 'half': its half)."""
        ru = self.rules
        q = np.minimum(float(ru.payout_max_frac_of_balance) * self.B, float(ru.std_cap))
        return q if which == "max" else 0.5 * q

    def _payout_options(self, qstep: float) -> None:
        if not (self.active and self._ov.payout_set):
            return super()._payout_options(qstep)
        ru = self.rules
        eligible = self.alive & (self.wd >= ru.std_winning_days)
        if ru.require_profit_since_payout:
            eligible &= (~self.paid) | (self.B > self.ref + EPS)
        self.eligible = eligible
        mode = self.payout_mode
        locked = self.paid | (self.F >= float(ru.xfa_lock_at) - EPS)          # PPLock: the floor has locked
        offered = {"optimal": ("half", "max"), "elig_max": ("max",), "lock_max": ("max",), "elig_half": ("half",),
                   "lock_half": ("half",)}[mode]
        self._pp = []
        for which in ("half", "max"):
            q = self.request(which)
            mask = eligible & (q >= float(ru.payout_min) - EPS) & (self.B - q > EPS)
            if mode.startswith("lock"):
                mask &= locked
            if which not in offered:
                mask = np.zeros(self.nS, bool)
            mi = np.flatnonzero(mask)
            x = (self.B - q)[mi]
            lo, hi, ql, _ = lottery(x, self.step, np.zeros_like(x), self._ov.lottery, True)   # x > 0: never at the floor
            to_lo = self.index_paid(np.maximum(lo, self.step), np.maximum(lo, self.step), 0, 1)
            to_hi = self.index_paid(np.maximum(hi, self.step), np.maximum(hi, self.step), 0, 1)
            net = float(ru.profit_split) * q[mi] - float(ru.payout_fee)
            self._pp.append((which, mi, to_lo.astype(np.intp), to_hi.astype(np.intp), ql, net, q[mi]))
        self.q_values = np.array([])
        self.pay_idx, self.pay_mask, self.pay_net = [], [], []

    def _close_values(self, V: np.ndarray):
        if not (self.active and self._ov.payout_set):
            return super()._close_values(V)
        Vc = V.copy()
        choice = np.zeros(self.nS, np.uint8)
        fixed = self.payout_mode != "optimal"
        for j, (_, mi, tlo, thi, ql, net, _) in enumerate(self._pp):
            if not mi.size:
                continue
            cand = net + ql * np.take(V, tlo) + (1.0 - ql) * np.take(V, thi)
            if fixed:
                Vc[mi] = cand
                choice[mi] = j + 1
            else:
                take = cand > Vc[mi]
                s = mi[take]
                Vc[s] = cand[take]
                choice[s] = j + 1
        return Vc, choice

    def forward(self, sol, t0: int = 0) -> dict[str, Any]:
        if not (self.active and self._ov.payout_set):
            return super().forward(sol, t0)
        dist = np.zeros(self.nS)
        dist[self.fresh] = 1.0
        dead = days = cash = gross = n_pay = first = abandoned = 0.0
        by = {"half": 0.0, "max": 0.0}
        alive_at: dict[int, float] = {}
        vis = np.zeros((self.nS, len(self.actions)))
        for t in range(t0, self.T):
            alive = dist.sum()
            if alive < 1e-15:
                break
            if t - t0 + 1 in sp.ALIVE_CHECKPOINTS:
                alive_at[t - t0 + 1] = float(alive)
            new = self._push(dist, sol.policy[t], vis)
            days += alive - new[self.ABANDONED]
            abandoned += new[self.ABANDONED]
            dist = new[:self.nS].copy()
            dead += new[self.DEAD]
            ch = sol.payout[t]
            moved = np.zeros(self.nS)
            for j, (which, mi, tlo, thi, ql, net, q) in enumerate(self._pp):
                if not mi.size:
                    continue
                sel = (ch[mi] == j + 1) & (dist[mi] > 0)
                if not sel.any():
                    continue
                s = mi[sel]
                m = dist[s]
                cash += float((m * net[sel]).sum())
                gross += float((m * q[sel]).sum())
                n_pay += float(m.sum())
                by[which] += float(m.sum())
                first += float(m[~self.paid[s]].sum())
                np.add.at(moved, tlo[sel], m * ql[sel])
                np.add.at(moved, thi[sel], m * (1.0 - ql[sel]))
                dist[s] = 0.0
            dist = dist + moved
        return {"mean_cash": float(cash), "mean_gross_paid": float(gross), "mean_payouts": float(n_pay),
                "p_paid": float(first), "p_closed": float(dead), "p_abandoned": float(abandoned),
                "p_alive_at_end": float(dist.sum()), "mean_days": float(days), "alive_at": alive_at, "visitation": vis,
                "payouts_half": by["half"], "payouts_max": by["max"]}


class ActiveCombineDP(_Compact, StateCombineDP):
    """`StateCombineDP` in active mode (made by its constructor): the compact day and forward steps."""


class ActiveFundedDP(_Compact, StateFundedDP):
    """`StateFundedDP` in active mode (made by its constructor): the compact day and forward steps."""


# ------------------------------------------------------------------------------------------------ the checks


def check_room_cap(dpo: StateCombineDP | StateFundedDP) -> None:
    """Ruling (a), refusing: at every state an action is offered in (`allowed`, alive) and every rung it trades, its
    whole micros' stop plus stop-side cost lie strictly inside the room."""
    bad = []
    for a, (r, R) in enumerate(dpo.actions):
        if r <= 0:
            continue
        ok = dpo.alive if dpo.allowed is None else (dpo.allowed[a] & dpo.alive)
        for k in range(dpo._spec.K):
            br = dpo.bracket(r, R, k)
            hit = ok & (br["n"] > 0) & ~(br["n"] * br["unit"] < dpo.room - EPS)
            if hit.any():
                s = int(np.flatnonzero(hit)[0])
                rc = float(np.broadcast_to(br["n"] * br["unit"], (dpo.nS,))[s])
                bad.append(f"action ({r:g}, {R:g}) at rung {k}: {int(hit.sum())} state(s), e.g. balance "
                           f"{dpo.B[s]:g} room {dpo.room[s]:g} stop plus cost {rc:g}")
    if bad:
        raise RoomCapViolation("REFUSED (ruling (a)): an offered action's stop reaches the room -- " + "; ".join(bad[:5]))


def check_allowance(c: StateCombineDP, share: float | None = None) -> list[str]:
    """Ruling (b): no Combine day's realised win exceeds `share` x target (default the table's own frac - m), except
    the pass day, whose profit is at most `share` x the balance it passes at. Problems (empty when it holds)."""
    out = []
    fr = (c.frac - c._margin) if share is None else float(share)
    allow = fr * float(c.target_eff[0])
    for a, (r, R) in enumerate(c.actions):
        if r <= 0:
            continue
        ok = c.alive if c.allowed is None else (c.allowed[a] & c.alive)
        for k in range(c._spec.K):
            br = c.bracket(r, R, k)
            tr = br["traded"] & ok
            day = br["net_win"]
            plain = tr & ~br["at_need"] & (day > allow + 1e-6)
            passing = tr & br["at_need"] & (day > fr * (c.B + day) + 1e-6)
            if plain.any() or passing.any():
                out.append(f"action ({r:g}, {R:g}) rung {k}: {int(plain.sum())} day(s) over the allowance, "
                           f"{int(passing.sum())} pass day(s) over the share")
    return out


# ------------------------------------------------------------------------------------------------ menus and problems


def combine_menu(cfg: Mapping[str, Any], rungs: sp.Rungs | None, ov: Overrides) -> sp.Menu:
    m = cfg["combine_menu"]
    risks = [float(x) for x in m["risks"]] + ([float(ov.room_sized_sentinel)] if m.get("room_sized") else [])
    return sp.Menu(risks=tuple(risks), rrs=tuple(float(x) for x in m["rrs"]), skip=bool(m.get("skip", True)),
                   step=float(cfg["grid"]["step"]), rungs=rungs, min_rr=min(float(x) for x in m["rrs"]),
                   abandon=bool(m.get("abandon", False)))


def funded_menu(cfg: Mapping[str, Any], rungs: sp.Rungs | None) -> sp.Menu:
    m = cfg["funded_menu"]
    risks = tuple(float(x) for x in m["risks"])
    return sp.Menu(risks=risks, rrs=tuple(float(x) for x in m["rrs"]), skip=bool(m.get("skip", True)),
                   step=float(cfg["grid"]["step"]), rungs=rungs, min_rr=min(float(x) for x in m["rrs"]),
                   abandon=bool(m.get("abandon", False)), collect=risks if m.get("collect") else ())


@dataclass
class Problem:
    """One table's settings: the rules (A14's), the real rungs (the dial's), the overrides, both menus, the payout mode,
    the solver keywords, and (comparison rows) a forced policy."""
    cfg: dict
    rules: Any
    spec: RungSpec | None
    ov: Overrides
    combine_menu: sp.Menu
    funded_menu: sp.Menu
    payout_mode: str = "optimal"
    edge: float = 0.0
    combine_kw: dict = field(default_factory=dict)
    funded_kw: dict = field(default_factory=dict)
    forced: Callable[[Any, str], np.ndarray] | None = None
    name: str = "table"


def problem(cfg: Mapping[str, Any], rules: Any, spec: RungSpec, *, dll: float | None = None, payout_mode: str = "optimal",
            float32: bool | None = None, name: str = "table") -> Problem:
    """The active table from the config: its overrides, menus and keywords."""
    ov = Overrides(active=True, lottery=bool(cfg["grid"].get("lottery", True)),
                   floor_point=str(cfg["grid"].get("floor_point", "stuck")),
                   payout_set=True, margin=float(cfg["combine_rules"]["consistency_margin"]), dll=dll,
                   float32=bool(cfg.get("float32", False)) if float32 is None else bool(float32),
                   room_sized_sentinel=float(cfg["room_sized_sentinel"]))
    rv = vendored_rungs(spec)
    cr, fr = cfg["combine_rules"], cfg["funded_rules"]
    return Problem(cfg=dict(cfg), rules=rules, spec=spec, ov=ov, combine_menu=combine_menu(cfg, rv, ov),
                   funded_menu=funded_menu(cfg, rv), payout_mode=payout_mode,
                   combine_kw={"tie_break_tol": float(cr["tie_break_tol"]), "tie_prefer": str(cr["tie_prefer"])},
                   funded_kw={"tie_break_tol": float(fr["tie_break_tol"]), "tie_prefer": str(fr["tie_prefer"]),
                              "profit_risk_cap": float(fr["profit_risk_cap"]),
                              "balance_cap": float(cfg["funded"]["balance_cap"])}, name=name)


def neutral_problem(cfg: Mapping[str, Any], rules: Any, menu: sp.Menu, edge: float) -> Problem:
    """Every override off: Stage 2's two tables from a vendored config and its funded menu, as the vendored
    `state_policy_dp.cell` builds them (the identities' form)."""
    return Problem(cfg=dict(cfg), rules=rules, spec=None, ov=NEUTRAL, combine_menu=dp.combine_menu_of(cfg, menu),
                   funded_menu=menu, edge=float(edge), combine_kw=dp.combine_rules(cfg),
                   funded_kw={**dp.funded_rules(cfg), "balance_cap": float(cfg["funded"]["balance_cap"]),
                              "payout_grid_step": float(cfg["funded"]["payout_grid_step"])}, name="neutral")


def run_cell(prob: Problem, lam: float, *, tie_break: bool = True, payout_mode: str | None = None):
    """Both tables at rent `lam` -- the vendored `state_policy_dp.cell`'s order and arithmetic: the funded table solved
    and propagated, then the Combine with a pass worth the funded table's fresh value over the days left less the
    activation. `tie_break` False: the exact tables (D-331)."""
    T = int(prob.cfg["horizon_days"])
    fkw, ckw = dict(prob.funded_kw), dict(prob.combine_kw)
    if not tie_break:
        for d in (fkw, ckw):
            d.pop("tie_break_tol", None), d.pop("tie_prefer", None)
    f = StateFundedDP(prob.rules, prob.funded_menu, T, lam, spec=prob.spec, ov=prob.ov, edge=prob.edge,
                      payout_mode=payout_mode or prob.payout_mode, **fkw)
    if prob.forced is not None:
        f.allowed = prob.forced(f, "funded")
    fsol = f.solve()
    ff = f.forward(fsol)
    c = StateCombineDP(prob.rules, prob.combine_menu, T, lam, spec=prob.spec, ov=prob.ov, edge=prob.edge, **ckw)
    if prob.forced is not None:
        c.allowed = prob.forced(c, "combine")
    csol = c.solve(fsol.fresh_value[1:T + 1] - prob.rules.activation)
    cf = c.forward(csol)
    return f, fsol, ff, c, csol, cf


@contextlib.contextmanager
def bound_cell(fn: Callable):
    """The vendored driver's module-level `cell` bound to `fn` for the block (restored after, whatever happens), so
    `state_policy_dp.solve_rent` runs unchanged on this adapter's tables. No file is touched."""
    old = dp.cell
    dp.cell = fn
    try:
        yield
    finally:
        dp.cell = old


def solve_rent(prob: Problem, start: float | None = None):
    """Stage 2's D-329 / D-331 fixed point (`state_policy_dp.solve_rent`, unchanged) on this adapter's tables: the
    exact tables' Dinkelbach steps, then the tie-broken table at lambda*. Returns (lambda*, the table's objects, the
    rounds)."""
    fp = prob.cfg["rent_fixed_point"]

    def cell(cfg, rules, edge, lam, menu, *, payout_choice="optimal", tie_break=True):
        return run_cell(prob, float(lam), tie_break=tie_break)

    with bound_cell(cell):
        return dp.solve_rent({"rent_fixed_point": dict(fp)}, prob.rules, float(prob.edge), None,
                             float(fp["start"] if start is None else start))


def oracles(prob: Problem) -> tuple[list[dict], bool]:
    """Stage 2's zero-edge ceilings on THIS model, fees and costs off (`state_policy_dp.oracles`' form): the Combine's
    exact table (no tie-break) with a pass worth one -- P(pass) at most the bound; the funded table's expected gross
    payouts at most the bound."""
    r0 = replace(prob.rules, subscription=0.0, activation=0.0, reset_fee=0.0, payout_fee=0.0, profit_split=1.0)
    T = int(prob.cfg["horizon_days"])
    o = prob.cfg["oracles"]
    spec0 = prob.spec.without_costs()
    rows = []
    c = StateCombineDP(r0, prob.combine_menu, T, 0.0, spec=spec0, ov=prob.ov)
    v = c.solve(np.ones(T)).value
    b = float(o["zero_edge_no_fees_max_p_pass"])
    rows.append({"section": "oracle", "check": "max_p_pass_zero_edge_no_fees_no_costs", "value": v, "bound": b,
                 "relation": "at_most", "held": bool(v <= b + 1e-6)})
    fkw = {k: v for k, v in prob.funded_kw.items() if k not in ("tie_break_tol", "tie_prefer")}
    f = StateFundedDP(r0, prob.funded_menu, T, 0.0, spec=spec0, ov=prob.ov, payout_mode=prob.payout_mode, **fkw)
    v = f.forward(f.solve())["mean_gross_paid"]
    b = float(o["zero_edge_no_fees_max_gross_payouts"])
    rows.append({"section": "oracle", "check": "max_gross_payouts_zero_edge_no_fees_no_costs", "value": v, "bound": b,
                 "relation": "at_most", "held": bool(v <= b + 1e-6)})
    return rows, all(r["held"] for r in rows)


def export(prob: Problem, objs, pid: str, description: str = ""):
    """The tie-broken table through the vendored `export_policy` to the engine's `RiskPolicy` tree. Returns (policy,
    the projection's bookkeeping, the JSON payload {pid: policy}, its sha256 -- Stage 2 D-501's convention).

    Q-306f: with the config's `export.absorbing_no_trade: best_action` (config/state_solve_v1b.yaml) the vendored
    projection runs through `absorbing_project` (`bound_project`), which replaces each absorbing no-trade band by the
    DP's best non-skip action there; `info["absorbing"]` then carries its counts. Without the key the export is the
    vendored one, unchanged to the byte."""
    import hashlib

    f, fsol, ff, c, csol, cf = objs
    ex = prob.cfg["export"]
    rule = ex.get("absorbing_no_trade")
    if rule not in ABSORBING_RULES:
        raise StateSolveRefused(f"export.absorbing_no_trade is one of {ABSORBING_RULES}, got {rule!r}")
    close = ex.get("kept_no_legal")                       # E-448: v1c's close of the no-legal bands
    if close not in KEPT_NO_LEGAL_RULES or (close is not None and rule is None):
        raise StateSolveRefused(f"export.kept_no_legal is one of {KEPT_NO_LEGAL_RULES}, and only beside "
                                f"export.absorbing_no_trade; got {close!r}")
    tally: dict[str, dict] = {}
    ctx = (bound_project(absorbing_project(tally, close_no_legal=close == "close")) if rule == "best_action"
           else contextlib.nullcontext())
    with ctx:
        pol, info = sp.export_policy(pid, c, cf["visitation"], f, ff["visitation"], float(ex["balance_band"]),
                                     float(ex["cushion_band"]), description=description, version=int(ex["version"]),
                                     c_pol0=csol.policy[0], f_pol0=fsol.policy[0])
    if rule is not None:
        if sorted(tally) != ["combine", "funded", "paid"] and sorted(tally) != ["combine", "funded"]:
            raise StateSolveRefused(f"the absorbing rule saw the phases {sorted(tally)}, not the export's")
        info["absorbing"] = tally
    payload = json.dumps({pid: pol.as_dict()}, indent=1).replace("\r\n", "\n")
    return pol, info, payload, hashlib.sha256(payload.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------------------------------------ Q-306f's export rule
# A stationary exported table cannot say "wait, then trade": a no-trade leaf at a state that only a trade, an abandon
# or a payout can change is absorbing in the walk -- the account holds its seat to the journey's end -- where the
# solve's own forward pass (day-varying, `sol.policy[t]`) waits a finite time and pays the slot's rent (Q-306e's
# diagnosis: the funded start band, a no-trade cell by the vendored D-302 rule over a day-0 skip the $5 tie-break
# chose). The rule (the lead's, E-396's simplify default; the DP unchanged): at every exported no-trade band whose
# every state is absorbing -- no-trade sessions never take it out of the band, which is all the table reads (a state
# settling inside its band, the close moving its floor, counts as staying) -- the leaf becomes the DP's best non-skip
# action by its own day-0 values (the exact argmax over the non-skip actions, the same tie-break among them, abandon
# exactly where nothing beats it); a band with no legal non-skip action keeps no-trade, counted (the engine's
# out-of-room close, Q-304 #9, ends such an account only below its crumb room); a band only partly absorbing keeps
# no-trade, counted, with its absorbing states' visited mass (`absorbing_mass_kept`).

#: the values `export.absorbing_no_trade` may take: absent (the vendored export) or `best_action`
ABSORBING_RULES = (None, "best_action")
#: m-22: the lead's ruling the rule runs under (cited in a v1b result's manifest beside the solve's E-422)
ABSORBING_DECISION = "E-444"
#: E-448 (v1c): `export.kept_no_legal` absent (the band kept no-trade, as v1b) or `close` (a funded or paid band with no
#: legal action exported as abandon: the trader closes the account at the close, freeing its seat)
KEPT_NO_LEGAL_RULES = (None, "close")
CLOSE_DECISION = "E-448"
#: the phases whose no-legal bands `close` exports as abandon (the Combine's menu carries its own abandon)
CLOSE_PHASES = ("funded", "paid")
#: the order the vendored `export_policy` projects its phases in (`state_policy.py` near :1356-1360)
_PHASES = ("combine", "funded", "paid")


@contextlib.contextmanager
def bound_project(fn: Callable):
    """The vendored module's `project` bound to `fn` for the block (restored after, whatever happens), so
    `state_policy.export_policy` runs unchanged with Q-306f's rule; no file is touched (as `bound_cell`)."""
    old = sp.project
    sp.project = fn
    try:
        yield
    finally:
        sp.project = old


def _payout_due(dpo) -> np.ndarray:
    """The states where a payout falls due (the DP offers a payout option at the state's close: `_pp`'s states, or the
    vendored `pay_mask`); none in a Combine table. Refused for a funded table without payout sets to read."""
    due = np.zeros(dpo.nS, bool)
    if hasattr(dpo, "paid"):                                      # a funded table: its payouts
        pp = getattr(dpo, "_pp", None)
        masks = getattr(dpo, "pay_mask", None)
        if pp:
            for _, mi, *_rest in pp:
                due[np.asarray(mi, np.intp)] = True
        elif masks:
            for m in masks:
                due |= np.asarray(m, bool)
        else:
            raise StateSolveRefused("the funded table carries no payout sets to test a no-trade state against")
    return due


def absorbing_states(dpo, band: np.ndarray | None = None) -> np.ndarray:
    """Q-306f: each state from which no-trade sessions never leave its exported band -- the states the exported table,
    which reads only the band, holds at its no-trade leaf for good. The DP's own no-trade transition (`trans[SKIP]`,
    every rung, win and loss alike) read to its fixed point: a state stays in the set while each of its no-trade
    landings is alive, in the same band (`band`: each state's band id, -1 outside the projection's mask; None: every
    state its own band, so only a state the no-trade lands on itself qualifies) and itself in the set, and no payout
    falls due at it (`_payout_due`). A state whose no trade moves it to another band (a request day clearing, a
    winning-day count or payout-line band changing) or pays out is not absorbing; one whose no trade only settles it
    within its band (the close moving its floor inside the band) is. Refused where the DP carries no no-trade action
    or no no-trade transition: the test would not be exact."""
    a = _skip_index(dpo)
    tr = dpo.trans[a] if dpo.trans is not None else None
    if tr is None:
        raise StateSolveRefused("the table's no-trade action has no transition to test for absorption")
    iw, il = np.asarray(tr[0], np.intp), np.asarray(tr[1], np.intp)
    n = dpo.nS
    bid = np.arange(n) if band is None else np.asarray(band, np.int64)
    if bid.shape != (n,):
        raise StateSolveRefused("one band id per state")
    # a landing at or past nS is one of the DP's terminal slots (dead, passed, ...: `_DP.DEAD` / `PASS`): never a band
    m = max(n, int(iw.max(initial=0)) + 1, int(il.max(initial=0)) + 1)
    alive = np.zeros(m, bool)
    alive[:n] = np.asarray(dpo.alive, bool)
    bid_x = np.full(m, -1, np.int64)
    bid_x[:n] = bid
    inside = np.ones(n, bool)
    for t in (iw, il):                                            # every landing alive and in the state's own band
        inside &= np.all(alive[t] & (bid_x[t] == bid[None, :]), axis=0)
    cur = np.zeros(m, bool)
    cur[:n] = alive[:n] & (bid >= 0) & ~_payout_due(dpo) & inside
    while True:                                                   # the fixed point: landings in the set too
        nxt = cur.copy()
        nxt[:n] &= np.all(cur[iw], axis=0) & np.all(cur[il], axis=0)
        if (nxt == cur).all():
            return cur[:n]
        cur = nxt


def _skip_index(dpo) -> int:
    hit = [i for i, x in enumerate(dpo.actions) if tuple(x) == sp.SKIP]
    if len(hit) != 1:
        raise StateSolveRefused("the table offers no single no-trade action (SKIP)")
    return hit[0]


def trades_somewhere(dpo, states: np.ndarray) -> np.ndarray:
    """m-23: [actions, states] -- whether each action trades at some rung at each state by the DP's own bracket (its
    `traded`: alive, a positive count and legal, at any rung); abandon acts (True), no trade never does. An action
    that trades at no rung at a state is a no trade under another name there: it ties no trade exactly."""
    states = np.asarray(states, np.intp)
    n_r = int(getattr(dpo, "nR", 0) or len(dpo._spec.shares))
    out = np.zeros((len(dpo.actions), states.size), bool)
    for a, (r, R) in enumerate(dpo.actions):
        if (float(r), float(R)) == sp.SKIP:
            continue
        if (float(r), float(R)) == sp.ABANDON:
            out[a] = True
            continue
        for k in range(n_r):
            out[a] |= np.asarray(dpo.bracket(float(r), float(R), k)["traded"], bool)[states]
    return out


def best_non_skip(dpo, states: np.ndarray, traded: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Q-306f: at each of `states`, the DP's best action other than no trade by its own day-0 values
    (`action_values`), chosen as the vendored day step chooses (`_day_values_ruled`): within `tie_break_tol` of the
    best the tie key's first (`_tie_key`), abandon exactly where nothing beats it. m-23: an action that trades at no
    rung at a state (`trades_somewhere`, or `traded` given for these states) is excluded there, as no trade is.
    Returns (the action index, -1 where no non-skip action is legal and trades; the value matrix [actions, states],
    -inf where excluded)."""
    states = np.asarray(states, np.intp)
    vals = action_values(dpo, states)
    vals[_skip_index(dpo)] = -np.inf
    tr = trades_somewhere(dpo, states) if traded is None else np.asarray(traded, bool)
    if tr.shape != vals.shape:
        raise StateSolveRefused("one traded flag per action and state")
    vals = np.where(tr, vals, -np.inf)
    best = vals.max(axis=0)
    legal = np.isfinite(best)
    if dpo.tie_break_tol is None:
        arg = vals.argmax(axis=0)
    else:
        pref = dpo._tie_key()[:, None]
        tied = np.isfinite(vals) & (vals >= best[None, :] - float(dpo.tie_break_tol) - EPS)
        least = np.where(tied, pref, np.inf).min(axis=0)
        arg = np.where(tied & (pref == least[None, :]), vals, -np.inf).argmax(axis=0)
        ab = dpo.abandon_action
        if ab is not None:
            arg = np.where(np.isfinite(vals[ab]) & (vals[ab] >= best - EPS), ab, arg)
    return np.where(legal, arg, -1).astype(np.int64), vals


def _cell_keys(dpo, balance_band: float, cushion_band: float, phases_mask, extra, split_start: bool):
    """The vendored `project`'s band of every state (its own arithmetic, `state_policy.py` near :1231-1236)."""
    mask = dpo.alive if phases_mask is None else (dpo.alive & phases_mask)
    bb = np.floor(dpo.B / balance_band) * balance_band
    if split_start:
        bb = np.where((dpo.B > EPS) & (bb == 0.0), sp.START_SPLIT, bb)
    cb = np.minimum(np.floor(dpo.cushion / cushion_band) * cushion_band, dpo.rules.mll)
    return mask, bb, cb, [np.asarray(v, float) for _, v in extra]


def _band_ids(mask: np.ndarray, bb: np.ndarray, cb: np.ndarray, ex: Sequence[np.ndarray]) -> np.ndarray:
    """Each state's band (the vendored `project`'s key) as an id, -1 outside the projection's mask."""
    cols = np.column_stack([bb, cb, *ex])[mask]
    out = np.full(mask.size, -1, np.int64)
    if cols.size:
        out[mask] = np.unique(cols, axis=0, return_inverse=True)[1].reshape(-1)
    return out


#: m-20: the give-up's two references and their parts (each a max and a visited-mass-weighted sum, per phase)
GIVE_UP_PARTS = ("vs_skip_loss", "vs_skip_gain", "vs_best_loss", "vs_best_gain")


def absorbing_project(tally: dict[str, dict], close_no_legal: bool = False) -> Callable:
    """Q-306f: the vendored `project` (run first, unchanged), then each no-trade band it returns (`idle`) read against
    the rule (the section's comment): every state of the band absorbing (`absorbing_states`) -- replaced by the
    visitation-weighted mode of its states' best non-skip actions (`best_non_skip`, an action trading at no rung
    excluded, m-23; by state count where the chain never visited the band, as the vendored projection's own day-0
    fill), its share that mode's; a band with no legal, trading non-skip action anywhere kept (`kept_no_legal`); a band
    only partly absorbing kept and counted (`mixed`); a band with no absorbing state untouched (`not_absorbing`); the
    visited mass at the absorbing states of the bands kept (`absorbing_mass_kept`); each no-trade band's class
    (`classes`, keyed as the projection keys it).

    Beside each replacement (m-20), at each of its states where the exported action is legal and trades: the value it
    gives up against the DP's day-0 no-trade value (`vs_skip`: no trade's less its) and against the state's own best
    non-skip action (`vs_best`: that action's less its), each split into its losses (the positive part) and its gains
    (the negative part, as a positive number) -- each part's largest and its visited-mass-weighted sum, the mean that
    sum over the replaced states' visited mass (NaN where none was visited); the states where it is not legal
    (`illegal_states`) or legal but trading at no rung (`no_rung_states`) -- where the walk rescales or stands aside;
    and, in the Combine, the states where it is worth less than abandon (`worse_than_abandon_states`, their mass). The
    reference is the DP's day-0 value, which assumes the account acts as the DP would on later days -- a value the
    stationary table cannot realise; no gate reads these figures. `tally` collects each phase's counts (in the
    vendored export's order). E-448 (`close_no_legal`, v1c's `export.kept_no_legal: close`): a funded or paid
    `kept_no_legal` band is exported as the abandon cell (negative risk: the vendored tree's abandon leaf) and counted
    (`closed`); its mass is then not kept."""
    orig = sp.project

    def fn(dpo, vis, balance_band, cushion_band, *, phases_mask=None, extra=(), split_start=False, pol0=None):
        out, skip_mass, idle = orig(dpo, vis, balance_band, cushion_band, phases_mask=phases_mask, extra=extra,
                                    split_start=split_start, pol0=pol0)
        phase = _PHASES[len(tally)]
        t: dict[str, Any] = {"no_trade_bands": len(idle), "replaced": 0, "kept_no_legal": 0, "closed": 0, "mixed": 0,
                             "not_absorbing": 0, "visited_mass": 0.0, "illegal_states": 0, "no_rung_states": 0,
                             "worse_than_abandon_states": 0, "worse_than_abandon_mass": 0.0,
                             "absorbing_mass_kept": 0.0, "replaced_keys": [], "classes": {}}
        for x in GIVE_UP_PARTS:
            t[f"{x}_max"], t[f"{x}_wsum"], t[f"{x}_mean_visited"] = float("nan"), 0.0, float("nan")
        tally[phase] = t
        if not idle:
            return out, skip_mass, idle
        a_skip = _skip_index(dpo)
        a_ab = dpo.abandon_action
        mask, bb, cb, ex = _cell_keys(dpo, balance_band, cushion_band, phases_mask, extra, split_start)
        ab_state = absorbing_states(dpo, _band_ids(mask, bb, cb, ex))
        seen = mask & (vis.sum(axis=1) > 0)
        flips = set(getattr(dpo, "flip_actions", ()) or ())
        idle = set(idle)
        cands: list[tuple[tuple, np.ndarray]] = []
        for key in sorted(idle):                              # pass 1: each band's class by absorption
            cell = mask & (bb == key[0]) & (cb == key[1])
            for e, v in zip(ex, key[2:]):
                cell &= e == v
            states = np.flatnonzero(cell)
            if not states.size:
                raise StateSolveRefused(f"the {phase} band {key} holds no state (the projection's arithmetic moved)")
            ab = ab_state[states]
            if not ab.any():
                t["not_absorbing"] += 1
                t["classes"][key] = "not_absorbing"
            elif not ab.all():
                t["mixed"] += 1
                t["classes"][key] = "mixed"
                t["absorbing_mass_kept"] += float(vis[states[ab]].sum())
            else:
                cands.append((key, states))
        if not cands:
            return out, skip_mass, idle
        union = np.concatenate([st for _, st in cands])       # m-23: the bracket read once over the candidates
        trd_u = trades_somewhere(dpo, union)
        parts: dict[str, list] = {x: [] for x in GIVE_UP_PARTS}
        weights = []
        off = 0
        for key, states in cands:                             # pass 2: the replacement and its figures
            trd = trd_u[:, off:off + states.size]
            off += states.size
            arg, vals = best_non_skip(dpo, states, trd)
            ok = arg >= 0
            if not ok.any():
                t["kept_no_legal"] += 1
                t["classes"][key] = "kept_no_legal"
                if close_no_legal and phase in CLOSE_PHASES:  # E-448: the trader closes the account here
                    out[key] = (sp.ABANDON[0], sp.ABANDON[1], 1.0, "strategy")
                    idle.discard(key)
                    t["closed"] += 1
                else:
                    t["absorbing_mass_kept"] += float(vis[states].sum())
                continue
            w = vis[states].sum(axis=1)
            if not (bool(seen[states].any()) and float(w[ok].sum()) > 0.0):
                w = np.ones(states.size)                      # no visit where a non-skip action is legal: by count
            tot = np.bincount(arg[ok], weights=w[ok], minlength=len(dpo.actions))
            a = int(np.argmax(tot))
            if a == a_skip or not tot[a] > 0.0:
                raise StateSolveRefused(f"the {phase} band {key}: no non-skip action carries weight")
            r, R = dpo.actions[a]
            src = "flip" if a in flips else ("collect" if R == sp.COLLECT_R else "strategy")
            share = float(tot[a] / tot.sum()) if tot.sum() > 0 else 0.0
            out[key] = (r, R, share, src)
            idle.discard(key)
            t["replaced"] += 1
            t["classes"][key] = "replaced"
            t["replaced_keys"].append([float(x) for x in key] + [action_label(dpo, a)])
            raw = action_values(dpo, states)                  # the DP's own values, no trade and abandon included
            va = vals[a]
            leg = np.isfinite(va)
            t["illegal_states"] += int((~np.isfinite(raw[a])).sum())
            t["no_rung_states"] += int((np.isfinite(raw[a]) & ~trd[a]).sum())
            g_skip = (raw[a_skip] - va)[leg]
            g_best = (vals.max(axis=0) - va)[leg]
            for x, g in (("vs_skip_loss", g_skip), ("vs_skip_gain", -g_skip), ("vs_best_loss", g_best),
                         ("vs_best_gain", -g_best)):
                parts[x].append(np.maximum(g, 0.0))
            wv = (vis[states].sum(axis=1))[leg]
            weights.append(wv)
            if a_ab is not None and a != a_ab:                # m-20: the Combine's states worth less than abandon
                worse = (np.isfinite(raw[a_ab]) & (raw[a_ab] > va + EPS))[leg]
                t["worse_than_abandon_states"] += int(worse.sum())
                t["worse_than_abandon_mass"] += float(wv[worse].sum())
        if weights:
            w = np.concatenate(weights)
            t["visited_mass"] = float(w.sum())
            for x in GIVE_UP_PARTS:
                g = np.concatenate(parts[x])
                if g.size:
                    t[f"{x}_max"], t[f"{x}_wsum"] = float(g.max()), float((g * w).sum())
                    t[f"{x}_mean_visited"] = (t[f"{x}_wsum"] / t["visited_mass"] if t["visited_mass"] > 0
                                              else float("nan"))
        return out, skip_mass, idle

    return fn


def absorbing_columns(info: Mapping[str, Any]) -> dict[str, Any]:
    """Q-306f: the dp row's columns for the absorbing rule's counts (none without the rule: the row as before) --
    summed over the phases; m-20's give-up parts (`absorbing_project`): each one's largest over the phases and its
    mean over the phases' replaced states' visited mass; the Combine's states worse than abandon and their mass."""
    t = info.get("absorbing")
    if t is None:
        return {}
    ph = list(t.values())
    out = {f"absorbing_{k}": int(sum(x[k] for x in ph))
           for k in ("no_trade_bands", "replaced", "kept_no_legal", "closed", "mixed", "not_absorbing",
                     "illegal_states", "no_rung_states", "worse_than_abandon_states")}
    w = sum(x["visited_mass"] for x in ph)
    for part in GIVE_UP_PARTS:
        mx = [x[f"{part}_max"] for x in ph if x[f"{part}_max"] == x[f"{part}_max"]]
        out[f"absorbing_{part}_max"] = max(mx) if mx else float("nan")
        out[f"absorbing_{part}_mean_visited"] = (sum(x[f"{part}_wsum"] for x in ph) / w if w > 0 else float("nan"))
    out["absorbing_worse_than_abandon_mass"] = float(sum(x["worse_than_abandon_mass"] for x in ph))
    out["absorbing_mass_kept"] = float(sum(x["absorbing_mass_kept"] for x in ph))
    out["absorbing_by_phase"] = json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("replaced_keys", "classes")}
                                            for k, v in t.items()}, sort_keys=True)
    return out


# ------------------------------------------------------------------------------------------------ convergence checks


def policy_view(objs) -> dict[str, dict[str, Any]]:
    """A table's day-0 policy (the one `export_policy` exports) at the states its forward pass visits, with the mass it
    spends there (the visitation summed over actions) and each state's coordinates -- light enough to keep while a check
    table is solved. Per phase ('combine', 'funded')."""
    f, fsol, ff, c, csol, cf = objs
    out: dict[str, dict[str, Any]] = {}
    for phase, dpo, sol, fw in (("combine", c, csol, cf), ("funded", f, fsol, ff)):
        mass = fw["visitation"].sum(axis=1)
        s = np.flatnonzero((mass > 0) & dpo.alive)
        coords = {"B": dpo.B[s].copy(), "P": dpo.P[s].copy()}
        if phase == "combine":
            coords["K"] = np.asarray(dpo.K)[s].copy()
        else:
            coords.update(wd=dpo.wd[s].copy(), Q=dpo.Q[s].copy(), paid=dpo.paid[s].copy(), ref=dpo.ref[s].copy())
        acts = np.array([dpo.actions[int(a)] for a in sol.policy[0][s]], float).reshape(-1, 2)
        out[phase] = {"coords": coords, "actions": acts, "mass": mass[s].copy(), "states": int(s.size),
                      "payout": None if phase == "combine" else sol.payout[0][s].copy()}
    return out


def map_states(dpo, phase: str, coords: Mapping[str, np.ndarray]) -> np.ndarray:
    """The index in table `dpo` of each state given by `coords` (another table's states: the same balance, peak, class,
    winning days, flag, payout reference), refused unless every one exists there exactly (a $50 state on the $25 grid,
    or the same grid)."""
    if phase == "combine":
        idx = np.asarray(dpo.index(coords["B"], coords["P"], coords["K"]), np.int64)
        ok = (np.abs(dpo.B[idx] - coords["B"]) < EPS) & (np.abs(dpo.P[idx] - coords["P"]) < EPS) & \
             (np.asarray(dpo.K)[idx] == coords["K"])
    else:
        paid = np.asarray(coords["paid"], bool)
        idx = np.zeros(paid.shape[0], np.int64)
        u, p = ~paid, paid
        idx[u] = dpo.index_unpaid(coords["B"][u], coords["P"][u], coords["wd"][u], coords["Q"][u])
        idx[p] = dpo.index_paid(coords["B"][p], coords["ref"][p], coords["wd"][p], coords["Q"][p])
        ok = (np.abs(dpo.B[idx] - coords["B"]) < EPS) & (dpo.wd[idx] == coords["wd"]) & (dpo.Q[idx] == coords["Q"]) & \
             (dpo.paid[idx] == paid)
        ok &= np.where(paid, np.abs(np.where(paid, dpo.ref[idx], 0.0) - np.where(paid, coords["ref"], 0.0)) < EPS,
                       np.abs(dpo.P[idx] - coords["P"]) < EPS)
    if not np.all(ok):
        raise StateSolveRefused(f"{int((~ok).sum())} {phase} state(s) have no exact counterpart in the check table")
    return idx


def policy_agreement(view: Mapping[str, Mapping[str, Any]], objs) -> dict[str, dict[str, float]]:
    """The convergence checks' measure (the note's 2.1): per phase, the share of the main table's visited mass at whose
    states the check table's day-0 policy takes the same action (risk and R); the funded phase's payout choice beside."""
    f, fsol, ff, c, csol, cf = objs
    out = {}
    for phase, dpo, sol in (("combine", c, csol), ("funded", f, fsol)):
        v = view[phase]
        idx = map_states(dpo, phase, v["coords"])
        acts = np.array([dpo.actions[int(a)] for a in sol.policy[0][idx]], float).reshape(-1, 2)
        same = np.all(np.abs(acts - v["actions"]) < 1e-9, axis=1)
        m = v["mass"]
        tot = float(m.sum())
        row = {"agree_share": float((m * same).sum() / tot) if tot > 0 else float("nan"), "visited_mass": tot,
               "states": int(v["states"])}
        if v["payout"] is not None:
            row["payout_agree_share"] = (float((m * (sol.payout[0][idx] == v["payout"])).sum() / tot) if tot > 0
                                         else float("nan"))
        out[phase] = row
    return out


# ------------------------------------------------------------------------------------------------ readouts


def action_values(dpo, states: np.ndarray) -> np.ndarray:
    """Every action's value at `states` on day 0 (from the solve's day-0 close values), -inf where not offered."""
    ext, daily = dpo._ext0, dpo._daily0
    ext_stay = None if dpo.stay is None else np.take(ext, dpo.stay)
    out = np.empty((len(dpo.actions), len(states)))
    for a in range(len(dpo.actions)):
        v = dpo._action_value(a, ext, ext_stay, daily)[states]
        if dpo.allowed is not None:
            v = np.where(dpo.allowed[a, states], v, -np.inf)
        out[a] = v
    return out


def action_label(dpo, a: int) -> str:
    r, R = dpo.actions[a]
    if (r, R) == sp.SKIP:
        return "skip"
    if (r, R) == sp.ABANDON:
        return "abandon"
    risk = "room" if dpo.is_room_sized(r) else f"{r:g}"
    return f"collect {risk}" if R == sp.COLLECT_R else f"{risk} {R:g}R"


def readout(prob: Problem, objs) -> list[dict]:
    """The note's 2.5, the five choices, per state band (the export's bands): per band, the day-0 policy's most common
    action by state count, the visitation share of each action class, and (choices 1 and 3) every action's value at
    the band's most visited state. Choice 4 is the payout set's split at the band's eligible states."""
    f, fsol, ff, c, csol, cf = objs
    ex = prob.cfg["export"]
    bb, cb = float(ex["balance_band"]), float(ex["cushion_band"])
    rows = []

    def bands(dpo, mask, choice, vis, extra=None):
        bal = np.floor(dpo.B / bb) * bb
        cus = np.minimum(np.floor(dpo.cushion / cb) * cb, dpo.rules.mll)
        keys = sorted({(float(x), float(y)) for x, y in zip(bal[mask], cus[mask])})
        pol0 = (csol if dpo is c else fsol).policy[0]
        for key in keys:
            cell = mask & (bal == key[0]) & (cus == key[1])
            idx = np.flatnonzero(cell)
            w = vis[idx].sum(axis=0)
            mode = int(np.bincount(pol0[idx].astype(np.int64), minlength=len(dpo.actions)).argmax())
            row = {"section": "readout", "choice": choice, "balance_band": key[0], "cushion_band": key[1],
                   "states": int(len(idx)), "visited_mass": float(w.sum()), "policy_day0_mode": action_label(dpo, mode)}
            if w.sum() > 0:
                for a in np.flatnonzero(w):
                    row[f"share:{action_label(dpo, int(a))}"] = float(w[a] / w.sum())
            if extra is not None:
                row.update(extra(idx))
            rows.append(row)

    def values_at(dpo, vis):
        def fn(idx):
            s = idx[int(np.argmax(vis[idx].sum(axis=1)))]
            v = action_values(dpo, np.array([s]))[:, 0]
            return {f"value:{action_label(dpo, a)}": float(v[a]) for a in range(len(dpo.actions)) if np.isfinite(v[a])}
        return fn

    ask = float(prob.cfg["comparisons"]["s3"])
    low = c.alive & (c.cushion < ask + 1e-9)
    bands(c, low, "1_combine_low_room", cf["visitation"], values_at(c, cf["visitation"]))
    unpaid = f.alive & ~f.paid
    opening = unpaid & (np.abs(f.B) < EPS) & (f.wd == 0) & (f.Q == 0) & (f.P < EPS)
    bands(f, unpaid & ~opening, "2_funded_after_opening", ff["visitation"])
    bands(f, opening, "3_first_funded_trade", ff["visitation"], values_at(f, ff["visitation"]))
    el = f.eligible
    pay0 = fsol.payout[0]
    if el.any():
        bal = np.floor(f.B / bb) * bb
        for key in sorted(set(float(x) for x in bal[el])):
            idx = np.flatnonzero(el & (bal == key))
            cnt = np.bincount(pay0[idx].astype(np.int64), minlength=3)
            rows.append({"section": "readout", "choice": "4_payout", "balance_band": key, "states": int(len(idx)),
                         **{f"share:{PAYOUT_CODES[j]}": float(cnt[j] / len(idx)) for j in range(3)}})
    bands(f, f.alive & f.paid, "5_paid", ff["visitation"])
    return rows


def purchases_per(cycle_days: float, window: int, accounts: int) -> dict[str, float]:
    """Ruling (e): Combine purchases per `window` sessions -- one purchase an attempt, an attempt `cycle_days` slot-days
    long (the chain's E[slot-days], D-329), per slot and over `accounts` slots."""
    per = float(window) / float(cycle_days) if cycle_days > 0 else float("nan")
    return {"purchases_per_window_per_slot": per, "purchases_per_window_all": per * int(accounts),
            "window_sessions": int(window)}


# ------------------------------------------------------------------------------------------------ comparison rows


def _first(dpo, r: float, R: float) -> int:
    for a, (ar, aR) in enumerate(dpo.actions):
        if abs(ar - r) < 1e-9 and abs(aR - R) < 1e-9:
            return a
    raise StateSolveRefused(f"no action ({r:g}, {R:g}) in the menu")


def fixed_problem(base: Problem, *, ask: float, w: tuple[float, float, float], opening: float, after: float,
                  close_it: bool, name: str) -> Problem:
    """A fixed policy in the same model (the note's 2.5 comparison rows): the Combine asks `ask` at w[0] where the room
    carries it, elsewhere the room-sized ask at w[0] (the current design's room cut) or, `close_it`, abandon; the funded
    opening (the start balance, no winning day, no request, the peak at the start) asks `opening` at w[1], every other
    funded and paid state `after` at w[2], each where the room carries it and elsewhere the room-sized ask at its w;
    the payout the base's (elig, max). The trade dollars are realised by the same sizing, costs and room cap."""
    ov = base.ov
    rv = base.combine_menu.rungs
    sent = float(ov.room_sized_sentinel)
    cm = sp.Menu(risks=(float(ask), sent), rrs=(float(w[0]),), skip=False, step=base.combine_menu.step, rungs=rv,
                 min_rr=min(1.0, float(w[0])), abandon=True)
    rrs = tuple(sorted({float(w[1]), float(w[2])}))
    fm = sp.Menu(risks=tuple(sorted({float(opening), float(after), sent})), rrs=rrs, skip=False,
                 step=base.funded_menu.step, rungs=rv, min_rr=min(1.0, min(rrs)), abandon=False)

    def forced(dpo, phase):
        legal = dpo.allowed
        out = np.zeros((len(dpo.actions), dpo.nS), bool)
        if phase == "combine":
            a_ask, a_room = _first(dpo, ask, w[0]), _first(dpo, sent, w[0])
            a_alt = next(i for i, x in enumerate(dpo.actions) if x == sp.ABANDON) if close_it else a_room
            ok = legal[a_ask]
            out[a_ask] = ok
            out[a_alt] = ~ok
            return out
        start = ~dpo.paid & (np.abs(dpo.B) < EPS) & (dpo.wd == 0) & (dpo.Q == 0) & (dpo.P < EPS)
        for mask, risk, rr in ((start, opening, w[1]), (~start, after, w[2])):
            a, a_room = _first(dpo, risk, rr), _first(dpo, sent, rr)
            ok = legal[a] & mask
            out[a] |= ok
            out[a_room] |= mask & ~ok
        return out

    return replace(base, combine_menu=cm, funded_menu=fm, payout_mode="elig_max", forced=forced, name=name,
                   combine_kw={}, funded_kw={"balance_cap": base.funded_kw["balance_cap"]})


def comparisons(base: Problem, lam: float) -> list[dict]:
    """The model's comparison rows at the table's lambda*: the four S2 archetypes at the current design's ask, "close
    it" (the current design with abandon wherever its ask does not fit), and the table's own menus under the fixed
    payout controls elig and lock -- each its chain's p_pass, days, cash, the rate per slot-day and purchases."""
    cc = base.cfg["comparisons"]
    probs = []
    for name, w in cc["archetypes"].items():
        probs.append(fixed_problem(base, ask=float(cc["s3"]), w=tuple(float(x) for x in w),
                                   opening=float(cc["funded_opening_risk"]), after=float(cc["funded_after_risk"]),
                                   close_it=False, name=f"archetype_{name}"))
    w = tuple(float(x) for x in cc["archetypes"][cc["current_design"]])
    probs.append(fixed_problem(base, ask=float(cc["s3"]), w=w, opening=float(cc["funded_opening_risk"]),
                               after=float(cc["funded_after_risk"]), close_it=True, name="close_it"))
    probs.append(replace(base, payout_mode="elig_max", name="control_elig"))
    probs.append(replace(base, payout_mode="lock_max", name="control_lock"))
    rows = []
    for p in probs:
        f, fsol, ff, c, csol, cf = run_cell(p, lam, tie_break=False)
        cash, days, rate = dp.cycle_rate(p.rules, ff, cf)
        rows.append({"section": "comparison", "policy": p.name, "slot_rent": lam, "p_pass": cf["p_pass"],
                     "p_abandon_combine": cf.get("p_abandon", 0.0), "combine_mean_days": cf["mean_days"],
                     "xfa_mean_cash": ff["mean_cash"], "xfa_mean_days": ff["mean_days"], "xfa_p_paid": ff["p_paid"],
                     "cycle_cash": cash, "cycle_slot_days": days, "rate": rate,
                     **purchases_per(days, int(cc["sessions_window"]), int(cc["accounts"]))})
        del f, fsol, ff, c, csol, cf
    return rows


# ------------------------------------------------------------------------------------------------ the inputs


def fills_stop_extra(cfg: Mapping[str, Any]) -> float:
    """The stop side's extra slippage in ticks: the config's key of the config's fills profile
    (`vendor/stage2/config/fills.yaml`), read, never typed."""
    fills = yaml.safe_load((VENDOR_STAGE2 / "config" / "fills.yaml").read_text(encoding="utf-8"))
    c = cfg["costs"]
    return float(fills["profiles"][str(c["fills_profile"])][str(c["stop_extra_key"])])


def spec_from_inputs(raw: Mapping[str, Any], cfg: Mapping[str, Any]) -> RungSpec:
    """A `RungSpec` from `state_solve_inputs.load_inputs`' dict: costs per tier (cents to dollars a micro on a target
    exit; the stop side adds the fills profile's stop slippage at the rung's scaled tick value -- Q-306b, E-433: the
    rung's `tick_scales`, Q-304's s, as Q-304's race prices a slippage's ticks at its scaled tick)."""
    from extended.state_solve_inputs import COMBINE_TIER, tiers_of

    tv = float(cfg["rungs"]["tick_value"])
    scales = tuple(float(s) for s in raw["tick_scales"])
    if len(scales) != len(raw["stop_ticks"]):
        raise StateSolveRefused("one tick scale per rung (state_solve_inputs.load_inputs)")
    slip = fills_stop_extra(cfg)

    def cost(cents: float, k: int) -> Cost:
        return Cost(float(cents) / 100.0, float(cents) / 100.0 + slip * tv * scales[k])

    tiers = tiers_of(cfg)
    fc = tuple(sorted((float(k), int(v)) for k, v in cfg["rungs"]["funded_caps"].items()))
    return RungSpec(stop_ticks=tuple(int(s) for s in raw["stop_ticks"]), shares=tuple(raw["shares"]), tick_value=tv,
                    combine_cap=int(cfg["rungs"]["combine_cap_micros"]), funded_caps=fc,
                    rrs=tuple(float(r) for r in raw["rrs"]),
                    combine_costs=tuple(cost(c, k) for k, c in enumerate(raw["cost_cents"][COMBINE_TIER])),
                    funded_costs=tuple(tuple(cost(c, k) for k, c in enumerate(raw["cost_cents"][t]))
                                       for t, _ in tiers[1:]),
                    availability=tuple(raw["availability"]), tick_scales=scales)


__all__ = ["Overrides", "NEUTRAL", "Cost", "RungSpec", "vendored_rungs", "lottery", "n_room", "BracketOutcomes",
           "StateCombineDP", "StateFundedDP", "ActiveCombineDP", "ActiveFundedDP", "check_room_cap", "check_allowance",
           "combine_menu", "funded_menu", "Problem", "problem", "neutral_problem", "run_cell", "bound_cell", "solve_rent",
           "oracles", "export", "action_values", "readout", "policy_view", "map_states", "policy_agreement",
           "purchases_per", "fixed_problem", "comparisons", "spec_from_inputs", "RoomCapViolation", "StateSolveRefused",
           "config", "ABSORBING_RULES", "ABSORBING_DECISION", "KEPT_NO_LEGAL_RULES", "CLOSE_DECISION", "CLOSE_PHASES", "bound_project", "absorbing_states", "trades_somewhere",
           "GIVE_UP_PARTS", "best_non_skip", "absorbing_project", "absorbing_columns"]

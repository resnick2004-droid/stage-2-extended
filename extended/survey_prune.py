"""Q-247 item 3 (E-339 (4), E-333): F-13's **zero-edge ceiling prune** -- a design skipped before its campaign only when
an exact bound proves it cannot pass the survey's `not_paid_within_B` floor, whatever the coin draws.

    from extended import survey_prune as PR
    rep = PR.reach_report(trade_dates, dates, starts, per_trade=S2 * S3, target=rules.profit_target, window=W)
    why = PR.prune_reason(rep, bound, sessions_left)   # a reason, or None: the design is read as before

**The bound** (every step an inequality the engine cannot break; no heuristic, no reading of an outcome):
1. **A payout needs a pass.** A unit is paid within the window only if some evaluation of its path passes the Combine
   within it (a funded account, and so every payout, exists only after a pass; `wave42.bankroll_states`:
   `not_paid_within_B` is 1 unless `first_payout_days <= W`, W = `wave42.W`, 126 sessions).
2. **A pass needs the target.** An evaluation passes only when its balance gain reaches the Combine's profit target
   (`rules.profit_target`, the verified `combine_profit_target`; the vendored `lockstep` passes at
   `B >= max(profit_target, best_day / frac) - EPS`, EPS 1e-9) -- the consistency rule only raises the bar.
3. **No Combine trade gains more than S2 x S3 dollars.** Every Combine trade is sized by the registered
   `TierSizedDraw` at the design's Combine risk S3 (`survey_runner.job_args`: `combine_risk` S3, `combine_rr` S2; the
   policy's combine leaf, `policy_for`): contracts = floor(S3 / risk a micro) capped (`sizing.size_trade`, rounded
   down), so the realised risk is at most S3; its outcome is at most the state's R, S2, in R units (the race's target;
   the need-aware exit closes at or below it, D-306; D-368's stretch is the funded account's only); costs and fees only
   lower it. So one trade's gain is at most S2 x S3.
4. **An evaluation takes only the table's trades, once each, in its own window.** Every trade an account books is a
   row of the design's route table (`survey_screen`'s S-I3: the schedule bounds every unit), and the walk reads block
   days forward from the start (`three_way_baseline`: block day = start + historical day). So the trades any one
   account of a start's path can book by session W are among the table's trades dated in the start's first W + 1
   sessions (one more than the window: a margin, never a cut).
Hence, for a start s complete at W (its sessions left at least W, the limit's E_W), if (the table's trades in
[s, s + W]) x S2 x S3 is below the target less a dollar (`MARGIN`, far above the engine's EPS), no account of any of
its paths passes within W, so no unit of s is paid within W and its `not_paid_within_B` is exactly 1. When this holds
for **every** start complete at W of the protocol read, the limit's point estimate (the mean over E_W, pooled over
seeds) is exactly 1.0, which fails the ceiling whenever W42-R2's bound is below 1 -- `survey.not_paid_floor`, applied
before ranking (and on the screen reading for the promotion), refuses the design. **A design is pruned only then**:
every complete start proven, at least one complete start, and the bound below 1 (a bound at or above 1, a vacuous
limit, prunes nothing).

**What a prune changes, declared** (F-13 section 6): a pruned design is a refused cell of its role (`prune: <reason>`,
counted by the ledger and the variants rows, its measures not read), like a design the gate refuses; so it never enters
the surrogate, where the reference run would have entered its reading. The search path may differ from a run without
the prune; the prune is a declared rule of the search, not an identity-preserving saving. It never reaches the plateau,
the re-read, the promotion or a finalist (`survey.PRUNE_ROLES`: the survey and the rounds only).

Pure arithmetic: numpy-free; reads no bar, no outcome, no file.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

TASK = "Q-247"
#: a dollar below the target: far above the engine's EPS (1e-9), so a float rounding never prunes a design at the edge
MARGIN = 1.0


class PruneRefused(ValueError):
    """An input the bound cannot be computed on: a defect, never a prune."""


@dataclass(frozen=True)
class ReachReport:
    """A design's bound on the protocol's starts (the module docstring): the window W, the target, S2 x S3, and for each
    start the protocol reads its date and the table's trades in its first W + 1 sessions (the survey keeps those
    complete at W by its own sessions-left count, `prune_reason`)."""

    window: int
    target: float
    per_trade: float
    starts: tuple[str, ...]
    trades: tuple[int, ...]

    @property
    def reach(self) -> tuple[float, ...]:
        return tuple(float(n) * float(self.per_trade) for n in self.trades)


def reach_report(trade_dates: Sequence[str], dates: Sequence[str], starts: Sequence[tuple[int, int]], *,
                 per_trade: float, target: float, window: int) -> ReachReport:
    """The bound's inputs: `trade_dates` the table's trades' dates; `dates` the world's sessions (increasing);
    `starts` the index into `dates` of each start the protocol reads, in order."""
    d = [str(x) for x in dates]
    if d != sorted(set(d)):
        raise PruneRefused("the sessions are increasing dates")
    if not (isinstance(window, int) and not isinstance(window, bool) and window > 0):
        raise PruneRefused(f"the window is a whole number of sessions above zero, got {window!r}")
    if not (float(per_trade) > 0 and float(target) > 0):
        raise PruneRefused(f"S2 x S3 and the target are above zero, got {per_trade!r}, {target!r}")
    pos = {x: i for i, x in enumerate(d)}
    idx = []
    for t in trade_dates:
        if str(t) not in pos:
            raise PruneRefused(f"a trade dated {t} is not a session of the world")
        idx.append(pos[str(t)])
    idx.sort()
    keep_s, keep_n = [], []
    for i in starts:
        i = int(i)
        if not 0 <= i < len(d):
            raise PruneRefused(f"a start index {i} is not a session of the world")
        lo, hi = i, min(i + window, len(d) - 1)             # [s, s + W]: W + 1 sessions, one more than the window
        keep_s.append(d[i])
        keep_n.append(bisect_right(idx, hi) - bisect_left(idx, lo))
    return ReachReport(int(window), float(target), float(per_trade), tuple(keep_s), tuple(keep_n))


def prune_reason(rep: ReachReport, bound: float, sessions_left: Sequence[int], direction: str = "<=") -> str | None:
    """The prune's reason, or None (the module docstring): every start complete at W (`sessions_left`, the survey's
    own count for each of the report's starts, at least W) proven short of the target, at least one such start, and
    `not_paid_within_B`'s ceiling below 1."""
    if not isinstance(rep, ReachReport):
        raise PruneRefused(f"a prune reads a survey_prune.ReachReport, got {type(rep).__name__}")
    if direction != "<=":
        raise PruneRefused(f"not_paid_within_B is a ceiling (<=), got {direction!r}")
    if len(sessions_left) != len(rep.starts):
        raise PruneRefused("one sessions-left count a start of the report")
    keep = [k for k, left in enumerate(sessions_left) if int(left) >= rep.window]      # E_W, the limit's own units
    if not float(bound) < 1.0 or not keep:
        return None
    reach = rep.reach
    line = float(rep.target) - MARGIN
    if max(reach[k] for k in keep) >= line:
        return None
    worst = max(keep, key=lambda k: reach[k])
    return (f"no pass is possible within {rep.window} sessions from any of the {len(keep)} complete starts: the "
            f"most trades in a start's window is {rep.trades[worst]} ({rep.starts[worst]}), each at most S2 x S3 = "
            f"{rep.per_trade:.6g}, short of the target {rep.target:.6g}; not_paid_within_B is 1.0 exactly, above its "
            f"ceiling {float(bound):.6g}")


def check_report(rep: Any, window: int) -> None:
    """A runner's report on increasing starts, one whole count each, at the limit's window (a defect otherwise, never a
    prune)."""
    if not isinstance(rep, ReachReport):
        raise PruneRefused(f"the runner's prune report is a survey_prune.ReachReport, got {type(rep).__name__}")
    if len(rep.trades) != len(rep.starts) or any(int(n) < 0 for n in rep.trades) or not rep.starts:
        raise PruneRefused("the prune report holds one whole count a start, on at least one start")
    if list(rep.starts) != sorted(set(rep.starts)):
        raise PruneRefused("the prune report's starts are increasing dates")
    if int(rep.window) != int(window):
        raise PruneRefused(f"the prune report's window is {rep.window}, the limit's {window}")


def per_trade(design: Mapping[str, Any]) -> float:
    """S2 x S3 of a survey design (its one R and its Combine dollar risk)."""
    def one(k: str) -> float:
        v = design.get(k)
        v = v[0] if isinstance(v, (tuple, list)) and len(v) == 1 else v
        x = float(v)
        if not x > 0:
            raise PruneRefused(f"{k} is above zero, got {v!r}")
        return x
    return one("S2") * one("S3")


__all__ = ["TASK", "MARGIN", "PruneRefused", "ReachReport", "reach_report", "prune_reason", "check_report",
           "per_trade"]

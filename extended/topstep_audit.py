"""Q-237 step (b) (E-319 (2)(b)): the vectorised Topstep path's lane-for-lane comparison with TB, and **the standing
sampled TB audit** every run on the fast path carries.

    from extended import topstep_audit as TA
    au = TA.Audit(sample_seed=S.issue(<the run's declared audit role>), sample_part=<its part>, share=0.01,
                  min_lanes=<declared>)
    out = au.run(blocks, args, facts, start, seed_indices, horizon, seed=..., part=..., history=..., ...)
    ...
    au.close()                       # refuses (AuditRefused) if fewer lanes were audited than declared

**The audit** (`Audit.run`): the fast path (`extended/topstep_fast.py`) runs every lane; a declared share of the
lanes, chosen by a uniform of the run's own audit role (`three_way_keys.seed_key(seed, "plant", part, history, plant =
start, replicate = seed index)`, the form of H4's audit sample, `extended/h4_audit.sample_uniform`, so a role whose use
is fixed field by field is checked there), is re-run on TB (`extended/three_way_baseline.simulate`, outcome "race",
the same keywords) and compared at tolerance zero (`first_difference`); any difference refuses the run (`AuditRefused`,
naming the lane, the branch of its first difference and both values). The sample's seed must be an issued role seed:
a plain integer is refused, so no literal seed can choose the audited lanes.

**The comparison** (`tb_lane`, `first_difference`): per lane, at tolerance zero (floats equal, NaN equal to NaN) --
every trade the race booked or refused (block day, trade, account, room, P&L, law, exit, the R it was read at, its
fee), every Combine's and funded account's record, the path's totals (`topstep_fast.PATH_FIELDS`), the trades of
every day and the cash series.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

from extended import three_way_journey as J

TASK = "Q-237"


class AuditRefused(RuntimeError):
    """The fast path differs from TB on an audited lane, or the run audited fewer lanes than it declared."""


def _num(v):
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return float(v)
    return v


def tb_lane(path: Any, rows: Sequence[Mapping[str, Any]]) -> dict:
    """TB's lane (its `LockstepPath` and its race log) in the fast path's summary form (`topstep_fast.simulate`'s
    `lanes[j]`)."""
    from extended import topstep_fast as TF2

    c_fields = tuple(TF2._C_FIELDS)
    f_fields = tuple(k for k in TF2._F_FIELDS if k != "credited")
    p = path.path
    tot = {k: _num(getattr(p, k)) for k in TF2.PATH_FIELDS}
    combs = [{k: _num(getattr(c, k)) for k in c_fields} for c in path.combines]
    funds = []
    for a in path.funded:
        d = {k: _num(getattr(a, k)) for k in f_fields}
        d["payout_days"] = tuple(int(x) for x in a.payout_days)
        d["payout_cash"] = tuple(float(x) for x in a.payout_cash)
        funds.append(d)
    trades = sorted((int(r["i"]), int(r["j"]), 0 if r["acct"][0] == "combine" else 1, int(r["acct"][1]),
                     float(r["room"]), float(r["out"]), str(r["law"]), int(r.get("exit", 0) or 0), float(r["R"]),
                     float(r["fee"])) for r in rows)
    return {"cash": np.asarray(p.cash_series, float), "trades_by_day": np.asarray(p.trades_by_day, np.int64),
            "path": tot, "combines": combs, "funded": funds, "trades": trades}


def _eq(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        fa, fb = float(a), float(b)
        return (math.isnan(fa) and math.isnan(fb)) or fa == fb
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b


def first_difference(mine: dict, theirs: dict) -> tuple[str, str] | None:
    """(the branch, a description) of the first difference, or None: the trades first (in block-day order), then the
    accounts, the path's totals, the trades a day, the cash."""
    from extended import topstep_fast as TF2

    c_fields = tuple(TF2._C_FIELDS)
    f_fields = tuple(k for k in TF2._F_FIELDS if k != "credited")
    tm, tt = mine.get("trades", []), theirs["trades"]
    for a, b in zip(tm, tt):
        if len(a) != len(b) or not all(_eq(x, y) for x, y in zip(a, b)):
            return f"trade law {b[6]}" + (f" exit {b[7]}" if b[6] in ("race", "walk", "move") else ""), \
                f"mine {a} theirs {b}"
    if len(tm) != len(tt):
        k = min(len(tm), len(tt))
        nxt = (tt[k] if len(tt) > k else tm[k])
        return "trade set (routing or sizing)", f"mine {len(tm)} rows theirs {len(tt)}; next {nxt}"
    for what, fields in (("combines", c_fields), ("funded", f_fields + ("payout_days", "payout_cash"))):
        if len(mine[what]) != len(theirs[what]):
            return f"{what} count", f"mine {len(mine[what])} theirs {len(theirs[what])}"
        for x, y in zip(mine[what], theirs[what]):
            for k in fields:
                if not _eq(x[k], y[k]):
                    return f"{what}.{k}", f"index {y['index']}: mine {x[k]} theirs {y[k]}"
    for k in TF2.PATH_FIELDS:
        if not _eq(mine["path"][k], theirs["path"][k]):
            return f"path.{k}", f"mine {mine['path'][k]} theirs {theirs['path'][k]}"
    if not np.array_equal(mine["trades_by_day"], theirs["trades_by_day"]):
        return "trades_by_day", ""
    a, b = mine["cash"], theirs["cash"]
    if a.shape != b.shape or not np.array_equal(a, b):
        k = int(np.flatnonzero(a != b)[0]) if a.shape == b.shape else -1
        return "cash", f"day {k}: mine {a[k] if k >= 0 else a.shape} theirs {b[k] if k >= 0 else b.shape}"
    return None


def sample_uniform(seed: Any, part: int, history: int, start: int, seed_index: int) -> float:
    """The audit sample's uniform for unit (start, seed index): the `plant` key of the run's audit role, as H4's audit
    sample draws it (`extended/h4_audit.sample_uniform`); `three_way_keys.seed_key` checks the role's use."""
    from extended import three_way_keys as K

    key = K.seed_key(seed, "plant", part=int(part), history=int(history), plant=int(start),
                     replicate=int(seed_index))
    return float(K.uniforms(key, 1)[0])


@dataclass
class Audit:
    """The standing sampled TB audit of one run on the fast path (E-319 (2)(b)). `sample_seed`: an issued role seed
    (`three_way_seeds.issue`), never a literal; `sample_part`: the part its keys carry; `share`: the declared share of
    lanes re-run on TB; `min_lanes`: the declared least number of lanes audited over the run (`close` refuses
    fewer)."""

    sample_seed: Any
    sample_part: int
    share: float
    min_lanes: int = 1
    audited: int = 0
    calls: int = 0
    tb_seconds: float = 0.0
    fast_seconds: float = 0.0
    units: list = field(default_factory=list)

    def __post_init__(self) -> None:
        from extended import three_way_seeds as S

        if not S.is_issued(self.sample_seed):
            raise AuditRefused("REFUSED: the audit sample's seed is an issued role seed (three_way_seeds.issue), "
                               f"not {type(self.sample_seed).__name__} {int(self.sample_seed)}")
        if not (0.0 < float(self.share) <= 1.0) or int(self.min_lanes) < 1:
            raise AuditRefused("REFUSED: the audit's share is in (0, 1] and its least lane count at least 1")

    def pick(self, start: int, seed_indices: Sequence[int], history: int) -> list[int]:
        """The positions (into `seed_indices`) of the lanes this start audits."""
        return [k for k, c in enumerate(seed_indices)
                if sample_uniform(self.sample_seed, self.sample_part, history, start, int(c)) < float(self.share)]

    def run(self, blocks: Sequence[Any], args: Mapping[str, Any], facts: Mapping[tuple[int, int], Any], start: int,
            seed_indices: Sequence[int], horizon: int, *, seed: Any, part: int, history: int,
            arm: J.ArmSpec = J.ArmSpec(), block_sessions: int | None = None, dates: Any = None,
            calendar: frozenset | None = None, kernel: str = "numba", logic_mutant: str | None = None) -> Any:
        """The fast path on every lane, then TB on the audited ones, compared; refused on any difference."""
        from extended import three_way_baseline as TB
        from extended import topstep_fast as TF2

        self.calls += 1
        ids = [int(c) for c in seed_indices]
        t0 = time.perf_counter()
        fast = TF2.simulate(blocks, args, facts, start, ids, horizon, seed=seed, part=part, history=history, arm=arm,
                            log=True, kernel=kernel, block_sessions=block_sessions, dates=dates, calendar=calendar,
                            logic_mutant=logic_mutant)
        self.fast_seconds += time.perf_counter() - t0
        pick = self.pick(start, ids, history)
        if not pick:
            return fast
        t0 = time.perf_counter()
        rec = TB.simulate(blocks, args, facts, start, [ids[k] for k in pick], horizon, seed=seed, part=part,
                          history=history, block_sessions=len(blocks) if block_sessions is None else block_sessions,
                          dates=dates, arm=arm, outcome="race", keep_paths=True, log=True, calendar=calendar)
        self.tb_seconds += time.perf_counter() - t0
        for k, p, lg in zip(pick, rec.paths, rec.logs):
            d = first_difference(fast.lanes[k], tb_lane(p, lg))
            self.units.append((int(start), ids[k]))
            if d is not None:
                raise AuditRefused(f"REFUSED (the standing TB audit): start {start}, seed index {ids[k]} differs from "
                                   f"TB at {d[0]}: {d[1]}")
            self.audited += 1
        return fast

    def close(self) -> dict:
        if self.audited < int(self.min_lanes):
            raise AuditRefused(f"REFUSED (the standing TB audit): {self.audited} lanes audited, fewer than the "
                               f"declared {self.min_lanes}")
        return {"audited": self.audited, "calls": self.calls, "tb_seconds": round(self.tb_seconds, 3),
                "fast_seconds": round(self.fast_seconds, 3)}


__all__ = ["TASK", "AuditRefused", "tb_lane", "first_difference", "sample_uniform", "Audit"]

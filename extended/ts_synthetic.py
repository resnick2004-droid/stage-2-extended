"""Q-294, Q-296: stand-in inputs for the trigger screen's runner on synthetic bars -- the unit tests' and section 15's
measurement (`scripts/ts_screen.py measure`); never a production input (the production ones are
`ts_runner.production_providers`). Every one is a module-level function, so a worker process receives it by reference
(`ts_pool`).

* `trail_table(bars)`: each lever session's range of the day, trailed over the five prior days (`s1_range.
  trailing_ranges`), every finite day in the population -- causal, simpler than `s1_range.day_table`'s;
* `ceilings`: k*(w) at 0.9 of the k range's top for every lever session (its S1 session's range) and w (so a
  ceiling caps k_2 somewhere);
* `context`: a ten-minute news window around 10:00 CT every day (so a flatten and a refusal occur);
* `caps`: floor 8 and cap 2000 ticks; `fee`: 1.0 dollar a contract; `rank_sessions`: 490.
"""
from __future__ import annotations

from typing import Any, Mapping

import numpy as np
import pandas as pd

from extended import features as F
from extended import s1_range as S1
from extended import triggers as T
from extended import ts_runner as RN
from extended import ts_screen as TSS
from extended import walker as W

TASK = "Q-296"
NEWS = (T.Window(W.slot(10, 0) - 5, W.slot(10, 0) + 5, "news", "synthetic"),)
_SPANS = (("evening", (0, 120)), ("asia", (120, 540)), ("london", (540, 930)), ("ny", (930, 1330)))


def trail_table(bars: pd.DataFrame) -> pd.DataFrame:
    g = F.grid(bars)
    rows = []
    for k, d in enumerate(g.days):
        rec: dict[str, Any] = {"date": d.isoformat() if hasattr(d, "isoformat") else str(d)}
        for s, (a, b) in _SPANS:
            h, l = g.H[k, a:b], g.L[k, a:b]
            rec[f"range_{s}"] = float(np.nanmax(h) - np.nanmin(l)) if np.isfinite(h).any() else float("nan")
        rows.append(rec)
    t = pd.DataFrame(rows)
    for s in RN.SESSIONS:
        t[f"trail_{s}"] = S1.trailing_ranges(t[f"range_{s}"].to_numpy(), np.ones(len(t), bool), trail=5)
        t[f"pop_{s}"] = np.isfinite(t[f"trail_{s}"].to_numpy())
    return t


def context(trig: Any, day: str, i: int) -> T.DayContext:
    return T.DayContext(i, day, windows=NEWS)


def ceilings(data: Any, kr: Mapping[str, tuple[float, float]], table: Any = None) -> dict[tuple[str, float], float]:
    return {(ls, w): 0.9 * kr[s][1] for ls, s in S1.LEVER_SESSIONS.items() if s in kr for w in TSS.WS}


def caps() -> dict[str, int]:
    return {"floor_ticks": 8, "cap_ticks": 2000}


def fee(stop: int) -> float:
    return 1.0


def rank_sessions() -> int:
    return 490


def providers() -> RN.Providers:
    return RN.Providers(trail_table=trail_table, ceilings=ceilings, context=context, caps=caps, fee=fee,
                        rank_sessions=rank_sessions, calendars=F.load_calendars())


__all__ = ["TASK", "NEWS", "trail_table", "context", "ceilings", "caps", "fee", "rank_sessions", "providers"]

"""Q-247's synthetic world for the parallel rounds, the checkpoint and the prune (`extended/survey_parallel.py`,
`extended/survey_prune.py`, their calls in `extended/survey.py`): Q-223's screen-capable runner
(`tests/survey_screen_world.py`) with the two calls a parallel or resumed run needs of a real runner -- `real_path`
(the deferral rebuilt in the survey's process) and `prune_report` (the zero-edge bound's inputs). No bar, no result
file, no held-out day.

**The prune's table**: a design's trades are one per session on every session of the calendar (`TRADES_FULL`), each
at most `PER_TRADE` dollars, against a target of `TARGET` -- far within reach -- except in the **barren region**
(`x < X_BARREN`), whose table holds no trade at all: no start can reach the target, so the bound prunes it (on the
survey and the rounds) whatever the coin. Its planted defect `lie` reports the barren table on the first complete start
only of every design (`x >= X_BARREN` too), so the bound proves one start short while the design is paid there: the
audit (`survey.prune_audit`) must refuse the run.

The seeds here are small literals of these tests' own; none is a declared block.
"""
from __future__ import annotations

import json
from typing import Any, Mapping

import survey_screen_world as SW
import survey_world as W

X_BARREN = 0.25
PER_TRADE = 100.0
TARGET = 3000.0
#: the per-call log of this process (the survey's own: a worker's calls are logged in the worker)
CALLS: list[tuple[str, str]] = []


class Runner(SW.Runner):
    """Q-223's runner with `real_path` and `prune_report` (the module docstring)."""

    def __init__(self, kind: str = "plateau", defect: str | None = None, base_q: float = 0.0, prune: str = "on"):
        super().__init__(kind=kind, defect=defect if defect != "lie" else None, base_q=base_q)
        self.lie = defect == "lie"
        self.prune = prune
        if prune == "off":                                     # no prune offered: the survey takes none
            self.prune_report = None                          # type: ignore[assignment]

    def real_path(self, schedule, protocol, trades_hash):
        from extended import survey_screen as SCR

        design = json.loads(schedule[1])
        if trades_hash != SW.trades_hash(design):
            raise ValueError("the real path's table is not the one the design's arm read")
        full = SW.Runner.__call__(self, schedule, protocol)
        SW.LOG.pop()
        CALLS.append(("real_path", json.dumps(design, sort_keys=True)))
        return dict(full.real_path) if not isinstance(full.real_path, SCR.Deferred) else full.real_path.thunk()

    def prune_report(self, schedule, protocol):
        from extended import survey_prune as PR
        from extended import wave42

        design = json.loads(schedule[1])
        CALLS.append(("prune_report", json.dumps(design, sort_keys=True)))
        stride, off = getattr(protocol, "starts", (1, 0))
        idx = list(range(len(W.STARTS)))[off::stride]
        cal = list(W.CAL)
        at = [cal.index(W.STARTS[i]) for i in idx]
        barren = float(design["x"]) < X_BARREN
        trades = [] if barren else list(cal)
        rep = PR.reach_report(trades, cal, at, per_trade=PER_TRADE, target=TARGET, window=int(wave42.W))
        if self.lie and not barren:                            # the first complete start reported barren
            k = next(i for i, s in enumerate(idx) if W.STARTS_LEFT[s] >= int(wave42.W))
            n = list(rep.trades)
            n[k] = 0
            rep = PR.ReachReport(rep.window, rep.target, rep.per_trade, rep.starts, tuple(n))
        return rep


def make_runner(kind: str = "plateau", defect: str | None = None, base_q: float = 0.0, prune: str = "on") -> Runner:
    return Runner(kind=kind, defect=defect, base_q=base_q, prune=prune)


def parts_of(kind: str = "plateau", *, defect: str | None = None, prune: str = "on") -> dict[str, Any]:
    p = SW.parts_of(kind, defect=None)
    params: dict[str, Any] = {"kind": kind, "prune": prune}
    if defect is not None:
        params["defect"] = defect
    p["runner"] = {"id": "survey_parallel_world:make_runner", "params": params}
    return p


def barren(design: Mapping[str, Any]) -> bool:
    return float(design["x"]) < X_BARREN

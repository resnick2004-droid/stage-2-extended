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

import dataclasses
import json
import multiprocessing
from typing import Any, Mapping

import survey_screen_world as SW
import survey_world as W

X_BARREN = 0.25
PER_TRADE = 100.0
TARGET = 3000.0
#: the per-call log of this process (the survey's own: a worker's calls are logged in the worker)
CALLS: list[tuple[str, str]] = []


class ThreeArg(RuntimeError):
    """Q-263 (the Q-247 fix check's f-1): a refusal shaped as the reader's `HeldOutRefused` -- an `__init__` of three
    arguments passing one message on, so pickle cannot rebuild it."""

    def __init__(self, rule: int, what: str, why: str):
        self.rule = rule
        super().__init__(f"REFUSED (rule {rule}): {what}: {why}")


UNPICKLABLE_TEXT = "a planted held-out guard in the real path"
#: Q-273 (1): the plateau's seeds of `tests/test_survey_parallel.py`'s declaration (the first 16 re-read seeds)
PLATEAU_SEEDS = tuple(W.SPEC["finalists"]["reread_seeds"][:16])
#: Q-273 (1): a worker's exit code when it computes a real path on the plateau's seeds (`plateau_real_dies`)
PLATEAU_REAL_EXIT = 71
PLATEAU_REAL_TEXT = "a real path computed on the plateau's seeds"


class PlateauRealForced(RuntimeError):
    """Q-273 (1): a real path asked for on the plateau's seeds in the survey's own process (`plateau_real_dies`)."""


class Runner(SW.Runner):
    """Q-223's runner with `real_path` and `prune_report` (the module docstring); its planted defect `unpicklable`
    (Q-263, f-1) raises a `ThreeArg` from every real path -- the worker's `real_path` and the serial run's deferral
    (`design_run`'s thunk) alike, so the two runs force the same failure at the same call; `unpicklable_worker` raises
    it only in a worker process (`multiprocessing.parent_process()`), so the only failure the run can meet is one that
    crossed back from a worker. `plateau_real_dies` (Q-273 (1)): a real path asked for on the plateau's seeds kills the
    worker computing it (`PLATEAU_REAL_EXIT`) and raises `PlateauRealForced` in the survey's own process -- so a run
    that completes computed none, ahead or forced."""

    def __init__(self, kind: str = "plateau", defect: str | None = None, base_q: float = 0.0, prune: str = "on"):
        super().__init__(kind=kind, defect=defect if defect not in ("lie", "unpicklable", "unpicklable_worker",
                                                                     "plateau_real_dies") else None, base_q=base_q)
        self.lie = defect == "lie"
        self.plateau_real_dies = defect == "plateau_real_dies"
        self.unpicklable = defect == "unpicklable"
        self.unpicklable_worker = defect == "unpicklable_worker"
        self.prune = prune
        if prune == "off":                                     # no prune offered: the survey takes none
            self.prune_report = None                          # type: ignore[assignment]

    def design_run(self, schedule, protocol):
        out = super().design_run(schedule, protocol)
        if not self.unpicklable:
            return out
        from extended import survey_screen as SCR

        def thunk():
            raise ThreeArg(3, "the real path", UNPICKLABLE_TEXT)

        return dataclasses.replace(out, real_path=SCR.Deferred(thunk))

    def real_path(self, schedule, protocol, trades_hash):
        from extended import survey_screen as SCR

        if self.plateau_real_dies and tuple(protocol.seeds) == PLATEAU_SEEDS:
            # Q-273 (1): none is ever computed for the plateau -- a worker that does leaves at once (a broken pool, the
            # run crashed), the survey's own process raises
            if multiprocessing.parent_process() is not None:
                import os

                os._exit(PLATEAU_REAL_EXIT)
            raise PlateauRealForced(PLATEAU_REAL_TEXT)
        if self.unpicklable or (self.unpicklable_worker and multiprocessing.parent_process() is not None):
            raise ThreeArg(3, "the real path", UNPICKLABLE_TEXT)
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

"""Q-273 (3): the runner part of the stagger test of `extended/survey_parallel.py` (`tests/test_survey_parallel.py`):
its world loaded on first use through a `world` property, as `survey_runner.DesignRunner`'s is -- each load sleeping
`load_s` seconds and writing its interval (pid, start, end, by the wall clock every process reads alike) to a file of
its own under `log`; `table_keys` reads the world first, as a real call would. `fail` makes every load raise (the
refusal path: a load that raises in a worker's initializer is left to its first call). No bar, no seed.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

LOAD_TEXT = "a planted world load refusal"


class LoadRefused(ValueError):
    """The planted refusal of a load (`fail`)."""


class Runner:
    def __init__(self, log: str, load_s: float, fail: bool = False):
        self.log, self.load_s, self.fail, self._world = Path(log), float(load_s), bool(fail), None

    @property
    def world(self):
        if self._world is None:
            t0 = time.time()
            time.sleep(self.load_s)
            t1 = time.time()
            self.log.mkdir(parents=True, exist_ok=True)
            with open(self.log / f"{os.getpid()}-{t0!r}.json", "w", encoding="utf-8") as fh:
                json.dump({"pid": os.getpid(), "start": t0, "end": t1}, fh)
            if self.fail:
                raise LoadRefused(LOAD_TEXT)
            self._world = "w"
        return self._world

    def table_keys(self, schedule, protocol):
        self.world
        return os.getpid()


def make_runner(log: str, load_s: float = 3.0, fail: bool = False) -> Runner:
    return Runner(log, load_s, fail)


def intervals(log: Path) -> list[tuple[int, float, float]]:
    """Every load's (pid, start, end), by start."""
    out = []
    for p in Path(log).glob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append((int(d["pid"]), float(d["start"]), float(d["end"])))
    return sorted(out, key=lambda x: x[1])

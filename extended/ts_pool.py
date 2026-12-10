"""Q-294 (the lead's addition of 2026-12-09, E-333): the trigger screen's process pool -- independent units spread over
`workers` processes, results returned in the units' order, each worker's peak working set recorded.

    from extended import ts_pool as TP
    with TP.Pool(workers, init=make_state, initargs=(...)) as pool:
        out = pool.map(fn, units)          # [fn(state, u) for u in units], in order
    pool.peaks_mb                          # {pid: the process's peak working set, MB}

**Byte identity.** `fn(state, unit)` is a pure function of its state and its unit (every seed comes inside the unit,
by role: `ts_screen.rng(stream, i)`), and the caller reduces the returned list in the units' order, so a run at one
worker and at two gives the same bytes (`tests/test_ts_runner.py`, `tests/test_ts_calibration.py`). At `workers` 1
the units run in this process (no pool, the state built here); above 1, in `spawn` processes whose initializer
builds the state once from `initargs` (each pickled once a worker), with one BLAS thread each.

**What crosses a process:** the state's arguments and the units. A reader's grant never does
(`ts_reader.Grant` refuses to be pickled): a runner hands its workers the bars the door already confined and no grant,
and the workers' sources then refuse any session from 2022-01-03 on (`ts_reader.check_session` with no grant).

**Memory:** `peaks_mb` holds each process's peak working set (`procmem.working_set_mb(peak=True)`, read after every
unit; at one worker, this process's) -- E-320 (4)'s reading for setting the worker count.
"""
from __future__ import annotations

import os
from typing import Any, Callable, Sequence

from extended import procmem as PM

TASK = "Q-294"
_STATE: dict[str, Any] = {}
_THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")


def _init(init: Callable[..., Any] | None, initargs: tuple) -> None:
    for k in _THREADS:
        os.environ[k] = "1"
    _STATE["state"] = init(*initargs) if init is not None else None


def _call(fn: Callable[[Any, Any], Any], unit: Any) -> tuple[Any, float, int]:
    out = fn(_STATE["state"], unit)
    return out, float(PM.working_set_mb(peak=True)), os.getpid()


class Pool:
    """`workers` processes (or this one at 1) holding one state each; `map` keeps the units' order."""

    def __init__(self, workers: int = 1, *, init: Callable[..., Any] | None = None, initargs: tuple = ()):
        if int(workers) < 1:
            raise ValueError("workers must be at least 1")
        self.workers = int(workers)
        self.init, self.initargs = init, tuple(initargs)
        self.peaks_mb: dict[int, float] = {}
        self._ex = None
        self._state: Any = None

    def __enter__(self) -> "Pool":
        if self.workers == 1:
            self._state = self.init(*self.initargs) if self.init is not None else None
        else:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor

            for k in _THREADS:
                os.environ.setdefault(k, "1")
            self._ex = ProcessPoolExecutor(max_workers=self.workers, mp_context=mp.get_context("spawn"),
                                           initializer=_init, initargs=(self.init, self.initargs))
        return self

    def __exit__(self, *exc: Any) -> None:
        if self._ex is not None:
            self._ex.shutdown(wait=True, cancel_futures=True)
            self._ex = None
        self._state = None

    def map(self, fn: Callable[[Any, Any], Any], units: Sequence[Any]) -> list[Any]:
        units = list(units)
        if self.workers == 1:
            out = [fn(self._state, u) for u in units]
            pid = os.getpid()
            self.peaks_mb[pid] = max(self.peaks_mb.get(pid, 0.0), float(PM.working_set_mb(peak=True)))
            return out
        if self._ex is None:
            raise RuntimeError("Pool.map outside its `with` block")
        futs = [self._ex.submit(_call, fn, u) for u in units]
        out = []
        for f in futs:
            r, pk, pid = f.result()
            self.peaks_mb[pid] = max(self.peaks_mb.get(pid, 0.0), pk)
            out.append(r)
        return out

    def peak_mb(self) -> float:
        """The largest peak working set over the pool's processes (NaN before any unit)."""
        return max(self.peaks_mb.values()) if self.peaks_mb else float("nan")


__all__ = ["TASK", "Pool"]

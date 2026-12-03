"""Q-247 items 4, 5 and 8 (E-339 (4), E-320 (4), E-333): F-13's survey **in parallel within a round** and
**checkpointed at each round with resume** -- one wrapper around the runner part, so the survey's own loop (its ledger,
memo, gate, surrogate, proposals and every refusal) runs exactly as serially, in the survey's process, in its order.

    rn = SPL.CachedRunner(inner, part=spec.parts["runner"], fixture=False, workers=n, journal=J)
    rn.prefetch(schedules, protocol, table_gate=..., prune_gate=..., split=True)   # the survey calls it
    rn.checkpoint("round-3")                                                       # the survey calls it

**Why the results cannot move** (the parallel identity, `tests/test_survey_parallel.py`): the runner's calls --
`table_keys`, `prune_report`, `design_run`, `baseline_arms`, the deferred real path (`real_path`) and the reference
`__call__` -- are pure functions of (the schedule, the protocol): every draw is keyed by the coin role, the start and
the seed index (F-13 section 12), never by the process, the order or the time. `prefetch` computes some of them ahead,
in worker processes, and **every call is still made by the survey, in its own order**: a prefetched value is handed
over only when the survey asks for it, so the survey's state, its readings and their order are the serial run's. A
worker's exception is raised at the survey's call, exactly where the serial run raises it; a prefetched value the
survey never asks for is dropped. **The deferred real path stays a deferral in the survey's process**: a worker's
`design_run` returns its deferral as a marker, and the survey's process rebuilds the deferral (`SCR.Deferred`) over
the wrapper's own `real_path` call, so the survey reads the real path only where and when the serial run reads it.
**Its value is computed ahead** (`DESIGN_REAL`): a prefetched `design_run` is computed in its worker together with the
design's real path (`real_path(schedule, protocol, the run's trades hash)`, the same pure function the deferral calls,
on the worker's same preparation), and the real path is handed over only if the survey forces the deferral; were it
left in the survey's process alone, every real path -- two arms, about twice the design arm's cost, forced by the
no-harm floor on most designs -- would run serially there, capping the parallel speed-up near 1.5. A real path never
forced is dropped at the next checkpoint (memory); one forced after that is computed in the survey's process, the
same value. A runner with `design_run` but no `real_path` takes no worker (refused).

**The worker count** (E-320 (4); `worker_count`): min(the cores less two, floor((the free memory less a 2 GB margin) /
the measured peak a worker)), at least one; an unmeasured job at most 2. The count changes no byte (the identity); it
is printed to the run's log (`survey-parallel:`), never written into a result or its manifest.

**The checkpoint and resume** (`Journal`): every call's value is appended to a journal outside the checkout
(`<runs>/survey_checkpoints/<declaration sha256>/`), in the order the survey consumed it, each record length-prefixed
with its own sha256; the file is flushed at each record and synced at each round's end (`checkpoint`). A resumed run
(`survey.run_survey`, under `RESUME_ENV` set to the declaration's sha256) re-runs the survey from its start, serving
every call from the journal **in order** -- a call whose key is not the journal's next refuses (`ParallelRefused`: the
run diverged) -- until the journal ends, then computes on and appends. So a run killed mid-round and resumed gives the
uninterrupted run's bytes (`tests/test_survey_parallel.py` kills one). The header binds the run: the declaration's
sha256, the commit, the entry script's sha256, the spec's digest, every seed, the protocol's sha256, the parts' and
engine's bindings, the run's name and folder and its once-line; a resume refuses any difference (`resume_problems`).
A torn last record (a kill inside a write) is cut before the run appends. A run that raised (a refusal, a defect)
wrote its failure record and is never resumed (`survey.check_once` refuses it); only a run killed before any output
was written can be.

**What the journal does not bound**: it lies outside the checkout, beside the once-record, at the once-record's trust
(its records' sha256s detect damage, not a deliberate rewrite); the resumed run prints `survey-resume:` and appends a
resume line to the once-log, so a resume is visible on record.
"""
from __future__ import annotations

import dataclasses
import functools
import hashlib
import io
import json
import math
import os
import pickle
import struct
import zlib
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

TASK = "Q-247"
#: the entry script's two switches, read from the environment (the invocation is fixed: `survey.invocation_problems`)
WORKERS_ENV = "S2X_SURVEY_WORKERS"
RESUME_ENV = "S2X_SURVEY_RESUME"
#: the checkpoints' folder, beside the once-record (outside every checkout)
CHECKPOINTS = "survey_checkpoints"
HEADER = "header.json"
JOURNAL = "journal.bin"
PROGRESS = "progress.json"
MAGIC = b"S2XJ"
#: E-320 (4): the memory left to the machine, and the unmeasured job's limit
MARGIN_GB = 2.0
UNMEASURED_WORKERS = 2
#: the calls a worker may make (`prefetch`), and the calls the journal records
WORKER_CALLS = ("table_keys", "prune_report", "design_run", "baseline_arms", "__call__")
JOURNALED = WORKER_CALLS + ("real_path",)
#: a worker's design run with its real path computed ahead (the module docstring); never a survey call, never journaled
DESIGN_REAL = "design_run+real_path"


class ParallelRefused(RuntimeError):
    """A parallel or resumed run this module cannot stand behind (a defect: the run stops)."""


# ------------------------------------------------------------------------------------------------ the worker count


def worker_count(peak_gb: float | None, available_gb: float | None, cores: int | None) -> int:
    """E-320 (4): min(cores - 2, floor((available - MARGIN_GB) / peak)), at least one; unmeasured (no peak) at most
    `UNMEASURED_WORKERS`; unreadable memory or cores, one."""
    if cores is None or available_gb is None or not math.isfinite(float(available_gb)):
        return 1
    by_cores = max(1, int(cores) - 2)
    if peak_gb is None:
        return max(1, min(UNMEASURED_WORKERS, by_cores))
    if not (math.isfinite(float(peak_gb)) and float(peak_gb) > 0):
        raise ParallelRefused(f"a measured peak is a positive number of GB, got {peak_gb!r}")
    by_mem = int(math.floor((float(available_gb) - MARGIN_GB) / float(peak_gb)))
    return max(1, min(by_cores, by_mem))


def workers_from_env(env: Mapping[str, str] | None = None) -> int:
    """The worker count the lead set for this run (`WORKERS_ENV`; default one, the serial run)."""
    env = os.environ if env is None else env
    v = env.get(WORKERS_ENV, "1")
    try:
        n = int(v)
    except ValueError as e:
        raise ParallelRefused(f"{WORKERS_ENV} is a whole number of workers, got {v!r}") from e
    if n < 1:
        raise ParallelRefused(f"{WORKERS_ENV} is at least one, got {n}")
    return n


# ------------------------------------------------------------------------------------------------ the keys


def _plain(x: Any) -> Any:
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {"__dc__": type(x).__qualname__, **{f.name: _plain(getattr(x, f.name)) for f in dataclasses.fields(x)}}
    if isinstance(x, Mapping):
        return {str(k): _plain(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    return repr(x)


def call_key(method: str, *args: Any) -> str:
    """A call's key: the method and its arguments (the schedule, the protocol) in canonical JSON, hashed."""
    if method not in JOURNALED:
        raise ParallelRefused(f"{method!r} is not a journaled call {JOURNALED}")
    blob = json.dumps([method, _plain(list(args))], sort_keys=True, separators=(",", ":"), default=repr)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


class _RealRef:
    """A worker's `design_run` deferral, handed back as a marker (the module docstring)."""

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _RealRef)

    def __hash__(self) -> int:
        return 0


REAL_REF = _RealRef()


def _strip(method: str, value: Any) -> Any:
    """A run's value (`design_run`, or the reference call) with its deferred real path as `REAL_REF` (a deferral holds
    the runner: never pickled, never journaled)."""
    if method not in ("design_run", "__call__"):
        return value
    from extended import survey_screen as SCR

    if isinstance(getattr(value, "real_path", None), SCR.Deferred):
        return dataclasses.replace(value, real_path=REAL_REF)
    return value


# ------------------------------------------------------------------------------------------------ the worker


_WORKER: dict[str, Any] = {}


#: a worker's exit code when the survey's process is gone (`_watch_parent`)
ORPHANED = 70


def _watch_parent() -> None:
    """A worker leaves as soon as the survey's process is gone (killed, crashed, `os._exit`): a daemon thread waits on
    the parent's process sentinel and exits the worker. Without it, Windows keeps a spawned worker alive, idle on its
    call queue, after its parent dies -- each one holding its own world (the pilot's peak a worker), the memory a
    resumed run needs, and any pipe its parent's caller reads (a caller waiting on it never returns)."""
    import multiprocessing as mp
    import threading
    from multiprocessing.connection import wait

    par = mp.parent_process()
    if par is None:
        return

    def run() -> None:
        wait([par.sentinel])
        os._exit(ORPHANED)

    threading.Thread(target=run, daemon=True, name="s2x-survey-parent-watch").start()


def _init(part: Mapping[str, Any], fixture: bool) -> None:
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(k, "1")
    _watch_parent()
    from extended import survey as SV

    _WORKER["runner"] = SV.build_part(dict(part), fixture=bool(fixture))


def _work(calls: Sequence[tuple[str, tuple]]) -> list[tuple[str, Any]]:
    """In a worker: each (method, args) on the worker's runner, in order; ("ok", value) or ("err", exception)."""
    rn = _WORKER["runner"]
    out = []
    for method, args in calls:
        if method == DESIGN_REAL:
            out.append(_design_real(rn, args))
            continue
        if method not in WORKER_CALLS:
            raise ParallelRefused(f"a worker makes only {WORKER_CALLS} and {DESIGN_REAL!r}, not {method!r}")
        try:
            out.append(("ok", _strip(method, getattr(rn, method)(*args))))
        except Exception as e:                              # noqa: BLE001 -- raised at the survey's own call
            out.append(("err", e))
    return out


def _design_real(rn: Any, args: tuple) -> tuple[str, Any]:
    """`DESIGN_REAL` in a worker: ("ok", (the design run stripped, (status, its real path))) or ("err", exception) of
    the design run; the real path's own exception is its status, raised only where the survey forces it."""
    try:
        run = rn.design_run(*args)
    except Exception as e:                                  # noqa: BLE001 -- raised at the survey's own call
        return ("err", e)
    try:
        real: tuple[str, Any] = ("ok", rn.real_path(*args, run.trades_hash))
    except Exception as e:                                  # noqa: BLE001 -- raised where the deferral is forced
        real = ("err", e)
    return ("ok", (_strip("design_run", run), real))


# ------------------------------------------------------------------------------------------------ the journal


def header_of(**fields: Any) -> dict[str, Any]:
    """The checkpoint's header: the run's binding fields (the module docstring), as plain JSON values."""
    return json.loads(json.dumps(_plain(fields), sort_keys=True, default=repr))


def resume_problems(saved: Mapping[str, Any], now: Mapping[str, Any]) -> list[str]:
    """Every field of the run's binding the saved header and the resumed run do not share (a change of commit, spec,
    seed, protocol, parts, name or folder): refused when any."""
    out = []
    for k in sorted(set(saved) | set(now)):
        if k == "once_line":
            continue                                        # the resumed run reads the saved one (checked apart)
        if saved.get(k, "<absent>") != now.get(k, "<absent>"):
            out.append(f"{k}: saved {saved.get(k, '<absent>')!r}, now {now.get(k, '<absent>')!r}")
    return out


class Journal:
    """The append-only journal of one run (the module docstring): `create` before the first cell, `open` to resume."""

    def __init__(self, folder: Path, header: Mapping[str, Any], records: list[tuple[str, str, bytes]],
                 length: int) -> None:
        self.folder, self.header = Path(folder), dict(header)
        self._replay = records                              # (key, method, payload) not yet consumed, in order
        self._at = 0
        self.history: list[dict[str, Any]] = []
        self.replayed = 0
        self.appended = 0
        self._fh = open(self.folder / JOURNAL, "r+b")
        self._fh.truncate(length)                           # a torn last record is cut before anything is appended
        self._fh.seek(length)

    @classmethod
    def create(cls, folder: Path | str, header: Mapping[str, Any]) -> "Journal":
        folder = Path(folder)
        if os.path.lexists(folder):
            raise ParallelRefused(f"REFUSED: a checkpoint of this run exists at {folder}: a run is resumed, never "
                                  "begun again over its checkpoint")
        folder.mkdir(parents=True)
        (folder / HEADER).write_text(json.dumps(dict(header), sort_keys=True, indent=1), encoding="utf-8")
        (folder / JOURNAL).write_bytes(b"")
        return cls(folder, header, [], 0)

    @classmethod
    def open(cls, folder: Path | str) -> "Journal":
        folder = Path(folder)
        if not (folder / HEADER).is_file() or not (folder / JOURNAL).is_file():
            raise ParallelRefused(f"REFUSED: no checkpoint to resume at {folder}")
        header = json.loads((folder / HEADER).read_text(encoding="utf-8"))
        records, length = read_records((folder / JOURNAL).read_bytes())
        return cls(folder, header, records, length)

    @property
    def records(self) -> int:
        """The records the journal held when opened (replayed first on a resume)."""
        return len(self._replay)

    @property
    def replaying(self) -> bool:
        return self._at < len(self._replay)

    def pending_keys(self) -> set[str]:
        return {k for k, _, _ in self._replay[self._at:]}

    def take(self, key: str, method: str) -> tuple[bool, Any]:
        """The next replayed value when the journal has one: refused unless its key is this call's (the run diverged
        from its journal otherwise)."""
        if not self.replaying:
            return False, None
        k, m, payload = self._replay[self._at]
        if k != key or m != method:
            raise ParallelRefused(f"REFUSED: the resumed run's call {method} ({key[:12]}) is not the journal's next "
                                  f"({m}, {k[:12]}) at record {self._at}: the run diverged from its checkpoint")
        self._at += 1
        self.replayed += 1
        return True, pickle.loads(zlib.decompress(payload))

    def append(self, key: str, method: str, value: Any) -> None:
        payload = zlib.compress(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL), 1)
        body = json.dumps([key, method]).encode("utf-8")
        rec = struct.pack(">I", len(body)) + body + struct.pack(">Q", len(payload)) + payload
        self._fh.write(MAGIC + struct.pack(">Q", len(rec)) + hashlib.sha256(rec).digest() + rec)
        self._fh.flush()
        self.appended += 1

    def checkpoint(self, label: str) -> None:
        """A round's end: the journal synced to disk, and the progress noted (beside, never read to resume)."""
        self._fh.flush()
        os.fsync(self._fh.fileno())
        self.history.append({"label": str(label), "records": self._at + self.appended})
        tmp = self.folder / (PROGRESS + ".tmp")
        tmp.write_text(json.dumps({"label": str(label), "records": self._at + self.appended,
                                   "history": self.history}), encoding="utf-8")
        os.replace(tmp, self.folder / PROGRESS)

    def close(self) -> None:
        try:
            self._fh.flush()
            os.fsync(self._fh.fileno())
        finally:
            self._fh.close()


def read_records(data: bytes) -> tuple[list[tuple[str, str, bytes]], int]:
    """The journal's complete records in order and the length they span; a torn or damaged tail is not a record."""
    out, at, n = [], 0, len(data)
    while at + 4 + 8 + 32 <= n:
        if data[at:at + 4] != MAGIC:
            break
        (size,) = struct.unpack(">Q", data[at + 4:at + 12])
        digest = data[at + 12:at + 44]
        rec = data[at + 44:at + 44 + size]
        if len(rec) != size or hashlib.sha256(rec).digest() != digest:
            break
        (bl,) = struct.unpack(">I", rec[:4])
        key, method = json.loads(rec[4:4 + bl].decode("utf-8"))
        (pl,) = struct.unpack(">Q", rec[4 + bl:12 + bl])
        out.append((str(key), str(method), rec[12 + bl:12 + bl + pl]))
        at += 44 + size
    return out, at


# ------------------------------------------------------------------------------------------------ the wrapper


class CachedRunner:
    """The runner part, wrapped (the module docstring): the inner runner's capabilities, and only those, each call
    served in the survey's order -- from the journal when resuming, from a worker's prefetched value, or computed
    here -- and journaled."""

    def __init__(self, inner: Any, *, part: Mapping[str, Any] | None = None, fixture: bool = False, workers: int = 1,
                 journal: Journal | None = None, checkpointed: bool = False) -> None:
        if workers < 1:
            raise ParallelRefused(f"at least one worker, got {workers}")
        if workers > 1 and part is None:
            raise ParallelRefused("a worker builds its runner from the declared part: give the part")
        if (workers > 1 or checkpointed or journal is not None) and callable(getattr(inner, "design_run", None)) \
                and not callable(getattr(inner, "real_path", None)):
            raise ParallelRefused("REFUSED: the runner defers its real path (design_run) but offers no real_path: its "
                                  "deferral can neither leave a worker nor be journaled; run it serially, unchecked")
        self.inner, self.part, self.fixture, self.workers, self.journal = inner, part, bool(fixture), int(workers), \
            journal
        self._pending: dict[str, Any] = {}
        self._ahead: set[str] = set()                       # real paths computed ahead, not yet asked for
        self._consumed_keys: set[str] = set()
        self._pool: Any = None
        self.counts = {"computed": 0, "prefetched": 0, "replayed": 0, "dropped": 0, "real_ahead": 0}
        for m in ("table_keys", "prune_report", "design_run", "baseline_arms"):
            if callable(getattr(inner, m, None)):
                setattr(self, m, functools.partial(self._call, m))
        if callable(getattr(inner, "stress_news", None)):
            self.stress_news = inner.stress_news
        for name in ("evaluator", "audit_spec", "coin_role"):
            if hasattr(inner, name):
                setattr(self, name, getattr(inner, name))

    def __call__(self, schedule: Any, protocol: Any) -> Any:
        return self._call("__call__", schedule, protocol)

    # -- one call, in the survey's order
    def _call(self, method: str, *args: Any) -> Any:
        """One call: the journal's next record when resuming (its key must be this call's), else a worker's prefetched
        value, else computed here; a value not replayed is appended to the journal. A worker's exception is raised
        here, at the survey's own call, as the serial run raises it."""
        key = call_key(method, *args)
        self._consumed_keys.add(key)
        if self.journal is not None:
            have, value = self.journal.take(key, method)
            if have:
                self.counts["replayed"] += 1
                self._pending.pop(key, None)
                return self._served(method, args, value)
        if key in self._pending:
            got = self._pending.pop(key)
            self._ahead.discard(key)
            if isinstance(got, _Both):
                status, value, real = got.result()
                if status == "ok" and real is not None:
                    rk = call_key("real_path", *args, value.trades_hash)
                    self._pending[rk] = real
                    self._ahead.add(rk)
            else:
                status, value = got.result() if isinstance(got, _First) else got
            if status == "err":
                raise value
            self.counts["prefetched"] += 1
            if method == "real_path":
                self.counts["real_ahead"] += 1
        elif method == "real_path":
            value = self.inner.real_path(*args)
            self.counts["computed"] += 1
        else:
            value = _strip(method, (self.inner if method == "__call__" else getattr(self.inner, method))(*args))
            self.counts["computed"] += 1
        if self.journal is not None:
            self.journal.append(key, method, value)
        return self._served(method, args, value)

    def _served(self, method: str, args: tuple, value: Any) -> Any:
        if method in ("design_run", "__call__") and getattr(value, "real_path", None) == REAL_REF:
            from extended import survey_screen as SCR

            schedule, protocol = args
            h = value.trades_hash
            return dataclasses.replace(value, real_path=SCR.Deferred(
                lambda: self._call("real_path", schedule, protocol, h)))
        return value

    # -- ahead, in workers
    def prefetch(self, schedules: Sequence[Any], protocol: Any, *, table_gate: Callable[[Any], Any] | None = None,
                 prune_gate: Callable[[Any], Any] | None = None, split: bool = True) -> None:
        """Compute ahead, in the workers, what the survey will ask for these designs on this protocol: their table
        reports and prune reports (when the runner offers them), then -- for those neither gate refuses -- their runs
        (`design_run` when `split`, else the reference call), and the protocol's baseline arms. Changes nothing the
        survey reads (the module docstring)."""
        if self.workers <= 1 or not schedules:
            return
        known = set(self._pending) | (self.journal.pending_keys() if self.journal is not None else set())
        if not split:
            table_gate = prune_gate = None                  # the reference path reads no table report ahead
        uniq, seen = [], set()
        for s in schedules:
            k = call_key("design_run" if split else "__call__", s, protocol)
            if k in seen:
                continue
            seen.add(k)
            uniq.append(s)
        first = []
        if table_gate is not None and callable(getattr(self.inner, "table_keys", None)):
            for s in uniq:
                calls = [("table_keys", (s, protocol))]
                if prune_gate is not None and callable(getattr(self.inner, "prune_report", None)):
                    calls.append(("prune_report", (s, protocol)))
                calls = [c for c in calls if call_key(c[0], *c[1]) not in known]
                if calls:
                    first.append((s, calls))
        got = self._map([c for _, c in first])
        for (s, calls), res in zip(first, got):
            for (m, a), r in zip(calls, res):
                self._pending[call_key(m, *a)] = r
        run = []
        for s in uniq:
            tk, pk = call_key("table_keys", s, protocol), call_key("prune_report", s, protocol)
            if table_gate is not None and tk in self._pending:
                st, rep = self._pending[tk]
                if st == "err" or table_gate(rep):
                    continue
            if prune_gate is not None and pk in self._pending:
                st, rep = self._pending[pk]
                if st == "err" or prune_gate(rep):
                    continue
            m = "design_run" if split else "__call__"
            if call_key(m, s, protocol) not in known:
                run.append((m, (s, protocol)))
        ahead = split and callable(getattr(self.inner, "real_path", None))
        if split and callable(getattr(self.inner, "baseline_arms", None)):
            bk = call_key("baseline_arms", protocol)
            if bk not in known and bk not in self._consumed_keys:
                run.insert(0, ("baseline_arms", (protocol,)))
        futs = self._submit([[(DESIGN_REAL, a) if ahead and m == "design_run" else (m, a)] for m, a in run])
        for (m, a), f in zip(run, futs):
            self._pending[call_key(m, *a)] = _Both(f) if ahead and m == "design_run" else _First(f)

    def _pool_(self) -> Any:
        if self._pool is None:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor

            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
                os.environ.setdefault(k, "1")
            self._pool = ProcessPoolExecutor(max_workers=self.workers, mp_context=mp.get_context("spawn"),
                                             initializer=_init, initargs=(dict(self.part), self.fixture))
        return self._pool

    def _submit(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> list[Any]:
        pool = self._pool_()
        return [pool.submit(_work, list(b)) for b in batches]

    def _map(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> list[list[tuple[str, Any]]]:
        return [f.result() for f in self._submit(batches)]

    def checkpoint(self, label: str) -> None:
        """A round's end (the survey calls it): the real paths computed ahead and never asked for dropped (memory), and
        the journal synced."""
        for k in self._ahead:
            if self._pending.pop(k, None) is not None:
                self.counts["dropped"] += 1
        self._ahead.clear()
        if self.journal is not None:
            self.journal.checkpoint(label)

    def close(self) -> None:
        if self._pool is not None:
            self._pool.shutdown(wait=True, cancel_futures=True)
            self._pool = None
        self.counts["dropped"] += len(self._pending)
        self._pending.clear()
        if self.journal is not None:
            self.journal.close()


class _First:
    """A prefetched call's future: its batch holds one call, whose (status, value) it gives."""

    def __init__(self, fut: Any) -> None:
        self._f = fut

    def result(self) -> tuple[str, Any]:
        return self._f.result()[0]


class _Both:
    """A prefetched `DESIGN_REAL`'s future: (status, the design run, (status, its real path) or None)."""

    def __init__(self, fut: Any) -> None:
        self._f = fut

    def result(self) -> tuple[str, Any, Any]:
        status, value = self._f.result()[0]
        if status != "ok":
            return status, value, None
        run, real = value
        return status, run, real


__all__ = ["TASK", "WORKERS_ENV", "RESUME_ENV", "CHECKPOINTS", "HEADER", "JOURNAL", "MARGIN_GB", "UNMEASURED_WORKERS",
           "WORKER_CALLS", "JOURNALED", "DESIGN_REAL", "ParallelRefused", "worker_count", "workers_from_env", "call_key",
           "REAL_REF", "header_of", "resume_problems", "Journal", "read_records", "CachedRunner"]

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
same value. A runner with `design_run` but no `real_path` takes no worker (refused). **Not on a role that never
reaches the floor** (Q-273 (1), E-365's lever 1): the survey's prefetch for the plateau (`survey.NO_FLOOR_ROLES`) asks
`real_ahead=False`, and its designs' runs are computed without their real paths -- the plateau reads the design arm's
composite and limits only, so those real paths were computed and dropped; nothing the survey reads changes.

**Staggered world loads** (Q-273 (3)): a worker's peak memory is its world load's transient (the pilot's `world`
call), well above what it holds afterwards. Each worker loads its runner's world in its initializer under one lock
shared by the pool (`_init`'s `gate`), so no two loads' transients overlap; a load that raises there is left to the
worker's first call, which raises it where the serial run would (a refusal, never a crash). **The survey's own
process too** (Q-273 part 2, the red team's B-1): once the pool exists, its runner's world, loaded lazily at its first
call computed here (a forced real path, an f-2 serial call, `stress_news`), is loaded under the same lock
(`CachedRunner._own_world`), so its transient never overlaps a worker's. `worker_count_staggered` reads a count from
the steady memory a worker plus one transient -- **exploratory**: E-320 (4)'s `worker_count`, on the measured peak,
stays the count of record until a decision row adopts another.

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

**A dead worker is a crash, never a refusal** (the lead's ruling on the Q-247 fix round): a worker process that dies
(the pool broken, `BrokenProcessPool`) or runs out of memory (a worker's `MemoryError`) raises `WorkerCrashed` at the
survey's call -- a `BaseException`, so no `except Exception` of the survey turns it into a refused cell, and
`survey.run_survey` writes neither its ended marker nor a failure record: the run is resumable, exactly as when the
survey's own process dies, and its once-record is not spent. A refusal the survey itself decides (a gate, a check, a
defect, a `MemoryError` of the survey's own process) still spends the run.

**A worker's refusal reaches the survey as a refusal** (the Q-247 fix check's f-1): a worker's exception, and its
value, cross back to the survey's process by pickle; one that cannot round-trip (an exception whose `__init__` takes
more than its message, as the reader's `HeldOutRefused` and `SupersededRefused` do -- the reader is frozen by W42-R1
and W42-R2, so left as it is -- or a value that will not pickle)
would fail to unpickle in the pool's result thread, break the pool and so read as a crash. So the worker round-trips
every exception through pickle, and pickles every value, before it returns them (`_portable`): one that fails is
returned as a `WorkerRefused` -- an `Exception`, carrying the original's qualified name and message -- raised at the
survey's call, where the serial run raises the original: the run is spent and its failure record written, as serially.

**A crash repeated at one call is the run's own** (f-2): a worker's crash at a call (its `MemoryError`, or the pool
broken while the survey waits on that call) is noted in the checkpoint (`CRASHES`: the call's key and its position in
the journal) before `WorkerCrashed` is raised. A resumed run that reaches the same call at the same position computes
it **in the survey's own process**, never in a worker: a deterministic failure (numpy's `MemoryError` for an absurd
array, a defect) then raises there, as the serial run raises it, and spends the run; a passing memory shortage gives
the call's value, the same bytes (the call is a pure function).

**What the journal does not bound**: it lies outside the checkout, beside the once-record, at the once-record's trust
(its records' sha256s detect damage, not a deliberate rewrite); the resumed run prints `survey-resume:` and appends a
resume line to the once-log, so a resume is visible on record. **What ties a result to it** (the red team's m-3): a
resume writes the replayed prefix's sha256 (`Journal.prefix_sha256`) into its once-log line, its log and the result's
parameters (`resume`); every checkpointed run writes the final journal's sha256 into the result's parameters
(`journal`), its emit mark and its end mark -- so an auditor re-derives a resumed result from the commit and the
journal named by its sha256. **The checkpoint folder is kept until the run's audit** (nothing here removes it).

**One run on a checkpoint** (m-4): `hold` creates `RUNNING` (exclusive: pid, host, start) before a journal is created or
opened -- before a torn tail is cut -- and `Journal.close` releases it at every exit of a live process (finished,
refused, a worker's crash). A hold on record refuses a second opener (`CheckpointHeld`): a live holder is named; a dead
one (a killed run) is reported and **never taken over** -- the lead checks the run is dead and removes the file by
hand, then resumes. **An emit begun is never resumed** (m-5): `survey.run_survey` marks `EMITTING` (exclusive) before it
writes any output, and a resume refuses a checkpoint carrying it or its end mark.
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
#: the red team's m-4: the live run's exclusive hold on its checkpoint (holder pid, host, start)
RUNNING = "running.json"
#: the red team's m-5: written (exclusive) before the outputs are emitted: an emit begun is never resumed
EMITTING = "emitting.json"
PROGRESS = "progress.json"
#: f-2: the calls at which a worker crashed (key, method, journal position), beside the journal
CRASHES = "crashes.json"
MAGIC = b"S2XJ"
#: E-320 (4): the memory left to the machine, and the unmeasured job's limit
MARGIN_GB = 2.0
UNMEASURED_WORKERS = 2
#: Q-273 part 2: how often (seconds) the survey's own process, waiting for the world loads' lock, looks whether any
#: worker is still alive (a lock held by a worker that died is never released: it is not waited on, `_own_world`)
GATE_POLL_S = 2.0
#: the calls a worker may make (`prefetch`), and the calls the journal records
WORKER_CALLS = ("table_keys", "prune_report", "design_run", "baseline_arms", "__call__")
JOURNALED = WORKER_CALLS + ("real_path",)
#: a worker's design run with its real path computed ahead (the module docstring); never a survey call, never journaled
DESIGN_REAL = "design_run+real_path"


class ParallelRefused(RuntimeError):
    """A parallel or resumed run this module cannot stand behind (a defect: the run stops)."""


class CheckpointHeld(ParallelRefused):
    """The red team's m-4: the checkpoint is held (`RUNNING`) -- by a live run, or by a dead one, which is reported
    and never taken over (its holder checked dead and the file removed by hand)."""


def pid_alive(pid: int) -> bool:
    """Whether a process runs (Windows: its exit code STILL_ACTIVE; elsewhere signal 0). A reused pid reads alive:
    the conservative side (a held checkpoint)."""
    if os.name != "nt":
        try:
            os.kill(int(pid), 0)
        except OSError:
            return False
        return True
    import ctypes

    k32 = ctypes.windll.kernel32
    h = k32.OpenProcess(0x1000, False, int(pid))            # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    try:
        code = ctypes.c_ulong()
        return bool(k32.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259
    finally:
        k32.CloseHandle(h)


def hold(folder: Path) -> dict[str, Any]:
    """Take the checkpoint's exclusive hold (`RUNNING`, created `O_EXCL`) before its journal is opened or truncated;
    a hold on record refuses (`CheckpointHeld`): a live holder named, a dead one reported -- never taken over."""
    import socket
    from datetime import datetime, timezone

    p = Path(folder) / RUNNING
    me = {"pid": os.getpid(), "host": socket.gethostname(),
          "start": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0))
    except FileExistsError:
        try:
            got = json.loads(p.read_text(encoding="utf-8"))
            pid = int(got["pid"])
        except Exception as e:                              # noqa: BLE001 -- unreadable: held, reported as such
            raise CheckpointHeld(f"REFUSED: the checkpoint {folder} is held by an unreadable {RUNNING} ({e}): "
                                 "investigated and removed by hand, never taken over") from e
        if pid_alive(pid):
            raise CheckpointHeld(f"REFUSED: the checkpoint {folder} is held by a live run (pid {pid}, "
                                 f"{got.get('host')}, since {got.get('start')}): one run on a checkpoint at a time")
        raise CheckpointHeld(f"REFUSED: the checkpoint {folder} is held by pid {pid} ({got.get('host')}, since "
                             f"{got.get('start')}), not running: a dead holder is reported, never taken over -- "
                             f"check that its run is dead, then remove {p} by hand and resume")
    with os.fdopen(fd, "wb") as fh:
        fh.write(json.dumps(me, sort_keys=True).encode("utf-8"))
        fh.flush()
        os.fsync(fh.fileno())
    return me


def release(folder: Path) -> None:
    """The hold removed, when it is this process's own."""
    p = Path(folder) / RUNNING
    try:
        if int(json.loads(p.read_text(encoding="utf-8"))["pid"]) == os.getpid():
            p.unlink()
    except (OSError, ValueError, KeyError):
        pass


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class WorkerCrashed(BaseException):
    """A worker died or ran out of memory (the module docstring): a resumable crash, never a refusal."""


class WorkerRefused(Exception):
    """A worker's exception or value that cannot round-trip pickle (the module docstring, f-1), carried by its
    qualified name and message: raised at the survey's call, it spends the run as the original would serially."""


def _portable_err(e: BaseException) -> BaseException:
    """`e` when it round-trips pickle as itself, else a `WorkerRefused` naming it (f-1)."""
    try:
        back = pickle.loads(pickle.dumps(e, protocol=pickle.HIGHEST_PROTOCOL))
        if type(back) is type(e) and str(back) == str(e):
            return e
    except Exception:                                       # noqa: BLE001 -- an unpicklable exception is carried
        pass
    return WorkerRefused(f"{type(e).__module__}.{type(e).__qualname__}: {e}")


def _portable(item: tuple[str, Any]) -> tuple[str, Any]:
    """A worker's (status, value) made safe to cross back (f-1): an error through `_portable_err`; a value that will
    not pickle replaced by a `WorkerRefused` error."""
    status, value = item
    if status == "err":
        return "err", _portable_err(value)
    try:
        pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
    except Exception as e:                                  # noqa: BLE001 -- an unpicklable value is a refusal
        return "err", WorkerRefused(f"a worker's value of type {type(value).__module__}.{type(value).__qualname__} "
                                    f"cannot be pickled ({type(e).__name__}: {e})")
    return "ok", value


def _crashed(exc: BaseException) -> WorkerCrashed:
    return WorkerCrashed(f"a survey worker crashed ({type(exc).__name__}: {exc}); the run is resumable, never "
                         f"spent: rerun it with {RESUME_ENV} set to the declaration's sha256")


def _result(fut: Any) -> Any:
    """A worker future's result; a broken pool (a worker died) is `WorkerCrashed`."""
    from concurrent.futures.process import BrokenProcessPool

    try:
        return fut.result()
    except BrokenProcessPool as e:
        raise _crashed(e) from e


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


def worker_count_staggered(peak_gb: float | None, steady_gb: float | None, available_gb: float | None,
                           cores: int | None) -> int:
    """Q-273 (3), **exploratory** (part 2, the red team's B-1: not E-320 (4)'s count, which stays `worker_count` on the
    measured peak until a decision row adopts this one; the pilot prints it beside, labelled so, and projects no T at
    it): a count read on the steady memory a worker (the pilot's: the largest private commit after every call), its
    world loads staggered (`_init`'s gate, and the survey's own process under it: one load's transient at a time) --
    every worker at its steady memory and one of them at most at its peak:
    min(cores - 2, floor((available - MARGIN_GB - (peak - steady)) / steady)), at least one. **The transient bound
    stays a refusal**: one load's peak that does not fit in the free memory less the margin refuses (`ParallelRefused`),
    as does a steady reading above the peak (a mis-measurement). Without a steady reading (or a peak), E-320 (4)'s
    own `worker_count`; unreadable memory or cores, one."""
    if cores is None or available_gb is None or not math.isfinite(float(available_gb)):
        return 1
    if peak_gb is None or steady_gb is None:
        return worker_count(peak_gb, available_gb, cores)
    p, s = float(peak_gb), float(steady_gb)
    if not (math.isfinite(p) and p > 0 and math.isfinite(s) and s > 0):
        raise ParallelRefused(f"a measured peak and steady memory are positive numbers of GB, got {peak_gb!r}, "
                              f"{steady_gb!r}")
    if s > p:
        raise ParallelRefused(f"REFUSED: the steady memory a worker ({s:.3f} GB) is above its peak ({p:.3f} GB): a "
                              "mis-measurement")
    room = float(available_gb) - MARGIN_GB
    if room < p:
        raise ParallelRefused(f"REFUSED (the transient bound): one world load's peak ({p:.3f} GB) does not fit in the "
                              f"free memory less the {MARGIN_GB} GB margin ({room:.3f} GB)")
    by_cores = max(1, int(cores) - 2)
    by_mem = int(math.floor((room - (p - s)) / s))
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


def lazy_world(rn: Any) -> bool:
    """Q-273 (3): whether the runner loads its world on first use and has not yet -- a `world` property on its class
    (read statically: reading the attribute would load it) and no `_world` held."""
    import inspect

    return isinstance(inspect.getattr_static(type(rn), "world", None), property) and \
        getattr(rn, "_world", None) is None


def load_world_staggered(rn: Any, gate: Any) -> bool:
    """Q-273 (3): the runner's world loaded now, under `gate` (one lock shared by the pool: one load's transient at a
    time); True when a load was made here. A load that raises is left to the worker's first call, which loads again
    and raises it at the survey's call, as without the stagger (a refusal stays a refusal, never a broken pool)."""
    if gate is None or not lazy_world(rn):
        return False
    with gate:
        try:
            rn.world
        except Exception:                                   # noqa: BLE001 -- raised again at the first call
            return False
    return True


def _init(part: Mapping[str, Any], fixture: bool, gate: Any = None) -> None:
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(k, "1")
    _watch_parent()
    from extended import survey as SV

    _WORKER["runner"] = SV.build_part(dict(part), fixture=bool(fixture))
    load_world_staggered(_WORKER["runner"], gate)            # Q-273 (3): one transient at a time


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
            out.append(_portable(("ok", _strip(method, getattr(rn, method)(*args)))))
        except Exception as e:                              # noqa: BLE001 -- raised at the survey's own call
            out.append(_portable(("err", e)))
    return out


def _design_real(rn: Any, args: tuple) -> tuple[str, Any]:
    """`DESIGN_REAL` in a worker: ("ok", (the design run stripped, (status, its real path))) or ("err", exception) of
    the design run; the real path's own exception is its status, raised only where the survey forces it."""
    try:
        run = rn.design_run(*args)
    except Exception as e:                                  # noqa: BLE001 -- raised at the survey's own call
        return _portable(("err", e))
    try:
        real: tuple[str, Any] = _portable(("ok", rn.real_path(*args, run.trades_hash)))
    except Exception as e:                                  # noqa: BLE001 -- raised where the deferral is forced
        real = _portable(("err", e))
    return _portable(("ok", (_strip("design_run", run), real)))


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
                 length: int, prefix_sha256: str | None = None) -> None:
        self.folder, self.header = Path(folder), dict(header)
        #: the red team's m-3: the replayed prefix's sha256 (the journal's complete records when opened), or None
        self.prefix_sha256 = prefix_sha256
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
        hold(folder)                                        # m-4: held while this run lives
        (folder / HEADER).write_text(json.dumps(dict(header), sort_keys=True, indent=1), encoding="utf-8")
        (folder / JOURNAL).write_bytes(b"")
        return cls(folder, header, [], 0)

    @classmethod
    def open(cls, folder: Path | str) -> "Journal":
        folder = Path(folder)
        if not (folder / HEADER).is_file() or not (folder / JOURNAL).is_file():
            raise ParallelRefused(f"REFUSED: no checkpoint to resume at {folder}")
        hold(folder)                                        # m-4: before anything is read or truncated
        try:
            header = json.loads((folder / HEADER).read_text(encoding="utf-8"))
            data = (folder / JOURNAL).read_bytes()
            records, length = read_records(data)
            return cls(folder, header, records, length, hashlib.sha256(data[:length]).hexdigest())
        except BaseException:
            release(folder)
            raise

    def sha256(self) -> str:
        """The journal file's sha256 now (flushed first while open; read as closed after): the red team's m-3."""
        if not self._fh.closed:
            self._fh.flush()
        return file_sha256(self.folder / JOURNAL)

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
        """Synced and closed, and the hold released (m-4): every exit of a live process -- finished, refused, a
        worker's crash; only a killed process leaves its hold, reported to the next opener."""
        try:
            if not self._fh.closed:
                self._fh.flush()
                os.fsync(self._fh.fileno())
        finally:
            self._fh.close()
            release(self.folder)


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


def read_crashes(folder: Path) -> list[dict[str, Any]]:
    """f-2: the crashes noted in a checkpoint (`CRASHES`), oldest first; none when absent."""
    p = Path(folder) / CRASHES
    if not p.is_file():
        return []
    got = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(got, list):
        raise ParallelRefused(f"REFUSED: {p} is not a list of crashes")
    return got


def note_crash(folder: Path, key: str, method: str, position: int | None) -> None:
    """f-2: a worker's crash at a call noted in the checkpoint before `WorkerCrashed` is raised (written whole: a
    temporary file replaced)."""
    rows = read_crashes(folder) + [{"key": str(key), "method": str(method),
                                    "position": None if position is None else int(position)}]
    tmp = Path(folder) / (CRASHES + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    os.replace(tmp, Path(folder) / CRASHES)


#: f-2: crashes at one call (the same key at the same journal position) after which it runs in the survey's process
SERIAL_AFTER = 2


def serial_calls(folder: Path) -> set[tuple[str, int]]:
    """f-2: the (key, position) of every call that crashed a worker `SERIAL_AFTER` times: a resumed run computes each
    in its own process, so a deterministic failure there spends the run as the serial run's would."""
    seen: dict[tuple[str, int], int] = {}
    for r in read_crashes(folder):
        if r.get("position") is None:
            continue
        k = (str(r["key"]), int(r["position"]))
        seen[k] = seen.get(k, 0) + 1
    return {k for k, n in seen.items() if n >= SERIAL_AFTER}


# ------------------------------------------------------------------------------------------------ the wrapper


class CachedRunner:
    """The runner part, wrapped (the module docstring): the inner runner's capabilities, and only those, each call
    served in the survey's order -- from the journal when resuming, from a worker's prefetched value, or computed
    here -- and journaled."""

    def __init__(self, inner: Any, *, part: Mapping[str, Any] | None = None, fixture: bool = False, workers: int = 1,
                 journal: Journal | None = None, checkpointed: bool = False, stagger_loads: bool = True) -> None:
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
        #: Q-273 (3): the workers' world loads under one lock (False only for the stagger's own mutant test)
        self.stagger_loads = bool(stagger_loads)
        #: the pool's lock (made with the pool): the survey's own world load is taken under it too (part 2, B-1)
        self._gate: Any = None
        self._pending: dict[str, Any] = {}
        self._ahead: set[str] = set()                       # real paths computed ahead, not yet asked for
        self._consumed_keys: set[str] = set()
        self._pool: Any = None
        self.counts = {"computed": 0, "prefetched": 0, "replayed": 0, "dropped": 0, "real_ahead": 0, "serial": 0}
        #: f-2: the calls (key, position) that crashed a worker twice: computed in this process when reached
        self._serial = serial_calls(journal.folder) if journal is not None else set()
        for m in ("table_keys", "prune_report", "design_run", "baseline_arms"):
            if callable(getattr(inner, m, None)):
                setattr(self, m, functools.partial(self._call, m))
        if callable(getattr(inner, "stress_news", None)):
            self.stress_news = self._here(inner.stress_news)
        for name in ("evaluator", "audit_spec", "coin_role"):
            if hasattr(inner, name):
                setattr(self, name, getattr(inner, name))

    def __call__(self, schedule: Any, protocol: Any) -> Any:
        return self._call("__call__", schedule, protocol)

    # -- the survey's own world (Q-273 part 2, the red team's B-1)
    def _own_world(self) -> None:
        """Before a call computed in this process: once the pool exists, the inner runner's lazy world (`lazy_world`)
        is loaded under the pool's lock, so its transient never overlaps a worker's load; without a pool (no worker is
        loading) or with the world already loaded, nothing. The lock is waited for in `GATE_POLL_S` steps, and no
        longer once no worker is alive (`_workers_alive`: a worker that died holding it never releases it; with none
        alive no load can overlap) -- never a hang. A load that raises is left to the call, which raises it as
        before."""
        if self._gate is None or not lazy_world(self.inner):
            return
        got = False
        while not got:
            got = bool(self._gate.acquire(timeout=GATE_POLL_S))
            if not got and not self._workers_alive():
                break
        try:
            self.inner.world
        except Exception:                                   # noqa: BLE001 -- raised again at the call
            pass
        finally:
            if got:
                self._gate.release()

    def _workers_alive(self) -> bool:
        """Whether any worker process of the pool is alive (a broken pool's are being terminated: none)."""
        pool = self._pool
        if pool is None or getattr(pool, "_broken", False):
            return False
        return any(p.is_alive() for p in dict(getattr(pool, "_processes", None) or {}).values())

    def _here(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        """`fn` (an inner runner's method called in this process), its world first loaded under the gate."""
        @functools.wraps(fn)
        def here(*a: Any, **k: Any) -> Any:
            self._own_world()
            return fn(*a, **k)

        return here

    # -- one call, in the survey's order
    def _call(self, method: str, *args: Any) -> Any:
        """One call: the journal's next record when resuming (its key must be this call's), else a worker's prefetched
        value, else computed here; a value not replayed is appended to the journal. A worker's exception is raised
        here, at the survey's own call, as the serial run raises it."""
        key = call_key(method, *args)
        self._consumed_keys.add(key)
        pos = None
        if self.journal is not None:
            pos = int(self.journal._at + self.journal.appended)
            have, value = self.journal.take(key, method)
            if have:
                self.counts["replayed"] += 1
                self._pending.pop(key, None)
                return self._served(method, args, value)
        if (key, pos) in self._serial:                      # f-2: a call that crashed a worker twice, here, once
            self._pending.pop(key, None)
            self._ahead.discard(key)
            self.counts["serial"] += 1
            self._own_world()
            value = (self.inner.real_path(*args) if method == "real_path" else
                     _strip(method, (self.inner if method == "__call__" else getattr(self.inner, method))(*args)))
            self.counts["computed"] += 1
        elif key in self._pending:
            try:
                return self._from_pending(method, args, key)
            except WorkerCrashed:
                if self.journal is not None:
                    note_crash(self.journal.folder, key, method, pos)
                raise
        elif method == "real_path":
            self._own_world()
            value = self.inner.real_path(*args)
            self.counts["computed"] += 1
        else:
            self._own_world()
            value = _strip(method, (self.inner if method == "__call__" else getattr(self.inner, method))(*args))
            self.counts["computed"] += 1
        if self.journal is not None:
            self.journal.append(key, method, value)
        return self._served(method, args, value)

    def _from_pending(self, method: str, args: tuple, key: str) -> Any:
        """A prefetched value handed over (`_call`): a worker's exception raised here, at the survey's own call; its
        `MemoryError` or a broken pool raised as `WorkerCrashed`."""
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
            if isinstance(value, MemoryError):              # the worker ran out of memory: a crash, resumable
                raise _crashed(value) from value
            raise value
        self.counts["prefetched"] += 1
        if method == "real_path":
            self.counts["real_ahead"] += 1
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
                 prune_gate: Callable[[Any], Any] | None = None, split: bool = True, real_ahead: bool = True) -> None:
        """Compute ahead, in the workers, what the survey will ask for these designs on this protocol: their table
        reports and prune reports (when the runner offers them), then -- for those neither gate refuses -- their runs
        (`design_run` when `split`, else the reference call), and the protocol's baseline arms. Changes nothing the
        survey reads (the module docstring). `real_ahead` False (Q-273 (1): a role whose readings never reach the
        no-harm floor, `survey.NO_FLOOR_ROLES`): each `design_run` is computed alone, its real path left a deferral
        that only the survey's own call would force (then computed here, the same value)."""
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
        ahead = split and bool(real_ahead) and callable(getattr(self.inner, "real_path", None))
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
            ctx = mp.get_context("spawn")
            gate = ctx.Lock() if self.stagger_loads else None   # Q-273 (3): one world load at a time
            self._gate = gate                                   # part 2 (B-1): the survey's own load under it too
            self._pool = ProcessPoolExecutor(max_workers=self.workers, mp_context=ctx,
                                             initializer=_init, initargs=(dict(self.part), self.fixture, gate))
        return self._pool

    def _submit(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> list[Any]:
        from concurrent.futures.process import BrokenProcessPool

        pool = self._pool_()
        try:
            return [pool.submit(_work, list(b)) for b in batches]
        except BrokenProcessPool as e:
            raise _crashed(e) from e

    def _map(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> list[list[tuple[str, Any]]]:
        return [_result(f) for f in self._submit(batches)]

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
            self._gate = None
        self.counts["dropped"] += len(self._pending)
        self._pending.clear()
        if self.journal is not None:
            self.journal.close()


class _First:
    """A prefetched call's future: its batch holds one call, whose (status, value) it gives."""

    def __init__(self, fut: Any) -> None:
        self._f = fut

    def result(self) -> tuple[str, Any]:
        return _result(self._f)[0]


class _Both:
    """A prefetched `DESIGN_REAL`'s future: (status, the design run, (status, its real path) or None)."""

    def __init__(self, fut: Any) -> None:
        self._f = fut

    def result(self) -> tuple[str, Any, Any]:
        status, value = _result(self._f)[0]
        if status != "ok":
            return status, value, None
        run, real = value
        return status, run, real


__all__ = ["TASK", "WORKERS_ENV", "RESUME_ENV", "CHECKPOINTS", "HEADER", "JOURNAL", "MARGIN_GB", "UNMEASURED_WORKERS",
           "GATE_POLL_S",
           "WORKER_CALLS", "JOURNALED", "DESIGN_REAL", "ParallelRefused", "CheckpointHeld", "RUNNING", "EMITTING", "pid_alive", "hold", "release",
           "file_sha256", "WorkerCrashed", "WorkerRefused", "CRASHES", "SERIAL_AFTER", "read_crashes", "note_crash",
           "serial_calls", "worker_count", "workers_from_env", "call_key",
           "REAL_REF", "header_of", "resume_problems", "Journal", "read_records", "CachedRunner"]

"""Q-247 items 2 to 5 (E-339 (4), E-320 (4)): F-13's survey in parallel within a round, checkpointed with resume, with
the plateau on its own seeds and the zero-edge prune -- on the synthetic survey world only (`tests/survey_world.py`,
`tests/survey_parallel_world.py`), each survey run in its own process (`tests/survey_parallel_child.py`).

* **the parallel identity**: one declaration run serially and with two workers -- the readings, the candidates, the
  finalists' list and the variants rows **byte for byte** equal (the same seeds, keys and order of results);
* **the kill and the resume**: the parallel run killed mid-round (after a journal record strictly between two round
  checkpoints, a torn record left behind), resumed serially -- the uninterrupted run's bytes; the torn tail cut;
* **the refusals**: a resume of an ended run, a resume under a changed seed (another declaration on the checkpoint),
  and the header naming a change of commit, spec or seed (`survey_parallel.resume_problems`);
* **the prune on the world**: every pruned cell a barren design read on the survey or a round, every barren design on
  those roles pruned, none pruned elsewhere; its planted lie (a start reported short while paid) refused by the audit;
* **the plateau's seeds**: every plateau reading on the declared 16 seeds;
* the unit pieces: the worker count (E-320 (4)), the call keys, the journal's records and torn tail;
* **Q-273 (1)**: the plateau computes no real path, ahead or forced (a runner whose plateau real path kills its worker
  and raises in the survey's process completes, wrapped serially and with two workers, byte for byte the reference);
  the mutant computing it ahead on every role crashes;
* **Q-273 (3)**: the workers' world loads staggered under one lock (no two overlap; the mutant without it overlaps), a
  load refused in the initializer left to the first call, and the survey's runner part lazy enough for it.

The world's seeds are its own small literals; the randomness of this file is none.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from extended import survey_parallel as SPL

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import survey_world as W  # noqa: E402
import survey_parallel_world as PW  # noqa: E402

W42, _APPLY = W.load_w42(patch_shas=False)
from extended import survey as SV  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)



SCREEN = {"seeds": [301, 302], "start_stride": 2, "start_offset": 0, "roles": ["survey", "round-1"], "promote": 8}
PLATEAU_SEEDS = list(W.SPEC["finalists"]["reread_seeds"][:16])
CHILD = HERE / "survey_parallel_child.py"
OUTS = ("readings", "candidates", "finalists")


# ------------------------------------------------------------------------------------------------ the unit pieces


def test_the_worker_count_is_e320_4s_rule():
    assert SPL.worker_count(3.0, 15.0, 8) == 4                 # floor((15 - 2) / 3) = 4 below 8 - 2
    assert SPL.worker_count(1.0, 15.0, 8) == 6                 # the cores bind: 8 - 2
    assert SPL.worker_count(6.0, 7.0, 16) == 1                 # at least one
    assert SPL.worker_count(None, 15.0, 16) == SPL.UNMEASURED_WORKERS
    assert SPL.worker_count(None, 15.0, 3) == 1
    assert SPL.worker_count(3.0, None, 16) == 1 and SPL.worker_count(3.0, 15.0, None) == 1
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(SPL.ParallelRefused):
            SPL.worker_count(bad, 15.0, 8)
    assert SPL.workers_from_env({}) == 1 and SPL.workers_from_env({SPL.WORKERS_ENV: "3"}) == 3
    for bad in ("0", "-2", "two"):
        with pytest.raises(SPL.ParallelRefused):
            SPL.workers_from_env({SPL.WORKERS_ENV: bad})


def test_a_call_key_is_canonical_and_names_its_method():
    from extended import search_space as SS

    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)
    a = SPL.call_key("design_run", {"x": 1, "y": [1, 2]}, p)
    assert a == SPL.call_key("design_run", {"y": [1, 2], "x": 1}, p)
    assert a != SPL.call_key("design_run", {"x": 1, "y": [1, 2]}, p.with_seeds((1, 3)))
    assert a != SPL.call_key("__call__", {"x": 1, "y": [1, 2]}, p)
    with pytest.raises(SPL.ParallelRefused):
        SPL.call_key("stress_news", {}, p)


def test_the_journal_replays_in_order_cuts_a_torn_tail_and_refuses_a_divergence(tmp_path):
    folder = tmp_path / "ck"
    j = SPL.Journal.create(folder, {"declaration_sha256": "a" * 64})
    for i in range(3):
        j.append(f"k{i}", "design_run", {"i": i})
    j.checkpoint("survey")
    j._fh.write(SPL.MAGIC + b"\x00\x00\x00\x00\x00\x00\x01\x00" + b"\x01" * 20)       # a torn record
    j.close()
    with pytest.raises(SPL.ParallelRefused):
        SPL.Journal.create(folder, {})                         # never begun again over its checkpoint
    size = (folder / SPL.JOURNAL).stat().st_size
    j = SPL.Journal.open(folder)
    assert j.records == 3 and (folder / SPL.JOURNAL).stat().st_size < size        # the tail cut
    assert j.take("k0", "design_run") == (True, {"i": 0})
    with pytest.raises(SPL.ParallelRefused, match="diverged"):
        j.take("k2", "design_run")
    assert j.take("k1", "design_run") == (True, {"i": 1}) and j.take("k2", "design_run") == (True, {"i": 2})
    assert j.take("k3", "design_run") == (False, None)
    j.append("k3", "table_keys", [1])
    j.close()
    assert [k for k, _, _ in SPL.read_records((folder / SPL.JOURNAL).read_bytes())[0]] == ["k0", "k1", "k2", "k3"]
    prog = json.loads((folder / SPL.PROGRESS).read_text(encoding="utf-8"))
    assert prog["history"] == [{"label": "survey", "records": 3}]


# ------------------------------------------------------------------------------------------------ the world's runs


def declare(tmp: Path, parts, *, name: str = "decl", **over) -> Path:
    eng = SV.Engine.default()
    block = SV.declare_parts(parts, eng)
    pr, fi = W.SPEC["protocol"], W.SPEC["finalists"]
    p = eng.SS.Protocol(pr["measure"], tuple(tuple(b) for b in pr["blocks"]), tuple(pr["seeds"]), pr["horizon"])
    sc = eng.SS.Screen(SCREEN["seeds"], SCREEN["start_stride"], SCREEN["start_offset"], SCREEN["roles"],
                       SCREEN["promote"])
    psha = eng.SS.protocol_sha256(p, tuple(fi["reread_seeds"]), tuple(lim.name for lim in W42.LIMITS), screen=sc,
                                  plateau_seeds=tuple(PLATEAU_SEEDS))
    plateau = dict(W.SPEC["plateau"], seeds=PLATEAU_SEEDS)
    s = W.spec(block, protocol_sha256=psha, code_sha256=SV.objective_code_sha(), screen=SCREEN, plateau=plateau, **over)
    d = tmp / name
    d.mkdir(parents=True, exist_ok=True)
    decl = d / "F-99_decl.md"
    decl.write_bytes(W.declaration(s).encode("utf-8"))
    return decl


def child(root: Path, decl: Path, out: Path, *, ckpt: Path | None = None, workers: int = 1, kill_after: int | None = None,
          resume: bool = False, kill_worker_after: int | None = None, mutant: str | None = None) -> tuple[int, str]:
    cmd = [sys.executable, str(CHILD), "--root", str(root), "--decl", str(decl), "--out", str(out),
           "--workers", str(workers)]
    if ckpt is not None:
        cmd += ["--ckpt", str(ckpt)]
    if kill_after is not None:
        cmd += ["--kill-after", str(kill_after)]
    if kill_worker_after is not None:
        cmd += ["--kill-worker-after", str(kill_worker_after)]
    if resume:
        cmd += ["--resume"]
    if mutant is not None:
        cmd += ["--mutant", mutant]
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.pop(SPL.WORKERS_ENV, None)
    env.pop(SPL.RESUME_ENV, None)
    # the log to a file, never a pipe: a worker outliving a killed child would hold a pipe open and hang the read
    log = out.parent / f"{out.name}.log"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, text=True, env=env, timeout=600)
    return p.returncode, log.read_text(encoding="utf-8")


def _alive(pid: int) -> bool:
    """Whether a process is running (Windows: its exit code STILL_ACTIVE; elsewhere a signal 0)."""
    if os.name != "nt":
        try:
            os.kill(pid, 0)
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


def _left_alive(pids, wait_s: float = 30.0) -> list[int]:
    import time

    end = time.monotonic() + wait_s
    while True:
        left = [p for p in pids if _alive(p)]
        if not left or time.monotonic() > end:
            return left
        time.sleep(0.5)


def _line(log: str) -> dict:
    return json.loads(next(ln for ln in log.splitlines() if ln.startswith("{")))


def outputs(out: Path) -> dict[str, bytes]:
    got = {o: (out / f"F-99_survey_{o}.csv").read_bytes() for o in OUTS if (out / f"F-99_survey_{o}.csv").exists()}
    got["variants"] = (out / "variants.jsonl").read_bytes()
    return got


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """The runs (the module docstring): the serial reference, the parallel run, the killed and resumed run."""
    with W.world_w42_shas():
        tmp = tmp_path_factory.mktemp("q247_parallel")
        root = tmp / "root"
        W.w42_root(root, 0.0, 0.0)
        decl = declare(tmp, PW.parts_of("plateau"))
        runs: dict = {"tmp": tmp, "root": root, "decl": decl}
        runs["ref"] = child(root, decl, tmp / "ref")
        runs["par"] = child(root, decl, tmp / "par", ckpt=tmp / "ck_par", workers=2)
        hist = json.loads((tmp / "ck_par" / SPL.PROGRESS).read_text(encoding="utf-8"))["history"]
        # a record strictly between the first round's checkpoint and the next: mid-round
        a, b = hist[0]["records"], hist[1]["records"]
        runs["kill_at"] = (a, b, a + max(1, (b - a) // 2))
        runs["kill"] = child(root, decl, tmp / "res", ckpt=tmp / "ck_res", workers=2, kill_after=runs["kill_at"][2])
        runs["torn"] = (tmp / "ck_res" / SPL.JOURNAL).stat().st_size
        runs["kill_wrote"] = sorted(p.name for p in (tmp / "res").glob("*")) if (tmp / "res").exists() else []
        runs["kill_ended"] = (tmp / "ck_res" / "ended.json").exists()
        runs["killed_workers"] = json.loads((tmp / "ck_res.killed_workers.json").read_text(encoding="utf-8"))
        runs["orphans"] = _left_alive(runs["killed_workers"])
        # m-4: the killed run's hold names a dead pid -- reported, never taken over; removed by hand, then resumed
        runs["held_by"] = json.loads((tmp / "ck_res" / SPL.RUNNING).read_text(encoding="utf-8"))
        runs["held"] = child(root, decl, tmp / "res", ckpt=tmp / "ck_res", workers=1, resume=True)
        (tmp / "ck_res" / SPL.RUNNING).unlink()
        runs["resume"] = child(root, decl, tmp / "res", ckpt=tmp / "ck_res", workers=1, resume=True)
        runs["resume_once"] = sorted((tmp / "ck_res").glob("*"))
        runs["resume_marks"] = {p.name: json.loads(p.read_text(encoding="utf-8"))
                                for p in (tmp / "ck_res").glob("*.json") if p.name != SPL.PROGRESS}
        # the lead's ruling (the fix round): a worker killed mid-round is a crash, resumable
        runs["wcrash"] = child(root, decl, tmp / "wres", ckpt=tmp / "ck_w", workers=2,
                               kill_worker_after=runs["kill_at"][2])
        runs["wcrash_wrote"] = sorted(p.name for p in (tmp / "wres").glob("*")) if (tmp / "wres").exists() else []
        runs["wcrash_ended"] = (tmp / "ck_w" / "ended.json").exists()
        runs["wresume"] = child(root, decl, tmp / "wres", ckpt=tmp / "ck_w", workers=2, resume=True)
        yield runs


def test_the_reference_and_parallel_runs_finish(world):
    for k in ("ref", "par"):
        code, log = world[k]
        assert code == 0, log[-3000:]
    assert _line(world["ref"][1])["finalists"] >= 1, "a vacuous identity: no finalist"
    assert "survey-parallel: 2 workers" in world["par"][1]
    # the workers did the work: runs prefetched, and real paths computed ahead and handed over where forced
    line = [x for x in world["par"][1].splitlines() if x.startswith("survey-parallel-counts: ")]
    assert len(line) == 1, world["par"][1][-2000:]
    c = json.loads(line[0].split(": ", 1)[1])
    assert c["prefetched"] >= 1 and c["real_ahead"] >= 1, c


def test_the_parallel_run_is_the_serial_run_byte_for_byte(world):
    ref, par = outputs(world["tmp"] / "ref"), outputs(world["tmp"] / "par")
    assert set(ref) == set(par) and len(ref) >= 3
    for k in ref:
        assert par[k] == ref[k], k
    r, p = _line(world["ref"][1]), _line(world["par"][1])
    assert r["counts"] == p["counts"] and r["list_sha256"] == p["list_sha256"]


def test_a_dead_worker_is_a_resumable_crash_never_a_refusal(world):
    """The lead's ruling (the Q-247 fix round): a pool worker killed mid-round -- the survey meets the broken pool --
    is a crash: `survey-crashed:` printed, no output and no failure record written, no ended marker; the run resumed
    (two workers again) gives the uninterrupted run's bytes."""
    code, log = world["wcrash"]
    assert code not in (0, 3), log[-3000:]                    # neither a finish nor a refusal
    assert "survey-crashed:" in log and "BrokenProcessPool" in log, log[-3000:]
    assert world["wcrash_wrote"] == [] and not world["wcrash_ended"], (world["wcrash_wrote"], world["wcrash_ended"])
    assert json.loads((world["tmp"] / "ck_w.killed_worker.json").read_text(encoding="utf-8")), "no worker was killed"
    code, log = world["wresume"]
    assert code == 0, log[-3000:]
    assert "survey-resume:" in log
    ref, res = outputs(world["tmp"] / "ref"), outputs(world["tmp"] / "wres")
    for key in ref:
        assert res[key] == ref[key], key
    assert json.loads((world["tmp"] / "ck_w" / "ended.json").read_text(encoding="utf-8"))["how"] == "done"


def test_a_workers_memory_error_or_broken_pool_is_a_crash_and_any_other_error_is_the_runs():
    """The unit of the ruling: a worker's `MemoryError` and a broken pool raise `WorkerCrashed` (a `BaseException`:
    no `except Exception` of the survey takes it for a refusal); a worker's other exception is raised as itself."""
    from concurrent.futures import Future
    from concurrent.futures.process import BrokenProcessPool

    from extended import search_space as SS

    class Inner:
        def table_keys(self, schedule, protocol):
            return "computed"

    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)
    assert issubclass(SPL.WorkerCrashed, BaseException) and not issubclass(SPL.WorkerCrashed, Exception)
    for i, (got, exc) in enumerate((
            (("err", MemoryError("worker out of memory")), SPL.WorkerCrashed),
            (("err", ValueError("the run's own")), ValueError))):
        cr = SPL.CachedRunner(Inner())
        s = {"d": i}
        cr._pending[SPL.call_key("table_keys", s, p)] = got
        with pytest.raises(exc):
            cr.table_keys(s, p)
    fut = Future()
    fut.set_exception(BrokenProcessPool("a worker died"))
    cr = SPL.CachedRunner(Inner())
    cr._pending[SPL.call_key("table_keys", {"d": 9}, p)] = SPL._First(fut)
    with pytest.raises(SPL.WorkerCrashed):
        cr.table_keys({"d": 9}, p)
    assert cr.table_keys({"d": 10}, p) == "computed"


def test_a_run_killed_mid_round_resumes_to_the_uninterrupted_bytes(world):
    a, b, k = world["kill_at"]
    assert a < k < b, "the kill falls strictly inside a round"
    code, log = world["kill"]
    assert code == 9, log[-2000:]                             # killed: no handler ran, nothing written
    # the workers the kill left behind leave by themselves (survey_parallel._watch_parent), never holding a world
    assert world["killed_workers"] and world["orphans"] == [], (world["killed_workers"], world["orphans"])
    assert world["kill_wrote"] == [] and not world["kill_ended"], (world["kill_wrote"], world["kill_ended"])
    held = world["held_by"]
    assert held["pid"] not in (os.getpid(),) and not SPL.pid_alive(held["pid"])
    code, log = world["held"]
    assert code == 3 and "RunRepeated" in log and "never taken over" in log and str(held["pid"]) in log, log[-2000:]
    code, log = world["resume"]
    assert code == 0, log[-3000:]
    assert "survey-resume:" in log and f"{k} calls replayed first" in log
    # m-3: the replayed prefix's sha256 in the log and the result's parameters, the final journal's beside its end
    marks = world["resume_marks"]
    assert SPL.RUNNING not in marks, "the hold released at the end"
    assert marks["ended.json"]["how"] == "done" and marks["ended.json"]["journal_sha256"] ==         SPL.file_sha256(world["tmp"] / "ck_res" / SPL.JOURNAL) == marks[SPL.EMITTING]["sha256"]
    man = json.loads((world["tmp"] / "res" / "F-99_survey_readings.csv.manifest.json").read_text(encoding="utf-8"))
    pre = man["parameters"]["resume"]["replay_sha256"]
    assert pre and pre in log and man["parameters"]["journal"]["sha256"] == marks["ended.json"]["journal_sha256"]
    assert man["parameters"]["resume"]["replay_records"] == k
    ref, res = outputs(world["tmp"] / "ref"), outputs(world["tmp"] / "res")
    for key in ref:
        assert res[key] == ref[key], key
    assert json.loads((world["tmp"] / "ck_res" / "ended.json").read_text(encoding="utf-8"))["how"] == "done"


def test_a_held_checkpoint_refuses_a_second_opener_and_an_emit_begun_is_never_resumed(world, tmp_path):
    """m-4: a live hold refuses a second opener (create or open), a dead one is reported and kept; released at close.
    m-5: a checkpoint marked as emitting refuses a resume."""
    folder = tmp_path / "ck"
    j = SPL.Journal.create(folder, {"declaration_sha256": "a" * 64})
    assert json.loads((folder / SPL.RUNNING).read_text(encoding="utf-8"))["pid"] == os.getpid()
    with pytest.raises(SPL.CheckpointHeld, match="live run"):
        SPL.Journal.open(folder)
    j.close()
    assert not (folder / SPL.RUNNING).exists()
    p = subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True, text=True)
    dead = int(p.stdout.strip())
    (folder / SPL.RUNNING).write_text(json.dumps({"pid": dead, "host": "h", "start": "s"}), encoding="utf-8")
    with pytest.raises(SPL.CheckpointHeld, match="never taken over"):
        SPL.Journal.open(folder)
    assert json.loads((folder / SPL.RUNNING).read_text(encoding="utf-8"))["pid"] == dead       # kept as found
    (folder / SPL.RUNNING).unlink()
    j = SPL.Journal.open(folder)
    assert j.prefix_sha256 == SPL.file_sha256(folder / SPL.JOURNAL)
    j.close()
    # m-5: the parallel run's finished checkpoint, its emit mark removed from a copy of it: still refused by the mark
    import shutil

    ck = tmp_path / "ck_emit"
    shutil.copytree(world["tmp"] / "ck_par", ck)
    (ck / "ended.json").unlink()
    assert (ck / SPL.EMITTING).exists()
    code, log = child(world["root"], world["decl"], tmp_path / "out", ckpt=ck, resume=True)
    assert code == 3 and "RunRepeated" in log and SPL.EMITTING in log, log[-2000:]


def test_an_ended_run_is_never_resumed(world):
    code, log = child(world["root"], world["decl"], world["tmp"] / "par", ckpt=world["tmp"] / "ck_par", resume=True)
    assert code != 0 and "RunRepeated" in log and "records an ended run" in log


def test_a_resume_under_a_changed_seed_is_refused(world, tmp_path):
    """A kill, then the declaration's round seed changed and the run resumed on the killed run's checkpoint: refused
    (another declaration, another spec digest, another seed), nothing read past the header."""
    with W.world_w42_shas():
        code, log = child(world["root"], world["decl"], tmp_path / "out", ckpt=tmp_path / "ck", kill_after=3)
        assert code == 9, log[-2000:]
        rounds = dict(W.SPEC["rounds"], seed=W.SPEC["rounds"]["seed"] + 1)
        other = declare(tmp_path, PW.parts_of("plateau"), name="other", rounds=rounds)
    (tmp_path / "ck" / SPL.RUNNING).unlink()                 # the dead holder removed by hand (m-4)
    code, log = child(world["root"], other, tmp_path / "out", ckpt=tmp_path / "ck", resume=True)
    assert code != 0 and "RunRepeated" in log and "differs from its checkpoint" in log
    for field in ("declaration_sha256", "seeds", "spec_digest"):
        assert field in log, field


def test_the_header_names_a_change_of_commit_spec_or_seed(world):
    spec = SV.load_spec(world["decl"].read_bytes())
    proc = {"commit": "a" * 40, "entry_sha256": "b" * 64}
    base = SV.checkpoint_header("c" * 64, spec, proc, {"x": 1}, "F-99_survey", Path("out"), True, None)
    assert SPL.resume_problems(base, base) == []
    moved = SV.checkpoint_header("c" * 64, spec, dict(proc, commit="d" * 40), {"x": 1}, "F-99_survey", Path("out"),
                                 True, None)
    assert [p.split(":")[0] for p in SPL.resume_problems(base, moved)] == ["commit"]
    import dataclasses
    s2 = dataclasses.replace(spec, round_seed=spec.round_seed + 1, raw=dict(spec.raw, rounds=dict(
        spec.raw["rounds"], seed=spec.round_seed + 1)))
    names = {p.split(":")[0] for p in SPL.resume_problems(
        base, SV.checkpoint_header("c" * 64, s2, proc, {"x": 1}, "F-99_survey", Path("out"), True, None))}
    assert names == {"seeds", "spec_digest"}
    names = {p.split(":")[0] for p in SPL.resume_problems(
        base, SV.checkpoint_header("c" * 64, spec, proc, {"x": 2}, "F-99_survey", Path("out"), True, None))}
    assert names == {"bindings"}


def _readings(out: Path) -> pd.DataFrame:
    return pd.read_csv(out / "F-99_survey_readings.csv", dtype=str, keep_default_na=False)


def test_the_prune_refuses_exactly_the_barren_designs_on_the_survey_and_the_rounds(world):
    df = _readings(world["tmp"] / "ref")
    pruned = df[df["refused"].str.startswith("prune:")]
    assert len(pruned), "the world's barren region is never reached: the prune's check would be vacuous"
    assert set(pruned["role"]) <= {"survey"} | {f"round-{i}" for i in range(1, 9)}
    designs = [json.loads(d) for d in pruned["design"]]
    assert all(PW.barren(d) for d in designs)
    assert all("no pass is possible within" in r for r in pruned["refused"])
    on_roles = df[df["role"].isin(["survey", "round-1", "round-2"])]
    for _, row in on_roles.iterrows():
        if PW.barren(json.loads(row["design"])):
            assert row["refused"].startswith(("prune:", "gate:")), row["id"]
    off = df[~df["role"].isin(["survey", "round-1", "round-2"])]
    assert not off["refused"].str.startswith("prune:").any()


def test_the_plateau_reads_its_declared_16_seeds(world):
    df = _readings(world["tmp"] / "ref")
    pl = df[(df["role"] == "plateau") & (df["per_seed"] != "")]          # read on its protocol (not a memo)
    assert len(pl), "no plateau reading: the check would be vacuous"
    assert all(len(json.loads(x)) == len(PLATEAU_SEEDS) for x in pl["per_seed"])
    rr = df[(df["role"] == "reread") & (df["per_seed"] != "")]
    assert len(rr) and all(len(json.loads(x)) == len(W.SPEC["finalists"]["reread_seeds"]) for x in rr["per_seed"])


def test_the_plateau_computes_no_real_path_ahead_or_forced(world, tmp_path):
    """Q-273 (1), E-365's lever 1: the plateau's prefetch computes no real path ahead (`survey.NO_FLOOR_ROLES`), and
    nothing in the survey forces one -- on a runner whose real path on the plateau's seeds kills the worker computing
    it and raises in the survey's own process (`survey_parallel_world`'s `plateau_real_dies`):

    * the run wrapped serially (one worker, its journal: every deferral over the wrapper's own `real_path` call, so a
      forced plateau real path would raise there) completes -- nothing forces one;
    * the run with two workers completes, no crash -- none is computed ahead;
    * both give the serial reference's readings, candidates and finalists byte for byte (the plateau's readings among
      them, present: no vacuous check);
    * **the mutant** (the real path ahead on every role, the code before Q-273) crashes the two-worker run: a worker
      computes a plateau real path and dies -- the check can fail."""
    assert PW.PLATEAU_SEEDS == tuple(PLATEAU_SEEDS)
    with W.world_w42_shas():
        decl = declare(tmp_path, PW.parts_of("plateau", defect="plateau_real_dies"))
    ref = outputs(world["tmp"] / "ref")
    assert (_readings(world["tmp"] / "ref")["role"] == "plateau").any(), "no plateau reading: a vacuous check"
    for name, workers in (("ser", 1), ("par", 2)):
        code, log = child(world["root"], decl, tmp_path / name, ckpt=tmp_path / f"ck_{name}", workers=workers)
        assert code == 0 and "survey-crashed:" not in log, (name, log[-3000:])
        got = outputs(tmp_path / name)
        for k in OUTS:
            assert got[k] == ref[k], (name, k)
    code, log = child(world["root"], decl, tmp_path / "mut", ckpt=tmp_path / "ck_mut", workers=2,
                      mutant="real-ahead-everywhere")
    assert code not in (0, 3) and "survey-crashed:" in log and "BrokenProcessPool" in log, log[-3000:]


def test_a_lie_in_the_prune_report_is_refused_by_the_audit(world, tmp_path):
    with W.world_w42_shas():
        decl = declare(tmp_path, PW.parts_of("plateau", defect="lie"))
    code, log = child(world["root"], decl, tmp_path / "out")
    assert code == 3 and "the prune's bound is broken" in log, log[-2000:]


# ------------------------------------------------------------------------------------------------ Q-263: the fix check


def test_an_unpicklable_worker_refusal_spends_the_run_as_the_serial_run_does(world, tmp_path):
    """f-1 (the Q-247 fix check), through a real process pool, with a three-argument exception
    (`survey_parallel_world.ThreeArg`, shaped as the reader's held-out guard) raised by the
    real path. (The child exits 3 only on a `SurveyRefused`; any other exception leaves it by 1.)

    * raised everywhere (`unpicklable`): the serial run raises it where its deferral is forced -- spent, its failure
      record written, never `survey-crashed:` -- and the run with two workers ends the same way (the same exit, the
      same exception, its end marked `refused`);
    * raised in a worker only (`unpicklable_worker`) -- where it crossed back by pickle and broke the pool, a resumable
      crash -- the worker returns it as a `WorkerRefused` carrying its name and message: the run is spent (never
      `survey-crashed:`, no broken pool), its end marked `refused`, its failure record holding the guard's message;
      the serial run of the same declaration, which never meets it, completes."""
    with W.world_w42_shas():
        decl = declare(tmp_path / "a", PW.parts_of("plateau", defect="unpicklable"))
    code_s, log = child(world["root"], decl, tmp_path / "ser")
    assert code_s != 0 and "survey-crashed:" not in log, log[-2000:]
    assert "ThreeArg" in log and PW.UNPICKLABLE_TEXT in log, log[-2000:]
    fail = pd.read_csv(tmp_path / "ser" / "F-99_survey_failure.csv", dtype=str, keep_default_na=False)
    assert list(fail["exception"]) == ["ThreeArg"] and PW.UNPICKLABLE_TEXT in fail["message"].iloc[0]
    code, log = child(world["root"], decl, tmp_path / "par", ckpt=tmp_path / "ck", workers=2)
    assert code == code_s and "survey-crashed:" not in log, (code, code_s, log[-3000:])
    ended = json.loads((tmp_path / "ck" / "ended.json").read_text(encoding="utf-8"))
    assert ended["how"] == "refused" and PW.UNPICKLABLE_TEXT in ended["message"], ended

    with W.world_w42_shas():
        decl = declare(tmp_path / "w", PW.parts_of("plateau", defect="unpicklable_worker"))
    code, log = child(world["root"], decl, tmp_path / "wpar", ckpt=tmp_path / "wck", workers=2)
    assert code == code_s, (code, log[-3000:])
    assert "survey-crashed:" not in log and "BrokenProcessPool" not in log, log[-3000:]
    ended = json.loads((tmp_path / "wck" / "ended.json").read_text(encoding="utf-8"))
    assert ended["how"] == "refused" and ended["exception"] == "WorkerRefused", ended
    assert "survey_parallel_world.ThreeArg" in ended["message"] and PW.UNPICKLABLE_TEXT in ended["message"], ended
    fail = pd.read_csv(tmp_path / "wpar" / "F-99_survey_failure.csv", dtype=str, keep_default_na=False)
    assert list(fail["exception"]) == ["WorkerRefused"] and PW.UNPICKLABLE_TEXT in fail["message"].iloc[0]
    assert not (tmp_path / "ck" / SPL.RUNNING).exists() and not (tmp_path / "wck" / SPL.RUNNING).exists()
    code, log = child(world["root"], decl, tmp_path / "wser")
    assert code == 0, log[-2000:]


def test_a_worker_value_or_exception_that_cannot_cross_back_is_a_refusal():
    """f-1's unit: the hazard is real (the three-argument exception fails to unpickle), `_portable` returns a
    `WorkerRefused` for it and for a value that will not pickle, and passes a picklable one through as itself; the
    reader's two refusals (the same shape, the reader frozen by W42-R1 and W42-R2) cross as `WorkerRefused` carrying
    their class and message."""
    import pickle

    from extended import reader as RDR

    e = PW.ThreeArg(3, "what", "why")
    with pytest.raises(TypeError):
        pickle.loads(pickle.dumps(e))
    st, got = SPL._portable(("err", e))
    assert st == "err" and type(got) is SPL.WorkerRefused and "survey_parallel_world.ThreeArg" in str(got)
    assert pickle.loads(pickle.dumps(got)).args == got.args
    st, got = SPL._portable(("ok", lambda: 1))
    assert st == "err" and type(got) is SPL.WorkerRefused and "cannot be pickled" in str(got)
    v = ValueError("plain")
    assert SPL._portable(("err", v)) == ("err", v) and SPL._portable(("ok", {"a": 1})) == ("ok", {"a": 1})
    for x in (RDR.HeldOutRefused(min(RDR.RULES), "a read", "the held-out years"),
              RDR.SupersededRefused("a read", "superseded")):
        with pytest.raises(TypeError):                      # the reader is frozen (W42-R1, W42-R2): left as it is
            pickle.loads(pickle.dumps(x))
        st, got = SPL._portable(("err", x))
        assert st == "err" and type(got) is SPL.WorkerRefused
        assert f"extended.reader.{type(x).__name__}" in str(got) and str(x) in str(got)
        assert str(pickle.loads(pickle.dumps(got))) == str(got)


def test_a_crash_repeated_at_one_call_runs_it_in_the_surveys_process(tmp_path):
    """f-2: a worker's crash at a call is noted in the checkpoint (key, position); after two at the same call and
    position, a resumed run computes it in its own process -- a deterministic `MemoryError` there is the run's own
    (raised as itself, spending the run), and a passing one gives the call's value, journaled as any other."""
    from extended import search_space as SS

    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)
    s = {"d": 1}
    key = SPL.call_key("table_keys", s, p)

    class Inner:
        def __init__(self, fail):
            self.fail = fail

        def table_keys(self, schedule, protocol):
            if self.fail:
                raise MemoryError("an absurd array")
            return "computed"

    folder = tmp_path / "ck"
    SPL.Journal.create(folder, {"declaration_sha256": "a" * 64}).close()
    for n in (1, 2):
        j = SPL.Journal.open(folder)
        cr = SPL.CachedRunner(Inner(False), journal=j, checkpointed=True)
        assert cr._serial == set()
        cr._pending[key] = ("err", MemoryError("in a worker"))
        with pytest.raises(SPL.WorkerCrashed):
            cr.table_keys(s, p)
        j.close()
        assert [(r["key"], r["position"]) for r in SPL.read_crashes(folder)] == [(key, 0)] * n
    assert SPL.serial_calls(folder) == {(key, 0)}
    j = SPL.Journal.open(folder)
    cr = SPL.CachedRunner(Inner(True), journal=j, checkpointed=True)
    cr._pending[key] = ("ok", "never handed over")
    with pytest.raises(MemoryError):
        cr.table_keys(s, p)
    j.close()
    j = SPL.Journal.open(folder)
    cr = SPL.CachedRunner(Inner(False), journal=j, checkpointed=True)
    assert cr.table_keys(s, p) == "computed" and cr.counts["serial"] == 1 and j.appended == 1
    j.close()


def test_a_resume_reads_the_marks_again_under_its_hold(tmp_path, monkeypatch):
    """f-3: the run being resumed ends (or begins its emit) between the first read of the marks and the hold -- the
    marks are read again under the hold: refused (`RunRepeated`), the hold released, nothing written."""
    for mark in ("ended.json", SPL.EMITTING):
        folder = tmp_path / mark.replace(".", "_")
        SPL.Journal.create(folder, {"declaration_sha256": "a" * 64}).close()
        real = SPL.hold

        def hold(f, mark=mark, real=real):
            got = real(f)
            (Path(f) / mark).write_text("{}", encoding="utf-8")     # the original run's end, landing in the race
            return got

        monkeypatch.setattr(SPL, "hold", hold)
        with pytest.raises(SV.RunRepeated, match="read again under the hold"):
            SV.open_checkpoint(folder)
        monkeypatch.setattr(SPL, "hold", real)
        assert not (folder / SPL.RUNNING).exists()
        assert sorted(p.name for p in folder.iterdir()) == sorted([SPL.HEADER, SPL.JOURNAL, mark])
    folder = tmp_path / "clean"
    SPL.Journal.create(folder, {"declaration_sha256": "a" * 64}).close()
    j = SV.open_checkpoint(folder)
    assert (folder / SPL.RUNNING).exists()
    j.close()


# ------------------------------------------------------------------------------------------------ Q-273 (3): the stagger


def test_the_workers_world_loads_are_staggered_and_the_unstaggered_mutant_overlaps(tmp_path):
    """Q-273 (3): each worker loads its runner's world in its initializer under one lock shared by the pool, so no two
    loads overlap in time (three workers spawned at once, each load three seconds); the mutant without the lock
    (`stagger_loads=False`, the workers loading at their first call as before) overlaps -- the check can fail. The
    values are the same either way (each call's own)."""
    import stagger_world as SGW

    from extended import search_space as SS

    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)

    def run(stagger: bool, log: Path):
        part = {"id": "stagger_world:make_runner", "params": {"log": str(log), "load_s": 3.0}}
        cr = SPL.CachedRunner(SGW.make_runner(str(tmp_path / "inner"), 0.0), part=part, fixture=True, workers=3,
                              stagger_loads=stagger)
        try:
            got = cr._map([[("table_keys", ({"d": i}, p))] for i in range(6)])
        finally:
            cr.close()
        return got, SGW.intervals(log)

    got, iv = run(True, tmp_path / "staggered")
    assert all(st == "ok" for b in got for st, _ in b) and len(iv) == 3 and len({x[0] for x in iv}) == 3, (got, iv)
    assert all(b[1] >= a[2] for a, b in zip(iv, iv[1:])), iv           # each load begins after the one before ends
    got, iv = run(False, tmp_path / "mutant")
    assert all(st == "ok" for b in got for st, _ in b) and len(iv) == 3, (got, iv)
    assert any(b[1] < a[2] for a, b in zip(iv, iv[1:])), iv             # the mutant's loads overlap: killed


def test_the_surveys_own_world_load_waits_for_the_workers_and_the_unguarded_mutant_overlaps(tmp_path):
    """Q-273 part 2 (the red team's B-1): once the pool exists, a call computed in the survey's own process (its inner
    runner's lazy world, three seconds) loads under the workers' lock, so its load overlaps no worker's (two workers
    spawned by a submit just before); the mutant that loads it outside the lock (`_own_world` a no-op, the part-1
    code) overlaps a worker's load -- the check can fail. The values are each call's own either way."""
    import stagger_world as SGW

    from extended import search_space as SS

    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)

    def run(guarded: bool, log: Path):
        part = {"id": "stagger_world:make_runner", "params": {"log": str(log), "load_s": 3.0}}
        cr = SPL.CachedRunner(SGW.make_runner(str(log), 3.0), part=part, fixture=True, workers=2)
        if not guarded:
            cr._own_world = lambda: None                    # the mutant: the survey's load outside the lock
        try:
            futs = cr._submit([[("table_keys", ({"d": i}, p))] for i in range(2)])
            here = cr.table_keys({"d": 9}, p)               # computed in this process: its world loaded here
            got = [f.result() for f in futs]
        finally:
            cr.close()
        return here, got, SGW.intervals(log)

    here, got, iv = run(True, tmp_path / "guarded")
    assert here == os.getpid() and all(st == "ok" for b in got for st, _ in b), (here, got)
    assert len(iv) == 3 and os.getpid() in {x[0] for x in iv}, iv
    assert all(b[1] >= a[2] for a, b in zip(iv, iv[1:])), iv           # no two loads overlap, the survey's among them
    here, got, iv = run(False, tmp_path / "mutant")
    assert len(iv) == 3 and any(b[1] < a[2] for a, b in zip(iv, iv[1:])), iv   # the mutant overlaps: killed


def test_the_surveys_own_load_never_waits_on_a_lock_no_live_worker_can_release(tmp_path, monkeypatch):
    """Q-273 part 2: a lock held by a worker that died is never released (a multiprocessing lock is not freed with its
    holder); `_own_world` waits for it in `GATE_POLL_S` steps only while a worker is alive (`_workers_alive`), then
    loads -- never a hang. The positive control: with a worker reported alive, it is still waiting after a second;
    released, it loads. Without a pool, or with the world loaded, it takes no lock at all."""
    import threading

    import stagger_world as SGW

    monkeypatch.setattr(SPL, "GATE_POLL_S", 0.05)
    cr = SPL.CachedRunner(SGW.make_runner(str(tmp_path / "dead"), 0.0), workers=1)
    assert cr._gate is None and not cr._workers_alive()
    cr._own_world()
    assert SPL.lazy_world(cr.inner)                           # no pool: nothing loaded ahead of the call
    held = threading.Lock()
    held.acquire()                                            # the dead worker's lock, never released
    cr._gate = held
    cr._own_world()
    assert not SPL.lazy_world(cr.inner) and held.locked()     # loaded without it; the lock left as it was
    alive = SPL.CachedRunner(SGW.make_runner(str(tmp_path / "alive"), 0.0), workers=1)
    alive._gate = held
    monkeypatch.setattr(alive, "_workers_alive", lambda: True)
    t = threading.Thread(target=alive._own_world, daemon=True)
    t.start()
    t.join(1.0)
    assert t.is_alive() and SPL.lazy_world(alive.inner)       # a live worker's lock is waited for
    held.release()
    t.join(5.0)
    assert not t.is_alive() and not SPL.lazy_world(alive.inner) and not held.locked()


def test_a_world_load_that_raises_in_the_initializer_is_left_to_the_first_call(tmp_path):
    """Q-273 (3): a load refused in a worker's initializer neither breaks the pool nor is swallowed: the worker's first
    call loads again and its refusal is raised at the survey's call (a refusal, never `WorkerCrashed`); in-process,
    `load_world_staggered` returns False on the refusal and acts on no runner without a lazy world or without a gate."""
    import threading

    import stagger_world as SGW

    from extended import search_space as SS

    rn = SGW.make_runner(str(tmp_path / "unit"), 0.0, fail=True)
    assert SPL.lazy_world(rn) and SPL.load_world_staggered(rn, threading.Lock()) is False and SPL.lazy_world(rn)
    ok = SGW.make_runner(str(tmp_path / "unit_ok"), 0.0)
    assert SPL.load_world_staggered(ok, None) is False and SPL.lazy_world(ok)
    assert SPL.load_world_staggered(ok, threading.Lock()) is True and not SPL.lazy_world(ok)
    assert SPL.load_world_staggered(ok, threading.Lock()) is False                   # loaded once
    assert not SPL.lazy_world(object())
    p = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0)
    part = {"id": "stagger_world:make_runner", "params": {"log": str(tmp_path / "pool"), "load_s": 0.0, "fail": True}}
    cr = SPL.CachedRunner(SGW.make_runner(str(tmp_path / "inner"), 0.0), part=part, fixture=True, workers=2)
    try:
        st, err = cr._map([[("table_keys", ({"d": 1}, p))]])[0][0]
    finally:
        cr.close()
    assert st == "err" and isinstance(err, SGW.LoadRefused) and SGW.LOAD_TEXT in str(err), (st, err)


def test_the_survey_runner_loads_its_world_lazily_so_the_stagger_acts_on_it():
    """Q-273 (3): the declared runner part (`survey_parts.make_runner`, a `survey_runner.DesignRunner`) has a lazy
    world the stagger sees (`lazy_world`, read statically: no load is made here)."""
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as WK

    # m-3: not the pilot's role; the runner admits only the survey's coin role and the pilot's (the tests' role is
    # refused by `DesignRunner`), so the coin role, as the other runner unit tests take it -- nothing is drawn here
    rn = SP.make_runner(coin_role=SVS.COIN_ROLE, side_rules=dict(RN.SIDE_RULES),
                        source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": WK.slot(14, 30)}})
    assert SPL.lazy_world(rn) and rn._world is None

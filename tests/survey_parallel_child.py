"""Q-247's child process for `tests/test_survey_parallel.py`: one fixture-pinned survey on the synthetic world
(`tests/survey_parallel_world.py`), serial or parallel, with or without a checkpoint, resumed or not -- and, with
`--kill-after N`, **killed** in the middle of the run: after the N-th journal record it writes the first half of the
next record (a torn tail) and leaves by `os._exit`, as a crash or a killed process leaves (no handler runs, nothing is
flushed by Python, no failure record). Prints one JSON line: the outcome's paths and the parallel counts.

    python tests/survey_parallel_child.py --root R --decl D --out O [--ckpt C] [--workers 2] [--kill-after 7] [--resume]
        [--mutant real-ahead-everywhere]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parent), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")

KILLED = 9


def writer(df, name, *, script, seed, parameters, results_dir, **kw):
    d = Path(results_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.csv"
    p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    m = d / f"{name}.csv.manifest.json"
    m.write_text(json.dumps({"script": script, "seed": seed, "parameters": parameters, **kw}, sort_keys=True,
                            default=str), encoding="utf-8")
    return p, m


def variants(rows, results_dir):
    p = Path(results_dir) / "variants.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    return p


def kill_after(SPL, n: int) -> None:
    """The journal's `append` wrapped: the n-th record written whole, the next one torn in half, then `os._exit`."""
    real = SPL.Journal.append
    seen = {"n": 0}

    def append(self, key, method, value):
        if seen["n"] >= n:
            import io
            import pickle
            import struct
            import zlib

            payload = zlib.compress(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL), 1)
            body = json.dumps([key, method]).encode("utf-8")
            rec = struct.pack(">I", len(body)) + body + struct.pack(">Q", len(payload)) + payload
            whole = SPL.MAGIC + struct.pack(">Q", len(rec)) + b"\0" * 32 + rec
            self._fh.write(whole[:max(1, len(whole) // 2)])
            self._fh.flush()
            os.fsync(self._fh.fileno())
            import multiprocessing as mp

            pids = sorted(int(c.pid) for c in mp.active_children())       # the workers left behind by the kill
            (self.folder.parent / f"{self.folder.name}.killed_workers.json").write_text(json.dumps(pids))
            sys.stdout.flush()
            os._exit(KILLED)
        real(self, key, method, value)
        seen["n"] += 1

    SPL.Journal.append = append


def kill_worker_after(SPL, n: int) -> None:
    """The journal's `append` wrapped: after the n-th record, one pool worker killed outright (as the operating system
    kills a process out of memory) and the run left to go on -- the survey meets the broken pool at its next call."""
    real = SPL.Journal.append
    seen = {"n": 0}

    def append(self, key, method, value):
        real(self, key, method, value)
        seen["n"] += 1
        if seen["n"] == n:
            import multiprocessing as mp

            kids = sorted(mp.active_children(), key=lambda c: c.pid)
            (self.folder.parent / f"{self.folder.name}.killed_worker.json").write_text(
                json.dumps([int(c.pid) for c in kids[:1]]))
            if kids:
                kids[0].kill()
                kids[0].join(30)

    SPL.Journal.append = append


def _real_ahead_everywhere(SV, SPL) -> None:
    """Q-273 (1)'s mutant: the prefetch computes the real path ahead on every role, the plateau's too (before Q-273)."""
    SV.NO_FLOOR_ROLES = frozenset()


#: the mutants a test may plant in the survey's process (`--mutant`)
MUTANTS = {"real-ahead-everywhere": _real_ahead_everywhere}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--decl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ckpt")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--kill-after", type=int)
    ap.add_argument("--kill-worker-after", type=int)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--mutant", choices=list(MUTANTS))
    a = ap.parse_args(argv)
    import survey_world as W

    W.load_w42(patch_shas=False)
    from extended import survey as SV
    from extended import survey_parallel as SPL

    if a.mutant is not None:
        MUTANTS[a.mutant](SV, SPL)
    if a.kill_after is not None:
        kill_after(SPL, a.kill_after)
    if a.kill_worker_after is not None:
        kill_worker_after(SPL, a.kill_worker_after)
    E = SV.Engine.default()
    decl = Path(a.decl)
    with W.world_w42_shas():
        SV.ROOT = Path(a.root)
        try:
            got = SV.run_survey(decl, results_dir=Path(a.out), name="F-99_survey", pin_fixture=SV.fixture_pin(decl),
                                engine=E, writer=writer, variants_writer=variants, workers=a.workers,
                                checkpoint_dir=a.ckpt, resume=a.resume)
        except SV.SurveyRefused as e:
            print(json.dumps({"refused": type(e).__name__, "message": str(e)}), flush=True)
            return 3
    print(json.dumps({"finalists": len(got.finalists), "list": str(got.list_path), "readings": str(got.readings_path),
                      "candidates": str(got.candidates_path), "variants": str(got.variants_path),
                      "list_sha256": got.list_sha256, "counts": got.counts}, sort_keys=True, default=str), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

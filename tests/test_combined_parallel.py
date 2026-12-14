"""Q-299 (E-418): the combined survey's run made safe to run for days -- parallel and resumable as F-13's survey is
(`extended/survey_parallel.py`'s journal, worker count and resume, at the combined reader's calls:
`combined_engine.CachedReader`), the once-record written only after every construction, the flatten stress smoked
before it, a late refusal keeping its readings, the memory logged and planned. On the synthetic world only
(`tests/combined_parallel_world.py`), each run in its own process (`tests/combined_parallel_child.py`), every folder a
temporary one; never the bar store, never an outcome.

* **The identity**: the plain serial run (the procedure over the bare reader, no wrapper, no journal), the checkpointed
  serial run, the run at two workers, a run killed mid-screen and resumed, and a run whose worker died and was resumed
  -- the readings, the finalists, the outcome and the variants rows **byte for byte** equal. **Its positive control**:
  a world whose cells read the process's own call count (impure) differs at two workers from its plain run.
* **The kill**: no output, no end mark, the hold left by a dead pid (refused, never taken over; removed by hand), the
  workers gone with their parent; the resume replays exactly the records written whole and appends its line to the
  once-record.
* **The refusals**: a resume naming another declaration, under another commit, or against another once-line; a resume of
  an ended run; a late refusal (spent: its end mark, its failure record, **its readings**, its variants rows).
* **A worker's death** is a crash (no end mark, no failure record), noted in the checkpoint, resumable.
* **Q-299 (2)**: a construction that fails (the reader, the pre-gate rows, the flatten smoke) leaves no once-marker, no
  once-line and no checkpoint; a run that holds writes its once-line after the smoke.
* **Q-299 (3)**: the flatten smoke on the toy world (`smoke`), and the real reader's construction (`realbuild`).
* **Q-299 (5)**: one `combined-survey-rss:` line a call computed; the lock's `--mem-gb` from the cost file's rows.
* **Q-299 fix round 1** (the red team's minors, the lead's rulings): m-1 the draft names no run in parts; m-2 a run's
  once-record closed by its end (a closing row), a killed run open until resumed to its end, an open run refusing every
  new combined run at the preflight (`openrun`); m-3 the read-ledger lines counted by the run's ids across a resume,
  a construction's read included; m-4 a stale checkpoint folder refused before the once-record; m-7 the engine reader
  itself at one and two workers, its cached baselines and a runner's refusal (`engine`); m-9 one BLAS thread forced and
  bound in the header; m-11 a base that is not plain JSON refused.

No seed: the synthetic world draws nothing.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHILD = HERE / "combined_parallel_child.py"
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
OUTS = ("combined_survey_readings.csv", "combined_survey_finalists.csv", "combined_survey_outcome.csv",
        "variants.jsonl")
KILL_AFTER = 20                                     # mid-screen: the screen reads 48 cells and two sizes' baselines
SHA = hashlib.sha256(DRAFT.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
OOM_CELL = "S3=2000|S2=flat|A14=off|set=2"


def child(cmd: str, tmp: Path, out: Path | None = None, *args: str,
          env_over: dict | None = None) -> tuple[int, str, dict]:
    argv = [sys.executable, str(CHILD), cmd, "--tmp", str(tmp)] + (["--out", str(out)] if out else []) + list(args)
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.update(env_over or {})
    for k in ("S2X_SURVEY_WORKERS", "S2X_SURVEY_RESUME", "S2X_RUN_ID"):
        env.pop(k, None)
    log = tmp / f"{cmd}_{(out.parent.name if out else 'x')}_{len(list(tmp.glob('*.log')))}.log"
    with open(log, "w", encoding="utf-8") as fh:               # a file, never a pipe (a worker could hold it open)
        p = subprocess.run(argv, stdout=fh, stderr=subprocess.STDOUT, text=True, env=env, timeout=600, cwd=ROOT)
    text = log.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.startswith("{")]
    return p.returncode, text, (json.loads(lines[-1]) if lines else {})


def outputs(out: Path) -> dict[str, bytes]:
    return {o: (out / o).read_bytes() for o in OUTS if (out / o).exists()}


def _alive(pid: int) -> bool:
    from extended import survey_parallel as SPL

    return SPL.pid_alive(pid)


def _left_alive(pids, wait_s: float = 30.0) -> list[int]:
    import time

    end = time.monotonic() + wait_s
    while True:
        left = [p for p in pids if _alive(p)]
        if not left or time.monotonic() > end:
            return left
        time.sleep(0.5)


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    t = tmp_path_factory.mktemp("q299")
    r: dict = {"t": t}
    assert child("pregate", t)[0] == 0
    r["plain"] = child("plain", t, t / "plain" / "out")
    r["ser"] = child("run", t, t / "ser" / "out")
    r["par"] = child("run", t, t / "par" / "out", "--workers", "2")
    # the kill, mid-screen, at two workers
    res = t / "res" / "out"
    ck = t / "res" / "ck" / SHA
    r["kill"] = child("run", t, res, "--workers", "2", "--kill-after", str(KILL_AFTER))
    r["kill_wrote"] = sorted(p.name for p in res.glob("*")) if res.exists() else []
    r["kill_marks"] = sorted(p.name for p in ck.glob("*.json"))
    r["killed_workers"] = json.loads((t / "res" / "ck" / f"{SHA}.killed_workers.json").read_text(encoding="utf-8"))
    S = _script()
    r["open_after_kill"] = S.open_runs(t / "res" / "once" / "combined_survey_once.jsonl", t / "res" / "ck")
    r["orphans"] = _left_alive(r["killed_workers"])
    r["held"] = child("run", t, res, "--resume", "self")
    (ck / "running.json").unlink()                        # the lead checks the holder is dead and removes it by hand
    r["other_decl"] = child("run", t, res, "--resume", "f" * 64)
    r["other_commit"] = child("run", t, res, "--resume", "self", "--commit", "c1")
    marker = t / "res" / "once" / "combined_survey_once" / f"{SHA}.json"
    good = marker.read_bytes()
    marker.write_bytes(good.replace(b'"go_row": "E-999"', b'"go_row": "E-998"'))
    r["other_once"] = child("run", t, res, "--resume", "self")
    marker.write_bytes(good)
    r["resume"] = child("run", t, res, "--resume", "self", "--workers", "2")
    r["once_log"] = (t / "res" / "once" / "combined_survey_once.jsonl").read_text(encoding="utf-8")
    r["open_after_resume"] = S.open_runs(t / "res" / "once" / "combined_survey_once.jsonl", t / "res" / "ck")
    r["again"] = child("run", t, res, "--resume", "self")
    r["ended_ser"] = child("run", t, t / "ser" / "out", "--resume", "self")
    # a worker's death (its MemoryError) at two workers, then resumed serially
    w = t / "wcrash" / "out"
    r["wcrash"] = child("run", t, w, "--workers", "2", "--world-kw", json.dumps({"oom_at": OOM_CELL}))
    r["wcrash_wrote"] = sorted(p.name for p in w.glob("*")) if w.exists() else []
    r["wcrash_marks"] = sorted(p.name for p in (t / "wcrash" / "ck" / SHA).glob("*.json"))
    r["wresume"] = child("run", t, w, "--resume", "self", "--world-kw", json.dumps({"oom_at": OOM_CELL}))
    # a late refusal
    r["late"] = child("run", t, t / "late" / "out", "--world-kw", json.dumps({"refuse_at": "deciding"}))
    r["late_resume"] = child("run", t, t / "late" / "out", "--resume", "self",
                             "--world-kw", json.dumps({"refuse_at": "deciding"}))
    # the positive control: an impure world differs at two workers
    imp = json.dumps({"impure": True})
    r["imp_plain"] = child("plain", t, t / "imp_plain" / "out", "--world-kw", imp)
    r["imp_par"] = child("run", t, t / "imp_par" / "out", "--workers", "2", "--world-kw", imp)
    # Q-299 (2): constructions that fail
    r["fail_build"] = child("run", t, t / "fb" / "out", "--world-kw", json.dumps({"fail_build": True}))
    r["fail_smoke"] = child("run", t, t / "fs" / "out", "--smoke-fail")
    r["fail_pregate"] = child("run", t, t / "fp" / "out", "--no-pregate")
    # fix round 1, m-4: a checkpoint folder there before a fresh run's once-record
    (t / "stale" / "ck" / SHA).mkdir(parents=True)
    r["stale"] = child("run", t, t / "stale" / "out")
    # m-3: a construction's read under each run id, the run killed and resumed; another run's line counted by none
    led = t / "led"
    led.mkdir()
    ledger = led / "ledger.jsonl"
    ledger.write_text(json.dumps({"who": {"run_id": "other@0"}, "what": "planted"}) + "\n", encoding="utf-8")
    lk = ("--ledger", str(ledger), "--plant-read")
    r["led_kill"] = child("run", t, led / "out", "--kill-after", str(KILL_AFTER), "--run-id", "r@1", *lk)
    (led / "ck" / SHA / "running.json").unlink()
    r["led_resume"] = child("run", t, led / "out", "--resume", "self", "--run-id", "r@2", *lk)
    # m-9: launched with two BLAS threads, the run forces one and binds it
    r["thr"] = child("run", t, t / "thr" / "out", env_over={"OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2"})
    yield r


def test_every_mode_gives_the_plain_serial_runs_bytes(runs):
    t = runs["t"]
    for k in ("plain", "ser", "par"):
        assert runs[k][0] == 0, runs[k][1][-3000:]
    assert runs["plain"][2]["finalists"] >= 1, "a vacuous identity: no finalist"
    want = outputs(t / "plain" / "out")
    assert set(want) == set(OUTS)
    for k in ("ser", "par", "res", "wcrash"):
        got = outputs(t / k / "out")
        assert got == want, (k, [o for o in OUTS if got.get(o) != want.get(o)])
    assert "combined-survey-parallel: 2 workers" in runs["par"][1]
    counts = json.loads(next(ln for ln in runs["par"][1].splitlines()
                             if ln.startswith("combined-survey-counts: ")).split(": ", 1)[1])
    assert counts["prefetched"] > 0 and counts["computed"] == 0, counts      # the readings were read in the workers


def test_the_identitys_positive_control_an_impure_world_differs(runs):
    t = runs["t"]
    assert runs["imp_plain"][0] == 0 and runs["imp_par"][0] == 0, (runs["imp_plain"][1][-2000:],
                                                                    runs["imp_par"][1][-2000:])
    a, b = outputs(t / "imp_plain" / "out"), outputs(t / "imp_par" / "out")
    assert a["combined_survey_readings.csv"] != b["combined_survey_readings.csv"]


def test_a_killed_run_writes_nothing_and_resumes_from_its_whole_records(runs):
    code, log, _ = runs["kill"]
    assert code == 9, log[-2000:]                                # killed: no handler ran
    assert runs["kill_wrote"] == [], runs["kill_wrote"]
    assert "ended.json" not in runs["kill_marks"] and "emitting.json" not in runs["kill_marks"]
    assert "running.json" in runs["kill_marks"]                 # the dead holder's hold, left
    assert runs["killed_workers"] and runs["orphans"] == [], (runs["killed_workers"], runs["orphans"])
    code, log, out = runs["held"]
    assert code == 3 and "not running" in out["message"] and "never taken over" in out["message"], log[-2000:]
    code, log, _ = runs["resume"]
    assert code == 0, log[-3000:]
    assert f"{KILL_AFTER} calls replayed first" in log
    lines = [json.loads(x) for x in runs["once_log"].splitlines() if x.strip()]
    assert len(lines) == 3 and lines[1]["resume"] is True and lines[1]["replay_records"] == KILL_AFTER
    assert lines[2]["closed"] == "done" and lines[2]["declaration_sha256"] == SHA          # m-2: closed at its end
    assert runs["open_after_kill"] == [SHA] and runs["open_after_resume"] == [], (runs["open_after_kill"],
                                                                                  runs["open_after_resume"])
    counts = json.loads(next(ln for ln in log.splitlines() if ln.startswith("combined-survey-counts: ")).split(": ", 1)[1])
    assert counts["replayed"] == KILL_AFTER, counts


def test_a_resume_refuses_another_declaration_commit_or_once_line(runs):
    code, log, out = runs["other_decl"]
    assert code == 3 and "not this declaration" in out["message"], log[-2000:]
    code, log, out = runs["other_commit"]
    assert code == 3 and "commit: saved 'c0', now 'c1'" in out["message"], log[-2000:]
    code, log, out = runs["other_once"]
    assert code == 3 and "not the checkpoint's once-line" in out["message"], log[-2000:]
    # each refusal released the hold: the next resume was not refused as held
    assert "held" not in runs["other_commit"][2]["message"] and "held" not in runs["other_once"][2]["message"]


def test_an_ended_run_is_never_resumed(runs):
    for k in ("again", "ended_ser"):
        code, log, out = runs[k]
        assert code == 3 and "ended run or an emit begun" in out["message"], (k, log[-2000:])


def test_a_workers_death_is_a_resumable_crash_never_a_refusal(runs):
    code, log, out = runs["wcrash"]
    assert code == 5 and "crashed" in out, log[-3000:]
    assert "combined-survey-crashed:" in log
    assert runs["wcrash_wrote"] == [] and "ended.json" not in runs["wcrash_marks"]
    crashes = json.loads((runs["t"] / "wcrash" / "ck" / SHA / "crashes.json").read_text(encoding="utf-8"))
    assert len(crashes) == 1 and crashes[0]["method"] == "cell", crashes
    code, log, _ = runs["wresume"]
    assert code == 0, log[-3000:]


def test_a_late_refusal_is_spent_and_keeps_its_readings(runs):
    import pandas as pd

    t = runs["t"] / "late"
    code, log, out = runs["late"]
    assert code == 3 and "planted: a refusal at the deciding size" in out["message"], log[-2000:]
    assert not out["notes"], out["notes"]
    rd = pd.read_csv(t / "out" / "combined_survey_readings.csv")
    assert list(rd["role"]).count("grid") == 48 and list(rd["role"]).count("baseline") == 12   # the screen, 2 sizes
    assert (t / "out" / "combined_survey_failure.csv").is_file() and (t / "out" / "variants.jsonl").is_file()
    ended = json.loads((t / "ck" / SHA / "ended.json").read_text(encoding="utf-8"))
    assert ended["how"] == "refused"
    last = json.loads((t / "once" / "combined_survey_once.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert last == {**last, "declaration_sha256": SHA, "closed": "refused"}                # m-2: a spent run closed
    code, log, out = runs["late_resume"]
    assert code == 3 and "ended run" in out["message"], log[-2000:]


def test_a_construction_that_fails_spends_nothing(runs):
    t = runs["t"]
    for k, d, why in (("fail_build", "fb", "construction fails"), ("fail_smoke", "fs", "flatten smoke fails"),
                      ("fail_pregate", "fp", "none.csv")):
        code, log, out = runs[k]
        assert code == 3 and why in out["message"], (k, log[-2000:])
        assert not (t / d / "once").exists() and not (t / d / "ck").exists(), k
        assert "combined-survey-once:" not in log
    # the control: a run that holds writes its once-record, after the smoke
    log = runs["ser"][1]
    assert (t / "ser" / "once" / "combined_survey_once" / f"{SHA}.json").is_file()
    assert log.index("combined-survey-smoke:") < log.index("combined-survey-once:")


def test_a_stale_checkpoint_folder_is_refused_before_the_once_record(runs):
    t = runs["t"] / "stale"
    code, log, out = runs["stale"]
    assert code == 3 and "m-4" in out["message"] and "exists before" in out["message"], log[-2000:]
    assert not (t / "once").exists() and "combined-survey-once:" not in log
    assert sorted(p.name for p in (t / "ck" / SHA).iterdir()) == []                      # nothing written into it


def test_the_read_ledger_lines_are_counted_by_the_runs_ids_across_its_resume(runs):
    t = runs["t"] / "led"
    assert runs["led_kill"][0] == 9 and runs["led_resume"][0] == 0, runs["led_resume"][1][-3000:]
    params = json.loads((t / "out" / "combined_survey_outcome.csv.manifest.json").read_text(encoding="utf-8"))[
        "parameters"]
    # one construction's read a segment (the smoke's, before the old count's start), the other run's line not counted
    assert params["read_ledger_lines"] == 2 and params["read_ledger_basis"] == {"run_ids": ["r@1", "r@2"]}, params
    ser = json.loads((runs["t"] / "ser" / "out" / "combined_survey_outcome.csv.manifest.json").read_text(
        encoding="utf-8"))["parameters"]
    assert ser["read_ledger_basis"].startswith("this process's lines since its first act"), ser["read_ledger_basis"]


def test_one_blas_thread_is_forced_and_bound_in_the_header(runs):
    import re

    one = {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    for k in ("ser", "thr"):
        assert runs[k][0] == 0, runs[k][1][-2000:]
        head = json.loads((runs["t"] / k / "ck" / SHA / "header.json").read_text(encoding="utf-8"))
        assert head["blas_threads"] == one, (k, head.get("blas_threads"))
    for rel in ("extended/combined_engine.py", "scripts/combined_survey_run.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert not re.search(r'environ\.setdefault\(\s*_?k\s*,\s*"1"\s*\)', text), rel
    from extended import combined_engine as CE

    saved = {k: os.environ.get(k) for k in one}
    try:
        os.environ["OMP_NUM_THREADS"] = "2"
        assert CE.force_one_thread() == one and os.environ["OMP_NUM_THREADS"] == "1"
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_an_open_run_refuses_every_new_combined_run(tmp_path):
    code, log, out = child("openrun", tmp_path)
    assert code == 0 and out.get("ok"), (out.get("problems"), log[-3000:])


def test_the_engine_reader_itself_at_one_and_two_workers(tmp_path):
    code, log, out = child("engine", tmp_path)
    assert code == 0 and out.get("ok"), (out.get("problems"), log[-3000:])


def test_a_base_that_is_not_plain_json_is_refused():
    from extended import combined_engine as CE

    base = {"a.on": "on", "b": 1.5, "c": 2, "d": None}
    assert CE.real_part("prereg/x.md", base)["kwargs"]["base"] == base
    for bad in ({**base, "e": (1, 2)}, {**base, "f": float("nan")}, {**base, 3: "int key"}):
        with pytest.raises(CE.EngineRefused, match="m-11"):
            CE.real_part("prereg/x.md", bad)


def test_one_rss_line_a_call_computed(runs):
    log = runs["par"][1]
    counts = json.loads(next(ln for ln in log.splitlines() if ln.startswith("combined-survey-counts: ")).split(": ", 1)[1])
    rss = [json.loads(ln.split(": ", 1)[1]) for ln in log.splitlines() if ln.startswith("combined-survey-rss: ")]
    assert len(rss) == counts["prefetched"] + counts["sent"] + counts["computed"] > 0
    assert all("survey" in x and "worker" in x and x["worker"]["peak_private_gb"] >= 0 for x in rss)
    ser = runs["ser"][1]
    assert sum(ln.startswith("combined-survey-rss: ") for ln in ser.splitlines()) > 0


def test_the_flatten_smoke_on_the_toy_world(tmp_path):
    code, log, out = child("smoke", tmp_path)
    assert code == 0 and out.get("ok"), (out.get("problems"), log[-3000:])
    assert "not the registered four built under this rule" in out["planted"]


def test_the_real_readers_construction(tmp_path):
    code, log, out = child("realbuild", tmp_path)
    assert code == 0 and out.get("ok"), (out.get("problems"), log[-3000:])


# ------------------------------------------------------------------------------------------------ the memory plan


def _script():
    s = importlib.util.spec_from_file_location("_combined_survey_run_mem", ROOT / "scripts" / "combined_survey_run.py")
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


def test_the_locks_mem_gb_is_read_from_the_measured_peak(tmp_path):
    S = _script()
    assert S.mem_gb(1, 3.2) == 4 and S.mem_gb(2, 3.2) == 10 and S.mem_gb(1, 2.0) == 2
    with pytest.raises(S.RunRefused):
        S.mem_gb(1, 0.0)
    rows = ["kind,label,metric,value", "machine,peak:at_measured_sizes,peak_gb_a_worker,2.5",
            "call,world,private_peak_mb,3072.0", "call,world,wall_s,1.0"]
    p = tmp_path / "cost.csv"
    p.write_text("\n".join(rows) + "\n", encoding="utf-8")
    got = S.mem_plan(p, 2)
    assert got["peak_gb_a_worker"] == 3.0 and got["mem_gb"] == 9       # the larger peak; three processes
    p.write_text("\n".join(rows[:2] + rows[3:]) + "\n", encoding="utf-8")     # planted: a row missing
    with pytest.raises(S.RunRefused):
        S.mem_plan(p, 1)
    p.write_text("\n".join(rows + rows[1:2]) + "\n", encoding="utf-8")        # planted: a row doubled
    with pytest.raises(S.RunRefused):
        S.mem_plan(p, 1)
    assert "--mem-gb <the figure --mem-plan prints>" in (ROOT / "scripts" / "combined_survey_run.py").read_text(
        encoding="utf-8") and "--mem-gb 3" not in (ROOT / "scripts" / "combined_survey_run.py").read_text(
        encoding="utf-8")


def test_the_drafts_wall_clock_line_names_the_worker_count_the_code_supports():
    import re

    flat = " ".join(DRAFT.read_text(encoding="utf-8").split())
    assert "`survey_parallel.WORKERS_ENV`" in flat and "`combined_engine.CachedReader`" in flat
    # fix round 1, m-1: no run in parts anywhere -- one clean run, resumed, its T(w) read against the review line
    bad = re.findall(r"[^.]{0,60}(?:\bin parts\b|\beach part\b|clean parts|disjoint start ranges)[^.]{0,40}", flat)
    assert not bad, bad
    assert "5. **The survey** on the search years only, **one clean run**" in flat
    assert "never begun again, and each resume is watched to its exit" in flat
    assert "**The survey is one clean run of T(w) hours at the worker count of record**" in flat
    assert "read against E-326's 48-hour line, a review line (E-418" in flat
    assert "(r10's `machine` rows)" not in flat and "`results/q297_pilot_cost_r2.csv`'s rows that" in flat
    # m-2 and m-6: the interrupt's status, the smoke and the once-record named
    assert "An interrupt (Ctrl-C) leaves the run resumable" in flat
    assert "**The flatten smoke and the once-record** (Q-299)" in flat and "- **The flatten smoke** (section 6" in flat


def test_a_reader_key_is_canonical_and_names_its_call():
    from extended import combined_engine as CE
    from extended import combined_space as CSP

    c = CSP.Cell(2000.0, "table", "off", 1)
    assert CE.reader_key("cell", c, "screen") == CE.reader_key("cell", CSP.Cell(2000.0, "table", "off", 1), "screen")
    assert CE.reader_key("cell", c, "screen") != CE.reader_key("cell", c, "deciding")
    assert CE.reader_key("cell", c, "plateau") != CE.reader_key("plateau", c)
    with pytest.raises(CE.EngineRefused):
        CE.reader_key("control_diff")

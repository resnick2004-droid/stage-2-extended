"""Synthetic unit tests for `scripts/h3a_a2_diag.py` (Q-187: the failure protocol's component in isolation for
H3-A's slot A2).

**Seeds (B-3):** every draw is the tests' seed in the tests' part (`three_way_seeds.issue("tests")`), passed as the
roles; tiny S1 toys only (`test_h3a_run`'s `TINY_X`, A2's settings). Never reads bars or writes `results/`; the CLI's
refusal runs in a subprocess, so `extended.results` is never imported in the fast-tier process (Q-204).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from extended import h3a_report as REP
from extended import three_way_h3a as H
from extended import three_way_journey as J
from extended import three_way_redraw as RD
from extended import three_way_runner as R
from extended import three_way_s1 as S1
from extended import three_way_seeds as S
from scripts import h3a_a2_diag as DIAG
from scripts import h3a_run as HR

ROOT = Path(__file__).resolve().parent.parent
TP = S.PARTS["tests"]
ROLES = ("tests", "tests")
TINY_X = S1.S1Params(n_sessions=75, vol_mean=6.0, phi=0.9, vol_sd=0.15, regime_amp=0.0, rate=0.3, rate_beta=1.0,
                     hold_mean=30.0, hold_stop=40.0, time_limit=90.0)
STARTS = (0, 1)
M, JP = 200, 20


def _history_with_a_walk() -> int:
    """The first tests' history whose A2 schedules hold an R-10 walk inside a start's window (the program's branching
    beyond the race's two outcomes is then exercised)."""
    seed = S.issue("tests")
    for h in range(60):
        hist = S1.generate(seed, TP, h, TINY_X)
        for spec in H.A2_PAIR:
            sch = S1.schedule(spec, hist)
            if any(t.law == "walk" and t.session < STARTS[-1] + H.HORIZON for t in sch.trades):
                return h
    raise AssertionError("no tests' history with a walk in its windows")


@pytest.fixture(scope="module")
def walk_history() -> int:
    return _history_with_a_walk()


def _task(h: int, cap: float = 1e9, starts=STARTS) -> HR.HistoryTask:
    return DIAG.a2_task(h, part_id=TP, roles=ROLES, M=M, starts=starts, j_prime=JP, s1_params=TINY_X, cap_mb=cap)


def _originals():
    return (HR.unit_values, HR.exact_arm, HR.exact_moments, HR._merge_paid, REP.size_counts, R.exact_centres,
            J.simulate, J.expect, J._trade_dp, J._merge, J.Lanes.__dict__["concat"], RD.walk_law, HR._lean_trade,
            HR._lean_session, HR.expect_lean, HR.exact_centres_lean)


@pytest.fixture(scope="module")
def traced(walk_history):
    lines: list[dict] = []
    before = _originals()
    rec, trace = DIAG.diagnose(_task(walk_history), abort_mb=1e9, emit=lines.append)
    return rec, trace, lines, before


def test_the_traced_path_is_the_runs_path_and_every_hook_is_restored(traced, walk_history) -> None:
    """Outcome-neutral instrumentation: `a2_history` under the trace gives the record the plain call gives (rows,
    premises, centres, failures at the fill), and every wrapped function is the original again afterwards."""
    rec, _, _, before = traced
    after = _originals()
    assert all(a is b for a, b in zip(after, before))
    plain = HR.a2_history(_task(walk_history))
    assert rec["rows"] == plain["rows"] and len(rec["rows"]) == 18
    assert [repr(p) for p in rec["premise"]] == [repr(p) for p in plain["premise"]]      # NaN-aware
    assert rec["beside"] == plain["beside"] and rec["fill"] == plain["fill"]


def test_the_lines_carry_sizes_only_in_the_paths_order(traced) -> None:
    """Every printed line's keys are in `SIZE_KEYS` (no value, centre, count or premise result); the stages come in
    `a2_history`'s order; a start line a start of each simulation and each exact program (both arms in the centres)."""
    _, _, lines, _ = traced
    for ln in lines:
        assert set(ln) <= DIAG.SIZE_KEYS, set(ln) - DIAG.SIZE_KEYS
        for t in ln.get("top", []):
            assert set(t) <= DIAG.SIZE_KEYS
    stages = [(ln["stage"], ln["schedule"]) for ln in lines if ln["kind"] == "stage"]
    assert stages == [("mc", "a2_x1"), ("mc", "a2_x2"), ("exact", "a2_x1"), ("exact", "a2_x2"),
                      ("centres", "a2_x1-a2_x2"), ("counts", "")]
    starts = [ln for ln in lines if ln["kind"] == "start"]
    by = {}
    for ln in starts:
        by.setdefault(ln["stage"], []).append(ln["start"])
    assert by["mc"] == list(STARTS) * 2 and by["exact"] == list(STARTS) * 2
    assert sorted(by["centres"]) == sorted(list(STARTS) * 2)
    assert all(ln["lanes"] == M for ln in starts if ln["stage"] == "mc")
    hist = [ln for ln in lines if ln["kind"] == "history"]
    assert len(hist) == 1 and hist[0]["rows_n"] == 18 and hist[0]["run_refusal"] == "" and not hist[0]["aborted"]


def test_the_state_counts_are_the_programs_own(traced, walk_history) -> None:
    """Each centres start's largest merged state count equals `three_way_journey.expect`'s own `states` (computed
    apart, untraced); the states before a merge are at least those after; the walks in a window are counted from the
    schedule apart; a window with a walk reads a walk law with more outcomes than the race's two."""
    _, _, lines, _ = traced
    seed = S.issue("tests")
    hist = S1.generate(seed, TP, walk_history, TINY_X)
    sch = {s.name: S1.schedule(s, hist) for s in H.A2_PAIR}
    seen_walk = False
    for ln in (x for x in lines if x["kind"] == "start" and x["stage"] in ("exact", "centres")):
        assert ln["max_states_pre_merge"] >= ln["max_states_post_merge"] >= 1
        sc = sch[ln["schedule"]]
        walks = sum(1 for t in sc.trades if t.law == "walk" and ln["start"] <= t.session < ln["start"] + H.HORIZON)
        assert ln["walks_in_window"] == walks
        if walks:
            seen_walk = True
            assert ln["max_walk_outcomes"] > 2 and ln["max_walk_laws_a_trade"] >= 1
        if ln["stage"] == "centres":
            want = J.expect(sc, H.TOY_RULES_EXACT, ln["start"], H.HORIZON, block_sessions=TINY_X.n_sessions,
                            budget=H.BUDGET)["states"]
            assert ln["max_states_post_merge"] == want
    assert seen_walk


def test_the_diagnostic_stop_refuses_at_its_first_sample_and_names_the_stage(walk_history) -> None:
    """A positive control of the stop: at 1 MB the first sample (the first simulated start) refuses, recorded as
    `a2_history` records a memory refusal (no rows), the stage printed as aborted and the history's line naming where."""
    if not np.isfinite(DIAG._READ()):     # Q-266: the stop reads the working set, Windows' psapi; NaN elsewhere
        pytest.skip("psapi is Windows': the diagnostic's memory stop has no reading here")
    lines: list[dict] = []
    before = _originals()
    rec, trace = DIAG.diagnose(_task(walk_history, cap=1.0), abort_mb=1.0, emit=lines.append, trace_malloc=False)
    summ = DIAG.history_summary(rec)
    assert trace.aborted == "mc/simulate"
    assert summ["run_refusal"] == "memory" and summ["rows_n"] == 0 and "diagnostic's stop" in summ["memory_detail"]
    st = [ln for ln in lines if ln["kind"] == "stage"]
    assert len(st) == 1 and st[0]["aborted"] and st[0]["abort_where"] == "mc/simulate"
    assert all(a is b for a, b in zip(_originals(), before))


def test_retention_after_a_history_is_measured_and_a_planted_leak_is_seen(walk_history, monkeypatch) -> None:
    """The diagnosis's claim that nothing outlives a history: after a warm-up, a second history's traced memory after
    it is within a fraction of a megabyte of before; with a planted leak (a 4 MB array kept by a hook across the
    history) the same reading sees it."""
    one = (STARTS[0],)
    DIAG.diagnose(_task(walk_history, starts=one), abort_mb=1e9, emit=lambda r: None, exact=True, frames=1)
    lines: list[dict] = []
    DIAG.diagnose(_task(walk_history, starts=one), abort_mb=1e9, emit=lines.append, exact=True, frames=1)
    clean = [ln for ln in lines if ln["kind"] == "history"][0]
    assert abs(clean["retained_traced_mb"]) < 0.5
    kept: list[np.ndarray] = []
    orig = HR.exact_arm

    def leaky(*a, **kw):
        kept.append(np.ones(2 ** 19))                       # 4 MB that outlive the history
        return orig(*a, **kw)
    monkeypatch.setattr(HR, "exact_arm", leaky)
    lines = []
    DIAG.diagnose(_task(walk_history, starts=one), abort_mb=1e9, emit=lines.append, exact=True, frames=1)
    leak = [ln for ln in lines if ln["kind"] == "history"][0]
    assert leak["retained_traced_mb"] > 7.5                 # two arms, 4 MB each
    assert [ln["stage"] for ln in lines if ln["kind"] == "stage"] == ["exact", "exact", "centres"]


def test_schedule_sizes_count_the_walks() -> None:
    seed = S.issue("tests")
    rows = DIAG.schedule_sizes(0, part_id=TP, role="tests", s1_params=TINY_X, starts=STARTS)
    hist = S1.generate(seed, TP, 0, TINY_X)
    assert [r["schedule"] for r in rows] == [s.name for s in H.A2_PAIR]
    for r, spec in zip(rows, H.A2_PAIR):
        assert set(r) <= DIAG.SIZE_KEYS
        sch = S1.schedule(spec, hist)
        walks = [t for t in sch.trades if t.law == "walk"]
        assert r["trades"] == len(sch.trades) and r["walks"] == len(walks)
        per = [sum(1 for t in walks if s <= t.session < s + H.HORIZON) for s in STARTS]
        assert r["walks_window_max"] == max(per) and r["windows_with_walks"] == sum(p > 0 for p in per)


def test_a_report_is_never_written_inside_the_checkout(tmp_path) -> None:
    for bad in (ROOT / "results" / "h3a_a2_diag.jsonl", ROOT / "diag.jsonl", ROOT):
        with pytest.raises(REP.H3ReportRefused, match="outside the checkout"):
            DIAG.check_report_path(bad)
    ok = tmp_path / "diag.jsonl"
    assert DIAG.check_report_path(ok) == ok.resolve()
    ok.write_text("x", encoding="utf-8")
    with pytest.raises(REP.H3ReportRefused, match="never replaces"):
        DIAG.check_report_path(ok)
    assert DIAG.check_report_path(None) is None


def test_the_reached_files_are_the_paths_own() -> None:
    files = DIAG.reached_files()
    for f in ("scripts/h3a_run.py", "extended/three_way_journey.py", "extended/three_way_runner.py",
              "extended/h3a_report.py", "docs/plans/scripts/three_way/three_way_arith.py",
              "extended/journey_measures.py"):
        assert f in files
    assert DIAG.SCRIPT not in files and DIAG.READER_FILE not in files                  # the reader is the mode's
    assert not any(f.startswith("vendor/") for f in files)


def test_the_cli_refuses_outside_a_clean_run_before_any_draw() -> None:
    """The gates come before any draw: outside a clean run (or at a path that is not the run's) the CLI refuses and
    prints no `DIAG ` line."""
    env = {k: v for k, v in os.environ.items() if k not in ("S2X_CLEAN_RUN", "S2X_LOCK_HOLDER")}
    env["OMP_NUM_THREADS"] = "1"
    proc = subprocess.run([sys.executable, str(ROOT / DIAG.SCRIPT), "--commit", "HEAD", "--sizes", ""], cwd=str(ROOT),
                          env=env, capture_output=True, text=True, timeout=120)
    out = proc.stdout + proc.stderr
    assert proc.returncode != 0 and "REFUSED (Q-187)" in out
    assert DIAG.PREFIX not in proc.stdout


def test_the_file_hash_is_the_runners_own_file(walk_history, tmp_path) -> None:
    """`rows_sha256` is the sha256 of the file the runner writes for the history: `run_a2` with a sink that writes
    each frame by the vendored writer's call (`to_csv(..., index=False)`) into a temporary folder gives the same hash."""
    import hashlib

    def sink(df, name, description, parameters):
        df.to_csv(tmp_path / f"{name}.csv", index=False)
    HR.run_a2(part_id=TP, roles=ROLES, sink=sink, histories=(walk_history,), M=M, starts=STARTS, j_prime=JP,
              s1_params=TINY_X, workers=1, cap_mb=1e9)
    want = hashlib.sha256((tmp_path / f"h3a_a2_h{walk_history:03d}.csv").read_bytes()).hexdigest()
    lines: list[dict] = []
    DIAG.diagnose(_task(walk_history), abort_mb=1e9, emit=lines.append, trace_malloc=False, start_lines=False)
    hist = [ln for ln in lines if ln["kind"] == "history"][0]
    assert hist["rows_sha256"] == want
    assert not [ln for ln in lines if ln["kind"] == "start"]


def test_a_reused_process_reproduces_each_history_bit_for_bit(walk_history) -> None:
    """The replication's premise: a history run after another in one process gives the file it gives alone (its
    sha256), and each line names its sequence and place."""
    lines: list[dict] = []
    code = DIAG.replicate((walk_history, walk_history + 1, walk_history), mode="fixed", make_task=_task,
                          abort_mb=1e9, emit=lines.append)
    hs = [ln for ln in lines if ln["kind"] == "history"]
    assert code == 0 and [ln["position"] for ln in hs] == [0, 1, 2]
    assert hs[0]["rows_sha256"] == hs[2]["rows_sha256"] != hs[1]["rows_sha256"]
    assert all(set(ln) <= DIAG.SIZE_KEYS for ln in lines)


def test_the_run_reader_is_called_at_every_guard_reading_and_leaves_its_classes_behind(walk_history, traced) -> None:
    """The mechanism, on the run's own reader (git's copy at the run's commit): the path reads memory once a simulated
    start, once a close of the exact program and of the centres (E-305) and once at the end -- 2 T + 4 T h + 1 for T
    starts and horizon h (the full path, untraced), 4 T h + 1 for the exact stages alone --, and with the run's reader every such reading stays
    traced after the history; with this commit's it does not."""
    try:
        run_read = DIAG.run_reader()
    except REP.H3ReportRefused:
        pytest.skip("the run's commit is not in this clone")
    if not np.isfinite(run_read()):
        pytest.skip("psapi is Windows'")
    lines: list[dict] = []
    DIAG.diagnose(_task(walk_history), abort_mb=1e9, emit=lines.append, mode="run", trace_malloc=False,
                  start_lines=False)
    full = [ln for ln in lines if ln["kind"] == "history"][0]
    # E-305: the centres read the guard after every close too (`exact_centres_lean(..., on_step=mem.check)`)
    assert full["procmem_calls"] == 2 * len(STARTS) + 4 * len(STARTS) * H.HORIZON + 1
    one = (STARTS[0],)
    calls = 4 * H.HORIZON + 1
    out = {}
    for mode in ("fixed", "run", "fixed"):
        lines = []
        DIAG.diagnose(_task(walk_history, starts=one), abort_mb=1e9, emit=lines.append, mode=mode, exact=True,
                      frames=1, start_lines=False)
        out[mode] = [ln for ln in lines if ln["kind"] == "history"][0]
    assert out["run"]["procmem_calls"] == out["fixed"]["procmem_calls"] == calls
    assert out["run"]["retained_traced_mb"] * 2 ** 20 > calls * 1024
    assert abs(out["fixed"]["retained_traced_mb"]) < 0.5
    fixed_full = [ln for ln in traced[2] if ln["kind"] == "history"][0]                # the fixture: this reader
    assert full["rows_sha256"] == fixed_full["rows_sha256"] != ""                      # the reader moves no record


def test_the_cli_children_print_sizes_only(walk_history, monkeypatch, capsys) -> None:
    """The CLI's two child kinds in-process, the gates and the task replaced by the tests' (the declared roles never
    drawn here): each prints `DIAG ` lines of `SIZE_KEYS` only and exits 0; the parent's setup line too."""
    import json
    monkeypatch.setattr(DIAG, "check_gates", lambda commit, root=ROOT: "0" * 40)
    task = _task(walk_history)                              # built before the patch (`_task` calls `a2_task`)
    monkeypatch.setattr(DIAG, "a2_task", lambda h, **kw: task)
    base = ["--commit", "x", "--history", str(walk_history), "--sizes", ""]
    assert DIAG.main(base + ["--child", "isolate:fixed", "--exact-only", "--frames", "1"]) == 0
    assert DIAG.main(base + ["--child", f"replicate:fixed:{walk_history}"]) == 0
    assert DIAG.main(base + ["--plan", "", "--modes", "fixed"]) == 0
    out = [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith(DIAG.PREFIX)]
    recs = [json.loads(ln[len(DIAG.PREFIX):]) for ln in out]
    assert {r["kind"] for r in recs} == {"stage", "start", "history", "setup"}
    assert all(set(r) <= DIAG.SIZE_KEYS for r in recs)
    assert [r["plan"] for r in recs if r["kind"] == "history" and "plan" in r] == ["replicate"]


# --------------------------------------------------------------------------------------------- E-304: lists and caps


def test_the_history_list_parses_in_order_and_refuses_repeats_and_strangers() -> None:
    assert DIAG.check_histories("8,10,12") == [8, 10, 12]
    assert DIAG.check_histories("12,8") == [12, 8] and DIAG.check_histories("5") == [5]
    assert DIAG.check_histories("0-2,19") == [0, 1, 2, 19]
    for bad in ("", ",", "8,8", "20", "8,25"):
        with pytest.raises(REP.H3ReportRefused, match="--history"):
            DIAG.check_histories(bad)
    got = DIAG.plan_children(["isolate", "replicate"], ["fixed", "run"], [8, 10, 12], ["1,2", "0"])
    assert got == [("isolate", "fixed", "isolate:fixed:8"), ("isolate", "fixed", "isolate:fixed:10"),
                   ("isolate", "fixed", "isolate:fixed:12"), ("replicate", "fixed", "replicate:fixed:1,2"),
                   ("replicate", "fixed", "replicate:fixed:0"), ("isolate", "run", "isolate:run:8"),
                   ("isolate", "run", "isolate:run:10"), ("isolate", "run", "isolate:run:12"),
                   ("replicate", "run", "replicate:run:1,2"), ("replicate", "run", "replicate:run:0")]
    assert DIAG.plan_children(["isolate"], ["fixed"], [5], ["1"]) == [("isolate", "fixed", "isolate:fixed:5")]


class _FakeProc:
    """`subprocess.Popen`'s stand-in for the parent's loop: records the command, prints nothing, exits 0."""
    calls: list = []

    def __init__(self, cmd, **kw):
        _FakeProc.calls.append(list(cmd))
        self.stdout, self.returncode = iter(()), 0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _flag(cmd: list, name: str) -> str:
    return cmd[cmd.index(name) + 1]


@pytest.mark.parametrize("workers", [None, 1, 2])
def test_each_listed_history_is_its_own_child_at_the_workers_cap(workers, monkeypatch, capsys) -> None:
    """The parent runs one isolate child a history, in the order given, each told the stop: the cap a worker for the
    workers it models (`h3a_run.worker_cap_mb`; default 1 worker, the cap in all); its setup line says so."""
    import json
    monkeypatch.setattr(DIAG, "check_gates", lambda commit, root=ROOT: "0" * 40)
    monkeypatch.setattr(DIAG.subprocess, "Popen", _FakeProc)
    _FakeProc.calls = []
    argv = ["--commit", "x", "--plan", "isolate", "--modes", "fixed", "--history", "8,10,12", "--sizes", ""]
    w = 1 if workers is None else workers
    assert DIAG.main(argv + ([] if workers is None else ["--workers", str(workers)])) == 0
    want = HR.worker_cap_mb(w)
    assert [_flag(c, "--child") for c in _FakeProc.calls] == ["isolate:fixed:8", "isolate:fixed:10",
                                                              "isolate:fixed:12"]
    for c in _FakeProc.calls:
        assert float(_flag(c, "--abort-mb")) == want and _flag(c, "--workers") == str(w)
    recs = [json.loads(ln[len(DIAG.PREFIX):]) for ln in capsys.readouterr().out.splitlines()
            if ln.startswith(DIAG.PREFIX)]
    setup = [r for r in recs if r["kind"] == "setup"][0]
    assert setup["abort_mb"] == want == setup["worker_cap_mb"] and setup["workers"] == w
    assert setup["total_cap_mb"] == HR.TOTAL_CAP_MB
    assert [r["plan"] for r in recs if r["kind"] == "child"] == ["isolate:fixed:8", "isolate:fixed:10",
                                                                 "isolate:fixed:12"]
    assert all(set(r) <= DIAG.SIZE_KEYS for r in recs)
    _FakeProc.calls = []
    assert DIAG.main(argv + ["--abort-mb", "1500"]) == 0                                # an explicit stop wins
    assert {float(_flag(c, "--abort-mb")) for c in _FakeProc.calls} == {1500.0}


def test_an_isolate_child_runs_the_history_it_names_at_the_stop_given(walk_history, monkeypatch, capsys) -> None:
    import json
    monkeypatch.setattr(DIAG, "check_gates", lambda commit, root=ROOT: "0" * 40)
    task = _task(walk_history)
    asked: list = []

    def a2_task(h, **kw):
        asked.append((h, kw["cap_mb"]))
        return task
    monkeypatch.setattr(DIAG, "a2_task", a2_task)
    other = (walk_history + 1) % 20
    base = ["--commit", "x", "--history", str(other), "--sizes", "", "--exact-only", "--frames", "1"]
    assert DIAG.main(base + ["--child", f"isolate:fixed:{walk_history}"]) == 0
    assert asked == [(walk_history, HR.worker_cap_mb(1))]
    hist = [json.loads(ln[len(DIAG.PREFIX):]) for ln in capsys.readouterr().out.splitlines()
            if ln.startswith(DIAG.PREFIX) and '"kind": "history"' in ln]
    assert len(hist) == 1
    with pytest.raises(REP.H3ReportRefused, match="one history"):
        DIAG.main(["--commit", "x", "--history", "8,10", "--sizes", "", "--child", "isolate:fixed"])


def test_the_runner_differs_from_the_runs_in_e304s_definitions_only(monkeypatch) -> None:
    """The gate's runner check: the runner on this branch against the run's commit differs in `RUNNER_E304` and
    `RUNNER_E305` alone and in `a2_history` by E-305's declared line alone (every other definition on its path and
    the records file's frame unchanged), and a planted change on the path (elsewhere in `a2_history`, in
    `_Part._write_block`, a declared constant) is caught and refused."""
    try:
        old = DIAG._git_text(ROOT, DIAG.RUN_COMMIT, DIAG.RUNNER_FILE)
    except REP.H3ReportRefused:
        pytest.skip("the run's commit is not in this clone")
    new = (ROOT / DIAG.RUNNER_FILE).read_text(encoding="utf-8")
    changed = DIAG.runner_changes(old, new)
    subst = {k for k in changed if DIAG.substituted_back(k, old, new)}
    assert subst == {"a2_history", "main"}                           # E-305's and E-306's one line each, nothing else
    assert set(changed) - subst <= DIAG.RUNNER_E304 | DIAG.RUNNER_E305 | DIAG.RUNNER_E306
    assert "_Part._write_block" not in changed
    assert DIAG.runner_changes(old, old) == []
    assert DIAG.runner_changes(old, old.replace("\n\n\n", "\n\n\n# a comment\n\n\n", 1)) == []   # text, not syntax
    plants = {"a2_history": ('    mem = MemoryGuard(task.cap_mb)\n', '    mem = MemoryGuard(task.cap_mb * 2)\n'),
              "_Part._write_block": ('        name = f"{self.out}_h{first:03d}"',
                                     '        name = f"{self.out}_h{first:04d}"'),
              "TOTAL_CAP_MB": ("TOTAL_CAP_MB: float = float(_A.MEM_CAP_GB) * 1e9 / 2 ** 20",
                               "TOTAL_CAP_MB: float = float(_A.MEM_CAP_GB) * 2e9 / 2 ** 20")}
    for name, (a, b) in plants.items():
        assert new.count(a) >= 1, name
        planted = new.replace(a, b)
        assert name in DIAG.runner_changes(old, planted), name
        monkeypatch.setattr(DIAG, "_git_text", lambda root, ref, path, _p=planted, _o=old:
                            _o if ref == DIAG.RUN_COMMIT else _p)
        with pytest.raises(REP.H3ReportRefused, match="outside E-304"):
            DIAG.check_runner(ROOT)
    monkeypatch.setattr(DIAG, "_git_text", lambda root, ref, path: old if ref == DIAG.RUN_COMMIT else new)
    assert DIAG.check_runner(ROOT) == changed


def test_the_gate_refuses_a_runner_changed_outside_e304_before_the_clean_run_check(tmp_path) -> None:
    """`check_gates` itself (in a subprocess: it imports `extended.results`, Q-204) reaches the runner check: with the
    runner at HEAD planted outside E-304 it refuses on that, and with the branch's runner it passes it and stops at the
    clean-run gate."""
    try:
        DIAG._git_text(ROOT, DIAG.RUN_COMMIT, DIAG.RUNNER_FILE)
    except REP.H3ReportRefused:
        pytest.skip("the run's commit is not in this clone")
    drv = tmp_path / "drive_gate.py"
    drv.write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "from pathlib import Path\n"
        "from scripts import h3a_a2_diag as D\n"
        "files = [f for f in D.reached_files() if f != D.RUNNER_FILE]\n"
        "import subprocess\n"
        "if subprocess.run(['git', '-C', str(D.ROOT), 'diff', '--quiet', D.RUN_COMMIT, 'HEAD', '--', *files])"
        ".returncode:\n"
        "    print('SKIP other reached files differ'); raise SystemExit(0)\n"
        "old = D._git_text(D.ROOT, D.RUN_COMMIT, D.RUNNER_FILE)\n"
        "new = (D.ROOT / D.RUNNER_FILE).read_text(encoding='utf-8')\n"
        "if sys.argv[1] == 'plant':\n"
        "    new = new.replace('mem = MemoryGuard(task.cap_mb)', 'mem = MemoryGuard(task.cap_mb * 2)')\n"
        "D._git_text = lambda root, ref, path: old if ref == D.RUN_COMMIT else new\n"
        "try:\n"
        "    D.check_gates('HEAD')\n"
        "except Exception as exc:\n"
        "    print('GATE', exc)\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("S2X_CLEAN_RUN", "S2X_LOCK_HOLDER")}
    env["OMP_NUM_THREADS"] = "1"
    out = {}
    for arg in ("plant", "branch"):
        proc = subprocess.run([sys.executable, str(drv), arg], cwd=str(ROOT), env=env, capture_output=True, text=True,
                              timeout=180)
        assert proc.returncode == 0, proc.stderr[-2000:]
        if proc.stdout.startswith("SKIP"):
            pytest.skip("a reached file other than the runner differs from the run's commit on this branch")
        out[arg] = proc.stdout
    assert "GATE" in out["plant"] and "outside E-304" in out["plant"] and "a2_history" in out["plant"]
    assert "GATE" in out["branch"] and "outside E-304" not in out["branch"] and "clean run" in out["branch"]


def test_the_substitution_admits_its_line_only() -> None:
    """E-305's substitution: `a2_history` with its one declared line put back is the run's; a second change in it, or
    the line changed otherwise, is not admitted."""
    try:
        old = DIAG._git_text(ROOT, DIAG.RUN_COMMIT, DIAG.RUNNER_FILE)
    except REP.H3ReportRefused:
        pytest.skip("the run's commit is not in this clone")
    new = (ROOT / DIAG.RUNNER_FILE).read_text(encoding="utf-8")
    assert DIAG.substituted_back("a2_history", old, new)
    (line, _), = DIAG.RUNNER_E305_SUBST["a2_history"]
    assert not DIAG.substituted_back("a2_history", old, new.replace(line, line.replace("on_step=mem.check", "")))
    two = new.replace("    rec[\"fill\"] = {\"a2_x1\": fill_summary(fff), \"a2_x2\": fill_summary(ffb)}",
                      "    rec[\"fill\"] = {\"a2_x1\": fill_summary(ffb), \"a2_x2\": fill_summary(fff)}")
    assert two != new and not DIAG.substituted_back("a2_history", old, two)
    assert not DIAG.substituted_back("exact_arm", old, new)            # no other definition has a substitution


# --------------------------------------------------------------------------------------------- E-305: the references


def _log(path: Path, hist: dict[int, str]) -> Path:
    import json
    path.write_text("".join(DIAG.PREFIX + json.dumps({"kind": "history", "history": h, "rows_sha256": sha}) + "\n"
                            for h, sha in hist.items()) + "not a diag line\n", encoding="utf-8")
    return path


def test_the_references_are_read_from_the_logs_and_a_conflict_refuses(tmp_path) -> None:
    a = _log(tmp_path / "a.log", {0: "aa", 1: "bb"})
    b = _log(tmp_path / "b.log", {1: "bb", 2: "cc"})
    assert DIAG.read_refs([a, b]) == {0: "aa", 1: "bb", 2: "cc"}
    c = _log(tmp_path / "c.log", {2: "zz"})
    with pytest.raises(REP.H3ReportRefused, match="two references"):
        DIAG.read_refs([b, c])
    assert DIAG.ref_line({"kind": "history", "history": 1, "rows_sha256": "bb"}, {1: "bb"})["ref_match"] is True
    assert DIAG.ref_line({"kind": "history", "history": 1, "rows_sha256": "xx"}, {1: "bb"})["ref_match"] is False
    assert DIAG.ref_line({"kind": "history", "history": 3, "rows_sha256": "xx"}, {1: "bb"}) is None
    assert DIAG.ref_line({"kind": "stage"}, {1: "bb"}) is None


def test_a_runs_records_are_checked_against_the_references(tmp_path) -> None:
    import hashlib
    d = tmp_path / "results"
    d.mkdir()
    (d / "h3a_a2_h000.csv").write_bytes(b"x,y\n1,2\n")
    (d / "h3a_a2_h001.csv").write_bytes(b"x,y\n1,3\n")
    good = hashlib.sha256(b"x,y\n1,2\n").hexdigest()
    got = DIAG.check_results(d, {0: good, 1: good, 2: good})
    assert [(r["history"], r["ref_match"]) for r in got] == [(0, True), (1, False), (2, False)]   # 2: no file
    assert all(set(r) <= DIAG.SIZE_KEYS for r in got)
    refs = _log(tmp_path / "r.log", {0: good})
    assert DIAG.main(["--commit", "x", "--sizes", "", "--refs", str(refs), "--check-results", str(d)]) == 0
    refs = _log(tmp_path / "r2.log", {0: good, 1: good})
    assert DIAG.main(["--commit", "x", "--sizes", "", "--refs", str(refs), "--check-results", str(d)]) == 3


def test_a_child_checks_its_history_against_its_reference(walk_history, monkeypatch, capsys, tmp_path) -> None:
    """A replicate child with `--refs`: its history's line is followed by a `ref` line, exit 0 when the hash is the
    reference's and 3 when not (the history itself unrefused)."""
    import json
    monkeypatch.setattr(DIAG, "check_gates", lambda commit, root=ROOT: "0" * 40)
    task = _task(walk_history)
    monkeypatch.setattr(DIAG, "a2_task", lambda h, **kw: task)
    lines: list[dict] = []
    DIAG.diagnose(task, abort_mb=1e9, emit=lines.append, trace_malloc=False, start_lines=False)
    sha = [ln for ln in lines if ln["kind"] == "history"][0]["rows_sha256"]
    base = ["--commit", "x", "--sizes", "", "--child", f"replicate:fixed:{walk_history}"]
    assert DIAG.main(base + ["--refs", str(_log(tmp_path / "ok.log", {walk_history: sha}))]) == 0
    assert DIAG.main(base + ["--refs", str(_log(tmp_path / "no.log", {walk_history: "0" * 64}))]) == 3
    recs = [json.loads(ln[len(DIAG.PREFIX):]) for ln in capsys.readouterr().out.splitlines()
            if ln.startswith(DIAG.PREFIX)]
    assert [r["ref_match"] for r in recs if r["kind"] == "ref"] == [True, False]
    assert all(set(r) <= DIAG.SIZE_KEYS for r in recs)


def test_main_is_admitted_by_its_one_e306_line_only() -> None:
    """E-306: `main` names the part to the commit check, its one declared line; any other change in `main` is not
    admitted, and E-306's definitions are named in the gate."""
    try:
        old = DIAG._git_text(ROOT, DIAG.RUN_COMMIT, DIAG.RUNNER_FILE)
    except REP.H3ReportRefused:
        pytest.skip("the run's commit is not in this clone")
    new = (ROOT / DIAG.RUNNER_FILE).read_text(encoding="utf-8")
    assert "main" in DIAG.runner_changes(old, new) and DIAG.substituted_back("main", old, new)
    two = new.replace('    ap.add_argument("--workers", type=int, default=2)',
                      '    ap.add_argument("--workers", type=int, default=1)')
    assert two != new and not DIAG.substituted_back("main", old, two)
    assert {"check_commit", "REPORT_FAMILIES", "FAMILY_OF", "family_files"} <= DIAG.RUNNER_E306

"""Synthetic unit tests for E-304 in `scripts/h3a_run.py`: the cap a worker follows the workers chosen (Q-187).

H3-A's A2 runs at `--workers 1`, that one worker's cap being the declared cap in all (Appendix A's `MEM_CAP_GB`);
at 2 workers the cap a worker is the declared split, as before. `MEM_CAP_GB` and `WORKERS` are unchanged, and so are
the cap in all (`TOTAL_CAP_MB`) and the parent-counted total (c2 m-5).

**Seeds (B-3):** every draw is the tests' seed in the tests' part (`three_way_seeds.issue("tests")`), passed as the
roles; tiny S1 toys only. The memory reader is replaced by a fake in every test that reads it (the pytest process's
own working set is not a worker's), so each check meets a known reading. Never reads bars or writes `results/`.
"""
from __future__ import annotations

import importlib.util
import math
import sys
import types
from pathlib import Path

import pytest

from extended import three_way_h3a as H
from extended import three_way_s1 as S1
from extended import three_way_seeds as S
from scripts import h3a_run as HR

ROOT = Path(__file__).resolve().parent.parent
TP = S.PARTS["tests"]
ROLES = ("tests", "tests")
TINY = S1.S1Params(n_sessions=75, vol_mean=6.0, phi=0.9, vol_sd=0.15, regime_amp=0.2, rate=1.0, rate_beta=1.0,
                   hold_mean=25.0, hold_stop=40.0, time_limit=90.0)
TINY_X = S1.S1Params(n_sessions=75, vol_mean=6.0, phi=0.9, vol_sd=0.15, regime_amp=0.0, rate=0.3, rate_beta=1.0,
                     hold_mean=30.0, hold_stop=40.0, time_limit=90.0)
STARTS = (0, 1)
M, JP = 200, 20
DISJ = ((0, 100), (100, 200))
PARTS = ("A1", "A2", "A3", "A4")


def _declared() -> types.ModuleType:
    """The declared arithmetic, loaded here by path on its own (not the runner's copy)."""
    spec = importlib.util.spec_from_file_location(
        "three_way_arith_for_cap_tests", ROOT / "docs" / "plans" / "scripts" / "three_way" / "three_way_arith.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Stop(Exception):
    """Raised by the fake `_execute` once it has seen the tasks: no history is drawn."""


def _fake_reader(now_mb: float, peak_mb: float):
    def read(peak: bool = False) -> float:
        return float(peak_mb if peak else now_mb)
    return read


def _call_part(mod, part: str, workers: int, sink, cap_mb: float | None = None, histories=(0,)):
    kw = dict(part_id=TP, roles=ROLES, sink=sink, M=M, starts=STARTS, workers=workers)
    if cap_mb is not None:
        kw["cap_mb"] = cap_mb
    if part == "A1":
        return mod.run_a1(histories=histories, j_prime=JP, disjoint=DISJ, s1_params=TINY, **kw)
    if part == "A2":
        return mod.run_a2(histories=histories, j_prime=JP, s1_params=TINY_X, **kw)
    if part == "A3":
        return mod.run_a3_slice(histories, test_j=JP, time_conditions=None, s1_params=TINY, shortcut=(), **kw)
    return mod.run_a4_slice(histories, draw_j=JP, disjoint=DISJ, s1_params=TINY, **kw)


def _caps_seen(mod, monkeypatch, part: str, workers: int, cap_mb: float | None = None) -> dict:
    """The caps a part hands its tasks and its `_Part`, and its manifest's, read at `_execute` (no draw made)."""
    seen: dict = {}

    def execute(fn, tasks, w, on_result):
        P = on_result.__self__
        seen.update(tasks=[t.cap_mb for t in tasks], part=P.cap_mb, total=P.total_cap_mb, workers=w,
                    meta_worker=P.meta["worker_cap_mb"], meta_total=P.meta["total_cap_mb"])
        raise _Stop
    monkeypatch.setattr(mod, "_execute", execute)
    monkeypatch.setattr(mod.procmem, "working_set_mb", _fake_reader(100.0, 100.0))
    with pytest.raises(_Stop):
        _call_part(mod, part, workers, lambda *a: None, cap_mb=cap_mb)
    return seen


def _assert_caps_follow_the_workers(mod, monkeypatch) -> None:
    total = 2.5e9 / 2 ** 20                                  # Appendix A: "memory: cap 2.5 GB over 2 workers"
    for part in PARTS:
        for w in (1, 2):
            seen = _caps_seen(mod, monkeypatch, part, w)
            want = total / w
            assert seen["workers"] == w
            assert all(math.isclose(c, want, rel_tol=1e-12) for c in seen["tasks"]) and seen["tasks"], (part, w)
            assert math.isclose(seen["part"], want, rel_tol=1e-12) and math.isclose(seen["meta_worker"], want,
                                                                                    rel_tol=1e-12), (part, w)
            assert math.isclose(seen["total"], total, rel_tol=1e-12) and math.isclose(seen["meta_total"], total,
                                                                                      rel_tol=1e-12), (part, w)


# --------------------------------------------------------------------------------------------- the formula


def test_the_cap_a_worker_is_the_declared_cap_over_the_workers_chosen() -> None:
    A = _declared()
    assert float(A.MEM_CAP_GB) == 2.5 and int(A.WORKERS) == 2 == HR.MAX_WORKERS      # nothing declared changed
    for w in (1, 2):
        assert math.isclose(HR.worker_cap_mb(w), float(A.MEM_CAP_GB) * 1e9 / w / 2 ** 20, rel_tol=1e-12)
    assert math.isclose(HR.worker_cap_mb(1), HR.TOTAL_CAP_MB, rel_tol=1e-12)
    assert math.isclose(HR.worker_cap_mb(2), HR.TOTAL_CAP_MB / 2, rel_tol=1e-12)
    assert math.isclose(HR.TOTAL_CAP_MB, float(A.MEM_CAP_GB) * 1e9 / 2 ** 20, rel_tol=1e-12)
    for bad in (0, 3, True, 1.0, "1"):
        with pytest.raises(HR.REP.H3ReportRefused, match="m-4"):
            HR.worker_cap_mb(bad)
    assert not hasattr(HR, "WORKER_CAP_MB")                  # the fixed constant is gone: no default can use it


def test_every_part_takes_the_cap_for_its_workers_unless_given(monkeypatch) -> None:
    """A1, A2, A3 and A4: at 1 worker the cap in all, at 2 the declared split (A1's and A4's slots unchanged), in
    every task, the part's own check and the manifest; the cap in all unchanged; a caller's `cap_mb` wins."""
    _assert_caps_follow_the_workers(HR, monkeypatch)
    for part in PARTS:
        seen = _caps_seen(HR, monkeypatch, part, 1, cap_mb=123.0)
        assert seen["tasks"] == [123.0] and seen["part"] == 123.0 == seen["meta_worker"]


def test_the_part_and_the_projection_default_to_the_workers_cap(monkeypatch) -> None:
    st = []
    for w in (1, 2):
        P = HR._Part("A2", "t", lambda *a: st.append(a), {"histories": [0], "j": JP}, workers=w)
        assert math.isclose(P.cap_mb, HR.worker_cap_mb(w)) and P.total_cap_mb == HR.TOTAL_CAP_MB
    half = HR.TOTAL_CAP_MB / 2
    monkeypatch.setattr(HR.procmem, "working_set_mb", _fake_reader(half + 5.0, half + 5.0))
    with pytest.raises(HR.MemoryRefused, match=r"B-7.*a worker"):
        HR._projection_check("A2", M, len(STARTS), H.HORIZON, H.TOY_RULES_EXACT, workers=2)
    proj = HR._projection_check("A2", M, len(STARTS), H.HORIZON, H.TOY_RULES_EXACT, workers=1)
    assert half + 5.0 < proj < HR.TOTAL_CAP_MB
    monkeypatch.setattr(HR.procmem, "working_set_mb", _fake_reader(HR.TOTAL_CAP_MB + 5.0, 0.0))
    with pytest.raises(HR.MemoryRefused, match="projected"):
        HR._projection_check("A2", M, len(STARTS), H.HORIZON, H.TOY_RULES_EXACT, workers=1)


@pytest.mark.parametrize("part", PARTS)
def test_each_parts_projection_refuses_above_the_half_at_two_workers_only(part, monkeypatch) -> None:
    """Before any draw: a working set above half the cap in all refuses at 2 workers (B-7, the cap a worker) and
    passes at 1 (the cap in all); above the cap in all it refuses at 1."""
    half = HR.TOTAL_CAP_MB / 2
    monkeypatch.setattr(HR.procmem, "working_set_mb", _fake_reader(half + 5.0, half + 5.0))
    with pytest.raises(HR.MemoryRefused, match="projected memory a worker"):
        _call_part(HR, part, 2, lambda *a: None)

    def execute(fn, tasks, w, on_result):
        raise _Stop
    monkeypatch.setattr(HR, "_execute", execute)
    with pytest.raises(_Stop):
        _call_part(HR, part, 1, lambda *a: None)
    monkeypatch.setattr(HR.procmem, "working_set_mb", _fake_reader(HR.TOTAL_CAP_MB + 5.0, 0.0))
    with pytest.raises(HR.MemoryRefused, match="projected"):
        _call_part(HR, part, 1, lambda *a: None)


# --------------------------------------------------------------------------------------------- A2's run at 1 worker


class _Store:
    def __init__(self):
        self.files: dict = {}

    def __call__(self, df, name, description, parameters):
        assert name not in self.files
        self.files[name] = (df.copy(), dict(parameters))


def _a2(monkeypatch, workers: int, peak_mb: float, histories=(0,)):
    """A2 on the tests' toy with the reader faked: its working set now 100 MB (the projection), its peak `peak_mb`
    (every guard reading inside the worker and the parent's)."""
    monkeypatch.setattr(HR.procmem, "working_set_mb", _fake_reader(100.0, peak_mb))
    st = _Store()
    try:
        return st, HR.run_a2(part_id=TP, roles=ROLES, sink=st, histories=histories, M=M, starts=STARTS, j_prime=JP,
                             s1_params=TINY_X, workers=workers)
    except HR.MemoryRefused as exc:
        return st, exc


def test_a_one_worker_a2_runs_below_the_cap_in_all_and_refuses_above_it(monkeypatch) -> None:
    """The one worker runs in the parent's process: a peak above half the cap in all and below it passes, counted
    once (the total is that peak, not twice it); above the cap in all it refuses, the records written first."""
    below = HR.TOTAL_CAP_MB - 50.0
    st, res = _a2(monkeypatch, 1, below, histories=(0, 1))
    assert not isinstance(res, Exception), res
    meta = res["meta"]
    assert math.isclose(meta["worker_cap_mb"], HR.TOTAL_CAP_MB) and meta["total_cap_mb"] == HR.TOTAL_CAP_MB
    assert meta["workers"] == 1
    for r in res["records"]:
        assert r["mem_peak_mb"] == below and r["total_mb"] == below                      # not counted twice
    for name in ("h3a_a2_h000", "h3a_a2_h001", "h3a_a2_premises", "h3a_a2"):
        assert name in st.files and math.isclose(st.files[name][1]["worker_cap_mb"], HR.TOTAL_CAP_MB)
    above = HR.TOTAL_CAP_MB + 50.0
    st, res = _a2(monkeypatch, 1, above)
    assert isinstance(res, HR.MemoryRefused) and "B-7" in str(res)
    assert "h3a_a2_h000" in st.files and "h3a_a2_premises" in st.files and "h3a_a2" not in st.files
    assert st.files["h3a_a2_premises"][1]["refused"] is True


def test_two_workers_keep_the_declared_split(monkeypatch) -> None:
    """At 2 workers the cap a worker is the declared split, as before E-304: a peak above it refuses (B-7) where a
    1-worker run passes; a small peak passes."""
    half = HR.TOTAL_CAP_MB / 2
    st, res = _a2(monkeypatch, 2, half + 50.0)
    assert isinstance(res, HR.MemoryRefused) and "B-7" in str(res) and f"{half:.0f} MB" in str(res)
    st, res = _a2(monkeypatch, 1, half + 50.0)
    assert not isinstance(res, Exception), res
    st, res = _a2(monkeypatch, 2, 300.0)
    assert not isinstance(res, Exception), res
    assert math.isclose(res["meta"]["worker_cap_mb"], half) and res["meta"]["workers"] == 2


def test_the_total_counts_one_worker_once_and_two_with_the_parent() -> None:
    assert HR.total_mb(300.0, 400.0, 1) == 400.0 and HR.total_mb(500.0, 400.0, 1) == 500.0
    assert HR.total_mb(300.0, 400.0, 2) == 1100.0


# --------------------------------------------------------------------------------------------- the mutant


def test_reverting_the_cap_to_the_fixed_constant_fails_these_checks(monkeypatch) -> None:
    """A positive control: the runner with `worker_cap_mb` reverted to the fixed constant (the declared cap over the
    declared 2 workers, whatever the workers chosen) fails the check above."""
    src = (ROOT / "scripts" / "h3a_run.py").read_text(encoding="utf-8")
    good = "return float(_A.MEM_CAP_GB) * 1e9 / check_workers(workers) / 2 ** 20"
    assert src.count(good) == 1
    mutant_src = src.replace(good, "return float(_A.MEM_CAP_GB) * 1e9 / int(_A.WORKERS) / 2 ** 20")
    name = "h3a_run_cap_mutant"
    mod = types.ModuleType(name)
    mod.__file__ = str(ROOT / "scripts" / "h3a_run.py")
    monkeypatch.setitem(sys.modules, name, mod)
    exec(compile(mutant_src, mod.__file__, "exec"), mod.__dict__)
    assert math.isclose(mod.worker_cap_mb(1), mod.TOTAL_CAP_MB / 2)                    # the mutant's own cap
    with pytest.raises(AssertionError):
        _assert_caps_follow_the_workers(mod, monkeypatch)
    _assert_caps_follow_the_workers(HR, monkeypatch)                                    # the real runner holds

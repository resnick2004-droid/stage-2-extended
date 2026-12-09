"""Q-277 and Q-283: what the fast tier's recording plugin (`extended/fasttier_report.py`) and its runner
(`scripts/fasttier_xdist.py`) call each test's outcome.

- **Q-277 (E-369 (4)): an xfail by presence, not truth.** Pytest sets `report.wasxfail` to the xfail's reason, which is
  `""` for `@pytest.mark.xfail` with no reason and for `pytest.xfail()` with no message. Read by truth, such a test was
  counted `skipped` and its non-strict xpass `passed`. On a throwaway project holding every kind -- a reasonless and a
  reasoned xfail, a reasonless imperative xfail, a reasonless strict and non-strict xpass, a reasoned xpass, a skip and a
  pass -- the plugin's counts must equal pytest's own terminal summary of the same run, serially and under two xdist
  workers (the report crosses the worker boundary serialised).
- **Q-283 (E-373 (4)): a memory failure is not an isolation defect.** The nine tests E-371's verdict named "ISOLATION
  DEFECT, passed only serially" failed in parallel on the machine's exhausted memory (numpy's `_ArrayMemoryError`,
  `[WinError 1455] The paging file is too small`, git's exit 3221225773 = 0xC000012D, the commit limit), as the run's
  own `parallel.log` shows; no shared state between test files. The plugin now records the tests whose failure carries
  one of those signatures (`memory_failed`), and the verdict line names them apart from a true isolation defect. The
  rule is unchanged: a test passes the commit only by passing in parallel or in the serial rerun. End to end, a test
  that raises MemoryError only under xdist is named a memory failure, and a test that fails an assertion only under
  xdist is still named an ISOLATION DEFECT (the control).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import fasttier_xdist as X  # noqa: E402
from extended import fasttier_report as FR  # noqa: E402

LIMIT = 300
SEL = "not slow and not heavy"

needs_xdist = pytest.mark.skipif(not X.xdist_available(), reason="pytest-xdist is not installed")

# ------------------------------------------------------------------------------------------------ Q-277

KINDS_TESTS = r'''
import pytest


@pytest.mark.xfail
def test_xfail_without_reason():
    assert False


@pytest.mark.xfail(reason="a reason")
def test_xfail_with_reason():
    assert False


def test_imperative_xfail_without_message():
    pytest.xfail()


@pytest.mark.xfail
def test_xpass_without_reason():
    pass


@pytest.mark.xfail(strict=True)
def test_strict_xpass_without_reason():
    pass


@pytest.mark.xfail(reason="a reason")
def test_xpass_with_reason():
    pass


@pytest.mark.skip(reason="a skip")
def test_skipped():
    pass


def test_passed():
    pass
'''

#: what pytest itself calls each (a strict xpass is a failed call: `[XPASS(strict)]`)
WANT = {
    "test_xfail_without_reason": "xfailed",
    "test_xfail_with_reason": "xfailed",
    "test_imperative_xfail_without_message": "xfailed",
    "test_xpass_without_reason": "xpassed",
    "test_strict_xpass_without_reason": "failed",
    "test_xpass_with_reason": "xpassed",
    "test_skipped": "skipped",
    "test_passed": "passed",
}


def _child_env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTEST_", "GIT_", "S2X_FASTTIER", "Q193_", "Q283_")) and k != "PYTHONPATH"}
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
    env.update({k: str(v) for k, v in extra.items()})
    return env


def _project(tmp: Path, tests: str) -> Path:
    """A throwaway pytest project with this tree's plugin importable as `extended.fasttier_report`."""
    p = tmp / "proj"
    (p / "tests").mkdir(parents=True)
    (p / "extended").mkdir()
    shutil.copyfile(ROOT / "extended" / "fasttier_report.py", p / "extended" / "fasttier_report.py")
    (p / "extended" / "__init__.py").write_text("", encoding="utf-8")
    (p / "pytest.ini").write_text("[pytest]\nmarkers =\n    slow: s\n    heavy: h\n", encoding="utf-8")
    (p / "tests" / "test_proj.py").write_text(tests, encoding="utf-8")
    return p


def _summary(out: str) -> dict[str, int]:
    """pytest's own terminal summary line as {kind: count}."""
    lines = [ln for ln in out.splitlines() if re.search(r"\d+ (passed|failed|xfailed|xpassed|skipped)", ln)]
    assert lines, out
    return {k: int(v) for v, k in re.findall(r"(\d+) (passed|failed|skipped|xfailed|xpassed|errors?)\b", lines[-1])}


@pytest.mark.parametrize("workers", [0, 2], ids=["serial", "xdist-2"])
def test_q277_the_plugins_counts_equal_pytests_own_summary(tmp_path, workers):
    if workers and not X.xdist_available():
        pytest.skip("pytest-xdist is not installed")
    proj = _project(tmp_path, KINDS_TESTS)
    report = tmp_path / "r.json"
    cmd = [sys.executable, "-m", "pytest", "-o", "addopts=", "-q", "-p", "extended.fasttier_report",
           "--s2x-report", str(report), "-m", SEL]
    if workers:
        cmd += ["-n", str(workers), "--dist", "loadfile"]
    p = subprocess.run(cmd, cwd=proj, capture_output=True, text=True, timeout=LIMIT, env=_child_env())
    assert p.returncode == 1, p.stdout + p.stderr                       # the strict xpass fails the run
    own = _summary(p.stdout)
    assert own == {"passed": 1, "failed": 1, "skipped": 1, "xfailed": 3, "xpassed": 2}, own   # pytest's own reading
    rec = json.loads(report.read_text(encoding="utf-8"))
    got = {nid.split("::")[-1]: o for nid, o in rec["outcomes"].items()}
    assert got == WANT, {k: (got.get(k), WANT[k]) for k in WANT if got.get(k) != WANT[k]}
    counts: dict[str, int] = {}
    for o in rec["outcomes"].values():
        counts[o] = counts.get(o, 0) + 1
    assert counts == own


@pytest.mark.parametrize("reports, want", [
    # a reasonless xfail: pytest's wasxfail is "" -- present, so expected (by presence, not truth)
    ([("setup", "passed", False), ("call", "skipped", True), ("teardown", "passed", False)], "xfailed"),
    ([("setup", "passed", False), ("call", "passed", True), ("teardown", "passed", False)], "xpassed"),
])
def test_q277_outcome_of_reads_the_flag_it_is_given(reports, want):
    assert FR.outcome_of(reports) == want


class _Rep:
    """A report as pytest builds it: `wasxfail` set (possibly to "") or absent."""

    def __init__(self, when: str, outcome: str, **kw) -> None:
        self.nodeid, self.when, self.outcome, self.longreprtext = "t.py::t", when, outcome, ""
        self.__dict__.update(kw)

    @property
    def failed(self) -> bool:
        return self.outcome == "failed"


def test_q277_the_recorder_reads_an_empty_reason_as_an_xfail(tmp_path):
    for rep_kw, want in (({"wasxfail": ""}, "xfailed"), ({"wasxfail": "why"}, "xfailed"), ({}, "skipped")):
        r = FR.Recorder(tmp_path / "r.json")
        r.pytest_runtest_logreport(_Rep("setup", "passed"))
        r.pytest_runtest_logreport(_Rep("call", "skipped", **rep_kw))
        r.pytest_runtest_logreport(_Rep("teardown", "passed"))
        assert FR.outcome_of(r.reports["t.py::t"]) == want, rep_kw


# ------------------------------------------------------------------------------------------------ Q-283

#: the failure texts of E-371's nine tests in their parallel run (`<git-dir>/fasttier-xdist/parallel.log`), abridged
MEMORY_TEXTS = [
    "numpy._core._exceptions._ArrayMemoryError: Unable to allocate 3.92 MiB for an array with shape (386, 1331)",
    "OSError: [WinError 1455] The paging file is too small for this operation to complete",
    "E       assert 3221225773 == 0",
    "E           numpy._core._exceptions._ArrayMemoryError: Unable to allocate 1.76 MiB\n...: MemoryError",
    "MemoryError",
]
NOT_MEMORY = ["AssertionError: assert 1 == 2", "KeyError: 'x'", "assert 3221225477 == 0", "", "memory of the run"]


@pytest.mark.parametrize("text", MEMORY_TEXTS)
def test_q283_each_memory_signature_of_the_nine_is_read_as_memory(text):
    assert FR.memory_failure(text)


@pytest.mark.parametrize("text", NOT_MEMORY)
def test_q283_an_ordinary_failure_is_not_read_as_memory(text):
    assert not FR.memory_failure(text)


def test_q283_the_recorder_lists_only_failed_reports_with_a_memory_signature(tmp_path):
    r = FR.Recorder(tmp_path / "r.json")
    r.pytest_runtest_logreport(_Rep("call", "failed", nodeid="a", longreprtext="E   MemoryError"))
    r.pytest_runtest_logreport(_Rep("call", "failed", nodeid="b", longreprtext="AssertionError"))
    r.pytest_runtest_logreport(_Rep("call", "passed", nodeid="c", longreprtext="MemoryError in a captured log"))

    class _S:
        items = []

    r.pytest_sessionfinish(_S(), 1)
    rec = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert rec["memory_failed"] == ["a"]


IDS = [f"tests/test_t.py::test_{i}" for i in range(6)]


def _rep(outcomes: dict[str, str], status: int = 0, **kw) -> dict:
    r = {"collected": list(outcomes), "outcomes": dict(outcomes), "collect_errors": [], "exitstatus": status,
         "workers_agree": True, "worker_collections": {}}
    r.update(kw)
    return r


def test_q283_judge_names_memory_failures_apart_from_isolation_defects():
    o = {i: "passed" for i in IDS}
    o.update({IDS[1]: "error", IDS[3]: "failed"})
    rr = _rep({IDS[1]: "passed", IDS[3]: "passed"})
    v = X.judge(IDS, _rep(o, status=1, memory_failed=[IDS[1]]), rr, n=2)
    assert v.code == X.EXIT_PASS and v.rerun == [IDS[1], IDS[3]]
    assert v.memory == [IDS[1]] and v.defects == [IDS[3]]
    assert "ISOLATION DEFECT" in v.line and IDS[3] in v.line.split("ISOLATION DEFECT", 1)[1]
    assert IDS[1] not in v.line.split("ISOLATION DEFECT", 1)[1]
    assert "MEMORY" in v.line and IDS[1] in v.line and "6 passed of 6 selected" in v.line
    assert "\t" not in v.line


def test_q283_judge_with_only_memory_failures_names_no_isolation_defect():
    o = {i: "passed" for i in IDS}
    o[IDS[2]] = "failed"
    v = X.judge(IDS, _rep(o, status=1, memory_failed=[IDS[2]]), _rep({IDS[2]: "passed"}), n=2)
    assert v.code == X.EXIT_PASS and v.memory == [IDS[2]] and not v.defects
    assert "ISOLATION DEFECT" not in v.line and "MEMORY" in v.line and IDS[2] in v.line


def test_q283_a_memory_failure_that_fails_serially_too_still_fails_the_run():
    """The label changes nothing of the rule: a test failing in the serial rerun fails the commit, memory or not."""
    o = {i: "passed" for i in IDS}
    o[IDS[2]] = "failed"
    v = X.judge(IDS, _rep(o, status=1, memory_failed=[IDS[2]]), _rep({IDS[2]: "failed"}, status=1), n=2)
    assert v.code == X.EXIT_FAILED and v.still_failing == [IDS[2]]


def test_q283_an_old_report_without_the_field_reads_every_rerun_pass_as_a_defect():
    o = {i: "passed" for i in IDS}
    o[IDS[0]] = "failed"
    v = X.judge(IDS, _rep(o, status=1), _rep({IDS[0]: "passed"}), n=2)
    assert v.defects == [IDS[0]] and not v.memory and "ISOLATION DEFECT" in v.line


E2E_TESTS = r'''
import os


def test_pass():
    pass


def test_memory_only_in_parallel():
    if "PYTEST_XDIST_WORKER" in os.environ:
        raise MemoryError("Unable to allocate 1.76 MiB for an array")


def test_isolation_only_in_parallel():
    assert "PYTEST_XDIST_WORKER" not in os.environ
'''


@needs_xdist
def test_q283_e2e_a_memory_failure_in_parallel_is_not_named_an_isolation_defect(tmp_path):
    proj = _project(tmp_path, E2E_TESTS)
    work = tmp_path / "work"
    lad = tmp_path / "localappdata"                    # the machine's fast-tier lock out of reach (Q-193's own rule)
    lad.mkdir()
    p = subprocess.run([sys.executable, str(SCRIPTS / "fasttier_xdist.py"), "--work", str(work), "--workers", "2",
                        "-m", SEL], cwd=proj, capture_output=True, text=True, timeout=LIMIT,
                       env=_child_env(LOCALAPPDATA=str(lad)))
    assert p.returncode == 0, p.stdout + p.stderr
    line = p.stdout.strip().splitlines()[-1]
    mem, iso = "tests/test_proj.py::test_memory_only_in_parallel", "tests/test_proj.py::test_isolation_only_in_parallel"
    assert "ISOLATION DEFECT" in line, line
    defect_part = line.split("ISOLATION DEFECT", 1)[1]
    assert iso in defect_part and mem not in defect_part, line
    assert "MEMORY" in line and mem in line, line
    par = json.loads((work / "parallel.json").read_text(encoding="utf-8"))
    assert par["memory_failed"] == [mem]

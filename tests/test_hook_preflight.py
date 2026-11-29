"""Q-231 (E-305 (8)): the pre-commit hook's preflight, `scripts/hook_preflight.py`.

* the targets are the declared list, in order, then every file holding the whole-tree seed-block scans, each once; a
  check that reads the scans a different way (every test function whose name holds the mark, by `ast`) finds no
  file outside them (this file names the mark only through the script, so it is no target itself); a scan test
  planted in a new file joins the list with no edit to the script (positive control: not without it); a declared
  file or node missing refuses the list;
* the run stops at the first failure (`-x`), names it in the line the hook quotes, and returns pytest's exit; a run of
  passing tests returns 0; the run's command is the fast tier's selection with nothing selected away.
The hook's side (refusal wording, the fast tier not started, a killed preflight) is in tests/test_git_hook_verdicts.py.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import hook_preflight as HP  # noqa: E402

sys.path.pop(0)


def _scan_functions(root: Path) -> set[str]:
    """Independent of the script's grep: the test files defining a function whose name holds the scan mark."""
    out = set()
    for p in sorted((root / "tests").glob("test_*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        if any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and HP.SCAN_MARK in n.name
               for n in ast.walk(tree)):
            out.add(f"tests/{p.name}")
    return out


def test_the_targets_are_the_declared_list_then_the_scan_files_each_once():
    tg = HP.targets()
    assert tg[:len(HP.DECLARED)] == list(HP.DECLARED)
    assert len(tg) == len(set(tg))
    files = {t.partition("::")[0] for t in tg}
    assert all((ROOT / f).is_file() for f in files)
    assert set(HP.scan_files()) <= files
    assert "tests/test_h4_build.py::test_preconditions_and_disk_refusals" in tg
    assert "tests/test_w42_freeze_on_disk.py" in tg


def test_every_scan_test_found_another_way_is_in_the_preflight():
    scans = _scan_functions(ROOT)
    assert scans, "no scan test found: the independent reading is broken"
    missing = scans - {t.partition("::")[0] for t in HP.targets()}
    assert not missing, f"scan tests outside the preflight: {sorted(missing)}"


def _fake_root(tmp_path: Path, declared: tuple[str, ...]) -> Path:
    r = tmp_path / "tree"
    (r / "tests").mkdir(parents=True)
    (r / "pyproject.toml").write_text('[tool.pytest.ini_options]\nmarkers = ["slow: s", "heavy: h"]\n',
                                      encoding="utf-8")
    for t in declared:
        rel, _, node = t.partition("::")
        (r / rel).write_text(f"def {node or 'test_declared'}():\n    pass\n", encoding="utf-8")
    return r


def test_a_planted_scan_test_joins_the_list_without_an_edit(tmp_path):
    declared = ("tests/test_a.py", "tests/test_b.py::test_one")
    r = _fake_root(tmp_path, declared)
    (r / "tests" / "test_other.py").write_text("def test_plain():\n    pass\n", encoding="utf-8")
    assert HP.targets(r, declared) == list(declared)                       # the control: no scan file, none added
    (r / "tests" / "test_new_scan.py").write_text(f"def test_the_block_{HP.SCAN_MARK}_tracked():\n    pass\n",
                                                  encoding="utf-8")
    assert HP.targets(r, declared) == [*declared, "tests/test_new_scan.py"]
    assert _scan_functions(r) == {"tests/test_new_scan.py"}


def test_a_declared_target_missing_refuses_the_list(tmp_path):
    declared = ("tests/test_a.py", "tests/test_b.py::test_one")
    r = _fake_root(tmp_path, declared)
    with pytest.raises(HP.PreflightMissing):
        HP.targets(r, (*declared, "tests/test_gone.py"))
    with pytest.raises(HP.PreflightMissing):
        HP.targets(r, (*declared, "tests/test_a.py::test_renamed"))
    assert HP.run(r, "not slow", (*declared, "tests/test_gone.py")) == HP.EXIT_MISSING


def test_the_run_stops_at_the_first_failure_and_names_it(tmp_path, capfd):
    declared = ("tests/test_a.py", "tests/test_b.py")
    r = _fake_root(tmp_path, declared)
    (r / "tests" / "test_a.py").write_text("def test_ok():\n    pass\n\ndef test_first_bad():\n    assert False\n",
                                           encoding="utf-8")
    (r / "tests" / "test_b.py").write_text("def test_second_bad():\n    assert False\n", encoding="utf-8")
    rc = HP.run(r, "not slow and not heavy", declared)
    out = capfd.readouterr().out
    assert rc == 1
    assert f"{HP.FAILED_PREFIX}tests/test_a.py::test_first_bad" in out
    assert "test_second_bad" not in out and "1 failed, 1 passed" in out          # -x: the second file never ran


def test_a_passing_run_returns_zero_and_keeps_the_fast_tiers_selection(tmp_path, capfd):
    declared = ("tests/test_a.py",)
    r = _fake_root(tmp_path, declared)
    (r / "tests" / "test_a.py").write_text("import pytest\n\ndef test_ok():\n    pass\n\n"
                                           "@pytest.mark.heavy\ndef test_heavy():\n    assert False\n",
                                           encoding="utf-8")
    assert HP.run(r, "not slow and not heavy", declared) == 0
    out = capfd.readouterr().out
    assert "1 passed, 1 deselected" in out and HP.FAILED_PREFIX not in out


def test_the_summary_parser_takes_the_first_failed_or_error_line():
    lines = ["....F", "=== short test summary info ===", "ERROR tests/t.py - ImportError: x",
             "FAILED tests/u.py::test_v - assert 0"]
    assert HP.first_failure(lines) == "tests/t.py"
    assert HP.first_failure(["FAILED tests/u.py::test_v[a-b] - x"]) == "tests/u.py::test_v[a-b]"
    assert HP.first_failure(["1 passed"]) is None


def test_the_command_selects_nothing_away():
    assert "-x" in HP.PYTEST and "-k" not in HP.PYTEST and "--lf" not in HP.PYTEST and "-n" not in HP.PYTEST
    text = (ROOT / "scripts" / "pre-commit").read_text(encoding="utf-8")
    assert 'hook_preflight.py -m "$FAST_TIER"' in text

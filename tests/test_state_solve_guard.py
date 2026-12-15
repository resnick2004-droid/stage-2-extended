"""Q-306's grep guard (brief A5): the branch changes only Q-306's files -- nothing under `vendor/`, none of the
baselines' inputs -- and the adapter's modules write nothing. Apart from `tests/test_state_solve.py` because it lists
the tree through git (a whole-tree scan, scripts/records_scan.py), so it carries the records marker; it runs in a
second and reads no engine."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent

#: the files this item adds or changes (nothing else changed on the branch)
Q306_FILES = {"extended/state_solve.py", "extended/state_solve_inputs.py", "config/state_solve_v1.yaml",
              "scripts/state_solve.py", "scripts/state_solve_inputs.py", "tests/test_state_solve.py",
              "tests/test_state_solve_guard.py", "tests/state_solve_synthetic.py", "tests/state_solve_identity.py"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT, check=True).stdout


def test_nothing_vendored_or_baseline_changed():
    """The branch changes only Q-306's files: nothing under `vendor/`, and none of the baselines' inputs (P-14, P-15,
    P-16, `naive_coin`: their modules, configs, declarations and results), against master's merge base, staged,
    unstaged and untracked files included. On a tree without a `master` ref the comparison is HEAD's own."""
    try:
        base = git("merge-base", "HEAD", "master").strip()
    except subprocess.CalledProcessError:
        base = "HEAD"
    changed = set(git("diff", "--name-only", base).split()) | set(git("ls-files", "--others", "--exclude-standard").split())
    assert not [c for c in changed if c.startswith("vendor/")]
    assert changed <= Q306_FILES, sorted(changed - Q306_FILES)
    src = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in Q306_FILES
                    if (ROOT / f).is_file() and not f.startswith("tests/"))
    for token in ("write_text(", "to_csv("):                       # no writes but the run scripts' and the tests'
        for f in ("extended/state_solve.py", "extended/state_solve_inputs.py"):
            assert token not in (ROOT / f).read_text(encoding="utf-8"), (f, token)
    assert "naive_coin" not in src and "combined_baselines" not in src

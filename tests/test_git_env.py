"""E-306: the suite's git calls cannot reach a repository named by an inherited variable (`extended/git_env.py`).

The incident: a test run with `GIT_DIR` exported to the main repository's git directory made
`test_h4_draft.py::test_the_scans_find_a_planted_seed` re-initialise that repository and stage its `x.md` and `y.txt`
into the main tree's index. Here a decoy repository stands in for the main one:

* a nested pytest, its environment planted with `GIT_DIR` and `GIT_INDEX_FILE` naming the decoy, runs the incident's
  test and one test of each other temporary-repository helper shape (`git init <tmp>` then `add`, a helper committing
  in its tree, a worktree helper); it passes and leaves the decoy exactly as it was -- its index bytes, config, HEAD,
  refs, objects and status;
* the positive control: the incident's test nested with `--noconftest` (no scrub) passes and stages `x.md` and `y.txt`
  into the decoy's index -- the incident reproduced, so the check above can fail;
* the helper itself: `clean_env` and `scrub` drop each variable of `REPO_VARS`, whatever its case, and keep the rest;
  the root conftest has scrubbed this very process.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from extended import git_env as G

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 900

#: run under the planted variables: the incident's test first, then one test of each other helper shape in tests/
NESTED = ("tests/test_h4_draft.py::test_the_scans_find_a_planted_seed",
          "tests/test_bon_draft.py::test_the_seed_scans_find_a_planted_seed",
          "tests/test_three_way_design.py::test_the_seed_scans_find_a_planted_seed",
          "tests/test_early_look.py::test_a_dirty_tree_refuses_the_write",
          "tests/test_worktrees_exclude.py")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                          cwd=cwd, env=G.clean_env(), capture_output=True, text=True, check=True, timeout=120).stdout


@pytest.fixture()
def decoy(tmp_path: Path) -> Path:
    d = tmp_path / "decoy"
    d.mkdir()
    _git(d, "init", "-q", "-b", "main")
    (d / "kept.txt").write_text("the decoy's own file\n", encoding="utf-8")
    _git(d, "add", "kept.txt")
    _git(d, "commit", "-q", "--no-verify", "-m", "decoy")
    return d


def _state(d: Path) -> dict:
    g = d / ".git"
    return {"index": (g / "index").read_bytes(), "config": (g / "config").read_bytes(), "HEAD": (g / "HEAD").read_bytes(),
            "refs": _git(d, "for-each-ref"), "objects": sorted(p.relative_to(g).as_posix()
                                                               for p in (g / "objects").rglob("*") if p.is_file()),
            "files": _git(d, "ls-files", "--stage"), "status": _git(d, "status", "--porcelain")}


def _nested(decoy: Path, base: Path, *opts: str, nodes: tuple[str, ...] = NESTED) -> subprocess.CompletedProcess:
    # forward slashes, as the incident's shell wrote them: `git init` takes a GIT_DIR not ending in "/.git" for a bare
    # repository and would set core.bare on the decoy, and the tests' `git add` would then stop at "not a work tree"
    env = G.clean_env(GIT_DIR=(decoy / ".git").as_posix(), GIT_INDEX_FILE=(decoy / ".git" / "index").as_posix(),
                      PYTHONPATH=ROOT,
                      OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    for k in ("PYTEST_ADDOPTS", "PYTEST_XDIST_WORKER", "PYTEST_XDIST_WORKER_COUNT", "PYTEST_CURRENT_TEST"):
        env.pop(k, None)
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                           f"--basetemp={base}", *opts, *nodes], cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=LIMIT)


def test_under_a_planted_git_dir_and_index_the_helpers_leave_the_decoy_untouched(decoy, tmp_path):
    before = _state(decoy)
    p = _nested(decoy, tmp_path / "nested")
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    assert _state(decoy) == before, "a test's git reached the repository named by the planted GIT_DIR/GIT_INDEX_FILE"


def test_the_positive_control_without_the_scrub_stages_into_the_decoy(decoy, tmp_path):
    """`--noconftest` loads no conftest, so nothing scrubs: the incident's test alone (without the root conftest some
    of the other files do not collect), on the decoy. It passes -- its scans read back through the same git."""
    before = _state(decoy)
    p = _nested(decoy, tmp_path / "nested", "--noconftest", nodes=NESTED[:1])
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    staged = set(_git(decoy, "ls-files").split())
    assert {"x.md", "y.txt"} <= staged, f"the planted variables did not reach git: the control cannot fail ({staged})"
    assert _state(decoy)["index"] != before["index"]
    assert not (decoy / "x.md").exists()                      # added in the index, absent from the work tree: `AD`


@pytest.mark.parametrize("name", G.REPO_VARS)
def test_clean_env_and_scrub_drop_each_repository_variable_and_keep_the_rest(name):
    keep = {"PATH": "p", "GIT_EDITOR": "true", "GIT_CEILING_DIRECTORIES": "c", "GIT_AUTHOR_NAME": "a",
            "GIT_CONFIG_COUNT": "0", "GIT_DIRX": "not git's"}
    for spelt in (name, name.lower()):
        base = {**keep, spelt: "planted"}
        assert G.clean_env(base) == keep
        assert G.clean_env(base, EXTRA=1) == {**keep, "EXTRA": "1"}
        env = dict(base)
        assert G.scrub(env) == [spelt] and env == keep


def test_the_conftest_scrubbed_this_process_and_is_the_same_module():
    assert not [k for k in os.environ if k.upper() in G.REPO_VARS]
    assert sys.modules["extended.git_env"] is G
    text = (ROOT / "conftest.py").read_text(encoding="utf-8")
    assert "GIT_ENV.scrub()" in text and "def pytest_runtest_setup" in text


def test_a_test_may_still_set_a_variable_itself(monkeypatch, tmp_path):
    """The per-test scrub runs before the test's fixtures and body: a test's own setenv holds for that test."""
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "own.git"))
    assert os.environ["GIT_DIR"] == str(tmp_path / "own.git")

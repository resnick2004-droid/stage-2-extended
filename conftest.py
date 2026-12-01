"""The suite's root conftest (Q-04): this repository's root on `sys.path`, so tests import the `extended` package and
the scripts' modules without an install (`pyproject.toml` is left as it is).

Nothing vendored is put on the test runner's path: a test that needs Stage 2's engine runs it in a child process
(CLAUDE.md), because `vendor/stage2/scripts` holds modules (`run_clean`, `status`) whose names this repository's
`scripts/` also uses.

Q-118 (E-145): the collection hook below skips every test marked `heavy` while `run.lock` is held at the main
repository's root by a job other than this process's (`extended.lock_guard`): a heavy test never runs outside the
lock, whatever `-m` selection was given. Only the command `scripts/run_clean.py` runs under the lock (it sets
`S2X_LOCK_HOLDER=<job>`) may run them while the lock is held; when the main root cannot be found they are skipped.

Q-211: once each test's protocol has ended (its reports logged, its teardown done) the hook below drops the last
raised exception pytest keeps in `sys.last_*` (an expected failure's frames and locals) and, when the test was its
file's last, runs one `gc.collect()` (`extended.suite_memory`). It releases memory no test uses any more; it changes
no test, report or outcome.

E-306: git's variables that name a repository, an index or a work tree (`extended/git_env.py`'s `REPO_VARS`) are removed
from this process's environment when this file is loaded -- before any test module is imported -- and again before
every test (ahead of its fixtures, so a test's own `monkeypatch.setenv` still holds). Every git a test runs, through a
helper of tests/ or the code under test, then works on the repository its working directory names: a `GIT_DIR`
exported in the shell that started pytest once made a test's `git add` in its `tmp_path` stage into the main tree's
index (`tests/test_git_env.py`). Q-232: so are git's configuration variables (`CONFIG_VARS`, `GIT_CONFIG_PARAMETERS`
from `git -c` and `GIT_CONFIG_COUNT`, and every `GIT_CONFIG_KEY_<n>` / `GIT_CONFIG_VALUE_<n>`), which would set any
setting -- `core.hooksPath`, `core.worktree`, `core.bare` -- in every nested git.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import git_env as GIT_ENV  # noqa: E402  (E-306; the package import changes nothing else)

GIT_ENV.scrub()                                       # E-306: before any test module is imported

# Q-236: the records trace (extended/records_trace.py), only while the pre-commit hook's full tier names a trace folder
# (S2X_RECORDS_TRACE); it observes which tests read a record and changes nothing a test sees. Otherwise never loaded.
if os.environ.get("S2X_RECORDS_TRACE"):
    pytest_plugins = ("extended.records_trace",)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    GIT_ENV.scrub()                                   # E-306: before the test's fixtures, so its own setenv holds


def pytest_collection_modifyitems(config, items):
    heavy = [item for item in items if item.get_closest_marker("heavy") is not None]
    if not heavy:
        return                                        # no git call for a collection without a heavy test
    from extended.lock_guard import heavy_skip_reason

    reason = heavy_skip_reason(ROOT)
    if reason is None:
        return
    skip = pytest.mark.skip(reason=reason)
    for item in heavy:
        item.add_marker(skip)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item, nextitem):
    try:
        return (yield)       # the whole test: its reports, its teardown (its file's too at its end), funcargs dropped
    finally:
        from extended import suite_memory

        suite_memory.after_test(item, nextitem)

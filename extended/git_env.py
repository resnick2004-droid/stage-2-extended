"""The git environment of the suite (E-306): no inherited variable that names a repository, an index or a work tree.

**What happened (2026-11-28).** A reviewer ran `tests/test_h4_draft.py` from a `git archive` of a commit, with
`GIT_DIR` exported to the main repository's git directory so that the tests' `git show` would work. Every test helper
inherits the environment, so `test_the_scans_find_a_planted_seed`'s `git init` in its `tmp_path` re-initialised the
main repository (its config rewritten) and its `git add x.md y.txt` staged the two files into the main tree's index
(their blobs written into its object store); the test passed, since its scans read the files back through the same
redirected git. The lead's records commit, started minutes later, took them into its index tree.

**What this module is.** `REPO_VARS` names the variables; `clean_env` returns an environment without them (for a
helper that builds its own); `scrub` removes them from an environment in place. The root `conftest.py` scrubs the test
process's own environment when it is loaded and again before every test, so every helper of the suite -- the bare
`subprocess.run(["git", ...])` helpers in tests/, the shared ones (`heldout_verdict_rows`, `tree_template`,
`mac_world`, ...) and the code under test (`extended.git_scan`, the reader's provenance, ...) -- runs git on the
repository its working directory names, whatever the shell that started pytest had exported. A test that sets one of
these variables itself (`monkeypatch.setenv`, an explicit `env=`) still gets what it set: the scrub runs before the
test's own fixtures and body.

`GIT_CEILING_DIRECTORIES`, `GIT_EDITOR`, the author and committer identities, `GIT_CONFIG_*` and the rest are kept:
they name no repository, index or work tree (a test of the heavy guard sets a ceiling on purpose).

Proved by `tests/test_git_env.py`: under a planted `GIT_DIR` and `GIT_INDEX_FILE` naming a decoy repository, a
nested run of the temporary-repository tests leaves the decoy untouched, and the same run without the conftest
(`--noconftest`, the positive control) stages into it.
"""
from __future__ import annotations

import os
from typing import MutableMapping

#: git's variables that name a repository, its index, its work tree or where its objects and refs are read and
#: written; the pre-commit hook's own `unset` list, plus GIT_NAMESPACE
REPO_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE")


def _is_repo_var(name: str) -> bool:
    return name.upper() in REPO_VARS            # Windows' environment is case-blind


def clean_env(base: MutableMapping[str, str] | None = None, **extra: object) -> dict[str, str]:
    """A copy of `base` (the process's environment by default) without `REPO_VARS`, then `extra` added (as strings)."""
    env = {k: v for k, v in (os.environ if base is None else base).items() if not _is_repo_var(k)}
    env.update({k: str(v) for k, v in extra.items()})
    return env


def scrub(environ: MutableMapping[str, str] | None = None) -> list[str]:
    """Remove `REPO_VARS` from `environ` (the process's environment by default) in place; the names removed."""
    environ = os.environ if environ is None else environ
    gone = [k for k in list(environ) if _is_repo_var(k)]
    for k in gone:
        del environ[k]
    return gone


__all__ = ["REPO_VARS", "clean_env", "scrub"]

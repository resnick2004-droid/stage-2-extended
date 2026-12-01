"""The git environment of the suite (E-306, Q-232): no inherited variable that names a repository, an index or a work
tree, and no inherited configuration from git's command line or environment.

**What happened (2026-11-28).** A reviewer ran `tests/test_h4_draft.py` from a `git archive` of a commit, with
`GIT_DIR` exported to the main repository's git directory so that the tests' `git show` would work. Every test helper
inherits the environment, so `test_the_scans_find_a_planted_seed`'s `git init` in its `tmp_path` re-initialised the
main repository (its config rewritten) and its `git add x.md y.txt` staged the two files into the main tree's index
(their blobs written into its object store); the test passed, since its scans read the files back through the same
redirected git. The lead's records commit, started minutes later, took them into its index tree.

**The configuration variables (Q-232, E-307 (2)).** `git -c <key>=<value>` exports `GIT_CONFIG_PARAMETERS` to every
process under it (a hook, the fast tier it starts, every git of every test); `GIT_CONFIG_COUNT` with its
`GIT_CONFIG_KEY_<n>` / `GIT_CONFIG_VALUE_<n>` pairs does the same from the environment. Either one sets any setting in
every nested git: `core.hooksPath` (a test repository's `git add` then runs another tree's hook: the sandbox, and
the positive control below), `core.fsmonitor` (a command), `url.<base>.insteadOf` (a push or fetch sent elsewhere),
and `core.worktree` / `core.bare` as read back by every `git config --get` (the pre-commit hook reads
`core.worktree` to find the tree it checks). Git 2.56 itself does not take `core.worktree` or `core.bare` from them
when it finds a repository (only the repository's own config file is read for that: sandbox, Q-232's hand-back), but
no list of "repository settings" can be complete, so **every one of them is removed**, not only those naming a known key. Nothing in the suite or the hook
relies on inheriting them: the one writer, `scripts/run_clean.py`'s `supply_env`, passes its `core.excludesFile` pair
in the explicit environment of a clean run's command (a script, which loads no conftest), and the tests that use
`git -c` pass it on their own command line, where the scrub never reaches.

**What this module is.** `REPO_VARS` names the repository variables, `CONFIG_VARS` and `CONFIG_PAIR` the configuration
ones; `clean_env` returns an environment without any of them (for a helper that builds its own); `scrub` removes them
from an environment in place. The root `conftest.py` scrubs the test process's own environment when it is loaded and
again before every test, so every helper of the suite -- the bare `subprocess.run(["git", ...])` helpers in tests/,
the shared ones (`heldout_verdict_rows`, `tree_template`, `mac_world`, ...) and the code under test
(`extended.git_scan`, the reader's provenance, ...) -- runs git on the repository its working directory names, with
the configuration that repository and the user's files give it, whatever the shell that started pytest had exported.
A test that sets one of these variables itself (`monkeypatch.setenv`, an explicit `env=`) still gets what it set: the
scrub runs before the test's own fixtures and body. The pre-commit hook `unset`s the same names after it has resolved
the tree being committed.

`GIT_CEILING_DIRECTORIES`, `GIT_EDITOR`, the author and committer identities, `GIT_CONFIG_GLOBAL` / `GIT_CONFIG_SYSTEM`
/ `GIT_CONFIG_NOSYSTEM` (which name the user's own files) and the rest are kept (a test of the heavy guard sets a
ceiling on purpose).

Proved by `tests/test_git_env.py`: under a planted `GIT_DIR` and `GIT_INDEX_FILE` naming a decoy repository, a
nested run of the temporary-repository tests leaves the decoy untouched, and the same run without the conftest
(`--noconftest`, the positive control) stages into it; under a planted `GIT_CONFIG_PARAMETERS` (and, separately,
`GIT_CONFIG_COUNT`) carrying `core.worktree` and `core.bare` for the decoy and `core.hooksPath` to a hook that writes
into it, the same holds.
"""
from __future__ import annotations

import os
import re
from typing import MutableMapping

#: git's variables that name a repository, its index, its work tree or where its objects and refs are read and
#: written; the pre-commit hook's own `unset` list, plus GIT_NAMESPACE
REPO_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE")
#: git's variables that carry configuration into every nested git (Q-232): `git -c`'s, and the counted pairs' count
CONFIG_VARS = ("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT")
#: the counted pairs themselves
CONFIG_PAIR = re.compile(r"GIT_CONFIG_(?:KEY|VALUE)_[0-9]+")


def _is_repo_var(name: str) -> bool:
    n = name.upper()                            # Windows' environment is case-blind
    return n in REPO_VARS or n in CONFIG_VARS or CONFIG_PAIR.fullmatch(n) is not None


def clean_env(base: MutableMapping[str, str] | None = None, **extra: object) -> dict[str, str]:
    """A copy of `base` (the process's environment by default) without `REPO_VARS`, `CONFIG_VARS` and the
    `CONFIG_PAIR` variables, then `extra` added (as strings)."""
    env = {k: v for k, v in (os.environ if base is None else base).items() if not _is_repo_var(k)}
    env.update({k: str(v) for k, v in extra.items()})
    return env


def scrub(environ: MutableMapping[str, str] | None = None) -> list[str]:
    """Remove `REPO_VARS`, `CONFIG_VARS` and the `CONFIG_PAIR` variables from `environ` (the process's environment by
    default) in place; the names removed."""
    environ = os.environ if environ is None else environ
    gone = [k for k in list(environ) if _is_repo_var(k)]
    for k in gone:
        del environ[k]
    return gone


__all__ = ["CONFIG_PAIR", "CONFIG_VARS", "REPO_VARS", "clean_env", "scrub"]

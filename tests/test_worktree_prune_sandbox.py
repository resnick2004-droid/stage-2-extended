"""Q-232 (b), E-307 (2): where the automatic worktree prune after a commit comes from, and the setting that stops it.

**The finding** (read only on the real repository; reproduced here on a sandbox). After every commit git starts
`git maintenance run --auto --quiet --detach`; under git 2.56's default automatic strategy its `worktree-prune` task
runs `git worktree prune --expire <gc.worktreePruneExpire>`. E-305 (7)'s `gc.worktreePruneExpire=never` reaches that
call (`--expire never`), but the expiry only decides the entries whose `gitdir` file names a path that no longer
exists. An entry of `.git/worktrees/` **without a `gitdir` file** is pruned whatever the expiry ("gitdir file does not
exist"). The main repository holds such entries -- the remains of removed worktrees, each holding only `ORIG_HEAD`,
`logs/` and `refs/` -- whose deletion is refused by Windows ("failed to delete ... Permission denied"), so the
detached prune prints one line for each, after every commit, merge or other command that triggers the maintenance.

**The proposed fix** (a config line the lead sets on the main repository; nothing deleted):
`git config maintenance.worktree-prune.enabled false`. The task then runs neither automatically nor in a hand-run
`git maintenance run`; the other tasks of the strategy are unchanged. Its limit, held here too: a hand-run `git gc`
still prunes an entry without `gitdir` (gc runs `git worktree prune` itself).

Each test builds its own sandbox in `tmp_path`: a repository with E-305 (7)'s setting, a live linked worktree, an entry
whose worktree folder is gone (the expiry's case) and an entry without `gitdir` (the real repository's case). The
maintenance runs in the foreground (`maintenance.autoDetach=false` on the command) and git's trace (`GIT_TRACE2_EVENT`,
set on that one command) records every child it starts.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from extended import git_env as GIT_ENV

LIMIT = 300
FIX = ("maintenance.worktree-prune.enabled", "false")


def _git(cwd: Path, *args: str, trace: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    env = GIT_ENV.clean_env(**({"GIT_TRACE2_EVENT": str(trace)} if trace else {}))
    hooks = cwd.parent / "no_hooks"
    hooks.mkdir(exist_ok=True)
    p = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                        "-c", f"core.hooksPath={hooks.as_posix()}", *args], cwd=cwd, env=env, capture_output=True,
                       text=True, timeout=LIMIT)
    if check and p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {p.stdout}{p.stderr}")
    return p


def _children(trace: Path) -> list[list[str]]:
    """The argv of every child process git started, as its trace records them."""
    if not trace.exists():
        return []
    out = []
    for line in trace.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("event") == "child_start":
            out.append([str(a) for a in ev.get("argv", [])])
    return out


def _prunes(trace: Path) -> list[list[str]]:
    return [a for a in _children(trace) if "worktree" in a and "prune" in a]


@pytest.fixture()
def sandbox(tmp_path: Path) -> dict:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    # Q-266: the finding is git's own `worktree-prune` maintenance task (git 2.56 here); a git without the task (the
    # Mac's first parity run: its maintenance ran gc, which prunes by itself) has neither the defect nor the fix
    probe = _git(repo, "maintenance", "run", "--task=worktree-prune", "--quiet", check=False)
    if probe.returncode != 0 and "worktree-prune" in probe.stderr:
        pytest.skip(f"this git has no worktree-prune maintenance task: {probe.stderr.strip()[:120]}")
    assert probe.returncode == 0, probe.stdout + probe.stderr
    _git(repo, "commit", "-q", "--allow-empty", "-m", "a")
    _git(repo, "config", "gc.worktreePruneExpire", "never")                  # E-305 (7), as on the main repository
    _git(repo, "worktree", "add", "-q", str(tmp_path / "live"), "-b", "live")
    _git(repo, "worktree", "add", "-q", str(tmp_path / "gone"), "-b", "gone")
    shutil.rmtree(tmp_path / "gone")                                          # the expiry's case: its folder removed
    ghost = repo / ".git" / "worktrees" / "ghost"                              # the real repository's case: no gitdir
    (ghost / "logs").mkdir(parents=True)
    (ghost / "refs").mkdir()
    (ghost / "ORIG_HEAD").write_text("0" * 40 + "\n", encoding="utf-8")
    return {"repo": repo, "live": tmp_path / "live", "wt": repo / ".git" / "worktrees", "tmp": tmp_path}


def _live_meta(sb: dict) -> dict:
    d = sb["wt"] / "live"
    return {n: (d / n).read_bytes() for n in ("gitdir", "commondir", "HEAD")}


def _commit(cwd: Path, trace: Path, msg: str) -> None:
    _git(cwd, "-c", "maintenance.autoDetach=false", "commit", "-q", "--allow-empty", "-m", msg, trace=trace)


def test_the_positive_control_a_commit_runs_the_prune_and_removes_an_entry_without_gitdir(sandbox):
    """E-305 (7)'s setting alone: the commit's maintenance runs `git worktree prune --expire never`; the entry without
    `gitdir` is removed; the live entry and the gone-folder entry (the expiry's case) survive."""
    live = _live_meta(sandbox)
    trace = sandbox["tmp"] / "trace.json"
    _commit(sandbox["repo"], trace, "b")
    prunes = _prunes(trace)
    assert prunes and all(a[-3:] == ["prune", "--expire", "never"] for a in prunes), _children(trace)
    assert any(a[1:4] == ["maintenance", "run", "--auto"] for a in _children(trace)), _children(trace)
    assert not (sandbox["wt"] / "ghost").exists(), "the prune ran and removed the entry without gitdir"
    assert (sandbox["wt"] / "gone").is_dir(), "the expiry 'never' keeps an entry whose folder is gone"
    assert _live_meta(sandbox) == live


def test_with_the_fix_no_automatic_prune_runs_and_every_entry_survives(sandbox):
    _git(sandbox["repo"], "config", *FIX)
    live = _live_meta(sandbox)
    for i, (cwd, where) in enumerate(((sandbox["repo"], "main"), (sandbox["live"], "live"))):
        trace = sandbox["tmp"] / f"trace{i}.json"
        _commit(cwd, trace, f"in {where}")
        assert any(a[1:4] == ["maintenance", "run", "--auto"] for a in _children(trace)), _children(trace)
        assert _prunes(trace) == [], _children(trace)
    assert {p.name for p in sandbox["wt"].iterdir()} == {"live", "gone", "ghost"}
    assert sorted(p.name for p in (sandbox["wt"] / "ghost").iterdir()) == ["ORIG_HEAD", "logs", "refs"]
    assert _live_meta(sandbox) == live
    listed = _git(sandbox["repo"], "worktree", "list", "--porcelain").stdout.replace("\\", "/")
    assert f"worktree {sandbox['live'].as_posix()}" in listed


def test_with_the_fix_a_hand_run_maintenance_does_not_prune_either(sandbox):
    _git(sandbox["repo"], "config", *FIX)
    trace = sandbox["tmp"] / "trace.json"
    _git(sandbox["repo"], "maintenance", "run", "--quiet", trace=trace)
    assert _prunes(trace) == [], _children(trace)
    assert (sandbox["wt"] / "ghost").is_dir() and (sandbox["wt"] / "live").is_dir()


def test_the_task_alone_is_what_the_fix_turns_off(sandbox):
    """Without the fix a hand-run `git maintenance run` prunes too (its default strategy holds the task); with only
    `maintenance.worktree-prune.auto=0` the commit does not prune but the hand run still does -- why the fix is the
    task's `enabled`, not its `auto`."""
    _git(sandbox["repo"], "config", "maintenance.worktree-prune.auto", "0")
    trace = sandbox["tmp"] / "t_commit.json"
    _commit(sandbox["repo"], trace, "b")
    assert _prunes(trace) == [] and (sandbox["wt"] / "ghost").is_dir()
    trace = sandbox["tmp"] / "t_hand.json"
    _git(sandbox["repo"], "maintenance", "run", "--quiet", trace=trace)
    assert _prunes(trace) and not (sandbox["wt"] / "ghost").exists()
    assert (sandbox["wt"] / "live").is_dir() and (sandbox["wt"] / "gone").is_dir()


def test_the_fixs_limit_a_hand_run_gc_still_prunes_an_entry_without_gitdir(sandbox):
    """Recorded so that nobody runs `git gc` by hand on the main repository expecting the fix to hold: gc calls
    `git worktree prune --expire never` itself, and that removes an entry without `gitdir` (the live entry survives)."""
    _git(sandbox["repo"], "config", *FIX)
    trace = sandbox["tmp"] / "trace.json"
    _git(sandbox["repo"], "gc", "--quiet", trace=trace)
    assert _prunes(trace), _children(trace)
    assert not (sandbox["wt"] / "ghost").exists()
    assert (sandbox["wt"] / "live").is_dir() and (sandbox["wt"] / "gone").is_dir()


def test_the_probe_tells_a_git_without_the_task(tmp_path: Path):
    """Q-266: the sandbox's probe skips only where git refuses the task by name -- as it refuses a task it lacks."""
    repo = tmp_path / "probe"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    p = _git(repo, "maintenance", "run", "--task=no-such-task", "--quiet", check=False)
    assert p.returncode != 0 and "no-such-task" in p.stderr, p.stderr

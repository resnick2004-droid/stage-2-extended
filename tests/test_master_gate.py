"""E-329 (the red team's BLOCK on Q-236, B1 to B3): master moves only to a tree the FULL fast tier passed.

Each proof runs on a throwaway repository with this tree's real hooks (git's own sh; git 2.56 on this machine):

* **B1** -- a scoped verdict (`tier=T1`, a worker's) never stands for the full tier on master: commit-msg refuses a
  master commit whose pre-commit left `pending` with only a T1 line for the tree (and passes it on a worker branch, and
  on master with a full line); a merge on master whose pre-commit "dies" after writing `pending` (the Q-161 kill, read
  by git as a pass) is refused with the worker's T1 line present -- by commit-msg alone, and by the
  reference-transaction hook alone; post-commit and `check_verdicts.py` report a master commit with only a T1 line.
* **B2** -- the installer sets `merge.ff false`, and the reference-transaction hook refuses every move of master to a
  tree without a full verdict: a fast-forward merge, `reset --hard`, `update-ref`, `branch -f`, `push . x:master`,
  `cherry-pick`, `rebase`, `am`, a deletion -- master unchanged after each -- while a move to a tree with a full verdict
  passes, a ref that does not change (pack-refs) passes, and other branches are free.
* **B3** -- on master the hook refuses, before any test runs, a work tree holding a path the commit does not record:
  the red team's example (a pathspec commit of `a.py` whose needed change to `b.py` is left unstaged), an untracked
  module; an untracked record is allowed.
"""
from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_verdicts as CV  # noqa: E402
import install_hooks as IH  # noqa: E402

LIMIT = 300
TAB = "\t"
STUB_OK = "import sys\nsys.exit(0)\n"
STUB_LOCK = textwrap.dedent('''\
    import os, subprocess, sys
    cmd = sys.argv[sys.argv.index("--") + 1:]
    p = subprocess.run(cmd, capture_output=True, text=True)
    out = p.stdout + p.stderr
    sys.stdout.write(out)
    tee = os.environ.get("S2X_FASTTIER_TEE")
    if tee:
        with open(tee, "a", encoding="utf-8") as f:
            f.write(out)
    log = os.environ.get("STUB_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(" ".join(cmd) + "\\n")
    sys.exit(p.returncode)
    ''')


def _git_sh() -> str | None:
    try:
        p = subprocess.run(["git", "var", "GIT_SHELL_PATH"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else None


GIT_SH = _git_sh()
needs_sh = pytest.mark.skipif(GIT_SH is None, reason="git's own sh not found")


def clean_env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") and not k.startswith("S2X_")}
    env.pop("PYTHONPATH", None)
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "GIT_TERMINAL_PROMPT": "0",
                "GIT_EDITOR": "true", "GIT_PUSH_ON_COMMIT": "0", "PYTHON": sys.executable})
    env.update({k: str(v) for k, v in extra.items()})
    return env


def git(cwd: Path, *args: str, check: bool = True, env: dict | None = None,
        input: str | None = None) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", "-c", "user.name=q236", "-c", "user.email=q236@example.invalid", *args], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LIMIT,
                       env=env or clean_env(), input=input)
    if check and p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {p.stdout}{p.stderr}")
    return p


def head(r: Path, rev: str = "master") -> str:
    return git(r, "rev-parse", rev).stdout.strip()


def tree_of(r: Path, rev: str) -> str:
    return git(r, "rev-parse", f"{rev}^{{tree}}").stdout.strip()


def log_path(r: Path) -> Path:
    return Path(git(r, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()) / \
        "fasttier-verdicts.log"


def add_verdict(r: Path, tree: str, line: str) -> None:
    with open(log_path(r), "a", encoding="utf-8", newline="\n") as f:
        f.write(f"{tree}{TAB}2026-12-01T00:00:00Z{TAB}{r}{TAB}{line}\n")


FULL = "5283 passed, 1 skipped in 4613.15s"
SCOPED = "tier=T1 base=abc 12 passed in 9.00s"


def install(r: Path, *names: str) -> None:
    hooks = Path(git(r, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()) / "hooks"
    hooks.mkdir(exist_ok=True)
    for n in names:
        (hooks / n).write_bytes((SCRIPTS / n).read_bytes())


def commit_file(r: Path, name: str, text: str, msg: str, env: dict | None = None) -> None:
    (r / name).write_text(text, encoding="utf-8", newline="\n")
    git(r, "add", name)
    git(r, "commit", "-q", "--no-verify", "-m", msg, env=env)


@pytest.fixture()
def gated(tmp_path) -> Path:
    """master (its tree with a FULL verdict), and wt/x two commits ahead (its tip's tree with a SCOPED T1 verdict only),
    the reference-transaction hook installed after the history is made."""
    r = tmp_path / "g"
    r.mkdir()
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    git(r, "config", "core.autocrlf", "false")
    commit_file(r, "a.txt", "a\n", "base")
    git(r, "checkout", "-q", "-b", "wt/x")
    commit_file(r, "b.txt", "b\n", "worker 1")
    commit_file(r, "c.txt", "c\n", "worker 2")
    git(r, "checkout", "-q", "master")
    add_verdict(r, tree_of(r, "master"), FULL)
    add_verdict(r, tree_of(r, "wt/x"), SCOPED)
    install(r, "reference-transaction")
    return r


def refused(p: subprocess.CompletedProcess) -> bool:
    return "reference-transaction: REFUSED" in p.stdout + p.stderr


# ------------------------------------------------------------------------------------------------ B2

@needs_sh
def test_b2_the_installer_sets_merge_ff_false(tmp_path):
    r = tmp_path / "c"
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    assert IH.CONFIG == (("merge.ff", "false"),) and "reference-transaction" in IH.HOOKS
    assert IH.configure(r)
    assert git(r, "config", "--get", "merge.ff").stdout.strip() == "false"


@needs_sh
@pytest.mark.parametrize("route", ["ff-merge", "reset", "update-ref", "branch-f", "push-dot", "cherry-pick", "rebase",
                                   "am", "delete"])
def test_b2_every_route_that_moves_master_to_a_tree_without_a_full_verdict_is_refused(gated, route, tmp_path):
    r = gated
    before = head(r)
    x = head(r, "wt/x")
    if route == "ff-merge":
        p = git(r, "-c", "merge.ff=true", "merge", "wt/x", check=False)
    elif route == "reset":
        p = git(r, "reset", "--hard", "wt/x", check=False)
    elif route == "update-ref":
        p = git(r, "update-ref", "refs/heads/master", x, check=False)
    elif route == "branch-f":
        git(r, "checkout", "-q", "wt/x")
        p = git(r, "branch", "-f", "master", "wt/x", check=False)
    elif route == "push-dot":
        git(r, "checkout", "-q", "wt/x")
        p = git(r, "push", ".", "wt/x:master", check=False)
    elif route == "cherry-pick":
        p = git(r, "cherry-pick", "wt/x", check=False)
    elif route == "rebase":
        p = git(r, "rebase", "wt/x", check=False)
    elif route == "am":
        patches = tmp_path / "patches"
        git(r, "format-patch", "-q", "-o", str(patches), "master..wt/x")
        p = git(r, "am", *sorted(str(f) for f in patches.glob("*.patch")), check=False)
    else:
        git(r, "checkout", "-q", "wt/x")
        p = git(r, "branch", "-D", "master", check=False)
    assert p.returncode != 0, (route, p.stdout + p.stderr)
    assert refused(p), (route, p.stdout + p.stderr)
    assert git(r, "rev-parse", "--verify", "-q", "refs/heads/master", check=False).stdout.strip() == before, route


@needs_sh
def test_b2_a_move_to_a_tree_with_a_full_verdict_passes_and_other_refs_are_free(gated):
    r = gated
    x = head(r, "wt/x")
    git(r, "branch", "-q", "free", "wt/x")                                  # another branch: no gate
    git(r, "update-ref", "refs/heads/free", head(r, "master"))
    git(r, "pack-refs", "--all")                    # packed-refs written, the loose master pruned: master unmoved, passes
    git(r, "pack-refs", "--all")
    add_verdict(r, tree_of(r, "wt/x"), FULL)                                # the full tier passed on that tree
    p = git(r, "-c", "merge.ff=true", "merge", "wt/x", check=False)
    assert p.returncode == 0 and head(r) == x, p.stdout + p.stderr


@needs_sh
def test_b2_a_scoped_line_beside_no_full_line_is_named_in_the_refusal(gated):
    p = git(gated, "reset", "--hard", "wt/x", check=False)
    assert refused(p) and "only a SCOPED verdict" in p.stderr, p.stderr
    (gated / "d.txt").write_text("d\n", encoding="utf-8")
    git(gated, "add", "d.txt")
    p = git(gated, "commit", "-q", "--no-verify", "-m", "a --no-verify commit on master", check=False)
    assert p.returncode != 0 and refused(p) and "no fast-tier verdict" in p.stderr, p.stderr


# ------------------------------------------------------------------------------------------------ B1

def _run_hook(r: Path, name: str, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([GIT_SH, str(SCRIPTS / name), *args], cwd=r, capture_output=True, text=True, timeout=LIMIT,
                          env=env or clean_env())


@needs_sh
def test_b1_commit_msg_on_master_accepts_only_a_full_verdict(tmp_path):
    r = tmp_path / "m"
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    commit_file(r, "a.txt", "a\n", "base")
    (r / "a.txt").write_text("a2\n", encoding="utf-8")
    git(r, "add", "a.txt")
    tree = git(r, "write-tree").stdout.strip()
    gd = Path(git(r, "rev-parse", "--absolute-git-dir").stdout.strip())
    (gd / "fasttier-pending").write_text(tree + "\n", encoding="utf-8")
    assert _run_hook(r, "commit-msg", "msg").returncode == 1                  # no verdict at all
    add_verdict(r, tree, SCOPED)
    p = _run_hook(r, "commit-msg", "msg")
    assert p.returncode == 1 and "no FULL verdict" in p.stderr, p.stderr      # a T1 line alone does not pass
    git(r, "checkout", "-q", "-b", "wt/y")
    assert _run_hook(r, "commit-msg", "msg").returncode == 0                  # off master the scoped line counts
    git(r, "checkout", "-q", "master")
    add_verdict(r, tree, FULL)
    assert _run_hook(r, "commit-msg", "msg").returncode == 0                  # a full line on master passes


DYING_PRE_COMMIT = textwrap.dedent('''\
    #!/bin/sh
    # stands in for a pre-commit killed after writing its pending marker (Q-161): git on Windows reads it as a pass
    gitdir=$(git rev-parse --absolute-git-dir)
    git write-tree > "$gitdir/fasttier-pending"
    exit 0
    ''')


@needs_sh
@pytest.mark.parametrize("layer", ["commit-msg", "reference-transaction"])
def test_b1_a_merge_whose_hook_dies_is_refused_with_the_workers_t1_line_present(tmp_path, layer):
    """The red team's B1 path: the merge commits exactly the worker's tree, which carries a T1 line; its pre-commit
    dies after `pending` (read as a pass). Each layer refuses it on its own: commit-msg with the reference-transaction
    hook absent, and the reference-transaction hook with commit-msg replaced by the old any-verdict gate."""
    r = tmp_path / "k"
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    git(r, "config", "core.autocrlf", "false")
    commit_file(r, "a.txt", "a\n", "base")
    git(r, "checkout", "-q", "-b", "wt/x")
    commit_file(r, "b.txt", "b\n", "worker")
    git(r, "checkout", "-q", "master")
    add_verdict(r, tree_of(r, "master"), FULL)
    add_verdict(r, tree_of(r, "wt/x"), SCOPED)
    hooks = Path(git(r, "rev-parse", "--absolute-git-dir").stdout.strip()) / "hooks"
    hooks.mkdir(exist_ok=True)
    (hooks / "pre-commit").write_text(DYING_PRE_COMMIT, encoding="utf-8", newline="\n")
    (hooks / "pre-merge-commit").write_bytes((SCRIPTS / "pre-merge-commit").read_bytes())
    if layer == "commit-msg":
        (hooks / "commit-msg").write_bytes((SCRIPTS / "commit-msg").read_bytes())
    else:
        old_gate = (SCRIPTS / "commit-msg").read_text(encoding="utf-8")
        old_gate = old_gate.replace('if [ "$branch" = "master" ]; then', 'if false; then')   # Q-161's any-verdict gate
        (hooks / "commit-msg").write_text(old_gate, encoding="utf-8", newline="\n")
        (hooks / "reference-transaction").write_bytes((SCRIPTS / "reference-transaction").read_bytes())
    before = head(r)
    p = git(r, "merge", "--no-ff", "-m", "merge wt/x", "wt/x", check=False)
    assert p.returncode != 0, p.stdout + p.stderr
    assert head(r) == before
    if layer == "commit-msg":
        assert "commit-msg: REFUSED" in p.stderr, p.stderr
    else:
        assert "commit-msg: REFUSED" not in p.stderr and refused(p), p.stderr
    assert tree_of(r, "wt/x") == git(r, "write-tree").stdout.strip()       # the tree refused is the worker's own


@needs_sh
def test_b1_post_commit_and_check_verdicts_report_a_master_commit_with_only_a_scoped_verdict(tmp_path):
    r = tmp_path / "p"
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    commit_file(r, "a.txt", "a\n", "base")
    add_verdict(r, tree_of(r, "master"), FULL)
    commit_file(r, "b.txt", "b\n", "scoped only")
    add_verdict(r, tree_of(r, "master"), SCOPED)
    p = _run_hook(r, "post-commit")
    assert "NO VERDICT master" in p.stderr, p.stderr
    assert f"NO VERDICT master {head(r)}" in log_path(r).read_text(encoding="utf-8")
    listed = CV.unverified(["master"], cwd=r)
    assert [(s, why) for s, _, why in listed] == [(head(r), f"on master with only a scoped verdict for its tree "
                                                            f"{tree_of(r, 'master')[:12]} (never the full fast tier)")]
    git(r, "checkout", "-q", "-b", "wt/z")                                   # the same history seen from a worker branch
    commit_file(r, "c.txt", "c\n", "worker")
    add_verdict(r, tree_of(r, "wt/z"), SCOPED)
    assert CV.unverified(["master..wt/z"], cwd=r) == []                      # off master a scoped verdict counts
    assert CV.is_scoped(f"x{TAB}t{TAB}r{TAB}{SCOPED}") and not CV.is_scoped(f"x{TAB}t{TAB}r{TAB}{FULL}")


# ------------------------------------------------------------------------------------------------ B3

@pytest.fixture()
def hooked_master(tmp_path) -> tuple[Path, dict, Path]:
    """master with this tree's real pre-commit, commit-msg and reference-transaction hooks, stub vendor and licence
    checks, a stand-in lock that runs the real pytest of a two-module synthetic suite, and a logged command line."""
    r = tmp_path / "h"
    (r / "scripts").mkdir(parents=True)
    (r / "tests").mkdir()
    (r / "docs").mkdir()
    (r / "scripts" / "fasttier_lock.py").write_text(STUB_LOCK, encoding="utf-8")
    (r / "scripts" / "vendor_stage2.py").write_text(STUB_OK, encoding="utf-8")
    (r / "scripts" / "check_price_levels.py").write_text(STUB_OK, encoding="utf-8")
    (r / "a.py").write_text("from b import Y\nX = Y\n", encoding="utf-8", newline="\n")
    (r / "b.py").write_text("Y = 1\n", encoding="utf-8", newline="\n")
    (r / "tests" / "test_ab.py").write_text("import sys, pathlib\nsys.path.insert(0, str(pathlib.Path(__file__)"
                                           ".parent.parent))\nimport a\n\n\ndef test_x():\n    assert a.X == a.Y\n",
                                           encoding="utf-8", newline="\n")
    (r / "pyproject.toml").write_text("[tool.pytest.ini_options]\nmarkers = [\"slow\", \"heavy\"]\n", encoding="utf-8")
    (r / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    (r / "STATUS.md").write_text("status\n", encoding="utf-8")
    git(tmp_path, "init", "-q", "-b", "master", str(r))
    git(r, "config", "core.autocrlf", "false")
    git(r, "add", "-A")
    git(r, "commit", "-q", "--no-verify", "-m", "base")
    install(r, "pre-commit", "commit-msg", "reference-transaction")
    env = clean_env(STUB_LOG=tmp_path / "lock.log")
    return r, env, tmp_path / "lock.log"


@needs_sh
def test_b3_the_red_teams_pathspec_commit_with_a_needed_change_unstaged_is_refused_before_any_test(hooked_master):
    r, env, lock_log = hooked_master
    (r / "a.py").write_text("from b import Y, Z\nX = Y + Z\n", encoding="utf-8", newline="\n")   # needs b's Z
    (r / "b.py").write_text("Y = 1\nZ = 0\n", encoding="utf-8", newline="\n")                 # left unstaged
    before = head(r)
    p = git(r, "commit", "-q", "-m", "a alone", "a.py", check=False, env=env)
    out = p.stdout + p.stderr
    assert p.returncode != 0 and "E-329 B3" in out and "b.py" in out, out
    assert head(r) == before and not lock_log.exists()                      # refused before any test ran
    # control: the same tests pass on the work tree -- the refused commit would have recorded a FULL verdict for a tree
    # (a without b) that fails them
    t = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=r,
                       capture_output=True, text=True, timeout=LIMIT, env=env)
    assert t.returncode == 0, t.stdout
    p = git(r, "commit", "-q", "-m", "a and b", "a.py", "b.py", check=False, env=env)
    assert p.returncode == 0 and "tier T2" in p.stdout + p.stderr, p.stdout + p.stderr   # both: the full tier, passes


@needs_sh
def test_b3_an_untracked_module_is_refused_and_an_untracked_record_allowed(hooked_master):
    r, env, _ = hooked_master
    (r / "helper.py").write_text("H = 1\n", encoding="utf-8")
    (r / "STATUS.md").write_text("status\nnew\n", encoding="utf-8")
    git(r, "add", "STATUS.md")
    p = git(r, "commit", "-q", "-m", "a record", check=False, env=env)
    assert p.returncode != 0 and "E-329 B3" in p.stdout + p.stderr and "helper.py" in p.stdout + p.stderr
    (r / "helper.py").unlink()
    (r / "docs" / "draft.md").write_text("a draft, untracked\n", encoding="utf-8")       # a record: allowed
    p = git(r, "commit", "-q", "-m", "a record", check=False, env=env)
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "tier T2" in out and "matches the commit outside the records" in out, out

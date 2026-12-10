"""Q-240: the records tier of the pre-commit hook -- a commit that touches only the records runs only the tests marked
`records`, and its verdict never stands for a commit that touches code.

The guard lives in the installed hook (`scripts/pre-commit`, THE RECORDS TIER), never in a script of the committing
tree. Each test here runs the real hooks (`scripts/pre-commit`, `commit-msg`, `post-commit`) on a throwaway repository
whose checks are stubs: the stub "lock" logs which run it was given -- the preflight, the full fast tier or the records
tier (`-m "records and ..."`) -- and exits with a chosen code. Never the real suite, never the machine's fast-tier lock.

What they hold:

- **records-only diffs are classed records**: an addition or a modification of DECISIONS.md, STATUS.md, TASK_QUEUE.md,
  PROGRESS.md, config/mac_assignments.json or any docs/**/*.md, alone or together, runs only the records tier, writes a
  verdict marked `tier=records base=<HEAD's tree>`, and runs neither the preflight nor the full tier;
- **everything else is classed full**: every non-records path class (code at the root, tests/, prereg/, extended/,
  scripts/, vendor/, results/, a hook, pyproject.toml, CLAUDE.md, another config file, a `.py` -- or `.md.py` -- hidden in
  docs/, `Docs/` and `.MD` spellings), a records file beside a code file, a deletion or a rename (of a record too), a
  mode change, a symbolic link, a merge (MERGE_HEAD), a base tree without a verdict, a first commit, a work tree that
  is not the commit's index (an unstaged change, an untracked file -- a record included, Q-236's F2 -- or a pathspec
  commit leaving a staged code change out);
- **the records tier is checked like the full one**: a failure refuses, a file written during the run refuses (F2's
  remedy, the work tree re-checked after the run), an ignored file does not count;
- **a records verdict covers only its own records-only commit**: the commit-msg gate accepts it only when HEAD's tree is
  its base and no merge is in progress; the post-commit check and scripts/check_verdicts.py count it only for a commit
  with one parent whose tree is the base, never for a merge;
- **mutants**: each guard rule, disabled in a copy of the hooks or of check_verdicts.py, is caught by its scenario here
  (a check that cannot fail is no check).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from hook_file import install_hook
from test_git_hook_verdicts import GIT, GIT_SH, LIMIT, clean_env

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
HOOKS = ("pre-commit", "commit-msg", "post-commit")

needs_sh = pytest.mark.skipif(GIT_SH is None, reason="git's own sh (git var GIT_SHELL_PATH) not found")
pytestmark = [needs_sh, pytest.mark.records]

STUB_LOCK = r'''"""A stand-in for scripts/fasttier_lock.py: no lock, no pytest. Logs which run it was given and exits.

kind: `pf` (the preflight), `rec` (the records tier: its -m names records), `full` (the fast tier). STUB_RC_<KIND> sets
the exit code; STUB_WRITE_<KIND> names a file it writes in the tree mid-run (untracked)."""
import os, sys
args = sys.argv[1:]
if any("hook_preflight.py" in a for a in args):
    kind = "pf"
elif any(a.startswith("records and") for a in args):
    kind = "rec"
else:
    kind = "full"
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as f:
    f.write(kind + " " + " ".join(args[-2:]) + "\n")
w = os.environ.get("STUB_WRITE_" + kind.upper())
if w:
    with open(w, "w", encoding="utf-8") as f:
        f.write("written mid-run\n")
summary = os.environ.get("STUB_SUMMARY", "3 passed in 0.01s")
print(summary, flush=True)
tee = os.environ.get("S2X_FASTTIER_TEE")
if tee:
    with open(tee, "a", encoding="utf-8") as f:
        f.write(summary + "\n")
sys.exit(int(os.environ.get("STUB_RC_" + kind.upper(), "0")))
'''

#: the tracked files of the throwaway repository: the records, and one file of each other class
FILES = {
    "DECISIONS.md": "| id | date | decision | basis |\n|---|---|---|---|\n| E-1 | 2026-12-03 | a row | x |\n",
    "STATUS.md": "# Status\n",
    "TASK_QUEUE.md": "| id | task |\n|---|---|\n| Q-1 | a task |\n",
    "PROGRESS.md": "# Progress\n",
    "config/mac_assignments.json": '{"version": 1, "runs": []}\n',
    "config/other.json": "{}\n",
    "docs/a.md": "# a note\n",
    "docs/sub/deep/b.md": "# b note\n",
    "docs/plans/p.py": "X = 1\n",
    "prereg/F-1_x.md": "# a declaration\n",
    "extended/m.py": "X = 1\n",
    "tests/test_x.py": "def test_x():\n    pass\n",
    "vendor/v.txt": "vendored\n",
    "results/r.csv": "a\n1\n",
    "code.py": "X = 1\n",
    "pyproject.toml": "[tool.pytest.ini_options]\n",
    "CLAUDE.md": "# rules\n",
    ".gitignore": "ignored/\n",
}


def git(cwd: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run([GIT, *args], cwd=cwd, capture_output=True, text=True, timeout=LIMIT, env=env or clean_env())
    if check and p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {p.stdout}{p.stderr}")
    return p


def rev(r: Path, what: str = "HEAD") -> str:
    return git(r, "rev-parse", what).stdout.strip()


def common(r: Path) -> Path:
    return Path(git(r, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())


def log_text(r: Path) -> str:
    p = common(r) / "fasttier-verdicts.log"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def record_full(r: Path, what: str = "HEAD") -> None:
    """A full verdict for a revision's tree, as a passing full tier writes it."""
    with (common(r) / "fasttier-verdicts.log").open("a", encoding="utf-8") as f:
        f.write(f"{rev(r, what + '^{tree}')}\t2026-12-03T00:00:00Z\t{r}\t9 passed in 0.01s\n")


def write_hooks(dest: Path, mutate: dict[str, list[tuple[str, str]]] | None = None) -> Path:
    """This tree's hooks copied to `dest`, each (old, new) of `mutate[name]` replaced once (the text must be there)."""
    dest.mkdir(parents=True, exist_ok=True)
    for name in HOOKS:
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        for old, new in (mutate or {}).get(name, []):
            assert text.count(old) == 1, f"mutant text not found once in {name}: {old!r}"
            text = text.replace(old, new)
        (dest / name).write_bytes(text.encode("utf-8"))
    return dest


def make_repo(tmp: Path, hooks: Path | None = None, verified: bool = True) -> Path:
    r = tmp / "repo"
    (r / "scripts").mkdir(parents=True)
    git(tmp, "init", "-q", "-b", "main", str(r))
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false"), ("commit.gpgsign", "false"),
                 ("core.filemode", "false")):
        git(r, "config", k, v)
    (r / "scripts" / "vendor_stage2.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (r / "scripts" / "check_price_levels.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (r / "scripts" / "fasttier_lock.py").write_text(STUB_LOCK, encoding="utf-8")
    (r / "scripts" / "hook_preflight.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
    (r / "scripts" / "fasttier_xdist.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
    for rel, text in FILES.items():
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    git(r, "add", "-A")
    git(r, "commit", "-q", "--no-verify", "-m", "init")
    if verified:
        record_full(r)
    src = hooks or write_hooks(tmp / "hooks-src")
    hk = common(r) / "hooks"
    hk.mkdir(exist_ok=True)
    for name in HOOKS:
        install_hook(hk / name, src=src / name)     # Q-266: executable, as git needs off Windows
    return r


@pytest.fixture()
def repo(tmp_path) -> Path:
    return make_repo(tmp_path)


def env(tmp: Path, **kw) -> dict:
    return clean_env(STUB_LOG=tmp / "stub.log", GIT_PUSH_ON_COMMIT="0", **kw)


def runs(tmp: Path) -> list[str]:
    p = tmp / "stub.log"
    return [ln.split()[0] for ln in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def edit(r: Path, rel: str, text: str = "an added line\n") -> None:
    p = r / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(text)


def commit(r: Path, tmp: Path, *paths: str, args: tuple[str, ...] = (), **kw) -> subprocess.CompletedProcess:
    if paths:
        git(r, "add", "--", *paths)
    return git(r, "commit", "-q", "-m", "a commit", *args, env=env(tmp, **kw), check=False)


def verdict_line(r: Path, what: str = "HEAD") -> list[str]:
    tree = rev(r, what + "^{tree}")
    lines = [ln.split("\t") for ln in log_text(r).splitlines() if ln.startswith(tree + "\t")]
    assert lines, f"no verdict for {tree}"
    return lines[-1]


def assert_records(r: Path, tmp: Path, p: subprocess.CompletedProcess, base: str) -> None:
    assert p.returncode == 0, p.stdout + p.stderr
    assert runs(tmp) == ["rec"], runs(tmp)
    rec = verdict_line(r)
    assert rec[3].startswith(f"tier=records base={base} "), rec
    assert "NO VERDICT" not in p.stderr


def assert_full(r: Path, tmp: Path, p: subprocess.CompletedProcess) -> None:
    assert p.returncode == 0, p.stdout + p.stderr
    assert runs(tmp) == ["pf", "full"], runs(tmp)
    assert not verdict_line(r)[3].startswith("tier="), "a full run wrote a marked verdict"


# ------------------------------------------------------------------------------------------------ records-only

RECORD_PATHS = ["DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "config/mac_assignments.json",
                "docs/a.md", "docs/sub/deep/b.md"]


@pytest.mark.parametrize("rel", RECORD_PATHS + ["docs/new.md", "docs/reviews/new/deeper.md"])
def test_a_records_only_diff_runs_only_the_records_tier(repo, tmp_path, rel):
    base = rev(repo, "HEAD^{tree}")
    edit(repo, rel)
    p = commit(repo, tmp_path, rel)
    assert_records(repo, tmp_path, p, base)


def test_every_record_at_once_is_records_and_a_records_commit_over_a_records_commit_too(repo, tmp_path):
    base = rev(repo, "HEAD^{tree}")
    for rel in RECORD_PATHS:
        edit(repo, rel)
    assert_records(repo, tmp_path, commit(repo, tmp_path, *RECORD_PATHS), base)
    (tmp_path / "stub.log").unlink()
    base2 = rev(repo, "HEAD^{tree}")                                   # its tree has only the records verdict
    edit(repo, "DECISIONS.md", "| E-2 | 2026-12-03 | a second row | x |\n")
    assert_records(repo, tmp_path, commit(repo, tmp_path, "DECISIONS.md"), base2)


def test_commit_all_of_records_is_records(repo, tmp_path):
    base = rev(repo, "HEAD^{tree}")
    edit(repo, "STATUS.md")
    edit(repo, "docs/a.md")
    assert_records(repo, tmp_path, commit(repo, tmp_path, args=("-a",)), base)


def test_an_ignored_file_does_not_stop_the_records_tier(repo, tmp_path):
    base = rev(repo, "HEAD^{tree}")
    edit(repo, "ignored/scratch.log")
    edit(repo, "DECISIONS.md")
    assert_records(repo, tmp_path, commit(repo, tmp_path, "DECISIONS.md"), base)


# ------------------------------------------------------------------------------------------------ full

NON_RECORDS = ["code.py", "tests/test_x.py", "prereg/F-1_x.md", "prereg/F-2_new.md", "extended/m.py", "scripts/s.py",
               "vendor/v.txt", "results/r.csv", "scripts/pre-commit", "pyproject.toml", "CLAUDE.md",
               "config/other.json", "docs/plans/p.py", "docs/hidden.py", "docs/x.md.py", "docs/sub/x.MD",
               "README.md", ".gitattributes", "config/mac_assignments.json.bak", "x/docs/a.md"]


@pytest.mark.parametrize("rel", NON_RECORDS)
def test_every_non_records_path_class_runs_the_full_tier(repo, tmp_path, rel):
    edit(repo, rel)
    assert_full(repo, tmp_path, commit(repo, tmp_path, rel))


@pytest.mark.parametrize("rel", ["code.py", "docs/hidden.py", "prereg/F-1_x.md", "tests/test_x.py"])
def test_a_record_beside_any_other_path_runs_the_full_tier(repo, tmp_path, rel):
    edit(repo, "DECISIONS.md")
    edit(repo, rel)
    assert_full(repo, tmp_path, commit(repo, tmp_path, "DECISIONS.md", rel))


@pytest.mark.parametrize("victim", ["docs/a.md", "code.py", "DECISIONS.md"])
def test_a_deletion_runs_the_full_tier_even_of_a_record(repo, tmp_path, victim):
    git(repo, "rm", "-q", victim)
    if victim != "DECISIONS.md":
        edit(repo, "DECISIONS.md")
        git(repo, "add", "DECISIONS.md")
    assert_full(repo, tmp_path, commit(repo, tmp_path))


@pytest.mark.parametrize("src,dst", [("docs/a.md", "docs/renamed.md"), ("code.py", "docs/code.md"),
                                     ("docs/a.md", "docs/a.py")])
def test_a_rename_runs_the_full_tier(repo, tmp_path, src, dst):
    git(repo, "mv", src, dst)
    assert_full(repo, tmp_path, commit(repo, tmp_path))


@pytest.mark.parametrize("rel", ["docs/a.md", "DECISIONS.md"])
def test_a_mode_change_runs_the_full_tier(repo, tmp_path, rel):
    git(repo, "update-index", "--chmod=+x", rel)
    assert_full(repo, tmp_path, commit(repo, tmp_path))


def test_a_mode_change_beside_a_content_change_runs_the_full_tier(repo, tmp_path):
    edit(repo, "docs/a.md")
    git(repo, "add", "docs/a.md")
    git(repo, "update-index", "--chmod=+x", "docs/a.md")
    assert_full(repo, tmp_path, commit(repo, tmp_path))


def test_a_symbolic_link_named_like_a_record_runs_the_full_tier(repo, tmp_path):
    p = subprocess.run([GIT, "hash-object", "-w", "--stdin"], cwd=repo, input="../code.py", capture_output=True,
                       text=True, timeout=LIMIT, env=clean_env())
    blob = p.stdout.strip()
    git(repo, "update-index", "--add", "--cacheinfo", f"120000,{blob},docs/link.md")
    # the work tree must match the index for the records tier; a link the platform cannot make is written as its text
    # (git's own fallback), so the work tree check is not what decides here: the mode is
    git(repo, "config", "core.symlinks", "false")
    (repo / "docs" / "link.md").write_text("../code.py", encoding="utf-8")
    assert_full(repo, tmp_path, commit(repo, tmp_path))


def test_a_merge_runs_the_full_tier_whatever_it_touches(repo, tmp_path):
    git(repo, "checkout", "-q", "-b", "side")
    edit(repo, "docs/a.md", "on side\n")
    git(repo, "add", "docs/a.md")
    git(repo, "commit", "-q", "--no-verify", "-m", "side records")
    git(repo, "checkout", "-q", "main")
    edit(repo, "STATUS.md", "on main\n")
    git(repo, "add", "STATUS.md")
    git(repo, "commit", "-q", "--no-verify", "-m", "main records")
    record_full(repo)
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "side", env=env(tmp_path))
    assert (Path(git(repo, "rev-parse", "--absolute-git-dir").stdout.strip()) / "MERGE_HEAD").exists()
    p = git(repo, "commit", "-q", "-m", "the merge", env=env(tmp_path), check=False)
    assert_full(repo, tmp_path, p)
    assert len(git(repo, "rev-list", "--parents", "-n", "1", "HEAD").stdout.split()) == 3


def test_a_base_tree_without_a_verdict_runs_the_full_tier(tmp_path):
    r = make_repo(tmp_path, verified=False)
    edit(r, "DECISIONS.md")
    assert_full(r, tmp_path, commit(r, tmp_path, "DECISIONS.md"))


def test_a_base_whose_only_verdict_is_another_trees_runs_the_full_tier(repo, tmp_path):
    edit(repo, "code.py")
    git(repo, "add", "code.py")
    git(repo, "commit", "-q", "--no-verify", "-m", "an untested code commit")      # its tree has no verdict
    edit(repo, "DECISIONS.md")
    assert_full(repo, tmp_path, commit(repo, tmp_path, "DECISIONS.md"))


def test_a_first_commit_runs_the_full_tier(tmp_path):
    r = tmp_path / "fresh"
    git(tmp_path, "init", "-q", "-b", "main", str(r))
    src = make_repo(tmp_path / "src")
    for rel in ("scripts/vendor_stage2.py", "scripts/check_price_levels.py", "scripts/fasttier_lock.py",
                "scripts/hook_preflight.py", "scripts/fasttier_xdist.py"):
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, r / rel)
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false")):
        git(r, "config", k, v)
    hk = common(r) / "hooks"
    for name in HOOKS:
        install_hook(hk / name, src=common(src) / "hooks" / name)
    (r / "DECISIONS.md").write_text("| E-1 | x |\n", encoding="utf-8")
    git(r, "add", "-A")
    p = git(r, "commit", "-q", "-m", "first", env=env(tmp_path), check=False)
    assert p.returncode == 0, p.stdout + p.stderr
    assert runs(tmp_path) == ["pf", "full"]


@pytest.mark.parametrize("dirt", ["unstaged code", "unstaged record", "untracked code", "untracked record",
                                  "untracked declaration"])
def test_a_work_tree_that_is_not_the_commits_index_runs_the_full_tier(repo, tmp_path, dirt):
    """Q-236's fix check F2: the tests read the work tree, so a records tier may only run when the work tree is exactly
    what the commit records -- a pin row staged beside its declaration left untracked must not pass on the declaration
    the commit lacks."""
    edit(repo, "DECISIONS.md", "| E-2 | 2026-12-03 | pins prereg/F-9_new.md | x |\n")
    git(repo, "add", "DECISIONS.md")
    {"unstaged code": lambda: edit(repo, "code.py"),
     "unstaged record": lambda: edit(repo, "STATUS.md"),
     "untracked code": lambda: edit(repo, "extended/new.py"),
     "untracked record": lambda: edit(repo, "docs/untracked.md"),
     "untracked declaration": lambda: edit(repo, "prereg/F-9_new.md")}[dirt]()
    assert_full(repo, tmp_path, commit(repo, tmp_path))


def test_a_pathspec_commit_that_leaves_a_staged_code_change_out_runs_the_full_tier(repo, tmp_path):
    edit(repo, "code.py")
    git(repo, "add", "code.py")                       # staged, but not in the commit below
    edit(repo, "DECISIONS.md")
    p = git(repo, "commit", "-q", "-m", "only the record", "--", "DECISIONS.md", env=env(tmp_path), check=False)
    assert_full(repo, tmp_path, p)


def test_an_empty_commit_runs_the_full_tier(repo, tmp_path):
    p = git(repo, "commit", "-q", "--allow-empty", "-m", "empty", env=env(tmp_path), check=False)
    assert_full(repo, tmp_path, p)


# ------------------------------------------------------------------------------------------------ the records run

def test_a_failing_records_tier_refuses_and_records_nothing(repo, tmp_path):
    before = rev(repo)
    edit(repo, "DECISIONS.md")
    p = commit(repo, tmp_path, "DECISIONS.md", STUB_RC_REC=1)
    assert p.returncode != 0 and rev(repo) == before
    assert runs(tmp_path) == ["rec"]
    assert "records tier FAILED" in p.stderr
    assert "tier=records" not in log_text(repo)


def test_an_empty_records_selection_refuses(repo, tmp_path):
    """pytest's exit 5 (no test selected: the marker gone) is a refusal, never a pass."""
    before = rev(repo)
    edit(repo, "DECISIONS.md")
    p = commit(repo, tmp_path, "DECISIONS.md", STUB_RC_REC=5, STUB_SUMMARY="no tests ran")
    assert p.returncode != 0 and rev(repo) == before


@pytest.mark.parametrize("written", ["docs/late.md", "prereg/F-9_late.md", "extended/late.py"])
def test_a_file_written_during_the_records_tier_refuses(repo, tmp_path, written):
    before = rev(repo)
    edit(repo, "DECISIONS.md")
    p = commit(repo, tmp_path, "DECISIONS.md", STUB_WRITE_REC=str(repo / written))
    assert p.returncode != 0 and rev(repo) == before, p.stdout + p.stderr
    assert "work tree changed while the records tier ran" in p.stderr
    assert "tier=records" not in log_text(repo)


def test_the_records_tier_reports_its_tier_and_reason(repo, tmp_path):
    edit(repo, "DECISIONS.md")
    p = commit(repo, tmp_path, "DECISIONS.md")
    assert "the tier: records" in p.stderr                 # git sends a hook's stdout to stderr
    edit(repo, "code.py")
    p = commit(repo, tmp_path, "code.py")
    assert "the tier: full (code.py is not a records file)" in p.stderr


# ------------------------------------------------------------------------------------------------ the readers

def _gitdir(r: Path) -> Path:
    return Path(git(r, "rev-parse", "--absolute-git-dir").stdout.strip())


def _commit_msg(r: Path) -> subprocess.CompletedProcess:
    msg = r.parent / "msg.txt"
    msg.write_text("m\n", encoding="utf-8")
    return subprocess.run([GIT_SH, str(common(r) / "hooks" / "commit-msg"), str(msg)], cwd=r, capture_output=True,
                          text=True, timeout=LIMIT, env=clean_env())


def _pending_with_line(r: Path, mark: str) -> str:
    """The commit's index staged with a record changed, `fasttier-pending` naming its tree (a pre-commit that started
    and died) and one verdict line for that tree carrying `mark` as its pass line."""
    edit(r, "DECISIONS.md")
    git(r, "add", "DECISIONS.md")
    tree = git(r, "write-tree").stdout.strip()
    (_gitdir(r) / "fasttier-pending").write_text(tree + "\n", encoding="utf-8")
    with (common(r) / "fasttier-verdicts.log").open("a", encoding="utf-8") as f:
        f.write(f"{tree}\t2026-12-03T00:00:00Z\t{r}\t{mark}\n")
    return tree


def test_commit_msg_accepts_a_records_verdict_over_head_and_a_full_one(repo, tmp_path):
    _pending_with_line(repo, f"tier=records base={rev(repo, 'HEAD^{tree}')} 1 passed")
    assert _commit_msg(repo).returncode == 0
    r2 = make_repo(tmp_path / "two")
    _pending_with_line(r2, "1 passed")
    assert _commit_msg(r2).returncode == 0


@pytest.mark.parametrize("mark", ["tier=records base=" + "0" * 40 + " 1 passed", "tier=T1 base=abc 1 passed",
                                  "tier=records 1 passed"])
def test_commit_msg_refuses_a_scoped_verdict_that_is_not_over_head(repo, mark):
    _pending_with_line(repo, mark)
    p = _commit_msg(repo)
    assert p.returncode == 1 and "REFUSED" in p.stderr


def test_commit_msg_refuses_a_records_verdict_for_a_merge(repo):
    _pending_with_line(repo, f"tier=records base={rev(repo, 'HEAD^{tree}')} 1 passed")
    (_gitdir(repo) / "MERGE_HEAD").write_text(rev(repo) + "\n", encoding="utf-8")
    p = _commit_msg(repo)
    assert p.returncode == 1 and "REFUSED" in p.stderr


def test_post_commit_counts_a_records_verdict_only_over_its_own_parent(repo, tmp_path):
    edit(repo, "DECISIONS.md")
    p = commit(repo, tmp_path, "DECISIONS.md")
    assert p.returncode == 0 and "NO VERDICT" not in p.stderr
    tree = rev(repo, "HEAD^{tree}")                  # its records verdict names this commit's parent's tree
    edit(repo, "code.py")
    git(repo, "add", "code.py")
    git(repo, "commit", "-q", "--no-verify", "-m", "code, unverified", env=env(tmp_path))
    git(repo, "read-tree", tree)                     # the same records tree committed again, over the code commit
    git(repo, "checkout-index", "-a", "-f")
    p = git(repo, "commit", "-q", "--no-verify", "-m", "the records tree again over a code commit",
            env=env(tmp_path), check=False)
    assert p.returncode == 0 and rev(repo, "HEAD^{tree}") == tree
    assert "NO VERDICT" in p.stderr


def _check(r: Path, *rng: str, script: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script or SCRIPTS / "check_verdicts.py"), "--tiers", *rng], cwd=r,
                          capture_output=True, text=True, timeout=LIMIT, env=clean_env())


def _tiers(out: str) -> dict[str, str]:
    return {ln.split()[1]: ln.split()[0] for ln in out.splitlines()
            if ln.split() and ln.split()[0] in ("full", "records", "merge", "none")}


def _add_line(r: Path, tree: str, mark: str) -> None:
    with (common(r) / "fasttier-verdicts.log").open("a", encoding="utf-8") as f:
        f.write(f"{tree}\t2026-12-03T00:00:00Z\t{r}\t{mark}\n")


def _plain_commit(r: Path, rel: str, msg: str) -> str:
    edit(r, rel, msg + "\n")
    git(r, "add", rel)
    git(r, "commit", "-q", "--no-verify", "-m", msg)
    return rev(r)


def check_verdicts_scenario(r: Path, script: Path | None = None) -> tuple[dict[str, str], dict[str, str]]:
    """A range holding: a records commit over its parent (records), a code commit whose tree has only a records line
    over another base (none), a merge whose tree has only a records line above an unclean parent (none), a full one
    (full). Returns (the commit names -> sha, sha -> tier)."""
    base = rev(r)
    c_rec = _plain_commit(r, "DECISIONS.md", "rec")
    _add_line(r, rev(r, "HEAD^{tree}"), f"tier=records base={rev(r, 'HEAD~1^{tree}')} 1 passed")
    c_code = _plain_commit(r, "code.py", "code")
    _add_line(r, rev(r, "HEAD^{tree}"), f"tier=records base={rev(r, base + '^{tree}')} 1 passed")   # not its parent
    git(r, "checkout", "-q", "-b", "side", c_rec)
    c_side = _plain_commit(r, "extended/m.py", "side code")                 # unverified
    git(r, "checkout", "-q", "main")
    git(r, "merge", "-q", "--no-ff", "--no-verify", "-m", "merge side", "side")
    c_merge = rev(r)
    _add_line(r, rev(r, "HEAD^{tree}"), f"tier=records base={rev(r, 'HEAD~1^{tree}')} 1 passed")
    c_full = _plain_commit(r, "STATUS.md", "full")
    _add_line(r, rev(r, "HEAD^{tree}"), "5 passed")
    p = _check(r, f"{base}..{c_full}", script=script)
    names = {"rec": c_rec, "code": c_code, "side": c_side, "merge": c_merge, "full": c_full}
    return names, _tiers(p.stdout)


def test_check_verdicts_tells_a_records_verdict_from_a_full_one_and_never_counts_it_for_code_or_a_merge(repo):
    names, tiers = check_verdicts_scenario(repo)
    assert tiers[names["rec"]] == "records"
    assert tiers[names["code"]] == "none"
    assert tiers[names["side"]] == "none"
    assert tiers[names["merge"]] == "none"
    assert tiers[names["full"]] == "full"
    sys.path.insert(0, str(SCRIPTS))
    try:
        import check_verdicts as CV
    finally:
        sys.path.pop(0)
    full, recs = CV.read_verdicts(common(repo) / "fasttier-verdicts.log")
    assert rev(repo, names["rec"] + "^{tree}") not in full and rev(repo, names["rec"] + "^{tree}") in recs


def _gate(r: Path, rng: str, script: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script or SCRIPTS / "check_verdicts.py"), "--merge-gate", rng], cwd=r,
                          capture_output=True, text=True, timeout=LIMIT, env=clean_env())


def gate_scenario(r: Path) -> list[str]:
    """Three ranges the gate must send to the fast tier: a tip that is a merge with no verdict of its own (its
    parents clean), a records commit under a full tip, an unverified commit under a full tip."""
    base = rev(r)
    git(r, "checkout", "-q", "-b", "side")
    _plain_commit(r, "extended/m.py", "side")
    record_full(r)
    git(r, "checkout", "-q", "main")
    _plain_commit(r, "code.py", "main")
    record_full(r)
    git(r, "merge", "-q", "--no-ff", "--no-verify", "-m", "merge side", "side")
    out = [f"{base}..{rev(r)}"]                                    # fixed tips: HEAD moves on
    base = rev(r)
    c = _plain_commit(r, "code.py", "full")
    record_full(r)
    _plain_commit(r, "docs/a.md", "records")
    _add_line(r, rev(r, "HEAD^{tree}"), f"tier=records base={rev(r, c + '^{tree}')} 1 passed")
    _plain_commit(r, "code.py", "full tip")
    record_full(r)
    out.append(f"{base}..{rev(r)}")
    base = rev(r)
    _plain_commit(r, "code.py", "unverified")
    _plain_commit(r, "code.py", "full tip")
    record_full(r)
    out.append(f"{base}..{rev(r)}")
    return out


GATE_MUTANTS = [
    ("G1", "a tip without its own full verdict", ('    if tiers[tip] != "full":', "    if False:")),
    ("G2", "a records commit in the range", ("    if rec:", "    if False:")),
    ("G3", "an unclean commit in the range", ("    if bad:", "    if False:")),
]


def test_the_merge_gate_sends_each_scenario_to_the_fast_tier(repo):
    for rng in gate_scenario(repo):
        assert _gate(repo, rng).returncode == 1, rng


@pytest.mark.parametrize("mid,what,edit_", GATE_MUTANTS, ids=[m[0] for m in GATE_MUTANTS])
def test_each_merge_gate_rule_is_caught(tmp_path, mid, what, edit_):
    text = (SCRIPTS / "check_verdicts.py").read_text(encoding="utf-8")
    assert text.count(edit_[0]) == 1, edit_[0]
    script = tmp_path / "check_verdicts_mutant.py"
    script.write_text(text.replace(edit_[0], edit_[1]), encoding="utf-8")
    r = make_repo(tmp_path / "m")
    codes = [_gate(r, rng, script).returncode for rng in gate_scenario(r)]
    assert 0 in codes, f"{mid} ({what}) SURVIVED: {codes}"


def test_the_merge_gate_skips_the_fast_part_only_for_a_full_tip_and_no_records_commit_in_the_range(repo):
    """The red team's B-1 (3): the merge checklist's E-274 shortcut needs a FULL verdict at the tip; a branch holding
    any records-tier commit (it ran only the marked tests) or an unclean one runs the fast tier at the merge."""
    base = rev(repo)
    _plain_commit(repo, "code.py", "code")
    record_full(repo)
    p = _gate(repo, f"{base}..HEAD")
    assert p.returncode == 0 and p.stdout.startswith("SKIP"), p.stdout + p.stderr
    c_full = rev(repo)
    _plain_commit(repo, "docs/a.md", "a records commit at the tip")
    _add_line(repo, rev(repo, "HEAD^{tree}"), f"tier=records base={rev(repo, c_full + '^{tree}')} 1 passed")
    assert _tiers(_check(repo, f"{base}..HEAD").stdout)[rev(repo)] == "records"
    p = _gate(repo, f"{base}..HEAD")
    assert p.returncode == 1 and "no full verdict" in p.stdout and "its tier: records" in p.stdout, p.stdout
    _plain_commit(repo, "code.py", "code above the records commit")
    record_full(repo)                                                     # a full tip above a records commit
    p = _gate(repo, f"{base}..HEAD")
    assert p.returncode == 1 and "records-tier" in p.stdout, p.stdout
    p = _gate(repo, f"{c_full}~1..{c_full}")                              # the full commit alone: may skip
    assert p.returncode == 0, p.stdout
    _plain_commit(repo, "code.py", "an unverified tip")
    p = _gate(repo, f"{rev(repo, 'HEAD~1')}..HEAD")
    assert p.returncode == 1 and "no full verdict" in p.stdout, p.stdout
    assert _gate(repo, "HEAD").returncode == 2                            # one range, always


def test_check_verdicts_ignores_replace_refs(repo):
    """m-4: a replace ref cannot lend an unverified commit another commit's tree (GIT_NO_REPLACE_OBJECTS)."""
    base = rev(repo)
    c_ok = _plain_commit(repo, "code.py", "verified")
    record_full(repo)
    c_bad = _plain_commit(repo, "extended/m.py", "unverified")
    git(repo, "replace", c_bad, c_ok)                                     # c_bad now reads as c_ok's tree
    assert rev(repo, c_bad + "^{tree}") == rev(repo, c_ok + "^{tree}")    # git honours it by default
    assert _tiers(_check(repo, f"{base}..{c_bad}").stdout)[c_bad] == "none"


@pytest.mark.parametrize("side_touches", [["docs/a.md"], ["code.py"]])
def test_the_leads_merge_with_its_own_rows_never_takes_the_records_tier(repo, tmp_path, side_touches):
    """The lead's practice: `git merge --no-commit` of a branch, its decision row and STATUS lines added in the merge
    commit, the commit concluded with MERGE_HEAD present -- always the full tier, even when the branch and the lead's
    lines touch only records."""
    git(repo, "checkout", "-q", "-b", "wt/x")
    for rel in side_touches:
        edit(repo, rel, "the branch's change\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "the branch")
    record_full(repo)
    git(repo, "checkout", "-q", "main")
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "wt/x", env=env(tmp_path))
    for rel in ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md"):
        edit(repo, rel, "the lead's line\n")
        git(repo, "add", rel)
    p = git(repo, "commit", "-q", "-m", "E-999: merged", env=env(tmp_path), check=False)
    assert_full(repo, tmp_path, p)
    assert len(git(repo, "rev-list", "--parents", "-n", "1", "HEAD").stdout.split()) == 3


# ------------------------------------------------------------------------------------------------ mutants

def _scenario_merge(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "checkout", "-q", "-b", "side")
    _plain_commit(r, "code.py", "side code")
    git(r, "checkout", "-q", "main")
    git(r, "merge", "-q", "--no-ff", "--no-commit", "side", env=env(tmp))
    git(r, "reset", "-q", "--", "code.py")             # the merge's code change left out: only a record staged
    git(r, "checkout", "--", "code.py")
    edit(r, "DECISIONS.md")
    git(r, "add", "DECISIONS.md")
    git(r, "commit", "-q", "-m", "merge", env=env(tmp), check=False)
    return runs(tmp)[-1:] == ["full"]


def _scenario_path(rel: str):
    def run(tmp: Path, hooks: Path) -> bool:
        r = make_repo(tmp, hooks)
        edit(r, rel)
        commit(r, tmp, rel)
        return runs(tmp) == ["pf", "full"]
    return run


def _scenario_delete(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "rm", "-q", "docs/a.md")
    commit(r, tmp)
    return runs(tmp) == ["pf", "full"]


def _scenario_mode(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "update-index", "--chmod=+x", "docs/a.md")
    commit(r, tmp)
    return runs(tmp) == ["pf", "full"]


def _scenario_unverified_base(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks, verified=False)
    edit(r, "DECISIONS.md")
    commit(r, tmp, "DECISIONS.md")
    return runs(tmp) == ["pf", "full"]


def _scenario_dirty(kind: str):
    def run(tmp: Path, hooks: Path) -> bool:
        r = make_repo(tmp, hooks)
        edit(r, "DECISIONS.md")
        git(r, "add", "DECISIONS.md")
        edit(r, "code.py" if kind == "unstaged" else "prereg/F-9_new.md")
        commit(r, tmp)
        return runs(tmp) == ["pf", "full"]
    return run


def _scenario_written_mid_run(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    before = rev(r)
    edit(r, "DECISIONS.md")
    commit(r, tmp, "DECISIONS.md", STUB_WRITE_REC=str(r / "prereg" / "F-9_late.md"))
    return rev(r) == before


def _scenario_failing(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    before = rev(r)
    edit(r, "DECISIONS.md")
    commit(r, tmp, "DECISIONS.md", STUB_RC_REC=1)
    return rev(r) == before


def _scenario_marked(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    edit(r, "DECISIONS.md")
    commit(r, tmp, "DECISIONS.md")
    return verdict_line(r)[3].startswith("tier=records base=")


def _scenario_cm_base(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    _pending_with_line(r, "tier=records base=" + "0" * 40 + " 1 passed")
    return _commit_msg(r).returncode == 1


def _scenario_cm_merge(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    _pending_with_line(r, f"tier=records base={rev(r, 'HEAD^{tree}')} 1 passed")
    (_gitdir(r) / "MERGE_HEAD").write_text(rev(r) + "\n", encoding="utf-8")
    return _commit_msg(r).returncode == 1


def _scenario_pc_base(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    edit(r, "code.py")
    git(r, "add", "code.py")
    tree = git(r, "write-tree").stdout.strip()
    _add_line(r, tree, "tier=records base=" + "0" * 40 + " 1 passed")
    p = git(r, "commit", "-q", "--no-verify", "-m", "code", env=env(tmp), check=False)
    return "NO VERDICT" in p.stderr


#: (id, what is disabled, {file: [(old, new)]}, the scenario that must catch it). Each `old` is found exactly once.
HOOK_MUTANTS = [
    ("M1", "the merge/sequencer check", {"pre-commit": [
        ("for _st in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply; do",
         "for _st in NOTHING_AT_ALL; do")]}, _scenario_merge),
    ("M2", "the allow-list (any path a record)", {"pre-commit": [
        ('        docs/*.md) return 0 ;;\n    esac\n    return 1', '        docs/*.md) return 0 ;;\n    esac\n    return 0')]},
     _scenario_path("code.py")),
    ("M3", "the allow-list's .md anchor (docs/* a record)", {"pre-commit": [
        ("        docs/*.md) return 0 ;;", "        docs/*) return 0 ;;")]}, _scenario_path("docs/hidden.py")),
    ("M4", "the allow-list's docs/ anchor (*.md a record)", {"pre-commit": [
        ("        docs/*.md) return 0 ;;", "        *.md) return 0 ;;")]}, _scenario_path("prereg/F-1_x.md")),
    ("M5", "the status and mode rule (a deletion a record)", {"pre-commit": [
        ('        if [ "$_om" != "$_want_old" ] || [ "$_nm" != 100644 ]; then', "        if false; then"),
        ("            *)\n                TIER_WHY=\"status $_status", "            X)\n                TIER_WHY=\"status $_status")]},
     _scenario_delete),
    ("M6", "the mode rule (a mode change a record)", {"pre-commit": [
        ('        if [ "$_om" != "$_want_old" ] || [ "$_nm" != 100644 ]; then', "        if false; then")]},
     _scenario_mode),
    ("M7", "the base tree's verdict", {"pre-commit": [
        ('    if ! grep -q "^$HEAD_TREE$TAB" "$COMMON/fasttier-verdicts.log" 2>/dev/null; then',
         "    if false; then")]}, _scenario_unverified_base),
    ("M8", "the work tree before the run: unstaged", {"pre-commit": [
        ("    if ! index_git diff --quiet --no-ext-diff --no-textconv --ignore-submodules=none; then",
         "    if false; then")]}, _scenario_dirty("unstaged")),
    ("M9", "the work tree before the run: untracked", {"pre-commit": [
        ('    if [ -n "$_untracked" ]; then', "    if false; then")]}, _scenario_dirty("untracked")),
    ("M10", "the work tree after the run", {"pre-commit": [
        ("    if ! worktree_is_index; then\n        refuse", "    if false; then\n        refuse")]},
     _scenario_written_mid_run),
    ("M11", "the records tier's exit code", {"pre-commit": [
        ('    if [ "$RT_RC" -ne 0 ]; then', "    if false; then")]}, _scenario_failing),
    ("M12", "the records verdict's mark", {"pre-commit": [
        ("printf '%s\\t%s\\t%s\\ttier=records base=%s %s\\n' \"$TREE\" \"$NOW\" \"$REPO_ROOT\" \"$HEAD_TREE\" \"$SUMMARY\"",
         "printf '%s\\t%s\\t%s\\t%s%s\\n' \"$TREE\" \"$NOW\" \"$REPO_ROOT\" \"\" \"$SUMMARY\"")]}, _scenario_marked),
    ("M13", "commit-msg's base binding", {"commit-msg": [
        ('else if (seq == 0 && b != "" && index($4, "tier=records base=" b " ") == 1) ok = 1',
         'else if (seq == 0) ok = 1')]}, _scenario_cm_base),
    ("M14", "commit-msg's merge rule", {"commit-msg": [
        ("        seq=1\n", "        seq=0\n")]}, _scenario_cm_merge),
    ("M15", "post-commit's base binding", {"post-commit": [
        ("'$1 == t && NF >= 4 && index($4, \"tier=records base=\" b \" \") == 1 { ok = 1 } END { exit ok ? 0 : 1 }'",
         "'$1 == t { ok = 1 } END { exit ok ? 0 : 1 }'")]}, _scenario_pc_base),
]


@pytest.mark.parametrize("mid,what,edits,scenario", HOOK_MUTANTS, ids=[m[0] for m in HOOK_MUTANTS])
def test_each_guard_rule_is_caught_by_its_scenario(tmp_path, mid, what, edits, scenario):
    """The scenario holds with the real hooks (the safe outcome) and fails with the rule disabled: the mutant is
    killed. A scenario that passed both ways would be a check that cannot fail."""
    assert scenario(tmp_path / "real", write_hooks(tmp_path / "real-hooks")), f"{mid}: the real hooks fail it"
    mutant = write_hooks(tmp_path / "mutant-hooks", edits)
    assert not scenario(tmp_path / "mutant", mutant), f"{mid} ({what}) SURVIVED"


CV_MUTANTS = [
    ("C1", "a records verdict over any base", [
        ("        if len(parents) == 1 and parent_tree.get(parents[0]) in records.get(tree, ()):",
         "        if len(parents) == 1 and tree in records:")], "code"),
    ("C2", "a records verdict counted for a merge", [
        ("        if len(parents) == 1 and parent_tree.get(parents[0]) in records.get(tree, ()):",
         "        if tree in records:")], "merge"),
    ("C3", "a scoped line read as full", [
        ("        if not mark.startswith(\"tier=\"):", "        if True:")], "code"),
]


@pytest.mark.parametrize("mid,what,edits,victim", CV_MUTANTS, ids=[m[0] for m in CV_MUTANTS])
def test_each_check_verdicts_rule_is_caught(tmp_path, mid, what, edits, victim):
    text = (SCRIPTS / "check_verdicts.py").read_text(encoding="utf-8")
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    script = tmp_path / "check_verdicts_mutant.py"
    script.write_text(text, encoding="utf-8")
    r = make_repo(tmp_path / "m")
    names, tiers = check_verdicts_scenario(r, script)
    assert tiers[names[victim]] != "none", f"{mid} ({what}) SURVIVED"

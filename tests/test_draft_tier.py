"""Q-285 (E-374 (5)): the draft tier of the pre-commit hook -- a commit that touches only draft declarations and their
declared tests runs `scripts/draft_tier.py`'s selection, not the whole fast tier, and its verdict never stands for a
commit that touches anything else.

The decision lives in the installed hook (`scripts/pre-commit`, THE DRAFT TIER), as the records tier's does. The hook
tests here run the real hooks (`scripts/pre-commit`, `commit-msg`, `post-commit`) on a throwaway repository whose checks
are stubs: the stub "lock" logs which run it was given -- the preflight, the full fast tier, the records tier or the
draft tier (`scripts/draft_tier.py`) -- and exits with a chosen code. Never the real suite, never the machine's lock.

What they hold:

- **draft-only diffs are classed draft**: a staged draft alone, a draft with its declared test, two drafts with theirs,
  an added draft; the verdict is marked `tier=draft base=<HEAD's tree>`, the staged paths are passed to the selection,
  and neither the preflight nor the full tier runs;
- **every refusal path is full** (each with its planted control): any other path beside a draft (code, a pinned
  declaration, a README, the ties file itself, a test in a subfolder, a draft in a subfolder, a conftest, the selection
  script), a test that is not declared for a staged draft (declared for another, or for none), a test alone, a draft
  with no declared test, a deletion, a rename, a mode change, a merge (MERGE_HEAD), a base tree without a verdict, a
  work tree that is not the commit's index (unstaged, untracked), a tree without `scripts/draft_tier.py`, a HEAD without
  the ties file, a ties line only in the work tree;
- **the draft run is checked like the full one**: a failure refuses, a file written during the run refuses;
- **a draft verdict covers only its own commit**: commit-msg, post-commit and scripts/check_verdicts.py read it exactly
  as a records verdict, and the merge gate sends a range holding one to the fast tier;
- **mutants**: each rule, disabled in a copy of the hooks or of check_verdicts.py, is caught by its scenario.

The selection itself (`scripts/draft_tier.py`) and the declared ties are held by `tests/test_draft_ties.py`, which the
draft tier runs among its guards (these hook tests need not: a draft-tier commit changes no hook).
"""
from __future__ import annotations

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
sys.path.insert(0, str(SCRIPTS))

needs_sh = pytest.mark.skipif(GIT_SH is None, reason="git's own sh (git var GIT_SHELL_PATH) not found")

STUB_LOCK = r'''"""A stand-in for scripts/fasttier_lock.py: no lock, no pytest. Logs which run it was given and exits.

kind: `pf` (the preflight), `rec` (the records tier), `draft` (the draft tier: scripts/draft_tier.py), `full`.
STUB_RC_<KIND> sets the exit code; STUB_WRITE_<KIND> names a file it writes in the tree mid-run (untracked)."""
import os, sys
args = sys.argv[1:]
if any("hook_preflight.py" in a for a in args):
    kind = "pf"
elif any(a.endswith("draft_tier.py") for a in args):
    kind = "draft"
elif any(a.startswith("records and") for a in args):
    kind = "rec"
else:
    kind = "full"
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as f:
    f.write(kind + "\t" + " ".join(args) + "\n")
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

A, B, C = "prereg/DRAFT_F-1_a.md", "prereg/DRAFT_F-2_b.md", "prereg/DRAFT_F-3_c.md"
TA, TB, TO = "tests/test_a_draft.py", "tests/test_b_draft.py", "tests/test_other.py"
TIES = "tests/draft_ties.txt"
SUB_DRAFT = "prereg/DRAFT_F-1_a/inner.md"

#: the throwaway repository's tracked files (no records file among them: this module reads none)
FILES = {
    A: "# draft a\n", B: "# draft b\n", C: "# draft c, no declared test\n", "prereg/F-1_x.md": "# pinned\n",
    TA: "def test_a():\n    pass\n", TB: "def test_b():\n    pass\n", TO: "def test_o():\n    pass\n",
    "tests/conftest.py": "\n",
    TIES: (f"# ties\n{A}\t{TA}\n{B}\t{TB}\n"
           f"{SUB_DRAFT}\t{TA}\n"),            # a line naming a subfolder path: the hook's path rule must refuse it
    "code.py": "X = 1\n", "extended/m.py": "X = 1\n", "README.md": "# readme\n", ".gitignore": "ignored/\n",
}
STUB_SCRIPTS = ("vendor_stage2.py", "check_price_levels.py", "hook_preflight.py", "fasttier_xdist.py", "draft_tier.py")


def git(cwd: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run([GIT, *args], cwd=cwd, capture_output=True, text=True, timeout=LIMIT, env=env or clean_env())
    if check and p.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {p.stdout}{p.stderr}")
    return p


def rev(r: Path, what: str = "HEAD") -> str:
    return git(r, "rev-parse", what).stdout.strip()


def common(r: Path) -> Path:
    return Path(git(r, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())


def gitdir(r: Path) -> Path:
    return Path(git(r, "rev-parse", "--absolute-git-dir").stdout.strip())


def log_text(r: Path) -> str:
    p = common(r) / "fasttier-verdicts.log"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def add_line(r: Path, tree: str, mark: str) -> None:
    with (common(r) / "fasttier-verdicts.log").open("a", encoding="utf-8") as f:
        f.write(f"{tree}\t2026-12-08T00:00:00Z\t{r}\t{mark}\n")


def record_full(r: Path, what: str = "HEAD") -> None:
    add_line(r, rev(r, what + "^{tree}"), "9 passed in 0.01s")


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


def make_repo(tmp: Path, hooks: Path | None = None, verified: bool = True, selection_script: bool = True,
              ties: bool = True) -> Path:
    r = tmp / "repo"
    (r / "scripts").mkdir(parents=True)
    git(tmp, "init", "-q", "-b", "main", str(r))
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false"), ("commit.gpgsign", "false"),
                 ("core.filemode", "false")):
        git(r, "config", k, v)
    for name in STUB_SCRIPTS:
        if name == "draft_tier.py" and not selection_script:
            continue
        (r / "scripts" / name).write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (r / "scripts" / "fasttier_lock.py").write_text(STUB_LOCK, encoding="utf-8")
    for rel, text in FILES.items():
        if rel == TIES and not ties:
            continue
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
        install_hook(hk / name, src=src / name)
    return r


@pytest.fixture()
def repo(tmp_path) -> Path:
    return make_repo(tmp_path)


def env(tmp: Path, **kw) -> dict:
    return clean_env(STUB_LOG=tmp / "stub.log", GIT_PUSH_ON_COMMIT="0", **kw)


def stub_lines(tmp: Path) -> list[tuple[str, str]]:
    p = tmp / "stub.log"
    if not p.exists():
        return []
    return [tuple(ln.split("\t", 1)) for ln in p.read_text(encoding="utf-8").splitlines()]


def runs(tmp: Path) -> list[str]:
    return [k for k, _ in stub_lines(tmp)]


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


def assert_draft(r: Path, tmp: Path, p: subprocess.CompletedProcess, base: str, staged: list[str]) -> None:
    assert p.returncode == 0, p.stdout + p.stderr
    assert runs(tmp) == ["draft"], (runs(tmp), p.stderr)
    args = stub_lines(tmp)[0][1].split()
    assert args[args.index("--run"):][:3] == ["--run", "-m", "not"], args          # the fast tier's selection
    assert sorted(a for a in args if a.startswith(("prereg/", "tests/"))) == sorted(staged), args
    line = verdict_line(r)
    assert line[3].startswith(f"tier=draft base={base} "), line
    assert "NO VERDICT" not in p.stderr
    assert "the tier: draft" in p.stderr


def assert_full(r: Path, tmp: Path, p: subprocess.CompletedProcess, why: str = "") -> None:
    assert p.returncode == 0, p.stdout + p.stderr
    assert runs(tmp) == ["pf", "full"], (runs(tmp), p.stderr)
    assert not verdict_line(r)[3].startswith("tier="), "a full run wrote a marked verdict"
    if why:
        assert why in p.stderr, p.stderr


# ------------------------------------------------------------------------------------------------ draft-only

@needs_sh
@pytest.mark.parametrize("staged", [[A], [A, TA], [B, TB], [A, B, TA, TB], [A, B, TB]],
                         ids=["draft", "draft+test", "other-draft+test", "two+two", "two+one"])
def test_a_draft_only_diff_runs_only_the_draft_tier(repo, tmp_path, staged):
    base = rev(repo, "HEAD^{tree}")
    for rel in staged:
        edit(repo, rel)
    assert_draft(repo, tmp_path, commit(repo, tmp_path, *staged), base, staged)


@needs_sh
def test_an_added_draft_with_a_declared_line_at_head_is_draft(tmp_path):
    r = make_repo(tmp_path)
    edit(r, TIES, f"prereg/DRAFT_F-9_new.md\t{TO}\n")                   # the tie first, in a full-tier commit
    git(r, "add", TIES)
    git(r, "commit", "-q", "--no-verify", "-m", "the tie")
    record_full(r)
    base = rev(r, "HEAD^{tree}")
    edit(r, "prereg/DRAFT_F-9_new.md")
    edit(r, TO)
    assert_draft(r, tmp_path, commit(r, tmp_path, "prereg/DRAFT_F-9_new.md", TO), base,
                 ["prereg/DRAFT_F-9_new.md", TO])


@needs_sh
def test_a_draft_commit_over_a_draft_commit_is_draft_too(repo, tmp_path):
    edit(repo, A)
    assert p_ok(commit(repo, tmp_path, A))
    (tmp_path / "stub.log").unlink()
    base = rev(repo, "HEAD^{tree}")                                       # its tree has only the draft verdict
    edit(repo, A, "a second edit\n")
    assert_draft(repo, tmp_path, commit(repo, tmp_path, A), base, [A])


def p_ok(p: subprocess.CompletedProcess) -> bool:
    assert p.returncode == 0, p.stdout + p.stderr
    return True


# ------------------------------------------------------------------------------------------------ refusals: full

OTHERS = ["code.py", "extended/m.py", "prereg/F-1_x.md", "README.md", TIES, "tests/sub/test_x.py", "tests/conftest.py",
          "scripts/draft_tier.py", "prereg/F-2_new.md", "prereg/draft_lower.md"]


@needs_sh
@pytest.mark.parametrize("rel", OTHERS)
def test_any_other_path_beside_a_draft_runs_the_full_tier(repo, tmp_path, rel):
    edit(repo, A)
    edit(repo, rel)
    assert_full(repo, tmp_path, commit(repo, tmp_path, A, rel), "not the draft tier")


@needs_sh
def test_a_draft_in_a_subfolder_is_not_a_draft_even_when_a_tie_names_it(repo, tmp_path):
    edit(repo, SUB_DRAFT)
    assert_full(repo, tmp_path, commit(repo, tmp_path, SUB_DRAFT),
                f"{SUB_DRAFT} is neither a prereg/DRAFT_<name>.md declaration nor a tests/test_<name>.py file")


@needs_sh
@pytest.mark.parametrize("staged,why", [
    ([A, TB], f"{TB} is not a declared test of a staged draft"),          # declared, but for a draft not staged
    ([A, TO], f"{TO} is not a declared test of a staged draft"),          # declared for none
    ([TA], f"{TA} is not a declared test of a staged draft"),             # a test alone
    ([C], f"{C} has no declared test"),                                    # a draft with no declared test
    ([A, C, TA], f"{C} has no declared test"),
], ids=["test-of-another", "test-of-none", "test-alone", "untied-draft", "untied-beside-tied"])
def test_a_test_or_draft_that_is_not_tied_runs_the_full_tier(repo, tmp_path, staged, why):
    for rel in staged:
        edit(repo, rel)
    assert_full(repo, tmp_path, commit(repo, tmp_path, *staged), why)


@needs_sh
def test_a_deletion_of_a_draft_runs_the_full_tier(repo, tmp_path):
    git(repo, "rm", "-q", B)
    edit(repo, A)
    git(repo, "add", A)
    assert_full(repo, tmp_path, commit(repo, tmp_path), "status D")


@needs_sh
def test_a_rename_of_a_draft_runs_the_full_tier(repo, tmp_path):
    git(repo, "mv", A, "prereg/F-1_a.md")                                  # the pin's rename
    assert_full(repo, tmp_path, commit(repo, tmp_path))


@needs_sh
def test_a_mode_change_of_a_draft_runs_the_full_tier(repo, tmp_path):
    git(repo, "update-index", "--chmod=+x", A)
    assert_full(repo, tmp_path, commit(repo, tmp_path), "mode 100644 -> 100755")


@needs_sh
def test_a_merge_runs_the_full_tier_even_when_only_a_draft_is_staged(repo, tmp_path):
    git(repo, "checkout", "-q", "-b", "side")
    edit(repo, B, "on side\n")
    git(repo, "add", B)
    git(repo, "commit", "-q", "--no-verify", "-m", "side draft")
    git(repo, "checkout", "-q", "main")
    edit(repo, A, "on main\n")
    git(repo, "add", A)
    git(repo, "commit", "-q", "--no-verify", "-m", "main draft")
    record_full(repo)
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "side", env=env(tmp_path))
    assert (gitdir(repo) / "MERGE_HEAD").exists()
    p = git(repo, "commit", "-q", "-m", "the merge", env=env(tmp_path), check=False)
    assert_full(repo, tmp_path, p)


@needs_sh
def test_a_base_without_a_verdict_runs_the_full_tier(tmp_path):
    r = make_repo(tmp_path, verified=False)
    edit(r, A)
    assert_full(r, tmp_path, commit(r, tmp_path, A), "has no verdict")


@needs_sh
@pytest.mark.parametrize("dirt", ["unstaged code", "untracked code", "untracked draft", "unstaged ties line"])
def test_a_work_tree_that_is_not_the_commits_index_runs_the_full_tier(repo, tmp_path, dirt):
    edit(repo, A)
    git(repo, "add", A)
    {"unstaged code": lambda: edit(repo, "code.py"),
     "untracked code": lambda: edit(repo, "extended/new.py"),
     "untracked draft": lambda: edit(repo, "prereg/DRAFT_F-8_loose.md"),
     "unstaged ties line": lambda: edit(repo, TIES, f"{C}\t{TO}\n")}[dirt]()
    assert_full(repo, tmp_path, commit(repo, tmp_path))


@needs_sh
def test_a_tree_without_the_selection_script_runs_the_full_tier(tmp_path):
    r = make_repo(tmp_path, selection_script=False)
    edit(r, A)
    assert_full(r, tmp_path, commit(r, tmp_path, A), "no scripts/draft_tier.py")


@needs_sh
def test_a_head_without_the_ties_file_runs_the_full_tier(tmp_path):
    r = make_repo(tmp_path, ties=False)
    edit(r, A)
    assert_full(r, tmp_path, commit(r, tmp_path, A), f"HEAD holds no {TIES}")


@needs_sh
def test_a_ties_line_staged_with_its_draft_does_not_count(repo, tmp_path):
    """The tie must be in HEAD, put there by a full-tier commit: staged beside its draft, the ties file is itself a
    path the draft tier refuses."""
    edit(repo, TIES, f"{C}\t{TO}\n")
    edit(repo, C)
    assert_full(repo, tmp_path, commit(repo, tmp_path, TIES, C), f"{TIES} is neither")


@needs_sh
def test_an_empty_commit_runs_the_full_tier(repo, tmp_path):
    assert_full(repo, tmp_path, git(repo, "commit", "-q", "--allow-empty", "-m", "e", env=env(tmp_path), check=False))


# ------------------------------------------------------------------------------------------------ the draft run

@needs_sh
@pytest.mark.parametrize("rc", [1, 4, 5])
def test_a_failing_draft_tier_refuses_and_records_nothing(repo, tmp_path, rc):
    before = rev(repo)
    edit(repo, A)
    p = commit(repo, tmp_path, A, STUB_RC_DRAFT=rc)
    assert p.returncode != 0 and rev(repo) == before
    assert runs(tmp_path) == ["draft"] and "draft tier FAILED" in p.stderr
    assert "tier=draft" not in log_text(repo)


@needs_sh
@pytest.mark.parametrize("written", ["prereg/DRAFT_F-9_late.md", "extended/late.py"])
def test_a_file_written_during_the_draft_tier_refuses(repo, tmp_path, written):
    before = rev(repo)
    edit(repo, A)
    p = commit(repo, tmp_path, A, STUB_WRITE_DRAFT=str(repo / written))
    assert p.returncode != 0 and rev(repo) == before, p.stdout + p.stderr
    assert "work tree changed while the draft tier ran" in p.stderr
    assert "tier=draft" not in log_text(repo)


# ------------------------------------------------------------------------------------------------ the readers

def _commit_msg(r: Path) -> subprocess.CompletedProcess:
    msg = r.parent / "msg.txt"
    msg.write_text("m\n", encoding="utf-8")
    return subprocess.run([GIT_SH, str(common(r) / "hooks" / "commit-msg"), str(msg)], cwd=r, capture_output=True,
                          text=True, timeout=LIMIT, env=clean_env())


def _pending_with_line(r: Path, mark: str) -> str:
    edit(r, A)
    git(r, "add", A)
    tree = git(r, "write-tree").stdout.strip()
    (gitdir(r) / "fasttier-pending").write_text(tree + "\n", encoding="utf-8")
    add_line(r, tree, mark)
    return tree


@needs_sh
def test_commit_msg_accepts_a_draft_verdict_over_head(repo):
    _pending_with_line(repo, f"tier=draft base={rev(repo, 'HEAD^{tree}')} 1 passed")
    assert _commit_msg(repo).returncode == 0


@needs_sh
@pytest.mark.parametrize("mark", ["tier=draft base=" + "0" * 40 + " 1 passed", "tier=draft 1 passed",
                                  "tier=drafts base=X 1 passed"])
def test_commit_msg_refuses_a_draft_verdict_not_over_head(repo, mark):
    _pending_with_line(repo, mark)
    p = _commit_msg(repo)
    assert p.returncode == 1 and "REFUSED" in p.stderr


@needs_sh
def test_commit_msg_refuses_a_draft_verdict_for_a_merge(repo):
    _pending_with_line(repo, f"tier=draft base={rev(repo, 'HEAD^{tree}')} 1 passed")
    (gitdir(repo) / "MERGE_HEAD").write_text(rev(repo) + "\n", encoding="utf-8")
    p = _commit_msg(repo)
    assert p.returncode == 1 and "REFUSED" in p.stderr


@needs_sh
def test_post_commit_counts_a_draft_verdict_only_over_its_own_parent(repo, tmp_path):
    edit(repo, A)
    p = commit(repo, tmp_path, A)
    assert p.returncode == 0 and "NO VERDICT" not in p.stderr
    tree = rev(repo, "HEAD^{tree}")
    edit(repo, "code.py")
    git(repo, "add", "code.py")
    git(repo, "commit", "-q", "--no-verify", "-m", "code, unverified", env=env(tmp_path))
    git(repo, "read-tree", tree)                     # the draft commit's tree again, over a code commit
    git(repo, "checkout-index", "-a", "-f")
    p = git(repo, "commit", "-q", "--no-verify", "-m", "the draft tree again", env=env(tmp_path), check=False)
    assert p.returncode == 0 and rev(repo, "HEAD^{tree}") == tree
    assert "NO VERDICT" in p.stderr


def _plain_commit(r: Path, rel: str, msg: str) -> str:
    edit(r, rel, msg + "\n")
    git(r, "add", rel)
    git(r, "commit", "-q", "--no-verify", "-m", msg)
    return rev(r)


def _check(r: Path, *args: str, script: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script or SCRIPTS / "check_verdicts.py"), *args], cwd=r,
                          capture_output=True, text=True, timeout=LIMIT, env=clean_env())


def _tiers(out: str) -> dict[str, str]:
    return {ln.split()[1]: ln.split()[0] for ln in out.splitlines()
            if ln.split() and ln.split()[0] in ("full", "records", "draft", "merge", "none")}


def check_scenario(r: Path, script: Path | None = None) -> tuple[dict[str, str], dict[str, str], str]:
    """A range holding: a draft commit over its parent (draft), a code commit whose tree has only a draft line over
    another base (none), a full tip. Returns (names -> sha, sha -> tier, the range)."""
    base = rev(r)
    c_drf = _plain_commit(r, A, "draft")
    add_line(r, rev(r, "HEAD^{tree}"), f"tier=draft base={rev(r, 'HEAD~1^{tree}')} 1 passed")
    c_code = _plain_commit(r, "code.py", "code")
    add_line(r, rev(r, "HEAD^{tree}"), f"tier=draft base={rev(r, base + '^{tree}')} 1 passed")    # not its parent
    c_full = _plain_commit(r, "extended/m.py", "full")
    record_full(r)
    rng = f"{base}..{c_full}"
    return {"draft": c_drf, "code": c_code, "full": c_full}, _tiers(_check(r, "--tiers", rng, script=script).stdout), rng


@needs_sh
def test_check_verdicts_reads_a_draft_verdict_as_a_records_one(repo):
    names, tiers, rng = check_scenario(repo)
    assert tiers[names["draft"]] == "draft"
    assert tiers[names["code"]] == "none"
    assert tiers[names["full"]] == "full"
    import check_verdicts as CV
    full, scoped = CV.read_scoped(common(repo) / "fasttier-verdicts.log")
    t = rev(repo, names["draft"] + "^{tree}")
    assert t not in full and t in scoped["draft"] and t not in scoped["records"]
    p = _check(repo, "--merge-gate", rng)
    assert p.returncode == 1 and "draft-tier" in p.stdout, p.stdout


def gate_scenario(r: Path) -> str:
    """A range of a draft commit over its parent under a full tip: the gate must send it to the fast tier."""
    base = rev(r)
    _plain_commit(r, A, "draft")
    add_line(r, rev(r, "HEAD^{tree}"), f"tier=draft base={rev(r, 'HEAD~1^{tree}')} 1 passed")
    _plain_commit(r, "code.py", "full tip")
    record_full(r)
    return f"{base}..{rev(r)}"


@needs_sh
def test_the_merge_gate_sends_a_range_holding_a_draft_commit_to_the_fast_tier(repo):
    p = _check(repo, "--merge-gate", gate_scenario(repo))
    assert p.returncode == 1 and "draft-tier" in p.stdout, p.stdout


# ------------------------------------------------------------------------------------------------ mutants

def _scenario_staged(staged: list[str], want: str, **kw):
    """A commit of `staged` (each edited) must run `want` (`full`: the preflight and the full tier)."""
    def run(tmp: Path, hooks: Path) -> bool:
        r = make_repo(tmp, hooks, **kw)
        for rel in staged:
            edit(r, rel)
        commit(r, tmp, *staged)
        return runs(tmp) == (["pf", "full"] if want == "full" else [want])
    return run


def _scenario_merge(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "checkout", "-q", "-b", "side")
    _plain_commit(r, "code.py", "side code")
    git(r, "checkout", "-q", "main")
    git(r, "merge", "-q", "--no-ff", "--no-commit", "side", env=env(tmp))
    git(r, "reset", "-q", "--", "code.py")             # the merge's code change left out: only a draft staged
    git(r, "checkout", "--", "code.py")
    edit(r, A)
    git(r, "add", A)
    git(r, "commit", "-q", "-m", "merge", env=env(tmp), check=False)
    return runs(tmp)[-1:] == ["full"]


def _scenario_delete(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "rm", "-q", A)
    commit(r, tmp)
    return runs(tmp) == ["pf", "full"]


def _scenario_mode(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    git(r, "update-index", "--chmod=+x", A)
    commit(r, tmp)
    return runs(tmp) == ["pf", "full"]


def _scenario_untracked(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    edit(r, A)
    git(r, "add", A)
    edit(r, "extended/new.py")
    commit(r, tmp)
    return runs(tmp) == ["pf", "full"]


def _scenario_written(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    before = rev(r)
    edit(r, A)
    commit(r, tmp, A, STUB_WRITE_DRAFT=str(r / "extended" / "late.py"))
    return rev(r) == before


def _scenario_failing(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    before = rev(r)
    edit(r, A)
    commit(r, tmp, A, STUB_RC_DRAFT=1)
    return rev(r) == before


def _scenario_marked(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    edit(r, A)
    commit(r, tmp, A)
    return verdict_line(r)[3].startswith("tier=draft base=")


def _scenario_cm_base(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    _pending_with_line(r, "tier=draft base=" + "0" * 40 + " 1 passed")
    return _commit_msg(r).returncode == 1


def _scenario_pc_base(tmp: Path, hooks: Path) -> bool:
    r = make_repo(tmp, hooks)
    edit(r, "code.py")
    git(r, "add", "code.py")
    add_line(r, git(r, "write-tree").stdout.strip(), "tier=draft base=" + "0" * 40 + " 1 passed")
    p = git(r, "commit", "-q", "--no-verify", "-m", "code", env=env(tmp), check=False)
    return "NO VERDICT" in p.stderr


def _function_line(name: str, has: str) -> str:
    """The one line of the hook's function `name` holding `has` (read from the hook, not typed here: a typed copy of
    the draft path pattern would make this module look like a reader of drafts to `scripts/draft_tier.py`)."""
    lines = (SCRIPTS / "pre-commit").read_text(encoding="utf-8").splitlines()
    start = lines.index(f"{name}() {{")
    body = lines[start:lines.index("}", start)]
    found = [ln for ln in body if has in ln]
    assert len(found) == 1, found
    return found[0]


#: the refusal line of the hook's is_draft_path (its subfolder exclusion among them)
_IS_DRAFT_REFUSE = _function_line("is_draft_path", "return 1 ;;")

#: (id, what is disabled, {hook: [(old, new)]}, the scenario that must catch it). Each `old` is found exactly once.
HOOK_MUTANTS = [
    ("D1", "the merge/sequencer check", {"pre-commit": [
        ("    for _st in $SEQUENCER_STATES; do", "    for _st in NOTHING_AT_ALL; do")]}, _scenario_merge),
    ("D2", "the path rule (any path a draft-tier path)", {"pre-commit": [
        ('            DRAFT_WHY="$_path is neither a prereg/DRAFT_<name>.md declaration nor a tests/test_<name>.py file"\n'
         "            return 1",
         '            DRAFT_WHY="$_path is neither a prereg/DRAFT_<name>.md declaration nor a tests/test_<name>.py file"')]},
     _scenario_staged([A, "code.py"], "full")),
    ("D3", "the draft's subfolder exclusion", {"pre-commit": [
        (_IS_DRAFT_REFUSE, r'        \"* | *[!A-Za-z0-9._/-]*) return 1 ;;')]}, _scenario_staged([SUB_DRAFT], "full")),
    ("D4", "a staged draft's declared test", {"pre-commit": [
        ('        if ! is_tied "$_ties" "$_d" ""; then', "        if false; then")]}, _scenario_staged([C], "full")),
    ("D5", "a staged test's tie to a staged draft", {"pre-commit": [
        ('        if [ "$_ok" -ne 1 ]; then', "        if false; then")]}, _scenario_staged([A, TO], "full")),
    ("D6", "the tie's test match (any test of the draft)", {"pre-commit": [
        ('(t == "" || $2 == t)', "(1)")]}, _scenario_staged([A, TB], "full")),
    ("D7", "the status and mode rule (a deletion a draft-tier path)", {"pre-commit": [
        ('        if [ "$_nm" != 100644 ] || [ "$_om" != "$_want_old" ]; then', "        if false; then"),
        ('            *)\n                DRAFT_WHY="status $_status', '            X)\n                DRAFT_WHY="status $_status')]},
     _scenario_delete),
    ("D8", "the mode rule", {"pre-commit": [
        ('        if [ "$_nm" != 100644 ] || [ "$_om" != "$_want_old" ]; then', "        if false; then")]}, _scenario_mode),
    ("D9", "the base tree's verdict", {"pre-commit": [
        ('    if ! base_verified "$HEAD_TREE"; then', "    if false; then")]},
     _scenario_staged([A], "full", verified=False)),
    ("D10", "the work tree before the run", {"pre-commit": [
        ("    if ! worktree_is_index; then\n        DRAFT_WHY=$WT_WHY", "    if false; then\n        DRAFT_WHY=$WT_WHY")]},
     _scenario_untracked),
    ("D11", "the work tree after the run", {"pre-commit": [
        ('    worktree_is_index ||\n        refuse "REFUSED -- the work tree changed while the draft tier ran',
         '    true ||\n        refuse "REFUSED -- the work tree changed while the draft tier ran')]}, _scenario_written),
    ("D12", "the draft tier's exit code", {"pre-commit": [
        ('    if [ "$DT_RC" -ne 0 ]; then', "    if false; then")]}, _scenario_failing),
    ("D13", "the draft verdict's mark", {"pre-commit": [
        ("tier=draft base=%s %s\\n' \"$TREE\" \"$NOW\" \"$REPO_ROOT\" \"$HEAD_TREE\" \"$DSUMMARY\"",
         "%s%s\\n' \"$TREE\" \"$NOW\" \"$REPO_ROOT\" \"\" \"$DSUMMARY\"")]}, _scenario_marked),
    ("D14", "the selection script's presence", {"pre-commit": [
        ("    if [ ! -f scripts/draft_tier.py ]; then", "    if false; then")]},
     _scenario_staged([A], "full", selection_script=False)),
    ("D15", "the ties file at HEAD", {"pre-commit": [
        ('    _tb=$(index_git cat-file blob "HEAD:$DRAFT_TIES" 2>/dev/null) || return 1',
         "    _tb=$(printf '%s\\t%s\\n' prereg/DRAFT_F-1_a.md tests/test_a_draft.py)")]},
     _scenario_staged([A], "full", ties=False)),
    ("D16", "commit-msg's draft base binding", {"commit-msg": [
        ('        else if (seq == 0 && b != "" && index($4, "tier=draft base=" b " ") == 1) ok = 1',
         "        else if (seq == 0) ok = 1")]}, _scenario_cm_base),
    ("D17", "post-commit's draft base binding", {"post-commit": [
        ("'$1 == t && NF >= 4 && index($4, \"tier=draft base=\" b \" \") == 1 { ok = 1 } END { exit ok ? 0 : 1 }'",
         "'$1 == t { ok = 1 } END { exit ok ? 0 : 1 }'")]}, _scenario_pc_base),
]


@needs_sh
@pytest.mark.parametrize("mid,what,edits,scenario", HOOK_MUTANTS, ids=[m[0] for m in HOOK_MUTANTS])
def test_each_draft_rule_is_caught_by_its_scenario(tmp_path, mid, what, edits, scenario):
    """The scenario holds with the real hooks and fails with the rule disabled: the mutant is killed."""
    assert scenario(tmp_path / "real", write_hooks(tmp_path / "real-hooks")), f"{mid}: the real hooks fail it"
    mutant = write_hooks(tmp_path / "mutant-hooks", edits)
    assert not scenario(tmp_path / "mutant", mutant), f"{mid} ({what}) SURVIVED"


CV_MUTANTS = [
    ("CD1", "a draft verdict over any base", (
        "        if len(parents) == 1 and parent_tree.get(parents[0]) in drafts.get(tree, ()):",
        "        if len(parents) == 1 and tree in drafts:"), "tiers"),
    ("CD2", "the merge gate's draft rule", ("    if drf:", "    if False:"), "gate"),
]


@needs_sh
@pytest.mark.parametrize("mid,what,edit_,kind", CV_MUTANTS, ids=[m[0] for m in CV_MUTANTS])
def test_each_check_verdicts_draft_rule_is_caught(tmp_path, mid, what, edit_, kind):
    text = (SCRIPTS / "check_verdicts.py").read_text(encoding="utf-8")
    assert text.count(edit_[0]) == 1, edit_[0]
    script = tmp_path / "check_verdicts_mutant.py"
    script.write_text(text.replace(edit_[0], edit_[1]), encoding="utf-8")
    r = make_repo(tmp_path / "m")
    if kind == "tiers":
        names, tiers, _ = check_scenario(r, script)
        assert tiers[names["code"]] != "none", f"{mid} ({what}) SURVIVED"
    else:
        assert _check(r, "--merge-gate", gate_scenario(r), script=script).returncode == 0, f"{mid} ({what}) SURVIVED"

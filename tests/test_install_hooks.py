"""`scripts/install_hooks.py` installs each git hook atomically (Q-161 follow-up).

A running sh reads its script as it goes: `shutil.copyfile` over a hook that some commit's sh is executing rewrites the
file under it, and the shell can execute a mix of the old and new text. Each hook is therefore written to a temporary
file in the hooks directory and `os.replace`d over the target: a reader that opened the old file keeps reading the old
file, whole; a new reader sees the new file, whole. If the replace fails, the installer says so and the old hook stays.
"""
from __future__ import annotations

import os
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import install_hooks as I  # noqa: E402

LIMIT = 60
OLD = b"#!/bin/sh\n# the OLD hook\n" + b"echo old line\n" * 2000 + b"exit 0\n"
NEW = b"#!/bin/sh\n# the NEW hook\n" + b"echo new line\n" * 3000 + b"exit 1\n"


def _git_sh() -> str | None:
    try:
        out = subprocess.run(["git", "var", "GIT_SHELL_PATH"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    p = out.stdout.strip()
    return p if out.returncode == 0 and p and Path(p).exists() else None


GIT_SH = _git_sh()


@pytest.fixture()
def hooks(tmp_path) -> tuple[Path, Path, Path]:
    src_dir, hooks_dir = tmp_path / "scripts", tmp_path / "hooks"
    src_dir.mkdir()
    hooks_dir.mkdir()
    src, dst = src_dir / "pre-commit", hooks_dir / "pre-commit"
    src.write_bytes(NEW)
    dst.write_bytes(OLD)
    return src, dst, hooks_dir


def _wait(p: Path, limit: float = LIMIT) -> bool:
    t0 = time.monotonic()
    while time.monotonic() - t0 < limit:
        if p.exists():
            return True
        time.sleep(0.05)
    return p.exists()


@pytest.mark.skipif(GIT_SH is None, reason="git's own sh not found")
def test_a_hook_held_open_by_a_running_shell_keeps_its_old_content_and_the_new_file_is_whole(hooks, tmp_path):
    """A shell (git's own sh, as a hook runs) opens the old hook, the install replaces it, then the shell reads on:
    it reads the old text, all of it; the installed file is the new text, all of it, LF, executable."""
    src, dst, hooks_dir = hooks
    opened, go, out = tmp_path / "opened", tmp_path / "go", tmp_path / "read.txt"
    cat = str(Path(GIT_SH).parent / "cat").replace("\\", "/")
    reader = subprocess.Popen(
        [GIT_SH, "-c", 'exec 3<"$1"; : > "$2"; while [ ! -f "$3" ]; do sleep 0.1; done; "$5" <&3 > "$4"', "reader",
         str(dst).replace("\\", "/"), str(opened).replace("\\", "/"), str(go).replace("\\", "/"),
         str(out).replace("\\", "/"), cat])
    try:
        assert _wait(opened), "the reader never opened the hook"
        assert I.install_one(src, dst) is True
        go.write_text("go", encoding="utf-8")
        assert reader.wait(timeout=LIMIT) == 0
    finally:
        if reader.poll() is None:
            reader.kill()
    assert out.read_bytes() == OLD, "the running reader saw the new file (or a mix) under it"
    assert dst.read_bytes() == NEW, "the installed hook is not the new file, whole"
    assert b"\r\n" not in dst.read_bytes()
    assert os.name == "nt" or dst.stat().st_mode & stat.S_IXUSR          # Windows shows no exec bit
    assert sorted(p.name for p in hooks_dir.iterdir()) == ["pre-commit"], "a temporary file was left behind"


def test_a_python_reader_that_opened_the_old_hook_keeps_it(hooks):
    """The same with a reader holding a plain open handle (POSIX: the replace goes through; Windows: Python opens
    without delete-sharing, so the replace is refused -- the old hook stays whole and the installer says so)."""
    src, dst, hooks_dir = hooks
    with dst.open("rb") as f:
        head = f.read(10)
        ok = I.install_one(src, dst)
        rest = f.read()
    assert head + rest == OLD
    assert dst.read_bytes() == (NEW if ok else OLD)
    assert sorted(p.name for p in hooks_dir.iterdir()) == ["pre-commit"]


def test_a_failed_replace_says_so_and_leaves_the_old_hook(hooks, monkeypatch, capsys):
    src, dst, hooks_dir = hooks

    def refuse(a, b):
        raise PermissionError(13, "in use")

    monkeypatch.setattr(I, "_replace", refuse)
    assert I.install_one(src, dst) is False
    err = capsys.readouterr().err
    assert "NOT installed" in err and str(dst) in err and "in use" in err
    assert dst.read_bytes() == OLD
    assert sorted(p.name for p in hooks_dir.iterdir()) == ["pre-commit"], "the temporary file was left behind"


def test_a_new_hook_is_created_whole_and_executable(tmp_path):
    src = tmp_path / "commit-msg"
    src.write_bytes(NEW)
    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    dst = hooks_dir / "commit-msg"
    assert I.install_one(src, dst) is True
    assert dst.read_bytes() == NEW
    assert os.name == "nt" or dst.stat().st_mode & stat.S_IXUSR          # Windows shows no exec bit
    assert [p.name for p in hooks_dir.iterdir()] == ["commit-msg"]


def test_the_installer_no_longer_copies_in_place():
    text = (ROOT / "scripts" / "install_hooks.py").read_text(encoding="utf-8")
    assert "shutil.copyfile" not in text and "os.replace(" in text and "POSIX_SEMANTICS" in text


def test_main_stops_at_a_failed_replace_and_returns_nonzero(tmp_path, monkeypatch, capsys):
    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    for name in I.HOOKS:
        (hooks_dir / name).write_bytes(OLD)
    calls = []

    def flaky(a, b):
        calls.append(b)
        raise OSError(5, "denied")

    monkeypatch.setattr(I, "_replace", flaky)
    # Q-245: the sources are this tree's HEAD's blobs (a worker's tree may differ from master's). Q-240: fixed sources,
    # so the test does not depend on this tree's hooks being committed (a commit that edits a hook runs it uncommitted)
    monkeypatch.setattr(I, "hook_sources", lambda root, commit: ([(n, NEW) for n in I.HOOKS], None))
    assert I.install_all(hooks_dir, commit=I._git("rev-parse", "HEAD")) == 1
    assert len(calls) == 1, "the installer went on after a failed replace"
    assert all((hooks_dir / n).read_bytes() == OLD for n in I.HOOKS)
    assert "NOT installed" in capsys.readouterr().err


# ------------------------------------------------------------------------- Q-245: only master's HEAD, the lead's tree

def _g(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=120, env=env)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout.strip()


HOOK_TEXT = {name: f"#!/bin/sh\n# {name} at master's HEAD\nexit 0\n".encode() for name in I.HOOKS}


@pytest.fixture()
def lead(tmp_path, monkeypatch) -> Path:
    """A throwaway main tree on master holding the three hooks under scripts/, committed (its own hooks directory the
    install's destination; never this repository's)."""
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "localappdata"))
    r = tmp_path / "lead"
    r.mkdir()
    _g(r, "init", "-q", "-b", "master")
    for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("core.autocrlf", "false"),
                 ("commit.gpgsign", "false")):
        _g(r, "config", k, v)
    (r / "scripts").mkdir()
    for name, data in HOOK_TEXT.items():
        (r / "scripts" / name).write_bytes(data)
    _g(r, "add", "-A")
    _g(r, "commit", "-q", "--no-verify", "-m", "the hooks")
    return r


def _installed(r: Path) -> dict[str, bytes]:
    hooks = Path(_g(r, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "hooks"
    return {n: (hooks / n).read_bytes() for n in I.HOOKS if (hooks / n).is_file()}


def _commit(r: Path, text: str) -> str:
    (r / "note.txt").write_text(text, encoding="utf-8")
    _g(r, "add", "note.txt")
    _g(r, "commit", "-q", "--no-verify", "-m", text)
    return _g(r, "rev-parse", "HEAD")


def test_the_lead_tree_on_master_at_head_installs_masters_blobs(lead, capsys):
    """The positive control: the main worktree, HEAD the branch master at master's commit -- every hook installed,
    byte for byte the blob at that commit."""
    assert I.install_problem(lead) == (None, _g(lead, "rev-parse", "HEAD"))
    assert I.main(lead) == 0
    assert _installed(lead) == HOOK_TEXT
    assert "installed" in capsys.readouterr().out


@pytest.mark.parametrize("where", ["worktree_on_master_commit", "worktree_on_a_branch"])
def test_a_linked_worktree_is_refused(lead, tmp_path, where, capsys):
    wt = tmp_path / "localappdata" / "stage2-extended-wt" / "wt-hook"
    if where == "worktree_on_master_commit":
        _g(lead, "worktree", "add", "-q", "--detach", str(wt), "master")
    else:
        _g(lead, "worktree", "add", "-q", "-b", "wt/wt-hook", str(wt), "master")
    (wt / "scripts" / "pre-commit").write_bytes(b"#!/bin/sh\n# the blocked branch's hook\nexit 0\n")
    assert I.main(wt) == 1
    assert "not this repository's main worktree" in capsys.readouterr().err
    assert _installed(lead) == {}, "a worktree's hooks were installed"


def test_a_detached_head_is_refused(lead, capsys):
    _commit(lead, "ahead")
    _g(lead, "checkout", "-q", "--detach", "HEAD")
    why, _ = I.install_problem(lead)
    # the phrase, not the word: pytest names this test's tmp_path after it ("..._detached_head_...")
    assert why is not None and why.endswith("is detached; the hooks are installed only from the branch master"), why
    assert I.main(lead) == 1 and _installed(lead) == {}


def test_another_branch_ahead_of_master_is_refused(lead, capsys):
    _g(lead, "checkout", "-q", "-b", "wt/wt-hook")
    (lead / "scripts" / "pre-commit").write_bytes(b"#!/bin/sh\n# the blocked branch's hook\nexit 0\n")
    _g(lead, "commit", "-q", "--no-verify", "-am", "a branch's hook")
    why, _ = I.install_problem(lead)
    assert why is not None and "refs/heads/wt/wt-hook, not refs/heads/master" in why
    assert I.main(lead) == 1 and _installed(lead) == {}


@pytest.mark.parametrize("rel", ["behind", "ahead of"])
def test_master_behind_or_ahead_of_the_trees_head_is_refused(lead, monkeypatch, rel):
    """HEAD names master, yet master's commit is read apart from HEAD's (a move between the two reads): refused, by
    the relation the two commits have."""
    old = _g(lead, "rev-parse", "HEAD")
    new = _commit(lead, "newer")
    real = I._git

    def reads(*args, root=None):
        if args[:2] == ("rev-parse", "--verify") and args[2].startswith(I.MASTER):
            return old if rel == "behind" else new
        if args[:2] == ("rev-parse", "--verify") and args[2].startswith("HEAD"):
            return new if rel == "behind" else old
        return real(*args, root=root)

    monkeypatch.setattr(I, "_git", reads)
    why, sha = I.install_problem(lead)
    assert why is not None and f"is {rel} the tree's HEAD" in why and sha is None, why
    assert I.main(lead) == 1 and _installed(lead) == {}


def test_a_clone_under_the_runs_folder_is_refused(lead, tmp_path):
    clone = tmp_path / "localappdata" / "stage2-extended-runs" / "q236-measure"
    clone.parent.mkdir(parents=True)
    _g(tmp_path, "clone", "-q", str(lead), str(clone))
    assert (clone / ".git").is_dir() and _g(clone, "symbolic-ref", "HEAD") == "refs/heads/master"
    assert I.main(clone) == 1 and _installed(clone) == {}


def test_the_hooks_come_from_masters_blobs_never_the_work_tree(lead, capsys):
    """An uncommitted edit to a hook in the lead's tree refuses (nothing installed); `hook_sources` reads the blobs."""
    (lead / "scripts" / "commit-msg").write_bytes(b"#!/bin/sh\n# edited, not committed\nexit 0\n")
    assert I.main(lead) == 1
    assert "differs from master's HEAD" in capsys.readouterr().err and _installed(lead) == {}
    _g(lead, "checkout", "--", "scripts/commit-msg")
    srcs, why = I.hook_sources(lead, _g(lead, "rev-parse", "HEAD"))
    assert why is None and dict(srcs) == HOOK_TEXT
    src = (ROOT / "scripts" / "install_hooks.py").read_text(encoding="utf-8")
    body = src.split("def install_all", 1)[1].split("\ndef ", 1)[0]
    assert "hook_sources(root, commit)" in body and "read_bytes" not in body


def test_an_extra_hook_is_named_kept_and_fails_the_install_unless_kept_on_purpose(lead, capsys):
    """m-3 (the red team): a hook master does not hold (wt-hook's `reference-transaction`) runs on every commit; the
    installer names it, never removes it, and exits 1 -- after installing master's hooks -- unless `--keep-extra`."""
    hooks = Path(_g(lead, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "hooks"
    (hooks / "reference-transaction").write_bytes(b"#!/bin/sh\nexit 0\n")
    assert I.main(lead, []) == 1
    out, err = capsys.readouterr()
    assert "reference-transaction" in err and "--keep-extra" in err and (hooks / "reference-transaction").is_file()
    assert _installed(lead) == HOOK_TEXT, "master's hooks installed before the refusal"
    assert I.main(lead, ["--keep-extra"]) == 0
    assert "reference-transaction" in capsys.readouterr().out and (hooks / "reference-transaction").is_file()
    (hooks / "reference-transaction").unlink()
    assert I.main(lead, []) == 0                                            # nothing extra: 0

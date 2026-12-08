"""Q-229: off Windows the licensed stores are linked by symbolic links, which `.gitignore`'s directory-only patterns do
not hide; `worktrees._exclude_store_links` adds them to the repository's own `info/exclude`, once."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import worktrees as W  # noqa: E402


def _repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    r.mkdir()
    subprocess.run(["git", "init", "-q", str(r)], check=True)
    (r / ".gitignore").write_text("vendor/stage2/data/bars/\nvendor/stage2/data/atlas/\n", encoding="utf-8")
    return r


def _status(r: Path) -> list[str]:
    return W.changed(r)


def test_exclude_written_once(tmp_path):
    r = _repo(tmp_path)
    ex = r / ".git" / "info" / "exclude"
    ex.parent.mkdir(parents=True, exist_ok=True)
    ex.write_text("# pre-existing, no trailing newline", encoding="utf-8")
    W._exclude_store_links(r)
    W._exclude_store_links(r)
    lines = ex.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "# pre-existing, no trailing newline"
    for s in W.STORES:
        assert lines.count(f"/{s}") == 1


def test_symlinked_store_is_ignored(tmp_path):
    r = _repo(tmp_path)
    store = tmp_path / "store"
    store.mkdir()
    (r / "vendor" / "stage2" / "data").mkdir(parents=True)
    try:
        os.symlink(store, r / W.STORES[0], target_is_directory=True)
    except OSError:
        pytest.skip("symbolic links need a privilege on this machine")
    if (r / W.STORES[0]).is_symlink():
        before = _status(r)
        W._exclude_store_links(r)
        after = _status(r)
        assert not any(p.startswith("vendor/") for p in after), after
        # the directory-only pattern alone does not hide a symlink where git sees it as a file
        assert before == after or any(p.startswith("vendor/") for p in before)


# ------------------------------------------------------------------------------------------------ Q-266 (E-376 (3))
#
# The Mac's first parity run: every run_clean test refused "the checkout is not clean after linking the stores", the
# links read as untracked. `link` called `_exclude_store_links()` with its default, `ROOT` bound when worktrees.py was
# imported -- the real repository -- while the tests had re-pointed `W.ROOT` at a temporary one; the exclude went to
# the real repository and the temporary checkout stayed dirty. The PC links by junction (no exclude needed), so the
# POSIX branch is simulated here: `W.os` is a stand-in whose `name` is "posix" and whose `symlink` writes a plain file
# where the link would be -- what git sees of a symbolic link, an entry that is not a directory.


class _PosixOs:
    name = "posix"

    def __init__(self):
        self.made: list[Path] = []

    def symlink(self, src, dst, target_is_directory=False):
        Path(dst).write_text(f"-> {src}\n", encoding="utf-8")
        self.made.append(Path(dst))


def _main_and_checkout(tmp_path: Path) -> tuple[Path, Path]:
    """A repository (stores ignored only by the directory-only patterns, the stores present) and a linked worktree of
    it, made as run_clean makes its checkouts."""
    r = _repo(tmp_path)
    (r / "code.txt").write_text("v1\n", encoding="utf-8")
    for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                                 "-c", "core.hooksPath=", "commit", "-q", "-m", "first"]):
        subprocess.run(["git", *args], cwd=r, check=True, capture_output=True)
    for s in W.STORES:
        (r / s).mkdir(parents=True)
        (r / s / "x.parquet").write_text("store\n", encoding="utf-8")
    assert _status(r) == []
    wt = tmp_path / "runs" / "c1"
    subprocess.run(["git", "worktree", "add", "-q", "--detach", str(wt), "HEAD"], cwd=r, check=True,
                   capture_output=True)
    return r, wt


def test_a_posix_link_writes_the_exclude_into_the_checkouts_repository(tmp_path, monkeypatch):
    r, wt = _main_and_checkout(tmp_path)
    fake = _PosixOs()
    monkeypatch.setattr(W, "ROOT", r)
    monkeypatch.setattr(W, "os", fake)
    calls = []
    real = W._exclude_store_links
    monkeypatch.setattr(W, "_exclude_store_links", lambda root=None: (calls.append(root), real(root))[1])
    for s in W.STORES:
        W.link(wt, s)
    assert fake.made == [wt / s for s in W.STORES]
    assert calls == [wt, wt], calls                                     # the checkout, never a default
    assert _status(wt) == [], _status(wt)                               # the links do not read as untracked
    ex = (r / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines()
    assert all(ex.count(f"/{s}") == 1 for s in W.STORES), ex


def test_the_positive_control_an_exclude_in_another_repository_leaves_the_links_untracked(tmp_path, monkeypatch):
    """The defect's effect, planted safely: the exclude written into another (temporary) repository, as the bound
    default wrote it into the real one; the checkout's links then read as untracked, which run_clean refuses."""
    r, wt = _main_and_checkout(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    subprocess.run(["git", "init", "-q", str(other)], check=True)
    real = W._exclude_store_links
    monkeypatch.setattr(W, "ROOT", r)
    monkeypatch.setattr(W, "os", _PosixOs())
    monkeypatch.setattr(W, "_exclude_store_links", lambda root=None: real(other))
    for s in W.STORES:
        W.link(wt, s)
    assert sorted(_status(wt)) == sorted(W.STORES)
    assert "/" + W.STORES[0] in (other / ".git" / "info" / "exclude").read_text(encoding="utf-8")


def test_the_default_root_is_read_when_called(tmp_path, monkeypatch):
    r = _repo(tmp_path)
    monkeypatch.setattr(W, "ROOT", r)
    W._exclude_store_links()
    assert "/" + W.STORES[0] in (r / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines()

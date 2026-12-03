"""Install `scripts/pre-commit`, `scripts/commit-msg` and `scripts/post-commit` as the repository's git hooks.

    python scripts/install_hooks.py

The pre-commit hook checks the vendored snapshot (`scripts/vendor_stage2.py --verify`) and runs the suite's fast tier,
one at a time on the machine under the fast-tier lock (`scripts/fasttier_lock.py`, Q-155), and records a verdict keyed
by the commit's tree only after the fast tier itself returned 0; the commit-msg hook refuses a commit whose pre-commit
started for that tree and recorded no verdict (a hook killed outright, which git on Windows reads as a pass; Q-161); the
post-commit hook warns about a commit without a verdict (`NO VERDICT`, also `scripts/check_verdicts.py <range>`) and
pushes each commit to the private remote `origin` in the background (E-004).

**Where.** Into `<git rev-parse --git-common-dir>/hooks/` -- the main repository's `.git/hooks/` -- which every linked
worktree (`%LOCALAPPDATA%\\stage2-extended-wt\\<name>`) and detached clean-run checkout shares, so one install covers
them all. The installed hook runs the committing tree's own `scripts/` (the lock's wrapper included), so a tree that
has not merged the change it calls is refused with "merge master", never checked by less. If `core.hooksPath` is set,
git reads hooks from there instead, and this script says so rather than installing where git will not look.

**From where: only master's HEAD, in the lead's tree** (Q-245, E-339 (1)). On 2026-12-02 the hooks installed in
`.git/hooks` were found to be a blocked branch's (wt/wt-hook, Q-236's fix round), installed from a worktree. So the
installer refuses -- nothing installed, exit 1 -- unless `install_problem` finds nothing: the tree is the repository's
main worktree (`fasttier_lock.is_main_worktree`: its `.git` a directory and the common dir, outside the clean runs'
and the workers' folders -- never a linked worktree, a clone or a clean checkout); HEAD is the branch `master` (not
detached, not another branch); and `refs/heads/master` is HEAD's commit (neither behind nor ahead of it). The hooks'
bytes are then read from that commit's blobs (`git cat-file blob <master>:scripts/<name>`), never from the work tree,
and a work-tree copy that differs from its blob refuses too (commit it first): what is installed is exactly what master
holds. (The third condition reads the same ref twice once HEAD is `refs/heads/master`, so it guards only a move
between the two reads; the guard that matters is the blob against the work tree -- the red team's m-2, disclosed.)
A hook in the hooks directory that this script does not install (not in `HOOKS`, not a git `.sample`) is named and
never removed here; git runs it on every commit, so **the install exits 1** after installing master's hooks while one
remains, unless `--keep-extra` says it is kept on purpose (Q-245 m-3).

    python scripts/install_hooks.py --keep-extra     # an extra hook kept on purpose: named, exit 0

Copies rather than symlinks, because symlinks into `.git/hooks` are unreliable on Windows without developer mode.
**Atomically** (Q-161): a running sh reads its script as it goes, so a hook is never rewritten in place -- each is
written to a temporary file in the hooks directory and `os.replace`d over the target. A commit whose hook is running
keeps reading the old file, whole; the next one reads the new file, whole. If the replace fails (Windows can refuse it
while a reader holds the file without delete-sharing), the installer says so, leaves the old hook and stops.
"""
from __future__ import annotations

import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fasttier_lock import is_main_worktree  # noqa: E402  (Q-207, Q-239: the lead's tree, read from its own git)

#: The hooks installed, each copied from `scripts/<name>` at master's HEAD into the common git directory's `hooks/`.
HOOKS = ("pre-commit", "commit-msg", "post-commit")
#: the one branch hooks are installed from (Q-245)
MASTER = "refs/heads/master"


def _env() -> dict:
    """git's own location variables removed: the tree is judged by its path alone (as fasttier_lock judges it)."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}


def _run_git(root: Path, *args: str, text: bool = True):
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=text, timeout=60, env=_env())
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def _git(*args: str, root: Path | None = None) -> str | None:
    out = _run_git(ROOT if root is None else Path(root), *args)
    return out.strip() if out is not None else None


def common_dir(root: Path | None = None) -> Path | None:
    """The git directory every worktree of this repository shares (`--git-common-dir`), absolute."""
    r = ROOT if root is None else Path(root)
    raw = _git("rev-parse", "--path-format=absolute", "--git-common-dir", root=r) or \
        _git("rev-parse", "--git-common-dir", root=r)
    if not raw:
        return None
    p = Path(raw)
    return p if p.is_absolute() else (r / p).resolve()


def install_problem(root: Path | None = None) -> tuple[str | None, str | None]:
    """(why the hooks may not be installed from `root`, or None; master's commit when they may). The module
    docstring's three conditions, in order: the main worktree, HEAD on master, master at HEAD's commit."""
    r = ROOT if root is None else Path(root)
    if not is_main_worktree(r):
        return (f"{r} is not this repository's main worktree (the lead's tree on master): a linked worktree, a clone "
                "or a clean checkout never installs the hooks every tree shares", None)
    sym = _git("symbolic-ref", "-q", "HEAD", root=r)
    if not sym:
        return f"HEAD in {r} is detached; the hooks are installed only from the branch master", None
    if sym != MASTER:
        return f"HEAD in {r} is {sym}, not {MASTER}; the hooks are installed only from master", None
    head, master = _git("rev-parse", "--verify", "HEAD^{commit}", root=r), \
        _git("rev-parse", "--verify", MASTER + "^{commit}", root=r)
    if not head or not master:
        return f"git cannot read HEAD or {MASTER} in {r}", None
    if head != master:
        if _run_git(r, "merge-base", "--is-ancestor", master, head) is not None:
            rel = "behind"
        elif _run_git(r, "merge-base", "--is-ancestor", head, master) is not None:
            rel = "ahead of"
        else:
            rel = "diverged from"
        return f"{MASTER} ({master[:12]}) is {rel} the tree's HEAD ({head[:12]}); nothing is installed", None
    return None, master


def hook_sources(root: Path, commit: str) -> tuple[list[tuple[str, bytes]] | None, str | None]:
    """Each hook's bytes from `commit`'s blob `scripts/<name>` (never the work tree), or (None, why): a hook missing
    at the commit, CRLF in its blob, or a work-tree copy that differs from its blob."""
    out = []
    for name in HOOKS:
        data = _run_git(Path(root), "cat-file", "blob", f"{commit}:scripts/{name}", text=False)
        if data is None:
            return None, f"scripts/{name} is not in {commit[:12]}; nothing installed"
        if b"\r\n" in data:
            return None, (f"scripts/{name} at {commit[:12]} has CRLF line endings; git's sh would fail on them "
                          "(.gitattributes keeps it LF); nothing installed")
        wt = Path(root) / "scripts" / name
        if not wt.is_file() or wt.read_bytes() != data:
            return None, (f"scripts/{name} in the work tree differs from master's HEAD ({commit[:12]}): commit it "
                          "first (the hooks are installed from master's HEAD only); nothing installed")
        out.append((name, data))
    return out, None


def _replace_posix_windows(tmp: str, dst: str) -> None:
    """Rename `tmp` over `dst` with POSIX semantics (Windows 10 1709+): allowed while a reader holds `dst` open with
    delete-sharing -- as git's sh does a running hook -- and that reader keeps the old file. `os.replace`
    (MoveFileEx) is refused in that case. Raises OSError on failure."""
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                                wintypes.DWORD, wintypes.HANDLE)
    k32.SetFileInformationByHandle.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
    k32.CloseHandle.argtypes = (wintypes.HANDLE,)
    name = os.path.abspath(dst)

    class FileRenameInfo(ctypes.Structure):
        _fields_ = [("Flags", wintypes.DWORD), ("RootDirectory", wintypes.HANDLE), ("FileNameLength", wintypes.DWORD),
                    ("FileName", ctypes.c_wchar * (len(name) + 1))]

    h = k32.CreateFileW(os.path.abspath(tmp), 0x00010000 | 0x00100000, 0x7, None, 3, 0x80, None)  # DELETE|SYNCHRONIZE
    if h in (None, wintypes.HANDLE(-1).value):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        info = FileRenameInfo(0x1 | 0x2, None, len(name) * 2, name)     # REPLACE_IF_EXISTS | POSIX_SEMANTICS
        if not k32.SetFileInformationByHandle(h, 22, ctypes.byref(info), ctypes.sizeof(info)):  # FileRenameInfoEx
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        k32.CloseHandle(h)


def _replace(tmp: str, dst: Path) -> None:
    if os.name == "nt":
        try:
            _replace_posix_windows(tmp, str(dst))
            return
        except OSError:
            pass                               # an older Windows or filesystem: the plain replace below
    os.replace(tmp, dst)


def install_one(src: Path, dst: Path) -> bool:
    """Install `src` as `dst` by an atomic replace, keeping its bytes (LF) and making it executable. False -- said on
    stderr, the old `dst` untouched, no temporary file left -- if the replace cannot be done."""
    return install_bytes(src.read_bytes(), dst, src.stat().st_mode)


def install_bytes(data: bytes, dst: Path, default_mode: int = 0o755) -> bool:
    """`install_one` for bytes (a blob read from master's HEAD)."""
    try:
        mode = dst.stat().st_mode
    except FileNotFoundError:
        mode = default_mode
    mode = stat.S_IMODE(mode) | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
    fd, tmp = tempfile.mkstemp(dir=dst.parent, prefix=f".{dst.name}.", suffix=".new")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)                    # chmod +x: a no-op on Windows but harmless, and needed elsewhere
        _replace(tmp, dst)
    except OSError as e:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        print(f"{dst}: NOT installed -- the replace failed ({e}); the old hook is left as it was. Let the commits "
              f"running it finish and run this again.", file=sys.stderr)
        return False
    return True


def install_all(hooks: Path, root: Path = ROOT, commit: str | None = None) -> int:
    """Install every hook of HOOKS from `scripts/<name>` at `commit` (default: master's commit in `root`) into
    `hooks`: 0, or 1 at the first that cannot be (that one and the rest left as they were). Every source is checked
    (present at the commit, LF, the work tree's copy the same) before any is installed."""
    commit = commit or _git("rev-parse", "--verify", MASTER + "^{commit}", root=root)
    if not commit:
        print(f"git cannot read {MASTER} in {root}; nothing installed", file=sys.stderr)
        return 1
    sources, why = hook_sources(root, commit)
    if sources is None:
        print(why, file=sys.stderr)
        return 1
    hooks.mkdir(parents=True, exist_ok=True)
    for i, (name, data) in enumerate(sources):
        dst = hooks / name
        if not install_bytes(data, dst):
            print(f"stopped: {', '.join(n for n, _ in sources[i:])} not installed (each left as it was).",
                  file=sys.stderr)
            return 1
        print(f"installed {dst} (from {commit[:12]}:scripts/{name})")
    return 0


def extra_hooks(hooks: Path) -> list[str]:
    """Hook files in `hooks` this script does not install: neither in HOOKS nor a git sample, nor a temporary file of
    an install in flight."""
    if not hooks.is_dir():
        return []
    return sorted(p.name for p in hooks.iterdir() if p.is_file() and p.name not in HOOKS
                  and not p.name.endswith(".sample") and not p.name.startswith("."))


def main(root: Path | None = None, argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--keep-extra", action="store_true",
                    help="a hook this script does not install is kept on purpose: named, and the exit stays 0")
    a = ap.parse_args(sys.argv[1:] if argv is None and root is None else (argv or []))
    r = ROOT if root is None else Path(root)
    why, master = install_problem(r)
    if why:
        print(f"REFUSED (Q-245): {why}. Run it in the lead's tree on master at HEAD; nothing installed.",
              file=sys.stderr)
        return 1
    gd = common_dir(r)
    if gd is None:
        print("not a git repository (or git is unavailable), so there is nowhere to install a hook.", file=sys.stderr)
        return 1
    hooks_path = _git("config", "--get", "core.hooksPath", root=r)
    if hooks_path:
        print(f"core.hooksPath is set ({hooks_path}): git reads hooks from there, not from {gd / 'hooks'}. Unset it "
              f"(git config --unset core.hooksPath) or install by hand; nothing installed.", file=sys.stderr)
        return 1

    if install_all(gd / "hooks", root=r, commit=master) != 0:
        return 1
    extra = extra_hooks(gd / "hooks")
    if extra and not a.keep_extra:
        print(f"REFUSED (Q-245 m-3): master's hooks are installed, but {gd / 'hooks'} also holds hooks this script does "
              f"not install: {', '.join(extra)} -- git runs them on every commit. Remove any that master does not "
              "hold (by hand: this script never removes one), or rerun with --keep-extra if it is kept on purpose.",
              file=sys.stderr)
        return 1
    if extra:
        print(f"  NOTE: {gd / 'hooks'} also holds hooks this script does not install: {', '.join(extra)} -- kept on "
              "purpose (--keep-extra); git runs them")

    print("  before every commit (main tree or worktree): `scripts/vendor_stage2.py --verify` and the fast tier "
          '(-m "not slow and not heavy"), one tree at a time under the machine-wide fast-tier lock '
          '(scripts/fasttier_lock.py: waits for a live holder and for 1.5 GB free, at most 3 h); the identity, the heavy tier and the vendored stage-one suite run in /validate')
    print(f"  the verdict: tree, time, worktree and pass line in {gd / 'fasttier-verdicts.log'}, written only when the "
          f"fast tier returned 0; commit-msg refuses a tree whose pre-commit was killed; post-commit logs NO VERDICT; "
          f"`python scripts/check_verdicts.py <range>` lists commits without one")
    print("  inside its slot the fast tier runs in parallel (scripts/fasttier_xdist.py, Q-193): 1 to 4 pytest-xdist "
          "workers from the memory free at that moment, the count checked against the serial collection, the tests "
          "that failed in parallel rerun serially; S2X_FASTTIER_WORKERS=1 runs it serially")
    print(f"  after every commit on a branch: a background push to `origin` (log: {gd / 'push.log'})")
    print("bypass with `git commit --no-verify` only when you know why, and say so in the message")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

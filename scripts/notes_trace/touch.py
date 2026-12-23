"""The record-touch hook of the notes tier's measurement: which running test reads this tree's real records.

An audit hook (`sys.addaudithook`) that sees every open, directory listing, file copy and child process, in the test's
own process and, through sitecustomize.py, in its Python children. A touch is one of:
  open/copy   a real record of this tree (DECISIONS.md, STATUS.md, TASK_QUEUE.md, PROGRESS.md, ROADMAP.md,
              config/mac_assignments.json, docs/**/*.md)
  list        this tree's root, docs/ or a folder in it
  git         a git command, run on this tree, that can show a file's content, name or history
  child       another program started in this tree or given a path of it, unless it is a Python child that loaded this hook
A test's temporary trees are not this tree. Conservative: a doubtful case is a touch.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
TOP = {os.path.normcase(os.path.join(ROOT, *p.split("/"))) for p in
       ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "ROADMAP.md", "config/mac_assignments.json")}
DOCS = os.path.normcase(os.path.join(ROOT, "docs"))
#: git commands whose output holds no file's content, name or history
GIT_BLIND = {"rev-parse", "config", "version", "--version", "symbolic-ref", "check-ref-format", "init",
             "var", "interpret-trailers", "merge-base", "show-ref", "for-each-ref", "worktree"}
_busy = False
_on = False


def _norm(p) -> str:
    if isinstance(p, bytes):
        p = os.fsdecode(p)
    p = os.fspath(p)
    return os.path.normcase(os.path.abspath(p))


def is_record(p) -> bool:
    try:
        q = _norm(p)
    except (TypeError, ValueError):
        return False
    return q in TOP or (q.startswith(DOCS + os.sep) and q.endswith(".md"))


def is_listed(p) -> bool:
    try:
        q = _norm("." if p is None else p)
    except (TypeError, ValueError):
        return False
    return q == ROOT or q == DOCS or q.startswith(DOCS + os.sep)


def in_tree(p) -> bool:
    try:
        q = _norm(p)
    except (TypeError, ValueError):
        return False
    return q == ROOT or q.startswith(ROOT + os.sep)


def note(kind: str, what: str) -> None:
    global _busy
    if kind != "time":                            # a test's own name is never cut
        what = what[:300]
    _busy = True
    try:
        t = os.environ.get("S2X_NOTES_TEST", "(outside a test)")
        with open(f"{os.environ['S2X_NOTES_TRACE']}.{os.getpid()}", "a", encoding="utf-8") as fh:
            fh.write("\t".join((t, kind, what.replace("\t", " ").replace("\n", " "))) + "\n")
    finally:
        _busy = False


def blind(sub: str, args: list[str], where) -> bool:
    """Whether a git command shows nothing of a note."""
    if sub == "hash-object":                      # text on stdin is the test's own; a path is a reading of that file
        return "--stdin-paths" not in args and not any(is_record(os.path.join(os.fspath(where), a)) for a in args if not a.startswith("-"))
    if sub == "rev-parse" and any(":" in a or "^{tree}" in a for a in args):
        return False
    return sub in GIT_BLIND


def _here(argv: list[str], where) -> bool:
    """A program started in this tree or given a path of it."""
    return in_tree(where) or any(ROOT in a or ROOT.replace("\\", "/") in a.replace("\\", "/") for a in map(os.path.normcase, argv[1:]))


def _popen(executable, args, cwd) -> None:
    argv = [args] if isinstance(args, (str, bytes)) else list(args)
    argv = [os.fsdecode(a) if isinstance(a, bytes) else os.fspath(a) for a in argv]
    if len(argv) == 1 and " " in argv[0]:
        argv = argv[0].split()
    name = os.path.basename(argv[0]).lower().removesuffix(".exe") if argv else ""
    where = os.getcwd() if cwd is None else cwd
    low = [os.path.normcase(a) for a in argv]
    here = _here(argv, where)
    if name == "git":
        i, rest = 1, argv
        while i < len(rest) and rest[i].startswith("-"):
            if rest[i] == "-C" and i + 1 < len(rest):
                where = os.path.join(os.fspath(where), rest[i + 1])
            i += 2 if rest[i] in ("-C", "-c") else 1
        sub = rest[i] if i < len(rest) else "--version"
        if in_tree(where) and not blind(sub, rest[i + 1:], where):
            note("git", " ".join(argv[1:]))
    elif name.startswith("python") or name == "py":
        if here:
            note("pystart", " ".join(argv[1:]))
    elif name in ("tasklist", "taskkill", "powershell", "wmic", "cygpath") and not any(ROOT in a for a in low[1:]):
        return
    elif here:
        note("child", " ".join(argv))


def hook(event: str, args) -> None:
    if _busy:
        return
    if event == "open":
        if isinstance(args[0], (str, bytes, os.PathLike)) and is_record(args[0]):
            mode, flags = args[1], args[2]
            note("open", f"{_norm(args[0])[len(ROOT) + 1:]} {mode}")
    elif event in ("os.listdir", "os.scandir"):
        if not isinstance(args[0], int) and is_listed(args[0]):
            note("list", str(args[0]))
    elif event == "shutil.copyfile":
        if is_record(args[0]):
            note("open", f"copy {args[0]}")
    elif event == "_winapi.CopyFile2":            # shutil.copy2 on Windows raises only this one
        if is_record(args[0]):
            note("open", f"copy {args[0]}")
    elif event == "shutil.copytree":
        if in_tree(args[0]):
            note("list", f"copytree {args[0]}")
    elif event == "subprocess.Popen":
        _popen(args[0], args[1], args[2])
    elif event == "os.system":
        note("child", str(args[0]))


def install(child: bool = False) -> None:
    global _on
    if _on:                                   # sitecustomize.py already did, in this process
        return
    _on = True
    if child and "--multiprocessing-fork" not in sys.orig_argv and _here(sys.orig_argv, os.getcwd()):
        note("pyloaded", " ".join(sys.orig_argv[1:3]))      # the same condition as its start, so the two counts match
    sys.addaudithook(hook)

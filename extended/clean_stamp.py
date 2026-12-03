"""Q-239 (E-329 (4)): the clean-run stamp -- what tells the checkout `scripts/run_clean.py` made from any other tree.

    from extended.clean_stamp import write_stamp, problem

`extended.results.clean_run_problem` accepts any tree at `RUNS_DIR/<name>` while the environment marker
`S2X_CLEAN_RUN` names it -- a hand-made clone placed there, dirty or not, passes (Q-236's run 1 found it). That function
lives in a file W42-R1's and W42-R2's pins froze (`tests/test_w42_freeze_on_disk.py`: `extended/results.py`,
`extended/__init__.py` and `extended/reader.py` among their imported files), so it is not edited here; this module is
the stricter check, for any caller outside the frozen files and for the lead's decision on wiring it in (Q-245's
hand-back). By `problem`, a process is in a clean run only when **all** of these hold (it returns the first that
does not):

1. the marker `S2X_CLEAN_RUN` is set and this tree's root is `RUNS_DIR/<marker>` (as before);
2. the tree is a **linked worktree** (its `.git` a file; git's own directory `<common>/worktrees/<id>`), as
   `run_clean.py`'s `git worktree add --detach` makes it -- never a clone or a fresh repository (`.git` a directory);
3. **run_clean's own stamp** is in that worktree's private git directory (`<common>/worktrees/<id>/` + `STAMP_NAME`,
   never inside the work tree, so it cannot dirty it, and never carried by a clone or a copy of the tree), written by
   `run_clean.run` just before the command starts, after its clean check; it names the run (the marker), the checkout's
   path, that git directory, the commit, and the run id `S2X_RUN_ID` of this very run -- each must be this tree's and
   this process's (`RUN_ID_ENV` inherited from run_clean);
4. **HEAD is at the stamped commit**;
5. **the tree is clean but for the run's own writes**: `git status` (the supply's exclusion, `GIT_CONFIG_*` from
   run_clean, honoured) shows nothing but untracked paths under `results/` (the run's results and manifests) and the
   append-only files `APPEND_ONLY` (the variant log and the read ledger, whose appends the writer checks itself, Q-97).
   A tracked file changed, a file deleted, or any untracked path outside `results/` refuses -- the code that runs is
   the committed code.

Nothing here imports the vendored tree or numpy: `run_clean.py` and the light tests import it in their own process.
"""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Mapping

from extended import CLEAN_RUN_ENV, RUN_ID_ENV

#: the stamp's file name in the linked worktree's private git directory
STAMP_NAME = "s2x-clean-run.json"
#: the append-only files a run may change (scripts/run_clean.py's APPEND_ONLY; the test holds them equal)
APPEND_ONLY = ("results/variants.jsonl", "results/read_ledger.jsonl")
#: the stamp's schema version
VERSION = 1


def _env() -> dict[str, str]:
    """The environment for git's reads: git's own location variables removed (GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE,
    ...), so no variable makes this tree look like another; the configuration run_clean sets (`GIT_CONFIG_COUNT`,
    `GIT_CONFIG_KEY_n`, `GIT_CONFIG_VALUE_n`: the supply's exclusion) kept."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or k.upper().startswith("GIT_CONFIG_")}


def _git(root: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                             env=_env(), timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def _same(a: Path | str, b: Path | str) -> bool:
    def norm(p):
        return os.path.normcase(os.path.normpath(str(Path(os.path.abspath(str(p))).resolve(strict=False))))
    return norm(a) == norm(b)


def git_dir(root: Path | str) -> Path | None:
    """The tree's own git directory (`--absolute-git-dir`): `<common>/worktrees/<id>` for a linked worktree."""
    out = _git(Path(root), "rev-parse", "--absolute-git-dir")
    return Path(out.strip()) if out and out.strip() else None


def common_dir(root: Path | str) -> Path | None:
    out = _git(Path(root), "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(out.strip()) if out and out.strip() else None


def head(root: Path | str) -> str | None:
    out = _git(Path(root), "rev-parse", "--verify", "HEAD^{commit}")
    return out.strip() if out and out.strip() else None


def linked_worktree_problem(root: Path | str) -> str | None:
    """Why `root` is not a linked worktree's top level (as `git worktree add` makes one); None when it is."""
    root = Path(root)
    if not (root / ".git").is_file():
        kind = "a directory (a clone or a repository of its own)" if (root / ".git").is_dir() else "missing"
        return f"{root} is not a linked worktree: its .git is {kind}, and scripts/run_clean.py makes its checkouts " \
               "by git worktree add"
    top = _git(root, "rev-parse", "--path-format=absolute", "--show-toplevel")
    gd, cd = git_dir(root), common_dir(root)
    if top is None or gd is None or cd is None:
        return f"git cannot read {root} as a worktree"
    if not _same(top.strip(), root):
        return f"{root} is not its worktree's top level ({top.strip()})"
    if _same(gd, cd) or not _same(gd.parent, cd / "worktrees"):
        return f"{root}'s git directory {gd} is not a linked worktree's (<common>/worktrees/<id> under {cd})"
    return None


def stamp_path(root: Path | str) -> Path | None:
    gd = git_dir(root)
    return None if gd is None else gd / STAMP_NAME


def write_stamp(root: Path | str, *, name: str, run_id: str) -> dict:
    """run_clean's stamp for the run about to start in the checkout `root` (a linked worktree): its name, path, git
    directory, HEAD's commit and the run id, written atomically into the worktree's private git directory. Raises
    SystemExit (nothing runs) when `root` is not a linked worktree or git cannot read it."""
    root = Path(root)
    bad = linked_worktree_problem(root)
    if bad:
        raise SystemExit(f"REFUSED (Q-239): {bad}; nothing runs")
    gd, sha = git_dir(root), head(root)
    if gd is None or sha is None:
        raise SystemExit(f"REFUSED (Q-239): git cannot read {root}'s HEAD; nothing runs")
    rec = {"stamp": VERSION, "name": str(name), "checkout": str(root.resolve()), "git_dir": str(gd.resolve()),
           "commit": sha, "run_id": str(run_id), "made": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    p = gd / STAMP_NAME
    tmp = p.with_name(f".{STAMP_NAME}.{os.getpid()}.new")
    tmp.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    return rec


def read_stamp(root: Path | str) -> dict | None:
    p = stamp_path(root)
    if p is None or not p.is_file():
        return None
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return rec if isinstance(rec, dict) else {}


def changed(root: Path | str) -> list[tuple[str, str]] | None:
    """(status, path) of every change `git status` reports in `root`, untracked files included; None when git cannot
    read it."""
    out = _git(Path(root), "status", "--porcelain", "-z", "--untracked-files=all")
    if out is None:
        return None
    got, skip = [], False
    for p in out.split("\0"):
        if skip:
            skip = False
            continue
        if len(p) > 3:
            got.append((p[:2], p[3:]))
            skip = p[0] in "RC"
    return got


def dirty_paths(root: Path | str) -> list[str] | None:
    """The changes a clean run may not hold: anything but an untracked path under `results/` or a change to an
    append-only file (`APPEND_ONLY`) other than its deletion. None when git cannot read the tree."""
    ch = changed(root)
    if ch is None:
        return None
    bad = []
    for st, path in ch:
        if path in APPEND_ONLY and "D" not in st:
            continue
        if st == "??" and path.startswith("results/") and path not in APPEND_ONLY:
            continue
        bad.append(f"{st.strip() or st} {path}")
    return bad


def problem(root: Path | str, runs_dir: Path | str, env: Mapping[str, str] | None = None) -> str | None:
    """Why the process (`env`, default os.environ) running in the tree `root` is not inside a clean checkout made by
    `scripts/run_clean.py` under `runs_dir`; None when it is (the module docstring, conditions 1 to 5)."""
    env = os.environ if env is None else env
    name = env.get(CLEAN_RUN_ENV)
    if not name:
        return f"the environment marker {CLEAN_RUN_ENV} is not set (scripts/run_clean.py sets it for its command)"
    root = Path(os.path.abspath(str(root))).resolve(strict=False)
    want = Path(os.path.abspath(str(runs_dir))).resolve(strict=False) / name
    if not _same(root, want):
        return f"{CLEAN_RUN_ENV}={name!r}, but this tree is {root}, not the clean checkout {want}"
    bad = linked_worktree_problem(root)
    if bad:
        return f"not the checkout scripts/run_clean.py made: {bad}"
    rec = read_stamp(root)
    if rec is None:
        return (f"not the checkout scripts/run_clean.py made: no run_clean stamp in {stamp_path(root)} (run_clean "
                "writes it just before its command starts)")
    if not rec:
        return f"run_clean's stamp {stamp_path(root)} is not readable JSON"
    why = []
    if rec.get("stamp") != VERSION:
        why.append(f"its version is {rec.get('stamp')!r}, not {VERSION}")
    if rec.get("name") != name:
        why.append(f"it names the run {rec.get('name')!r}, not {name!r}")
    if not rec.get("checkout") or not _same(rec["checkout"], root):
        why.append(f"it names the checkout {rec.get('checkout')!r}, not {root}")
    gd = git_dir(root)
    if gd is None or not rec.get("git_dir") or not _same(rec["git_dir"], gd):
        why.append(f"it names the git directory {rec.get('git_dir')!r}, not {gd}")
    sha = head(root)
    if sha is None or rec.get("commit") != sha:
        why.append(f"it names the commit {str(rec.get('commit'))[:12]!r}, but HEAD is {str(sha)[:12]!r}")
    rid = env.get(RUN_ID_ENV)
    if not rid or rec.get("run_id") != rid:
        why.append(f"it names the run id {rec.get('run_id')!r}, but this process's {RUN_ID_ENV} is {rid!r}")
    if why:
        return "run_clean's stamp is not this run's: " + "; ".join(why)
    dirty = dirty_paths(root)
    if dirty is None:
        return f"git cannot read the status of {root}"
    if dirty:
        return (f"the clean checkout is not clean: {dirty[:5]}{' ...' if len(dirty) > 5 else ''} (only results/ "
                "outputs and the append-only files may change in a run)")
    return None


__all__ = ["STAMP_NAME", "APPEND_ONLY", "VERSION", "git_dir", "common_dir", "head", "linked_worktree_problem",
           "stamp_path", "write_stamp", "read_stamp", "changed", "dirty_paths", "problem"]

"""List the commits in a range whose tree has no fast-tier verdict (Q-161), for the lead's merge checklist.

    python scripts/check_verdicts.py master..wt/wt-levels
    python scripts/check_verdicts.py HEAD~5..HEAD [more rev-list arguments]

**The verdict.** The pre-commit hook appends, only after its fast-tier stage itself returned 0, one line to
`<git-common-dir>/fasttier-verdicts.log`: the commit's tree (from `git write-tree` on the commit's index), the UTC time,
the worktree, and pytest's pass line, tab-separated. A line whose record holds `<tab>tier=T0` or `<tab>tier=T1` is a
SCOPED verdict (Q-236: a worker's selected tests, scripts/fasttier_select.py); any other line is a FULL verdict (the
whole fast tier passed). A commit whose tree has none was written without a verdict: `--no-verify`, a rebase or
cherry-pick (new trees), or a hook killed before its fast tier returned (on Windows git reads a killed hook as a pass;
3451a10 on 2026-11-18). The post-commit hook logs such a commit as `NO VERDICT <branch> <sha>`; this lists them over a
range after the fact.

**On master** (E-329 B1): a commit on master's first-parent line is clean only when its tree has a FULL verdict --
merges included, no exemption; one whose tree has only a scoped verdict is listed as such. (The reference-transaction
hook refuses such a move of master as it happens; this is the after-the-fact check.)

**Elsewhere, the rule** (merges). A non-merge commit is clean when its tree has a verdict, full or scoped. A merge
commit is clean when its tree has a verdict, or when every parent is either outside the range (already on the side the
range excludes -- for `master..wt/x`, master's commits, accepted when they were merged) or a clean commit inside it. So
a worker's "Merge branch 'master'" is exempt when the branch's own side is clean; a merge above an unverified commit is
listed with it. The merge's own combination is tested by the full tier at the merge on master (pre-merge-commit).

Exit 0 when every commit in the range is clean, 1 when any is listed, 2 when the range or the repository cannot be
read. Prints one line per listed commit: `<sha> <subject>` and, indented, why.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

LOG_NAME = "fasttier-verdicts.log"
_HEX = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
LIMIT_S = 300
#: the marks of a scoped verdict's record (scripts/pre-commit writes `tier=T0 base=...` / `tier=T1 base=...`)
SCOPED_MARKS = ("\ttier=T0", "\ttier=T1")


def _git(args: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=LIMIT_S)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


def is_scoped(line: str) -> bool:
    """A verdict line of a scoped tier (T0, T1): not the full fast tier."""
    return any(m in line for m in SCOPED_MARKS)


def verdict_trees(log: Path, full_only: bool = False) -> set[str]:
    """Every tree with a verdict line in the log (lines beginning `<tree>\\t`; NO VERDICT lines are not verdicts);
    with `full_only`, only the trees with a FULL verdict (no scoped mark)."""
    if not log.is_file():
        return set()
    trees = set()
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        head, sep, _ = line.partition("\t")
        if sep and _HEX.match(head) and not (full_only and is_scoped(line)):
            trees.add(head)
    return trees


def master_line(cwd: Path | None = None) -> set[str]:
    """The commits on master's first-parent line (none when the repository has no master)."""
    try:
        return set(_git(["rev-list", "--first-parent", "refs/heads/master", "--"], cwd).split())
    except RuntimeError:
        return set()


def unverified(rev_args: list[str], cwd: Path | None = None, log: Path | None = None) -> list[tuple[str, str, str]]:
    """The commits in the range that are not clean, oldest first: (sha, subject, why)."""
    if log is None:
        common = Path(_git(["rev-parse", "--path-format=absolute", "--git-common-dir"], cwd).strip())
        log = common / LOG_NAME
    have = verdict_trees(log)
    full = verdict_trees(log, full_only=True)
    on_master = master_line(cwd)
    out = _git(["rev-list", "--topo-order", "--reverse", "--format=%H %T %P%x09%s", *rev_args, "--"], cwd)
    rows = []
    for line in out.splitlines():
        if line.startswith("commit "):
            continue
        meta, _, subject = line.partition("\t")
        sha, tree, *parents = meta.split()
        rows.append((sha, tree, parents, subject))
    in_range = {r[0] for r in rows}
    clean: dict[str, bool] = {}
    listed = []
    for sha, tree, parents, subject in rows:            # parents before children (--topo-order --reverse)
        if sha in on_master:                            # E-329 B1: master's line needs the FULL tier, merges too
            clean[sha] = tree in full
            if not clean[sha]:
                why = (f"on master with only a scoped verdict for its tree {tree[:12]} (never the full fast tier)"
                       if tree in have else f"on master with no fast-tier verdict for its tree {tree[:12]}")
                listed.append((sha, subject, why))
            continue
        if tree in have:
            clean[sha] = True
            continue
        if len(parents) >= 2:
            bad = [p for p in parents if p in in_range and not clean.get(p, False)]
            if not bad:
                clean[sha] = True
                continue
            why = f"a merge without a verdict above unclean parent(s) {', '.join(p[:10] for p in bad)}"
        else:
            why = f"no verdict for its tree {tree[:12]}"
        clean[sha] = False
        listed.append((sha, subject, why))
    return listed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("revs", nargs="+", help="a rev-list range, e.g. master..wt/wt-levels")
    ap.add_argument("--log", type=Path, default=None, help=f"the verdict log (default <git-common-dir>/{LOG_NAME})")
    a = ap.parse_args(argv)
    try:
        listed = unverified(a.revs, log=a.log)
    except (RuntimeError, OSError, subprocess.SubprocessError) as e:
        print(f"check_verdicts: {e}", file=sys.stderr)
        return 2
    for sha, subject, why in listed:
        print(f"{sha} {subject}")
        print(f"    {why}")
    print(f"# {len(listed)} commit(s) without a fast-tier verdict in {' '.join(a.revs)}")
    return 1 if listed else 0


if __name__ == "__main__":
    raise SystemExit(main())

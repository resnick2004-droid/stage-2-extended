"""List the commits in a range whose tree has no fast-tier verdict (Q-161), for the lead's merge checklist.

    python scripts/check_verdicts.py master..wt/wt-levels
    python scripts/check_verdicts.py HEAD~5..HEAD [more rev-list arguments]

**The verdict.** The pre-commit hook appends, only after the fast tier itself returned 0, one line to
`<git-common-dir>/fasttier-verdicts.log`: the commit's tree (from `git write-tree` on the commit's index), the UTC time,
the worktree, and pytest's pass line, tab-separated. A tree with such a line passed the fast tier; a commit whose tree
has none was written without that verdict: `--no-verify`, a rebase or cherry-pick (new trees), or a hook killed before
its fast tier returned (on Windows git reads a killed hook as a pass; 3451a10 on 2026-11-18). The post-commit hook
logs such a commit as `NO VERDICT <branch> <sha>`; this lists them over a range after the fact.

**The rule** (merges). A non-merge commit is clean when its tree has a verdict. A merge commit is clean when its tree
has a verdict, or when every parent is either outside the range (already on the side the range excludes -- for
`master..wt/x`, master's commits, accepted when they were merged) or a clean commit inside it. So a worker's
"Merge branch 'master'" is exempt when the branch's own side is clean; a merge above an unverified commit is listed with
it. The merge's own combination is not tested by this rule; the merge checklist's suite run is what tests it.

**The tiers** (Q-240). A verdict line whose pass line is unmarked is a FULL verdict: the whole fast tier passed on the
tree. A line marked `tier=records base=<tree>` is a RECORDS verdict: the hook found the commit's staged diff to touch
only the records (`scripts/pre-commit`, THE RECORDS TIER), over a base tree that had a verdict, and ran only the tests
marked `records`. A records verdict makes a commit clean only when the commit has exactly one parent and that parent's
tree is the verdict's base -- so the commit's own diff is records-only and its code is its parent's; it never counts
for a merge, nor for a commit that touches code. `--tiers` prints every commit's tier (`full`, `records`, `merge`).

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


def _git(args: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=LIMIT_S)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


#: Q-240: the mark a records verdict's pass line begins with, followed by its base tree and a space
RECORDS_MARK = "tier=records base="


def read_verdicts(log: Path) -> tuple[set[str], dict[str, set[str]]]:
    """(the trees with a FULL verdict, {tree: the base trees of its RECORDS verdicts}). A line is `<tree>\\t<time>\\t
    <worktree>\\t<pass line>`; a pass line marked `tier=` is scoped -- only `tier=records base=<tree> ` is read, any
    other mark counts for nothing. `NO VERDICT` lines are not verdicts."""
    full: set[str] = set()
    records: dict[str, set[str]] = {}
    if not log.is_file():
        return full, records
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        fields = line.split("\t")
        if len(fields) < 4 or not _HEX.match(fields[0]):
            continue
        tree, mark = fields[0], fields[3]
        if not mark.startswith("tier="):
            full.add(tree)
        elif mark.startswith(RECORDS_MARK):
            base = mark[len(RECORDS_MARK):].split(" ", 1)[0]
            if _HEX.match(base):
                records.setdefault(tree, set()).add(base)
    return full, records


def verdict_trees(log: Path) -> set[str]:
    """Every tree with a FULL verdict line in the log (Q-240: a records verdict is not one; `read_verdicts`)."""
    return read_verdicts(log)[0]


def classify(rev_args: list[str], cwd: Path | None = None, log: Path | None = None) -> list[tuple[str, str, str, str]]:
    """Every commit in the range, oldest first: (sha, subject, tier, why) -- tier `full`, `records` or `merge` for a
    clean commit, `none` for one that is not (why says what is missing)."""
    if log is None:
        common = Path(_git(["rev-parse", "--path-format=absolute", "--git-common-dir"], cwd).strip())
        log = common / LOG_NAME
    full, records = read_verdicts(log)
    out = _git(["rev-list", "--topo-order", "--reverse", "--format=%H %T %P%x09%s", *rev_args, "--"], cwd)
    rows = []
    for line in out.splitlines():
        if line.startswith("commit "):
            continue
        meta, _, subject = line.partition("\t")
        sha, tree, *parents = meta.split()
        rows.append((sha, tree, parents, subject))
    in_range = {r[0] for r in rows}
    parent_tree: dict[str, str] = {}
    want = sorted({ps[0] for _, t, ps, _ in rows if len(ps) == 1 and t not in full and t in records})
    if want:                                            # the trees of the parents a records verdict could name
        trees = _git(["rev-parse", *[f"{p}^{{tree}}" for p in want]], cwd).split()
        parent_tree = dict(zip(want, trees))
    clean: dict[str, bool] = {}
    result = []
    for sha, tree, parents, subject in rows:            # parents before children (--topo-order --reverse)
        if tree in full:
            clean[sha] = True
            result.append((sha, subject, "full", ""))
            continue
        if len(parents) == 1 and parent_tree.get(parents[0]) in records.get(tree, ()):
            clean[sha] = True
            result.append((sha, subject, "records", ""))
            continue
        if len(parents) >= 2:
            bad = [p for p in parents if p in in_range and not clean.get(p, False)]
            if not bad:
                clean[sha] = True
                result.append((sha, subject, "merge", ""))
                continue
            why = f"a merge without a full verdict above unclean parent(s) {', '.join(p[:10] for p in bad)}"
        elif tree in records:
            why = (f"its tree {tree[:12]} has only a records verdict over another base: its diff from its parent was "
                   "never classed records-only")
        else:
            why = f"no verdict for its tree {tree[:12]}"
        clean[sha] = False
        result.append((sha, subject, "none", why))
    return result


def unverified(rev_args: list[str], cwd: Path | None = None, log: Path | None = None) -> list[tuple[str, str, str]]:
    """The commits in the range that are not clean, oldest first: (sha, subject, why)."""
    return [(sha, subject, why) for sha, subject, tier, why in classify(rev_args, cwd, log) if tier == "none"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("revs", nargs="+", help="a rev-list range, e.g. master..wt/wt-levels")
    ap.add_argument("--log", type=Path, default=None, help=f"the verdict log (default <git-common-dir>/{LOG_NAME})")
    ap.add_argument("--tiers", action="store_true", help="print every commit's tier (full, records, merge, none)")
    a = ap.parse_args(argv)
    try:
        rows = classify(a.revs, log=a.log)
    except (RuntimeError, OSError, subprocess.SubprocessError) as e:
        print(f"check_verdicts: {e}", file=sys.stderr)
        return 2
    listed = [r for r in rows if r[2] == "none"]
    if a.tiers:
        for sha, subject, tier, _ in rows:
            print(f"{tier:8} {sha} {subject}")
    for sha, subject, _, why in listed:
        print(f"{sha} {subject}")
        print(f"    {why}")
    n_rec = sum(1 for r in rows if r[2] == "records")
    print(f"# {len(listed)} commit(s) without a fast-tier verdict in {' '.join(a.revs)}; "
          f"{n_rec} covered by a records verdict (a records-only diff over its parent; never a code commit)")
    return 1 if listed else 0


if __name__ == "__main__":
    raise SystemExit(main())

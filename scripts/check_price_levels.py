"""Refuse a commit whose CSVs hold or reveal an NQ price level (Q-131): the pre-commit hook's licence check.

    python scripts/check_price_levels.py                       # the default index's copy of every candidate file
    python scripts/check_price_levels.py --index "$GIT_INDEX_FILE"   # the commit's own index (the hook)
    python scripts/check_price_levels.py --worktree            # the working tree's copy instead
    python scripts/check_price_levels.py --pair-usage RESULTS_DIR [...]   # the pair list's stale entries (on demand)

Scans every tracked or staged `.csv`/`.tsv` outside `vendor/` with `extended.price_levels` against
`tests/price_level_allowlist.csv`. Exit 0 when nothing is refused and no allow-list entry is stale; 1 otherwise,
listing each finding as `file: rule column (share)` -- names and shares only, never a cell's value; 2 on a usage or
read error. The same check runs in the fast tier as `tests/test_results_no_price_levels.py`.

`--pair-usage` is the reviewed pair list's (`tests/price_level_pairs.csv`) stale-entry check, run by hand on the
finished runs' results folders once a schema's files are final (never in the fast tier, which holds none of them):
every declared file in the folders is scanned, and each listed entry no classed finding used is printed -- names only.
Exit 1 when an entry is unused, 0 otherwise.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended.price_levels import ALLOWLIST_REL, PAIRS_REL, check_tree, pair_usage   # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(ROOT), help="the repository's root (default: this one)")
    ap.add_argument("--index", default="", help="the index file to read (the hook passes GIT_INDEX_FILE); "
                                                "empty: the default index")
    ap.add_argument("--worktree", action="store_true", help="read the working tree's copies, not the index's")
    ap.add_argument("--pair-usage", nargs="+", metavar="DIR", default=None,
                    help="instead: the reviewed pair list's entries no declared file in these folders uses")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.pair_usage is not None:
        files = sorted(f for d in args.pair_usage for f in Path(d).glob("*.csv"))
        try:
            unused, skipped, n = pair_usage(files)
        except (OSError, ValueError) as exc:
            print(f"check_price_levels: could not run the pair usage: {exc}", file=sys.stderr)
            return 2
        print(f"check_price_levels: {n} declared files scanned, {len(skipped)} other files skipped, {len(unused)} "
              f"entries of {PAIRS_REL} used by none")
        for s, k, label in unused:
            print(f"  unused pair entry: {s},{k},{label}")
        return 1 if unused else 0
    try:
        rep = check_tree(root, source="worktree" if args.worktree else "index", index_file=args.index or None)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"check_price_levels: could not run the check: {exc}", file=sys.stderr)
        return 2
    allowed = len(rep.findings) - len(rep.refused) - len(rep.classed)
    print(f"check_price_levels: {len(rep.files)} files, {len(rep.refused)} refused, {allowed} allow-listed, "
          f"{len(rep.classed)} classed by a declared schema, {len(rep.stale)} stale entries, {rep.seconds:.2f} s")
    for f in rep.refused:
        print(f"  REFUSED {f}")
    for n in rep.notes:
        print(f"  note: {n}")
    for a in rep.stale:
        print(f"  stale allow-list entry (matches nothing): {a.file},{a.rule},{a.column}")
    if rep.refused or rep.stale:
        print(f"check_price_levels: a file may hold or reveal a licensed NQ price level (E-002). Remove it from the "
              f"commit, or -- only if a column is not a price -- class it by meaning in {ALLOWLIST_REL}; drop a stale "
              f"entry.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

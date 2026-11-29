"""The pre-commit hook's preflight (Q-231, E-305 (8)): the guard and scan tests first, stopping at the first failure.

    python scripts/hook_preflight.py -m "not slow and not heavy"     # the hook's call, through fasttier_lock.py run
    python scripts/hook_preflight.py --list                          # the targets, one per line

**Why.** The records commit of E-303 was refused three times, each by a guard or scan test found an hour into the fast
tier. Those tests take minutes. The hook now runs them first, serially, with `-x`: a failure refuses the commit there,
naming the failing test, and the fast tier does not run. **Nothing is selected away**: when the preflight passes the
fast tier follows unchanged and runs every test (these included, again).

**The targets** are `DECLARED` (the lead's list, in its order) followed by every test file under tests/ whose text
holds `SCAN_MARK` -- the whole-tree seed-block scans (`test_..._nowhere_else_...`) -- in name order, each file once. The
scan files are found by that grep at every run, so a new scan test joins the preflight without an edit here;
`tests/test_hook_preflight.py` checks the list against an independent reading (every function so named, by `ast`). A
declared file or node that is missing refuses the preflight (exit 4): the list is never silently shorter.

**The run.** `python -m pytest -o addopts= -q -x -rfE -p no:cacheprovider -m <selection> <targets>`, in the tree's
root, its output streamed to stdout (the lock's tee copies it to the hook's log). The selection is the fast tier's, so
the preflight runs no `slow` or `heavy` test. Exit: pytest's own; 0 only when every selected test passed. On a failure
the first failing test is printed as `hook_preflight: FAILED <node id>` -- the line the hook quotes in its refusal.
"""
from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

#: the lead's list (E-305 (8), Q-231): guards, the licence and seed checks, declarations, trace, the drafts' scans, and
#: the W42 freeze tests
DECLARED = ("tests/test_bon_draft.py", "tests/test_declarations_fixed.py", "tests/test_git_scan.py",
            "tests/test_identity_tokens.py", "tests/test_pp_draft.py", "tests/test_rd03_draft.py",
            "tests/test_rd05_draft.py", "tests/test_rd_firms_draft.py", "tests/test_results_no_price_levels.py",
            "tests/test_rl3_draft.py", "tests/test_seed_derivation_guard.py", "tests/test_three_way_design.py",
            "tests/test_trace_check.py", "tests/test_w42_freeze_on_disk.py",
            "tests/test_h4_build.py::test_preconditions_and_disk_refusals")
#: the text that marks a whole-tree seed-block scan test's file
SCAN_MARK = "nowhere_else"
#: the line the hook quotes
FAILED_PREFIX = "hook_preflight: FAILED "
#: exit code of a preflight whose declared list names a missing file or test
EXIT_MISSING = 4
PYTEST = ("-m", "pytest", "-o", "addopts=", "-q", "-x", "-rfE", "-p", "no:cacheprovider")
_SUMMARY = re.compile(r"^(FAILED|ERROR) (\S+)")


class PreflightMissing(RuntimeError):
    """A declared target is not in the tree."""


def scan_files(root: Path = ROOT) -> list[str]:
    """Every `tests/test_*.py` whose text holds SCAN_MARK, tree-relative, in name order."""
    out = []
    for p in sorted((Path(root) / "tests").glob("test_*.py")):
        try:
            if SCAN_MARK in p.read_text(encoding="utf-8", errors="replace"):
                out.append(f"tests/{p.name}")
        except OSError:
            continue
    return out


def _has_function(path: Path, name: str) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name for n in tree.body)


def targets(root: Path = ROOT, declared: tuple[str, ...] = DECLARED) -> list[str]:
    """DECLARED in order, then the scan files not already named (by file), each once. A declared file, or a declared
    node's test function, missing from the tree raises PreflightMissing."""
    root = Path(root)
    out: list[str] = []
    files: set[str] = set()
    for t in declared:
        rel, _, node = t.partition("::")
        p = root / rel
        if not p.is_file():
            raise PreflightMissing(f"the preflight's declared file {rel} is not in the tree")
        if node and not _has_function(p, node):
            raise PreflightMissing(f"the preflight's declared test {t} is not in {rel}")
        if t not in out:
            out.append(t)
        if not node:
            files.add(rel)
    for rel in scan_files(root):
        if rel not in files:
            out.append(rel)
            files.add(rel)
    return out


def first_failure(lines: list[str]) -> str | None:
    """The first `FAILED <node>` or `ERROR <node>` of pytest's short summary (`-rfE`)."""
    for ln in lines:
        m = _SUMMARY.match(ln.strip())
        if m:
            return m.group(2)
    return None


def run(root: Path, selection: str, declared: tuple[str, ...] = DECLARED, python: str = sys.executable) -> int:
    try:
        tg = targets(root, declared)
    except PreflightMissing as e:
        print(f"{FAILED_PREFIX}(the list) {e}", flush=True)
        return EXIT_MISSING
    print(f"hook_preflight: {len(tg)} targets, -m \"{selection}\", stopping at the first failure", flush=True)
    cmd = [python, *PYTEST, "-m", selection, *tg]
    proc = subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    tail: list[str] = []
    assert proc.stdout is not None
    for raw in iter(proc.stdout.readline, b""):
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
        tail.append(raw.decode("utf-8", errors="replace"))
        del tail[:-400]
    rc = proc.wait()
    if rc != 0:
        node = first_failure(tail)
        print(f"{FAILED_PREFIX}{node or f'(no failing test named: pytest exit {rc})'}", flush=True)
    return rc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-m", dest="selection", default="not slow and not heavy", help="the fast tier's marker selection")
    ap.add_argument("--root", default=str(ROOT), help="the tree (default: this script's)")
    ap.add_argument("--list", action="store_true", help="print the targets and exit")
    a = ap.parse_args(argv)
    if a.list:
        try:
            print("\n".join(targets(Path(a.root))))
        except PreflightMissing as e:
            print(e, file=sys.stderr)
            return EXIT_MISSING
        return 0
    return run(Path(a.root), a.selection)


if __name__ == "__main__":
    raise SystemExit(main())

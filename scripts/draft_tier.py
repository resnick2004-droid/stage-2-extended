"""The draft tier's selection and run (Q-285, E-374 (5)): what a commit touching only draft declarations runs.

    python scripts/draft_tier.py --list prereg/DRAFT_F-13_topstep_survey.md tests/test_f13_draft.py
    python scripts/draft_tier.py --run -m "not slow and not heavy" <the staged drafts and tests>   # the hook's call

**The decision is the installed hook's** (`scripts/pre-commit`, THE DRAFT TIER), never this script's: the hook classes
a commit draft only when every staged path is an addition or modification (mode 100644) of a `prereg/DRAFT_*.md`
declaration or of a `tests/test_*.py` file, at least one draft is staged, each staged draft has a declared test and each
staged test is a declared test of a staged draft -- the ties read from HEAD's `tests/draft_ties.txt` (`TIES`), never
guessed -- with no merge or sequencer operation, HEAD's tree verified, and the work tree exactly the commit's index.
This script is the tree's, and the hook has just checked that none of scripts/, extended/, identity/, conftest or the
ties file is in the diff: it is the code HEAD's verdict passed.

**What runs** (`selection`), with the fast tier's own marker selection, serially, every file once:

1. **the guards** (`GUARDS`): the declarations' pins, the seed guard, the identity tokens, the trace and git scans, the
   heavy-marker and records-marker guards, the licence check's test, vendor integrity, the declaration lint, the draft
   ties' own check, and every `tests/test_reader*.py` (the reader);
2. **the preflight's targets** (`scripts/hook_preflight.py`: its declared list and every whole-tree seed-block scan,
   `nowhere_else`), so every check the full tier runs first runs here too;
3. **each staged draft's declared tests** (`TIES`) and **each staged test**;
4. **every test module that can read what changed** (`readers`): a module whose reach -- itself, the tests/ helpers it
   imports and the package code it uses, transitively (`scripts/records_scan.reach`) -- holds, in any file's code
   (`code_text`: comments and docstrings set aside, a mention in prose reads nothing; a string constant counts, even a
   citation), a staged draft's file name, a staged test's module name, or a pattern that reads drafts generally
   (`GENERIC`: a `DRAFT_` prefix built into a glob, a format or a constant; a glob, listing or walk of prereg/ whose
   pattern can match a `DRAFT_` name -- starting `*`, `?`, `[` or `D`). A glob whose name starts with a literal family
   id (`F-*.md`, `RD-*.md`) or a format field (`extended/reader.py`'s `prereg/{s}_*.md`, `s` an F- or RD-id checked by
   `F_ID`) cannot match a draft and is not generic; a format field filled with a draft's name from code is caught by
   that code's own mention of the name.

**What it cannot see**, said, not hidden: a test that reads a draft through a path built from data. Its failure would
show at the next full fast tier -- every code commit runs it, and a branch holding a draft-tier commit runs the full
fast tier at its merge (`scripts/check_verdicts.py --merge-gate`: a `tier=draft` verdict is never a full one).

Exit: pytest's own for `--run`; 4 when the arguments are not drafts and tests or a declared file is missing (the hook
refuses the commit then). Light: the standard library and records_scan only; `--list` runs nothing.
"""
from __future__ import annotations

import argparse
import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

#: the declared ties: `<prereg/DRAFT_*.md> TAB <tests/test_*.py>` a line, `#` lines comments (read by the hook from HEAD)
TIES = "tests/draft_ties.txt"
#: the guard tests every draft-tier run holds (the brief's list: declarations, seed guard, block scans, reader, vendor
#: integrity, the licence check -- and the guards a changed test file could break)
GUARDS = ("tests/test_declarations_fixed.py", "tests/test_seed_derivation_guard.py", "tests/test_identity_tokens.py",
          "tests/test_trace_check.py", "tests/test_git_scan.py", "tests/test_heavy_marker_guard.py",
          "tests/test_heavy_guard.py", "tests/test_records_marker.py", "tests/test_results_no_price_levels.py",
          "tests/test_vendor_integrity.py", "tests/test_decl_lint.py", "tests/test_draft_ties.py")
#: the reader's tests, by pattern (every one of them)
READER_GLOB = "test_reader*.py"
DRAFT_RE = re.compile(r"^prereg/DRAFT_[A-Za-z0-9._-]+\.md$")
TEST_RE = re.compile(r"^tests/test_[A-Za-z0-9_]+\.py$")
#: text that reads drafts in general, not one by name: a DRAFT_ prefix in a glob, a format or a bare constant; a glob
#: over prereg/
GENERIC = re.compile("|".join((
    r"DRAFT_\*", r"DRAFT_\{", r"DRAFT_[\"']",                              # a DRAFT_ glob, format or bare prefix
    r"prereg/\*",                                                          # a path pattern over every prereg/ file
    r"[\"']prereg[\"']\s*\)\s*\.\s*r?glob\s*\(\s*f?[\"'][*D?\[]",          # (ROOT / "prereg").glob("*...")
    r"PREREG\w*\s*\)?\s*\.\s*r?glob\s*\(\s*f?[\"'][*D?\[]",                # PREREG.glob("*...")
    r"[\"']prereg[\"']\s*\)\s*\.\s*iterdir", r"PREREG\w*\s*\)?\s*\.\s*iterdir",
    r"listdir\s*\([^)]*prereg",
)))
PYTEST = ("-m", "pytest", "-o", "addopts=", "-q", "-rfE", "-p", "no:cacheprovider")
EXIT_BAD_ARGS = 4


class Refused(RuntimeError):
    """The arguments are not a draft-tier commit's paths, or a declared file is missing."""


def read_ties(text: str) -> list[tuple[str, str]]:
    """The (draft, test) pairs of a ties file's text; a malformed line is refused."""
    out = []
    for n, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 2 or not DRAFT_RE.match(parts[0]) or not TEST_RE.match(parts[1]):
            raise Refused(f"{TIES} line {n} is not `<prereg/DRAFT_<name>.md> TAB <tests/test_<name>.py>`: {raw!r}")
        out.append((parts[0], parts[1]))
    return out


def ties(root: Path = ROOT) -> list[tuple[str, str]]:
    p = Path(root) / TIES
    if not p.is_file():
        raise Refused(f"no {TIES} in the tree")
    return read_ties(p.read_text(encoding="utf-8"))


def split_paths(paths: list[str]) -> tuple[list[str], list[str]]:
    """(the drafts, the tests) of the staged paths; anything else is refused (the hook's own rule, held again)."""
    drafts, tests = [], []
    for p in paths:
        if DRAFT_RE.match(p):
            drafts.append(p)
        elif TEST_RE.match(p):
            tests.append(p)
        else:
            raise Refused(f"{p} is neither a prereg/DRAFT_<name>.md declaration nor a tests/test_<name>.py file")
    if not drafts:
        raise Refused("no draft declaration among the paths")
    return drafts, tests


def tie_problems(drafts: list[str], tests: list[str], pairs: list[tuple[str, str]]) -> list[str]:
    """Why the staged paths are not tied (the hook's rule): a draft with no declared test, a test not declared for a
    staged draft."""
    out = [f"{d} has no declared test in {TIES}" for d in drafts if not any(pd == d for pd, _ in pairs)]
    out += [f"{t} is not a declared test of a staged draft" for t in tests
            if not any(pd in drafts and pt == t for pd, pt in pairs)]
    return out


def code_text(src: str) -> str:
    """A module's code without its comments and docstrings (a mention in prose reads nothing); the whole text when it
    does not parse or tokenize (conservative)."""
    try:
        tree = ast.parse(src)
        docs = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = getattr(node, "body", [])
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)                         and isinstance(body[0].value.value, str):
                    docs.add((body[0].value.lineno, body[0].value.col_offset))
        toks = [tk for tk in tokenize.generate_tokens(io.StringIO(src).readline)
                if tk.type != tokenize.COMMENT and not (tk.type == tokenize.STRING and tk.start in docs)]
        return tokenize.untokenize(toks)
    except (SyntaxError, ValueError, tokenize.TokenError, IndentationError):
        return src


def _text(path: Path, cache: dict[Path, str]) -> str:
    if path not in cache:
        try:
            src = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            src = ""
        cache[path] = code_text(src) if path.suffix == ".py" else src
    return cache[path]


def readers(drafts: list[str], tests: list[str], root: Path = ROOT) -> list[str]:
    """Every tests/test_*.py whose reach holds a staged draft's file name, a staged test's module name or a GENERIC
    draft pattern, in name order."""
    import records_scan as R

    root = Path(root)
    tokens = [Path(d).name for d in drafts] + [Path(t).stem for t in tests]
    cache: dict[Path, str] = {}
    hit: dict[str, bool] = {}
    out = []
    with R._memo():                                     # each file's imports and reach worked out once
        for mod in sorted((root / "tests").glob("test_*.py")):
            for rel in R.reach(mod):
                if rel not in hit:
                    text = _text(root / rel, cache)
                    hit[rel] = any(tok in text for tok in tokens) or bool(GENERIC.search(text))
                if hit[rel]:
                    out.append(f"tests/{mod.name}")
                    break
    return out


def selection(paths: list[str], root: Path = ROOT) -> list[str]:
    """The test files a draft-tier commit of `paths` runs, each once: the guards, the preflight's targets, the drafts'
    declared tests, the staged tests, the readers. Refused when a path is not a draft or a test, a tie is missing, or a
    file named is not in the tree."""
    import hook_preflight as HP

    root = Path(root)
    drafts, tests = split_paths(paths)
    pairs = ties(root)
    bad = tie_problems(drafts, tests, pairs)
    if bad:
        raise Refused("; ".join(bad))
    want: list[str] = []
    want += list(GUARDS)
    want += [f"tests/{p.name}" for p in sorted((root / "tests").glob(READER_GLOB))]
    try:
        want += HP.targets(root)
    except HP.PreflightMissing as e:
        raise Refused(str(e)) from e
    want += [t for d, t in pairs if d in drafts]
    want += tests
    want += readers(drafts, tests, root)
    out: list[str] = []
    seen_files: set[str] = set()
    for t in want:
        rel = t.split("::", 1)[0]
        if not (root / rel).is_file():
            raise Refused(f"{rel} is named by the draft tier but is not in the tree")
        if "::" in t:
            continue                                    # a node of a file: the whole file runs (below or added here)
        if rel not in seen_files:
            seen_files.add(rel)
            out.append(rel)
    for t in want:                                      # a declared node whose file is not otherwise selected
        rel = t.split("::", 1)[0]
        if "::" in t and rel not in seen_files and t not in out:
            out.append(t)
    return out


def run(paths: list[str], marker: str, root: Path = ROOT, python: str = sys.executable) -> int:
    try:
        files = selection(paths, root)
    except Refused as e:
        print(f"draft_tier: REFUSED -- {e}", flush=True)
        return EXIT_BAD_ARGS
    print(f"draft_tier: {len(files)} test files for {len(paths)} staged path(s), -m \"{marker}\": "
          + " ".join(files), flush=True)
    return subprocess.run([python, *PYTEST, "-m", marker, *files], cwd=root).returncode


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+", help="the staged drafts and tests")
    ap.add_argument("-m", dest="marker", default="not slow and not heavy", help="the fast tier's marker selection")
    ap.add_argument("--root", default=str(ROOT))
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="print the selection and exit")
    g.add_argument("--run", action="store_true", help="run the selection (the hook's call)")
    a = ap.parse_args(argv)
    if a.list:
        try:
            print("\n".join(selection(a.paths, Path(a.root))))
        except Refused as e:
            print(f"draft_tier: REFUSED -- {e}", file=sys.stderr)
            return EXIT_BAD_ARGS
        return 0
    return run(a.paths, a.marker, Path(a.root))


if __name__ == "__main__":
    raise SystemExit(main())

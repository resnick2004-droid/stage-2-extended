"""The commit's test scope (Q-236, E-326; the import graph reused from Q-209's selector, wt/wt-report a3a5b84).

    python scripts/fasttier_select.py --hook --out <file> [--index <index>] [--tree <tree>]   # the pre-commit's call
    python scripts/fasttier_select.py --explain                                             # what a commit would run
    python scripts/fasttier_select.py collect --trace <dir> --tree <tree>                   # a full tier's records set

**E-329 (the adoption): the hook never runs this selector on master** -- every master commit and merge runs the full
fast tier (T2), exactly as before Q-236, and no full tier is traced (T0, the records tier, is off: Q-236's run 1 found
the measured records set held 98.8 % of the tier's test time). What follows describes T0 as built and measured; it is
kept as the study's code, UNREACHABLE from the hook: master's T0 branch of `decide`, master's `pick_base` and the
same-root rule of `load_set` (the hook does not call the selector on master), and -- since no records set is written
any more -- the worker's T0, T1's records-set addition, `collect`, `read_trace`, `records_set`, `SETS_DIR`,
`extended/records_trace.py` with its site folder, and conftest.py's plugin line (inert without S2X_RECORDS_TRACE).
`scripts/records_scope.py` (the static scan) is a study tool too. Live: T1 on wt/* and every fallback to T2.

Every tier runs the same `-m "not slow and not heavy"` selection; only the test files differ. The hook's vendor
integrity, licence check and preflight (scripts/hook_preflight.py) run unchanged before any of them, on every commit.

* **T2, the full fast tier**: every commit on `master` that is not records only -- a code commit, and every merge
  (`scripts/pre-merge-commit` runs this hook for a merge on master); every FALLBACK path (below); any other branch, a
  detached HEAD, a pick, revert or rebase, a selector error; a T1 whose selection is most of the tier (FULL_FRACTION).
  The full tier is traced (`extended/records_trace.py`) and the test files that read a record are kept for its tree
  (`collect`).
* **T0, records and documents only** (`is_record`: the four record files, Markdown under `docs/` and `prereg/`): the
  test files a TRACED full tier of the BASE tree observed reading a record (its records set, `collect`), plus ALWAYS.
  On master the base must be a tree the full tier passed and traced in this same work tree; no such base, or any path
  outside the records -- in the commit, unstaged or untracked -- is T2.
* **T1, a worker's commit** (branch `wt/*`): the test files the change reaches through the import graph below (and the
  base's records set when records changed too), every changed test file, plus ALWAYS. The full tier runs at master.

**The BASE** is a tree with a full fast-tier verdict (a verdict line whose pass line has no `tier=`,
`<git-common-dir>/fasttier-verdicts.log`) among the commit's ancestors: on master the first on HEAD's first-parent line
passed in this work tree (the red team's F1 on Q-209: a records commit stands on a fully tested tree, never on an
untested merge, pick or amend); on a worker branch the one of the nearest FULL_CANDIDATES (HEAD's ancestors,
MERGE_HEAD's too) whose difference from the commit is smallest. The CHANGE is every path that differs between the base
and the commit's index tree, plus every unstaged or untracked (not ignored) path of the work tree the tests run on.

**ALWAYS**: the always-on integrity guards beside the preflight's own (E-326): declarations fixed, the trace check, the
git scan, the seed guard, the identity tokens, every reader test, the heavy-marker and heavy guards, vendor integrity,
the licence scan of results. The preflight's own whole files are not run twice (they passed moments before, on this
tree, and the hook's index check holds the tree fixed).

**The graph** (Q-209's, static; where it cannot tell, it selects). Every Python file under tests/, extended/, scripts/
and identity/ (and the root) is parsed for three kinds of edge: imports (`import a.b`, `from a import b`, relative
imports, `importlib.import_module("x")`, bare names as the suite's sys.path inserts make them); names (a string literal,
`/` chains and `Path(...)` included, holding a file's path or its file name as a path component, or its dotted module
name); listings (`glob`, `rglob`, `iterdir`, `os.listdir/scandir/walk`, `fnmatch`), each bound to its folder and
pattern. A walk it cannot bound (`rglob("*")` of an unknown folder, `git ls-files`, and -- the red team's F2 on Q-209 --
`git grep` and every `extended.git_scan` scan) makes the source WIDE: it sees every file, unless WALK_SCOPES bounds it.
A changed file's direct readers (names, listings) are reached first; behaviour then spreads to importers and to the
runners of a reached Python file. **What it does not see**: a module loaded by a name built only from variables, a path
built only from variables with no constant part, a dependency through a non-Python subprocess other than git. A T1
commit can therefore pass with such a test broken; the full tier at the merge on master catches it, and every
route that would move master without that full tier is refused by the reference-transaction hook (E-329 B2)
(tests/test_fasttier_select.py plants one).

**FALLBACK to T2**: a changed conftest.py, pyproject.toml, .gitattributes, pytest config, a git hook or the installer,
scripts/hooks/**, any fasttier_* file, the preflight, the records trace, vendor/, .claude settings; a path outside the
folders the graph places; a Python file that does not parse; a test helper no test reaches; a file under config/,
prereg/, identity/, results/ or data/ that no source names, imports or lists; any error of the selector.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent

#: the records (Q-236's brief): these four files, and Markdown under RECORD_DIRS
RECORD_FILES = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md")
RECORD_DIRS = ("docs/", "prereg/")

#: E-326's always-on integrity guards, run by every scoped tier (T0, T1) beside the preflight's own
ALWAYS = ("tests/test_vendor_integrity.py", "tests/test_declarations_fixed.py", "tests/test_seed_derivation_guard.py",
          "tests/test_identity_tokens.py", "tests/test_trace_check.py", "tests/test_git_scan.py",
          "tests/test_reader*.py", "tests/test_heavy_marker_guard.py", "tests/test_heavy_guard.py",
          "tests/test_results_no_price_levels.py")
#: a changed path matching any of these runs the full fast tier
FALLBACK_GLOBS = ("conftest.py", "*/conftest.py", "pyproject.toml", ".gitattributes", "pytest.ini", "tox.ini",
                  "setup.cfg", "scripts/pre-commit", "scripts/commit-msg", "scripts/post-commit",
                  "scripts/pre-merge-commit", "scripts/reference-transaction", "scripts/install_hooks.py",
                  "scripts/check_verdicts.py", "scripts/hooks/*", "*fasttier_*",
                  "scripts/hook_preflight.py", "extended/records_trace*", "vendor/*", ".claude/settings*.json")
#: a changed file under one of these that no source names, imports or lists runs the full fast tier
NAMED_OR_FULL = ("config/", "prereg/", "identity/", "results/", "data/")
#: a changed path in a folder outside these (and outside the records) runs the full fast tier
PLACED = ("tests/", "extended/", "scripts/", "identity/", "config/", "results/", "data/", "docs/", "prereg/")
SOURCE_DIRS = ("tests", "extended", "scripts", "identity")
BARE_DIRS = ("scripts", "tests", "identity", "scripts/hooks", "")
#: a T1 selecting more than this share of the tier's test files runs the full (parallel) tier instead
FULL_FRACTION = 0.6
#: the verdict log, and the mark a scoped verdict's pass line begins with (a full verdict's has none)
LOG_NAME = "fasttier-verdicts.log"
TIER_MARK = "tier="
#: where a traced full tier's records sets are kept, one file per tree (<git-common-dir>/records-sets/<tree>.json)
SETS_DIR = "records-sets"
#: how far back a base is looked for, and how many full trees a worker's commit compares
BASE_DEPTH = 400
FULL_CANDIDATES = 5
#: set by scripts/pre-merge-commit (git writes MERGE_HEAD only after that hook runs)
ENV_MERGE = "S2X_MERGE_COMMIT"
BRANCH_MASTER = "master"
BRANCH_WORKER = "wt/"
_HEX = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")

#: the walks the graph cannot bound from literals (rule 3), bounded by hand: a wide source listed here depends only on
#: the files matching its patterns (fnmatch on the repository path; `*` crosses folders). Every other wide non-test
#: source is listed in WALK_UNSCOPED with why, and depends on every file (tests/test_fasttier_select.py holds both).
WALK_SCOPES = {
    "extended/price_levels.py": ("*.csv", "*.tsv"),     # git ls-files of the index: the licence check's CSVs
    "scripts/vendor_stage2.py": ("vendor/*",),           # rglob of vendor/stage2 and its data folders
    "scripts/q126_calibrate.py": (),                     # rglob of a temporary folder it made itself
    "scripts/q108_calibrate.py": ("*.py",),              # git ls-files -- *.py: its provenance of every Python file
    "scripts/fasttier_select.py": ("*.py",),             # this graph: every Python file of the source folders
    "scripts/run_clean.py": (),                          # glob of a --supply pattern: inputs outside this tree
    "extended/survey.py": ("*.py",),                     # ls-files --error-unmatch of a bound module's own files
}
WALK_UNSCOPED = {
    "scripts/rd01_reading.py": "git ls-files of each covered folder, named by a wait's declaration",
    "tests/pp_run_check.py": "git ls-files of each wait's covered paths",
    "scripts/decl_lint.py": "git ls-files / ls-tree of the whole tree and git grep of the seed block",
    "scripts/mac_agent.py": "git ls-files of an index it builds",
    "scripts/records_scope.py": "Q-236's static records scan: every source and data file of the source folders",
    "tests/h4_merge_cases.py": "git grep of a synthetic repository's tree",
}
LIST_METHODS = ("iterdir", "glob", "rglob")                  # path.<m>(pattern): the receiver is the folder
MATCH_FUNCS = ("fnmatch", "fnmatchcase", "filter")             # fnmatch.<f>(name, pattern)
GLOB_CHARS = set("*?[")


@dataclass
class Source:
    rel: str
    imports: set[str] = field(default_factory=set)      # repository files it imports (resolved)
    literals: list[tuple[str, ...]] = field(default_factory=list)   # path-like literals, as components
    raw: set[str] = field(default_factory=set)          # every string literal, normalised
    #: its folder listings: (the folder's constant components or None if unknown, the pattern or None, recursive)
    listings: list = field(default_factory=list)
    wide: bool = False                                   # a walk whose folder and pattern bound nothing
    error: str | None = None


@dataclass
class Decision:
    tier: str
    reason: str
    tests: list[str] = field(default_factory=list)


class SelectionError(RuntimeError):
    pass


# ------------------------------------------------------------------------------------------------ paths

def _norm(s: str) -> str:
    s = s.replace("\\", "/")
    while s.startswith("./"):
        s = s[2:]
    return s


def _comps(s: str) -> tuple[str, ...]:
    return tuple(c for c in _norm(s).split("/") if c and c != ".")


def is_record(path: str) -> bool:
    """A record (Q-236): one of the four record files, or a Markdown file under docs/ or prereg/ (a `.py`, `.json`,
    `.txt` there is code or data: the red team's F2 on Q-209)."""
    p = _norm(path)
    return p in RECORD_FILES or (p.startswith(RECORD_DIRS) and p.endswith(".md"))


def fallback_reason(path: str) -> str | None:
    p = _norm(path)
    for g in FALLBACK_GLOBS:
        if fnmatch.fnmatchcase(p, g):
            return f"{p} matches {g}"
    return None


def is_test_file(rel: str) -> bool:
    p = PurePosixPath(_norm(rel))
    return p.parts[:1] == ("tests",) and p.name.startswith("test_") and p.suffix == ".py"


def module_names(rel: str) -> set[str]:
    """The names a Python file is imported or run under: dotted from the root, and its bare stem."""
    p = PurePosixPath(_norm(rel))
    if p.suffix != ".py":
        return set()
    parts = list(p.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    names = {".".join(parts)} if parts else set()
    if parts:
        names.add(parts[-1])
    return names


# ------------------------------------------------------------------------------------------------ parsing

def _joined(node: ast.AST) -> str | None:
    """The string a `/` chain, `Path(...)` or `os.path.join(...)` of string constants spells, constants only."""
    parts: list[str] = []

    def walk(n) -> bool:
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            parts.append(n.value)
            return True
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            left = walk(n.left)
            right = walk(n.right)
            return left or right
        return False

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        walk(node)
    elif isinstance(node, ast.Call):
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in ("Path", "PurePath", "PurePosixPath", "join"):
            parts = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
    return "/".join(p.strip("/") for p in parts if p.strip("/")) if len(parts) >= 2 else None


def _resolve(name: str, src_rel: str, exists) -> set[str]:
    """The repository files `import name` (seen from `src_rel`) may load, packages' __init__ files included."""
    out: set[str] = set()
    parts = name.split(".")
    for k in range(1, len(parts) + 1):                    # a.b.c loads a/__init__, a/b/__init__, a/b/c
        stem = "/".join(parts[:k])
        for cand in (f"{stem}.py", f"{stem}/__init__.py"):
            if exists(cand):
                out.add(cand)
    if len(parts) == 1:                                   # a bare name: the suite's sys.path inserts
        here = str(PurePosixPath(src_rel).parent)
        for d in (*BARE_DIRS, here):
            d = "" if d in ("", ".") else d.rstrip("/") + "/"
            for cand in (f"{d}{name}.py", f"{d}{name}/__init__.py"):
                if exists(cand):
                    out.add(cand)
    return out


def _pattern(node) -> str | None:
    """A glob pattern from a string constant, or an f-string with each formatted part read as `*`."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return _norm(node.value)
    if isinstance(node, ast.JoinedStr):
        return _norm("".join(v.value if isinstance(v, ast.Constant) else "*" for v in node.values))
    return None


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""


def _folder(node) -> tuple[str, ...] | None:
    """A folder's constant components: a string, a `/` chain (its constant parts), Path("a", "b"); else None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return _comps(node.value) or None
    parts: list[str] = []

    def walk(n) -> None:
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            parts.extend(_comps(n.value))
        elif isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            walk(n.left)
            walk(n.right)

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        walk(node)
    elif isinstance(node, ast.Call) and _call_name(node) in ("Path", "PurePath", "PurePosixPath", "join"):
        for a in node.args:
            walk(a)
    return tuple(parts) or None


def _listing(node: ast.Call):
    """(folder, pattern, recursive) when the call lists a folder or matches names against a pattern, else None.
    `walk` is a directory walk only as os.walk or Path.walk() (W.walk is the engine's walker, ast.walk a syntax
    tree's)."""
    f = node.func
    name = _call_name(node)
    owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else None
    first = node.args[0] if node.args else None
    if owner == "os" and name in ("listdir", "scandir", "walk"):
        return (_folder(first) if first is not None else None, None, name == "walk")
    if owner == "glob" and name in ("glob", "iglob"):
        return (None, _pattern(first) if first is not None else None, True)
    if owner == "fnmatch" and name in MATCH_FUNCS:            # a name match, not a walk: only a constant pattern
        pattern = _pattern(node.args[1]) if len(node.args) > 1 else None
        return (None, pattern, False) if pattern else None
    if isinstance(f, ast.Attribute) and name in LIST_METHODS and owner not in ("ast", "os", "glob", "fnmatch"):
        return (_folder(f.value), _pattern(first) if first is not None else None, name == "rglob")
    if isinstance(f, ast.Attribute) and name == "walk" and not node.args and not node.keywords and owner not in (
            "ast", "os"):
        return (_folder(f.value), None, True)                # Path.walk()
    return None


#: extended/git_scan.py's scans (the red team's F2 on Q-209): each sees the whole tree or every ref
GIT_SCANS = ("grep_refs", "route_scans")


def _git_grep(elts) -> bool:
    """An argv (a list, a tuple, a call's arguments) holding "git" and "grep" as constants: a whole-tree grep. A call
    of git_scan.run / git_scan.git with "grep" among its arguments is one too."""
    words = {e.value for e in elts if isinstance(e, ast.Constant) and isinstance(e.value, str)}
    return "grep" in words and ("git" in words or any(isinstance(e, ast.List) for e in elts)) or (
        "grep" in words and any(w.endswith("git") or w.endswith("git.exe") for w in words))


def parse_source(root: Path, rel: str, exists) -> Source:
    s = Source(rel)
    try:
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(text, filename=rel)
    except (OSError, SyntaxError, ValueError) as e:
        s.error = f"{type(e).__name__}: {e}"
        return s
    pkg = list(PurePosixPath(rel).parent.parts)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                s.imports |= _resolve(a.name, rel, exists)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                mod = ".".join([*base, *(node.module.split(".") if node.module else [])])
            else:
                mod = node.module or ""
            if mod:
                s.imports |= _resolve(mod, rel, exists)
            for a in node.names:
                if mod:
                    s.imports |= _resolve(f"{mod}.{a.name}", rel, exists)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            v = _norm(node.value)
            s.raw.add(v)
            if v == "ls-files":                             # git ls-files: the whole tree
                s.wide = True
        elif isinstance(node, (ast.List, ast.Tuple)) and _git_grep(node.elts):
            s.wide = True                                   # F2: `git grep` sees every tracked or untracked file
        elif isinstance(node, (ast.BinOp, ast.Call)):
            j = _joined(node)
            if j:
                s.raw.add(_norm(j))
            if isinstance(node, ast.Call):
                if _call_name(node) in GIT_SCANS or _git_grep(node.args):
                    s.wide = True                           # F2: extended.git_scan's run / git / grep_refs, a grep
                if _call_name(node) in ("import_module", "__import__") and node.args and isinstance(
                        node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    s.imports |= _resolve(node.args[0].value, rel, exists)
                listing = _listing(node)
                if listing is not None:
                    folder, pattern, recursive = listing
                    s.listings.append(listing)
                    if folder is None and recursive and pattern in (None, "*", "**", "**/*"):
                        s.wide = True                       # a recursive walk of an unknown folder, of everything
    s.literals = [c for c in (_comps(v) for v in s.raw) if c]
    return s


# ------------------------------------------------------------------------------------------------ the graph

def _contiguous(needle: tuple[str, ...], hay: tuple[str, ...]) -> bool:
    n = len(needle)
    return n > 0 and any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


def names_file(src: Source, path: str) -> bool:
    """Whether `src` names `path` (rule 2): a literal holding its path or its file name as a path component, or its
    dotted module name (`-m extended.x`). A bare stem is not a name here (`import x` and `import_module("x")` are
    import edges); as a bare literal it is a word ("status"), and reading it as the file selected most of the tier."""
    f = _comps(path)
    if not f:
        return False
    for lit in src.literals:
        if _contiguous(f, lit) or f[-1] in lit:
            return True
    mods = module_names(path)
    return bool({m for m in mods if "." in m} & src.raw)


def lists_file(src: Source, path: str) -> bool:
    """Whether one of `src`'s folder listings can see `path`: its folder occurs among the path's folders and the rest
    matches its pattern; with no folder known, the pattern matches the path; with neither, a literal of the source is
    one of the path's folders (the loose rule). A source in WALK_SCOPES sees exactly its declared patterns."""
    scope = WALK_SCOPES.get(src.rel)
    if scope is not None:
        return any(fnmatch.fnmatchcase(path, pat) for pat in scope)
    if src.wide:
        return True
    f = _comps(path)
    joined = "/".join(f)
    for folder, pattern, recursive in src.listings:
        if folder:
            for i in range(len(f) - len(folder)):
                if f[i:i + len(folder)] != folder:
                    continue
                rest = f[i + len(folder):]
                pat = pattern or "*"
                last = _comps(pat)[-1] if _comps(pat) else "*"
                if (recursive or "/" in pat or len(rest) == 1) and (
                        fnmatch.fnmatchcase("/".join(rest), pat) or fnmatch.fnmatchcase(rest[-1], last)):
                    return True
        elif pattern:
            if fnmatch.fnmatchcase(joined, pattern) or fnmatch.fnmatchcase(joined, "*/" + pattern):
                return True
        else:
            for lit in src.literals:
                if any(lit == f[:k] for k in range(1, len(f))):
                    return True
    return False


class Graph:
    def __init__(self, root: Path, extra_paths: set[str] = frozenset()):
        self.root = root
        files = set()
        for d in SOURCE_DIRS:
            base = root / d
            if base.is_dir():
                files |= {p.relative_to(root).as_posix() for p in base.rglob("*.py")}
        files |= {p.name for p in root.glob("*.py")}
        self.files = files
        known = files | {_norm(p) for p in extra_paths}

        def exists(rel: str) -> bool:
            return rel in known or (root / rel).is_file()

        self.sources = {rel: parse_source(root, rel, exists) for rel in sorted(files)}
        self.tests = sorted(r for r in files if is_test_file(r))

    def affected(self, changed: list[str]) -> set[str]:
        """Every source whose behaviour a change can alter, the changed sources themselves included.

        A file's bytes differ only if it is changed, so a source that *names* or *walks into* a file depends on it only
        when that file is changed. Behaviour propagates further only as code runs: through an import of an affected
        file, or through a name of an affected Python file (a script run as a subprocess, a module loaded by path)."""
        hit = {_norm(c) for c in changed}
        out = {r for r in hit if r in self.sources}
        for rel, s in self.sources.items():               # the direct readers of the changed bytes
            if rel not in out and any(names_file(s, p) or lists_file(s, p) for p in hit):
                out.add(rel)
        frontier = set(out)
        while frontier:                                   # what runs them: importers, and runners of a named script
            new = set()
            py = {f for f in frontier if f.endswith(".py")}
            for rel, s in self.sources.items():
                if rel in out:
                    continue
                if s.imports & frontier or any(names_file(s, f) for f in py):
                    new.add(rel)
            out |= new
            frontier = new
        return out


# ------------------------------------------------------------------------------------------------ the decision

def _expand(root: Path, patterns: tuple[str, ...]) -> list[str]:
    out = []
    for p in patterns:
        out += sorted(x.relative_to(root).as_posix() for x in root.glob(p)) if GLOB_CHARS & set(p) else (
            [p] if (root / p).is_file() else [])
    return out


def all_tests(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in (Path(root) / "tests").rglob("test_*.py")}


def preflight_files(root: Path) -> set[str]:
    """The whole test files the hook's preflight ran on this tree (scripts/hook_preflight.py's targets); none when the
    tree has no preflight or its list cannot be read (then ALWAYS runs them all again)."""
    sys.path.insert(0, str(Path(root) / "scripts"))
    try:
        import importlib
        hp = importlib.import_module("hook_preflight")
        return {t for t in hp.targets(Path(root)) if "::" not in t}
    except Exception:                                       # noqa: BLE001 -- nothing subtracted
        return set()
    finally:
        sys.path.pop(0)


_GRAPH_CACHE: dict = {}


def _graph(root: Path, extra: set[str]) -> "Graph":
    """One Graph per (root, changed paths) in a process."""
    key = (str(root), frozenset(extra))
    if key not in _GRAPH_CACHE:
        _GRAPH_CACHE.clear()
        _GRAPH_CACHE[key] = Graph(root, extra)
    return _GRAPH_CACHE[key]


def decide(changed: list[str], *, kind: str, merging: bool = False, root: Path = ROOT,
           records_set: list[str] | None = None, skip: set[str] = frozenset()) -> Decision:
    """The tier from the change (paths relative to the tree), the branch's kind ("master", "worker", "other"), whether
    a merge is being concluded, and the base's records set (None when there is none). `skip`: whole test files the
    preflight already ran on this tree (left out of the guards, never out of a selection)."""
    root = Path(root)
    changed = sorted({_norm(c) for c in changed if c.strip()})
    if kind not in ("master", "worker"):
        return Decision("T2", f"not master or a {BRANCH_WORKER}* branch: the full fast tier")
    if merging and kind == "master":
        return Decision("T2", "a merge on master: the full fast tier")
    records = bool(changed) and all(is_record(c) for c in changed)
    guards = set(_expand(root, ALWAYS)) - set(skip)
    present = all_tests(root)
    if kind == "master":
        if not changed:
            return Decision("T2", "no change from a fully tested tree: the full fast tier")
        if not records:
            first = next(c for c in changed if not is_record(c))
            return Decision("T2", f"a change on master outside the records ({first}): the full fast tier")
        if records_set is None:
            return Decision("T2", "records only, but the base has no traced records set: the full fast tier")
        tests = (set(records_set) & present) | guards
        return Decision("T0", f"records only ({len(changed)} path(s)): the base's traced records set and the guards, "
                              f"{len(tests)} test file(s)", sorted(tests))
    # a worker's commit
    for c in changed:
        why = fallback_reason(c)
        if why:
            return Decision("T2", f"fallback: {why}")
        if not is_record(c) and "/" in c and not c.startswith(PLACED):
            return Decision("T2", f"fallback: {c} lies outside the folders the graph places")
        if not is_record(c) and "/" not in c and not c.endswith(".md"):
            return Decision("T2", f"fallback: {c}, a file at the root the graph cannot place")
    if not changed:
        return Decision("T1", "no change from a fully tested tree: the always-on guards", sorted(guards))
    if records and records_set is not None:
        tests = (set(records_set) & present) | guards
        return Decision("T0", f"records only ({len(changed)} path(s)): the base's traced records set and the guards, "
                              f"{len(tests)} test file(s)", sorted(tests))
    graph = _graph(root, set(changed))
    for c in changed:
        if c in graph.sources and graph.sources[c].error:
            return Decision("T2", f"fallback: {c} does not parse ({graph.sources[c].error})")
    hit = graph.affected(changed)
    tests = {r for r in hit if is_test_file(r)} | {c for c in changed if is_test_file(c) and (root / c).is_file()}
    for c in changed:
        p = PurePosixPath(c)
        if p.parts[:1] == ("tests",) and p.suffix == ".py" and not is_test_file(c) and (root / c).is_file():
            if not {r for r in graph.affected([c]) if is_test_file(r)}:
                return Decision("T2", f"fallback: {c} is a test helper no test reaches (the graph cannot place it)")
        if not is_record(c) and any(c.startswith(d) for d in NAMED_OR_FULL) and (root / c).exists() and not any(
                names_file(s, c) or lists_file(s, c) or c in s.imports for s in graph.sources.values()):
            return Decision("T2", f"fallback: {c} is named by no source (the graph cannot place it)")
    if any(is_record(c) for c in changed) and records_set is not None:
        tests |= set(records_set) & present
    tests |= guards
    if graph.tests and len(tests) > FULL_FRACTION * len(graph.tests):
        return Decision("T2", f"the selection is {len(tests)} of {len(graph.tests)} test files (over "
                              f"{FULL_FRACTION:.0%}): the full, parallel fast tier")
    return Decision("T1", f"a worker's commit ({len(changed)} changed path(s)): {len(tests)} of {len(graph.tests)} "
                          f"test file(s)", sorted(tests))


# ------------------------------------------------------------------------------------------------ the verdicts, the base

def _git(root: Path, *args: str, index: str | None = None) -> str:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    if index:
        env["GIT_INDEX_FILE"] = index
    p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120, env=env)
    if p.returncode != 0:
        raise SelectionError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout


def _same(p: str) -> str:
    return os.path.normcase(os.path.normpath(str(p).replace("\\", "/")))


def full_verdicts(log: Path) -> dict[str, set[str]]:
    """{tree: the work trees it passed the FULL fast tier in}: verdict lines (`<tree>\\t<time>\\t<tree path>\\t<pass
    line>`) whose pass line does not begin with TIER_MARK (a scoped verdict's does); NO VERDICT lines are not verdicts."""
    out: dict[str, set[str]] = {}
    if not Path(log).is_file():
        return out
    for line in Path(log).read_text(encoding="utf-8", errors="replace").splitlines():
        f = line.split("\t")
        if len(f) < 4 or not _HEX.match(f[0]) or f[3].startswith(TIER_MARK):
            continue
        if len(f) >= 5 and f[4].strip() not in ("", f"{TIER_MARK}T2"):
            continue                                       # Q-209's never-merged format: only its T2 was full
        out.setdefault(f[0], set()).add(_same(f[2]))
    return out


def changed_between(root: Path, base: str, tree: str) -> list[str]:
    return [ln for ln in _git(root, "diff-tree", "-r", "--no-renames", "--name-only", base, tree).splitlines()
            if ln.strip()]


def work_tree_extra(root: Path, index: str | None = None) -> list[str]:
    """Paths the tests see that the commit's index does not hold: unstaged changes and untracked, not ignored, files."""
    unstaged = _git(root, "diff", "--name-only", "--no-renames", index=index).splitlines()
    untracked = _git(root, "ls-files", "--others", "--exclude-standard", index=index).splitlines()
    return [p for p in unstaged + untracked if p.strip()]


def pick_base(root: Path, tree: str, kind: str, log: Path, here: str, merging_head: str | None) -> str | None:
    """The base tree (the module's docstring): None when none is found."""
    full = full_verdicts(log)
    if kind == "master":
        mine = {t for t, roots in full.items() if _same(here) in roots}
        if tree in mine:
            return tree
        out = _git(root, "rev-list", "--first-parent", f"--max-count={BASE_DEPTH}", "--format=%T", "HEAD")
        for ln in out.splitlines():
            if not ln.startswith("commit ") and ln.strip() in mine:
                return ln.strip()
        return None
    revs = ["HEAD"] + ([merging_head] if merging_head else [])
    out = _git(root, "rev-list", f"--max-count={BASE_DEPTH}", "--format=%T", *revs)
    cands = [tree] if tree in full else []
    for ln in out.splitlines():
        t = ln.strip()
        if not ln.startswith("commit ") and t in full and t not in cands:
            cands.append(t)
        if len(cands) >= FULL_CANDIDATES:
            break
    if not cands:
        return None
    return min(cands, key=lambda b: (len(changed_between(root, b, tree)), cands.index(b)))


def sets_dir(common: Path) -> Path:
    return Path(common) / SETS_DIR


def load_set(common: Path, base: str, kind: str, here: str) -> list[str] | None:
    """The base's records set; on master only one traced in this same work tree; none if its trace saw a GLOBAL read."""
    p = sets_dir(common) / f"{base}.json"
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict) or rec.get("tree") != base or rec.get("global"):
        return None
    if kind == "master" and _same(rec.get("root", "")) != _same(here):
        return None
    files = rec.get("files")
    return list(files) if isinstance(files, list) else None


# ------------------------------------------------------------------------------------------------ collect: a trace -> a set

def read_trace(folder: Path) -> list[dict]:
    out = []
    for f in sorted(Path(folder).glob("trace-*.jsonl")):
        for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                d = json.loads(ln)
            except ValueError:
                continue
            if isinstance(d, dict) and "owner" in d:
                out.append(d)
    return out


def records_set(hits: list[dict], root: Path) -> tuple[list[str], list[str]]:
    """(the test files, the global reads) from a traced full tier's observations (extended/records_trace.py).

    A test file is in the set when one of its tests, or its collection, observed a record (open, list, stat, git, an
    untraced child), and when it reaches -- by the import graph, as a changed file would (Graph.affected) -- a module of
    this tree that made an observed read (`where`): a value read there and cached serves the tests that reach it
    without a second read. A read made outside any test by this tree's code (a `process:` owner whose `where` is in
    the tree) is GLOBAL: it can reach every test, and the set is marked unusable."""
    root = Path(root)
    files: set[str] = set()
    where: set[str] = set()
    glob_reads: list[str] = []
    for d in hits:
        owner, w = str(d.get("owner", "")), str(d.get("where", "-"))
        if owner.startswith("collect:"):
            f = owner[len("collect:"):]
        elif "::" in owner:
            f = owner.split("::", 1)[0]
        else:
            if w not in ("-", "") and (root / w).is_file():
                glob_reads.append(f"{owner} {d.get('kind')} {d.get('what')} at {w}")
            continue
        if is_test_file(f) and (root / f).is_file():
            files.add(f)
        if w not in ("-", "") and w.endswith(".py") and (root / w).is_file():
            where.add(w)
    if where:
        g = Graph(root)
        files |= {r for r in g.affected(sorted(where)) if is_test_file(r)}
    return sorted(files), glob_reads


def collect(trace: Path, tree: str, root: Path, common: Path) -> Path:
    hits = read_trace(trace)
    files, glob_reads = records_set(hits, root)
    rec = {"tree": tree, "root": str(root), "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "files": files, "observations": len(hits), "global": glob_reads[:20] or None}
    d = sets_dir(common)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{tree}.json"
    tmp = d / f".{tree}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    os.replace(tmp, out)
    return out


# ------------------------------------------------------------------------------------------------ the hook's call

def branch_kind(root: Path) -> tuple[str, str]:
    try:
        b = _git(root, "symbolic-ref", "-q", "--short", "HEAD").strip()
    except SelectionError:
        return "other", "(detached)"
    if b == BRANCH_MASTER:
        return "master", b
    if b.startswith(BRANCH_WORKER):
        return "worker", b
    return "other", b


def hook_decision(root: Path, index: str | None, tree: str | None) -> tuple[Decision, str | None]:
    gitdir = Path(_git(root, "rev-parse", "--absolute-git-dir").strip())
    common = Path(_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    here = _git(root, "rev-parse", "--show-toplevel").strip()
    kind, _ = branch_kind(root)
    tree = tree or _git(root, "write-tree", index=index).strip()
    merging_head = None
    if (gitdir / "MERGE_HEAD").is_file():
        merging_head = (gitdir / "MERGE_HEAD").read_text(encoding="utf-8").split()[0]
    if kind == "master" and os.environ.get(ENV_MERGE):
        return decide([], kind=kind, merging=True, root=root), None     # pre-merge-commit: MERGE_HEAD not yet written
    for marker in ("CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply"):
        if (gitdir / marker).exists():
            return Decision("T2", f"{marker} present: the full fast tier"), None
    if kind == "other":
        return decide([], kind=kind, root=root), None
    if kind == "master" and merging_head:
        return decide([], kind=kind, merging=True, root=root), None
    base = pick_base(root, tree, kind, common / LOG_NAME, here, merging_head)
    if base is None:
        return Decision("T2", f"no tree with a full fast-tier verdict among HEAD's last {BASE_DEPTH} commits"
                              + (" (passed in this work tree)" if kind == "master" else "") + ": the full fast tier"), None
    changed = sorted(set(changed_between(root, base, tree)) | set(work_tree_extra(root, index)))
    rset = load_set(common, base, kind, here)
    return decide(changed, kind=kind, root=root, records_set=rset, skip=preflight_files(root)), base


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("collect", help="a traced full tier's records set, kept for its tree")
    c.add_argument("--trace", type=Path, required=True)
    c.add_argument("--tree", required=True)
    ap.add_argument("--hook", action="store_true", help="print the tier, its reason and its base; write --out")
    ap.add_argument("--explain", action="store_true", help="print the decision and the selected files")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--index", default=None, help="the index the commit records (the hook's GIT_INDEX_FILE)")
    ap.add_argument("--tree", default=None, help="the commit's index tree (the hook's)")
    a = ap.parse_args(argv)
    if a.cmd == "collect":
        try:
            common = Path(_git(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
            out = collect(a.trace, a.tree, ROOT, common)
            rec = json.loads(out.read_text(encoding="utf-8"))
            print(f"records set: {len(rec['files'])} test file(s) from {rec['observations']} observation(s)"
                  + (f"; a GLOBAL read, the set is not used: {rec['global'][0]}" if rec["global"] else "")
                  + f" -> {out}")
            return 0
        except Exception as e:                            # noqa: BLE001 -- no set: later records commits run T2
            print(f"records set NOT kept ({type(e).__name__}: {e}); a records commit on this tree runs the full tier")
            return 1
    base = None
    try:
        d, base = hook_decision(ROOT, a.index or None, a.tree)
    except Exception as e:                                # noqa: BLE001 -- any failure: the full tier, said
        d = Decision("T2", f"fallback: the selector failed ({type(e).__name__}: {e})")
    if d.tier in ("T0", "T1") and not d.tests:
        d = Decision("T2", "the selection is empty: the full fast tier")
    if a.out is not None:
        a.out.write_text("".join(f"{t}\n" for t in d.tests), encoding="utf-8")
    print(d.tier)
    print(d.reason)
    print(base or "-")
    if a.explain:
        for t in d.tests:
            print(f"  {t}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

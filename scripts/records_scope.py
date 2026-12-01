"""Q-236's static records scan (step 1 of the study; the hook does not use it): every test file whose code can name
or reach a record, by reading the sources alone.

    python scripts/records_scope.py targets             # the static records set's test files, one per line
    python scripts/records_scope.py explain [file ...]  # why each file is in it (its reading chain)

A source is a READER (`reads_of`) if it holds, outside a docstring, a whitespace-free string naming a record path (one
of the four record files, a path component `docs` or `prereg`, a Markdown file or glob), walks a tree (`rglob`,
`os.walk`, `scandir`, `listdir`, `iterdir`, a recursive glob), runs git with a subcommand outside GIT_INERT (or one it
cannot see), or names a data file that names a record. A test file is in the set if it, or a source it reaches by
imports (code in strings too), by a `.py` path literal or `-m` module, or by a conftest above it, is a reader; the
vendored tree is scanned for its git commands alone. Conservative by design, and still blind to a path built from
character codes or a name computed at run time -- which is why the hook's records set is MEASURED instead
(extended/records_trace.py, scripts/fasttier_select.py `collect`); Q-236's hand-back compares the two.
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

#: the four record files (CLAUDE.md, the single-writer rule)
RECORD_FILES = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md")
#: the documents: Markdown files under these folders (a `.py`, `.json`, `.txt` there is code or data)
RECORD_DIRS = ("docs/", "prereg/")
#: where the sources scanned live (plus every conftest.py in the tree outside vendor/)
SOURCE_DIRS = ("tests", "scripts", "extended", "identity")
#: git subcommands (and leading options) that read neither the work tree, the index nor the history
GIT_INERT = frozenset({"init", "var", "--exec-path", "--version", "version", "config", "hash-object", "-c", "-C",
                       "help", "clone"})
#: git's commands (porcelain and plumbing) a source may name; the first one in an argv is its subcommand
GIT_COMMANDS = frozenset("""add am annotate apply archive bisect blame branch bundle cat-file check-attr check-ignore
check-ref-format checkout cherry cherry-pick clean clone commit commit-tree config count-objects describe diff
diff-files diff-index diff-tree fetch for-each-ref format-patch fsck gc grep hash-object help init log ls-files
ls-remote ls-tree merge merge-base merge-file merge-tree mktree mv name-rev notes prune pull push read-tree rebase
reflog remote replace reset restore rev-list rev-parse revert rm shortlog show show-ref sparse-checkout stash status
submodule switch symbolic-ref tag update-index update-ref var verify-commit version whatchanged worktree
write-tree""".split())
#: rev-parse arguments that name only a place, not a commit
REV_PARSE_PLACES = frozenset({"rev-parse", "--show-toplevel", "--git-dir", "--git-common-dir", "--absolute-git-dir",
                              "--path-format=absolute", "--show-prefix", "--is-inside-work-tree", "--show-cdup"})
#: the vendored snapshot (read-only; scanned for git commands alone)
VENDOR_ROOT = "vendor/stage2"
#: data files larger than this are not read for record names (the bars are never under SOURCE_DIRS)
DATA_MAX_BYTES = 5_000_000
#: test files in the set by name, beyond the scan (a read the scan cannot see, found by the tripwire or a measurement)
EXTRA_TARGETS: tuple[str, ...] = ()
#: the words every git reason holds (the vendored tree keeps only these)
GIT_REASON = "git"
#: calls that walk a tree (`walk` only as `os.walk`: `ast.walk` and the engine's walker are not)
WALKERS = frozenset({"rglob", "scandir", "listdir", "iterdir"})
#: helper names that run git
_GIT_HELPER = re.compile(r"(^|_)(git|grep_refs|git_scan)(_|$)|^git[A-Z_]|^run_git|^_git", re.IGNORECASE)
_RECORD_NAME = re.compile(r"(^|[/\\:'\"=])(DECISIONS|STATUS|TASK_QUEUE|PROGRESS)\.md")
_BARE_RECORD = frozenset({"docs", "prereg"})
_DIR_PARTS = frozenset({"docs", "prereg"})
_TOKENS = re.compile(r"[^\s]+")
_CODE_IMPORT = re.compile(r"(?m)^\s*(?:from\s+([\w.]+)\s+import\b|import\s+([\w.]+))")


def is_record_path(path: str) -> bool:
    """True for a record file or a Markdown file under a record folder (tree-relative, either slash)."""
    p = path.replace("\\", "/").lstrip("./") if path.startswith("./") else path.replace("\\", "/")
    if p in RECORD_FILES:
        return True
    return p.startswith(RECORD_DIRS) and p.endswith(".md")


def names_record(s: str) -> bool:
    """A string without whitespace that names a record path, a record folder, or a Markdown glob."""
    if not s or any(ch.isspace() for ch in s):
        return False
    if s in _BARE_RECORD or _RECORD_NAME.search(s):
        return True
    norm = s.replace("\\", "/")
    parts = re.split(r"[/:]", norm)
    if any(p in _DIR_PARTS for p in parts):
        return True
    return norm.endswith(".md") or ("*" in norm and ".md" in norm)


# ------------------------------------------------------------------------------------------------ one source's reads
@dataclass
class Reads:
    path: str                                      # tree-relative, forward slashes
    reasons: list[str] = field(default_factory=list)
    imports: set[str] = field(default_factory=set)  # dotted names and bare names
    files: set[str] = field(default_factory=set)    # literal tokens naming a .py file, or a -m module
    data: set[str] = field(default_factory=set)     # the last part of every whitespace-free literal (data files)

    @property
    def reader(self) -> bool:
        return bool(self.reasons)


def _docstring_nodes(tree: ast.AST) -> set[int]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                out.add(id(body[0].value))
    return out


def _const_str(node) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _is_os_walk(func) -> bool:
    return (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id == "os")         or (isinstance(func, ast.Name) and func.id == "walk")


def _all_strings(tree: ast.AST) -> set[int]:
    """The strings of an `__all__` list: names, not paths."""
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == "__all__" for t in tgts) and node.value is not None:
                out.update(id(n) for n in ast.walk(node.value))
    return out


def _call_name(func) -> str:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _git_words(seq) -> list[str | None]:
    """The elements of an argv list or a call's arguments: a constant string, or None for anything not constant."""
    out: list[str | None] = []
    for e in seq:
        if isinstance(e, ast.Starred):
            out.append(None)
        else:
            out.append(_const_str(e))
    return out


def _git_reads(words: list[str | None]) -> str | None:
    """Given the words after "git" (or a git helper's arguments), the reason it may read a record, or None. The
    subcommand is the first constant word that is a git command (`GIT_COMMANDS`), so a helper's leading repository
    argument (`git(repo, "log")`) is passed over; with none visible the call is a read."""
    if not words:
        return "git with no visible subcommand"
    i = next((k for k, w in enumerate(words) if w is not None and w in GIT_COMMANDS), None)
    if i is None:
        if all(w is not None for w in words) and all(w.startswith("-") or w in GIT_INERT for w in words):
            return None                                   # only options (`git --version`, `--exec-path`)
        return "git with a subcommand not visible (a variable)"
    sub = words[i]
    if sub == "rev-parse":
        rest = words[i + 1:]
        if rest and all(x is not None and x in REV_PARSE_PLACES for x in rest):
            return None
        return "git rev-parse of a commit"
    if sub in GIT_INERT:
        return None
    return f"git {sub}"


def reads_of(path: Path, root: Path = ROOT) -> Reads:
    """What one source reads or reaches (see the module's docstring)."""
    rel = path.resolve().relative_to(root.resolve()).as_posix()
    r = Reads(rel)
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(text, filename=str(path))
    except (OSError, SyntaxError, ValueError) as e:
        r.reasons.append(f"unparsable ({type(e).__name__}): assumed to read everything")
        return r
    docs = _docstring_nodes(tree) | _all_strings(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            s = node.value
            if names_record(s):
                r.reasons.append(f"line {node.lineno}: names a record path {s!r}")
            tok = s.strip()
            if tok and not any(ch.isspace() for ch in tok):
                if tok.endswith(".py"):
                    r.files.add(tok.replace("\\", "/"))
                r.data.add(tok.replace("\\", "/").rsplit("/", 1)[-1])
            for m in _CODE_IMPORT.finditer(s):           # code in a string: `python -c`, a child script's text
                r.imports.add(m.group(1) or m.group(2))
        elif isinstance(node, ast.Import):
            for a in node.names:
                r.imports.add(a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                r.imports.add(node.module)
                for a in node.names:
                    r.imports.add(f"{node.module}.{a.name}")
            elif node.level > 0:
                base = ".".join(Path(rel).parent.parts[: max(0, len(Path(rel).parent.parts) - node.level + 1)])
                mod = f"{base}.{node.module}" if node.module else base
                r.imports.add(mod)
                for a in node.names:
                    r.imports.add(f"{mod}.{a.name}")
        elif isinstance(node, (ast.List, ast.Tuple)):
            words = _git_words(node.elts)
            if words and words[0] is not None and (words[0] == "git" or words[0].endswith(("/git", "\\git", "git.exe"))):
                why = _git_reads(words[1:])
                if why:
                    r.reasons.append(f"line {node.lineno}: runs {why}")
            for j, w in enumerate(words[:-1]):
                if w == "-m" and words[j + 1]:
                    r.imports.add(words[j + 1])
        elif isinstance(node, ast.Call):
            name = _call_name(node.func)
            if name in WALKERS or (name == "walk" and _is_os_walk(node.func)):
                r.reasons.append(f"line {node.lineno}: walks a tree ({name})")
            elif name in ("glob", "iglob"):
                pats = [_const_str(a) for a in node.args] + [_const_str(k.value) for k in node.keywords]
                rec = any(k.arg == "recursive" for k in node.keywords)
                if rec or any(p is None or "**" in p for p in pats if p is not None) or not node.args:
                    r.reasons.append(f"line {node.lineno}: walks a tree (recursive glob)")
            elif name in ("import_module", "spec_from_file_location", "run_module", "run_path", "__import__"):
                for a in node.args:
                    s = _const_str(a)
                    if s:
                        r.imports.add(s)
            if name and _GIT_HELPER.search(name) and name not in ("GIT_SCAN_TIMEOUT_S",):
                if name in ("run",) :
                    pass
                why = _git_reads(_git_words(node.args)) if node.args else "a git helper with no visible subcommand"
                if why:
                    r.reasons.append(f"line {node.lineno}: calls {name} ({why})")
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) \
                    and node.func.value.id in ("GS", "git_scan") and node.func.attr in ("run", "git", "grep_refs"):
                r.reasons.append(f"line {node.lineno}: runs git through git_scan.{node.func.attr}")
        elif isinstance(node, ast.JoinedStr):
            for v in node.values:
                s = _const_str(v)
                if s and names_record(s.strip("/\\")):
                    r.reasons.append(f"line {node.lineno}: an f-string names a record path {s!r}")
    return r


# ------------------------------------------------------------------------------------------------ the graph
def sources(root: Path = ROOT) -> list[Path]:
    """This repository's Python sources: every `.py` under SOURCE_DIRS, and every `conftest.py` outside vendor/."""
    out: list[Path] = []
    for d in SOURCE_DIRS:
        base = root / d
        if base.is_dir():
            out.extend(sorted(p for p in base.rglob("*.py") if "__pycache__" not in p.parts))
    out.extend(p for p in sorted(root.glob("conftest.py")))
    return out


def vendored_sources(root: Path = ROOT) -> list[Path]:
    """The vendored snapshot's Python sources (read-only): scanned for git commands alone (`VENDOR_ROOT` lies inside
    this repository, so a vendored `git status` or `rev-parse HEAD` sees this repository's index and history)."""
    base = root / VENDOR_ROOT
    if not base.is_dir():
        return []
    return sorted(p for p in base.rglob("*.py") if "__pycache__" not in p.parts)


def data_readers(root: Path = ROOT) -> dict[str, str]:
    """{basename: tree-relative path} of every non-Python file under SOURCE_DIRS whose text names a record path (a
    golden file, an allow-list): a source naming that basename reads a record's name through it."""
    out: dict[str, str] = {}
    for d in SOURCE_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix in (".py", ".pyc") or "__pycache__" in p.parts:
                continue
            try:
                if p.stat().st_size > DATA_MAX_BYTES:
                    continue
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(names_record(tok.strip("\"'`(),;[]{}<>")) for tok in _TOKENS.findall(text)):
                out.setdefault(p.name, p.relative_to(root).as_posix())
    return out


def _module_index(root: Path, paths: list[Path], vendored: list[Path]) -> dict[str, str]:
    """dotted or bare module name -> tree-relative path. This repository's modules first; the vendored package
    (`propedge.*`) and the vendored scripts' bare names only where this repository has none of that name."""
    idx: dict[str, str] = {}
    for p in paths:
        rel = p.relative_to(root).as_posix()
        dotted = rel[:-3].replace("/", ".")
        if dotted.endswith(".__init__"):
            dotted = dotted[: -len(".__init__")]
        idx[dotted] = rel
    for p in paths:
        rel = p.relative_to(root).as_posix()
        parts = rel[:-3].split("/")
        if parts[0] in ("tests", "scripts", "identity") and len(parts) == 2:
            idx.setdefault(parts[1], rel)                 # a bare import from a folder on sys.path
    vbase = root / VENDOR_ROOT
    for p in vendored:
        rel = p.relative_to(root).as_posix()
        inner = p.relative_to(vbase).as_posix()[:-3]
        dotted = inner.replace("/", ".")
        if dotted.endswith(".__init__"):
            dotted = dotted[: -len(".__init__")]
        idx.setdefault(dotted, rel)                       # propedge.x, scripts.x
        parts = inner.split("/")
        if parts[0] == "scripts" and len(parts) == 2:
            idx.setdefault(parts[1], rel)
    return idx


def _edges(r: Reads, idx: dict[str, str], rels: set[str]) -> set[str]:
    out = set()
    for name in r.imports:
        n = name
        while n:
            if n in idx:
                out.add(idx[n])
                break
            n = n.rpartition(".")[0]
    for f in r.files:
        f = f[2:] if f.startswith("./") else f
        if f in rels:
            out.add(f)
            continue
        base = f.rsplit("/", 1)[-1]
        for d in ("scripts", "tests", "identity", "extended", f"{VENDOR_ROOT}/scripts"):
            cand = f"{d}/{base}"
            if cand in rels:
                out.add(cand)
    # every conftest.py above a source
    parts = r.path.split("/")
    for k in range(len(parts)):
        c = "/".join(parts[:k] + ["conftest.py"])
        if c in rels and c != r.path:
            out.add(c)
    return out


@dataclass
class Scan:
    reads: dict[str, Reads]
    edges: dict[str, set[str]]
    targets: list[str]
    why: dict[str, list[str]]            # target -> the chain to the first reader found


def scan(root: Path = ROOT, extra: tuple[str, ...] | None = None) -> Scan:
    """The records set: every test file under tests/ that is, or reaches, a reader; plus EXTRA_TARGETS."""
    root = Path(root)
    paths = sources(root)
    vend = vendored_sources(root)
    reads: dict[str, Reads] = {}
    for p in paths:
        rr = reads_of(p, root)
        reads[rr.path] = rr
    for p in vend:
        rr = reads_of(p, root)
        rr.reasons = [x for x in rr.reasons if GIT_REASON in x]   # the vendored tree: its git commands only
        reads[rr.path] = rr
    data = data_readers(root)
    for rr in reads.values():
        if rr.path.startswith(VENDOR_ROOT + "/"):
            continue
        for name in sorted(rr.data & set(data)):
            rr.reasons.append(f"names {name}, a data file that names a record path ({data[name]})")
    rels = set(reads)
    idx = _module_index(root, paths, vend)
    edges = {k: _edges(v, idx, rels) for k, v in reads.items()}
    tests = sorted(k for k in rels if k.startswith("tests/") and k.rsplit("/", 1)[-1].startswith("test_"))
    targets, why = [], {}
    for t in tests:
        chain = _find_reader(t, reads, edges)
        if chain is not None:
            targets.append(t)
            why[t] = chain
    for t in (EXTRA_TARGETS if extra is None else extra):
        if t not in why and (root / t).is_file():
            targets.append(t)
            why[t] = [t]
    targets.sort()
    return Scan(reads, edges, targets, why)


def _find_reader(start: str, reads: dict[str, Reads], edges: dict[str, set[str]]) -> list[str] | None:
    """A shortest chain from `start` to a reader (breadth first), or None."""
    prev: dict[str, str | None] = {start: None}
    queue = [start]
    while queue:
        cur = queue.pop(0)
        if reads[cur].reader:
            chain = [cur]
            while prev[chain[-1]] is not None:
                chain.append(prev[chain[-1]])
            return list(reversed(chain))
        for nxt in sorted(edges.get(cur, ())):
            if nxt not in prev:
                prev[nxt] = cur
                queue.append(nxt)
    return None


# ------------------------------------------------------------------------------------------------ the command line
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("targets", help="the static records set's test files")
    t.add_argument("--root", type=Path, default=ROOT)
    e = sub.add_parser("explain", help="why each file is in the set")
    e.add_argument("files", nargs="*")
    e.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    try:
        sc = scan(a.root)
    except (OSError, ValueError) as ex:
        print(f"records_scope: {ex}", file=sys.stderr)
        return 2
    if a.cmd == "targets":
        print("\n".join(sc.targets))
        return 0
    for f in a.files or sc.targets:
        f = f.replace("\\", "/")
        chain = sc.why.get(f)
        if chain is None:
            print(f"{f}: not in the set")
            continue
        print(f"{f}: {' -> '.join(chain)}: {sc.reads[chain[-1]].reasons[0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

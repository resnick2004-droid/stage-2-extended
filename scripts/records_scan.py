"""Which test modules can read a records file (Q-240): the static scan behind the `records` pytest marker.

    python scripts/records_scan.py              # every test module the scan or the measurement names, and whether
                                                # it carries the marker; exit 1 when one lacks it
    python scripts/records_scan.py --why tests/test_x.py

**The records** are the files a records-only commit may touch (`scripts/pre-commit`, THE RECORDS TIER): DECISIONS.md,
STATUS.md, TASK_QUEUE.md, PROGRESS.md, config/mac_assignments.json and docs/**/*.md. A records-only commit runs only
the tests marked `records` (with the fast tier's own selection), so every test whose result can depend on a record must
carry the marker. Two sources name them, and the marker must cover both (tests/test_records_marker.py):

1. **The static scan** (`reads_records`), run on every test module (`tests/test_*.py`) and on each helper module of
   `tests/` it imports (transitively, `tests/*.py` only): a module reads the records when its code -- string constants
   (docstrings excepted) and attribute names -- holds any of
   - a records file's name (`DECISIONS.md`, `STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md`, `mac_assignments`);
   - a path into docs/ (the constant `docs`, or one starting `docs/` or holding `/docs/` or `\\docs\\`);
   - a Markdown glob (`*.md`);
   - a whole-tree scan: a git listing or search (`ls-files`, `ls-tree`, `grep`) or a recursive walk (`.rglob`,
     `os.walk`).
   It is conservative on purpose: a test that writes `DECISIONS.md` into a temporary folder is named too (it costs the
   records tier a little time, never a missed test).
2. **The measurement** (`MEASURED`, the file `tests/records_marker_measured.txt`): the test modules whose outcome
   changed when the records were mutated (Q-240: every records file given a decoy that breaks its form, then a valid
   new row, each staged, and the whole fast tier run once against each). It catches what the scan cannot see: a test
   that reads a record through code of extended/, scripts/ or identity/ (the reader's held-out rows, the identity
   tokens, a script run in a child process).

**Exemptions** (`EXEMPT`, the file `tests/records_marker_exempt.txt`): a module the scan names but the measurement
showed unchanged under both mutations may be exempted, one line `<module>\t<digest>\t<reason>`. The digest is the
sha256 of the module and every tests/ helper it imports (`closure`); an edit to any of them voids the exemption and the
guard names the module again until it is marked or re-measured. A measured module can never be exempted.

**What neither can see** (said, not hidden): a test module added after the measurement that reads a record only through
package code. Its failure on a records commit shows at the next full fast tier (every code commit and every merge runs
it), never as a code defect under a records verdict -- a records verdict's commit changes no code. Re-measure
(`docs/reviews/Q240_RECORDS_MARKER_MEASUREMENT_2026-12-03.md` names the procedure) when such tests are added.

Light: the standard library only; reads the test files, never runs them.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
MEASURED = TESTS / "records_marker_measured.txt"
EXEMPT = TESTS / "records_marker_exempt.txt"
MARKER = "records"

#: the records files' names, as a test's code would name them
RECORD_NAMES = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "mac_assignments")
#: string constants that run a whole-tree listing or search through git
GIT_SCANS = ("ls-files", "ls-tree", "grep")
#: a recursive walk: any `.rglob(...)`, and `os.walk(...)` (another object's `.walk` -- `ast.walk`, a walker's -- is not
#: a file walk)
WALKS = ("rglob",)
#: a file a docs/ path may end in that is not a record (a plan's script, a research table): such a path names no record
NOT_RECORD_SUFFIXES = (".py", ".csv", ".json", ".txt", ".yaml", ".yml", ".parquet", ".pdf", ".png")


def _docstrings(tree: ast.AST) -> set[int]:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                ids.add(id(body[0].value))
    return ids


def _docs_path(s: str) -> bool:
    return s == "docs" or s.startswith(("docs/", "docs\\")) or "/docs/" in s or "\\docs\\" in s


def constant_reasons(s: str) -> set[str]:
    """Why one string constant names the records (empty when it does not). A docs/ path to a file that is not
    Markdown (`docs/plans/x.py`) names no record."""
    out = {n for n in RECORD_NAMES if n in s}
    if _docs_path(s) and not s.lower().endswith(NOT_RECORD_SUFFIXES):
        out.add("a docs/ path")
    if "*.md" in s:
        out.add("a Markdown glob")
    if s in GIT_SCANS:
        out.add(f"git {s}")
    return out


@lru_cache(maxsize=None)
def _parse(path: Path) -> ast.AST | None:
    try:
        return ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        return None


def direct_reasons(path: Path) -> set[str]:
    """Why a module's own code reads the records (empty when it does not). An unparsable module is named (refused to
    pass silently)."""
    tree = _parse(path)
    if tree is None:
        return {"unparsable"}
    skip = _docstrings(tree)
    out: set[str] = set()
    # a path built with `/` whose last part is a non-Markdown file (`ROOT / "docs" / "plans" / "x.py"`): its `docs`
    # names no record
    inner = {id(n.left) for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)) or id(node) in inner:
            continue
        parts, cur = [], node
        while isinstance(cur, ast.BinOp) and isinstance(cur.op, ast.Div):
            parts.append(cur.right)
            cur = cur.left
        parts.append(cur)
        last = parts[0]
        if isinstance(last, ast.Constant) and isinstance(last.value, str) \
                and last.value.lower().endswith(NOT_RECORD_SUFFIXES):
            skip |= {id(p) for p in parts if isinstance(p, ast.Constant) and isinstance(p.value, str)
                     and _docs_path(p.value)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            out |= constant_reasons(node.value)
        elif isinstance(node, ast.Attribute) and (
                node.attr in WALKS or (node.attr == "walk" and isinstance(node.value, ast.Name) and node.value.id == "os")):
            out.add(f".{node.attr}")
    return out


def helper_imports(path: Path) -> list[Path]:
    """The helper modules of tests/ (not `test_*`) a module imports by name."""
    tree = _parse(path)
    if tree is None:
        return []
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    out = []
    for n in sorted(names):
        p = TESTS / f"{n}.py"
        if p.is_file() and p != path:
            out.append(p)
    return out


def reasons(path: Path) -> dict[str, set[str]]:
    """{module (relative path): its reasons} over the module and every tests/ helper it reaches."""
    seen: dict[str, set[str]] = {}
    stack = [Path(path)]
    while stack:
        p = stack.pop()
        key = p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)
        if key in seen:
            continue
        seen[key] = direct_reasons(p)
        stack.extend(helper_imports(p))
    return {k: v for k, v in seen.items() if v}


def reads_records(path: Path) -> bool:
    return bool(reasons(path))


def test_modules(tests: Path = TESTS) -> list[Path]:
    return sorted(tests.glob("test_*.py"))


def measured(path: Path = MEASURED) -> list[str]:
    """The measured modules (relative paths), one a line; `#` lines are comments."""
    if not path.is_file():
        return []
    return [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]


def has_marker(path: Path, marker: str = MARKER) -> bool:
    """The module sets `pytestmark` to the marker (alone or in a list or tuple), as a module-level assignment."""
    tree = _parse(path)
    if tree is None:
        return False
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) \
            else []
        if not any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in targets) or node.value is None:
            continue
        values = node.value.elts if isinstance(node.value, (ast.List, ast.Tuple)) else [node.value]
        for v in values:
            if isinstance(v, ast.Attribute) and v.attr == marker and isinstance(v.value, ast.Attribute) \
                    and v.value.attr == "mark":
                return True
    return False


def closure(path: Path) -> list[Path]:
    """The module and every tests/ helper it reaches (`helper_imports`, transitively), in name order."""
    seen: dict[str, Path] = {}
    stack = [Path(path)]
    while stack:
        p = stack.pop()
        if str(p) in seen:
            continue
        seen[str(p)] = p
        stack.extend(helper_imports(p))
    return [seen[k] for k in sorted(seen)]


def digest(path: Path) -> str:
    """sha256 over the module and its tests/ helpers (each file's name and bytes, CRLF read as LF): an exemption holds
    only while none of them has changed since it was measured."""
    h = hashlib.sha256()
    for p in closure(path):
        h.update(p.name.encode("utf-8") + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def exempt(path: Path = EXEMPT) -> dict[str, tuple[str, str]]:
    """{module: (its digest when measured, why)} from the exemption file: `<module>\\t<digest>\\t<why>` a line."""
    if not path.is_file():
        return {}
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.startswith("#"):
            rel, dg, why = (ln.split("\t") + ["", ""])[:3]
            out[rel.strip()] = (dg.strip(), why.strip())
    return out


def required(tests: Path = TESTS, measured_path: Path = MEASURED, exempt_path: Path = EXEMPT) -> dict[str, list[str]]:
    """{test module: why it must carry the marker} -- the scan's and the measurement's, together. A module the scan
    names is let off only by a live exemption: listed in the exemption file with the digest it has now (measured
    unchanged under both mutations, its code and helpers untouched since), and not measured."""
    out: dict[str, list[str]] = {}
    ex = exempt(exempt_path)
    meas = set(measured(measured_path))
    for p in test_modules(tests):
        r = reasons(p)
        if not r:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel in ex and rel not in meas and ex[rel][0] == digest(p):
            continue
        out[rel] = sorted(f"{k}: {', '.join(sorted(v))}" for k, v in r.items())
    for rel in sorted(meas):
        out.setdefault(rel, []).append("measured: its outcome changed under a records mutation")
    return out


def exempt_problems(tests: Path = TESTS, measured_path: Path = MEASURED, exempt_path: Path = EXEMPT) -> list[str]:
    """Exemptions that no longer hold: the module is gone, its digest moved (it or a helper changed: re-measure it or
    mark it), it is in the measured list, or the scan no longer names it (a stale line)."""
    out = []
    meas = set(measured(measured_path))
    for rel, (dg, _) in sorted(exempt(exempt_path).items()):
        p = ROOT / rel
        if not p.is_file():
            out.append(f"{rel}: no such module")
        elif rel in meas:
            out.append(f"{rel}: measured, never exempt")
        elif dg != digest(p):
            out.append(f"{rel}: changed since it was measured (re-measure it, or mark it and drop the line)")
        elif not reasons(p):
            out.append(f"{rel}: the scan no longer names it (drop the line)")
    return out


def missing(tests: Path = TESTS, measured_path: Path = MEASURED, exempt_path: Path = EXEMPT) -> list[str]:
    """Test modules that must carry the marker and do not (a measured module that no longer exists is named too)."""
    out = []
    for rel, _ in sorted(required(tests, measured_path, exempt_path).items()):
        p = ROOT / rel
        if not p.is_file() or not has_marker(p):
            out.append(rel)
    return out


MARK_LINE = "pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)"


def add_marker(path: Path) -> bool:
    """Give a test module the marker (False when it has it already): an existing module-level `pytestmark` gains it
    (a list made of a single mark); otherwise `pytestmark = pytest.mark.records` goes after the last top-level import
    before the first definition, with `import pytest` when the module does not import it at the top level."""
    if has_marker(path):
        return False
    raw = path.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in node.targets):
            v = node.value
            seg = ast.get_source_segment(text, v)
            if isinstance(v, ast.List):
                new = seg[:-1].rstrip().rstrip(",") + ", pytest.mark.records]"
            elif isinstance(v, ast.Tuple):
                new = "[" + seg.strip("()").rstrip().rstrip(",") + ", pytest.mark.records]"
            else:
                new = f"[{seg}, pytest.mark.records]"
            start, end = v.lineno - 1, v.end_lineno - 1
            head = lines[start][:v.col_offset]
            tail = lines[end][v.end_col_offset:]
            lines[start:end + 1] = [head + new + tail]
            path.write_text(nl.join(lines), encoding="utf-8", newline="")
            _parse.cache_clear()
            return True
    last = 0
    has_pytest = False
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            break
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            last = node.end_lineno
            if isinstance(node, ast.Import) and any(a.name == "pytest" for a in node.names):
                has_pytest = True
    if last == 0 and tree.body and isinstance(tree.body[0], ast.Expr):      # a docstring and no import
        last = tree.body[0].end_lineno
    add = ([] if has_pytest else ["import pytest"]) + ["", MARK_LINE]
    lines[last:last] = add
    path.write_text(nl.join(lines), encoding="utf-8", newline="")
    _parse.cache_clear()
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--why", type=Path, default=None, help="print why one test module must carry the marker")
    ap.add_argument("--fix", action="store_true", help="add the marker to every module that lacks it")
    a = ap.parse_args(argv)
    if a.fix:
        for rel in missing():
            if (ROOT / rel).is_file() and add_marker(ROOT / rel):
                print(f"marked {rel}")
    if a.why is not None:
        p = a.why if a.why.is_absolute() else ROOT / a.why
        for k, v in sorted(reasons(p).items()):
            print(f"{k}: {', '.join(sorted(v))}")
        rel = p.relative_to(ROOT).as_posix()
        if rel in measured():
            print(f"{rel}: measured")
        return 0
    req = required()
    miss = missing()
    for rel in miss:
        print(f"MISSING the `{MARKER}` marker: {rel} ({'; '.join(req.get(rel, ['measured']))})")
    print(f"# {len(req)} test module(s) must carry `{MARKER}`; {len(miss)} do not")
    return 1 if miss else 0


if __name__ == "__main__":
    raise SystemExit(main())

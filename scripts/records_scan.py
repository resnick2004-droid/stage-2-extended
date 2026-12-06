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
     `os.walk`);
   - a records reader of the package (`RECORD_READERS`: `extended.trace`, `extended.report`, `scripts/trace_check.py`,
     `scripts/build_report.py`, which read every number of the registered report pages), imported or named in a
     string (a child process's code, a script's path) -- the red team's B-1: such a test reads the records' existing
     content through package code, tolerantly, where neither a name nor an insert/append mutation shows it.
   It is conservative on purpose: a test that writes `DECISIONS.md` into a temporary folder is named too (it costs the
   records tier a little time, never a missed test).
2. **The measurement** (`MEASURED`, the file `tests/records_marker_measured.txt`): the test modules whose outcome
   changed when the records were mutated (Q-240: every records file given a decoy that breaks its form, a valid new
   row, and a rewrite of its existing content -- digits altered, a row deleted -- each staged, and the fast tier run
   against each). It catches what the scan cannot see: a test
   that reads a record through code of extended/, scripts/ or identity/ (the reader's held-out rows, the identity
   tokens, a script run in a child process).

**Exemptions** (`EXEMPT`, the file `tests/records_marker_exempt.txt`): a module the scan names but the measurement
showed unchanged under both mutations may be exempted, one line `<module>\t<digest>\t<reason>`. The digest is the
sha256 of the module, every tests/ helper it imports (`closure`) and the package modules each uses directly
(`code_imports`, m-3); an edit to any of them voids the exemption and the guard names the module again until it is
marked or re-measured. A measured module can never be exempted. **A line is written only by the script** (Q-270):
`python scripts/records_scan.py --exempt <module TAB why lines> --decoy d.tsv --row r.tsv --rewrite w.tsv --clean c.tsv`
(`records_measure.py outcomes` of each run) checks each module on the measurement (`exemption_problem`: named by the
scan, not measured, run by the clean run and by every kind, no test failed, errored or changed outcome) and writes its
digest itself; one refusal writes nothing.

**What neither can see** (said, not hidden): a test module added after the measurement that reads a record only through
package code. Its failure on a records commit shows at the next full fast tier -- every code commit runs it, and a
merge whose branch holds a records-tier commit runs it at the merge (the merge checklist, Q-240 B-1 (3)) -- never as a
code defect under a records verdict: a records verdict's commit changes no code. Re-measure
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
#: package code known to read records' existing content, often tolerantly (Q-240 red team B-1): the trace registry
#: and the report builder read every number of the registered report pages (docs/report/**). A test that imports one,
#: or names it in a string (a child process's code, a script's path), reads the records through it.
RECORD_READERS = ("extended.trace", "extended.report", "trace_check", "build_report")
#: the package folders whose modules a test may import (the exemption digest covers them, m-3)
CODE_DIRS = ("extended", "identity", "scripts")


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
    out |= {f"a records reader: {r}" for r in RECORD_READERS if r in s}
    return out


def _imported(tree: ast.AST) -> set[str]:
    """Every dotted module name a module imports (`from a import b` gives `a` and `a.b`), at any depth of its code."""
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
            names |= {f"{node.module}.{a.name}" for a in node.names}
    return names


def import_reasons(tree: ast.AST) -> set[str]:
    """A records reader imported (`import extended.trace`, `from extended import report`, `import trace_check` with
    scripts/ on the path)."""
    out = set()
    for name in _imported(tree):
        for r in RECORD_READERS:
            if name == r or name.startswith(r + ".") or name.split(".")[-1] == r:
                out.add(f"a records reader: {r}")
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
    out: set[str] = import_reasons(tree)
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


def code_imports(path: Path) -> list[Path]:
    """The package modules (extended/, identity/, scripts/) a module uses directly: those it imports (`extended.x`,
    `from extended import x`, a bare `x` found as scripts/x.py or identity/x.py) and those it names by file
    (`"run_clean.py"`, `"scripts/run_clean.py"`, as a script run in a child process). Direct only: the code they import
    in turn is not followed (m-3: the re-measure trigger names what an exempt test drives, not the whole package)."""
    tree = _parse(path)
    if tree is None:
        return []
    found: set[Path] = set()
    for name in _imported(tree):
        parts = name.split(".")
        if parts[0] in CODE_DIRS and len(parts) > 1:
            for k in range(len(parts), 1, -1):
                p = ROOT.joinpath(*parts[:k]).with_suffix(".py")
                if p.is_file():
                    found.add(p)
                    break
        elif len(parts) == 1:
            for d in ("scripts", "identity"):
                p = ROOT / d / f"{name}.py"
                if p.is_file():
                    found.add(p)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith(".py") \
                and "\n" not in node.value and len(node.value) < 200:
            rel = node.value.replace("\\", "/")
            base = rel.rsplit("/", 1)[-1]
            cands = [ROOT / rel] if "/" in rel else [ROOT / d / base for d in CODE_DIRS]
            found |= {p for p in cands if p.is_file() and p.resolve().parent.name in CODE_DIRS}
    return sorted(found)


def digest(path: Path) -> str:
    """sha256 over the module, its tests/ helpers and the package modules each of them uses directly (`code_imports`;
    each file's path and bytes, CRLF read as LF): an exemption holds only while none of them has changed since it was
    measured."""
    files = {p.resolve(): p for p in closure(path)}
    for p in list(files.values()):
        for c in code_imports(p):
            files.setdefault(c.resolve(), c)
    h = hashlib.sha256()
    for key in sorted(files, key=lambda q: str(q).lower()):
        p = files[key]
        name = p.resolve().relative_to(ROOT.resolve()).as_posix() if p.resolve().is_relative_to(ROOT.resolve()) \
            else p.name
        h.update(name.encode("utf-8") + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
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


#: the three mutation kinds an exemption must have been measured under (scripts/records_measure.py's KINDS)
EXEMPT_KINDS = ("decoy", "row", "rewrite")
EXEMPT_HEADER = (
    "# Q-240: test modules the static scan names that are exempt from the records marker (scripts/records_scan.py).\n"
    "# Each was measured unchanged under all three mutations (decoy, row, rewrite) AND, read by hand, touches records "
    "only in a\n"
    "# temporary tree or through a non-record path. <module> TAB <digest of it, its tests/ helpers and the package code "
    "they use> TAB <why>.\n"
    "# An edit to the module or a helper voids its line (tests/test_records_marker.py) until re-measured.\n"
    "# Q-270: a line is written only by `python scripts/records_scan.py --exempt`, from the measurement's outcome files "
    "(the digest computed, never typed).\n")


def _rm():
    """scripts/records_measure.py (the measurement's own outcome rule), imported from this file's folder."""
    if "records_measure" not in sys.modules:
        import importlib.util
        spec = importlib.util.spec_from_file_location("records_measure", Path(__file__).resolve().parent /
                                                      "records_measure.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["records_measure"] = mod
        spec.loader.exec_module(mod)
    return sys.modules["records_measure"]


def _outcomes_of(run: dict[str, str], rel: str) -> dict[str, str]:
    """The outcomes, in one run (`records_measure.outcomes`' ids), of the tests of one module."""
    RM = _rm()
    return {t: k for t, k in run.items() if RM.module_of(t) == rel}


def exemption_problem(rel: str, runs: dict[str, dict[str, str]], clean: dict[str, str],
                      measured_path: Path | None = None) -> str | None:
    """Why `rel` may not be exempted on this measurement (None when it may; Q-270). A measured module never; a module
    the scan does not name needs no line; the clean run and each of the three kinds must have run it (its tests present
    in each run's outcomes); and no test of it may have failed or errored under a kind, nor have an outcome that differs
    between the kinds or from the clean run (`records_measure.changed`, the measurement's own rule)."""
    RM = _rm()
    if rel in set(measured(MEASURED if measured_path is None else measured_path)):
        return "measured: never exempt"
    p = ROOT / rel
    if not p.is_file():
        return "no such module"
    if not reasons(p):
        return "the scan does not name it: it needs no exemption"
    if tuple(sorted(runs)) != tuple(sorted(EXEMPT_KINDS)):
        return f"the measurement must hold the three kinds {EXEMPT_KINDS}, not {tuple(sorted(runs))}"
    base = _outcomes_of(clean, rel)
    if not base:
        return "the clean run did not run it"
    mine = {k: _outcomes_of(runs[k], rel) for k in EXEMPT_KINDS}
    for k in EXEMPT_KINDS:
        if not mine[k]:
            return f"the {k} run did not run it"
    ch = RM.changed([mine[k] for k in EXEMPT_KINDS], base)
    if ch:
        return "changed under the measurement: " + ", ".join(sorted(t for v in ch.values() for t in v))
    return None


def write_exemptions(entries: dict[str, str], runs: dict[str, dict[str, str]], clean: dict[str, str],
                     exempt_path: Path | None = None, measured_path: Path | None = None) -> list[str]:
    """Add (or replace) one exemption line a module -- `<module> TAB <its digest now> TAB <why>` -- for each of
    `entries` ({module: why}), each checked on the measurement first (`exemption_problem`). Refuses them all
    (ValueError naming every problem) when any one fails or has no reason: nothing is written then. The digest is
    computed here, never typed, after the module's marker is taken off (`remove_marker`: the marker selects, it changes
    no outcome). Existing lines are kept as they are. Returns the lines written."""
    path = EXEMPT if exempt_path is None else exempt_path
    probs = []
    for rel, why in sorted(entries.items()):
        if not " ".join(why.split()):
            probs.append(f"{rel}: no reason given")
            continue
        pr = exemption_problem(rel, runs, clean, measured_path)
        if pr:
            probs.append(f"{rel}: {pr}")
    if probs or not entries:
        raise ValueError("no exemption written: " + ("; ".join(probs) or "no module named"))
    lines = exempt(path)
    for rel, why in entries.items():
        remove_marker(ROOT / rel)               # an exempt module runs in no records tier: the marker comes off first
        lines[rel] = (digest(ROOT / rel), " ".join(why.split()))
    path.write_text(EXEMPT_HEADER + "".join(f"{r}\t{d}\t{w}\n" for r, (d, w) in sorted(lines.items())),
                    encoding="utf-8", newline="\n")
    return [f"{r}\t{lines[r][0]}\t{lines[r][1]}" for r in sorted(entries)]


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


def remove_marker(path: Path) -> bool:
    """Take the marker off a test module (False when it has none; Q-270, the exemption's other half): a module-level
    `pytestmark = pytest.mark.records` statement is deleted, a list or tuple loses its `pytest.mark.records` element.
    Nothing else of the module changes."""
    if not has_marker(path):
        return False
    raw = path.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    tree = ast.parse(text)

    def is_mark(v: ast.AST) -> bool:
        return isinstance(v, ast.Attribute) and v.attr == MARKER and isinstance(v.value, ast.Attribute) \
            and v.value.attr == "mark"

    for node in tree.body:
        if not (isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "pytestmark"
                                                     for t in node.targets)):
            continue
        v = node.value
        start, end = node.lineno - 1, node.end_lineno - 1
        if is_mark(v):
            del lines[start:end + 1]
        elif isinstance(v, (ast.List, ast.Tuple)) and any(is_mark(e) for e in v.elts):
            keep = [ast.get_source_segment(text, e) for e in v.elts if not is_mark(e)]
            new = "[" + ", ".join(keep) + "]"
            lines[start:end + 1] = [lines[start][:v.col_offset] + new + lines[end][v.end_col_offset:]]
        else:
            continue
        path.write_text(nl.join(lines), encoding="utf-8", newline="")
        _parse.cache_clear()
        return True
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--why", type=Path, default=None, help="print why one test module must carry the marker")
    ap.add_argument("--fix", action="store_true", help="add the marker to every module that lacks it")
    ap.add_argument("--exempt", type=Path, default=None,
                    help="Q-270: a file of `<module> TAB <why>` lines to exempt, each checked on the measurement "
                         "(--decoy, --row, --rewrite, --clean: records_measure.py outcome TSVs) and its digest computed")
    for k in EXEMPT_KINDS + ("clean",):
        ap.add_argument(f"--{k}", type=Path, default=None, help=f"the {k} run's outcomes (records_measure.py outcomes)")
    a = ap.parse_args(argv)
    if a.exempt is not None:
        RM = _rm()
        files = {k: getattr(a, k) for k in EXEMPT_KINDS + ("clean",)}
        if any(v is None for v in files.values()):
            ap.error("--exempt needs --decoy, --row, --rewrite and --clean")
        entries = {}
        for ln in a.exempt.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                rel, _, why = ln.partition("\t")
                entries[rel.strip()] = why.strip()
        try:
            done = write_exemptions(entries, {k: RM.read_tsv(files[k]) for k in EXEMPT_KINDS},
                                    RM.read_tsv(files["clean"]))
        except ValueError as e:
            print(f"REFUSED: {e}")
            return 1
        for ln in done:
            print(f"exempt {ln.split(chr(9))[0]}")
        return 0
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

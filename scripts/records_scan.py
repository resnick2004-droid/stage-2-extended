"""Which test modules can read a records file (Q-240): the static scan behind the `records` pytest marker.

    python scripts/records_scan.py              # every test module the scan or the measurement names, and whether
                                                # it carries the marker; exit 1 when one lacks it
    python scripts/records_scan.py --why tests/test_x.py
    python scripts/records_scan.py --plan <measurement folder>   # Q-293: changed / exempt / unmark / unrun

**The records** are the files a records-only commit may touch (`scripts/pre-commit`, THE RECORDS TIER): DECISIONS.md,
STATUS.md, TASK_QUEUE.md, PROGRESS.md, ROADMAP.md (E-456), config/mac_assignments.json and docs/**/*.md. A records-only commit runs only
the tests marked `records` (with the fast tier's own selection), so every test whose result can depend on a record must
carry the marker. Two sources name them, and the marker must cover both (tests/test_records_marker.py):

1. **The static scan** (`reads_records`), run on every test module (`tests/test_*.py`) and on each helper module of
   `tests/` it imports (transitively, `tests/*.py` only): a module reads the records when its code -- string constants
   (docstrings excepted) and attribute names -- holds any of
   - a records file's name (`DECISIONS.md`, `STATUS.md`, `TASK_QUEUE.md`, `PROGRESS.md`, `ROADMAP.md`,
     `mac_assignments`);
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
showed unchanged under all three kinds (decoy, row, rewrite) may be exempted, one line `<module>\t<digest>\t<reason>`.
**The digest** (`digest_files`) is the sha256 of the module, every tests/ helper it imports (`closure`), the package
modules each uses directly (`code_imports`, m-3) and -- Q-270's m2-2 -- every file of its whole transitive reach
(`reach`) whose own code names or opens a record by the scan's own rules (`direct_reasons`). An edit to any of them,
or a record read added anywhere in the reach, voids the exemption and the guard names the module again until it is
marked or re-measured. Files of the reach that name no record stay outside the digest: digesting all of a survey or
Mac test's reach (a hundred files) would void its line at nearly every code commit, and a file that starts reading a
record joins the digest by that very edit. **The guard** (`required`, `exempt_problems`) also refuses a line whose
module reaches one of the four named records readers of the package (`RECORD_READER_FILES`), at every run, not only
at writing. A measured module can never be exempted. What no static rule follows stays outside: a path built from
data, a child process's computed command, a child pytest over a computed module list (Q-240's residue).

**A line is written only by the script** (Q-270): `python scripts/records_scan.py --exempt <module TAB why lines>
--measurement <dir>`, the folder of one measurement -- `<run>.tsv` and `<run>.manifest.json` for decoy, row, rewrite
and clean, made by `records_measure.py` (`stamp` for the clean run, `apply` for each kind, then `outcomes --manifest`,
which binds each outcome file to its manifest by its sha256 and its report's start, m2-1; a folder serves one
measurement). `load_measurement` refuses an outcome file not bound to its manifest, and the writer
(`exemption_problem`) refuses a module unless: it is named by the scan and not measured; the four runs are at one
commit; every file its digest covers is that commit's, but for the marker line, and was not dirty during a run; every
test collected now is in the clean run; every kind ran it with no failed, errored or changed outcome; and it reaches
none of the four named readers. Then it takes every marker off, computes every digest itself, and prints the folder
and commit it certified from; one refusal writes nothing. **A manifest is never edited after its run** (m2-3); the one
recorded exception is the 77de52b measurement's, whose commit field was added from the reflog (its `commit_source`).

**The gated measurement** (Q-293). Behind the records form gate (`scripts/records_gate.py`: a records commit whose
records are not well formed, or whose DECISIONS.md is more than HEAD's plus appended rows, runs the full fast tier) the
marker need cover only what a gated commit can still carry: `records_measure.py`'s `gated-row` and `gated-rewrite`
kinds and a clean run, three runs at one commit in one folder (`measurement_kinds` tells the two sets apart; a folder
holding both is refused). `--plan <folder>` sorts the modules by it -- `changed` (the new measured list), `exempt` (named
by the scan, unchanged: an exemption line, written by `--exempt` as ever, its reason tagged `gated:`), `unmark`
(marked, named by neither: the marker comes off) and `unrun` (not run by every run: kept as they are). **Always in the
records tier** (`ALWAYS`, `ALWAYS_GLOBS`; the brief's list): the reader tests (`tests/test_reader*.py`), the identity
tokens, the seed guards and the declarations-fixed test carry the marker whatever any measurement shows, and can never
be exempted. (The held-out seal is read by the reader tests.)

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
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
MEASURED = TESTS / "records_marker_measured.txt"
EXEMPT = TESTS / "records_marker_exempt.txt"
MARKER = "records"

#: the records files' names, as a test's code would name them
RECORD_NAMES = ("DECISIONS.md", "STATUS.md", "TASK_QUEUE.md", "PROGRESS.md", "ROADMAP.md", "mac_assignments")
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


_MEMO: dict | None = None


@contextmanager
def _memo():
    """Within one guard call (`required`, `exempt_problems`, `missing`), each file's imports, reasons and reach are
    worked out once (the reach of the exempt modules is shared); outside one, nothing is cached beyond `_parse`."""
    global _MEMO
    outer = _MEMO
    if outer is None:
        _MEMO = {}
    try:
        yield
    finally:
        if outer is None:
            _MEMO = None


def _m(key: tuple, fn):
    if _MEMO is None:
        return fn()
    if key not in _MEMO:
        _MEMO[key] = fn()
    return _MEMO[key]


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
    return _m(("direct_reasons", str(path), str(ROOT)), lambda: _direct_reasons(path))


def _direct_reasons(path: Path) -> set[str]:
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
    return _m(("helper_imports", str(path), str(ROOT)), lambda: _helper_imports(path))


def _helper_imports(path: Path) -> list[Path]:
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
    return _m(("code_imports", str(path), str(ROOT)), lambda: _code_imports(path))


def _code_imports(path: Path) -> list[Path]:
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
    """sha256 over `digest_files(path)` (each file's path and bytes, CRLF read as LF): an exemption holds only while
    none of them has changed since it was measured."""
    h = hashlib.sha256()
    for rel in digest_files(path):
        q = ROOT / rel
        h.update(rel.encode("utf-8") + b"\0" + q.read_bytes().replace(b"\r\n", b"\n") + b"\0")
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
    unchanged under the three kinds, its code and helpers untouched since), and not measured."""
    with _memo():
        out: dict[str, list[str]] = {}
        ex = exempt(exempt_path)
        meas = set(measured(measured_path))
        for p in test_modules(tests):
            r = reasons(p)
            if not r:
                continue
            rel = p.relative_to(ROOT).as_posix()
            if rel in ex and rel not in meas and ex[rel][0] == digest(p) and not reached_readers(p):
                continue
            out[rel] = sorted(f"{k}: {', '.join(sorted(v))}" for k, v in r.items())
        for rel in sorted(meas):
            out.setdefault(rel, []).append("measured: its outcome changed under a records mutation")
        for rel in always(tests):
            out.setdefault(rel, []).append("always in the records tier (Q-293: the reader, the held-out seal, the "
                                           "identity tokens, the seed guards, the declarations' pins)")
        return out


def exempt_problems(tests: Path = TESTS, measured_path: Path = MEASURED, exempt_path: Path = EXEMPT) -> list[str]:
    """Exemptions that no longer hold: the module is gone, its digest moved (it or a helper changed: re-measure it or
    mark it), it is in the measured list, or the scan no longer names it (a stale line)."""
    with _memo():
        out = []
        meas = set(measured(measured_path))
        alw = set(always(tests))
        for rel, (dg, _) in sorted(exempt(exempt_path).items()):
            p = ROOT / rel
            if not p.is_file():
                out.append(f"{rel}: no such module")
            elif rel in meas:
                out.append(f"{rel}: measured, never exempt")
            elif rel in alw:
                out.append(f"{rel}: always in the records tier (Q-293), never exempt: drop the line and mark it")
            elif dg != digest(p):
                out.append(f"{rel}: changed since it was measured (re-measure it, or mark it and drop the line)")
            elif not reasons(p):
                out.append(f"{rel}: the scan no longer names it (drop the line)")
            elif reached_readers(p):
                out.append(f"{rel}: it reaches a records reader of the package ({', '.join(reached_readers(p))}): "
                           "mark it and drop the line")
        return out


#: the three mutation kinds an exemption must have been measured under (scripts/records_measure.py's KINDS), and the
#: four runs of one measurement (the three kinds and the clean run), each with its outcome file and its manifest
EXEMPT_KINDS = ("decoy", "row", "rewrite")
MEASUREMENT_RUNS = EXEMPT_KINDS + ("clean",)
#: Q-293: the gated measurement -- the two kinds a records commit that passed the form gate can carry, and its three runs
GATED_EXEMPT_KINDS = ("gated-row", "gated-rewrite")
GATED_MEASUREMENT_RUNS = GATED_EXEMPT_KINDS + ("clean",)
KIND_SETS = (EXEMPT_KINDS, GATED_EXEMPT_KINDS)
#: Q-293: always in the records tier, whatever a measurement shows, never exempt (the brief: the reader, identity-token,
#: seed-guard, declarations-fixed and held-out-seal tests; the held-out seal is the reader's, tests/test_reader_heldout.py)
ALWAYS = ("tests/test_declarations_fixed.py", "tests/test_identity_tokens.py", "tests/test_seed_derivation_guard.py",
          "tests/test_seed_literal_boundary.py")
ALWAYS_GLOBS = ("test_reader*.py",)


def measurement_kinds(names) -> tuple[str, ...] | None:
    """Which measurement a set of run names is (the clean run aside): EXEMPT_KINDS, GATED_EXEMPT_KINDS, or None when
    it is neither (a kind missing, or the two sets mixed)."""
    got = set(names) - {"clean"}
    for ks in KIND_SETS:
        if got == set(ks):
            return ks
    return None


def always(tests: Path | None = None) -> list[str]:
    """The modules always in the records tier (ALWAYS and ALWAYS_GLOBS) that exist in `tests` (default: TESTS, read
    when called)."""
    tests = Path(TESTS if tests is None else tests)
    out = {f"tests/{Path(a).name}" for a in ALWAYS if (tests / Path(a).name).is_file()}
    for g in ALWAYS_GLOBS:
        out |= {f"tests/{p.name}" for p in tests.glob(g) if p.is_file()}
    return sorted(out)
#: the package's records readers as files (RECORD_READERS): an exempt module must not reach one through its imports
RECORD_READER_FILES = ("extended/trace.py", "extended/report.py", "scripts/trace_check.py", "scripts/build_report.py")
EXEMPT_HEADER = (
    "# Q-240: test modules the static scan names that are exempt from the records marker (scripts/records_scan.py).\n"
    "# Each was measured unchanged under all three mutations (decoy, row, rewrite) AND, read by hand, touches records "
    "only in a\n"
    "# temporary tree or through a non-record path. <module> TAB <digest of it, its tests/ helpers, the package code "
    "they use and every record-naming file of its reach> TAB <why>.\n"
    "# An edit to any of those voids its line (tests/test_records_marker.py) until re-measured.\n"
    "# Q-270: a line is written only by `python scripts/records_scan.py --exempt`, from one measurement's bound outcome "
    "files and manifests, all at one commit (the digest computed, never typed).\n"
    "# Q-293: a line whose why begins `gated:` was measured unchanged under the two gated kinds (gated-row, "
    "gated-rewrite) --\n"
    "# the mutations a records commit that passed the form gate (scripts/records_gate.py) can carry; the records tier "
    "runs only\n"
    "# behind that gate (scripts/pre-commit). The reader, identity-token, seed-guard and declarations tests are never "
    "exempt.\n")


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


def _rel(p: Path) -> str:
    q = p.resolve()
    return q.relative_to(ROOT.resolve()).as_posix() if q.is_relative_to(ROOT.resolve()) else str(p)


def digest_files(path: Path) -> list[str]:
    return _m(("digest_files", str(path), str(ROOT)), lambda: _digest_files(path))


def _digest_files(path: Path) -> list[str]:
    """The files `digest` covers (relative paths, sorted): the module, its tests/ helpers and the package modules each
    of them uses directly (Q-240 m-3) -- and, Q-270's m2-2, **every file of its whole reach (`reach`) whose own code
    names or opens a record** by the scan's own rules (`direct_reasons` not empty: a records file's name, a docs/
    path, a Markdown glob, a whole-tree listing or walk, a records reader of the package). A record read added
    anywhere the module reaches, or an edit to a file that already reads one, so moves the digest and voids the line."""
    files = {p.resolve(): p for p in closure(path)}
    for p in list(files.values()):
        for c in code_imports(p):
            files.setdefault(c.resolve(), c)
    out = {_rel(p) for p in files.values()}
    out |= {rel for rel in reach(path) if rel not in out and direct_reasons(ROOT / rel)}
    return sorted(out)


def reach(path: Path) -> list[str]:
    return _m(("reach", str(path), str(ROOT)), lambda: _reach(path))


def _reach(path: Path) -> list[str]:
    """Every file of this repository a module reaches through its tests/ helpers and package imports, followed
    transitively (`closure`, `code_imports`): wider than the digest. Its files that name or open a record join the
    digest (`digest_files`, m2-2), and an exemption whose module reaches one of the four named readers
    (`RECORD_READER_FILES`) is refused, at writing (m-5) and in the guard at every run (m2-2)."""
    seen: dict[Path, Path] = {}
    stack = [Path(path)]
    while stack:
        p = stack.pop()
        if p.resolve() in seen or not p.is_file():
            continue
        seen[p.resolve()] = p
        stack.extend(helper_imports(p))
        stack.extend(code_imports(p))
    return sorted(_rel(p) for p in seen.values())


def reached_readers(path: Path) -> list[str]:
    """The records readers of the package (`RECORD_READER_FILES`) a module reaches (`reach`): an exemption never
    stands beside one, at writing (`exemption_problem`) or after (`required`, `exempt_problems`; m2-2)."""
    return sorted(set(reach(path)) & set(RECORD_READER_FILES))


def _git_env() -> dict[str, str]:
    import os
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


@lru_cache(maxsize=None)
def _at_commit(commit: str, rel: str) -> bytes | None:
    """A file's bytes at a commit (CRLF read as LF), None when the commit does not hold it."""
    import subprocess
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{rel}"], capture_output=True, env=_git_env())
    return r.stdout.replace(b"\r\n", b"\n") if r.returncode == 0 else None


def _status_paths(status: str) -> set[str]:
    """The paths a `git status --porcelain` text names (both sides of a rename)."""
    out = set()
    for ln in status.splitlines():
        if len(ln) > 3:
            out |= {x.strip().strip('"') for x in ln[3:].split(" -> ")}
    return out


def measurement_problem(manifests: dict[str, dict]) -> str | None:
    """Why the runs are not one measurement (None when they are): the four runs (the three kinds and the clean run) or
    Q-293's gated three (the two gated kinds and the clean run) present, each manifest of its own kind, naming a
    commit, and every commit the same."""
    ks = measurement_kinds(manifests)
    if ks is None or "clean" not in manifests:
        return (f"the measurement must hold the four runs {MEASUREMENT_RUNS} or the gated three "
                f"{GATED_MEASUREMENT_RUNS}, not {tuple(sorted(manifests))}")
    every = ks + ("clean",)
    for k in every:
        m = manifests[k]
        if m.get("kind") != k:
            return f"the {k} run's manifest is of kind {m.get('kind')!r}"
        if not m.get("commit"):
            return f"the {k} run's manifest names no commit"
    commits = {manifests[k]["commit"] for k in every}
    if len(commits) != 1:
        return (f"the {'four' if ks == EXEMPT_KINDS else 'three'} runs' commits differ: "
                + ", ".join(f"{k} {manifests[k]['commit']}" for k in every))
    return None


def _unmarked(data: bytes) -> bytes | None:
    """The module's bytes (LF) with the records marker taken off (`remove_marker`'s rule), None when it has none."""
    text = data.decode("utf-8").replace("\r\n", "\n")
    new = _unmark_text(text)
    return None if new is None else new.encode("utf-8")


def exemption_problem(rel: str, runs: dict[str, dict[str, str]], clean: dict[str, str],
                      measured_path: Path | None = None, manifests: dict[str, dict] | None = None,
                      collected: dict[str, list[str]] | None = None) -> str | None:
    """Why `rel` may not be exempted on this measurement (None when it may; Q-270, the red team's B-1). In order:

    - a measured module never; a module the scan does not name needs no line;
    - the four runs are one measurement (`measurement_problem`: the three kinds and the clean run, one commit);
    - **what was measured is what is certified**: every file the digest covers (`digest_files`) is held by that commit,
      was not changed in the tree while any run was made (its manifest's `status_before`), and is now byte for byte
      that commit's (CRLF read as LF) -- or that commit's with the records marker taken off, the only edit allowed;
    - every fast-tier test of the module collected now (`collected`) is in the clean run's outcomes;
    - the clean run and each of the three kinds ran it, and no test of it failed or errored under a kind, nor has an
      outcome that differs between the kinds or from the clean run (`records_measure.changed`);
    - its marker can be taken off (`remove_marker`'s forms), and it reaches none of the four named records readers
      of the package (`RECORD_READER_FILES` in `reach`, m-5; the guard repeats this at every run, m2-2)."""
    RM = _rm()
    if rel in set(measured(MEASURED if measured_path is None else measured_path)):
        return "measured: never exempt"
    p = ROOT / rel
    if not p.is_file():
        return "no such module"
    if not reasons(p):
        return "the scan does not name it: it needs no exemption"
    if rel in always():
        return "always in the records tier (Q-293: the reader, identity tokens, seed guards, declarations): never exempt"
    kinds = measurement_kinds(runs)
    if kinds is None:
        return (f"the measurement must hold the three kinds {EXEMPT_KINDS} or the two gated kinds "
                f"{GATED_EXEMPT_KINDS}, not {tuple(sorted(runs))}")
    if manifests is None:
        return "no manifests: the runs are tied to no commit"
    mp = measurement_problem(manifests)
    if mp:
        return mp
    if measurement_kinds(manifests) != kinds:
        return "the outcome files and the manifests are of different measurements"
    commit = manifests["clean"]["commit"]
    dirty = set().union(*(_status_paths(manifests[k].get("status_before", "")) for k in kinds + ("clean",)))
    for f in digest_files(p):
        if f in dirty:
            return f"{f} was changed in the tree when the measurement ran"
        then = _at_commit(commit, f)
        if then is None:
            return f"{f} is not in the measured commit {commit}"
        now = (ROOT / f).read_bytes().replace(b"\r\n", b"\n")
        if now != then and now != _unmarked(then):
            return f"{f} changed since the measured commit {commit}"
    if collected is None or rel not in collected:
        return "its tests were not collected now: nothing to compare with the clean run"
    base = _outcomes_of(clean, rel)
    unrun = sorted(set(collected[rel]) - set(base))
    if unrun:
        return "collected now but not in the clean run: " + ", ".join(unrun)
    if not base:
        return "the clean run did not run it"
    mine = {k: _outcomes_of(runs[k], rel) for k in kinds}
    for k in kinds:
        if not mine[k]:
            return f"the {k} run did not run it"
    ch = RM.changed([mine[k] for k in kinds], base)
    if ch:
        return "changed under the measurement: " + ", ".join(sorted(t for v in ch.values() for t in v))
    if has_marker(p) and _unmarked(p.read_bytes()) is None:
        return "its marker is in a form `remove_marker` cannot take off"
    readers = reached_readers(p)
    if readers:
        return "it reaches a records reader of the package: " + ", ".join(readers)
    return None


def load_measurement(folder: Path) -> tuple[dict[str, dict[str, str]], dict[str, str], dict[str, dict]]:
    """One measurement's folder read for the writer -- (the three kinds' outcomes, the clean run's, the four
    manifests) -- each outcome file **bound to its manifest** (the red team's m2-1): the manifest names the file's
    sha256 and the junit report's start (`records_measure.py outcomes --manifest`, written once, right after the
    run), the file's bytes have that sha256, and the report started no earlier than the manifest's run did. So an
    old outcome file beside fresh manifests (a folder reused, a re-measure killed before its report was written) is
    refused. ValueError names every problem."""
    import hashlib
    import json
    RM = _rm()
    probs, runs, manifests = [], {}, {}
    gated = any((folder / f"{k}.manifest.json").exists() or (folder / f"{k}.tsv").exists() for k in GATED_EXEMPT_KINDS)
    ungated = any((folder / f"{k}.manifest.json").exists() or (folder / f"{k}.tsv").exists() for k in EXEMPT_KINDS)
    if gated and ungated:
        raise ValueError("no exemption written: the folder holds runs of both the gated and the ungated measurement "
                         "(one folder serves one measurement)")
    for k in GATED_MEASUREMENT_RUNS if gated else MEASUREMENT_RUNS:
        tsv, man = folder / f"{k}.tsv", folder / f"{k}.manifest.json"
        if not tsv.is_file() or not man.is_file():
            probs.append(f"the measurement lacks {tsv.name if not tsv.is_file() else man.name}")
            continue
        m = json.loads(man.read_text(encoding="utf-8"))
        manifests[k] = m
        if not m.get("outcomes_sha256"):
            probs.append(f"{man.name} is bound to no outcome file (records_measure.py outcomes --manifest)")
        elif m["outcomes_sha256"] != hashlib.sha256(tsv.read_bytes()).hexdigest():
            probs.append(f"{tsv.name} is not the outcome file {man.name} was bound to")
        elif not isinstance(m.get("started"), (int, float)) or not isinstance(m.get("junit_start"), (int, float)) \
                or m["junit_start"] < m["started"]:
            probs.append(f"{man.name}: its report did not start after its run did")
        runs[k] = RM.read_tsv(tsv)
    if probs:
        raise ValueError("no exemption written: " + "; ".join(probs))
    clean = runs.pop("clean")
    return runs, clean, manifests


def collect_ids(rels: list[str]) -> dict[str, list[str]]:
    """{module: its fast-tier test ids (`records_measure.outcomes`' form)} as pytest collects them now (`-m "not slow
    and not heavy"`, the fast tier's selection); a collection error refuses (ValueError)."""
    import subprocess
    RM = _rm()
    r = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-o", "addopts=", "-p",
                        "no:cacheprovider", "-m", "not slow and not heavy", *rels], cwd=str(ROOT), capture_output=True,
                       text=True, timeout=900)
    if r.returncode not in (0, 5):
        raise ValueError(f"the collection failed (exit {r.returncode}): {r.stdout[-2000:]}{r.stderr[-2000:]}")
    out: dict[str, list[str]] = {rel: [] for rel in rels}
    for ln in r.stdout.splitlines():
        ln = ln.strip()
        if "::" in ln and ln.split("::")[0] in out:
            out[ln.split("::")[0]].append(RM.junit_id(ln))
    return out


def write_exemptions(entries: dict[str, str], runs: dict[str, dict[str, str]], clean: dict[str, str],
                     exempt_path: Path | None = None, measured_path: Path | None = None,
                     manifests: dict[str, dict] | None = None,
                     collected: dict[str, list[str]] | None = None) -> list[str]:
    """Add (or replace) one exemption line a module -- `<module> TAB <its digest now> TAB <why>` -- for each of
    `entries` ({module: why}), each checked on the measurement first (`exemption_problem`; `collected` defaults to a
    collection made now, `collect_ids`). Refuses them all (ValueError naming every problem) when any one fails or has
    no reason: nothing is written then. Then every module's marker is taken off (`remove_marker`: the marker selects,
    it changes no outcome) and only then every digest computed (m-2: one module may be another's helper), never typed.
    Existing lines are kept as they are. Returns the lines written."""
    path = EXEMPT if exempt_path is None else exempt_path
    if not entries:
        raise ValueError("no exemption written: no module named")
    if collected is None:
        collected = collect_ids(sorted(entries))
    probs = []
    for rel, why in sorted(entries.items()):
        if not " ".join(why.split()):
            probs.append(f"{rel}: no reason given")
            continue
        pr = exemption_problem(rel, runs, clean, measured_path, manifests, collected)
        if pr:
            probs.append(f"{rel}: {pr}")
    if probs:
        raise ValueError("no exemption written: " + "; ".join(probs))
    for rel in sorted(entries):
        p = ROOT / rel
        remove_marker(p)
        if has_marker(p):
            raise ValueError(f"{rel}: its marker was not taken off; the exemption file is unchanged")
    lines = exempt(path)
    tag = "gated: " if measurement_kinds(runs) == GATED_EXEMPT_KINDS else ""
    for rel, why in entries.items():
        why = " ".join(why.split())
        lines[rel] = (digest(ROOT / rel), why if why.startswith(tag) else tag + why)
    path.write_text(EXEMPT_HEADER + "".join(f"{r}\t{d}\t{w}\n" for r, (d, w) in sorted(lines.items())),
                    encoding="utf-8", newline="\n")
    return [f"{r}\t{lines[r][0]}\t{lines[r][1]}" for r in sorted(entries)]


def plan(folder: Path, tests: Path = TESTS) -> dict[str, list[str]]:
    """Q-293: what one measurement says of every module carrying the marker now -- `changed` (an outcome changed, or
    a test failed, under a kind: the measured list's), `exempt` (the scan names it and it is unchanged: an exemption
    candidate for `--exempt`), `unmark` (neither the scan nor the change names it: its marker comes off with nothing
    to certify), `always` (kept whatever the measurement says) and `unrun` (marked but not run by the measurement:
    left as it is). Reads only; writes nothing."""
    RM = _rm()
    runs, clean, manifests = load_measurement(Path(folder))
    kinds = measurement_kinds(runs)
    ran = {RM.module_of(t) for t in clean}
    for k in kinds:                                     # a module counts only where every run ran it
        ran &= {RM.module_of(t) for t in runs[k]}
    keep = lambda d: {t: o for t, o in d.items() if RM.module_of(t) in ran}  # noqa: E731
    ch = RM.changed([keep(runs[k]) for k in kinds], keep(clean))
    alw = set(always(tests))
    out: dict[str, list[str]] = {"changed": sorted(ch), "exempt": [], "unmark": [], "always": [], "unrun": []}
    with _memo():
        for p in test_modules(tests):
            rel = p.relative_to(ROOT).as_posix()
            if not has_marker(p) or rel in ch:
                continue
            if rel in alw:
                out["always"].append(rel)
            elif rel not in ran:
                out["unrun"].append(rel)
            elif reasons(p):
                out["exempt"].append(rel)
            else:
                out["unmark"].append(rel)
    return out


def missing(tests: Path = TESTS, measured_path: Path = MEASURED, exempt_path: Path = EXEMPT) -> list[str]:
    """Test modules that must carry the marker and do not (a measured module that no longer exists is named too)."""
    with _memo():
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


def _unmark_text(text: str) -> str | None:
    """`text` (LF) with the records marker taken off a module-level `pytestmark` (`pytestmark = ...` or the annotated
    `pytestmark: ... = ...`, m-3): a statement that is the mark alone is deleted, a list or tuple loses the mark's
    element. None when no module-level `pytestmark` carries the mark."""
    lines = text.split("\n")
    tree = ast.parse(text)

    def is_mark(v: ast.AST) -> bool:
        return isinstance(v, ast.Attribute) and v.attr == MARKER and isinstance(v.value, ast.Attribute) \
            and v.value.attr == "mark"

    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) \
            else []
        if not any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in targets) or node.value is None:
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
        return "\n".join(lines)
    return None


def remove_marker(path: Path) -> bool:
    """Take the marker off a test module (False when it has none; Q-270, the exemption's other half): `_unmark_text`'s
    forms, the file's line endings kept. Nothing else of the module changes."""
    if not has_marker(path):
        return False
    raw = path.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    new = _unmark_text(raw.decode("utf-8").replace("\r\n", "\n"))
    if new is None:
        return False
    path.write_bytes(new.replace("\n", nl).encode("utf-8"))
    _parse.cache_clear()
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--why", type=Path, default=None, help="print why one test module must carry the marker")
    ap.add_argument("--fix", action="store_true", help="add the marker to every module that lacks it")
    ap.add_argument("--exempt", type=Path, default=None,
                    help="Q-270: a file of `<module> TAB <why>` lines to exempt, each checked on --measurement")
    ap.add_argument("--measurement", type=Path, default=None,
                    help="the folder of one measurement: <run>.tsv and <run>.manifest.json for decoy, row, rewrite, "
                         "clean")
    ap.add_argument("--plan", type=Path, default=None,
                    help="Q-293: print what one measurement's folder says of every marked module (reads only)")
    a = ap.parse_args(argv)
    if a.plan is not None:
        try:
            res = plan(a.plan)
        except ValueError as e:
            print(f"REFUSED: {e}")
            return 1
        for k, rels in res.items():
            for rel in rels:
                print(f"{k}\t{rel}")
        print("# " + ", ".join(f"{k} {len(v)}" for k, v in res.items()))
        return 0
    if a.exempt is not None:
        if a.measurement is None:
            ap.error("--exempt needs --measurement")
        entries = {}
        for ln in a.exempt.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.startswith("#"):
                rel, _, why = ln.partition(chr(9))
                entries[rel.strip()] = why.strip()
        try:
            runs, clean, manifests = load_measurement(a.measurement)
            done = write_exemptions(entries, runs, clean, manifests=manifests)
        except ValueError as e:
            print(f"REFUSED: {e}")
            return 1
        print(f"certified from the measurement {a.measurement.resolve()} at commit {manifests['clean']['commit']}")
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

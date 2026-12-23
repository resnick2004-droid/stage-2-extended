"""Q-237 (E-319 (2)(b); E-323 (3) B-1, m-4): **every run on the vectorised Topstep path carries the standing sampled TB
audit.** The first line is at run time (`extended/topstep_audit.py`'s guard: the fast path and its kernel refuse
outside an open `Audit` and the named exemptions; `tests/test_topstep_guard.py` shows it refusing). This static scan is
the **second line**: no module outside the explicitly exempt files may reach the fast path or its kernel except
through `Audit`.

**The scan** (an AST walk of every `.py` under the repository but the top-level `vendor/` and `tests/` and the caches,
so a new untracked module is read too; the exempt files are named one by one, `EXEMPT_FILES`): a finding is
- **any use of a guarded module** (`extended.topstep_fast`, `extended.topstep_kernel`) other than reading one of its
  `SAFE` names -- an attribute read, stored or passed (`sim = TF2.simulate`, `partial(TF2.simulate)`,
  `ex.map(TF2.simulate, ...)`), the module object itself passed anywhere (`getattr(TF2, "simulate")`), a from-import of
  any other name; the module bound by `import`, by `from extended import`, by a relative import resolved against the
  file's package (`from . import topstep_fast`, `from .topstep_fast import simulate`), or used dotted;
- **any string** outside a docstring that names a guarded module, a test helper that runs the fast path, or pytest's
  `PYTEST_CURRENT_TEST` (a dynamic import, `sys.modules[...]`, a concatenation's piece, a spoofed exemption);
- an **import of a test helper** that runs the fast path (`HELPERS`) from outside `tests/`;
- a **planted defect's keyword** (`logic_mutant`, `kernel_mutant`) outside `tests/`;
- a **store into the audit module or the audit's spec module** (`extended.topstep_seeds`), or a read of their private
  names (`TA.TF2 = ...`, `TA._RUN`), or a store anywhere under them (`TA.Audit.pick = ...`, `setattr(TA.Audit, ...)`);
  either module's object passed anywhere (`getattr(TA, "_RUN")`, `vars(TA)`; E-328 m2-1), and the audit's private
  state by name (`_q237_state`, as an attribute or a string);
- **an audit emptied by its caller** (E-328 B2-1, the static half; the run-time half is `Audit`'s seal): a store to a
  name bound to an audit (`with TA.Audit(...) as au: au.share = 0`, `setattr(au, ...)`), and a class deriving from a
  protected module's name (`class Quiet(TA.Audit)`). An exception swallowed around the block is not read here: its
  audit refuses every later read of its results at run time;
- **a name built from pieces** (E-328 m2-1): a concatenation, an f-string, a `%` format or a `.join` whose literal
  pieces, read in order, spell one of the strings above, or one of whose pieces ends in `topstep_`, `PYTEST_`,
  `_pytest` or `_q237_` (`"PYTEST_" + "CURRENT_TEST"`, `f"extended.topstep_{x}"`, `"%sCURRENT_TEST" % "PYTEST_"`); a
  keyword named for one of the strings above (`os.environ.update(PYTEST_CURRENT_TEST=...)`);
- **a spoofed main** (E-328 m2-1): a store to `__file__` on anything but `self` (`sys.modules["__main__"].__file__ =
  ...`, `setattr(m, "__file__", ...)`), or to `sys.argv` or its first item;
- **pytest loaded outside the tests** (`import pytest`, `import _pytest...`; E-328 m2-1: the pytest exemption needs
  pytest loaded as well as its variable); Q-266a (the red team's m-5): so is an import of either pytest plugin module
  of this repository (`PLUGIN_MODULES`: `extended.fasttier_report`, `extended.fasttier_parity_plugin`), by
  `import`, `from ... import` or an importer's literal name -- each is `import:pytest`.
- **Q-238 (the fix check's m3-1), the plain forms that name no private member**: any `__globals__` or `__slots__`
  (`Audit.run.__globals__["compare_lanes"] = ...`, `object.__getattribute__(au, type(au).__slots__[0])`); `gc`'s
  `get_referents` / `get_referrers`; a store rooted at a `sys.modules[...]` subscript or at an
  `importlib.import_module(...)` / `__import__(...)` result (directly or through a name bound to one), and a store into
  `sys.modules`; a store under the audit's dependencies (`extended.three_way_keys`, `three_way_fastkeys`,
  `three_way_redraw`, `three_way_baseline`); the string `_pytest` anywhere, and `pytest` as an import's name; a name
  built with `chr(...)`, or a string whose reverse, case or spacing (`.replace(" ", "_")`) spells a named string; a
  `pkgutil` walk (`iter_modules`, `walk_packages`).

**What the scan is not**: it catches the plain and the spelled forms a runner could write by habit or to cheapen its
audit, not code written to defeat it on purpose -- no static scan is complete; the red team's read of the runner that
carries the fast path is the line against deliberate evasion (the fix check's m3-1).

**The allow-list** holds (file, finding) pairs, each with its reason; an entry that no longer matches a finding fails
the test, so the list cannot go stale.

**The positive controls**: the red team's bypass forms (`scratchpad/rt/scan_probe.py`) and this file's own, planted in a
temporary tree, are each caught; a module that runs through `Audit` is not.

**m-4**: every generator stream of Q-237's tests (`default_rng([seed, 237, k])`) has its own k across the files.
"""
from __future__ import annotations

import ast
import re
import warnings
from pathlib import Path
import pytest

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)


ROOT = Path(__file__).resolve().parent.parent
GUARDED = ("extended.topstep_fast", "extended.topstep_kernel")
SAFE = {"extended.topstep_fast": {"Refused", "LOGIC_MUTANTS", "LAWS", "PATH_FIELDS", "FastResult", "TASK",
                                  "ROOM_CAP_ROLES"},
        "extended.topstep_kernel": {"require", "NUMBA_VERSION", "LLVMLITE_VERSION", "MUTANTS", "KernelMissing",
                                    "TASK"}}
AUDIT_MODULE = "extended.topstep_audit"
SEEDS_MODULE = "extended.topstep_seeds"
#: modules whose public names are read freely but which are never stored into, read privately, or passed as an object
PROTECTED = (AUDIT_MODULE, SEEDS_MODULE)
#: a built name's piece ending in one of these is flagged (E-328 m2-1)
PIECES = ("topstep_", "PYTEST_", "_pytest", "_q237_")
#: the audit's private state, by name (E-328 B2-1)
PRIVATE_NAMES = ("_q237_state",)
#: Q-238 (m3-1): the audit's dependencies, never stored into (their reads are free)
DEPS = ("extended.three_way_keys", "extended.three_way_fastkeys", "extended.three_way_redraw",
        "extended.three_way_baseline", "extended.survey_replay", "extended.levers_path")    # Q-238 m-2: the lever TB side
#: Q-238 (m3-1): attributes that reach a function's or an instance's internals past their names
DUNDERS = ("__globals__", "__slots__")
#: Q-238 (m3-1): calls that reach objects past their names, or walk the package's modules
WALKERS = ("get_referents", "get_referrers", "iter_modules", "walk_packages")
#: Q-238 (m3-1): the calls whose result is a module (a store under it is a store into that module)
IMPORTERS = ("import_module", "__import__")
HELPERS = ("topstep_admission_checks", "topstep_fast_checks", "topstep_identity_smoke", "topstep_lever_checks")
#: Q-266a (m-5): this repository's pytest plugin modules, by last name: an import of one is pytest loaded
PLUGIN_MODULES = ("fasttier_report", "fasttier_parity_plugin")
NAMED_STRINGS = ("topstep_fast", "topstep_kernel", *HELPERS, "PYTEST_CURRENT_TEST")
MUTANT_KEYWORDS = ("logic_mutant", "kernel_mutant")
#: the path's own modules, by name (never by a prefix)
EXEMPT_FILES = ("extended/topstep_fast.py", "extended/topstep_kernel.py", "extended/topstep_audit.py",
                "extended/topstep_coverage.py")
TOP_SKIP = ("vendor", "tests")
ANY_SKIP = {".git", "__pycache__", ".pytest_cache", "node_modules"}

#: (file, finding): why it stands
ALLOW = {
    ("scripts/topstep_fast_identity.py", "extended.topstep_fast.simulate"):
        "a named exemption (topstep_audit.EXEMPTIONS): its identity runs every unit of its sample on TB and on the fast "
        "path and compares every lane at tolerance zero; its rate pass runs through Audit (m-3); its run is from a "
        "clean checkout under the lock",
    ("scripts/topstep_fast_bench.py", "extended.topstep_fast.simulate"):
        "a named exemption limited to synthetic fixtures (topstep_audit.bench_admits refuses any other job at run "
        "time): Q-237's rate bench, no bar, no result",
    ("scripts/topstep_fast_bench.py", "helper:topstep_fast_checks"):
        "the bench's lane-for-lane comparison on the synthetic fixtures (the same exemption)",
    ("conftest.py", "import:pytest"):
        "the root conftest is pytest's own configuration (E-328 m2-1's rule reads a pytest import outside the tests; "
        "this file is loaded only by pytest)",
    ("extended/fasttier_report.py", "import:pytest"):
        "a pytest plugin (Q-193), loaded with -p by scripts/fasttier_xdist.py's pytest runs only; it reaches nothing of "
        "the fast path, its kernel or the audit",
    ("extended/fasttier_parity_plugin.py", "import:pytest"):
        "a pytest plugin (Q-266a), loaded with -p only by extended/fasttier_parity.py's run of the fast tier (a child "
        "pytest); it imports only extended.fasttier_report's outcome rule and reaches nothing of the fast path, its "
        "kernel or the audit (the precedent: extended/fasttier_report.py's entry above, Q-193)",
    ("scripts/notes_trace/plugin.py", "import:pytest"):
        "a pytest plugin, loaded with -p only by scripts/notes_tier.py's own pytest runs; it imports only touch.py "
        "beside it and reaches nothing of the fast path, its kernel or the audit (the precedent: the two entries above)",
    ("scripts/run_clean.py", "string:PYTEST_CURRENT_TEST"):
        "run_clean names pytest's variable to refuse a run carrying it and to strip it from the command's environment "
        "(E-328 m2-1); it never sets it",
    # ---- Q-238 (m3-1): the widened rules' findings that stand
    ("extended/survey_replay.py", "extended.three_way_baseline (a store under it)"):
        "F-13's replay swaps three_way_baseline.replay for the lever path's under its lock, refused on entry unless the "
        "original is in place and restored whatever happens (Q-234); the audit's TB side for a lever job is this replay",
    ("extended/survey_route.py", "extended.three_way_baseline (a store under it)"):
        "the route's accounting swaps three_way_baseline.RaceOver under its lock, refused on entry unless the original "
        "is in place and restored whatever happens (Q-234); no fast-path call runs under it",
    ("extended/wave42_r2.py", "dunder:__globals__"):
        "reads a function's globals to check which module defines it (an identity of its sources); stores nothing",
    ("identity/search_cut_identity.py", "dunder:__slots__"):
        "reads a value's slots to form its canonical record; stores nothing",
    ("scripts/h3a_a2_diag.py", "extended.three_way_redraw (a store under it)"):
        "Q-187's failure-protocol diagnostic wraps H3-A's walk law in its own process; it reaches nothing of the fast "
        "path, its kernel or the audit",
    ("scripts/q233_h3a_twin_check.py", "extended.three_way_fastkeys (a store under it)"):
        "Q-233's exploratory twin check wraps the coin reader to count its calls in its own process; it reaches "
        "nothing of the fast path, its kernel or the audit",
    ("scripts/run_clean.py", "string:_pytest"):
        "run_clean reads whether pytest is loaded, to refuse a run carrying pytest's variable outside pytest (E-328 "
        "m2-1); it loads nothing",
    ("docs/reviews/scripts/redteam/rt_cal2.py", "spoof:sys.argv"):
        "a red-team scratch script that sets its own argv before importing a calibration script it drives; it reaches "
        "nothing of the fast path, its kernel or the audit (its only finding)",
    ("scripts/run_with_linesep.py", "spoof:sys.argv"):
        "Q-265's follow-up (the lead's ruling): the line-convention runner sets sys.argv to the very script it then "
        "runs as __main__ (runpy), as `python <script> <args>` sets it -- the main file and argv[0] name the one file "
        "that runs, so no exemption is gained that running that script directly would not give; it reaches nothing of "
        "the fast path, its kernel or the audit (its only finding)",
    ("extended/mac_assignments.py", "string:topstep_fast"):
        "Q-265 m-3 (the red team's remedy): CHECK_SCRIPTS, the reviewed check scripts a Mac check run may name, lists "
        "the file identity/topstep_fast_levers_identity.py by its path -- a schema's allow-list entry, compared with "
        "an assignment's command word; the schema imports and calls nothing of the fast path, its kernel or the audit "
        "(the check runs as its own main in a clean checkout, under the audit's run-time guard; its only finding)",
}


def _package(rel: str) -> str:
    return ".".join(rel.split("/")[:-1])


def _resolve(rel: str, module: str | None, level: int) -> str | None:
    if not level:
        return module
    parts = _package(rel).split(".") if _package(rel) else []
    if level - 1 > len(parts):
        return None
    base = parts[:len(parts) - (level - 1)]
    return ".".join(base + ([module] if module else []))


_BY_LAST = {m.split(".")[-1]: m for m in (*GUARDED, *PROTECTED)}


def _canon(name: str | None) -> str | None:
    """A module named by its path from anywhere (`extended.topstep_fast`, `topstep_fast` with `extended/` on the path,
    a relative import's resolution): the guarded or audit module it is, by its last component; else the name."""
    if not name:
        return name
    return _BY_LAST.get(name.split(".")[-1], name)


def _dotted(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        b = _dotted(node.value)
        return None if b is None else f"{b}.{node.attr}"
    return None


def _docstrings(tree: ast.AST) -> set[int]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                out.add(id(first.value))
    return out


def _root_alias(node: ast.AST, alias: dict[str, str]) -> str | None:
    """The guarded or protected module an expression is rooted at (`TA.Audit.pick` -> the audit module), or None."""
    d = _dotted(node)
    while d:
        if d in alias:
            return alias[d]
        d = d.rpartition(".")[0]
    return None


def _pieces(node: ast.AST) -> list[str | None]:
    """A built name's parts in order: each literal string, None for a part that is not one."""
    if isinstance(node, ast.Constant):
        return [node.value] if isinstance(node.value, str) else [None]
    if isinstance(node, ast.BinOp):
        return _pieces(node.left) + _pieces(node.right)
    if isinstance(node, ast.JoinedStr):
        return [x for v in node.values for x in (_pieces(v) if isinstance(v, ast.Constant) else
                                                 _pieces(v.value) if isinstance(v, ast.FormattedValue) else [None])]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [x for v in node.elts for x in _pieces(v)]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "chr":
        a = node.args[0] if len(node.args) == 1 else None          # Q-238 (m3-1): a character built by chr(...)
        if isinstance(a, ast.Constant) and isinstance(a.value, int) and 0 <= a.value < 0x110000:
            return [chr(a.value)]
        return ["_"]
    return [None]


def _spells(text: str) -> list[str]:
    """Q-238 (m3-1): the named strings a text spells, read as written, reversed, in any case, and with its spaces and
    hyphens read as underscores."""
    raw = [text.lower(), text[::-1].lower()]
    spaced = [re.sub(r"[\s\-]+", "_", v) for v in raw]
    out = {n for n in NAMED_STRINGS + PRIVATE_NAMES if any(n.lower() in v for v in raw + spaced)}
    if any("_pytest" in v for v in raw):            # pytest's own package, as written or reversed (not re-spaced:
        out.add("_pytest")                          # `-m pytest` is an ordinary command line)
    return sorted(out)


def _built(parts: list[str | None]) -> bool:
    """A built name to flag: its literal parts, in order, spell a named string (or `pytest` whole), or a part ends in a
    piece."""
    lit = [x for x in parts if x is not None]
    joined = "".join(lit)
    return bool(_spells(joined)) or joined.strip() == "pytest" or any(x.endswith(PIECES) for x in lit)


def _callname(node: ast.AST) -> str:
    """A call's function's last name (`importlib.import_module(...)` -> `import_module`), or ''."""
    if not isinstance(node, ast.Call):
        return ""
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")


def _store_base(node: ast.AST, imported: set[str]) -> str | None:
    """Q-238 (m3-1): what a store's target is rooted at, when it is a module object reached past its name -- a
    `sys.modules[...]` subscript, an importer's result, or a name bound to either; else None."""
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
        if isinstance(node, ast.Subscript) and _dotted(node.value) == "sys.modules":
            return "sys.modules"
        if _callname(node) in IMPORTERS:
            return "an importer's result"
    if isinstance(node, ast.Name) and node.id in imported:
        return "a module bound by name"
    return None


def findings(text: str, rel: str = "scripts/x.py") -> list[str]:
    """The ways one module's source reaches the fast path or its kernel outside the audit (see the docstring)."""
    with warnings.catch_warnings():               # another module's escape sequences are not this scan's concern
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(text)
    out: list[str] = []
    alias: dict[str, str] = {}                    # a dotted local name -> the guarded (or protected) module it names
    fromnames: dict[str, str] = {}                # a public name from-imported of a protected module -> it
    deps: dict[str, str] = {}                     # Q-238 (m3-1): a dotted local name -> the dependency it names
    imported: set[str] = set()                    # Q-238 (m3-1): names bound to a module reached past its name
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and (_callname(node.value) in IMPORTERS or (
                isinstance(node.value, ast.Subscript) and _dotted(node.value.value) == "sys.modules")):
            imported.update(t.id for t in node.targets if isinstance(t, ast.Name))
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in DEPS or (a.name.split(".")[-1] in {d.split(".")[-1] for d in DEPS}
                                      and a.name.startswith("extended")):
                    deps[a.asname or a.name] = a.name
        elif isinstance(node, ast.ImportFrom):
            m_ = _resolve(rel, node.module, node.level) or ""
            for a in node.names:
                full = f"{m_}.{a.name}" if m_ else a.name
                if full in DEPS:
                    deps[a.asname or a.name] = full
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[-1] in HELPERS:
                    out.append(f"helper:{a.name.split('.')[-1]}")
                if a.name.split(".")[0] in ("pytest", "_pytest") or a.name.split(".")[-1] in PLUGIN_MODULES:
                    out.append("import:pytest")
                if _canon(a.name) in GUARDED or _canon(a.name) in PROTECTED:
                    alias[a.asname or a.name] = _canon(a.name)
        elif isinstance(node, ast.ImportFrom):
            mod = _canon(_resolve(rel, node.module, node.level))
            if not node.level and (node.module or "").split(".")[0] in ("pytest", "_pytest"):
                out.append("import:pytest")
            if (mod or "").split(".")[-1] in PLUGIN_MODULES or any(a.name in PLUGIN_MODULES for a in node.names):
                out.append("import:pytest")                 # Q-266a m-5: a plugin module of this repository
            for a in node.names:
                full = _canon(f"{mod}.{a.name}" if mod else a.name)
                if a.name in HELPERS or (mod or "").split(".")[-1] in HELPERS:
                    out.append(f"helper:{a.name if a.name in HELPERS else mod.split('.')[-1]}")
                if full in GUARDED or full in PROTECTED:
                    alias[a.asname or a.name] = full
                elif mod in GUARDED and a.name not in SAFE[mod]:
                    out.append(f"{mod}.{a.name}")
                elif mod in PROTECTED and a.name.startswith("_"):
                    out.append(f"{mod}.{a.name}")
                elif mod in PROTECTED:
                    fromnames[a.asname or a.name] = mod
    parent: dict[int, ast.AST] = {}
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node):
            parent[id(ch)] = node
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Name, ast.Attribute)):
            continue
        d = _dotted(node)
        if d is None or d not in alias:
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            continue                                # the alias bound by an assignment: its uses are read below
        mod = alias[d]
        up = parent.get(id(node))
        if isinstance(up, ast.Attribute) and up.value is node:
            if _dotted(up) in alias:                # a longer dotted alias (`extended.topstep_fast`): read there
                continue
            name, store = up.attr, not isinstance(up.ctx, ast.Load)
            if mod in PROTECTED:
                if store or name.startswith("_"):
                    out.append(f"{mod}.{name}")
            elif store or name not in SAFE[mod]:
                out.append(f"{mod}.{name}")
        else:
            out.append(f"{mod} (the module object)")    # passed anywhere: getattr, vars, a call, a container
    # E-328 B2-1: a name bound to an audit (`with TA.Audit(...) as au`, `au = TA.Audit(...)`): a store to it is a finding
    roots = {**alias, **fromnames}
    audits: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.withitem) and isinstance(node.optional_vars, ast.Name) \
                and isinstance(node.context_expr, ast.Call) and _root_alias(node.context_expr.func, roots) in PROTECTED:
            audits.add(node.optional_vars.id)
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) \
                and _root_alias(node.value.func, roots) in PROTECTED:
            audits.update(t.id for t in node.targets if isinstance(t, ast.Name))
    docs = _docstrings(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and any(_root_alias(b, roots) in PROTECTED for b in node.bases):
            out.append("audit subclass")
        if isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load) and isinstance(node.value, ast.Name) \
                and node.value.id in audits:
            out.append(f"audit store:{node.attr}")
        if isinstance(node, ast.Call) and (_dotted(node.func) or "").rpartition(".")[2] in ("setattr", "delattr",
                                                                                            "__setattr__", "__delattr__") \
                and node.args and isinstance(node.args[0], ast.Name) and node.args[0].id in audits:
            out.append("audit store:setattr")
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            for s in NAMED_STRINGS + PRIVATE_NAMES:
                if s in node.value:
                    out.append(f"string:{s}")
            for s in _spells(node.value):                # Q-238 (m3-1): reversed, re-cased, re-spaced; `_pytest`
                out.append(f"string:{s}" if s in node.value else f"string:{s} (spelled)")
        # ---- Q-238 (the fix check's m3-1): the plain forms that name no private member
        if isinstance(node, ast.Attribute) and node.attr in DUNDERS:
            out.append(f"dunder:{node.attr}")
        if isinstance(node, ast.Call) and _callname(node) in WALKERS:
            out.append(f"walk:{_callname(node)}")
        if isinstance(node, ast.Call) and _callname(node) in IMPORTERS and node.args \
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str) \
                and (node.args[0].value.split(".")[0] in ("pytest", "_pytest")
                     or node.args[0].value.split(".")[-1] in PLUGIN_MODULES):
            out.append("import:pytest")
        if isinstance(node, (ast.Attribute, ast.Subscript)) and not isinstance(node.ctx, ast.Load):
            where = _store_base(node, imported)
            if where is not None:
                out.append(f"store:a module object ({where})")
            root = _root_alias(node.value, deps)
            if root is not None:
                out.append(f"{root} (a store under it)")
        if isinstance(node, ast.Call) and _callname(node) in ("setattr", "delattr", "__setattr__", "__delattr__") \
                and node.args:
            tgt = node.args[0]
            if _root_alias(tgt, deps) is not None:
                out.append(f"{_root_alias(tgt, deps)} (a store under it)")
            if _store_base(ast.Attribute(value=tgt, attr="x", ctx=ast.Store()), imported) is not None:
                out.append("store:a module object (setattr)")
        if isinstance(node, ast.Attribute):
            if node.attr in PRIVATE_NAMES:
                out.append(f"private:{node.attr}")
            if not isinstance(node.ctx, ast.Load):
                root = _root_alias(node.value, roots)
                if root is not None:                    # a store anywhere under a guarded or protected module
                    out.append(f"{root} (a store under it)")
                if node.attr == "__file__" and not (isinstance(node.value, ast.Name) and node.value.id == "self"):
                    out.append("spoof:__file__")
                if _dotted(node) == "sys.argv":
                    out.append("spoof:sys.argv")
        if isinstance(node, ast.Subscript) and not isinstance(node.ctx, ast.Load) and _dotted(node.value) == "sys.argv":
            out.append("spoof:sys.argv")
        if isinstance(node, (ast.BinOp, ast.JoinedStr)) and _built(_pieces(node)):
            out.append("built:name")
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg in MUTANT_KEYWORDS:
                    out.append(f"keyword:{kw.arg}")
                if kw.arg and any(x in kw.arg for x in NAMED_STRINGS):
                    out.append(f"keyword:{kw.arg}")
            fn = _dotted(node.func) or ""
            last = node.func.attr if isinstance(node.func, ast.Attribute) else fn.rpartition(".")[2]
            if last == "join" and node.args and _built(_pieces(node.args[0])):
                out.append("built:name")
            if last in ("setattr", "delattr", "__setattr__", "__delattr__") and node.args:
                root = _root_alias(node.args[0], roots)
                if root is not None:
                    out.append(f"{root} (a store under it)")
                if last in ("setattr", "__setattr__") and len(node.args) > 1 and isinstance(node.args[1], ast.Constant) \
                        and node.args[1].value == "__file__":
                    out.append("spoof:__file__")
    return sorted(set(out))


def scan(root: Path) -> dict[tuple[str, str], None]:
    out: dict[tuple[str, str], None] = {}
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root).as_posix()
        parts = rel.split("/")
        if parts[0] in TOP_SKIP or any(x in ANY_SKIP for x in parts[:-1]) or rel in EXEMPT_FILES:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        try:
            for f in findings(text, rel):
                out[(rel, f)] = None
        except SyntaxError:
            continue
    return out


def test_no_module_runs_the_fast_path_outside_the_audit():
    found = scan(ROOT)
    bypass = sorted(k for k in found if k not in ALLOW)
    assert not bypass, f"reaches the fast path or its kernel outside topstep_audit.Audit: {bypass}"


def test_the_allow_list_is_not_stale():
    found = scan(ROOT)
    stale = sorted(k for k in ALLOW if k not in found)
    assert not stale, stale


def test_the_exempt_files_are_named_one_by_one():
    assert all(not f.endswith("*") and (ROOT / f).exists() for f in EXEMPT_FILES)
    assert "extended/topstep_runner.py" not in EXEMPT_FILES          # the red team's case: a prefix exempts nothing


# ------------------------------------------------------------------------------------------------ the positive controls

#: the red team's bypass forms (scratchpad/rt/scan_probe.py), each as a module in the package `extended`
RED_TEAM = {
    "relative_from_dot": "from . import topstep_fast as TF2\nTF2.simulate(1)\n",
    "relative_module": "from .topstep_fast import simulate\nsimulate(1)\n",
    "bound_alias": "from extended import topstep_fast as TF2\nsim = TF2.simulate\nsim(1)\n",
    "partial": "import functools\nfrom extended import topstep_fast as TF2\nf = functools.partial(TF2.simulate, 1)\nf()\n",
    "getattr": "from extended import topstep_fast as TF2\ngetattr(TF2, 'simulate')(1)\n",
    "pool_map": "from extended import topstep_fast as TF2\nimport concurrent.futures as cf\n"
                "cf.ProcessPoolExecutor().map(TF2.simulate, [1])\n",
    "via_audit_module": "from extended import topstep_audit as TA\nTA.TF2 = None\n",
    "sys_modules": "import sys\nimport extended.topstep_fast\nsys.modules['extended.topstep_fast'].simulate(1)\n",
    "dyn_concat": "import importlib\nm = importlib.import_module('extended.' + 'topstep_fast')\nm.simulate(1)\n",
    "audit_mutant": "from extended import topstep_audit as TA\nau=None\nau.run(1, logic_mutant='fee_log')\n",
}
#: the red team's second read's forms (scratchpad/rt2/scan_probe2.py, E-328 m2-1), each as a module in `scripts`
RED_TEAM_2 = {
    "audit_share_zero": "from extended import topstep_audit as TA\nwith TA.Audit('q237_identity_rate') as au:\n"
                        "    au.share = 0.0\n    au.min_lanes = 0\n    au.run(1)\n",
    "getattr_audit_private": "from extended import topstep_audit as TA\ngetattr(TA, '_RUN').set(object())\n",
    "vars_audit_private": "from extended import topstep_audit as TA\nvars(TA)['_fast_body']\n",
    "split_env": "import os\nos.environ['PYTEST_' + 'CURRENT_TEST'] = 'x'\n",
    "split_import": "import importlib\nm = importlib.import_module('extended.topstep_' + 'fast')\nm.simulate(1)\n",
    "fstring_import": "import importlib\nx='fast'\nm = importlib.import_module(f'extended.topstep_{x}')\n",
    "spoof_main": "import sys\nsys.modules['__main__'].__file__ = 'scripts/' + 'topstep_' + 'fast_identity.py'\n",
    "kernel_private": "from extended import topstep_kernel as KN\nKN._make(0)\n",
}
#: this cycle's own (E-328 B2-1, m2-1): each one form, each must be caught
PLANTED_2 = {
    "class_member_store": "from extended import topstep_audit as TA\nTA.Audit.pick = lambda *a: []\n",
    "class_member_setattr": "from extended import topstep_audit as TA\nsetattr(TA.Audit, 'pick', None)\n",
    "type_setattr": "from extended import topstep_audit as TA\ntype.__setattr__(TA.Audit, 'pick', None)\n",
    "audit_module_passed": "from extended import topstep_audit as TA\nf = lambda m: m\nf(TA)\n",
    "seeds_store": "from extended import topstep_seeds as TS\nTS.AUDIT_SPECS = {}\n",
    "seeds_private": "from extended import topstep_seeds as TS\nTS._DECLARED\n",
    "seeds_getattr": "from extended import topstep_seeds as TS\ngetattr(TS, '_DECLARED')\n",
    "state_attribute": "def f(au):\n    au._q237_state.audited = 99\n",
    "state_string": "def f(au):\n    object.__getattribute__(au, '_q237_' + 'state')\n",
    "state_string_whole": "def f(au):\n    return object.__getattribute__(au, '_q237_state')\n",
    "percent_format": "import os\nos.environ['%sCURRENT_TEST' % 'PYTEST_'] = 'x'\n",
    "join_pieces": "import importlib\nimportlib.import_module(''.join(['extended.', 'topstep_', 'fast']))\n",
    "keyword_env": "import os\nos.environ.update(PYTEST_CURRENT_TEST='x')\n",
    "dunder_import_built": "m = __import__('extended.' + 'topstep_' + 'kernel')\n",
    "split_mid_word": "import os\nos.environ['PYTEST_CUR' + 'RENT_TEST'] = 'x'\n",
    "fstring_state": "def f(au, x='state'):\n    return object.__getattribute__(au, f'_q237_{x}')\n",
    "setattr_file": "import sys\nsetattr(sys.modules['__main__'], '__file__', 'x')\n",
    "argv_store": "import sys\nsys.argv[0] = 'scripts/x.py'\n",
    "argv_rebind": "import sys\nsys.argv = ['scripts/x.py']\n",
    "import_pytest": "import pytest\n",
    "import_private_pytest": "from _pytest import main\n",
    "audit_subclass": "from extended import topstep_audit as TA\nclass A(TA.Audit):\n    pass\n",
    "audit_subclass_from": "from extended.topstep_audit import Audit\nclass A(Audit):\n    pass\n",
    "audit_assigned_store": "from extended import topstep_audit as TA\nau = TA.Audit('q237_identity_rate')\n"
                            "setattr(au, 'share', 0.0)\n",
}
#: this file's own (the earlier planted forms, and the rules the red team's remedy adds)
PLANTED = {
    "extended/run_direct.py": "from extended import topstep_fast as TF2\ndef go(*a, **k):\n    return TF2.simulate(*a, **k)\n",
    "scripts/run_aliased.py": "import extended.topstep_fast as fastpath\nout = fastpath.simulate(1, 2, 3)\n",
    "scripts/run_dotted.py": "import extended.topstep_fast\nout = extended.topstep_fast.simulate(1, 2, 3)\n",
    "extended/run_from.py": "from extended.topstep_fast import simulate as sim\ndef go():\n    return sim()\n",
    "identity/run_kernel.py": "from extended import topstep_kernel as KN\nv = KN.walk(None, 0, 1, None, None, 1.0, False)\n",
    "scripts/run_dynamic.py": "import importlib\nm = importlib.import_module('extended.topstep_fast')\n",
    "scripts/run_private.py": "from extended import topstep_fast as TF2\nTF2._simulate(1)\n",
    "scripts/run_star.py": "from extended.topstep_fast import *\n",
    "scripts/run_helper.py": "import topstep_admission_checks as AC\nAC.run_fast(1)\n",
    "scripts/run_helper_from.py": "from tests import topstep_fast_checks\n",
    "scripts/run_spoof.py": "import os\nos.environ['PYTEST_CURRENT_TEST'] = 'x'\n",
    "scripts/run_audit_private.py": "from extended import topstep_audit as TA\nTA._RUN.set(object())\n",
    "extended/topstep_runner.py": "from extended import topstep_fast as TF2\nr = TF2.simulate()\n",
    "extended/sub/run_rel2.py": "from .. import topstep_fast as TF2\nTF2.simulate()\n",
    "extended/tests/run_nested.py": "from extended import topstep_fast as TF2\nTF2.simulate()\n",
    "scripts/run_kernel_make.py": "from extended.topstep_kernel import make\n",
}
CLEAN = {
    "scripts/run_audited.py": "from extended import topstep_audit as TA\n"
                              "def go(a):\n    with TA.Audit('q237_identity_rate') as au:\n        return au.run(*a)\n",
    "scripts/run_safe_names.py": "from extended import topstep_fast as TF2\nfrom extended import topstep_kernel as KN\n"
                                 "KN.require()\ntry:\n    pass\nexcept TF2.Refused:\n    pass\n",
    "scripts/run_doc.py": '"""Mentions extended/topstep_fast.py in a docstring only."""\nx = 1\n',
}


def _plant(tmp_path, files):
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def test_every_red_team_bypass_form_is_caught():
    for name, text in RED_TEAM.items():
        got = findings(text, "extended/probe.py")
        assert got, (name, text)


def test_every_form_of_the_red_teams_second_read_and_this_cycles_is_caught():
    """E-328 B2-1, m2-1: each form planted alone is caught (the static half; the run-time half is the guard probe's)."""
    for name, text in {**RED_TEAM_2, **PLANTED_2}.items():
        got = findings(text, "scripts/probe.py")
        assert got, (name, text)
    assert "built:name" in findings(RED_TEAM_2["split_env"], "scripts/p.py")
    assert "built:name" in findings(RED_TEAM_2["fstring_import"], "scripts/p.py")
    assert "extended.topstep_audit (the module object)" in findings(RED_TEAM_2["getattr_audit_private"], "scripts/p.py")
    assert "spoof:__file__" in findings(RED_TEAM_2["spoof_main"], "scripts/p.py")
    assert "extended.topstep_audit (a store under it)" in findings(PLANTED_2["class_member_store"], "scripts/p.py")
    assert {"audit store:share", "audit store:min_lanes"} <= set(findings(RED_TEAM_2["audit_share_zero"], "scripts/p.py"))


def test_the_new_rules_leave_ordinary_code_alone():
    """The widened rules' negative controls: a literal import of an ordinary module, a store to `self.__file__`, a
    string join of ordinary pieces, the audit used as declared -- none is a finding."""
    for text in ("import importlib\nimportlib.import_module('json')\n",
                 "class R:\n    def __init__(self, f):\n        self.__file__ = f\n",
                 "x = '-'.join(['a', 'b'])\ny = f'{x}.csv'\n",
                 "from pathlib import Path\nG = Path('tests') / 'data' / 'lever_space_topstep_golden.json'\n",
                 "def f(n):\n    raise ValueError(f'a declared spec of extended.topstep_seeds.AUDIT_SPECS ({n})')\n",
                 "import sys\nsys.modules['json']\n",
                 "from extended import topstep_audit as TA\nfrom extended import topstep_seeds as TS\n"
                 "sp = TS.AUDIT_SPECS['q237_identity_rate']\n"
                 "with TA.Audit('q237_identity_rate') as au:\n    au.run(1)\nouts = au.results\n",
                 "from extended.topstep_audit import Audit\nwith Audit('q237_identity_rate') as au:\n    au.run(1)\n"):
        assert findings(text, "scripts/ok.py") == [], text


def test_a_planted_module_that_bypasses_the_audit_is_caught(tmp_path):
    _plant(tmp_path, {**PLANTED, **CLEAN})
    found = scan(tmp_path)
    caught = {rel for rel, _ in found}
    assert caught == set(PLANTED), (sorted(caught ^ set(PLANTED)))
    assert ("identity/run_kernel.py", "extended.topstep_kernel.walk") in found
    assert ("scripts/run_dynamic.py", "string:topstep_fast") in found
    assert ("extended/sub/run_rel2.py", "extended.topstep_fast.simulate") in found
    assert any(k not in ALLOW for k in found)


#: Q-238: the fix check's m3-1 forms (its `scan_probe3.py` table), each one form, each must be caught now
PLANTED_3 = {
    "slots_index": "def f(au):\n    return object.__getattribute__(au, type(au).__slots__[0])\n",
    "gc_referents": "import gc\ndef f(au):\n    return gc.get_referents(au)\n",
    "gc_referrers": "import gc\ndef f(x):\n    return gc.get_referrers(x)\n",
    "member_descriptor": "def f(au):\n    t = type(au)\n    return vars(t)[t.__slots__[0]].__get__(au)\n",
    "sys_modules_store": "import sys\nsys.modules['extended.topstep_audit'].compare_lanes = lambda *a: []\n",
    "sys_modules_store_imported": "import sys\nimport extended.topstep_audit\n"
                                  "sys.modules['extended.topstep_audit'].compare_lanes = None\n",
    "import_module_bound": "import importlib\nm = importlib.import_module('extended.topstep_audit')\nm.compare_lanes = None\n",
    "import_module_direct": "import importlib\nimportlib.import_module('extended.topstep_audit').tb_lane = None\n",
    "dunder_import_bound": "m = __import__('extended.topstep_audit', fromlist=['x'])\nm.first_difference = None\n",
    "globals_store": "from extended.topstep_audit import Audit\nAudit.run.__globals__['compare_lanes'] = None\n",
    "globals_update": "from extended import topstep_audit as TA\nTA.Audit.run.__globals__.update(compare_lanes=None)\n",
    "dep_keys_store": "from extended import three_way_keys\nthree_way_keys.uniforms = None\n",
    "dep_baseline_store": "from extended import three_way_baseline as TB\nTB.simulate = None\n",
    "dep_setattr": "import extended.three_way_fastkeys as F\nsetattr(F, 'coin_uniforms', None)\n",
    "sys_modules_pytest": "import sys\nsys.modules['_pytest'] = sys\n",
    "import_pytest_built": "import importlib\nimportlib.import_module('py' + 'test')\n",
    "import_pytest_plain": "import importlib\nimportlib.import_module('pytest')\n",
    "env_chr": "import os\nos.environ['PYTEST_CURRENT' + chr(95) + 'TEST'] = 'x'\n",
    "env_reversed": "import os\nos.environ['TSET_TNERRUC_TSETYP'[::-1]] = 'x'\n",
    "env_upper": "import os\nos.environ['pytest_current_test'.upper()] = 'x'\n",
    "module_chr": "import importlib\nimportlib.import_module('extended.topstep' + chr(95) + 'fast')\n",
    "module_replace": "import importlib\nimportlib.import_module('extended.topstep fast'.replace(' ', '_'))\n",
    "pkgutil_walk": "import pkgutil\nimport extended\nfor m in pkgutil.iter_modules(extended.__path__):\n    pass\n",
    # Q-238 fix round (the red team's m-2): the audit's lever TB side
    "srp_simulate": "from extended import survey_replay as SRP\nSRP.simulate = lambda *a, **k: None\n",
    "srp_replay": "from extended import survey_replay as SRP\nSRP.replay = None\n",
    "srp_replay_captured": "from extended import survey_replay as SRP\nSRP.REPLAY = None\n",
    "lp_path": "from extended import levers_path as LP\nLP.simulate_lockstep_path = None\n",
    "lp_setattr": "from extended import levers_path as LP\nsetattr(LP, 'LeverState', None)\n",
    "lp_method": "from extended import levers_path as LP\nLP.LeverState.reactivate = lambda *a: None\n",
    "srp_chained_tb": "from extended import survey_replay as SRP\nSRP.TB.replay = None\n",
}


def test_every_form_of_the_fix_checks_m3_1_is_caught():
    """Q-238 (the fix check's m3-1): each plain form that names no private member, planted alone, is caught."""
    for name, text in PLANTED_3.items():
        assert findings(text, "scripts/probe.py"), (name, text)
    assert "dunder:__globals__" in findings(PLANTED_3["globals_store"], "scripts/p.py")
    assert "store:a module object (sys.modules)" in findings(PLANTED_3["sys_modules_store"], "scripts/p.py")
    assert "store:a module object (a module bound by name)" in findings(PLANTED_3["import_module_bound"], "scripts/p.py")
    assert "extended.three_way_keys (a store under it)" in findings(PLANTED_3["dep_keys_store"], "scripts/p.py")
    assert "built:name" in findings(PLANTED_3["env_chr"], "scripts/p.py")
    assert "string:PYTEST_CURRENT_TEST (spelled)" in findings(PLANTED_3["env_reversed"], "scripts/p.py")
    assert "import:pytest" in findings(PLANTED_3["import_pytest_plain"], "scripts/p.py")
    for k in ("srp_simulate", "srp_replay", "srp_replay_captured", "srp_chained_tb"):
        assert "extended.survey_replay (a store under it)" in findings(PLANTED_3[k], "scripts/p.py"), k
    for k in ("lp_path", "lp_setattr", "lp_method"):
        assert "extended.levers_path (a store under it)" in findings(PLANTED_3[k], "scripts/p.py"), k


def test_the_m3_1_rules_leave_ordinary_code_alone():
    """The m3-1 rules' negative controls: a module loaded by path and registered, an ordinary attribute store, a
    command line running pytest, reads of the dependencies, an ordinary chr -- none is a finding."""
    for text in ("import importlib.util, sys\nspec = importlib.util.spec_from_file_location('x', 'x.py')\n"
                 "m = importlib.util.module_from_spec(spec)\nsys.modules[spec.name] = m\n",
                 "class C:\n    pass\nc = C()\nc.value = 1\n",
                 "import subprocess, sys\nsubprocess.run([sys.executable, '-m', 'pytest', '-q'])\n",
                 "from extended import three_way_keys as K\nfrom extended import three_way_baseline as TB\n"
                 "x = K.uniforms\ny = TB.simulate\n",
                 "s = 'a' + chr(10) + 'b'\n",
                 "cmd = f'python -m pytest {1}'\n"):
        assert findings(text, "scripts/ok.py") == [], (text, findings(text, "scripts/ok.py"))


# ------------------------------------------------------------------------------------------------ m-4: distinct streams

_STREAM = re.compile(r"default_rng\(\[int\((?:FX\.)?SEED\), (?:237|(?:FX\.)?FIXTURE_WORD), (\d+)\]\)")


def test_every_q237_test_stream_has_its_own_key():
    """Each in-file stream of Q-237's tests (and Q-238's: its cents check) reads its own third word, none a fixture
    variant's (0 .. 4) or a variant's sides stream (5 .. 9)."""
    seen: dict[int, str] = {}
    for f in ("tests/test_topstep_fast.py", "tests/test_topstep_kernel.py", "tests/topstep_lever_checks.py"):
        for k in _STREAM.findall((ROOT / f).read_text(encoding="utf-8")):
            k = int(k)
            assert k not in seen, (k, f, seen[k])
            assert k >= 10, (k, f)
            seen[k] = f
    assert len(seen) == 6, seen


MAC_ROW = ("extended/mac_assignments.py", "string:topstep_fast")
#: sha256 of the second ALLOW row's reason text (Q-268 n-1): a change to its words is a reviewed change, not a drift
MAC_ROW_SHA = "07f8dc00f644a0bbc6954e371101877c56c30b37926cf57af5dce42877d41834"


def test_the_mac_schemas_allow_row_is_pinned_in_text_and_scope():
    """Q-268 n-1 (Q-265 fix check): the row is keyed by kind (`string:topstep_fast`), so any later dynamic-import string
    in `extended/mac_assignments.py` would pass under it. Pinned three ways: the row's reason text by sha256 (a change
    to what was reviewed fails here), the file's string constants containing `topstep_fast` are exactly the one path of
    the reviewed check, and the file imports or calls nothing of the fast path or the audit (no import of a module
    whose name holds `topstep_fast`, `three_way_fastkeys` or `audit`; no `import_module`/`__import__`/`importlib`)."""
    import hashlib
    assert hashlib.sha256(ALLOW[MAC_ROW].encode("utf-8")).hexdigest() == MAC_ROW_SHA
    tree = ast.parse((ROOT / MAC_ROW[0]).read_text(encoding="utf-8"))
    strings = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
               and "topstep_fast" in n.value}
    assert strings == {"identity/topstep_fast_levers_identity.py"}, strings
    names: list[str] = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            names += [n.module or ""] + [a.name for a in n.names]
        elif isinstance(n, ast.Name):
            names.append(n.id)
        elif isinstance(n, ast.Attribute):
            names.append(n.attr)
    bad = [x for x in names if re.search(r"topstep_fast|three_way_fastkeys|audit|import_module|__import__|importlib", x)]
    assert not bad, bad


def test_the_mac_row_pin_catches_a_planted_dynamic_import_string():
    """The positive control: a planted `extended.topstep_fast` constant breaks the exact-set assertion's premise."""
    planted = ast.parse('X = "identity/topstep_fast_levers_identity.py"\n_PLANT = "extended.topstep_fast"\n')
    strings = {n.value for n in ast.walk(planted) if isinstance(n, ast.Constant) and isinstance(n.value, str)
               and "topstep_fast" in n.value}
    assert strings != {"identity/topstep_fast_levers_identity.py"}


def test_an_import_of_a_plugin_module_from_non_test_code_is_pytest_loaded():
    """Q-266a (the red team's m-5): an import of either pytest plugin module of this repository, by any form, is
    `import:pytest`; naming one in a string (a `-p` argument) or importing a sibling is not."""
    forms = ("import extended.fasttier_report\n", "import extended.fasttier_parity_plugin as P\n",
             "from extended import fasttier_report\n", "from extended import fasttier_parity_plugin as P\n",
             "from extended.fasttier_report import outcome_of\n", "from . import fasttier_parity_plugin\n",
             "from .fasttier_report import outcome_of\n",
             "import importlib\nimportlib.import_module('extended.fasttier_parity_plugin')\n",
             "__import__('extended.fasttier_report')\n")
    for text in forms:
        assert "import:pytest" in findings(text, "extended/x.py"), text
        assert "import:pytest" in findings(text, "scripts/x.py"), text
    for text in ("from extended import fasttier_parity\n", "PLUGIN = 'extended.fasttier_parity_plugin'\n",
                 "import extended.fasttier_xdist\n", "from extended.fasttier_parity import PLUGIN\n"):
        assert "import:pytest" not in findings(text, "extended/x.py"), text
    rel = "extended/fasttier_parity_plugin.py"                      # the one non-test importer, allowed by name
    assert "import:pytest" in findings((ROOT / rel).read_text(encoding="utf-8"), rel)
    assert (rel, "import:pytest") in ALLOW

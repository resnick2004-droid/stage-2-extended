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
  pytest loaded as well as its variable).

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
HELPERS = ("topstep_admission_checks", "topstep_fast_checks", "topstep_identity_smoke")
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
    ("scripts/run_clean.py", "string:PYTEST_CURRENT_TEST"):
        "run_clean names pytest's variable to refuse a run carrying it and to strip it from the command's environment "
        "(E-328 m2-1); it never sets it",
    ("docs/reviews/scripts/redteam/rt_cal2.py", "spoof:sys.argv"):
        "a red-team scratch script that sets its own argv before importing a calibration script it drives; it reaches "
        "nothing of the fast path, its kernel or the audit (its only finding)",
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
        return [x for v in node.values for x in (_pieces(v) if isinstance(v, ast.Constant) else [None])]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [x for v in node.elts for x in _pieces(v)]
    return [None]


def _built(parts: list[str | None]) -> bool:
    """A built name to flag: its literal parts, in order, spell a named string, or a part ends in a piece."""
    lit = [x for x in parts if x is not None]
    joined = "".join(lit)
    return any(n in joined for n in NAMED_STRINGS + PRIVATE_NAMES) or any(x.endswith(PIECES) for x in lit)


def findings(text: str, rel: str = "scripts/x.py") -> list[str]:
    """The ways one module's source reaches the fast path or its kernel outside the audit (see the docstring)."""
    with warnings.catch_warnings():               # another module's escape sequences are not this scan's concern
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(text)
    out: list[str] = []
    alias: dict[str, str] = {}                    # a dotted local name -> the guarded (or protected) module it names
    fromnames: dict[str, str] = {}                # a public name from-imported of a protected module -> it
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[-1] in HELPERS:
                    out.append(f"helper:{a.name.split('.')[-1]}")
                if a.name.split(".")[0] in ("pytest", "_pytest"):
                    out.append("import:pytest")
                if _canon(a.name) in GUARDED or _canon(a.name) in PROTECTED:
                    alias[a.asname or a.name] = _canon(a.name)
        elif isinstance(node, ast.ImportFrom):
            mod = _canon(_resolve(rel, node.module, node.level))
            if not node.level and (node.module or "").split(".")[0] in ("pytest", "_pytest"):
                out.append("import:pytest")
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


# ------------------------------------------------------------------------------------------------ m-4: distinct streams

_STREAM = re.compile(r"default_rng\(\[int\(SEED\), (?:237|FIXTURE_WORD), (\d+)\]\)")


def test_every_q237_test_stream_has_its_own_key():
    """Each in-file stream of Q-237's tests reads its own third word, none a fixture variant's (0 .. 4) or a variant's
    sides stream (5 .. 9)."""
    seen: dict[int, str] = {}
    for f in ("tests/test_topstep_fast.py", "tests/test_topstep_kernel.py"):
        for k in _STREAM.findall((ROOT / f).read_text(encoding="utf-8")):
            k = int(k)
            assert k not in seen, (k, f, seen[k])
            assert k >= 10, (k, f)
            seen[k] = f
    assert len(seen) == 5, seen

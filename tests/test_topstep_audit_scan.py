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
- a **store into the audit module** or a read of its private names (`TA.TF2 = ...`, `TA._RUN`).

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


_BY_LAST = {m.split(".")[-1]: m for m in (*GUARDED, AUDIT_MODULE)}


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


def findings(text: str, rel: str = "scripts/x.py") -> list[str]:
    """The ways one module's source reaches the fast path or its kernel outside the audit (see the docstring)."""
    with warnings.catch_warnings():               # another module's escape sequences are not this scan's concern
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(text)
    out: list[str] = []
    alias: dict[str, str] = {}                    # a dotted local name -> the guarded (or the audit) module it names
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[-1] in HELPERS:
                    out.append(f"helper:{a.name.split('.')[-1]}")
                if _canon(a.name) in GUARDED or _canon(a.name) == AUDIT_MODULE:
                    alias[a.asname or a.name] = _canon(a.name)
        elif isinstance(node, ast.ImportFrom):
            mod = _canon(_resolve(rel, node.module, node.level))
            for a in node.names:
                full = _canon(f"{mod}.{a.name}" if mod else a.name)
                if a.name in HELPERS or (mod or "").split(".")[-1] in HELPERS:
                    out.append(f"helper:{a.name if a.name in HELPERS else mod.split('.')[-1]}")
                if full in GUARDED or full == AUDIT_MODULE:
                    alias[a.asname or a.name] = full
                elif mod in GUARDED and a.name not in SAFE[mod]:
                    out.append(f"{mod}.{a.name}")
                elif mod == AUDIT_MODULE and a.name.startswith("_"):
                    out.append(f"{mod}.{a.name}")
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
            if mod == AUDIT_MODULE:
                if store or name.startswith("_"):
                    out.append(f"{mod}.{name}")
            elif store or name not in SAFE[mod]:
                out.append(f"{mod}.{name}")
        elif mod != AUDIT_MODULE:
            out.append(f"{mod} (the module object)")
    docs = _docstrings(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            for s in NAMED_STRINGS:
                if s in node.value:
                    out.append(f"string:{s}")
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg in MUTANT_KEYWORDS:
                    out.append(f"keyword:{kw.arg}")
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

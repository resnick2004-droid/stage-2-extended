"""Q-237 (E-319 (2)(b); the lead's ruling 1 of 2026-11-30): **every run on the vectorised Topstep path carries the
standing sampled TB audit.** A static scan: no module outside `tests/` and `extended/topstep_*.py` may call the fast
path (`extended.topstep_fast.simulate`) or its compiled kernel (`extended.topstep_kernel`'s `walk`, `walk_ib`,
`uniforms`, `make`) directly; it goes through `extended.topstep_audit.Audit`, which re-runs a declared sample of lanes
on TB and refuses on any difference. `topstep_fast.py` itself is not changed (the identity is pinned to 8f670fd).

**The scan** (an AST walk of every `.py` under the repository, `vendor/`, `tests/`, `.git` and caches excepted, so a new
untracked module is read too): the names a module binds to either module (`import extended.topstep_fast as X`,
`from extended import topstep_fast as X`, `from extended.topstep_fast import simulate as s`), the calls through them,
and any string naming either module handed to a dynamic import (`importlib.import_module`, `__import__`) -- the last
refused outright, since its calls cannot be read.

**The allow-list** holds the scripts that compare the fast path with TB on every lane they run, or only time it on
synthetic fixtures; each entry names its reason, and an entry that no longer matches a finding fails the test, so the
list cannot go stale.

**The positive control**: modules planted in a temporary tree -- a direct call, an aliased import, a from-import, the
kernel, a dynamic import -- are each caught; a module that runs through `Audit` is not.
"""
from __future__ import annotations

import ast
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARDED = {"extended.topstep_fast": {"simulate"},
           "extended.topstep_kernel": {"walk", "walk_ib", "uniforms", "make"}}
SKIP_DIRS = {"vendor", "tests", ".git", "__pycache__", ".pytest_cache", "node_modules"}

#: (file, the guarded call as `module.name`): why it stands
ALLOW = {
    ("scripts/topstep_fast_identity.py", "extended.topstep_fast.simulate"):
        "Q-237's identity on the registered jobs: every lane it runs on the fast path is run on TB and compared at "
        "tolerance zero (a full audit, not a sample); its run is pinned at 8f670fd and watched under the lock",
    ("scripts/topstep_fast_bench.py", "extended.topstep_fast.simulate"):
        "Q-237 step (a)'s rate bench on synthetic fixtures only (no bar, no result): it compares with TB lane for lane "
        "or times the path alone, and its output is a measurement, never a reading",
}


def _exempt(rel: str) -> bool:
    parts = rel.split("/")
    return parts[0] in SKIP_DIRS or (len(parts) == 2 and parts[0] == "extended" and parts[1].startswith("topstep_"))


def findings(text: str) -> list[str]:
    """The guarded calls one module's source makes outside the audit: `module.name` each, or `dynamic:<module>`."""
    with warnings.catch_warnings():               # another module's escape sequences are not this scan's concern
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(text)
    mods: dict[str, str] = {}                     # local name -> guarded module
    funcs: dict[str, str] = {}                    # local name -> guarded module.name
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in GUARDED:
                    if a.asname:
                        mods[a.asname] = a.name
                    else:
                        mods[a.name] = a.name      # used as extended.topstep_fast.x
        elif isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                full = f"{node.module}.{a.name}"
                if full in GUARDED:               # from extended import topstep_fast [as X]
                    mods[a.asname or a.name] = full
                elif node.module in GUARDED and a.name in GUARDED[node.module]:
                    funcs[a.asname or a.name] = f"{node.module}.{a.name}"
                elif node.module in GUARDED and a.name == "*":
                    out.append(f"{node.module}.*")
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Name) and f.id in funcs:
            out.append(funcs[f.id])
        elif isinstance(f, ast.Attribute):
            base = ast.unparse(f.value)
            mod = mods.get(base)
            if mod is not None and f.attr in GUARDED[mod]:
                out.append(f"{mod}.{f.attr}")
            name = ast.unparse(f)
            if name in ("importlib.import_module",) or (isinstance(f.value, ast.Name) and f.attr == "import_module"):
                out += _dynamic(node)
        if isinstance(f, ast.Name) and f.id in ("__import__", "import_module"):
            out += _dynamic(node)
    return sorted(set(out))


def _dynamic(call: ast.Call) -> list[str]:
    got = []
    for a in call.args:
        if isinstance(a, ast.Constant) and isinstance(a.value, str):
            for m in GUARDED:
                if a.value == m or a.value.endswith(m.split(".")[-1]):
                    got.append(f"dynamic:{m}")
    return got


def scan(root: Path) -> dict[tuple[str, str], None]:
    out: dict[tuple[str, str], None] = {}
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in rel.split("/")[:-1]) or _exempt(rel):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        try:
            for f in findings(text):
                out[(rel, f)] = None
        except SyntaxError:
            continue
    return out


def test_no_module_runs_the_fast_path_outside_the_audit():
    found = scan(ROOT)
    bypass = sorted(k for k in found if k not in ALLOW)
    assert not bypass, f"calls the fast path or its kernel outside topstep_audit.Audit: {bypass}"


def test_the_allow_list_is_not_stale():
    found = scan(ROOT)
    stale = sorted(k for k in ALLOW if k not in found)
    assert not stale, stale


# ------------------------------------------------------------------------------------------------ the positive control

PLANTED = {
    "extended/run_direct.py": "from extended import topstep_fast as TF2\n"
                              "def go(*a, **k):\n    return TF2.simulate(*a, **k)\n",
    "scripts/run_aliased.py": "import extended.topstep_fast as fastpath\n"
                              "out = fastpath.simulate(1, 2, 3)\n",
    "scripts/run_dotted.py": "import extended.topstep_fast\n"
                             "out = extended.topstep_fast.simulate(1, 2, 3)\n",
    "extended/run_from.py": "from extended.topstep_fast import simulate as sim\n"
                            "def go():\n    return sim()\n",
    "identity/run_kernel.py": "from extended import topstep_kernel as KN\n"
                              "v = KN.walk(None, 0, 1, None, None, 1.0, False)\n",
    "scripts/run_dynamic.py": "import importlib\n"
                              "m = importlib.import_module('extended.topstep_fast')\n",
}
CLEAN = {
    "scripts/run_audited.py": "from extended import topstep_audit as TA\n"
                              "def go(au, *a, **k):\n    return au.run(*a, **k)\n",
    "extended/topstep_helper.py": "from extended import topstep_fast as TF2\nr = TF2.simulate()\n",   # exempt by name
}


def test_a_planted_module_that_bypasses_the_audit_is_caught(tmp_path):
    for rel, text in {**PLANTED, **CLEAN}.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    found = scan(tmp_path)
    caught = {rel for rel, _ in found}
    assert caught == set(PLANTED), (sorted(caught), sorted(PLANTED))
    assert ("identity/run_kernel.py", "extended.topstep_kernel.walk") in found
    assert ("scripts/run_dynamic.py", "dynamic:extended.topstep_fast") in found
    # the real tree's scan plus one planted bypass fails the guard's own rule
    assert any(k not in ALLOW for k in found)

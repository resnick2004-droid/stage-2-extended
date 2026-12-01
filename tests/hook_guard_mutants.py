"""Mutation probes of E-306's two guards, Q-231's preflight and Q-232's configuration scrub. Not collected by
pytest; run by hand when the root conftest's scrub, `extended/git_env.py`, `scripts/pre-commit` or
`scripts/hook_preflight.py` change:

    python tests/hook_guard_mutants.py            # prints KILLED / SURVIVED per mutant and the count
    python tests/hook_guard_mutants.py G1 G2      # only the mutants with these ids

Each mutant replaces exact texts (each found exactly once) in one file, runs the tests that guard it (`-x`), and
restores the file in a `finally` -- its sha256 is checked after every mutant and at the end. A mutant is KILLED when
the selected tests fail.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CF = "conftest.py"
GE = "extended/git_env.py"
HK = "scripts/pre-commit"
PF = "scripts/hook_preflight.py"
ENV_T = ["tests/test_git_env.py"]
HOOK_T = ["tests/test_git_hook_verdicts.py", "-k", "index or staged or unstaged or preflight"]
PF_T = ["tests/test_hook_preflight.py"]
CFG_T = ["tests/test_git_hook_verdicts.py", "-k", "configuration"]

#: (id and what, file, [(old, new), ...], the tests)
MUTANTS = [
    ("G1 the env scrub skipped (at load and before each test)", CF,
     [("GIT_ENV.scrub()                                       # E-306: before any test module is imported",
       "pass"),
      ("    GIT_ENV.scrub()                                   # E-306: before the test's fixtures", "    pass  #")],
     ENV_T),
    ("G1b the helper removes nothing", GE,
     [("    return n in REPO_VARS or n in CONFIG_VARS or CONFIG_PAIR.fullmatch(n) is not None", "    return False")],
     ENV_T),
    ("G1c the helper keeps the configuration variables (Q-232)", GE,
     [("    return n in REPO_VARS or n in CONFIG_VARS or CONFIG_PAIR.fullmatch(n) is not None",
       "    return n in REPO_VARS")], ENV_T),
    ("G1d the helper keeps the counted pairs (Q-232)", GE,
     [("    return n in REPO_VARS or n in CONFIG_VARS or CONFIG_PAIR.fullmatch(n) is not None",
       "    return n in REPO_VARS or n in CONFIG_VARS")], ENV_T),
    ("G2 the index-tree comparison skipped (after the preflight and after the fast tier)", HK,
     [('    check_index "the preflight"\n', "    :\n"), ('check_index "the fast tier (exit $FT_RC)"\n', ":\n")],
     HOOK_T),
    ("G2b the comparison made after the preflight only", HK,
     [('check_index "the fast tier (exit $FT_RC)"\n', ":\n")], HOOK_T),
    ("G3 the hook skips the configuration variables (Q-232)", HK,
     [("unset GIT_CONFIG_PARAMETERS GIT_CONFIG_COUNT\n", ":\n"),
      ('    unset "$_cfg"\n', "    :\n")], CFG_T),
    ("G3b the hook clears the count and git -c's, not the pairs (Q-232)", HK,
     [('    unset "$_cfg"\n', "    :\n")], CFG_T),
    ("P1 the scan files not added to the list", PF, [("    for rel in scan_files(root):", "    for rel in []:")], PF_T),
    ("P2 the run does not stop at the first failure", PF,
     [('PYTEST = ("-m", "pytest", "-o", "addopts=", "-q", "-x",', 'PYTEST = ("-m", "pytest", "-o", "addopts=", "-q",')],
     PF_T),
    ("P3 the hook ignores a failed preflight", HK, [('    if [ "$PF_RC" -ne 0 ]; then', "    if false; then")], HOOK_T),
    ("P4 a missing declared file passes", PF,
     [('            raise PreflightMissing(f"the preflight\'s declared file {rel} is not in the tree")', "            continue")],
     PF_T),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    originals = {f: sha(ROOT / f) for f in {m[1] for m in MUTANTS}}
    killed, survived = [], []
    only = sys.argv[1:]
    for mid, f, edits, sel in MUTANTS:
        if only and mid.split()[0] not in only:
            continue
        path = ROOT / f
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        crlf = "\r\n" in text
        s = text.replace("\r\n", "\n")
        for old, new in edits:
            n = s.count(old)
            if n != 1:
                print(f"BAD MUTANT {mid}: its text is found {n} times in {f}")
                return 2
            s = s.replace(old, new)
        try:
            path.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
            out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-o", "addopts=", "-p", "no:cacheprovider",
                                  *sel], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
        finally:
            path.write_bytes(raw)
        if sha(path) != originals[f]:
            print(f"RESTORE FAILED for {f}")
            return 3
        ok = out.returncode == 1 and " failed" in out.stdout
        (killed if ok else survived).append(mid)
        last = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else ""
        print(f"{'KILLED' if ok else 'SURVIVED'}  {mid}  (exit {out.returncode}; {last})", flush=True)
    for f, h in originals.items():
        if sha(ROOT / f) != h:
            print(f"RESTORE FAILED for {f}")
            return 3
    print(f"{len(killed)} killed, {len(survived)} survived of {len(killed) + len(survived)} run "
          f"({len(MUTANTS)} defined): {survived}")
    return 0 if not survived else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Mutation probes of Q-218's decimal-aware seed scans (`extended/seed_literal.py` and every scan that uses it). Not
collected by pytest; run by hand when the helper or a scan changes:

    python tests/seed_scan_mutants.py            # prints KILLED / SURVIVED per mutant and the count
    python tests/seed_scan_mutants.py S1 H2      # only the mutants with these ids

Each `S` mutant reverts one scan to its matching before Q-218 (a substring, `git grep -w`, a regex `\\b`, or the
digit-only lookarounds); each `H` mutant breaks the helper (the full stop over-excluded after or before, the decimal
exclusions dropped, a streamed chunk's context dropped). A mutant replaces exact texts (each found exactly once) in one
file, runs the tests of `tests/test_seed_literal_boundary.py` that guard it (`-x`), and restores the file in a
`finally` -- its sha256 is checked after every mutant and at the end. A mutant is KILLED when the selected tests fail.
The old texts are written here by concatenation where they would otherwise hold a block's digits.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = "tests/test_seed_literal_boundary.py"
SL = "extended/seed_literal.py"
OLD_WORD_BYTES = 'pat = re.compile(rb"\\b" + str(_PREFIX).encode() + rb"[0-9]\\b")'
NEW_WORD_BYTES = 'pat = SL.compiled(f"{_PREFIX}[0-9]", word=True, binary=True)'
NEW_LINE = 'if line and SL.grep_line_holds(line, f"{_PREFIX}[0-9]", word=True)]'
NEW_OCC = 'pat = SL.compiled(str(seed), word=True, binary=True)'
OLD_OCC = 'pat = re.compile(rb"\\b" + str(seed).encode() + rb"\\b")'
NEW_OF = 'pats = {s: (str(s).encode(), SL.compiled(str(s), word=True, binary=True)) for s in seeds}'
OLD_OF = 'pats = {s: (str(s).encode(), re.compile(rb"\\b" + str(s).encode() + rb"\\b")) for s in seeds}'
LINE_SCANS = ("test_bon_draft", "test_rd05_draft", "test_rl3_draft", "test_three_way_design")


def node(name: str) -> list[str]:
    return [f"{T}::{name}"]


#: (id and what, file, [(old, new), ...], the tests)
MUTANTS = [
    # ---------------------------------------------------------------------------------------------- the helper
    ("H1 the full stop over-excluded after a seed", SL,
     [('AFTER = r"(?![0-9])(?!\\.[0-9])"', 'AFTER = r"(?![0-9])(?!\\.)"'),
      ('WORD_AFTER = r"(?![A-Za-z0-9_])(?!\\.[0-9])"', 'WORD_AFTER = r"(?![A-Za-z0-9_])(?!\\.)"')], [T]),
    ("H2 the decimal exclusions dropped (the old digit and word boundaries)", SL,
     [('BEFORE = r"(?<![0-9])(?<![0-9]\\.)"', 'BEFORE = r"(?<![0-9])"'),
      ('AFTER = r"(?![0-9])(?!\\.[0-9])"', 'AFTER = r"(?![0-9])"'),
      ('WORD_BEFORE = r"(?<![A-Za-z0-9_])(?<![0-9]\\.)"', 'WORD_BEFORE = r"(?<![A-Za-z0-9_])"'),
      ('WORD_AFTER = r"(?![A-Za-z0-9_])(?!\\.[0-9])"', 'WORD_AFTER = r"(?![A-Za-z0-9_])"')], [T]),
    ("H3 a full stop over-excluded before a seed", SL,
     [('BEFORE = r"(?<![0-9])(?<![0-9]\\.)"', 'BEFORE = r"(?<![0-9])(?<!\\.)"'),
      ('WORD_BEFORE = r"(?<![A-Za-z0-9_])(?<![0-9]\\.)"', 'WORD_BEFORE = r"(?<![A-Za-z0-9_])(?<!\\.)"')], [T]),
    ("H4 a streamed chunk read without the context after it", SL,
     [("        win = tail + buf + ahead[:RIGHT]", "        win = tail + buf")], [T]),
    ("H5 a streamed chunk read without the context before it", SL,
     [("        tail = (tail + buf)[-LEFT:]", '        tail = b""')], [T]),
    # ---------------------------------------------------------------------------------------------- each scan
    ("S1 T-11 reverted to its substring scan", "tests/test_family_o_runner.py",
     [("    return [h for h in stray if SL.file_holds(Path(root) / h, T11_PATTERN)]", "    return stray")],
     node("test_family_o_t11")),
    *[(f"S2-{n} {n}'s line scan reverted to git grep -w", f"tests/{n}.py", [(NEW_LINE, "if line]")],
       node(f"test_the_line_and_working_scans[{n}]")) for n in LINE_SCANS],
    *[(f"S3-{n} {n}'s working scan reverted to a regex \\b", f"tests/{n}.py", [(NEW_WORD_BYTES, OLD_WORD_BYTES)],
       node(f"test_the_line_and_working_scans[{n}]")) for n in LINE_SCANS],
    ("S4 H4's tracked scan reverted to git grep -w", "tests/test_h4_draft.py",
     [("\n            and SL.file_holds(Path(repo) / line.strip(), _BLOCK_CORE, word=True)}", "}")],
     node("test_h4_draft_scans")),
    ("S5 H4's working scan reverted to a regex \\b", "tests/test_h4_draft.py",
     [("        return SL.stream_holds(fh, _BLOCK_CORE, word=True, chunk=chunk)",
       '        return re.search(_BLOCK_RE.encode("ascii"), fh.read()) is not None')],
     node("test_h4_draft_scans")),
    ("S6 breakeven-fidelity-2's scan reverted to its digit-only lookarounds", "tests/test_breakeven_fidelity_2.py",
     [('BLOCK = SL.compiled("' + "2026" + '226[0-9]")', 'BLOCK = re.compile(r"(?<!\\d)' + "2026" + '226\\d(?!\\d)")')],
     node("test_breakeven_fidelity_2_scan")),
    ("S7 the early look's scan reverted to git grep -w (working tree and refs)", "tests/test_early_look.py",
     [("        if (SL.file_holds(Path(root) / p, core, word=True) if where == \"working tree\"\n"
       "                else SL.blob_holds(root, where, p, core, word=True)):", "        if True:")],
     node("test_early_look_scan")),
    ("S7b the early look's refs reverted to git grep -w (the working tree kept)", "tests/test_early_look.py",
     [("                else SL.blob_holds(root, where, p, core, word=True)):", "                else True):")],
     node("test_early_look_scan")),
    ("S8 Q-126's working-tree scan reverted to git grep -w", "tests/test_q126_draft.py",
     [("\n            and SL.file_holds(Path(root) / p, SEED_PATTERN, word=True)]", "]")],
     node("test_q126_draft_scan")),
    ("S8b Q-126's refs scan reverted to git grep -w", "tests/test_q126_draft.py",
     [("        if not _allowed(path) and SL.blob_holds(root, ref, path, SEED_PATTERN, word=True):",
       "        if not _allowed(path):")], node("test_q126_draft_scan")),
    ("S9 Q-18's scan reverted to its substring regex", "tests/test_p14_validation.py",
     [("    pat = SL.compiled(SL.alternation(SEEDS))", '    pat = re.compile("|".join(SEEDS))')],
     node("test_p14_validation_scan")),
    ("S10 Q-18b's scan reverted to its substring test", "tests/test_p14_validation_b.py",
     [("        if SEED in text and SL.holds(text, SEED):", "        if SEED in text:")],
     node("test_p14_validation_b_scan")),
    ("S11 PP's per-seed scan reverted to a regex \\b", "tests/test_pp_draft.py", [(NEW_OCC, OLD_OCC)],
     node("test_the_per_seed_occurrence_scans[test_pp_draft]")),
    ("S12 RD-01's per-seed scan reverted to a regex \\b", "tests/test_rd_firms_draft.py", [(NEW_OCC, OLD_OCC)],
     node("test_the_per_seed_occurrence_scans[test_rd_firms_draft]")),
    ("S13 RD-01's one-pass scan reverted to a regex \\b", "tests/test_rd_firms_draft.py", [(NEW_OF, OLD_OF)],
     node("test_the_one_pass_occurrence_scans[test_rd_firms_draft]")),
    ("S14 RD-03's one-pass scan reverted to a regex \\b", "tests/test_rd03_draft.py", [(NEW_OF, OLD_OF)],
     node("test_the_one_pass_occurrence_scans[test_rd03_draft]")),
    ("S15 RD-04's one-pass scan reverted to a regex \\b", "tests/test_rd04_draft.py", [(NEW_OF, OLD_OF)],
     node("test_the_one_pass_occurrence_scans[test_rd04_draft]")),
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
        why = next((ln.strip() for ln in out.stdout.splitlines() if ln.startswith("E ")), "")[:160]
        print(f"{'KILLED' if ok else 'SURVIVED'}  {mid}  (exit {out.returncode}; {last})  {why}", flush=True)
    for f, h in originals.items():
        if sha(ROOT / f) != h:
            print(f"RESTORE FAILED for {f}")
            return 3
    print(f"{len(killed)} killed, {len(survived)} survived of {len(killed) + len(survived)} run "
          f"({len(MUTANTS)} defined): {survived}")
    return 0 if not survived else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Q-265: the git-ignored inputs a run's checkout is supplied with by **rebuilding them in the checkout**, on the
machine's own bars -- one table, each file's builder and pinned sha256; never committed, pushed or shipped.

    from extended import mac_supply as MS
    MS.closure(["results/s1_range.csv"])      # [q121's Supplied, s1's Supplied]: dependencies first
    MS.touches_supply("results/s1_range.csv.gz")  # True: a supplied file, in any shipped form
    MS.mismatch_words(item, data)             # a refusal's words: hashes only, with the line-ending diagnosis

**Why.** `results/s1_range.csv` (S1's range, Q-171) and the file it is built from, Q-121's
`results/q121_vol_descriptive_a1.csv`, are licensed-price derivatives (E-179, E-245): git-ignored, never committed.
The PC's clean checkouts get S1's file from the main tree through `scripts/run_clean.py --supply`; a second machine
(the Mac) has no main-tree copy, and git cannot carry one. So `run_clean.py --build-supply <path>` rebuilds each
named file -- and every file it needs, first (`closure`) -- inside the new checkout, **before** the command, with the
checkout's own builder script at the run's commit, under the same clean-run marker and the same run lock, and the
command runs only when every rebuilt file's **raw sha256 equals its pin** below, its manifest is this checkout's
(its sha256, its name, the checkout's commit, clean, this clean run's name) and its own verifier passes (`verifier`:
`s1_range` -- `extended.s1_range.load_range`, the loader every consumer reads S1 through, run from run_clean's own
tree). Any difference refuses the run before the command, said **as hashes only** (`mismatch_words`). The rebuilt
files are made read-only and recorded in the supply record beside the log, exactly as a copied supply is (Q-230):
re-checked after the command, never collected, never shipped (`touches_supply`: the agent refuses to put any form of
one on a branch, and the assignment schema refuses one as an output).

**The pins.** Each sha256 is the file the PC's clean run wrote, as its row records it: Q-121's (E-177; also
`scripts/s1_range.py`'s `Q121_SHA256`, which that script itself enforces) and S1's (E-240, E-245; the F-13 draft's
S1 row; also `extended.s1_range.PINNED_SHA256`, which `load_range` enforces). `tests/test_mac_supply.py` holds the
table equal to both.

**The line convention, declared and applied at write time (the lead's ruling on Q-265, 2026-12-04).** Both pinned
files were written on the PC (Windows), where the vendored writer's `DataFrame.to_csv` ends lines with `os.linesep`
-- CRLF; the lead's byte count on the PC found every line of both ending CRLF. A rebuild on macOS would end them LF.
So each file declares its convention (`linesep`: `crlf` for both), and run_clean runs its builder through
`scripts/run_with_linesep.py --linesep <it>`, which sets `os.linesep` before the builder runs: pandas then writes the
declared line endings itself, and the manifest's sha256 is computed over those very bytes. **Nothing is ever converted
after the fact**: the pin is compared with the raw bytes written, and a file whose bytes differ only in their line
endings is refused like any other. `mismatch_words` only diagnoses, in hashes, whether the bytes would equal the pin
with their line endings in the other form (so the lead knows whether the content agrees) -- never an acceptance.

Light: the standard library only.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

MANIFEST_SUFFIX = ".manifest.json"
GZ_SUFFIX = ".gz"
VERIFIERS = ("manifest", "s1_range")


class SupplyError(ValueError):
    """A supply that cannot be planned (an unknown file, a cycle)."""


@dataclass(frozen=True)
class Supplied:
    #: the file, `results/<name>.csv`, git-ignored in this repository (E-179, E-245)
    path: str
    #: the builder, run as `python <builder...>` inside the run's checkout (its own script at the run's commit)
    builder: tuple[str, ...]
    #: the pinned raw sha256 of the file as the PC's clean run wrote it
    sha256: str
    #: the rows (and the code constants) that pin it
    pinned_by: str
    #: the supplied files its builder reads, built first
    needs: tuple[str, ...] = ()
    #: `manifest` (the manifest checks only) or `s1_range` (also `extended.s1_range.load_range`)
    verifier: str = "manifest"
    #: the line convention the pinned file was written in, applied at write time (`LINESEPS`); undeclared is refused
    linesep: str | None = None


#: the declared line conventions (`scripts/run_with_linesep.py`'s)
LINESEPS = ("crlf", "lf")
#: where both pins' convention is declared
CRLF_RULING = ("the lead's ruling on Q-265, 2026-12-04: the pinned file was written on the PC and every line ends CRLF "
               "(the lead's byte count)")

#: the one table: every file a run may be supplied with by a rebuild
SUPPLY: dict[str, Supplied] = {s.path: s for s in (
    Supplied(path="results/q121_vol_descriptive_a1.csv", builder=("scripts/vol_descriptive.py",),
             sha256="f1cbb7b88f412fa98c5c8e5fb983e6d70242a9a65b90a9cf6d296064d7a34e26",
             pinned_by="E-177 (scripts/s1_range.py Q121_SHA256); its line convention: " + CRLF_RULING,
             linesep="crlf"),
    Supplied(path="results/s1_range.csv", builder=("scripts/s1_range.py",),
             sha256="a9fb2b6ff616de4c9b1036ee016774313c684e6a7d8d4e26dbe04f9525feffe6",
             pinned_by="E-240, E-245 (the F-13 draft's S1 row; extended.s1_range.PINNED_SHA256); its line convention: "
                       + CRLF_RULING,
             needs=("results/q121_vol_descriptive_a1.csv",), verifier="s1_range", linesep="crlf"),
)}


def closure(names) -> list[Supplied]:
    """The files `names` and every file they need, each once, dependencies first; SupplyError for an unknown name or a
    cycle. Read from `SUPPLY` at call time."""
    table = SUPPLY
    out: list[Supplied] = []
    state: dict[str, str] = {}

    def visit(p: str, chain: tuple[str, ...]) -> None:
        if p not in table:
            raise SupplyError(f"{p!r} is not a suppliable file ({sorted(table)})")
        if state.get(p) == "done":
            return
        if state.get(p) == "open":
            raise SupplyError(f"the supply table has a cycle: {' -> '.join(chain + (p,))}")
        state[p] = "open"
        for q in table[p].needs:
            visit(q, chain + (p,))
        state[p] = "done"
        out.append(table[p])

    for n in names:
        visit(n, ())
    return out


def forms(path: str) -> set[str]:
    """Every name a supplied file could be shipped under: itself, its manifest, its compressed form."""
    return {path, path + MANIFEST_SUFFIX, path + GZ_SUFFIX, path + MANIFEST_SUFFIX + GZ_SUFFIX}


def touches_supply(path: str) -> bool:
    """True when `path` is a supplied file (in `SUPPLY`) in any shipped form."""
    return any(path in forms(p) for p in SUPPLY)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def other_eol(data: bytes) -> tuple[str, bytes] | None:
    """`data` with its line endings in the other form -- LF as CRLF, or CRLF as LF -- and that form's name; None when
    the bytes mix the two or hold a bare CR (no single other form)."""
    crlf = data.count(b"\r\n")
    if crlf == 0 and b"\r" not in data:
        return "CRLF", data.replace(b"\n", b"\r\n")
    if crlf == data.count(b"\n") and crlf == data.count(b"\r"):
        return "LF", data.replace(b"\r\n", b"\n")
    return None


def mismatch_words(item: Supplied, data: bytes) -> str:
    """Why the rebuilt bytes `data` of `item` are refused: hashes only (no byte of the file), and whether the bytes
    would equal the pin with their line endings in the other form -- a diagnosis, never an acceptance."""
    got = sha256(data)
    words = f"its raw sha256 is {got}, not the pinned {item.sha256} ({item.pinned_by})"
    other = other_eol(data)
    if other is None:
        return words + "; its line endings are mixed, so no other form was tried"
    name, alt = other
    if sha256(alt) == item.sha256:
        return (words + f"; with its line endings as {name} its sha256 equals the pin: the bytes differ by line endings "
                "only -- a cross-platform finding for the lead, never normalised here")
    return words + f"; nor with its line endings as {name} (sha256 {sha256(alt)}): the content differs"


__all__ = ["Supplied", "SUPPLY", "SupplyError", "VERIFIERS", "LINESEPS", "CRLF_RULING", "closure", "forms",
           "touches_supply", "other_eol", "mismatch_words", "sha256"]

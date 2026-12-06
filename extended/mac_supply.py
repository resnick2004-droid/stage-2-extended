"""Q-265: the git-ignored inputs a run's checkout is supplied with by **rebuilding them in the checkout**, on the
machine's own bars -- one table, each file's builder and pinned sha256; never committed, pushed or shipped.

    from extended import mac_supply as MS
    MS.closure(["results/s1_range.csv"])      # [q121's Supplied, s1's Supplied]: dependencies first
    MS.closure(["results/f13_stop_reference.csv"])   # [q121's, s1's, the map's]: one builder run writes both F-13 files
    MS.touches_supply("results/s1_range.csv.gz")  # True: a supplied file, in any shipped form
    MS.mismatch_words(pin, data)              # a refusal's words: hashes only, with the line-ending diagnosis

**One builder run, several files (Q-271).** `scripts/f13_resolution_map.py` writes F-13's resolution map and its
stop reference in one run (E-357; `resolution_range.check_one_run` requires both from one clean run). So an item
(`Supplied`) is one builder run: its first file (`path`, `sha256`, `pinned_by`) and the other files the same run
writes (`also`, each a `Pinned` with its own pin). `table` indexes every file of every item as a key of `SUPPLY`
(a file written by two items is refused), so either file may be named -- by an assignment's `supply`, by
`--build-supply` -- and `closure` gives the item once, its builder run once; `run_clean.py --build-supply` then
verifies **every** file of the item against its own pin (raw sha256, manifest) and refuses the run if any differs,
said in hashes only. `touches_supply` reads every file of every item. Each manifest's `script` must be the
item's builder and one run's manifests must carry the same `script` and `provenance.clean_run` (Q-272), so the
files themselves tie them to one invocation.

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
S1 row; also `extended.s1_range.PINNED_SHA256`, which `load_range` enforces); F-13's resolution map and stop
reference (E-357: the clean run `q264-resolution-map`; the draft's `space.params.resolution`, `space.params.stops` and
`runner.params.stops`, and `identity/screen_identity.py`'s `SPACE_PARAMS`). `tests/test_mac_supply.py` holds the
table equal to each.

**The line convention, declared and applied at write time (the lead's ruling on Q-265, 2026-12-04).** Both pinned
files were written on the PC (Windows), where the vendored writer's `DataFrame.to_csv` ends lines with `os.linesep`
-- CRLF; the lead's byte count on the PC found every line of both ending CRLF. A rebuild on macOS would end them LF.
F-13's two files were written on the PC by the same writer: Q-271's byte count of the main tree's copies (their raw
sha256 the pins) found every line of both ending CRLF, no bare LF or CR (`CRLF_Q271`).
So each file declares its convention (`linesep`: `crlf` for all four), and run_clean runs its builder through
`scripts/run_with_linesep.py --linesep <it>`, which sets `os.linesep` before the builder runs: pandas then writes the
declared line endings itself, and the manifest's sha256 is computed over those very bytes. **Nothing is ever converted
after the fact**: the pin is compared with the raw bytes written, and a file whose bytes differ only in their line
endings is refused like any other. `mismatch_words` only diagnoses, in hashes, whether the bytes would equal the pin
with their line endings in the other form (so the lead knows whether the content agrees) -- never an acceptance.

**Byte stability across machines (Q-271's finding; the pin decides, nothing is loosened).** The vendored writer
prints every float at full precision (pandas' shortest round-trip form, up to 17 significant digits; no fixed
decimals), so a rebuild's bytes equal the pin only where every value is bit for bit the PC's. The stop reference's
one number, T(d) in ticks, is a sum of tick multiples (exact), one division by the day count (correctly rounded under
IEEE 754 on every machine) and a division by the tick (exact): stable. In the map, `w`, the counts, `share` (a quotient
of counts), `k_lo` and `k_hi` (quotients) are likewise; but `k` -- and `ceiling` and `envelope`, which are grid `k`
values -- come from `resolution_range.k_grid`'s geometric grid, `(hi / lo) ** (1 / (n - 1))` and `lo * r ** j`:
Python's float `**` is the platform C library's `pow`, which no standard requires to be correctly rounded, so the
last bit of a grid `k` may differ between the PC (Windows, x86-64) and the Mac (macOS, arm64). A rebuild there is
attempted and checked; any difference refuses the run (`mismatch_words`), never accepted.

Light: the standard library only.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

MANIFEST_SUFFIX = ".manifest.json"
GZ_SUFFIX = ".gz"
VERIFIERS = ("manifest", "s1_range")


class SupplyError(ValueError):
    """A supply that cannot be planned (an unknown file, a cycle, a table whose keys are not its files)."""


@dataclass(frozen=True)
class Pinned:
    """One file a builder run writes, with its pin (Q-271)."""
    #: the file, `results/<name>.csv`, git-ignored
    path: str
    #: the pinned raw sha256 of the file as the PC's clean run wrote it
    sha256: str
    #: the rows (and the files) that pin it, and its line convention's ruling
    pinned_by: str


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
    #: the other files the same builder run writes, each with its own pin (Q-271); the verifier reads `path` only,
    #: the manifest checks and the pin every file
    also: tuple[Pinned, ...] = ()

    def pins(self) -> tuple[Pinned, ...]:
        """Every file this builder run writes, with its pin: `path` first, then `also` in order."""
        return (Pinned(self.path, self.sha256, self.pinned_by), *self.also)

    def paths(self) -> tuple[str, ...]:
        return tuple(p.path for p in self.pins())


#: the declared line conventions (`scripts/run_with_linesep.py`'s)
LINESEPS = ("crlf", "lf")
#: where both pins' convention is declared
CRLF_RULING = ("the lead's ruling on Q-265, 2026-12-04: the pinned file was written on the PC and every line ends CRLF "
               "(the lead's byte count)")
#: where F-13's two files' convention is declared (the brief Q-271 asked for the bytes to be checked)
CRLF_Q271 = ("Q-271's byte count of the main tree's copy, 2026-12-05 (its raw sha256 the pin): written on the PC, "
             "every line ends CRLF, no bare LF or CR")

#: F-13's draft and the screen identity, the two files that cite the map's pins (E-357)
F13_CITES = "prereg/DRAFT_F-13_topstep_survey.md, identity/screen_identity.py"


def table(*items: Supplied) -> dict[str, Supplied]:
    """The supply table of `items`: every file of every item (`Supplied.paths`) a key, its value the item that writes
    it; SupplyError for a file written by two items, or listed twice by one."""
    out: dict[str, Supplied] = {}
    for s in items:
        for p in s.paths():
            if p in out:
                raise SupplyError(f"{p!r} is written by two builder runs (or listed twice): one file, one pin")
            out[p] = s
    return out


#: the one table: every file a run may be supplied with by a rebuild, keyed by each file an item's builder run writes
SUPPLY: dict[str, Supplied] = table(
    Supplied(path="results/q121_vol_descriptive_a1.csv", builder=("scripts/vol_descriptive.py",),
             sha256="f1cbb7b88f412fa98c5c8e5fb983e6d70242a9a65b90a9cf6d296064d7a34e26",
             pinned_by="E-177 (scripts/s1_range.py Q121_SHA256); its line convention: " + CRLF_RULING,
             linesep="crlf"),
    Supplied(path="results/s1_range.csv", builder=("scripts/s1_range.py",),
             sha256="a9fb2b6ff616de4c9b1036ee016774313c684e6a7d8d4e26dbe04f9525feffe6",
             pinned_by="E-240, E-245 (the F-13 draft's S1 row; extended.s1_range.PINNED_SHA256); its line convention: "
                       + CRLF_RULING,
             needs=("results/q121_vol_descriptive_a1.csv",), verifier="s1_range", linesep="crlf"),
    # Q-271: one run of scripts/f13_resolution_map.py writes both F-13 files (E-357), reading S1 (and the bars)
    Supplied(path="results/f13_resolution_map.csv", builder=("scripts/f13_resolution_map.py",),
             sha256="7006e351e5145e34cfc82a7ce784e5193ed4a75bcabecf34f36e98be4d979d72",
             pinned_by=f"E-357 (the clean run q264-resolution-map; the F-13 draft's space.params.resolution and "
                       f"identity/screen_identity.py's SPACE_PARAMS: {F13_CITES}); its line convention: " + CRLF_Q271,
             needs=("results/s1_range.csv",), linesep="crlf",
             also=(Pinned("results/f13_stop_reference.csv",
                          "b26aeeac4bd87f12a81e34c66d9587148d5cef50807485fe2c706d316fa3838a",
                          f"E-357 (written by the same run as results/f13_resolution_map.csv; the F-13 draft's "
                          f"space.params.stops and runner.params.stops and identity/screen_identity.py's SPACE_PARAMS: "
                          f"{F13_CITES}); its line convention: " + CRLF_Q271),)),
)


def items() -> list[Supplied]:
    """Every item of `SUPPLY` (one builder run each), once, in table order. Read at call time."""
    out: list[Supplied] = []
    for s in SUPPLY.values():
        if all(s is not t for t in out):
            out.append(s)
    return out


def closure(names) -> list[Supplied]:
    """The items writing the files `names` and every item they need, each once (one builder run each, whichever of
    its files is named), dependencies first; SupplyError for an unknown name, a cycle, or a table whose keys are not
    its items' files (`table`'s index broken by hand). Read from `SUPPLY` at call time."""
    tab = SUPPLY
    for k, s in tab.items():
        if k not in s.paths():
            raise SupplyError(f"the supply table's key {k!r} is not a file its builder writes ({s.paths()})")
        for p in s.paths():
            if tab.get(p) is not s:
                raise SupplyError(f"{p!r}, written by {s.path!r}'s builder, is not a key of the table for that item")
    out: list[Supplied] = []
    state: dict[str, str] = {}

    def visit(p: str, chain: tuple[str, ...]) -> None:
        if p not in tab:
            raise SupplyError(f"{p!r} is not a suppliable file ({sorted(tab)})")
        s = tab[p]
        key = s.path                                    # the item, whichever of its files is named
        if state.get(key) == "done":
            return
        if state.get(key) == "open":
            raise SupplyError(f"the supply table has a cycle: {' -> '.join(chain + (key,))}")
        state[key] = "open"
        for q in s.needs:
            visit(q, chain + (key,))
        state[key] = "done"
        out.append(s)

    for n in names:
        visit(n, ())
    return out


def forms(path: str) -> set[str]:
    """Every name a supplied file could be shipped under: itself, its manifest, its compressed form."""
    return {path, path + MANIFEST_SUFFIX, path + GZ_SUFFIX, path + MANIFEST_SUFFIX + GZ_SUFFIX}


def touches_supply(path: str) -> bool:
    """True when `path` is a supplied file -- any file any item of `SUPPLY` writes (Q-271: every file of a builder
    run, not only its first) -- in any shipped form."""
    return any(path in forms(p) for s in SUPPLY.values() for p in s.paths())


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


def mismatch_words(item: Supplied | Pinned, data: bytes) -> str:
    """Why the rebuilt bytes `data` of `item` (a file and its pin: a `Supplied`'s first file or a `Pinned`) are
    refused: hashes only (no byte of the file), and whether the bytes would equal the pin with their line endings in
    the other form -- a diagnosis, never an acceptance."""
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


__all__ = ["Pinned", "Supplied", "SUPPLY", "SupplyError", "VERIFIERS", "LINESEPS", "CRLF_RULING", "CRLF_Q271",
           "F13_CITES", "table", "items", "closure", "forms", "touches_supply", "other_eol", "mismatch_words",
           "sha256"]

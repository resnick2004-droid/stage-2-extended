"""Q-265's follow-up (the lead's ruling, 2026-12-04): run a builder script under a **declared line convention at write
time** -- never by converting its file after the fact.

    python scripts/run_with_linesep.py --linesep crlf scripts/s1_range.py [its arguments...]

It sets `os.linesep` (`crlf`: "\\r\\n"; `lf`: "\\n") before anything else, then runs the script as `__main__`
(`runpy.run_path`), with the script's own folder first on `sys.path` and `sys.argv` the script's own, exactly as
`python <script> <args>` would. The script's exit is the runner's.

**What it runs (Q-265 B-1).** Only a script of the repository it is started in (its working directory, the run's
checkout): a relative path under `scripts/` or `identity/` (`ROOTS`) that does not climb (`..`) and resolves inside
that folder; an absolute path, or any other place (`tests/`, `vendor/`, outside the tree), is refused with exit 2
before `os.linesep` is touched. It is never an assignment's script: `extended.mac_assignments.FORBIDDEN_SCRIPTS`
names it, and run_clean calls it from its own tree by absolute path (`run_clean.LINESEP_RUNNER`, `build_argv`).

**Why it works, and where it does not.** pandas' `DataFrame.to_csv` takes its default line terminator from
`os.linesep` at call time (`pandas/io/formats/csvs.py`: `lineterminator or os.linesep`); the vendored
`propedge.reporting.results.write_result`, which `extended.results.write_result` calls, writes the CSV with
`df.to_csv(csv_path, index=False)` -- no line terminator of its own -- and then hashes the bytes written into the
manifest (its JSON manifest is written with `newline="\\n"`, unaffected). So under this runner a result CSV and its
manifest's sha256 carry the declared convention on any platform. Python's own text files are not affected (`io`'s
newline translation does not read `os.linesep`), and neither is a CSV written another way (the `csv` module, an
explicit `lineterminator`): such a file keeps its own bytes, and the pin (`extended.mac_supply`) refuses it if they
are not the pinned ones. **A spawned child does not inherit it** (Q-265 m-8): `os.linesep` is a module
attribute set in this process only, so a builder that writes its CSV from a process it starts -- a `multiprocessing`
pool child under the spawn start method (macOS's default), a subprocess -- writes the platform's own line ending
there; such a file is refused by the pin (safe, never converted). Neither declared builder starts one.
`scripts/run_clean.py --build-supply` runs every builder through this runner, from
run_clean's own tree, with each file's declared convention (`mac_supply.Supplied.linesep`).

Light: the standard library only. It reads and writes nothing itself.
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

LINESEPS = {"crlf": "\r\n", "lf": "\n"}
#: the repository folders a script it runs may sit in (Q-265 B-1)
ROOTS = ("scripts", "identity")
USAGE = f"usage: run_with_linesep.py --linesep {{{'|'.join(LINESEPS)}}} <script.py> [arguments...]"


def refused(script: str) -> str | None:
    """Why `script` is not run (None: a `.py` file of this repository's `scripts/` or `identity/`, by a relative path
    that stays inside that folder, which itself stays inside the checkout)."""
    p = Path(script)
    if os.path.isabs(script) or p.anchor or p.drive:
        return "is an absolute path; only a repository-relative scripts/ or identity/ path is run"
    if not script.endswith(".py") or not p.parts or p.parts[0] not in ROOTS or ".." in p.parts:
        return f"is not a .py path under {' or '.join(r + '/' for r in ROOTS)} (no climbing)"
    top = Path.cwd().resolve()
    root = (Path.cwd() / p.parts[0]).resolve()
    if top not in root.parents:         # Q-268 n-3: the scripts/ or identity/ folder is itself a link out of the checkout
        return f"has a {p.parts[0]}/ folder that is a link or junction resolving outside the checkout"
    real = (Path.cwd() / p).resolve()
    if root not in real.parents:
        return f"resolves outside the repository's {p.parts[0]}/"
    if not real.is_file():
        return "is not a file here"
    return None


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 3 or argv[0] != "--linesep" or argv[1] not in LINESEPS:
        print(USAGE, file=sys.stderr)
        return 2
    script = argv[2]
    why = refused(script)
    if why:
        print(f"run_with_linesep: REFUSED (Q-265 B-1): {script!r} {why}; {USAGE}", file=sys.stderr)
        return 2
    os.linesep = LINESEPS[argv[1]]                      # before the script imports or writes anything
    sys.path[0] = str(Path(script).resolve().parent)    # as `python <script>` sets it: the script's folder, not ours
    sys.argv = [script, *argv[3:]]
    runpy.run_path(script, run_name="__main__")         # a SystemExit of the script's is its exit
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

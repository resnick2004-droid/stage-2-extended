"""Q-265's follow-up (the lead's ruling, 2026-12-04): run a builder script under a **declared line convention at write
time** -- never by converting its file after the fact.

    python scripts/run_with_linesep.py --linesep crlf scripts/s1_range.py [its arguments...]

It sets `os.linesep` (`crlf`: "\\r\\n"; `lf`: "\\n") before anything else, then runs the script as `__main__`
(`runpy.run_path`), with the script's own folder first on `sys.path` and `sys.argv` the script's own, exactly as
`python <script> <args>` would. The script's exit is the runner's.

**Why it works, and where it does not.** pandas' `DataFrame.to_csv` takes its default line terminator from
`os.linesep` at call time (`pandas/io/formats/csvs.py`: `lineterminator or os.linesep`); the vendored
`propedge.reporting.results.write_result`, which `extended.results.write_result` calls, writes the CSV with
`df.to_csv(csv_path, index=False)` -- no line terminator of its own -- and then hashes the bytes written into the
manifest (its JSON manifest is written with `newline="\\n"`, unaffected). So under this runner a result CSV and its
manifest's sha256 carry the declared convention on any platform. Python's own text files are not affected (`io`'s
newline translation does not read `os.linesep`), and neither is a CSV written another way (the `csv` module, an
explicit `lineterminator`): such a file keeps its own bytes, and the pin (`extended.mac_supply`) refuses it if they
are not the pinned ones. `scripts/run_clean.py --build-supply` runs every builder through this runner, from
run_clean's own tree, with each file's declared convention (`mac_supply.Supplied.linesep`).

Light: the standard library only. It reads and writes nothing itself.
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

LINESEPS = {"crlf": "\r\n", "lf": "\n"}
USAGE = f"usage: run_with_linesep.py --linesep {{{'|'.join(LINESEPS)}}} <script.py> [arguments...]"


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 3 or argv[0] != "--linesep" or argv[1] not in LINESEPS:
        print(USAGE, file=sys.stderr)
        return 2
    script = argv[2]
    if not script.endswith(".py") or not Path(script).is_file():
        print(f"run_with_linesep: {script!r} is not a Python script here; {USAGE}", file=sys.stderr)
        return 2
    os.linesep = LINESEPS[argv[1]]                      # before the script imports or writes anything
    sys.path[0] = str(Path(script).resolve().parent)    # as `python <script>` sets it: the script's folder, not ours
    sys.argv = [script, *argv[3:]]
    runpy.run_path(script, run_name="__main__")         # a SystemExit of the script's is its exit
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Q-266a: the fast tier's darwin-win32 parity check (`extended.fasttier_parity`, whose docstring is the method).

    python identity/fasttier_parity.py [--workers N]     # the tier in this clean checkout; its verdict lines last
    python identity/fasttier_parity.py --compare MAC PC  # MAC: the Mac's run.json or run.log; PC: the PC's run log
    python identity/fasttier_parity.py --scan            # the platform branches, and the tests that reach them
    python identity/fasttier_parity.py --preflight [--workers N]   # pytest (and xdist) present? then exit (seconds)

**A parity run carries no `supply`** (n-4): the tool's git calls strip `GIT_CONFIG_*`, which is how run_clean excludes
supplied files, so a supplied file would show as changed and the side would never hold.

**The run** is a check run on the Mac (`outputs: []`, `scripts/mac_agent.py` (q)) and a clean run on the PC
(`scripts/run_clean.py`) inside the machine's fast-tier lock (`python scripts/run_clean.py ... -- python
scripts/fasttier_lock.py run -- python identity/fasttier_parity.py`), each at the same named commit with the same
`--workers`; every way it differs from the hook's tier is listed in `extended.fasttier_parity`'s docstring. It reads
no bar, no result and no record, and writes nothing in the checkout (no bytecode: `sys.dont_write_bytecode` is set
before this package is imported, and the child has `PYTHONDONTWRITEBYTECODE`): pytest's output and the recording
plugin's report go to a temporary folder, removed after. Its stdout is a host-free header line and then the verdict
lines (`extended.fasttier_parity.build_lines`), the `verdict` line last. Exit 0 when the tier ran to its end and
every line was printed -- whatever the tests' outcome, which is the verdict's `holds` (so a failing test on one
platform comes home as data, not as an agent failure with nothing pushed); exit 2 when pytest could not run the tier
(an interrupted session, an internal or usage error, no test collected) or the report is missing.

**The compare** prints each difference (`DIFF <kind>: ...`), each note (`NOTE ...`), and a last JSON line with
`stands` (outcome parity at that commit), the outcome-uncovered tests, the platform-branch files (never vouched for by
a Mac pass) and the files a Mac pass vouches for; exit 0 when it stands, 1 when it does not, 2 when either file holds
no complete side.

**The scan** prints every platform-branch site of the code under test, every test file the rule lists with the chain
that reaches a site, and a last JSON line with the counts and the digests (and, for information, the `direct` count).
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True                         # m-4: nothing written in the checkout, this process included

import argparse  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import fasttier_parity as FP  # noqa: E402

#: pytest's exit statuses after which the tier ran to its end: all passed, some failed
RAN = (0, 1)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workers", type=int, default=1, help="xdist workers (default 1: serial)")
    ap.add_argument("--compare", nargs=2, metavar=("MAC", "PC"), help="compare two sides' lines")
    ap.add_argument("--scan", action="store_true", help="list the platform branches and the tests that reach them")
    ap.add_argument("--preflight", action="store_true", help="check that pytest (and xdist) can run, then exit")
    a = ap.parse_args(argv)
    if a.scan:
        pb = FP.platform_branch(ROOT)
        for path, line, text in pb.sites:
            print(f"SITE {path}:{line}: {text}")
        for f in pb.files:
            print(f"BRANCH {f}: {' -> '.join(pb.why[f])}")
        print(json.dumps({"scan": FP.CHECK, **{k: v for k, v in pb.summary().items() if k != "files"},
                          "files": len(pb.files), "branched_modules": len(pb.branched),
                          "direct_files_information_only": len(pb.direct)}, sort_keys=True))
        return 0
    if a.compare:
        mac, pc = (FP.load_side(Path(p)) for p in a.compare)
        rep = FP.compare(mac, pc)
        for line in rep.lines():
            print(line)
        if not (mac.run and pc.run and mac.collected and pc.collected):
            return FP.EXIT_UNUSABLE
        return FP.EXIT_OK if rep.stands else FP.EXIT_DIFFERS
    if a.workers < 1:
        ap.error("--workers must be at least 1")
    pf = FP.preflight(a.workers)
    if a.preflight or not pf["holds"]:                     # never hours of work that cannot run
        print(json.dumps(pf, sort_keys=True), flush=True)
        return 0 if pf["holds"] else FP.EXIT_UNUSABLE
    print(f"fasttier_parity: the fast tier (-m \"{FP.FAST_TIER}\") in this checkout, workers {a.workers} (Q-266a)",
          flush=True)
    FP.record_slot_workers(a.workers)                      # n-5: the slot counts this run at its workers
    rec = FP.run_tier(ROOT, workers=a.workers)
    print(f"fasttier_parity: pytest: {rec.run.get('pytest_summary')}", flush=True)
    for line in FP.build_lines(rec):
        print(json.dumps(line, sort_keys=True), flush=True)
    ran = rec.run.get("report") == "written" and rec.exitstatus in RAN and rec.collected
    return 0 if ran else FP.EXIT_UNUSABLE


if __name__ == "__main__":
    raise SystemExit(main())

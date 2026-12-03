"""Q-246 (E-339 (2); re-declared at the red team's B-1): print the realised-risk gate's calibration for F-13's declared
read sizes (`extended/survey_parts.py`'s docstring, "The realised-risk gate: the reading's pooled share,
start-clustered"): each size's starts and units, the gate's rate at the contract's edge by a seeded simulation of its
own statistic, the effective line and the normal approximation's power at planted shifts, by the trades a start books.

    python scripts/f13_realised_line.py                       # the draft's sizes on the pinned search calendar
    python scripts/f13_realised_line.py --draft <a declaration>

**Light**: it reads the declaration's survey-spec block (its screen's seeds and stride, the protocol's seeds, the
finalists' re-read seeds) and the pinned search calendar's session count (`results/search_calendar.csv`, with its
sidecar manifest: dates only, no bar, no outcome). It reads no survey result and writes nothing; its draws are the
declared simulation's (`survey_parts.REALISED_SIM_SEED`). The printed figures are the model's (each trade within
at a planted rate), never a reading's: they are computed here each time and are not typed into any document.

It refuses (exit 2) unless the declared quantile `survey_parts.REALISED_Z` equals its recomputation from
`REALISED_ALPHA`, and the fewest starts any declared read carries is at least `survey_parts.REALISED_STARTS_MIN` (a
sparser screen would read below the checked range). The last line printed is `EXIT <code>`.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

DRAFT = ROOT / "prereg" / "DRAFT_F-13_topstep_survey.md"


def sizes_of(raw: bytes) -> dict[str, tuple[int, int]]:
    """The declaration's read sizes {name: (seed indices, start stride)}: the screen, the deciding protocol (every
    start) and the finalists' re-read (every start)."""
    from extended import survey as SV

    s = SV._block(raw)
    out: dict[str, tuple[int, int]] = {}
    if "screen" in s:
        out["screen"] = (len(s["screen"]["seeds"]), int(s["screen"]["start_stride"]))
    out["deciding"] = (len(s["protocol"]["seeds"]), 1)
    out["reread"] = (len(s["finalists"]["reread_seeds"]), 1)
    return out


def calibrate(raw: bytes, n_starts: int) -> dict:
    from extended import survey_parts as SP

    sz = sizes_of(raw)
    cal = SP.realised_calibration(n_starts, sz)
    cal["n_starts"] = int(n_starts)
    problems = []
    if cal["z_recomputed"] != SP.REALISED_Z:
        problems.append(f"the declared quantile {SP.REALISED_Z} is not its recomputation {cal['z_recomputed']}")
    least = min(v["starts"] for v in cal["sizes"].values())
    if least < SP.REALISED_STARTS_MIN:
        problems.append(f"a declared read carries {least} starts, below the calibration's {SP.REALISED_STARTS_MIN}")
    cal["problems"] = problems
    return cal


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draft", default=str(DRAFT))
    ap.add_argument("--calendar", default=None, help="the search calendar (default the pinned one)")
    a = ap.parse_args(argv)
    from extended import search_calendar as SCAL

    cal = calibrate(Path(a.draft).read_bytes(), len(SCAL.load_search_calendar(a.calendar).dates))
    print(json.dumps(cal, indent=2, sort_keys=True))
    code = 2 if cal["problems"] else 0
    print(f"EXIT {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())

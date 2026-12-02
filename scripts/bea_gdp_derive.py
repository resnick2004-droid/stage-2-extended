"""Q-246 (Q-214's pin round, item 7; E-334 (2)): derive the major-news floor's BEA calendar,
`config/calendar_bea_gdp.csv` (`survey_parts.BEA_CALENDAR`, read by `survey_parts.load_news` / `bea_minutes`: columns
`date,time_et`, a header stating the span it covers as `dated A..B`), **only** from the verified release calendar
`config/calendar_bea_gdp_releases.csv` (E-334; loaded and checked by `extended/calendar_bea_gdp.read_calendar`).

    python scripts/bea_gdp_derive.py --out <a temporary folder>/calendar_bea_gdp.csv     # a trial
    python scripts/bea_gdp_derive.py --out config/calendar_bea_gdp.csv                   # the pin round's, under its row

**Light**: reads the one verified file, writes the one derived file, draws nothing, reads no bar. Each derived row is
the verified row's `release_date` and `time_et`, in the verified file's order, nothing added or dropped; the span is the
verified calendar's own window (`calendar_bea_gdp.WINDOW_START`..`WINDOW_END`, the development window, nothing from
2026-07-17); the header names the source file and its sha256 (of its LF text). `derive` is pure and is what
`tests/test_bea_gdp_derive.py` compares row for row with the verified file. It refuses (exit 2) a target that exists
with other bytes (a landed file is never overwritten). The last line printed is `EXIT <code>`.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

#: the derived file's columns (`survey_parts.bea_minutes`)
COLUMNS = ("date", "time_et")


def derive(source: Path | None = None) -> str:
    """The derived file's LF text from the verified calendar at `source` (default `calendar_bea_gdp.CALENDAR_CSV`)."""
    from extended import calendar_bea_gdp as M

    src = Path(source) if source is not None else M.CALENDAR_CSV
    rows = M.read_calendar(src)                                    # the verified file's own checks, refusing
    sha = M.file_sha256(src)
    head = (f"# config/calendar_bea_gdp.csv -- derived by scripts/bea_gdp_derive.py (Q-246) from "
            f"config/calendar_bea_gdp_releases.csv (LF sha256 {sha}; E-334), its {len(rows)} release rows' date and "
            f"time_et, nothing added or dropped\n"
            f"# the span it covers: dated {M.WINDOW_START.isoformat()}..{M.WINDOW_END.isoformat()}\n")
    body = ",".join(COLUMNS) + "\n" + "".join(f"{r['release_date']},{r['time_et']}\n" for r in rows)
    return head + body


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, help="the derived file's path")
    ap.add_argument("--source", default=None, help="the verified calendar (default the committed one)")
    a = ap.parse_args(argv)
    text = derive(a.source).encode("utf-8")
    out = Path(a.out)
    if out.exists():
        same = out.read_bytes().replace(b"\r\n", b"\n") == text
        print(f"{out}: exists, {'equal to' if same else 'DIFFERENT from'} the derivation; never overwritten")
        print(f"EXIT {0 if same else 2}")
        return 0 if same else 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(text)
    n = len(text.splitlines()) - 3                                 # two header lines and the column line
    print(f"{out}: written, {n} rows")
    print("EXIT 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Q-298b: audit a checkpoint export folder by machine before anything goes to the operator
(`extended/checkpoint_audit.py`). **Light**: it reads the folder's trade logs, day sets, signal table and README, and
optionally the local Campaign Studio's replay of one journey and the checkpoint reading's manifest. Q-298c: it reads
the bars of the journeys' trading days through the one door (`extended.reader.read_bars`, `columns=["ts"]`: the bar
open times kept, no price), so a latency is checked against the first bar at or after the alert plus the latency; the
export's dates are all before the judged block (the checkpoint refuses any from 2024-01-02 on) and the reader refuses
any that is not. `--bars none` reads no bar (the latency is then checked exact).

    python scripts/checkpoint_audit.py <export folder> [--studio-run <id>] [--studio-url http://127.0.0.1:8765]
        [--reading <combined_checkpoint_reading.csv>] [--bars reader | none] [--replace] [--table [<state_solve.csv>]]

Q-306d: an export run under the solved table (`combined_checkpoint.py --table`) is audited against it: each trade's
risk and R against the table's leaf at the account's state (the share that match, exactly) and the table's conduct
flags beside the trades that hit them. The table is the one the export's manifest names, loaded and verified
(`checkpoint_table.load`) from `--table`'s file or the manifest's path; `--table` on an export with no table refuses.

Writes `audit.md` and `audit.json` into the export folder (never under `results/`, OneDrive or a git tree; never over
an earlier audit unless `--replace`) and prints the headline. The exit code is 0 with no FAIL, 1 with a FAIL and 2 on a
refusal.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main(argv: list[str] | None = None) -> int:
    from extended import checkpoint_audit as CA

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("--studio-run", default=None)
    ap.add_argument("--studio-url", default=CA.STUDIO_URL)
    ap.add_argument("--reading", default=str(ROOT / "results" / "combined_checkpoint_reading.csv"),
                    help="the checkpoint reading's result file (its manifest beside it is read)")
    ap.add_argument("--declaration", default=str(CA.DRAFT))
    ap.add_argument("--bars", choices=("reader", "none"), default="reader",
                    help="the bar calendar for the latency: 'reader' reads the bars' ts through extended.reader; "
                         "'none' reads no bar (the latency checked exact)")
    ap.add_argument("--replace", action="store_true", help="write over an earlier audit.md / audit.json")
    ap.add_argument("--table", nargs="?", const=str(ROOT / "results" / "state_solve.csv"), default=None,
                    help="Q-306d: the state solve's result the export ran under (default: the path its manifest names)")
    a = ap.parse_args(argv)
    try:
        studio, why = (None, "")
        if a.studio_run:
            studio, why = CA.fetch_studio(a.studio_run, a.studio_url)
        man, rwhy = None, ""
        mp = Path(str(a.reading) + ".manifest.json")
        if mp.exists():
            man = json.loads(mp.read_text(encoding="utf-8"))
        else:
            rwhy = f"no reading manifest at {mp.name}"
        bar_times = None
        if a.bars == "reader":
            from extended import reader as RDR

            ex = CA.load_export(a.folder)
            dates = sorted(str(d)[:10] for j in ex.journeys for d in j.log["h4_trade_date"])
            if dates:
                bars = RDR.read_bars(dates[0], dates[-1], columns=["ts"],
                                     what=f"{CA.TASK} checkpoint audit's bar calendar")
                bar_times = CA.bar_calendar(bars["ts"])
                del bars
        audit = CA.audit_export(a.folder, studio=studio, studio_why=why, studio_run=a.studio_run, reading=man,
                                reading_why=rwhy, declaration=a.declaration, bar_times=bar_times, table=a.table)
        md, js = CA.write_audit(a.folder, audit, replace=a.replace)
    except Exception as e:                                   # noqa: BLE001 -- a refusal: nothing written
        msg = str(e)
        print(msg if msg.startswith("REFUSED") else f"REFUSED ({CA.TASK}): {type(e).__name__}: {msg}", flush=True)
        return 2
    for x in audit["journey_lines"]:
        print(f"journey {x}", flush=True)
    for h in audit["headline"]:
        print(f"{h['status']:6} {h['title']}", flush=True)
    print(json.dumps({"audit": str(md), "json": str(js)}), flush=True)
    return 1 if any(h["status"] == "FAIL" for h in audit["headline"]) else 0


if __name__ == "__main__":
    sys.exit(main())

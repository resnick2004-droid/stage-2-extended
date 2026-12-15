"""Q-298b: audit a checkpoint export folder by machine before anything goes to the operator
(`extended/checkpoint_audit.py`). **Light**: it reads the folder's trade logs, day sets, signal table and README, and
optionally the local Campaign Studio's replay of one journey and the checkpoint reading's manifest. It reads no bar.

    python scripts/checkpoint_audit.py <export folder> [--studio-run <id>] [--studio-url http://127.0.0.1:8765]
        [--reading <combined_checkpoint_reading.csv>] [--replace]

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
    ap.add_argument("--replace", action="store_true", help="write over an earlier audit.md / audit.json")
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
        audit = CA.audit_export(a.folder, studio=studio, studio_why=why, studio_run=a.studio_run, reading=man,
                                reading_why=rwhy, declaration=a.declaration)
        md, js = CA.write_audit(a.folder, audit, replace=a.replace)
    except Exception as e:                                   # noqa: BLE001 -- a refusal: nothing written
        msg = str(e)
        print(msg if msg.startswith("REFUSED") else f"REFUSED ({CA.TASK}): {type(e).__name__}: {msg}", flush=True)
        return 2
    for h in audit["headline"]:
        print(f"{h['status']:6} {h['title']}", flush=True)
    print(json.dumps({"audit": str(md), "json": str(js)}), flush=True)
    return 1 if any(h["status"] == "FAIL" for h in audit["headline"]) else 0


if __name__ == "__main__":
    sys.exit(main())

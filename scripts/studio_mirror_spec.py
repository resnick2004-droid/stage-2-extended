"""Q-305 (#15): write the Campaign Studio spec that mirrors our engine for a checkpoint export's design, every value
read from the engine's own settings (`extended/studio_mirror.py`), and check it with the Studio's `/api/validate`.
**Light**: no bar is read; the export's README and the trade logs' header rows only.

    python scripts/studio_mirror_spec.py <export folder> --log <the Studio's name for an uploaded journey log> ...
        [--studio-url http://127.0.0.1:8765] [--no-studio] [--replace] [--table <state_solve.csv>]

Q-306d: an export run under the solved table (its manifest's table block) is mirrored with that table as the risk
policy, its rows naming the table, not `survey_runner.paid_node`; `--table` names the state solve's result file when
it is not at the path the export's manifest names.

Writes `studio_mirror_spec.json` (the spec, the log left blank for the Studio's import) and `studio_mirror_check.md` /
`studio_mirror_check.json` (every field with its value and its engine source, what the Studio cannot mirror, the
problems) into the export folder (never under `results/`, OneDrive or a git tree; never over an earlier one unless
`--replace`). The Studio is only asked to validate (POST `/api/validate`); a run is never started. The exit code is 0
when the spec has no problem and the Studio accepted it for every `--log`, 1 on any problem (a Studio that does not
answer is one, unless `--no-studio`), 2 on a refusal.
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

SPEC_NAME = "studio_mirror_spec.json"
CHECK_NAMES = ("studio_mirror_check.md", "studio_mirror_check.json")


def main(argv: list[str] | None = None) -> int:
    from extended import checkpoint_audit as CA
    from extended import studio_export as SE
    from extended import studio_mirror as SM

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("--log", action="append", default=[],
                    help="the Studio's name for an uploaded journey log of this export (repeatable)")
    ap.add_argument("--studio-url", default=SM.STUDIO_URL)
    ap.add_argument("--no-studio", action="store_true", help="write the spec without asking the Studio")
    ap.add_argument("--declaration", default=str(SM.DRAFT))
    ap.add_argument("--replace", action="store_true", help="write over an earlier mirror spec and check")
    ap.add_argument("--table", default=None, help="Q-306d: the state solve's result the export ran under (default: the "
                                                  "path its manifest names)")
    a = ap.parse_args(argv)
    folder = Path(a.folder)
    try:
        if not folder.is_dir():
            raise SM.MirrorRefused(f"REFUSED: {folder} is not a folder")
        try:
            SE.guard_out_dir(folder.resolve() / "mirror-location-check")   # the location only: nothing is made
        except SE.ExportRefused as e:
            raise SM.MirrorRefused(str(e)) from e
        outs = [folder / SPEC_NAME, *(folder / n for n in CHECK_NAMES)]
        if not a.replace and any(p.exists() for p in outs):
            raise SM.MirrorRefused(f"REFUSED: {folder} already holds a mirror spec (--replace to write over it)")
        if not a.log and not a.no_studio:
            raise SM.MirrorRefused("REFUSED: name the uploaded log(s) to validate against (--log), or --no-studio")
        m = SM.build(folder, log="", declaration=a.declaration, table=a.table)
    except SM.MirrorRefused as e:
        print(str(e), file=sys.stderr)
        return 2
    checked = {} if a.no_studio else SM.check(m, a.log, a.studio_url)
    bad = bool(m.problems) or any(checked.values())
    texts = [json.dumps(m.spec, indent=1, default=str) + "\n", SM.report(m, checked),
             json.dumps({"task": SM.TASK, "fields": m.fields, "differences": m.differences, "problems": m.problems,
                         "studio": checked, "ok": not bad}, indent=1, default=str) + "\n"]
    # the licence guard on every number written, the risk policy's aside: that tree is the engine's own policy
    # (`path.risk_policy.as_dict()`: the registered table's balances and dollars, vendored and committed, no price)
    scan = {**m.spec, "risk_policy": "the engine's policy tree"}
    found = [f for t in (json.dumps(scan, indent=1, default=str), *texts[1:]) for f in CA.price_findings(t)]
    if found:                                                    # the licence guard: no level leaves the machine's folder
        print(f"REFUSED: the licence guard finds {len(found)} in the mirror, e.g. {found[:3]}; nothing written",
              file=sys.stderr)
        return 2
    for x, text in zip(outs, texts):
        with open(x, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print(f"{'FAIL' if bad else 'OK'}: {len(m.fields)} fields, each with its engine source; "
          f"{len(m.problems)} problems before the Studio; "
          + ("; ".join(f"{lg}: {'accepted' if not p else '; '.join(p)}" for lg, p in checked.items())
             or "the Studio not asked"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

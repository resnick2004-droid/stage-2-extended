"""The child process of `tests/test_stop_dial.py` (Q-306c): the signals-only file on `survey_reading_child`'s toy world
(synthetic bars, the vendored tree on the path, never the bar store), through `combined_checkpoint_child`'s runner and
toy design. Prints one JSON line last.

    python tests/stop_dial_signals_child.py <out dir>
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import combined_checkpoint_child as CKC  # noqa: E402  (the checkpoint's toy runner and its first-cell names)
import combined_part2_child as P2  # noqa: E402
import survey_reading_child as RDC  # noqa: E402

import pandas as pd  # noqa: E402

from extended import combined_checkpoint as CK  # noqa: E402
from extended import combined_space as CSP  # noqa: E402
from extended import state_solve_inputs as SI  # noqa: E402
from extended import studio_export as SE  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_reading as RD  # noqa: E402

#: the cells read for the rows' dependence: the first cell, then each of S2, S3, A14 and the setting moved alone
CELLS = (CSP.Cell(1000.0, "flat", "off", 1),
         *(CSP.Cell(1000.0, a, "off", 1) for a in CSP.ARCHETYPE_ORDER if a != "flat"),
         *(CSP.Cell(s3, "flat", "off", 1) for s3 in CSP.S3_LEVELS if s3 != 1000.0),
         CSP.Cell(1000.0, "flat", "elected", 1), CSP.Cell(1000.0, "flat", "off", 2))


def _strs(text: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)


def main(out_dir: str) -> dict:
    problems: list[str] = []
    out: dict = {}
    w = RDC.world()
    rn = CKC._runner(w)
    sp = RDC._W["sp"]
    # the checkpoint child's toy design: `london` alone at the top of its S1 range (the one band admits its stops)
    d = RDC.RW.with_slot(sp, RDC.toy(sp, ny_am=False), "london.0", S1=float(sp.dim("london.0.S1").hi))
    build = SP.make_schedule()
    sched = build(d)
    # (1) setting 1: the signals-only rows are the full run's signals file row for row (the file as the script's full
    # run writes it: the table at W_GRID with each journey's taken columns, `to_csv`, no index, LF)
    only = CK.signals_only(rn, sched)
    text = CK.signals_text(only)
    out["columns"] = list(only.columns)
    out["rows"] = int(len(only))
    table = CK.signal_table(rn, sched)
    rid, name = CKC._name()
    prot = P2._light(rn.world)
    starts = RD.starts_of(rn.world.dates, prot)
    keys = [(int(s.index), int(c)) for s in starts for c in prot.seeds]
    _files, journeys = CK.journey_files(rn, sched, CK.draw(keys, name), starts, name, n=2)
    full_text = CK.taken_columns(table, journeys).to_csv(index=False, lineterminator="\n")
    full = _strs(full_text)
    out["full_columns"] = len(full.columns)
    if not any(c.startswith("j0_") for c in full.columns) or len(full.columns) <= len(CK.SIGNAL_COLUMNS):
        problems.append("the full signals file carries no outcome or taken column: the comparison is vacuous")
    a, b = _strs(text), full[list(CK.SIGNAL_COLUMNS)]
    if list(a.columns) != list(CK.SIGNAL_COLUMNS) or not a.equals(b.reset_index(drop=True)):
        problems.append("the signals-only rows are not the full signals file's row for row")
    # a planted change of one row is caught (the comparison can fail)
    bad = a.copy()
    bad.loc[len(bad) // 2, "stop_ticks"] = str(int(bad.loc[len(bad) // 2, "stop_ticks"]) + 1)
    if bad.equals(b.reset_index(drop=True)):
        problems.append("a planted stop change is not seen by the row comparison")
    # (2) the file and its JSON, written into a guarded folder; the JSON's sha256 the file's
    man = CK.signals_manifest(text, commit="0" * 40, clean_problem="a test", cell_id=rid, dial=1, coord=0.5,
                              base_sha256="b" * 64, map_sha256="m" * 64, last=CK.SEARCH_LAST)
    folder = SE.write_export(out_dir, {"signals.csv": text, CK.SIGNALS_MANIFEST: man})
    out["files"] = sorted(x.name for x in folder.iterdir())
    m = json.loads((folder / CK.SIGNALS_MANIFEST).read_text(encoding="utf-8"))
    path = folder / "signals.csv"
    if m["sha256"] != SI.sha256_file(path) or m["sha256"] != SE.sha256_file(path):
        problems.append("the JSON's sha256 is not the file's (raw and line-ending-free)")
    days = sorted(only["date"].astype(str))
    if (m["span_first"], m["span_last"], m["rows"]) != (days[0], days[-1], len(days)):
        problems.append(f"the JSON's span or rows {m['span_first'], m['span_last'], m['rows']} are not the file's")
    if (m["cell"], m["dial_setting"], m["commit"]) != (rid, 1, "0" * 40) or m["columns"] != list(CK.SIGNAL_COLUMNS):
        problems.append(f"the JSON does not name the cell, the setting, the commit and the columns: {m}")
    # (3) the state solve's reader reads it unchanged; never `side`; the full file (outcome columns) refused
    sig = SI.read_signals(path)
    out["read_columns"] = list(sig.columns)
    if list(sig.columns) != list(SI.SIGNAL_ALLOWLIST) or len(sig) != len(only):
        problems.append("read_signals does not read the signals-only file whole")
    if not sig["stop_ticks"].astype(int).equals(only["stop_ticks"].astype(int).reset_index(drop=True)):
        problems.append("read_signals' stops are not the file's")
    for fn, what in ((lambda: SI.read_signals(path, columns=("side",)), "side requested"),):
        if CKC._refused(fn) is None:
            problems.append(f"read_signals admits {what}")
    fp = Path(out_dir).parent / "full_signals.csv"
    fp.write_text(full_text, encoding="utf-8", newline="")
    if CKC._refused(lambda: SI.read_signals(fp)) is None:
        problems.append("read_signals admits the full signals file (outcome columns): the control fails")
    # (4) a planted 2024-01-02 row is refused: by the reader, by the JSON's writer and by the checkpoint's date check
    late = a.copy()
    late.loc[len(late) - 1, "date"] = "2024-01-02"
    late_text = late.to_csv(index=False, lineterminator="\n")
    lp = Path(out_dir).parent / "late_signals.csv"
    lp.write_text(late_text, encoding="utf-8", newline="")
    got = CKC._refused(lambda: SI.read_signals(lp))
    out["late_refusal"] = got
    if got is None or "HeldOutRow" not in got:
        problems.append(f"read_signals admits a 2024-01-02 row: {got}")
    if CKC._refused(lambda: CK.signals_manifest(late_text, commit=None, clean_problem=None, cell_id=rid, dial=1,
                                                 coord=0.5, base_sha256="", map_sha256="", last="")) is None:
        problems.append("signals_manifest admits a 2024-01-02 row")
    if CKC._refused(lambda: CK.check_dates(late["date"])) is None:
        problems.append("check_dates admits a 2024-01-02 row")
    # (5) which cell dimensions change the rows: none -- the first cell and each of S2, S3, A14 and the setting moved
    # alone, on the toy design, give the same file byte for byte; the route's own w does move with S2 (the walk the rows
    # never read), and another S1 (the dial's lever) does change them (the comparison can fail)
    ws, same = set(), {}
    for c in CELLS:
        sc = build(CSP.design_of(c, d))
        ws.add(float(rn.job(sc, rn.world.base).route.slots[0].w))
        same[c.name] = CK.signals_text(CK.signals_only(rn, sc)) == text
    out["cells"] = same
    out["route_ws"] = sorted(ws)
    if not all(same.values()):
        problems.append(f"a cell dimension changes the signal rows: {[k for k, v in same.items() if not v]}")
    if len(ws) < 3:
        problems.append(f"the cells' routes walk at {sorted(ws)}: S2 did not reach the route (vacuous)")
    d_mid = RDC.RW.with_slot(sp, d, "london.0", S1=float(sp.dim("london.0.S1").lo) + 0.75 * (
        float(sp.dim("london.0.S1").hi) - float(sp.dim("london.0.S1").lo)))
    other = CK.signals_text(CK.signals_only(rn, build(d_mid)))
    out["other_s1_rows"] = int(len(_strs(other)))
    if other == text:
        problems.append("another S1 gives the same rows: the cell comparison cannot fail")
    return {"ok": not problems, "problems": problems, **out}


if __name__ == "__main__":
    res = main(sys.argv[1])
    print(json.dumps(res, default=str))
    sys.exit(0 if res["ok"] else 1)

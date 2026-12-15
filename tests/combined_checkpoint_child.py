"""The child process of `tests/test_combined_checkpoint.py` (Q-298): the checkpoint on `survey_reading_child`'s toy
world (synthetic bars, the vendored tree on the path, never the bar store). Prints one JSON line last.

    python tests/combined_checkpoint_child.py <out dir>
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import combined_part2_child as P2  # noqa: E402  (the toy world, its news rule, M3 and the toy bundles)
import survey_reading_child as RDC  # noqa: E402

import numpy as np  # noqa: E402

from extended import checkpoint_seeds as CKS  # noqa: E402
from extended import combined_checkpoint as CK  # noqa: E402
from extended import combined_seeds as CSS  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _name() -> tuple[str, str]:
    """(the real grid's first cell id, its file-safe export stem): the id carries '|' (Q-298 fix round 1)."""
    from extended import combined_survey as CV

    rid = CV.cell_id(CK.first_cell(CV.load_spec(DRAFT.read_bytes())))
    return rid, CK.export_name(rid)


def _runner(w):
    rule, m3 = P2._news()
    rn = CK.CheckpointRunner(coin_role=CKS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=RDC.PARAMS,
                             news_rule=rule, m3=m3, rule_bundles=P2._toy_bundles(w))
    rn.world = dataclasses.replace(w, coin_role=CSS.TESTS_ROLE, coin_source=CKS.world_coin)
    return rn


def _refused(fn) -> str | None:
    try:
        fn()
    except Exception as e:                                   # noqa: BLE001
        return f"{type(e).__name__}: {e}"
    return None


def main(out_dir: str) -> dict:
    from extended import price_levels as PL
    from extended import studio_export as SE
    from extended import survey_parts as SP
    from extended import survey_route as SR

    problems: list[str] = []
    out: dict = {}
    w = RDC.world()
    rn = _runner(w)
    # the runner refuses the survey's coin source and a held-out day
    if _refused(lambda: setattr(rn, "world", dataclasses.replace(w, coin_role=CSS.TESTS_ROLE,
                                                                 coin_source=CSS.world_coin))) is None:
        problems.append("the survey's coin source is not refused by the checkpoint runner")
    seed, part = rn.world.coin()
    out["coin"] = [str(getattr(seed, "role", "")), int(part)]
    sp = RDC._W["sp"]
    # the toy design with `london` alone at the top of its S1 range: the one band (82 ticks up) admits its stops on the
    # toy bars (a stop below the band stands aside; the toy's own S1 gives no trade under the survey's band)
    d = RDC.RW.with_slot(sp, RDC.toy(sp, ny_am=False), "london.0", S1=float(sp.dim("london.0.S1").hi))
    if sp.check(d) is not None:
        problems.append(f"the toy design is refused by the space: {sp.check(d)}")
    sched = SP.make_schedule()(d)
    # (1) the per-signal table: at the design's own w, every row is the route table's
    prep = RD.prepared(rn, sched)
    trades, aux = CK.route_trades(rn, sched)
    ref = prep.table.trades
    own = sorted({float(x) for x in prep.table.aux["rr"]})
    out["own_w"] = own
    if len(trades) != len(ref):
        problems.append(f"the widened table has {len(trades)} rows, the route's {len(ref)}")
    else:
        for x in own:
            for col in ("date", "decision_slot_minutes", "entry_t", "side", "S", f"r_{x:g}", f"exit_t_{x:g}",
                        f"o_{x:g}"):
                a, b = trades[col].to_numpy(), ref[col].to_numpy()
                same = (a == b) | (np.asarray(a, dtype=object) != np.asarray(a, dtype=object))
                if col.startswith("r_"):
                    same = np.isclose(a.astype(float), b.astype(float), rtol=0, atol=1e-12, equal_nan=True)
                if not bool(np.all(same)):
                    problems.append(f"column {col} differs from the route's table at w {x:g}")
    table = CK.signal_table(rn, sched)
    out["signals"] = int(len(table))
    out["columns"] = list(table.columns)
    if len(table) != len(ref) or not len(table):
        problems.append("the signal table is not one row a route trade")
    for x in CK.W_GRID:
        if not set(table[f"result_w{x:g}"]) <= set(CK.RESULT_KIND.values()):
            problems.append(f"an unknown result at w {x:g}: {sorted(set(table[f'result_w{x:g}']))}")
    # (2) the journeys: drawn by the checkpoint's salt, written as the Studio's logs, reconciled
    rid, NAME = _name()
    out["cell_id"], out["export_name"] = rid, NAME
    if "|" not in rid or "|" in NAME or "__" not in NAME:
        problems.append(f"the export stem {NAME!r} of {rid!r} is not the file-safe slug")
    prot = P2._light(rn.world)
    starts = RD.starts_of(rn.world.dates, prot)
    keys = [(int(s.index), int(c)) for s in starts for c in prot.seeds]
    ranked = CK.draw(keys, NAME)
    if sorted(ranked) != sorted(set(keys)) or ranked != CK.draw(list(reversed(keys)), NAME):
        problems.append("the draw is not an order-free ranking of every unit")
    files, journeys = CK.journey_files(rn, sched, ranked, starts, NAME, n=2)
    written = SE.write_export(out_dir, files)
    out["files"] = sorted(x.name for x in written.iterdir())
    for name, text in files.items():
        if name.endswith("_days.csv"):
            continue
        log = SE.read_log_text(text)
        SE.check_columns(list(log.columns))
    full = CK.taken_columns(table, journeys)
    took = sum(int((full[f"j{k}_account"] != "").sum()) for k in range(len(journeys)))
    booked = sum(len(j["rows"]) for j in journeys)
    out["took"], out["booked"] = took, booked
    if took != booked:
        problems.append(f"the taken columns mark {took} signals for {booked} booked trades")
    # (3) no price column in the table: the licence guard's name, level and pair rules find nothing on it
    tp = Path(out_dir).parent / "signals.csv"
    full.to_csv(tp, index=False)
    allf = PL.scan_path(tp)
    finds = [str(f) for f in allf if f.rule != "timestamp"]
    if finds:
        problems.append(f"the licence guard finds {finds[:3]}")
    # the timestamp rule fires (a clock time beside the stop's ticks): the table goes to the guarded Studio folder,
    # never `results/` -- held here so a change of the guard or the table is seen
    out["timestamp_findings"] = sorted({f.rule for f in allf})
    # (4) the held-out refusal
    if _refused(lambda: CK.check_dates(["2023-12-29", "2024-01-02"])) is None:
        problems.append("a 2024 day is not refused")
    late = dataclasses.replace(w, hist=dataclasses.replace(w.hist, days=tuple(w.hist.days[:-1]) + ("2024-01-02",)))
    if _refused(lambda: _runner(late)) is None:
        problems.append("a world holding a 2024 day is not refused")
    # (5) the first cell
    from types import SimpleNamespace as NS

    if CK.first_cell(NS(cells=("a", "b"))) != "a" or _refused(lambda: CK.first_cell(NS(cells=()))) is None:
        problems.append("first_cell is not the declared first")
    return {"ok": not problems, "problems": problems, **out}


if __name__ == "__main__":
    res = main(sys.argv[1])
    print(json.dumps(res, default=str))
    sys.exit(0 if res["ok"] else 1)

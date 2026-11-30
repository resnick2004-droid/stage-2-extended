"""The child process of `tests/test_survey_parts.py` (Q-234, item 2's reachability check): the vendored tree on its
path, synthetic bars only (`tests/survey_parts_world.py`), never the bar store.

    python tests/survey_parts_child.py reach [n_points]       # default: the declared 32
    python tests/survey_parts_child.py reach-mutant           # a planted defect: one point's w moved off the table's

`reach`: the declared space's first `n` Sobol points at the survey build's tests' seed (the same draw as the 4096-point
check: `survey_parts.reachability`), each routed (`survey_parts.route_point`), built on the synthetic bars
(`survey_route.build`), padded and blocked as the engine's jobs are (`zero_edge_decomposition.pad`,
`score_fv3_grid.gate_blocks`), its facts aligned (`early_look.check_alignment`) and run end to end through
`survey_route.route_simulate` on `early_look`'s toy job at the design's one w (combine and funded R), so every boundary
check runs: `check_policy_reads`, the accounting's state-R check, `check_taken_rr` on every lane's log, the
reconciliation, `masked_problems`, the caps' and the trailing range's checks and `stop_on`'s guards. A point whose
components all stand aside on the toy history is built and checked but has no trade to race (counted apart). The race's
coin field is the tests' role's, in the tests' part (`survey_seeds`' `survey_topstep_tests`, part SV-T). Prints one
JSON line last.

`reach-mutant`: the first point raced with its policy's R moved off the design's w: refused by the route's checks
(the positive control that the end-to-end path can fail).
"""
from __future__ import annotations

import dataclasses as dc
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402
from extended import triggers as T  # noqa: E402
from extended import walker as W  # noqa: E402

import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

SLOTS = {"evening": 1, "asia": 1, "london": 1, "ny_am": 1, "ny_pm": 1}
SOURCES = {"evening": ["p14"], "asia": ["p14"], "london": ["p14"], "ny_am": ["p14", "rl3"], "ny_pm": ["p14"]}
SIDE_RULES = {"p14": "with_breakout", "rl3": "fade"}
SOURCE_PARAMS = {"rl3": {"kind": "pd", "cutoff": W.slot(14, 30)}}
END_TO_END = 32


def _early_look():
    spec = importlib.util.spec_from_file_location("early_look_for_parts_reach", ROOT / "scripts" / "early_look.py")
    el = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = el
    spec.loader.exec_module(el)
    return el


def points(n: int):
    with RW.s1_loaded():
        sp = SP.make_space(slots=SLOTS, sources=SOURCES, held=SP.HELD, design_wide=["S2"])
        rsp = SP.route_space(SLOTS)
        got = SP.reachability(sp, rsp, n, seed=int(SVS.issue("survey_topstep_tests")), side_rules=SIDE_RULES,
                              source_params=SOURCE_PARAMS)
    return sp, rsp, got


def race_one(sp, rsp, design, hist, cal, el, *, mutant: bool = False) -> dict:
    import score_fv3_grid as gf
    import zero_edge_decomposition as zd
    from propedge.campaign.risk_policy import RiskPolicy

    with RW.s1_loaded():
        rt = SP.route_point(sp, rsp, design, side_rules=SIDE_RULES, source_params=SOURCE_PARAMS)
    one = SR.build(rt, hist, **RW.build_kw(hist, cal))
    problems = SR.masked_problems(one)
    w = float(design["S2"])
    days = list(hist.days)
    if not len(one.trades):
        return {"id": rt.design_id, "trades": 0, "raced": False, "masked": problems}
    keys = sorted({1.0, w})
    blocks, n_used = gf.gate_blocks(zd.pad(one.trades, keys), days, RW.TICK_VALUE, keys, require_sides=True,
                                    require_exits=True)
    facts = SR.facts(one, days, tick_value=RW.TICK_VALUE)
    el.check_alignment(list(blocks), facts)
    args = el.toy_args()
    r = (w + 0.25) if mutant else w
    busiest = int(one.trades["date"].astype(str).value_counts().max())      # several components a day
    proto = dc.replace(args["draws"]["protocol"], combine_rr=r, funded_rr=r,
                       trades_per_day=max(int(args["draws"]["protocol"].trades_per_day), busiest))
    args["draws"]["protocol"] = proto
    args["path"]["risk_policy"] = RiskPolicy.from_protocol(proto, with_rr=True)
    first = min(facts)[0]
    start, horizon = max(0, first - 1), len(days) - max(0, first - 1)
    run = dict(seed=int(SVS.issue("survey_topstep_tests")), part=SVS.PARTS["SV-T"], history=0, block_sessions=len(days),
               dates=days, calendar=frozenset(date.fromisoformat(x) for x in days))
    rec, acct = SR.route_simulate(one, list(blocks), args, facts, start, (0,), horizon, **run)
    return {"id": rt.design_id, "trades": int(len(one.trades)), "raced": True, "n_used": int(n_used),
            "taken": int(sum(x["taken"] for x in acct["reconciled"])), "logged": acct["logged"],
            "w": acct["policy"]["w"], "masked": problems}


def main(argv: list[str]) -> int:
    el = _early_look()
    bars = PW.bars()
    hist = T.History.from_bars(bars)
    cal = RW.fake_sources(bars)
    if argv and argv[0] == "reach-mutant":
        sp, rsp, got = points(END_TO_END)
        raced = None
        for d in got["designs"]:
            try:
                raced = race_one(sp, rsp, d, hist, cal, el, mutant=True)
            except SR.RouteRefused as e:
                print(json.dumps({"ok": True, "refused": str(e)[:300]}))
                return 0
            if raced["raced"]:
                break
        print(json.dumps({"ok": False, "raced": raced}, default=str))
        return 1
    if not argv or argv[0] != "reach":
        raise SystemExit("usage: survey_parts_child.py reach [n] | reach-mutant")
    n = int(argv[1]) if len(argv) > 1 else END_TO_END
    sp, rsp, got = points(n)
    rows, refused = [], []
    for d in got["designs"]:
        try:
            rows.append(race_one(sp, rsp, d, hist, cal, el))
        except SR.RouteRefused as e:
            refused.append({"id": SS.design_id(d), "reason": str(e)[:300]})
    out = {"points": got["points"], "routed_refused": got["refused"], "rows": rows, "refused": refused,
           "raced": sum(r["raced"] for r in rows), "taken": sum(r.get("taken", 0) for r in rows),
           "masked": [r for r in rows if r["masked"]]}
    out["ok"] = (got["points"] == n and not got["refused"] and not refused and not out["masked"]
                 and len(rows) == n and out["raced"] > 0 and out["taken"] > 0)
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

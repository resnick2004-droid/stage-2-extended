"""The child process of `tests/test_survey_screen.py`'s real-route part (Q-223): the real-bar identity's comparisons
(`identity/screen_identity.py`'s `design_identity`) on synthetic bars only (`tests/survey_parts_world.py` through
`tests/survey_runner_child.py`'s toy world), the vendored tree on its path, never the bar store. Prints one JSON line.

    python tests/survey_screen_child.py si3

The toy design's table is read twice -- the screen's route and the runner's own `prepare` -- and must hash equal
(S-I1); with a stop band one tick inside the table's widest stop the screen drops it and every unit of the full route
takes only trades of the table (S-I3); with the band at the table's own extremes (both edges inside) the stop band key
is 0, the near miss; a planted screen route (another side rule) breaks S-I1. The race's coin field is the tests' role's
(`survey_seeds`' `survey_topstep_tests`, part SV-T).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_runner_child as RC  # noqa: E402  (puts the vendored tree on the path)

from extended import survey_parts as SP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402

import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

_spec = importlib.util.spec_from_file_location("screen_identity_light", ROOT / "identity" / "screen_identity.py")
ID = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ID)

BLOCKS = ((str(RW.START), str(PW.LONG_END)),)


def si3() -> dict:
    sp, rsp = RC.toy_space()
    w = RC.world()
    d = RC.toy_design(sp)
    gate = SP.make_gate(pair_cap=0.05)
    kw = dict(rspace=rsp, hist=w["hist"], cal=w["cal"], kinds=w["kinds"], news_windows=RC.NO_NEWS,
              fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS,
              base=RC.base(), gate=gate, blocks=BLOCKS, source_params={"rl3": RW.RL3_PARAMS},
              side_rules=RW.SIDE_RULES, stride=25, seed_indices=(0, 1), horizon=60, seed=RC.coin_seed(),
              part=SVS.PARTS["SV-T"])
    rt = SR.route(rsp, SP.expand(rsp, d), side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    table = SR.build(rt, w["hist"], cal=w["cal"], day_kinds=w["kinds"], news_windows=RC.NO_NEWS,
                     fee_for_stop=lambda s: RW.FEE, tick_value=RW.TICK_VALUE, market_entry_ticks=RW.ENTRY_TICKS)
    stops = table.aux["stop_ticks"].astype(float)
    lo, hi = float(stops.min()), float(stops.max())
    problems = []
    near = ID.design_identity("near", d, band=(lo, hi), **kw)
    if not near["s_i1"]:
        problems.append("S-I1 fails on the toy design")
    if near["keys"]["stop_band"] != 0:
        problems.append("the stop band at the table's own extremes counts a stop outside")
    fired = ID.design_identity("fired", d, band=(lo, hi - 1.0), **kw)
    if not (fired["dropped"] and fired["reason"].startswith(("supply", "unresolved", "stop_band"))):
        problems.append(f"the narrowed band does not drop the toy design: {fired['reason']!r}")
    if not fired["s_i1"] or fired["s_i3"] is not True or fired["units"] <= 0:
        problems.append(f"S-I3 does not hold on the dropped toy: {fired.get('outside')}")
    other = {"p14": "against_breakout" if RW.SIDE_RULES["p14"] != "against_breakout" else "with_breakout",
             "rl3": RW.SIDE_RULES["rl3"]}

    def planted(space, design, *, side_rules, source_params):
        return SR.route(space, design, side_rules=other, source_params=source_params)

    bad = ID.design_identity("planted", d, band=(lo, hi), screen_route=planted, **kw)
    if bad["s_i1"]:
        problems.append("a screen route with another side rule still hashes equal (S-I1 cannot fail)")
    leak = ID.taken_in_table([{"historical_day": 10 ** 6, "trade_index": 0}], {(0, 0)})
    if leak != [(10 ** 6, 0)]:
        problems.append("taken_in_table does not report a trade outside the table")
    v = ID.verdict([near, fired])
    return {"ok": not problems, "problems": problems, "near": near, "fired": fired, "planted_s_i1": bad["s_i1"],
            "verdict": v, "band": [lo, hi]}


SECTIONS = {"si3": si3}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: survey_screen_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

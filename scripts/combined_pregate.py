"""Q-297b item 15 (the combined survey's draft, sections 9 and 14 step 3): the pre-gate baseline reading's run -- the
six baselines of section 1 at the deciding size, E-015's re-check on it, the result written with its sidecar. **Heavy**
(the search years' bars): the lead's one clean run under `run.lock` from a committed commit (`scripts/run_clean.py`),
after the pin and before the go row; never run by a test.

    python scripts/combined_pregate.py --declaration prereg/F-NN_combined_survey.md --preflight   # light refusals only
    python scripts/combined_pregate.py --declaration prereg/F-NN_combined_survey.md               # the run

**The preflight** (light, no bar read): the declaration's run spec loads (`combined_survey.load_spec`), the pre-gate
protocol is the deciding size's (`combined_pregate.protocol`), **the major-news floor can read** (Q-297b part 2b, item
7: under the Topstep runner, the reader's context, `survey._news_one` refuses every count while BEA's calendar is
undeclared, `survey_parts.BEA_DECLARED`; the lead's ruling), `run.lock` is held by this clean run
(`survey.lock_problem`), the tree is clean (`survey.tree_problems`), and the result name is free. **The run:** the
combined runner's world (`combined_engine.CombinedRunner`, this family's coin field, under the deciding news rule and
M3, `combined_news`: section 1's calendar, cap and M3 on every baseline, its major-news floor read on every arm), the
six baselines' arms through
the reader's own deciding-size call (`combined_pregate.read`), W42-R2's scoring on the pinned search calendar
(`survey.load_objective`, `survey.load_calendar`), the rows (`combined_pregate.rows`), E-015's re-check
(`combined_pregate.check`): the verdict `holds` or `exit (B)` is written with the rows either way (the record of the
reading), and the exit code is 0 when it holds and 3 at exit (B). The read-ledger lines this run appended are counted
last, just before the write (E-409 (3)).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-297b"
RESULT = "combined_pregate"
EXIT_HOLDS, EXIT_REFUSED, EXIT_B = 0, 1, 3


def preflight(declaration: Path, *, result: str = RESULT, lock: bool = True) -> dict:
    """The light refusals (the module docstring): {"holds": bool, "problems": [...]}."""
    from extended import combined_pregate as PG
    from extended import combined_survey as CV
    from extended import survey as SV
    from extended import survey_parts as SP

    problems: list[str] = []
    p = Path(declaration)
    if not p.is_file():
        return {"holds": False, "problems": [f"no declaration at {p}"]}
    try:
        spec = CV.load_spec(p.read_bytes())
        PG.protocol(spec)
    except (CV.CombinedRefused, PG.PreGateRefused) as e:
        problems.append(str(e))
    if not SP.BEA_DECLARED:                              # Q-297b item 7: the floor refuses under the Topstep runner
        problems.append("the major-news floor's check refuses every count under the Topstep runner while BEA's "
                        "calendar is undeclared (survey._news_one, survey_parts.BEA_DECLARED False): the lead's ruling "
                        "(Q-297b item 7)")
    if lock:
        why = SV.lock_problem()
        if why:
            problems.append(why)
        problems += [f"the tree is not clean: {x}" for x in SV.tree_problems()]
    if (ROOT / "results" / f"{result}.csv").exists():
        problems.append(f"results/{result}.csv exists: a result is never overwritten")
    return {"holds": not problems, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--declaration", required=True, help="the pinned declaration (its run spec block)")
    ap.add_argument("--preflight", action="store_true", help="the light refusals only, then exit")
    a = ap.parse_args(argv)
    pf = preflight(Path(a.declaration))
    print(json.dumps(pf, sort_keys=True), flush=True)
    if a.preflight or not pf["holds"]:
        return EXIT_HOLDS if pf["holds"] else EXIT_REFUSED

    import pandas as pd

    from extended import combined_engine as CE
    from extended import combined_news as CN
    from extended import combined_pregate as PG
    from extended import combined_reading as CR
    from extended import combined_seeds as CSS
    from extended import combined_survey as CV
    from extended import reader as RDR
    from extended import results as RES
    from extended import survey as SV
    from extended import survey_runner as RN
    from extended import walker as W

    ledger = ROOT / RDR.LEDGER_REL
    at_start = CR.ledger_lines(ledger)
    spec = CV.load_spec(Path(a.declaration).read_bytes())
    rule, m3 = CN.NewsRule.load(CN.HOLD), CN.M3Spec.load()
    rn = CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                           source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}},
                           news_rule=rule, m3=m3)
    Wr = SV._wave42()
    obj = SV.load_objective(Wr)
    cal = SV.load_calendar(Wr, obj.values)
    scorer = CE.Scorer(Wr, obj, lambda st: [int(cal.sessions_left(d)) for d in st])
    reader = CE.EngineReader(rn, spec, scorer, base_design={},
                             gate=lambda v: "REFUSED: the pre-gate reading reads no design", gate_keys=())
    starts, arms = PG.read(reader)
    got = PG.readings(scorer, starts, arms)
    try:
        info, verdict, code = PG.check(got), "holds", EXIT_HOLDS
    except PG.PreGateExitB as e:
        info, verdict, code = e.info, CV.EXIT_B, EXIT_B
    df = pd.DataFrame(PG.rows(got), columns=list(PG.ROW_KEYS))
    seed, part = CSS.coin(CSS.COIN_ROLE)
    params = {"task": TASK, "declaration": str(a.declaration), "size": PG.SIZE, "starts": len(starts),
              "first_start": starts[0], "last_start": starts[-1], "seeds": list(PG.protocol(spec).seeds),
              "start_stride": int(PG.protocol(spec).starts[0]), "coin_role": CSS.COIN_ROLE, "coin_part": int(part),
              "verdict": verdict, "e015": info, "objective_values_sha256": obj.values_sha256,
              "news_rule": dict(rule.key), "m3_calendars": list(m3.calendars),
              "baselines": "build_rule_bundle(name, news_rule=rule) (Q-297b part 3b)",
              "baseline_beside": json.loads(json.dumps(reader.baseline_beside, default=str)),
              "read_ledger_lines": CR.ledger_lines(ledger) - at_start}          # counted last, before the write
    RES.write_result(df, RESULT, script="scripts/combined_pregate.py", seed=int(seed), parameters=params,
                     description="Q-297b item 15: the combined survey's pre-gate baseline reading (the six baselines "
                                 "at the deciding size) and E-015's re-check on it; zero-edge readings, no design read")
    print(json.dumps({"written": RESULT, "rows": len(df), "verdict": verdict}, default=str), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main())

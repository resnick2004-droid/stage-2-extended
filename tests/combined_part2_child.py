"""The child process of `tests/test_combined_part2.py` (Q-297b part 2, E-414): items 13, 14 and 15 and the driver's
engine side on synthetic bars only (`tests/survey_reading_child.py`'s toy world, its four baselines stood in by toy
design jobs), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/combined_part2_child.py matched   # item 14: P-14e and P-16e, the job diff, the arm byte for byte
    python tests/combined_part2_child.py pregate   # item 15: keyed as the deciding-size baseline arm; the recompute
    python tests/combined_part2_child.py nreq      # item 13: n_req equals F-15's own function at every archetype's w
    python tests/combined_part2_child.py playbook  # item 2: the playbook's per-phase, S4-by-phase and election lines

**The light protocol** (`LIGHT`): the toy world's race is kept light by reading two seed indices on every 64th start
(as `survey_reading_child`'s deciding reading does); the keying under test is the code path's, and the pre-gate
reading and the survey's reader take the size's protocol from the one function they share (`combined_engine.
size_protocol`), stood in here by the light one for both alike.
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

import survey_reading_child as RDC  # noqa: E402  (puts the vendored tree on the path)

import numpy as np  # noqa: E402

from extended import combined_baselines as CB  # noqa: E402
from extended import combined_engine as CE  # noqa: E402
from extended import combined_pregate as PG  # noqa: E402
from extended import combined_reading as CR  # noqa: E402
from extended import combined_seeds as CSS  # noqa: E402
from extended import combined_space as CSP  # noqa: E402
from extended import combined_survey as CV  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

LIGHT_SEEDS, LIGHT_STRIDE = (0, 1), 64
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _light(w: RD.World, offset: int = 0):
    return RDC.protocol(w, LIGHT_SEEDS, LIGHT_STRIDE, offset)


def _arm(job, w, offset: int = 0):
    p = _light(w, offset)
    return RD.baseline_arm(job, RD.starts_of(w.dates, p), LIGHT_SEEDS, world=w)


def _bytes_equal(a, b) -> bool:
    return set(a) == set(b) and all(np.asarray(a[k]).dtype == np.asarray(b[k]).dtype
                                    and np.asarray(a[k]).tobytes() == np.asarray(b[k]).tobytes() for k in a)


def _refused(fn) -> str | None:
    try:
        fn()
    except (CB.BaselineRefused, RD.ReadingRefused, CE.EngineRefused, PG.PreGateRefused, CR.ReadingRefused) as e:
        return str(e)
    return None


def matched() -> dict:
    """Item 14: each matched baseline is its registered job with exactly the election's keys changed; with the election
    removed it is the registered job key for key and reads the registered arm byte for byte; the baseline mode admits
    the election for exactly P-14e and P-16e; the job diff catches a planted extra key and a missing election key; the
    named control reproduces only when its differences are named keys."""
    w = RDC.world()
    problems: list[str] = []
    out: dict = {}
    for m, reg in CB.MATCHED.items():
        r = w.baselines[reg]
        e = CB.elect(r)
        diff = CB.job_diff(r.args, e.args)
        if e.name != m or sorted(diff) != sorted(CB.ELECTION_KEYS):
            problems.append(f"{m}: the diff is {diff}")
        if CB.baseline_diff_problems(m, r, e):
            problems.append(f"{m}: {CB.baseline_diff_problems(m, r, e)}")
        u = CB.unelect(e, r)
        if CB.job_diff(r.args, u.args) or u.name != reg:
            problems.append(f"{m}: unelected differs at {CB.job_diff(r.args, u.args)}")
        a_reg, a_un = _arm(r, w), _arm(u, w)
        if not _bytes_equal(a_reg, a_un):
            problems.append(f"{m}: the unelected arm is not the registered arm byte for byte")
        a_el = _arm(e, w)                                    # admitted: the election reaches the race
        out[m] = {"arm_keys": len(a_el), "differs_from_registered": not _bytes_equal(a_reg, a_el)}
        # planted: a non-election key changed on the matched job
        bad = dataclasses.replace(e, args={**e.args, "draws": {**e.args["draws"], "one_at_a_time": 7.0}})
        if not any("draws.one_at_a_time" in x for x in CB.baseline_diff_problems(m, r, bad)):
            problems.append(f"{m}: a planted draws change is not caught")
        # planted: the election without its funded class
        path = dict(e.args["path"])
        path["funded_account_cls"] = r.args["path"].get("funded_account_cls")
        if path["funded_account_cls"] is None:
            path.pop("funded_account_cls")
        half = dataclasses.replace(e, args={**e.args, "path": path})
        if not any("funded_account_cls" in x for x in CB.baseline_diff_problems(m, r, half)):
            problems.append(f"{m}: a missing election key is not caught")
    # the baseline mode: the election for exactly the two
    p14 = w.baselines["p14"]
    e14 = CB.elect(p14)
    plants = {
        "a registered name with the election": lambda: _arm(dataclasses.replace(e14, name="p14"), w),
        "a matched name without it": lambda: _arm(dataclasses.replace(p14, name="p14e"), w),
        "the election on P-15": lambda: CB.elect(w.baselines["p15"]),
        "an elected job elected again": lambda: CB.elect(dataclasses.replace(e14, name="p14")),
    }
    for label, fn in plants.items():
        if _refused(fn) is None:
            problems.append(f"not refused: {label}")
    # the named control (section 6)
    cap = {**p14.args, "path": {**p14.args["path"], "max_total_accounts": 4}}
    got = CB.control_check(cap, p14.args)
    if not got["reproduces"] or got["named_keys"] != ["cap"]:
        problems.append(f"a cap-only difference does not reproduce: {got}")
    s1 = {**cap, "draws": {**p14.args["draws"], "hold_to_own_exit": not p14.args["draws"].get("hold_to_own_exit")}}
    got2 = CB.control_check(s1, p14.args)
    if got2["reproduces"] or "draws.hold_to_own_exit" not in got2["other"]:
        problems.append(f"another key's difference reproduces: {got2}")
    el = CB.control_check(e14.args, p14.args)
    if el["reproduces"]:
        problems.append("the election reproduces the control (it is no named key of the control's)")
    six = CB.six_jobs(w)
    if tuple(six) != CB.SIX:
        problems.append(f"the six are {tuple(six)}")
    return {"ok": not problems, "problems": problems, "matched": out}


def _runner(w):
    rn = CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=RDC.PARAMS)
    rn.world = dataclasses.replace(w, coin_role=CSS.TESTS_ROLE, coin_source=CSS.world_coin)
    return rn


def pregate() -> dict:
    """Item 15: the pre-gate protocol is the deciding size's; the pre-gate reading is the reader's own deciding-size
    baseline call (same starts, seeds and coin), so the survey's repeat equals it byte for byte; a reading on other
    keys differs and the recompute refuses; the combined runner refuses a world without its coin source."""
    problems: list[str] = []
    spec = CV.load_spec(DRAFT.read_bytes())
    p = PG.protocol(spec)
    if (tuple(p.seeds), tuple(p.starts)) != (CSS.pre_gate_range(), (5, 0)) or p != CE.size_protocol(spec, "deciding"):
        problems.append(f"the pre-gate protocol {p}")
    w = RDC.world()
    rn = _runner(w)
    if rn.world.coin()[1] != CSS.PARTS["CS-T"]:
        problems.append("the synthetic world does not draw the combined tests' part")
    if _refused(lambda: setattr(CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                                                  source_params=RDC.PARAMS), "world", w)) is None:
        problems.append("a world without the combined coin source is not refused")
    rd = CE.EngineReader(rn, spec, CE.Scorer(None, None, None), base_design={}, gate=lambda v: None,
                         gate_keys=())
    orig, orig_p = CE.size_protocol, PG.protocol
    try:
        CE.size_protocol = lambda s, size: _light(rn.world)       # the light stand-in, for both calls alike
        PG.protocol = lambda s: CE.size_protocol(s, PG.SIZE)      # (its own check is read apart, below)
        starts, arms = PG.read(rd)
        starts2, arms2 = rd.baseline_arms("deciding")
        eq = CR.recompute_equality(arms, arms2)
        if starts != starts2 or not eq["equal"]:
            problems.append(f"the pre-gate reading is not the survey's: {eq}")
        CE.size_protocol = lambda s, size: _light(rn.world, 1)    # planted: the survey reads other starts
        _s3, arms3 = rd.baseline_arms("deciding")
        eq3 = CR.recompute_equality(arms, arms3)
        if eq3["equal"] or _refused(lambda: CR.check_recompute(eq3)) is None:
            problems.append("a reading on other starts is not caught")
        # planted: the pre-gate's protocol off the deciding size
        PG.protocol = orig_p
        CE.size_protocol = lambda s, size: dataclasses.replace(orig(s, size), start_stride=10)
        if _refused(lambda: PG.protocol(spec)) is None:
            problems.append("a pre-gate protocol off the deciding size is not refused")
    finally:
        CE.size_protocol, PG.protocol = orig, orig_p
    if tuple(arms) != CV.BASELINES:
        problems.append(f"the pre-gate read {tuple(arms)}")
    return {"ok": not problems, "problems": problems, "starts": len(starts)}


def nreq() -> dict:
    """Item 13: `combined_reading.n_req` equals F-15's `ts_runner.n_req` at m = 54 and every archetype's w by phase."""
    from extended import ts_runner as TR

    problems = []
    seen = {}
    for c in CSP.cells():
        got = CR.n_req_by_phase(c)
        for ph, w in zip(CR.PHASES, CSP.archetypes()[c.archetype]):
            want = TR.n_req(54, float(w))
            if got[ph] != want:
                problems.append(f"{c.name} {ph}: {got[ph]} vs {want}")
            seen[(c.archetype, ph)] = got[ph]
    return {"ok": not problems, "problems": problems, "values": len(seen)}


def playbook() -> dict:
    """Item 2's playbook lines: on the toy base design, the elected `table` cell's lever lines state the target by
    phase, S4 by phase with the paid accounts' table, and the election (A14), each value read from the job; the size
    rule refuses the paid table (not stated yet); without the paid read the page is written, its funded dollars by
    balance (the opening at the activation's balance, the after's at any other) and the one band worded; a planted
    lever-line mutant (the after's dollars dropped) is caught."""
    import survey_runner_child as RCH

    from extended import combined_funded as CF
    from extended import dll_election as DE
    from extended import survey_parts as SP
    from extended import survey_playbook as PBW
    from extended import survey_route as SR

    problems: list[str] = []
    rule = CF.s4_rule()
    sp, rsp = RCH.toy_space()
    b = RCH.base()
    base = RCH.toy_design(sp, A3="one")
    kw = dict(base=b, side_rules=RCH.RW.SIDE_RULES, source_params={"rl3": RCH.RW.RL3_PARAMS}, band=SR.ONE_BAND)
    cell = CSP.Cell(2000.0, "table", "elected", 1)
    d = CSP.design_of(cell, base, rule)
    j = RN.design_job(d, rsp, **kw)
    rows = {r[0]: r[1:] for r in PBW.lever_lines(j)}
    ev, op, af = CSP.archetypes(rule)["table"]
    e = j.args["dll_election"]
    want = {"S2": f"{ev:g} x the stop in an evaluation, {op:g} x on a funded account's opening trade and {af:g} x",
            "S4": f"{rule.opening:g} dollars at the stop on a funded account's opening trade",
            "A14": f"elect the {e.dll:g} dollar daily loss limit"}
    for k, piece in want.items():
        if k not in rows or piece not in rows[k][1]:
            problems.append(f"the lever line {k} lacks {piece!r}: {rows.get(k)}")
    if f"{rule.after:g} dollars on every trade after it" not in rows["S4"][1] or RN.POLICY_ID not in rows["S4"][1]:
        problems.append(f"S4's after-opening dollars or the paid table not stated: {rows['S4']}")
    if rows["A14"][0] != DE.ELECTED:
        problems.append("A14's value is not elected")
    if _refused_pb(lambda: PBW.write(j), PBW) is None:
        problems.append("the paid table's sizing is not refused")
    d2 = {k: v for k, v in d.items() if k != SP.PAID_KEY}
    j2 = RN.design_job(d2, rsp, **kw)
    pb = PBW.write(j2)
    page = PBW.render(pb)
    start = float(SR.funded_start_balance(j2.args["path"].get("funded_account_cls")))
    s = pb.size
    if (s.risk_of("funded", start), s.risk_of("funded", start + 1.0)) != (float(rule.opening), float(rule.after)):
        problems.append("the size rule's funded dollars are not the opening's at the start and the after's elsewhere")
    for piece in (f"at the activation's balance {start:g}: the opening trade; at any other balance {rule.after:g}",
                  "(the one stop band, the same for every design of the family)",
                  f"The {e.dll:g} dollar daily loss limit is elected"):
        if piece not in page:
            problems.append(f"the page lacks {piece!r}")
    bad = PBW.page_problems(pb, j2, page)
    if bad:
        problems.append(f"page_problems: {bad}")
    for label, mut in (("S4 after", page.replace(f"{rule.after:g} dollars on every trade after it", "")),
                       ("the election", page.replace("- A14 = elected", "- A14 = none")),
                       ("the one band", page.replace("the one stop band, the same", "the stop band, the same")),
                       ("the target by phase", page.replace("x on a funded account's opening trade and", "x and"))):
        if mut == page or not PBW.page_problems(pb, j2, mut):
            problems.append(f"a page without {label} is not caught")
    return {"ok": not problems, "problems": problems}


def _refused_pb(fn, PBW) -> str | None:
    try:
        fn()
    except PBW.PlaybookRefused as ex:
        return str(ex)
    return None


COMMANDS = {"matched": matched, "pregate": pregate, "nreq": nreq, "playbook": playbook}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in COMMANDS:
        print(json.dumps({"ok": False, "error": f"usage: combined_part2_child.py {'|'.join(COMMANDS)}"}))
        return 2
    out = COMMANDS[argv[1]]()
    print(json.dumps(out, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""The child process of `tests/test_combined_part2.py` (Q-297b part 2, E-414): items 13, 14 and 15 and the driver's
engine side on synthetic bars only (`tests/survey_reading_child.py`'s toy world, its four baselines stood in by toy
design jobs), the vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/combined_part2_child.py matched   # item 14: P-14e and P-16e, the job diff, the arm byte for byte
    python tests/combined_part2_child.py pregate   # item 15: keyed as the deciding-size baseline arm; the recompute
    python tests/combined_part2_child.py nreq      # item 13: n_req equals F-15's own function at every archetype's w
    python tests/combined_part2_child.py playbook  # item 2: the playbook's per-phase, S4-by-phase and election lines
    python tests/combined_part2_child.py wiring    # part 2b: part 3's pieces in the driver; D-429 surfaced
    python tests/combined_part2_child.py runscript # part 2b: the survey's run script without the engine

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


def _news():
    from extended import combined_news as CN

    return CN.NewsRule.load(CN.HOLD), CN.M3Spec.load()


def _toy_bundles(w, modes=None) -> dict:
    """Q-297b part 3b's bundles stood in on the toy world: for each rule's mode, the registered four's toy jobs as
    bundles marked built under that rule (`combined_news.NEWS_KEY` in their meta) -- the toy tables uncut (the rule's
    cut itself is part 3b's tests'), so the arms they give equal the registered jobs' byte for byte; the plumbing is
    under test (which bundle is read, under which rule, through which job)."""
    from types import SimpleNamespace as NS

    from extended import combined_news as CN

    out = {}
    for mode in (modes or (CN.HOLD, CN.FLATTEN)):
        r = CN.NewsRule.load(mode)
        out[mode] = {b: NS(name=b, dates=tuple(w.baselines[b].dates), blocks=list(w.baselines[b].blocks),
                           args=dict(w.baselines[b].args), facts=dict(w.baselines[b].facts),
                           meta={CN.NEWS_KEY: {"mode": r.mode, "files": dict(r.key["files"])}})
                     for b in CB.REGISTERED}
    return out


def _runner(w, rule=None, m3=None, bundles=None):
    r0, m0 = _news()
    rn = CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=RDC.PARAMS,
                           news_rule=rule or r0, m3=m3 or m0,
                           rule_bundles=_toy_bundles(w) if bundles is None else bundles)
    rn.world = dataclasses.replace(w, coin_role=CSS.TESTS_ROLE, coin_source=CSS.world_coin)
    return rn


def _toy_ctx():
    """The floor's context on the toy world: a runner id other than the Topstep runner's (the real run's default,
    under which BEA's undeclared calendar refuses -- shown in `tests/test_combined_part2.py`)."""
    return CE.news_context("tests:combined_part2_child")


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
    r0, m0 = _news()
    if _refused(lambda: setattr(CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                                                  source_params=RDC.PARAMS, news_rule=r0, m3=m0), "world", w)) is None:
        problems.append("a world without the combined coin source is not refused")
    rd = CE.EngineReader(rn, spec, CE.Scorer(None, None, None), base_design={}, gate=lambda v: None,
                         gate_keys=(), news_ctx=_toy_ctx())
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
    rule states the paid table (Q-297b part 2b: `_paid_checks`); without the paid read the page is written, its funded dollars by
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
    kw = dict(base=b, side_rules=RCH.RW.SIDE_RULES, source_params={"rl3": RCH.RW.RL3_PARAMS}, band=SR.ONE_BAND,
              a3_cap_one=CSP.A3_CAP_ONE)                 # Q-304 #7: the family's A3, as the engine's job passes it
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
    problems += _paid_checks(j, PBW, af)                         # Q-297b part 2b: the paid table stated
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


def _paid_checks(j, PBW, w_after) -> list[str]:
    """Q-297b part 2b: the page states the paid accounts' sizing -- the job's paid branch (the registered table's, its
    R the after's w), its lookup the vendored `Tiers.decide`'s on every combination of the table's thresholds (and
    one value below the lowest), the page held to the job by `page_problems`, a dropped table line caught, and the log
    check refusing it by name."""
    import itertools

    out: list[str] = []
    pb = PBW.write(j)
    tp = pb.size.paid
    if tp is None or tp.policy_id != RN.POLICY_ID or tp.w != float(w_after):
        return [f"the paid table is not stated: {tp}"]
    froms: dict[str, set] = {}

    def walk(node):
        if hasattr(node, "tiers"):
            for f, child in node.tiers:
                froms.setdefault(node.on, set()).add(float(f))
                walk(child)
    walk(tp.root)
    grid = {k: sorted(v) + [min(v) - 1.0] for k, v in froms.items()}
    names = sorted(grid)
    n = bad = 0
    for vals in itertools.product(*(grid[k] for k in names)):
        st = dict(zip(names, vals))
        n += 1
        if tp.leaf(st)[0] != tp.root.decide(st, [])[1]:
            bad += 1
    if bad or n < 1000:
        out.append(f"the paid lookup differs from the vendored rule on {bad} of {n} states")
    page = PBW.render(pb)
    got = PBW.page_problems(pb, j, page)
    if got:
        out.append(f"the paid page's problems: {got}")
    lines = tp.lines()
    mid = "    " + lines[len(lines) // 2] + "\n"
    mut = page.replace(mid, "", 1)
    if mut == page or not PBW.page_problems(pb, j, mut):
        out.append("a page with a paid table line dropped is not caught")
    if _refused_pb(lambda: PBW.log_problems(pb, [], None, (), 0, {}, {}), PBW) is None:
        out.append("the log check reads a paid table it holds no state for")
    return out


def _refused_pb(fn, PBW) -> str | None:
    try:
        fn()
    except PBW.PlaybookRefused as ex:
        return str(ex)
    return None


class _Sc:
    """A stand-in scorer: the wiring under test is the reader's, not W42-R2's scoring."""

    def reading(self, rid, arm, starts, no_harm=None, refused=None, size=None, seeds=None):
        prov = {} if size is None else {"size": size, "seeds": tuple(seeds or ()), "starts": tuple(starts)}
        return CV.Reading(rid, np.zeros(1), {}, {}, refused, **prov)       # the real scorer's provenance (m-3)


def wiring() -> dict:
    """Q-297b part 2b on the toy world: (1) the runner puts the deciding news rule on every world it takes and refuses
    M3 on a calendar other than the floor's and the flatten rule as the deciding one; (2) every design's job carries
    exactly section 1's three named keys (`combined_news.NAMED_KEYS`, one list with `combined_baselines.NAMED`) and
    the shared cap's provenance; (3) the six baselines' jobs carry them, each held to the job-diff test (a planted
    extra key caught), and `survey.news_check_baselines` reads every arm's report (a planted violation refused),
    M3's count and the D-429 count beside each; (4) the D-429 count surfaced leaves the arm byte for byte and equals
    the paths' own; (5) a design reading carries its report, M3 count, D-429 count and supply beside; (6) the flatten
    stress reads under its own arm name, beside, (6b) with the six baselines' flatten arms read once from the bundles
    under the flatten rule; (3b) the deciding baselines are read from the bundles under the hold rule (stood in by the
    toy's registered jobs, `_toy_bundles`: the arms equal byte for byte), a bundle under another rule refused by the
    survey's jobs and by the runner, a bundle's argument outside the named keys caught by the job-diff test, the flatten
    rule without its bundles refused; (7) the control's diff names the three keys."""
    from types import SimpleNamespace as NS

    from extended import combined_news as CN
    from extended import survey as SV
    from extended import survey_parts as SP
    from extended import survey_replay as SRP

    problems: list[str] = []
    out: dict = {}
    rule, m3 = _news()
    w = RDC.world()
    sp = RDC._W["sp"]
    rn = _runner(w, rule, m3)
    nw = rn.world.news_windows
    from extended import combined_conventions as CC   # Q-304 #11: the rule's windows under the verified half-days

    # E-429: #11 held off for both arms (`half_days` false), so the world reads the rule's windows bare; with it on,
    # wrapped by the verified half-days
    if rn.conventions.half_days:
        inner = nw.inner if isinstance(nw, CC.HalfDayWindows) else None
    else:
        inner = None if isinstance(nw, CC.HalfDayWindows) else nw
    if not (isinstance(inner, CN.DayWindows) and inner.news_rule is rule and nw.news_rule is rule):
        problems.append(f"the runner's world reads {type(nw).__name__}, not the rule's windows (half-days "
                        f"{rn.conventions.half_days})")
    other = CN.M3Spec(tuple(m3.minutes[1:]), m3.calendars)          # planted: M3 off the floor's calendar
    if _refused(lambda: _runner(w, rule, other)) is None:
        problems.append("M3 on another calendar than the floor's is not refused")
    if _refused(lambda: _runner(w, CN.NewsRule.load(CN.FLATTEN), m3)) is None:
        problems.append("the flatten rule as the deciding rule is not refused")
    if set(CB.named_keys()) != set(CN.NAMED_KEYS):
        problems.append(f"the two named-key lists differ: {CB.named_keys()} vs {CN.NAMED_KEYS}")
    # (2) the design's job
    sched = SP.make_schedule()
    d = RDC.toy(sp)
    sc = sched(d)
    j = rn.job(sc, rn.world.base)
    plain = RN.design_job(sc["design"], SP.route_space(sc["slots"]), base=rn.world.base, side_rules=rn.side_rules,
                          source_params=rn.source_params, band=CSP.BAND,
                          a3_cap_one=sc["design"].get("A3") == CSP.A3_FIXED)   # Q-304 #7: as the engine's job
    # Q-304: the design's job is the plain job under the family's account conventions and the named keys, nothing else
    from extended import combined_conventions as CC

    diff = CN.job_diff(CC.apply(plain.args, rn.conventions), j.args)
    if set(diff) != set(CN.NAMED_KEYS) or j.args["path"]["max_total_accounts"] != CN.SHARED_CAP:
        problems.append(f"the design's job differs in {diff}")
    conv_keys = set(CN.job_diff(plain.args, j.args)) - set(CN.NAMED_KEYS)
    want_conv = {(CC.KEY,), ("draws", "protocol"), ("draws", "sizing"), ("path", "payout_timing"),
                 ("path", "combine_account_cls"), ("path", "funded_account_cls")}
    if conv_keys != want_conv or j.provenance.get(CC.KEY) != CC.TEXT:
        problems.append(f"the conventions' keys on the design's job {sorted(conv_keys)}")
    if j.provenance.get("joint_cap") != CE.SHARED_CAP_TEXT:
        problems.append("the design's provenance does not state the shared cap")
    out["design_keys"] = sorted(".".join(k) for k in diff)
    # (3) the baselines
    spec = CV.load_spec(DRAFT.read_bytes())
    rd = CE.EngineReader(rn, spec, _Sc(), base_design=d, gate=lambda v: None, gate_keys=(), news_ctx=_toy_ctx())
    orig, band0 = CE.size_protocol, CE.CSP.BAND
    try:
        CE.size_protocol = lambda s_, size: _light(rn.world)
        starts, arms = rd.baseline_arms("deciding")
        bb = rd.baseline_beside["deciding"]
        jobs = CB.survey_jobs(rn.world, rule=rule, m3=m3)
        for b in CB.SIX:
            a = jobs[b].args
            if a.get(CN.NEWS_KEY) != {"mode": rule.mode, "files": dict(rule.key["files"])} or a.get(CN.M3_KEY) is not m3 \
                    or a["path"]["max_total_accounts"] != CN.SHARED_CAP:
                problems.append(f"baseline {b}'s job lacks a named key")
            rep_, busy = bb["news"].get(b) or {}, bb["busy"].get(b) or {}
            if int(rep_.get("violations", -1)) != 0 or not isinstance(rep_.get(CN.M3_COUNT), int):
                problems.append(f"baseline {b}'s report: {rep_}")
            if busy.get("paths") != len(starts) * len(LIGHT_SEEDS) or busy.get("paths_unsurfaced") != 0:
                problems.append(f"baseline {b}'s D-429 count: {busy}")
        out["baselines"] = {b: {"m3": bb["news"][b][CN.M3_COUNT], "skipped_busy": bb["busy"][b]["skipped_busy"]}
                            for b in CB.SIX}
        planted = dataclasses.replace(jobs["p15"], args={**jobs["p15"].args, "draws": {**jobs["p15"].args["draws"],
                                                                                         "one_at_a_time": 9.0}})
        if not CB.baseline_diff_problems("p15", rn.world.baselines["p15"], planted):
            problems.append("a planted extra key on a survey baseline's job is not caught")
        bad = {k: dict(v) for k, v in bb["news"].items()}
        bad["p16"]["violations"] = 1
        try:
            SV.news_check_baselines(_toy_ctx(), bad, names=CB.SIX)
            problems.append("a planted baseline violation is not refused")
        except SV._Refused:
            pass
        # (4) the D-429 count beside, the arm unchanged
        st = RD.starts_of(rn.world.dates, _light(rn.world))
        busy_b: dict = {}
        a1 = RD.baseline_arm(jobs["p14"], st, LIGHT_SEEDS, world=rn.world)
        a2 = RD.baseline_arm(jobs["p14"], st, LIGHT_SEEDS, world=rn.world, busy_out=busy_b)
        if not _bytes_equal(a1, a2):
            problems.append("surfacing the D-429 count moved the arm")
        seed, part = rn.world.coin()
        n = 0
        for s_ in st:
            rec = SRP.simulate(jobs["p14"].blocks, jobs["p14"].args, jobs["p14"].facts, s_.index, list(LIGHT_SEEDS),
                               s_.horizon, levers=SRP.levers_of({}), dates=list(jobs["p14"].dates),
                               min_rpc=RN.arm_min_rpc("p14", rn.world.tick_value), seed=seed, part=part, history=0,
                               block_sessions=len(jobs["p14"].dates), calendar=RD.calendar_set(jobs["p14"].dates),
                               keep_paths=True, log=True)
            n += sum(int(getattr(p_, SRP.BUSY_ATTR)) for p_ in rec.paths)
        if busy_b.get("skipped_busy") != n:
            problems.append(f"the D-429 count {busy_b} is not the paths' {n}")
        miss: dict = {}
        RD.busy_add(miss, [NS()])                                     # planted: a path that carries none
        if miss != {"skipped_busy": 0, "paths": 1, "paths_unsurfaced": 1}:
            problems.append(f"a path without the count is not counted unsurfaced: {miss}")
        # (5) a design reading's beside. A band whose narrow edge is H4's (`lever_space.stop_band()`, the one band's
        # before Q-299 fix round 1 moved it to the cost floor) leaves the toy route no trade (the toy's stops lie under
        # it: the toy's offers, not the code under test), so it is planted here: under it the flatten stress records
        # the runner's refusal, beside, unraised; the design readings below stand the band aside
        from extended import lever_space as LS

        dof, ob = CE.CSP.design_of, LS.one_band
        CE.CSP.design_of = lambda cell, base, *a: d
        LS.one_band = LS.stop_band
        try:
            fs0 = rd.flatten_stress(CSP.Cell(2000.0, "table", "off", 1))
        finally:
            CE.CSP.design_of, LS.one_band = dof, ob
        if "no trade" not in str(fs0.get("refused")) or fs0["deciding"] is not False:
            problems.append(f"the flatten stress's runner refusal is not recorded beside: {fs0}")
        CE.CSP.BAND = None
        r = rd._read("toy", d, "deciding")
        side = rd.beside.get("toy") or {}
        tot = (side.get("supply") or {}).get("total") or {}
        if r.refused is not None or not isinstance((side.get("news") or {}).get(CN.M3_COUNT), int) \
                or side.get("busy", {}).get("paths_unsurfaced") != 0 or not isinstance(tot.get("skipped_busy"), int):
            problems.append(f"the design reading's beside: refused {r.refused}, {side.get('busy')}, {tot}")
        out["design"] = {"m3": (side.get("news") or {}).get(CN.M3_COUNT), "skipped_busy": tot.get("skipped_busy")}
        # (6) the flatten stress, beside
        dof = CE.CSP.design_of
        CE.CSP.design_of = lambda cell, base, *a: d
        try:
            fs = rd.flatten_stress(CSP.Cell(2000.0, "table", "off", 1))
        finally:
            CE.CSP.design_of = dof
        if fs["arm"] != CN.STRESS_ARM or fs["deciding"] is not False or fs["calendar"]["mode"] != CN.FLATTEN:
            problems.append(f"the flatten stress: {fs['arm']}, {fs['deciding']}, {fs['calendar'].get('mode')}")
        out["flatten"] = {"news_floor": fs["news_floor"], "m3": (fs["news"] or {}).get(CN.M3_COUNT)}
        # (6b) part 3b: the six baselines' flatten arms, from the bundles under the flatten rule, read once, beside
        bf = fs["baselines"]
        if tuple(bf) != CB.SIX or any(v["arm"] != CN.STRESS_ARM or v["deciding"] is not False
                                      or v["calendar"]["mode"] != CN.FLATTEN or v["news_floor"] != "holds"
                                      for v in bf.values()) or rd.baseline_flatten() is not bf:
            problems.append(f"the baselines' flatten stress: {sorted(bf)}")
        out["baseline_flatten"] = {b: (v["news"] or {}).get(CN.M3_COUNT) for b, v in bf.items()}
        # (3b) part 3b: the deciding baselines are read from the bundles under the hold rule, each refused on a bundle
        # built under another rule, and held to the job-diff test (a planted argument caught)
        hold_b = rn.rule_bundles(rule)
        if hold_b is not rn._rule_bundles[CN.HOLD]:
            problems.append("the runner does not hand out its bundles under the hold rule")
        jb = CB.survey_jobs(rn.world, rule=rule, m3=m3, bundles=hold_b)
        j0 = CB.survey_jobs(rn.world, rule=rule, m3=m3)
        st_ = RD.starts_of(rn.world.dates, _light(rn.world))
        for b in ("naive_coin", "p14e"):
            if not _bytes_equal(RD.baseline_arm(jb[b], st_, LIGHT_SEEDS, world=rn.world),
                                RD.baseline_arm(j0[b], st_, LIGHT_SEEDS, world=rn.world)):
                problems.append(f"{b}: the stand-in bundles' arm is not the registered job's byte for byte")
        crossed = {**hold_b, "p15": rn._rule_bundles[CN.FLATTEN]["p15"]}           # planted: one under the stress
        if _refused(lambda: CB.survey_jobs(rn.world, rule=rule, m3=m3, bundles=crossed)) is None:
            problems.append("a bundle built under another rule is not refused")
        rn2 = _runner(w, rule, m3, bundles={CN.HOLD: crossed})
        if _refused(lambda: rn2.rule_bundles(rule)) is None:
            problems.append("the runner hands out a bundle built under another rule")
        p16 = hold_b["p16"]
        odd = NS(**{**vars(p16), "args": {**p16.args, "draws": {**p16.args["draws"], "planted": 1}}})
        if _refused(lambda: CB.survey_jobs(rn.world, rule=rule, m3=m3, bundles={**hold_b, "p16": odd})) is None:
            problems.append("a bundle's argument outside the named keys is not caught by the job-diff test")
        if _refused(lambda: CB.survey_jobs(rn.world, rule=CN.NewsRule.load(CN.FLATTEN), m3=m3)) is None:
            problems.append("the flatten rule without its bundles is not refused")
        # fix round 1, the red team's m-2: a bundle on other session dates than the world's is refused
        p14b = hold_b["p14"]
        shifted = {**hold_b, "p14": NS(**{**vars(p14b), "dates": tuple(p14b.dates[1:])})}
        why = _refused(lambda: CB.survey_jobs(rn.world, rule=rule, m3=m3, bundles=shifted))
        if why is None or "m-2" not in why:
            problems.append(f"a bundle on other session dates is not refused (m-2): {why}")
        # the red team's m-4: the baseline mode's replay (levers None) refuses a job carrying M3
        from extended import survey_route as SR

        try:
            SR.route_simulate(None, [], {"m3": m3, "path": {}}, {}, 0, [0], 0, dates=[])
            why = None
        except SR.RouteRefused as e:
            why = str(e)
        if why is None or "m-4" not in why:
            problems.append(f"route_simulate without levers does not refuse M3 (m-4): {why}")
        # fix round 1, the lead's point 7: the real world's floor (combined_floor) and M3 on its minutes go together
        from extended import combined_floor as CFL

        fm3 = CFL.m3_spec()
        if _refused(lambda: _runner(dataclasses.replace(w, news=CFL.floor_calendar()), rule, fm3)) is not None:
            problems.append("the runner refuses the floor's calendar with M3 on it")
        if _refused(lambda: _runner(w, rule, fm3)) is None:
            problems.append("M3 on the floor's minutes over a world on load_news alone is not refused")
    finally:
        CE.size_protocol = orig
        CE.CSP.BAND = band0
    # (7) the control's diff
    got = CB.control_check(j.args, rn.world.baselines["p14"].args)
    if not {"cap", "calendar", "M3"} <= set(got["named_keys"]):
        problems.append(f"the control's diff names {got['named_keys']}")
    return {"ok": not problems, "problems": problems, **out}


def _run_script():
    import importlib.util

    s = importlib.util.spec_from_file_location("_combined_survey_run", ROOT / "scripts" / "combined_survey_run.py")
    mod = importlib.util.module_from_spec(s)
    sys.modules[s.name] = mod
    s.loader.exec_module(mod)
    return mod


class _StubReader:
    """A reader that returns fixed readings (no engine, no bar): the run script's recorder and emit under test."""

    def __init__(self):
        self.beside = {"S3=2000|S2=flat|A14=off|set=1": {"news": {"m3_stood_aside": 0}, "busy": {"skipped_busy": 0}}}
        self.baseline_beside = {"deciding": {"p14": {"news": {"m3_stood_aside": 0}}}}

    @staticmethod
    def _r(rid, k, refused=None):
        c = np.asarray([np.sqrt(k + j) / 7.0 for j in range(3)], dtype=float)
        return CV.Reading(rid, c, {"L1": (0.1 * k, 0.5, "<=")}, {"F": True}, refused)

    def cell(self, c, size):
        return self._r(CV.cell_id(c), 1, None if c.setting == 1 else "the gate: planted")

    def plateau(self, c):
        return self._r(CV.cell_id(c), 2)

    def probe(self, c, kind, size, base_kind):
        return self._r(f"{CV.cell_id(c)}|probe={kind}", 3)

    def baselines(self, size):
        return {b: self._r(b, 4 + i) for i, b in enumerate(CV.BASELINES)}


def runscript() -> dict:
    """Part 2b (leftover 1): the survey's run script (`scripts/combined_survey_run.py`) without the engine: the
    preflight refuses the draft (not a pinned family file, no go row, no pre-gate, no re-run map) and a pre-gate result
    naming another declaration, read on another map or base, or edited after its manifest; the base is built in code
    from grid.fixed and the map's region (fix round 1, B-2: a hand region on the synthetic S1 reading), a planted
    grid.fixed refused; the pre-gate rows read back round-trip exact
    (`combined_pregate.from_rows`), a missing or doubled seed row refused; the recorder keeps every reading once by
    role, the emit writes the three results and the variants rows (one a role and id, each under its role's ledger
    label), a held-out id refused; the failure path writes the variants rows and the failure record. Writes only to a
    temporary folder."""
    import tempfile

    import pandas as pd

    from extended import results as XR
    from extended import survey as SV

    import survey_route_world as RW

    from extended import combined_base as CBS
    from extended import resolution_range as RES
    from extended import search_space as SS

    S = _run_script()
    problems: list[str] = []
    out: dict = {}
    spec = CV.load_spec(DRAFT.read_bytes())
    msha = "0" * 64
    with tempfile.TemporaryDirectory() as td, RW.s1_loaded():
        t = Path(td)
        mp = t / "map.csv"
        once = t / "logs" / "once.jsonl"
        once.parent.mkdir()
        # (1) the preflight on the draft: no map at the path refuses the base (B-2)
        pf = S.preflight(DRAFT, "E-1", t / "none.csv", mp, msha, lock=False, decisions_text="", results_dir=t,
                         once=once)
        want = ("is not a pinned family file", "go row E-1", "no pre-gate result", "the base design: ")
        miss = [w for w in want if not any(w in p for p in pf["problems"])]
        if pf["holds"] or miss or len(pf["problems"]) != len(want):
            problems.append(f"the draft's preflight: {pf['problems']} (missing {miss})")
        # the base built in code on a hand region (the map's shape on the synthetic S1 reading)
        sp = CBS.survey_space()
        s2 = sp.dim("S2")
        ws = RES.w_grid(float(s2.lo), float(s2.hi))
        boxes = {sl.session: (float(sp.dim(SS.slot_dim(sl.name, "S1")).lo),
                              float(sp.dim(SS.slot_dim(sl.name, "S1")).hi)) for sl in sp.slots}
        region = RES.Region(boxes, tuple(ws), {s: tuple(lo + f * (hi - lo) for f in (0.6, 0.5, 0.4, 0.3, 0.2))
                                               for s, (lo, hi) in boxes.items()})
        load0 = CBS.load_region
        CBS.load_region = lambda path, sha: region
        try:
            pfb = S.preflight(DRAFT, "E-1", t / "none.csv", mp, msha, lock=False, decisions_text="", results_dir=t,
                              once=once, space=sp)
            bsha = pfb["base_sha256"]
            if any("the base design" in p for p in pfb["problems"]) or pfb["base"] is None \
                    or bsha != CBS.base_sha256(CBS.build_base(spec.raw["grid"]["fixed"], region, sp)):
                problems.append(f"the base is not built from grid.fixed and the region: {pfb['problems']}")
            raw = DRAFT.read_text(encoding="utf-8")
            t4 = t / "t4.md"
            t4.write_text(raw.replace('"T4": 5,', '"T4": 3,', 1), encoding="utf-8")
            pft = S.preflight(t4, "E-1", t / "none.csv", mp, msha, lock=False, decisions_text="", results_dir=t,
                              once=once, space=sp)
            if pft["holds"] or not any("T4" in p for p in pft["problems"]) or pft["base"] is not None:
                problems.append(f"a planted grid.fixed T4 = 3 is not refused: {pft['problems']}")
        finally:
            CBS.load_region = load0
        # (2) the pre-gate rows read back, round-trip exact; its manifest's declaration and verdict
        got = {b: _StubReader._r(b, 5 + i) for i, b in enumerate(CV.BASELINES)}
        got["p14"].composite = np.asarray([1 / 3, np.pi / 10, -np.e / 11], dtype=float)
        rows = PG.rows(got)
        rel = "prereg/DRAFT_F-XX_combined_survey.md"
        for name, decl, verdict, b_ in (("pg_other", "prereg/F-99_combined_survey.md", "holds", bsha),
                                        ("pg_mine", rel, "holds", bsha), ("pg_failed", rel, "exit_b", bsha),
                                        ("pg_base", rel, "holds", "1" * 64)):
            XR.write_result(pd.DataFrame(rows, columns=list(PG.ROW_KEYS)), name, script="tests", seed=None,
                            parameters={"declaration": decl, "verdict": verdict, "map_sha256": msha,
                                        "base_sha256": b_}, results_dir=t,
                            description="the run script's test", require_seed=False)
        back = PG.from_rows(pd.read_csv(t / "pg_mine.csv", float_precision="round_trip").to_dict("records"))
        if not CR.recompute_equality({b: {"c": back[b].composite} for b in back},
                                     {b: {"c": np.asarray(got[b].composite, float)} for b in got})["equal"]:
            problems.append("the pre-gate rows do not read back byte for byte")
        if any(dict(back[b].limits) != {k: (float(v), float(bd), d) for k, (v, bd, d) in got[b].limits.items()}
               for b in CV.BASELINES):
            problems.append("the pre-gate limits do not read back")
        seeds = [r for r in rows if str(r["measure"]).startswith(PG.SEED_MEASURE)]
        for planted in ([r for r in rows if r is not seeds[1]], rows + [seeds[0]]):
            if _refused(lambda: PG.from_rows(planted)) is None:
                problems.append("a missing or doubled seed row is not refused")
        CBS.load_region = lambda path, sha: region
        try:
            for name, want_bad in (("pg_other", True), ("pg_mine", False), ("pg_failed", True)):
                pf2 = S.preflight(DRAFT, "E-1", t / f"{name}.csv", mp, msha, lock=False, decisions_text="",
                                  results_dir=t, once=once, space=sp)
                if any("pre-gate result names" in p for p in pf2["problems"]) is not want_bad \
                        or any("was read on the map" in p for p in pf2["problems"]):
                    problems.append(f"the pre-gate manifest check on {name}: {pf2['problems']}")
            for name, m_ in (("pg_base", msha), ("pg_mine", "2" * 64)):     # planted: another base, another map
                pf4 = S.preflight(DRAFT, "E-1", t / f"{name}.csv", mp, m_, lock=False, decisions_text="",
                                  results_dir=t, once=once, space=sp)
                if not any("was read on the map" in p for p in pf4["problems"]):
                    problems.append(f"a pre-gate read on another map or base is not caught ({name}): {pf4['problems']}")
        finally:
            CBS.load_region = load0
        edited = t / "pg_mine.csv"
        edited.write_text(edited.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        pf3 = S.preflight(DRAFT, "E-1", edited, mp, msha, lock=False, decisions_text="", results_dir=t, once=once)
        if not any("does not match its manifest" in p for p in pf3["problems"]):
            problems.append(f"an edited pre-gate result is not caught: {pf3['problems']}")
        # (3) the recorder and the emit
        rec = S.Recorder(_StubReader())
        cells = spec.cells[:3]
        for c in cells:
            rec.cell(c, "screen")
        rec.cell(cells[0], "deciding")
        rec.plateau(cells[1])
        rec.probe(cells[0], "rl3", "deciding", None)
        rec.baselines("deciding")
        rec.baselines("deciding")                                # read twice, recorded once
        if sum(r["role"] == "baseline" for r in rec.rows) != len(CV.BASELINES):
            problems.append("the baselines are not recorded once a size")
        fid = CV.cell_id(cells[0])
        fin = [{"cell": fid, "set": list(CV.BASELINES), "carries": {"T1_ny_am": "p14", "L": 5}, "gaps": {},
                "limits": {}, "probe_rl3": {"d": 0.0}, "flatten_stress": {"deciding": False}}]
        outc = CV.Outcome(fin, None, [("screen", fid)], {"finalists": 1}, {"control": {"reproduces": True}})
        res = t / "res"
        res.mkdir()
        paths = S.emit(outc, rec, spec=spec, sha="0" * 64, params={"task": "tests"}, pages={fid: "page\r\n"},
                       carried={fid: {"A1": 1}}, writer=XR.write_result, variants_writer=SV.vendored_variants_writer,
                       results_dir=res, seed=0)
        rd = XR.read_result(paths["readings"])
        if len(rd) != len(rec.rows) or list(rd["role"]) != [r["role"] for r in rec.rows]:
            problems.append(f"the readings file holds {len(rd)} rows, not {len(rec.rows)} in order")
        fz = XR.read_result(paths["finalists"])
        if list(fz["id"]) != [fid] or fz["playbook"].iloc[0] != "page\n":
            problems.append("the finalists file")
        vrows = [json.loads(x) for x in Path(paths["variants"]).read_text(encoding="utf-8").splitlines() if x.strip()]
        keys = [(v["params"]["role"], v["params"]["id"]) for v in vrows]
        if len(keys) != len(set(keys)) or set(keys) != {(r["role"], r["id"]) for r in rec.rows}:
            problems.append(f"the variants rows are not one a role and id: {keys}")
        if any(int(v["seed"]) != CSS.ledger_label(S.ROLE_LABEL[v["params"]["role"]]) for v in vrows):
            problems.append("a variants row's seed is not its role's ledger label")
        if any(v["label"] != f"{v['params']['role']}:refused" for v in vrows if v["params"]["id"] == CV.cell_id(
                cells[1]) and v["params"]["role"] == "grid"):
            problems.append("a refused reading's variants row is not labelled refused")
        out["variants"] = len(vrows)
        out["readings"] = len(rec.rows)
        bad = S.Recorder(_StubReader())
        bad._add("probe", "S3=2000|probe=2024-03-01", "deciding", _StubReader._r("x", 1))
        try:
            S.variant_rows(bad, "F-XX", "0" * 64)
            problems.append("a held-out date in a variants row is not refused")
        except S.RunRefused:
            pass
        # (4) the failure path
        fres = t / "fail"
        fres.mkdir()
        exc = RuntimeError("planted")
        S.emit_failure(exc, rec, spec=spec, sha="0" * 64, params={"task": "tests"}, writer=XR.write_result,
                       variants_writer=SV.vendored_variants_writer, results_dir=fres, seed=0)
        if not (fres / "variants.jsonl").is_file() or not (fres / f"{S.NAME}_failure.csv").is_file():
            problems.append(f"the failure path wrote {sorted(p.name for p in fres.iterdir())}")
        if getattr(exc, "__notes__", None):
            problems.append(f"the failure path noted {exc.__notes__}")
    return {"ok": not problems, "problems": problems, **out}


COMMANDS = {"matched": matched, "pregate": pregate, "nreq": nreq, "playbook": playbook, "wiring": wiring,
            "runscript": runscript}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in COMMANDS:
        print(json.dumps({"ok": False, "error": f"usage: combined_part2_child.py {'|'.join(COMMANDS)}"}))
        return 2
    out = COMMANDS[argv[1]]()
    print(json.dumps(out, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

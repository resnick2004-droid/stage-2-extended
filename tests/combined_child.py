"""The child process of `tests/test_combined_build.py` (Q-297b, E-413): the combined survey's pre-pin build on synthetic
bars only (`tests/survey_parts_world.py` through `tests/survey_runner_child.py`'s toy world), the vendored tree on its
path, never the bar store. Prints one JSON line last.

    python tests/combined_child.py lanes      # item 19: the as-traded reading bit-identical across lanes and seeds
    python tests/combined_child.py broadcast  # item 19: the one-lane real path equals the every-lane one, end to end
    python tests/combined_child.py ids        # item 4 (E-405 (4) m-5): A14 in Route.design_id and point_id
    python tests/combined_child.py space      # item 5: the 48 cells at the declared levels, each reaching the job
    python tests/combined_child.py beside     # item 4 (m-6): the election's beside readings, against q282's oracle
    python tests/combined_child.py block      # item 10: the real path's block, 2020-2023 whole, nothing later
    python tests/combined_child.py probe      # item 17: the rl3 probe's job differs in NY AM's component alone
    python tests/combined_child.py screen     # item 2: the per-phase screen keys on the toy's own per-phase table
    python tests/combined_child.py s4         # item 3: S4 by phase against the vendored RiskPolicy, master byte for
                                              # byte at one figure, the funded trades' dollars end to end
    python tests/combined_child.py bandsize   # Q-299 fix round 1 (Q-298): a stop under H4's narrow edge, sized

**Item 19** (E-412 (2); the draft's head item 19): `survey_route.route_simulate` with the as-traded outcome
(`rebooked`) on the toy world, at seed indices 0 to 3 against 5 and against 9, at two coin seeds (the survey build's
tests role, part SV-T, and this family's tests role, part CS-T): every lane's `rec.rel`, `first_pass`, `first_pay`,
balances and logs (every field but the lane's own label `lane`) and its ledger equal, on three designs -- the toy
(three sessions, A3 `all`), and the combined family's form (A3 `one`, a per-phase w, the election) with A17 `none` and
with A17 `floor_target`. **Its controls:** the reflected reading (`as_walked`) at the same lanes must differ somewhere
(it reads the side coin lane by lane), and a planted one-cent change in one lane's balance is found by the comparator.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_runner_child as RC  # noqa: E402  (puts the vendored tree on the path)

import numpy as np  # noqa: E402

import q282_child as Q282  # noqa: E402
from extended import combined_seeds as CSS  # noqa: E402
from extended import dll_election as DE  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402

PHASES = {"evaluation": 1.5, "funded_open": 3.0, "funded_after": 1.0}
#: item 19's declared lanes: indices 0 to 3 against 5 and against 9
LANES_A, LANES_B, LANES_C = (0, 1, 2, 3), (5,), (9,)


def _coins() -> list[tuple[str, int, int]]:
    """The two coin seeds: the survey build's tests role (SV-T) and this family's (CS-T), each issued and checked."""
    s1 = SVS.issue("survey_topstep_tests")
    SVS.check_use(s1, "coin", SVS.PARTS["SV-T"])
    s2, p2 = CSS.coin(CSS.TESTS_ROLE)
    return [("survey_topstep_tests", int(s1), SVS.PARTS["SV-T"]), ("combined_tests", int(s2), int(p2))]


def _designs() -> dict:
    sp, rsp = RC.toy_space()
    b = RC.base()
    return {"toy": Q282.prepared(sp, rsp, b, dll=None),
            "combined": Q282.prepared(sp, rsp, b, dll=DE.ELECTED, phase_w=PHASES, A3="one"),
            "combined_a17": Q282.prepared(sp, rsp, b, dll=DE.ELECTED, phase_w=PHASES, A3="one",
                                          a17="floor_target")}


def _sim(prep, lanes, seed: int, part: int, outcome: str):
    start, horizon = RC.window(prep)
    cal = frozenset(date.fromisoformat(x) for x in prep.dates)
    rec, _ = SR.route_simulate(prep.table, prep.blocks, prep.args, prep.facts, start, list(lanes), horizon,
                               dates=list(prep.dates), levers=prep.job.levers, seed=seed, part=part, history=0,
                               block_sessions=len(prep.dates), calendar=cal, arm=RN.ARMS[RN.POINT], keep_paths=True,
                               min_rpc=float(prep.job.min_rpc), outcome=outcome)
    return rec


def _canon(x):
    return json.dumps(x, sort_keys=True, default=repr)


def lane_view(rec, j: int) -> dict:
    """One lane's readings, as item 19 compares them: rel, first_pass, first_pay, balance, the race log without the
    lane's own label, and the booked ledger."""
    log = [{k: v for k, v in e.items() if k != "lane"} for e in rec.logs[j]]
    trades = list(getattr(rec.paths[j], "trades", None) or [])
    return {"rel": np.asarray(rec.rel[j], float), "first_pass": int(rec.first_pass[j]),
            "first_pay": int(rec.first_pay[j]), "balance": float(np.asarray(rec.balance)[j]),
            "log": _canon(log), "trades": _canon(trades)}


def differ(a: dict, b: dict) -> list[str]:
    out = []
    if not np.array_equal(a["rel"], b["rel"], equal_nan=True):
        out.append("rel")
    for k in ("first_pass", "first_pay"):
        if a[k] != b[k]:
            out.append(k)
    if not (a["balance"] == b["balance"] or (math.isnan(a["balance"]) and math.isnan(b["balance"]))):
        out.append("balance")
    for k in ("log", "trades"):
        if a[k] != b[k]:
            out.append(k)
    return out


def lanes() -> dict:
    problems: list[str] = []
    counts: dict = {}
    reflected_differs = False
    for name, prep in _designs().items():
        ref = None
        n_booked = 0
        for role, seed, part in _coins():
            views = []
            for lanes_ in (LANES_A, LANES_B, LANES_C):
                rec = _sim(prep, lanes_, seed, part, "rebooked")
                views += [(lanes_[j], lane_view(rec, j)) for j in range(len(lanes_))]
            ref = views[0][1] if ref is None else ref
            n_booked = max(n_booked, len(json.loads(ref["trades"])))
            for idx, v in views:
                bad = differ(ref, v)
                if bad:
                    problems.append(f"{name} {role} lane {idx}: {bad}")
            refl = _sim(prep, LANES_A, seed, part, "as_walked")
            rv = [lane_view(refl, j) for j in range(len(LANES_A))]
            if any(differ(rv[0], x) for x in rv[1:]):
                reflected_differs = True
        counts[name] = {"booked": n_booked}
        if n_booked == 0:
            problems.append(f"{name}: no booked trade (the comparison would be vacuous)")
    # the comparator's positive control: a one-cent planted change in one lane's balance is found
    planted = dict(ref)
    planted["balance"] = ref["balance"] + 0.01
    found = differ(ref, planted) == ["balance"]
    if not reflected_differs:
        problems.append("the reflected reading's lanes never differ (the control that the comparison can fail)")
    if not found:
        problems.append("the comparator missed a planted one-cent change")
    return {"ok": not problems, "problems": problems[:20], "counts": counts,
            "reflected_differs": reflected_differs, "planted_found": found}


def broadcast() -> dict:
    """End to end: `survey_reading.real_arms` with the one-lane as-traded reading equals it read on every lane, on the
    reading child's synthetic world; its reflected reading is read on every lane either way."""
    import survey_reading_child as RDC
    from extended import survey_reading as RD

    w = RDC.world()
    sp = RDC._W["sp"]
    rn = RDC.runner(w)
    from extended import survey_parts as SP

    sched = SP.make_schedule()
    pr = RDC.protocol(w, (0, 1, 2), RDC.DECIDING_STRIDE, offset=1)
    prep = RD.prepared(rn, sched(RDC.designs(sp)["PASS_A"]))
    starts = RD.starts_of(prep.dates, pr)
    seeds = tuple(int(c) for c in pr.seeds)
    one = RD.real_arms(prep, starts, seeds, world=w, one_lane=True)
    every = RD.real_arms(prep, starts, seeds, world=w, one_lane=False)
    problems = []
    for reading in one:
        for k in one[reading]:
            if not np.array_equal(one[reading][k], every[reading][k], equal_nan=True):
                problems.append(f"{reading} {k}")
    return {"ok": not problems and len(starts) > 0, "problems": problems[:20], "starts": len(starts),
            "keys": len(one["as_traded"])}


def ids() -> dict:
    """E-405 (4) m-5: A14 `elected` enters `Route.design_id` and `point_id`; `none` and an absent A14 leave both ids
    as master's (the route without the keyword)."""
    sp, rsp = RC.toy_space()
    b = RC.base()
    d = Q282.design(sp, dll=None)
    from extended import survey_parts as SP

    rd = SP.expand(rsp, d)
    kw = dict(side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
    master = SR.route(rsp, rd, **kw)
    none = SR.route(rsp, rd, dll=DE.BASE, **kw)
    el = SR.route(rsp, rd, dll=DE.ELECTED, **kw)
    elp = SR.route(rsp, rd, dll=DE.ELECTED, phase_w=PHASES, **kw)
    pw = SR.route(rsp, rd, phase_w=PHASES, **kw)
    problems = []
    if (none.design_id, none.point_id) != (master.design_id, master.point_id):
        problems.append("A14 none changed an id")
    if el.design_id == master.design_id or el.point_id == master.point_id:
        problems.append("A14 elected left an id unchanged")
    if len({master.design_id, el.design_id, elp.design_id, pw.design_id}) != 4:
        problems.append("the four routes' design ids are not distinct")
    if el.provenance.get("route.A14") != DE.ELECTED or "route.A14" in master.provenance:
        problems.append("the provenance does not carry A14 elected alone")
    job_el = RN.design_job(Q282.design(sp, dll=DE.ELECTED), rsp, base=b, side_rules=RC.RW.SIDE_RULES,
                           source_params={"rl3": RC.RW.RL3_PARAMS})
    if job_el.route.design_id != el.design_id:
        problems.append("design_job does not hand A14 to the route")
    try:
        SR.route(rsp, rd, dll="maybe", **kw)
        problems.append("an unknown A14 level was admitted")
    except SR.RouteRefused:
        pass
    return {"ok": not problems, "problems": problems}


def _guard():
    import importlib.util

    spec = importlib.util.spec_from_file_location("combined_guard", ROOT / "tests" / "test_combined_survey_draft.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _same_decision(a, b) -> bool:
    return (float(a.risk), None if a.rr is None else float(a.rr), a.max_trades == 0) == \
        (float(b.risk), None if b.rr is None else float(b.rr), b.max_trades == 0)


def _s4_policy(proto_risk: tuple[float, float], w: dict, *, after: float | None, paid: str | None, a3: str = "one"):
    from propedge.campaign.protocols import Protocol

    proto = Protocol(name="s4", combine_rr=w["evaluation"], combine_risk=proto_risk[0], funded_rr=w["funded_after"],
                     funded_risk=proto_risk[1], trades_per_day=1, payout_path="standard",
                     max_concurrent_accounts=5, params=dict(RN.PROTOCOL_PARAMS))
    return RN.policy_for(proto, a3, SR.PhaseW(**w), None, funded_after_risk=after, paid=paid)


def s4() -> dict:
    """Item 3 (E-411 (2), E-412 (3), E-412 (5)): S4's rule and the design's policy against the vendored `RiskPolicy`
    on the registered table, the master path byte for byte at one dollar figure and no paid read, and the funded
    trades' asked dollars end to end on the toy, each with its planted defect."""
    import q203c_child as Q203
    from extended import combined_funded as CF
    from extended import survey_parts as SP

    problems: list[str] = []
    table = RN.registered_table()
    rule = CF.s4_rule(table)
    # (1) the guard's walk (re-read, no vendored import) and the vendored decide agree on every declared state
    g = _guard()
    gf = g.funded_dollars()
    if (gf["opening"], gf["opening_rr"], gf["after"], gf["after_rr"]) != \
            (rule.opening, rule.opening_rr, rule.after, rule.after_rr):
        problems.append(f"the guard's S4 {gf} is not the vendored rule's {rule}")
    root = g._policy_root()
    states = [CF.fresh_state()] + CF.won_states(rule.opening, rule.opening_rr) + CF.paid_states()
    walk_bad = 0
    for st in states:
        leaf, dec = g._decide(root, st), table.decide(st)
        lim = leaf.get("max_trades")
        if (float(leaf["risk"]), float(leaf["rr"]), (lim == 0)) != (float(dec.risk), float(dec.rr),
                                                                     dec.max_trades == 0):
            walk_bad += 1
    if walk_bad:
        problems.append(f"the guard's walk and the vendored decide differ at {walk_bad} states")
    trading_paid = {r for r, lim in CF.paid_dollars(table) if lim}
    if trading_paid != {risk for _, risk, lim in gf["paid"] if lim > 0}:
        problems.append("the guard's paid dollars are not the vendored table's")
    # (2) the design's policy asks what the table asks, at each archetype's w
    w_table = {"evaluation": 1.5, "funded_open": rule.opening_rr, "funded_after": rule.after_rr}
    w_flat = {"evaluation": 1.0, "funded_open": 1.0, "funded_after": 1.0}
    checked = 0
    for w in (w_table, w_flat):
        pol = _s4_policy((1000.0, rule.opening), w, after=rule.after, paid=RN.PAID_TABLE)
        bad = CF.decide_problems(pol, table, rule, w)
        checked += 1 + len(CF.won_states(rule.opening, rule.opening_rr)) + len(CF.paid_states())
        problems += bad[:5]
    # planted: the n-2 simplification (a paid account at the after figure), and a wrong after figure
    orig = RN.paid_node
    try:
        RN.paid_node = lambda w_after, mt: __import__("propedge.campaign.risk_policy", fromlist=["Leaf"]).Leaf(
            "funded after", rule.after, w_after, max_trades=mt)
        planted_paid = bool(CF.decide_problems(_s4_policy((1000.0, rule.opening), w_table, after=rule.after,
                                                          paid=RN.PAID_TABLE), table, rule, w_table))
    finally:
        RN.paid_node = orig
    planted_after = bool(CF.decide_problems(_s4_policy((1000.0, rule.opening), w_table, after=2 * rule.after,
                                                       paid=RN.PAID_TABLE), table, rule, w_table))
    planted_open = bool(CF.decide_problems(_s4_policy((1000.0, rule.after), w_table, after=rule.after,
                                                      paid=RN.PAID_TABLE), table, rule, w_table))
    if not (planted_paid and planted_after and planted_open):
        problems.append(f"a planted policy was not found: paid {planted_paid}, after {planted_after}, "
                        f"opening {planted_open}")
    keys = CF.s4_design_keys(rule)
    if keys != {"S4": rule.opening, SP.FUNDED_AFTER_KEY: rule.after, SP.PAID_KEY: RN.PAID_TABLE}:
        problems.append(f"the design keys {keys}")
    # (3) one dollar figure for both and no paid read: master's job and records, byte for byte (Q-203c's pins)
    sp, rsp = RC.toy_space()
    b = RC.base()
    digests = {}
    for a3 in ("all", "one"):
        d0 = RC.toy_design(sp, A3=a3)
        d1 = dict(d0, **{SP.FUNDED_AFTER_KEY: float(d0["S4"])})
        kw = dict(base=b, side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
        j0, j1 = RN.design_job(d0, rsp, **kw), RN.design_job(d1, rsp, **kw)
        if j1.args["path"]["risk_policy"].as_dict() != j0.args["path"]["risk_policy"].as_dict() \
                or j1.provenance != j0.provenance or j1.route.design_id != j0.route.design_id:
            problems.append(f"A3 {a3}: one dollar figure, no paid read, is not master's job")
        run, _ = RC.unit(Q282.prep_of(j1))
        digests[a3] = Q203.records_digest(run)
        if digests[a3] != Q203.MASTER_DIGESTS[a3]:
            problems.append(f"A3 {a3}: the records digest {digests[a3]}, master's {Q203.MASTER_DIGESTS[a3]}")
    d_moved = dict(RC.toy_design(sp, A3="one"), **{SP.FUNDED_AFTER_KEY: rule.after})
    run_m, _ = RC.unit(Q282.prep_of(RN.design_job(d_moved, rsp, base=b, side_rules=RC.RW.SIDE_RULES,
                                                  source_params={"rl3": RC.RW.RL3_PARAMS})))
    planted_digest = Q203.records_digest(run_m) != Q203.MASTER_DIGESTS["one"]
    if not planted_digest:
        problems.append("a moved after figure left master's digest: the digest check has no teeth")
    refused_all = _refused_runner(lambda: RN.design_job(
        dict(RC.toy_design(sp, A3="all"), **{SP.FUNDED_AFTER_KEY: rule.after}), rsp, base=b,
        side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS}), "A3 'one'")
    refused_paid = _refused_runner(lambda: RN.design_job(
        dict(RC.toy_design(sp, A3="one"), **{SP.PAID_KEY: "after"}), rsp, base=b,
        side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS}), "a paid account reads")
    if not (refused_all and refused_paid):
        problems.append(f"not refused: A3 all with S4 by phase {refused_all}, an unknown paid read {refused_paid}")
    # (4) end to end on the toy: every funded trade's asked dollars and R, from the ledger's own decision stamps
    d_e2e = dict(RC.toy_design(sp, A3="one"), **{SP.PHASE_W_KEY: dict(w_table)}, **keys)
    j = RN.design_job(d_e2e, rsp, base=b, side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
    if not str(j.provenance.get("S4", "")).startswith("by phase (Q-297b item 3)"):
        problems.append("the job's provenance does not carry S4 by phase")
    run, _ = RC.unit(Q282.prep_of(j))
    start = SR.funded_start_balance(None)
    counts = {"opening": 0, "after": 0, "paid": 0, "paid_no_trade_asked": 0}
    e2e_bad = []
    for r in Q282.rows_of(run):
        if r["kind"] != "funded":
            continue
        ph = r.get("in_phase")
        if ph == "funded":
            opening = float(r["in_balance"]) == start
            want = (rule.opening, w_table["funded_open"]) if opening else (rule.after, w_table["funded_after"])
            counts["opening" if opening else "after"] += 1
        else:
            st = {k[3:]: v for k, v in r.items() if k.startswith("in_")}
            dec = table.decide(st)
            want = (float(dec.risk), w_table["funded_after"])
            counts["paid"] += 1
            counts["paid_no_trade_asked"] += int(dec.max_trades == 0)
        got = (float(r["policy_risk"]), float(r["policy_rr"]))
        if got != want:
            e2e_bad.append(f"lane {r['lane']} {ph} day {r['day']}: asked {got}, want {want}")
    problems += e2e_bad[:10]
    if not (counts["opening"] and counts["after"] and counts["paid"]):
        problems.append(f"the toy does not reach every funded phase: {counts}")
    if counts["paid_no_trade_asked"]:
        problems.append("a paid trade was booked where the table's leaf trades none")
    return {"ok": not problems, "problems": problems[:30], "rule": rule.__dict__, "states_checked": checked,
            "walk_states": len(states), "digests": digests, "planted": {"paid": planted_paid, "after": planted_after,
                                                                        "opening": planted_open,
                                                                        "digest": planted_digest},
            "e2e": counts}


def space() -> dict:
    """Item 5: every one of the 48 cells, on the toy's base design, is a job whose every searched key reached the job
    (S3, S2 and the per-phase w, S4 by phase, A14, A15 and A17), the designs' ids distinct; `table` the registered
    plan's; every other level refused by the space; and a design without the A15/A17 keys the held cells' job."""
    from extended import combined_space as CSP
    from extended import search_space as SS
    from extended import survey_parts as SP

    problems: list[str] = []
    rule = __import__("extended.combined_funded", fromlist=["s4_rule"]).s4_rule()
    arch = CSP.archetypes(rule)
    if arch["table"] != (1.5, 3.0, 1.0) or list(arch) != list(CSP.ARCHETYPE_ORDER):
        problems.append(f"the table archetype {arch['table']} is not the declared 1.5 / 3 / 1")
    sp, rsp = RC.toy_space()
    b = RC.base()
    base = RC.toy_design(sp, A3="one")
    cells = CSP.cells()
    ids, counts = set(), {"elected": 0, "a17": 0, "phases": 0}
    kw = dict(base=b, side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
    for c in cells:
        d = CSP.design_of(c, base, rule)
        ids.add(SS.design_id(d))
        j = RN.design_job(d, rsp, a3_cap_one=CSP.A3_CAP_ONE, **kw)   # Q-304 #7: the family's A3, as the engine's job
        proto = j.args["draws"]["protocol"]
        ev, op, af = arch[c.archetype]
        a15, a17 = CSP.SETTINGS[c.setting]
        want_pw = None if ev == op == af else (ev, op, af)
        got_pw = None if j.route.phase_w is None else (j.route.phase_w.evaluation, j.route.phase_w.funded_open,
                                                       j.route.phase_w.funded_after)
        pol = j.args["path"]["risk_policy"]
        bad = []
        if (proto.combine_risk, proto.funded_risk, proto.combine_rr) != (c.s3, rule.opening, ev):
            bad.append("S3/S4/S2")
        if got_pw != want_pw:
            bad.append(f"phase_w {got_pw}")
        if not pol.id.endswith(":s4"):
            bad.append("S4 by phase")
        if (j.args.get("dll_election") is not None) != (c.a14 == "elected"):
            bad.append("A14")
        if (j.args.get("state_sizing") is not None) != (a17 != "none") or \
                (a17 != "none" and a17 not in str(j.provenance.get("A17", ""))):
            bad.append("A17")
        if "routing_rule" in j.args["draws"] or "A15" in j.provenance and "wired" in str(j.provenance["A15"]):
            bad.append("A15 (longest_waiting adds no keyword)")
        if j.provenance.get("A3") != RN.A3_CAP_ONE_TEXT or proto.params.get("consistency_cap_exits") is not True \
                or any(lf.max_trades not in (0, 1) for lf, _ in SR._policy_leaves(pol)):   # 0: the paid table's no trade
            bad.append("A3 cap at one trade a session (Q-304 #7)")
        if bad:
            problems.append(f"{c.name}: {bad}")
        counts["elected"] += int(c.a14 == "elected")
        counts["a17"] += int(a17 != "none")
        counts["phases"] += int(want_pw is not None)
    if len(cells) != CSP.N_CELLS or CSP.N_CELLS != 48 or len(ids) != 48 or len(set(cells)) != 48:
        problems.append(f"cells {len(cells)}, distinct ids {len(ids)}")
    off = {"S3 900": CSP.Cell(900.0, "flat", "off", 1), "S2 wide": CSP.Cell(1000.0, "wide", "off", 1),
           "A14 none (the code's name, not the draft's)": CSP.Cell(1000.0, "flat", "none", 1),
           "setting 3": CSP.Cell(1000.0, "flat", "off", 3), "setting True": CSP.Cell(1000.0, "flat", "off", True)}
    refused = {}
    for k, c in off.items():
        try:
            CSP.check_cell(c)
            refused[k] = False
        except CSP.SpaceRefused:
            refused[k] = True
    try:
        CSP.design_of(cells[0], dict(base, **{SP.STATE_KEY: "floor"}), rule)
        refused["a base carrying A17 floor"] = False
    except CSP.SpaceRefused:
        refused["a base carrying A17 floor"] = True
    # Q-304 #7, the A3 check's control: a per-phase cell's job without the family's cap_one is refused, never run at
    # the protocol's slots
    c_pw = next(c for c in cells if len(set(arch[c.archetype])) > 1)
    refused["A3 cap at the protocol's slots on a per-phase cell"] = _refused_runner(
        lambda: RN.design_job(CSP.design_of(c_pw, base, rule), rsp, **kw), "a per-phase w needs A3 'one'")
    problems += [f"not refused: {k}" for k, v in refused.items() if not v]
    # the channel's control: A17 on the design reaches the job; without the key the held cells' job, unchanged
    j0 = RN.design_job(base, rsp, **kw)
    j_held = RN.design_job(dict(base, **{SP.ROUTING_KEY: None, SP.STATE_KEY: None}), rsp, **kw)
    if j_held.args["path"]["risk_policy"].as_dict() != j0.args["path"]["risk_policy"].as_dict() \
            or j_held.provenance != j0.provenance or "state_sizing" in j0.args:
        problems.append("a design without A15/A17 keys is not the held cells' job")
    # the mutant: the runner's channel reading another key (A17 dropped on the way to the job) -- caught per cell
    c2 = next(c for c in cells if CSP.SETTINGS[c.setting][1] != "none")
    d2 = CSP.design_of(c2, base, rule)
    orig = SP.STATE_KEY
    try:
        SP.STATE_KEY = "A17_dropped"
        killed = RN.design_job(d2, rsp, a3_cap_one=CSP.A3_CAP_ONE, **kw).args.get("state_sizing") is None
    finally:
        SP.STATE_KEY = orig
    refused["mutant: the A17 channel dropped (killed)"] = killed
    if not killed:
        problems.append("the dropped-channel mutant was not caught")
    j_rr = RN.design_job(dict(base, **{SP.ROUTING_KEY: "round_robin"}), rsp, **kw)
    if j_rr.args["draws"].get("routing_rule") is None:
        problems.append("A15 on the design did not reach the job (the channel's control)")
    return {"ok": not problems, "problems": problems[:20], "cells": len(cells), "ids": len(ids), "counts": counts,
            "refused": refused}


def _refused_runner(fn, text: str) -> bool:
    try:
        fn()
    except RN.RunnerRefused as e:
        return text in str(e)
    return False


def beside() -> dict:
    """Item 4 (m-6): the election's beside readings on elected toy runs, against q282's independent room oracle (its
    limit days and day-binding trades); no day-bound fill failure under A3 `one` (the note's claim); no reactivation
    with A12 zero; a planted stamp flip moves the share and a dropped stamp is refused."""
    import copy

    from extended import combined_reading as CR

    sp, rsp = RC.toy_space()
    b = RC.base()
    problems: list[str] = []
    out_all = {}
    for label, kw in (("one", dict(phase_w=PHASES, A3="one")), ("all", dict(A3="all"))):
        prep = Q282.prepared(sp, rsp, b, dll=DE.ELECTED, **kw)
        run, _ = RC.unit(prep)
        dll = float(prep.args["dll_election"].dll)
        got = CR.election_beside(run, dll)
        _, _, n = Q282.room_oracle(Q282.rows_of(run), dll)
        if (got["limit_days"], got["day_room_barrier_trades"]) != (n["limit_days"], n["day_binds"]):
            problems.append(f"A3 {label}: beside {got['limit_days']}/{got['day_room_barrier_trades']}, the oracle "
                            f"{n['limit_days']}/{n['day_binds']}")
        problems += [f"A3 {label}: {x}" for x in CR.election_beside_problems(got, a12=0)]
        if label == "one" and got["day_bound_fill_failures"]:
            problems.append("a day-bound fill failure under A3 one")
        if not (got["limit_days"] and got["day_room_barrier_trades"]):
            problems.append(f"A3 {label}: the toy reaches no limit day: {got}")
        out_all[label] = {k: v for k, v in got.items() if k != "notes"}
        if label == "one":
            planted = copy.deepcopy(run)
            tr = next(r for p in planted.records.paths for r in (getattr(p, "trades", None) or []))
            tr["dll_day_binds"] = not tr["dll_day_binds"]
            flip = CR.election_beside(planted, dll)["day_room_barrier_trades"] != got["day_room_barrier_trades"]
            del tr["dll_day_binds"]
            try:
                CR.election_beside(planted, dll)
                dropped = False
            except CR.ReadingRefused:
                dropped = True
            if not (flip and dropped):
                problems.append(f"a planted stamp: flip found {flip}, a dropped stamp refused {dropped}")
    return {"ok": not problems, "problems": problems[:20], "readings": out_all}


def block() -> dict:
    """Item 10: the real path's block is 2020-01-02 to 2023-12-29 whole and nothing later, on a synthetic calendar
    from 2019-12-02 to 2024-03-29 (no bar read); every other block refused."""
    from datetime import timedelta

    from extended import combined_reading as CR

    problems: list[str] = []
    d0, dates = date(2019, 12, 2), []
    while d0 <= date(2024, 3, 29):
        if d0.weekday() < 5:
            dates.append(d0.isoformat())
        d0 += timedelta(days=1)
    starts = CR.real_starts(dates, 5, 0)
    first, last = starts[0], starts[-1]
    if first.date != "2020-01-02" or last.date > "2023-12-29" or any(s.date > "2023-12-29" for s in starts):
        problems.append(f"the starts run {first.date} to {last.date}")
    if not any("2022" <= s.date < "2024" for s in starts):
        problems.append("no start in 2022 or 2023: the block is cut short")
    if any(str(dates[s.index + s.horizon - 1]) > "2023-12-29" for s in starts):
        problems.append("a start's horizon reaches 2024")
    refused = {}
    for label, bl in (("a block ending 2024-01-02", (("2020-01-02", "2024-01-02"),)),
                      ("F-13's 2020-2021 restriction", (("2020-01-02", "2021-12-31"),)),
                      ("two blocks", (CR.REAL_BLOCK, ("2022-01-03", "2023-12-29"))),
                      ("the confirmation window", (("2020-01-02", "2026-07-17"),))):
        try:
            CR.check_real_block(bl)
            refused[label] = False
        except CR.ReadingRefused:
            refused[label] = True
    problems += [f"not refused: {k}" for k, v in refused.items() if not v]
    return {"ok": not problems, "problems": problems, "starts": len(starts), "first": first.date, "last": last.date,
            "refused": refused}


def probe() -> dict:
    """Item 17: the `rl3` probe's job differs from its finalist's in NY AM's component alone (its source, latency,
    entry and the source's rule and parameters), on a combined cell's job (the family's band rule); planted probes
    that also move London's S1, or S3, are found; the probe reads the finalist's re-read keys (F2: the deciding
    size's); a finalist whose NY AM is off or not `p14` is refused."""
    from extended import combined_probe as CP
    from extended import combined_space as CSP
    from extended import search_space as SS

    problems: list[str] = []
    sp, rsp = RC.toy_space()
    b = RC.base()
    base = RC.RW.with_slot(sp, RC.toy_design(sp, A3="one"), CP.NY_AM, T1="p14", T4=5, T5="market")
    kw = dict(base=b, side_rules=RC.RW.SIDE_RULES, source_params={"rl3": RC.RW.RL3_PARAMS})
    cell = CSP.Cell(1500.0, "table", "elected", 2)
    fin = CSP.design_of(cell, base)
    kw["a3_cap_one"] = CSP.A3_CAP_ONE                     # Q-304 #7: the family's A3, as the engine's job passes it
    jf = RN.design_job(fin, rsp, band=CSP.BAND, **kw)
    jp = RN.design_job(CP.rl3_probe(fin), rsp, band=CSP.BAND, **kw)
    diff = CP.job_diff(jf, jp)
    problems += CP.diff_problems(diff)
    nyam = next(sl for sl in jp.route.slots if sl.name == CP.NY_AM)
    if (nyam.source, nyam.latency, nyam.entry) != ("rl3", None, SS.TICKET) or dict(nyam.params) != \
            dict(RC.RW.RL3_PARAMS):
        problems.append(f"the probe's NY AM component {nyam}")
    planted = {}
    for label, extra in (("London's S1 moved", {SS.slot_dim("london.0", "S1"): 0.3}), ("S3 moved", {"S3": 2000.0})):
        jx = RN.design_job({**CP.rl3_probe(fin), **extra}, rsp, band=CSP.BAND, **kw)
        planted[label] = bool(CP.diff_problems(CP.job_diff(jf, jx)))
    planted["no change"] = bool(CP.diff_problems(CP.job_diff(jf, jf)))
    problems += [f"a planted probe not found: {k}" for k, v in planted.items() if not v]
    keys = {"reread": CP.reading_keys(), "f2": CP.reading_keys(f2=True)}
    if keys["reread"] != (tuple(range(16, 80)), 5) or keys["f2"] != (tuple(range(0, 16)), 5):
        problems.append(f"the probe's keys {keys}")
    refused = {}
    for label, d in (("NY AM off", {**fin, SS.slot_dim(CP.NY_AM, "on"): SS.OFF}),
                     ("NY AM rl3 already", CP.rl3_probe(fin))):
        try:
            CP.rl3_probe(d)
            refused[label] = False
        except CP.ProbeRefused:
            refused[label] = True
    problems += [f"not refused: {k}" for k, v in refused.items() if not v]
    return {"ok": not problems, "problems": problems[:20], "diff": diff, "planted": planted, "refused": refused}


def screen() -> dict:
    """Item 2: on the toy's per-phase table (the route's own build), the screen's keys are each phase's read at its
    own w, the largest taken; the evaluation phase's keys equal the one-w table's at the evaluation's w (the same
    rows, `flat` and the kind at aux['rr']), row for row the same offers."""
    import q203c_child as Q203
    from extended import survey_screen as SCR

    problems: list[str] = []
    sp, rsp = RC.toy_space()
    b = RC.base()
    per = Q203.phase_prep(sp, rsp, b)
    one = RC.prepared(sp, rsp, b, A3="one")
    years = ("2020", "2021", "2022", "2023")
    band = (0.0, 1e9)
    by = SCR.phase_table_keys(per.table, years=years, band=band)
    keys = SCR.route_table_keys(per.table, years=years, band=band)
    k1 = SCR.route_table_keys(one.table, years=years, band=band)
    if not per.table.trades["date"].equals(one.table.trades["date"]):
        problems.append("the per-phase and one-w tables are not the same offers")
    if by["evaluation"] != k1:
        problems.append(f"the evaluation phase {by['evaluation']} is not the one-w table's {k1}")
    for k in ("unresolved_share", "pair_share"):
        if keys[k] != max(v[k] for v in by.values()):
            problems.append(f"{k} is not the largest over the phases")
    return {"ok": not problems, "problems": problems, "rows": int(len(per.table.trades)),
            "phases_differ": len({v["unresolved_share"] for v in by.values()}) > 1}


def bandsize() -> dict:
    """Q-299 fix round 1 (Q-298's checkpoint review): a stop between the one band's cost floor and H4's gate band's
    narrow edge, sized by the registered sizing (the vendored `size_trade`: whole micros rounded down, the cap) --
    on the evaluation at S3 = $1,000 under the Combine row's micro cap, the trade at the asked risk (`asked`); at the
    funded opening (S4 = $2,000, `tests/test_combined_build.py`'s `S4_OPEN`) under the funded row's cap, the cap binds
    (`micro_cap`); both within the gate's whole-contract intention. The caps the file's rows (a synthetic check of the
    classing, not the engine's per-phase caps)."""
    from propedge.campaign.sizing import size_trade

    from extended import combined_reading as CR
    from extended import lever_space as LS
    from extended import survey_reading as RD

    problems: list[str] = []
    rows = LS.stop_band_rows()["rows"]
    one, h4 = LS.one_band(), LS.stop_band()
    s = (one["lo_ticks"] + h4["lo_ticks"]) // 2
    rpc = s * rows["combine"]["tick_value"]

    def row(t):
        return {"contracts": t.contracts, "intended_risk": t.intended_risk,
                "intended_capped_risk": t.intended_capped_risk, "risk_per_contract": t.risk_per_contract,
                "realised_risk": t.realised_risk}

    ev = size_trade(1000.0, rpc, rows["combine"]["cap_micros"])
    fo = size_trade(2000.0, rpc, rows["funded_below_2000"]["cap_micros"])
    if not one["lo_ticks"] <= s < h4["lo_ticks"]:
        problems.append(f"the stop {s} is not between the cost floor and the old edge")
    if ev.contracts != math.floor(1000.0 / rpc) or ev.at_cap or not 0 < ev.realised_risk <= 1000.0:
        problems.append(f"the evaluation's trade: {ev}")
    if CR.risk_shares([row(ev)])["share_asked"] != 1.0:
        problems.append(f"the evaluation's trade is not at the asked risk: {CR.risk_shares([row(ev)])}")
    if not fo.at_cap or fo.contracts != rows["funded_below_2000"]["cap_micros"] or fo.realised_risk >= 2000.0:
        problems.append(f"the funded opening's trade: {fo}")
    if CR.risk_shares([row(fo)])["share_micro_cap"] != 1.0:
        problems.append(f"the funded opening's trade is not classed micro_cap: {CR.risk_shares([row(fo)])}")
    if RD.realised_counts([row(ev), row(fo)], intention="whole") != (2, 2):
        problems.append("the two trades are not within the gate's whole-contract intention")
    return {"ok": not problems, "problems": problems, "stop_ticks": s, "contracts": [ev.contracts, fo.contracts]}


COMMANDS = {"bandsize": bandsize, "lanes": lanes, "broadcast": broadcast, "ids": ids, "s4": s4, "space": space, "beside": beside, "block": block, "probe": probe, "screen": screen}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in COMMANDS:
        print(json.dumps({"ok": False, "error": f"usage: combined_child.py {'|'.join(COMMANDS)}"}))
        return 2
    out = COMMANDS[argv[1]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

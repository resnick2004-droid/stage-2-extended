"""Wave 3.4: the plateau check (`extended/plateau.py`), on planted plateaus and spikes, with and without seed noise.

What is asserted:
- **the comparison is with a re-read of the finalist on fresh declared seeds** (the red team's B-2): its size and power
  on noisy surfaces, against the declared targets below, over declared replications;
- a planted plateau is accepted and a planted spike refused, with the reason; the side rule (`worse` against
  `two_sided`), the margin and the share read a slope as declared;
- **every active lever is stepped** (a rule leaving one out is refused), dependent levers are repaired, too few
  neighbours in all or for one lever refuses, a neighbour outside the bounds is skipped and one the space refuses is a
  refused, reported cell; **a lever whose every step is refused or whose every neighbour is inert is unsteppable for
  the candidate**, recorded beside and asking no reads, and a candidate left with no steppable lever is refused as
  unreadable (E-325 (3); the survey's own space in `tests/test_plateau_classes.py`);
- every neighbour is a `plateau:<finalist>` cell carrying the rule's sha256; **a second check of one finalist is
  refused**, under any rule (m-2);
- the finalist must be a counted survey or round cell on the declared protocol; neighbours and the re-read are read
  on the re-read protocol, whose seeds must be fresh; a held-out finalist or reading, a prediction, an uncounted
  finalist and a finalist on another protocol are all refused;
- a categorical's cells and a drawn box work, and the box is reproducible from its seed;
- the exact law at few re-read seeds and many neighbours (rm3-b: n = 3 and 5, k = 30) against a seeded simulation.
**Mutations**: the tolerance test always true, the side ignored, the echo check removed, `<=` made `<`, inactive
levers stepped, the old lever counting (E-325 (3)).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_toys as TY  # noqa: E402

from extended import plateau as PL  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import surrogate as SG  # noqa: E402

CENTRE = {"x1": 0.5, "x2": 0.5, "x3": 0.5, "n": 4, "c": "b"}
CORNER = {"x1": 0.0, "x2": 0.0, "x3": 0.0, "n": 1, "c": "a"}
STEPS = {"x1": 0.05, "x2": 0.05, "x3": 0.05, "n": 1, "c": PL.CELLS}
LSEED, SURVEY_SEED = 9, 4747
SD = 0.2                                              # per-seed noise of the planted checks


def rule(**kw):
    base = dict(steps=STEPS, radius=1, tolerance_se=PL.critical_value(0.05, 10, len(TY.REREAD_SEEDS)), margin=0.0,
                side="worse",
                min_share=1.0, min_neighbours=4, min_per_lever=1)
    base.update(kw)
    return PL.PlateauRule(**base)


def plateau_fn(d):
    """Flat (zero) within 0.2 of the centre on every real lever and n within 1; a bowl outside; the cell ignored."""
    dist = max(abs(d["x1"] - 0.5), abs(d["x2"] - 0.5), abs(d["x3"] - 0.5), abs(d["n"] - 4) / 5.0)
    return 0.0 if dist <= 0.2 else (dist - 0.2) * 5.0


def spike_fn(d):
    """One everywhere but at the centre itself, minus one."""
    return -1.0 if SS.design_id(d) == SS.design_id(CENTRE) else 1.0


def slope_fn(d):
    return 10.0 * d["x1"]


def counted(design, space=None, role="survey", protocol=TY.PROTOCOL, reread_seeds=TY.REREAD_SEEDS):
    """A ledger holding `design` as a counted cell of `role` (the test's own survey of one, which declares the
    protocol and the re-read seeds)."""
    led = SS.CellLedger()
    pen = led.begin("survey", SURVEY_SEED, **TY.sv(protocol, reread_seeds))
    if role != "survey":
        pen.close()
        pen = led.begin(role, SURVEY_SEED)
    pen.record(space or TY.toy_space(), design, refusal=None)              # the test is this role's drawer
    pen.close()
    return led


def run(fn, design=CENTRE, r=None, evaluate=None, sd=SD, space=None, **kw):
    space = space or TY.toy_space()
    led = counted(design, space)
    ev = evaluate or TY.evaluator(fn, sd)
    f = TY.evaluator(fn, sd)(design, protocol=TY.PROTOCOL)
    v = PL.check(f, space, r or rule(), ev, ledger=led, ledger_seed=LSEED,
                 **kw)
    return v, led


# ------------------------------------------------------------------------------------------------ size and power


#: the declared targets of the size-and-power test (the red team's setup, the lead's ruling): written before the run,
#: never tuned after it. The selection readings have sd 0.3 (16 seeds, per-seed sd 1.2); the finalist is the best of 64
#: on an exactly flat surface; the spike is 0.6 deep at the finalist; the re-read uses 64 fresh seeds; ten neighbours.
SIZE, POWER, REPS = 0.05, 0.90, 200
SEL_SEEDS = tuple(range(301, 317))
POWER_REREAD = tuple(range(401, 465))
PER_SEED_SD, SPIKE = 1.2, 0.6
POWER_SEED = 8128


def _fast(fn):
    """The runner of the size test: per-seed noise drawn once per (design, seed set)."""
    def evaluate(design, *, protocol):
        h = int(SS.design_id(design), 16) % (2 ** 63)
        e = np.random.default_rng([h, len(protocol.seeds), protocol.seeds[0]]).standard_normal(len(protocol.seeds))
        ps = fn(design) + PER_SEED_SD * e
        return TY.reading(design, float(np.mean(ps)), protocol=protocol, per_seed=list(ps),
                          se=float(np.std(ps, ddof=1) / np.sqrt(len(ps))))
    return evaluate


def size_and_power():
    sel = TY.PROTOCOL.with_seeds(SEL_SEEDS)
    r = rule(tolerance_se=PL.critical_value(SIZE, 10, len(POWER_REREAD)))
    flat_ok = spike_refused = 0
    for s in np.random.SeedSequence(POWER_SEED).generate_state(REPS):
        led = SS.CellLedger()
        ds = SS.Sampler(TY.toy_space(), seed=int(s), method="sobol").survey(64, ledger=led,
                                                                            **TY.sv(sel, POWER_REREAD))
        rs = [_fast(lambda d: 0.0)(d, protocol=sel) for d in ds]
        fin = min(rs, key=lambda x: x.value)
        spike_id = fin.id

        def spiky(d, spike_id=spike_id):
            return -SPIKE if SS.design_id(d) == spike_id else 0.0

        led2 = SS.CellLedger()
        SS.Sampler(TY.toy_space(), seed=int(s), method="sobol").survey(64, ledger=led2,
                                                                       **TY.sv(sel, POWER_REREAD))
        flat = PL.check(fin, TY.toy_space(), r, _fast(lambda d: 0.0), ledger=led,
                        ledger_seed=LSEED)
        fin_s = _fast(spiky)(fin.design, protocol=sel)
        spike = PL.check(fin_s, TY.toy_space(), r, _fast(spiky), ledger=led2,
                         ledger_seed=LSEED)
        flat_ok += flat.accepted
        spike_refused += not spike.accepted
    return flat_ok / REPS, spike_refused / REPS


def test_size_and_power_on_noisy_surfaces():
    """The red team's B-2 probe, rerun under the re-read: a true plateau is accepted at about 1 - SIZE and a spike
    0.6 deep (twice the selection readings' sd) refused at least at POWER (the module docstring's arithmetic: the
    re-read's 64 seeds give about 0.96 against this spike). The band on the size here is three binomial standard
    errors at REPS; the tight size test is `test_size_at_the_smallest_reread_count`."""
    accept, power = size_and_power()
    se = (SIZE * (1 - SIZE) / REPS) ** 0.5
    assert abs(accept - (1 - SIZE)) <= 3 * se, accept
    assert power >= POWER, power


#: the tight size test's declared setup (rm-3, the lead's ruling): the smallest re-read seed count a declaration may
#: take here, 16; the band (three binomial standard errors at SIZE_REPS) must exclude 0.93 against 0.95
SIZE_N, SIZE_REPS, SIZE_SEED = 16, 3000, 6174


def _salted(salt: int):
    """A flat surface's runner whose seed noise is keyed by (design, replication, seed set): replications
    independent."""
    def evaluate(design, *, protocol):
        h = int(SS.design_id(design), 16) % (2 ** 63)
        e = np.random.default_rng([h, salt, protocol.seeds[0]]).standard_normal(len(protocol.seeds))
        return TY.reading(design, float(np.mean(e)), protocol=protocol, per_seed=list(e))
    return evaluate


def test_size_at_the_smallest_reread_count():
    """A true plateau, read through `plateau.check` itself, at 16 re-read seeds: accepted at 1 - 0.05 within three
    binomial standard errors at 3000 replications (about +-0.012, so a 0.93 would fail). The normal value would
    accept about 0.91 here (`test_the_exact_law_matches_the_statistic`)."""
    assert 3 * (0.05 * 0.95 / SIZE_REPS) ** 0.5 < 0.02
    reread = tuple(range(501, 501 + SIZE_N))
    r = rule(tolerance_se=PL.critical_value(0.05, 10, SIZE_N))
    ok = 0
    for salt in np.random.SeedSequence(SIZE_SEED).generate_state(SIZE_REPS):
        led = counted(CENTRE, reread_seeds=reread)
        ev = _salted(int(salt))
        ok += PL.check(ev(CENTRE, protocol=TY.PROTOCOL), TY.toy_space(), r, ev, ledger=led,
                       ledger_seed=LSEED).accepted
    rate = ok / SIZE_REPS
    assert abs(rate - 0.95) <= 3 * (0.05 * 0.95 / SIZE_REPS) ** 0.5, rate


def test_the_exact_law_matches_the_statistic():
    """rm-3: the critical value is the exact law of the paired t-statistics as computed (k = 10, each on its own se,
    sharing one re-read): a vectorised simulation of that statistic accepts at 0.95 within 0.002 at 8, 16, 32 and 64
    re-read seeds, where the normal value accepts visibly less."""
    rng = np.random.default_rng(7)
    for n in (8, 16, 32, 64):
        c = PL.critical_value(0.05, 10, n)
        assert PL.p_all_hold(c, 10, n) == pytest.approx(0.95, abs=1e-6)
        f = rng.standard_normal((60000, n))
        diff = rng.standard_normal((60000, 10, n)) - f[:, None, :]
        z = (diff.mean(2) / (diff.std(2, ddof=1) / np.sqrt(n))).max(1)
        assert abs(float(np.mean(z <= c)) - 0.95) < 0.004, n
        if n <= 32:
            assert float(np.mean(z <= PL.critical_z(0.05, 10))) < 0.94, n
    assert PL.critical_value(0.05, 10, 8) > PL.critical_value(0.05, 10, 64) > PL.critical_z(0.05, 10)


#: rm3-b's law test (the lead's ruling): k = 30 at n = 3 and n = 5, a seeded simulation of the statistic, seeds fixed
#: here before the run. The band, 0.002, is more than five binomial standard errors at LAW_REPS; the read's
#: 128-midpoint law under-accepted here by 0.004 to 0.007 (the read's table, rm3-b), outside it
LAW_K, LAW_REPS, LAW_BAND = 30, 400_000, 0.002
LAW_SEEDS = {3: 3030, 5: 5050}


def _simulated_acceptance(c: float, k: int, n: int, reps: int, seed: int, chunk: int = 20_000) -> float:
    """P(max of k paired t-statistics <= c), simulated as computed (each on its own se, all sharing one re-read)."""
    rng = np.random.default_rng(seed)
    ok = 0
    for i in range(0, reps, chunk):
        m = min(chunk, reps - i)
        f = rng.standard_normal((m, n))
        diff = rng.standard_normal((m, k, n)) - f[:, None, :]
        z = (diff.mean(2) / (diff.std(2, ddof=1) / np.sqrt(n))).max(1)
        ok += int(np.sum(z <= c))
    return ok / reps


def test_rm3b_the_exact_law_at_few_seeds_and_many_neighbours():
    """rm3-b: at n = 3 (below the ledger's floor of five: the law itself, not a declarable rule) and n = 5 with k = 30,
    the tolerance's acceptance in a seeded simulation of the statistic is 0.95 within LAW_BAND."""
    assert 5 * (0.05 * 0.95 / LAW_REPS) ** 0.5 < LAW_BAND
    for n, seed in LAW_SEEDS.items():
        c = PL.critical_value(0.05, LAW_K, n)
        assert PL.p_all_hold(c, LAW_K, n) == pytest.approx(0.95, abs=1e-6)
        got = _simulated_acceptance(c, LAW_K, n, LAW_REPS, seed)
        assert abs(got - 0.95) <= LAW_BAND, (n, c, got)


def test_critical_z_is_the_normal_limit():
    for k in (1, 4, 10):
        c = PL.critical_z(0.05, k)
        assert PL.p_all_hold(c, k) == pytest.approx(0.95, abs=1e-6)
    assert PL.critical_z(0.05, 10) < 2.5679                              # below Sidak's, the shared re-read
    assert PL.critical_value(0.05, 10, 4000) == pytest.approx(PL.critical_z(0.05, 10), abs=0.01)


# ------------------------------------------------------------------------------------------------ the verdicts


def test_a_planted_plateau_is_accepted():
    v, led = run(plateau_fn)
    assert v.accepted and v.reason.startswith("accepted") and v.evaluated == 10 and v.held == 10
    role = f"plateau:{SS.design_id(CENTRE)}"
    assert led.counts()["by_role"] == {"survey": 1, role: 10}
    assert {r["seed"] for r in led.rows if r["role"] == role} == {LSEED}
    assert {r["rule"] for r in led.rows if r["role"] == role} == {rule().sha256()}
    assert v.form == PL.FORM and v.reread_seeds == TY.REREAD_SEEDS and v.rule == rule().sha256()
    assert v.size_at == pytest.approx(0.05, abs=1e-6)                   # ten neighbours read at the declared count
    assert v.per_lever == {"x1": 2, "x2": 2, "x3": 2, "n": 2, "c": 2} and v.libs == SS.LIBS


def test_a_planted_spike_is_refused_with_its_reason():
    v, _ = run(spike_fn)
    assert not v.accepted
    assert v.reason.startswith("refused: a spike") and "0 of 10" in v.reason
    assert v.share == 0.0 and all(not n["holds"] for n in v.neighbours)
    assert v.selection_value < 0 and v.reread_value < 0


def test_the_side_rule_the_margin_and_the_share_read_a_slope_as_declared():
    worse, _ = run(slope_fn)                       # x1 - 1 step is better by 0.5: it holds under 'worse'
    assert not worse.accepted and worse.held == 9
    both, _ = run(slope_fn, r=rule(side="two_sided"))
    assert not both.accepted and both.held == 8
    loose, _ = run(slope_fn, r=rule(margin=0.6, side="two_sided"))
    assert loose.accepted
    share, _ = run(slope_fn, r=rule(min_share=0.85))
    assert share.accepted and share.share == pytest.approx(9 / 10)


def test_holds_is_inclusive_at_the_tolerance():
    """The red team's m-7, survivor 5: a neighbour exactly at the tolerance holds."""
    r = rule(tolerance_se=2.0)
    assert PL.holds(2.0, r) and not PL.holds(2.0 + 1e-12, r)
    assert PL.zscore(0.5, 0.25, r) == pytest.approx(2.0) and PL.zscore(-0.5, 0.25, rule(side="two_sided")) == 2.0
    assert PL.zscore(0.3, 0.1, rule(margin=0.3)) == 0.0


def test_too_few_neighbours_in_all_or_for_one_lever_refuses():
    v, led = run(plateau_fn, design=CORNER, r=rule(min_neighbours=7))
    assert not v.accepted and "minimum 7" in v.reason
    assert len(v.outside) == 4 and v.evaluated == 6
    # a steppable lever with fewer live reads than the rule's minimum refuses: at the corner each real and integer
    # lever has one step inside the range, read and live, against a minimum of two
    thin, _ = run(plateau_fn, design=CORNER, r=rule(min_per_lever=2))
    assert not thin.accepted and "levers with fewer than 2 read" in thin.reason
    assert {k: thin.per_lever[k] for k in ("x1", "x2", "x3", "n")} == {"x1": 1, "x2": 1, "x3": 1, "n": 1}
    assert "x1" in thin.reason and not thin.unsteppable


def test_a_lever_whose_every_step_is_refused_is_unsteppable_for_the_candidate():
    """E-325 (3), remedy (a): a lever whose steps are all outside the range or refused by the space is unsteppable
    for this candidate -- recorded beside the verdict with its reason, asking no reads -- and the candidate is read on
    its other levers (before E-325 this read zero and refused the candidate)."""
    sp = TY.slot_space(routing=("longest_wait", "fewest_trades"))
    d = slot_design(sp, s1_0=(0, 0))                     # a one-mark window at its session's start
    v2, _ = run(lambda x: 0.0, design=d, r=slot_rule(sp), space=sp)
    assert any(x["levers"] == ["s1.0.first"] and x["class"] == "invalid" for x in v2.refused)
    assert "s1.0.first" not in v2.per_lever and "s1.0.first" in v2.unsteppable
    assert v2.unsteppable_why == {"s1.1.T4": PL.NO_STEP, "s1.0.first": PL.ALL_REFUSED}
    assert v2.accepted and all(n >= 1 for n in v2.per_lever.values())


def test_a_candidate_with_no_steppable_lever_is_refused_as_unreadable():
    """E-325 (3): every lever inert (or refused) leaves no steppable lever holding `min_per_lever` reads: the
    candidate is refused as unreadable, never carried."""
    v, _ = run(plateau_fn, sd=0.0, inert=lambda nb, centre: True)
    assert not v.accepted and v.reason.startswith(f"refused: {PL.UNREADABLE}")
    assert v.per_lever == {} and v.evaluated == 0 and len(v.inert) == 10
    assert v.unsteppable_why == {k: PL.ALL_INERT for k in ("x1", "x2", "x3", "n", "c")}


def slot_design(sp, s1_0=(10, 40)):
    d = {k: None for k in sp.names()}
    d.update({"routing": "longest_wait", "risk": 500.0, "s1.0.on": "on", "s1.0.T1": "a", "s1.0.T4": 5,
              "s1.0.first": s1_0[0], "s1.0.last": s1_0[1], "s1.1.on": "on", "s1.1.T1": "b", "s1.1.T4": None,
              "s1.1.first": 45, "s1.1.last": 60, "s2.0.on": "off"})
    assert sp.check(d) is None
    return d


def slot_rule(sp, **kw):
    steps = {}
    for dim in sp.dims:
        steps[dim.name] = PL.CELLS if dim.kind == SS.CAT else (50.0 if dim.name == "risk" else 5)
    base = dict(steps=steps, radius=1, tolerance_se=3.0, margin=0.0, side="worse", min_share=1.0, min_neighbours=3,
                min_per_lever=1)
    base.update(kw)
    return PL.PlateauRule(**base)


def test_every_active_lever_is_stepped_and_dependents_are_repaired():
    sp = TY.slot_space(routing=("longest_wait", "fewest_trades"))
    d = slot_design(sp)
    with pytest.raises(PL.PlateauRefused, match="unstepped"):
        run(lambda x: 0.0, design=d, r=PL.PlateauRule(steps={"risk": 50.0}, radius=1, tolerance_se=3.0, margin=0.0,
                                                      side="worse", min_share=1.0, min_neighbours=1,
                                                      min_per_lever=1), space=sp)
    v, led = run(lambda x: 0.0, design=d, r=slot_rule(sp), space=sp)
    moved = {n["moved"]: n for n in v.neighbours}
    assert "s1.0.T1 -> 'b'" in moved and "s1.1.T1 -> 'a'" in moved and "s2.0.on -> 'on'" in moved
    assert v.unsteppable == ["s1.1.T4"]                    # a latency-free source's one cell
    nb = {r["id"]: r["design"] for r in led.rows}
    b = nb[moved["s1.0.T1 -> 'b'"]["id"]]
    assert b["s1.0.T4"] is None                            # the latency repaired to the new source's one cell
    on = nb[moved["s2.0.on -> 'on'"]["id"]]
    assert sp.check(on) is None and on["s2.0.first"] is not None
    assert sorted(x["moved"] for x in v.refused) == ["s1.0.last +1 step", "s1.1.first -1 step"]   # collisions
    assert led.counts()["by_class"] == {"collision": 2} and v.accepted


def test_inactive_levers_are_never_stepped():
    """The red team's m-7, survivor 2: an off slot's levers move only through its on/off lever."""
    sp = TY.slot_space(routing=("longest_wait", "fewest_trades"))
    v, _ = run(lambda x: 0.0, design=slot_design(sp), r=slot_rule(sp), space=sp)
    for n in v.neighbours + v.refused:
        assert not any(lv.startswith("s2.0.") and lv != "s2.0.on" for lv in n["levers"]), n


def test_categorical_cells_and_a_drawn_box():
    v, _ = run(plateau_fn)
    assert {n["moved"] for n in v.neighbours if n["levers"] == ["c"]} == {"c -> 'a'", "c -> 'c'"}
    box = rule(neighbourhood="box", draws=12, radius=2)
    a, _ = run(plateau_fn, r=box, seed=5)
    b, _ = run(plateau_fn, r=box, seed=5)
    c, _ = run(plateau_fn, r=box, seed=6)
    assert [n["id"] for n in a.neighbours] == [n["id"] for n in b.neighbours] != [n["id"] for n in c.neighbours]
    assert a.evaluated + len(a.outside) + len(a.refused) == 12
    with pytest.raises(PL.PlateauRefused):
        run(plateau_fn, r=box)                            # a drawn box needs its seed


def test_the_rule_is_validated():
    for bad in (dict(side="either"), dict(radius=0), dict(tolerance_se=-1.0), dict(margin=-0.1), dict(min_share=0.0),
                dict(min_neighbours=0), dict(min_per_lever=0), dict(neighbourhood="ball"),
                dict(neighbourhood="box", draws=0)):
        with pytest.raises(PlateauRefused):
            rule(**bad)
    for steps in (dict(STEPS, n=0.5), dict(STEPS, c=1), dict(STEPS, x1=0.0)):
        with pytest.raises(PlateauRefused):
            run(plateau_fn, r=rule(steps=steps))


PlateauRefused = PL.PlateauRefused


# ------------------------------------------------------------------------------------------------ the protocol


def test_the_re_read_and_the_neighbours_are_read_on_the_fresh_seeds():
    seen = []

    def evaluate(design, *, protocol):
        seen.append(protocol)
        return TY.evaluator(plateau_fn, SD)(design, protocol=protocol)

    run(plateau_fn, evaluate=evaluate)
    assert seen and set(seen) == {TY.REREAD}

    def other_blocks(design, *, protocol):
        return TY.reading(design, 0.0, protocol=protocol, blocks=TY.OTHER_BLOCKS, per_seed=[0.0] * 64)

    with pytest.raises(SS.OffProtocol):
        run(plateau_fn, evaluate=other_blocks)

    def other_design(design, *, protocol):
        return TY.evaluator(plateau_fn, SD)(CENTRE, protocol=protocol)

    with pytest.raises((PL.PlateauRefused, SS.Uncounted)):
        run(plateau_fn, design=dict(CENTRE, x1=0.55), evaluate=other_design)

    def no_per_seed(design, *, protocol):
        return TY.reading(design, 0.0, protocol=protocol)

    with pytest.raises(PL.PlateauRefused, match="per-seed"):
        run(plateau_fn, evaluate=no_per_seed)


def test_the_re_read_is_the_ledgers_declared_one():
    """RB-2: the re-read seeds are declared by the survey, fresh and at least two; the check takes them from the ledger
    and hands the runner that protocol; no caller passes a protocol or a re-read."""
    for rr in ((TY.SEEDS[0], 999), (5,), (5, 5), ()):
        with pytest.raises(SS.LedgerRefused):
            counted(CENTRE, reread_seeds=rr)
    led = counted(CENTRE)
    assert led.reread == TY.REREAD and led.protocol == TY.PROTOCOL
    f = TY.evaluator(plateau_fn, SD)(CENTRE, protocol=TY.PROTOCOL)
    for kw in (dict(protocol=TY.PROTOCOL), dict(reread=TY.REREAD)):
        with pytest.raises(TypeError):
            PL.check(f, TY.toy_space(), rule(), TY.evaluator(plateau_fn, SD), ledger=led, ledger_seed=LSEED, **kw)


def test_rb2_a_finalist_read_on_a_protocol_of_the_callers_choosing_is_refused():
    """The red team's failing input 2 (`probe_protocol.py`): a counted finalist read on one month and other seeds,
    handed to the plateau check -- refused, as is a re-read on other seeds."""
    led = counted(CENTRE)
    month = SS.Protocol("composite", (("2021-03-01", "2021-03-31"),), (7, 8, 9), 0)
    ev = TY.evaluator(plateau_fn, SD)
    with pytest.raises(SS.OffProtocol):
        PL.check(ev(CENTRE, protocol=month), TY.toy_space(), rule(), ev, ledger=led, ledger_seed=LSEED)

    def on_four_other_seeds(design, *, protocol):
        return ev(design, protocol=protocol.with_seeds((11, 12, 13, 14)))

    led2 = counted(CENTRE)
    with pytest.raises(SS.OffProtocol):
        PL.check(ev(CENTRE, protocol=TY.PROTOCOL), TY.toy_space(), rule(), on_four_other_seeds, ledger=led2,
                 ledger_seed=LSEED)


def test_a_second_check_of_one_finalist_is_refused_under_any_rule():
    led = counted(CENTRE)
    f = TY.evaluator(plateau_fn, SD)(CENTRE, protocol=TY.PROTOCOL)
    kw = dict(ledger=led, ledger_seed=LSEED)
    assert PL.check(f, TY.toy_space(), rule(), TY.evaluator(plateau_fn, SD), **kw).accepted
    for r in (rule(), rule(tolerance_se=9.0)):
        with pytest.raises(SS.LedgerRefused):
            PL.check(f, TY.toy_space(), r, TY.evaluator(plateau_fn, SD), **kw)


def test_finalists_held_out_uncounted_off_protocol_or_predictions_are_refused():
    ev = TY.evaluator(plateau_fn, SD)
    kw = dict(ledger_seed=LSEED)
    for tag in ("held_out", "judged"):
        with pytest.raises(SS.HeldOutInput):
            PL.check(TY.reading(CENTRE, 0.0, tag=tag), TY.toy_space(), rule(), ev, ledger=counted(CENTRE), **kw)
    with pytest.raises(SS.Uncounted):                                     # the red team's B-1 (1)
        PL.check(ev(TY.SMOOTH_ARGMIN, protocol=TY.PROTOCOL), TY.toy_space(), rule(), ev, ledger=counted(CENTRE),
                 **kw)
    with pytest.raises(SS.Uncounted):                                     # a plateau cell is never a finalist
        PL.check(ev(CENTRE, protocol=TY.PROTOCOL), TY.toy_space(), rule(), ev,
                 ledger=counted(CENTRE, role="plateau:x"), **kw)
    month = SS.Protocol("composite", (("2021-03-01", "2021-03-31"),), TY.SEEDS, 0)   # the red team's B-1 (2)
    with pytest.raises(SS.OffProtocol):
        PL.check(ev(CENTRE, protocol=month), TY.toy_space(), rule(), ev, ledger=counted(CENTRE), **kw)

    def held(design, *, protocol):
        return TY.reading(design, 0.0, protocol=protocol, tag="held_out", per_seed=[0.0] * len(protocol.seeds))

    with pytest.raises(SS.HeldOutInput):
        PL.check(ev(CENTRE, protocol=TY.PROTOCOL), TY.toy_space(), rule(), held, ledger=counted(CENTRE), **kw)
    with pytest.raises(SS.HeldOutInput):
        PL.check(SG.Surrogate(TY.toy_space(), seed=3, restarts=0), TY.toy_space(), rule(), ev,
                 ledger=counted(CENTRE), **kw)


# ------------------------------------------------------------------------------------------------ mutations


def test_mutation_tolerance_always_true_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "holds", lambda z, r: True)
    v, _ = run(spike_fn)
    assert v.accepted                                     # the spike test would fail


def test_mutation_side_ignored_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "zscore", lambda d, se, r: (abs(d) - r.margin) / se if se > 0 else 0.0)
    v, _ = run(slope_fn)
    assert v.held != 9                                    # the side test would fail


def test_mutation_echo_check_removed_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "echoes", lambda got, design, protocol: True)

    def other_design(design, *, protocol):
        return TY.evaluator(plateau_fn, SD)(CENTRE, protocol=protocol)

    led = counted(CENTRE)
    pen = led.begin("round-1", 1)
    pen.record(TY.toy_space(), dict(CENTRE, x1=0.55), refusal=None)
    pen.close()
    f = TY.evaluator(plateau_fn, SD)(dict(CENTRE, x1=0.55), protocol=TY.PROTOCOL)
    v = PL.check(f, TY.toy_space(), rule(), other_design, ledger=led,
                 ledger_seed=LSEED)                         # the re-read of another design passes: the test would fail
    assert v.reread_value == TY.evaluator(plateau_fn, SD)(CENTRE, protocol=TY.REREAD).value


def test_mutation_ledger_protocol_check_dropped_is_caught(monkeypatch):
    """RB-2's mutation: the door takes the protocol a reading claims instead of the ledger's -- the month passes."""
    month = SS.Protocol("composite", (("2021-03-01", "2021-03-31"),), (7, 8, 9), 0)
    real = SS.CellLedger.protocol_for
    monkeypatch.setattr(SS.CellLedger, "protocol_for",
                        lambda self, measure=None, *, reread=False, plateau=False:
                        real(self, measure, reread=reread, plateau=plateau) if reread or plateau
                        else month)                    # the selection protocol the caller's, the re-read declared
    ev = TY.evaluator(plateau_fn, SD)
    v = PL.check(ev(CENTRE, protocol=month), TY.toy_space(), rule(), ev, ledger=counted(CENTRE), ledger_seed=LSEED)
    assert v.evaluated > 0                                # admitted: the RB-2 test would fail


def test_mutation_inclusive_made_strict_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "holds", lambda z, r: z < r.tolerance_se)
    assert not PL.holds(2.0, rule(tolerance_se=2.0))


def test_mutation_inactive_levers_stepped_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "_stepped",
                        lambda space, rule, design: [d.name for d in space.dims if d.name in rule.steps])
    with pytest.raises((TypeError, AssertionError)):     # the named test fails: an inactive lever is stepped
        test_inactive_levers_are_never_stepped()


# ------------------------------------------------------------------------------------------------ E-323 m2-4


def _inert_c(nb, centre):
    """The toy's inert rule: a neighbour that moved only the categorical `c` (a lever the plateau surface ignores)."""
    return {k for k in nb if nb[k] != centre.get(k)} == {"c"}


def test_an_inert_neighbour_is_recorded_beside_and_never_counted(monkeypatch):
    """E-323 m2-4: a neighbour whose journey equals the finalist's is marked inert beside the verdict and never counts
    toward the minimum neighbours, a lever's minimum or the share; the mutant that counts it is killed."""
    import inspect
    import textwrap

    full, _ = run(plateau_fn, sd=0.0)
    n_all = full.evaluated
    r = rule(min_neighbours=n_all)
    v, _ = run(plateau_fn, sd=0.0, r=r, inert=_inert_c)
    assert v.inert and all(x["inert"] and x["levers"] == ["c"] for x in v.inert)
    assert v.evaluated == n_all - len(v.inert) and not v.accepted and "neighbour(s) read" in v.reason
    assert all(not x["inert"] for x in v.neighbours)
    assert v.per_lever.get("c", 0) == 0
    # E-325 (3): a lever whose every neighbour is inert is unsteppable for the candidate, recorded beside, asking no
    # reads: at the declared minimum of four the candidate is read on its other levers and accepted
    assert v.unsteppable_why == {"c": PL.ALL_INERT} and "c" not in v.per_lever
    ok, _ = run(plateau_fn, sd=0.0, inert=_inert_c)
    assert ok.accepted and ok.unsteppable == ["c"] and ok.evaluated == n_all - len(v.inert)
    src = textwrap.dedent(inspect.getsource(PL._check))
    old = '    rows = [r for r in rows if not r["inert"]]'
    assert src.count(old) == 1
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, "    pass"), PL.__file__, "exec"),
         PL.__dict__, ns)
    monkeypatch.setattr(PL, "_check", ns["_check"])
    m, _ = run(plateau_fn, sd=0.0, r=r, inert=_inert_c)
    assert m.accepted and m.evaluated == n_all                   # the mutant counts the inert neighbour: killed


def test_mutation_the_old_lever_counting_is_caught(monkeypatch):
    """E-325 (3): fb654d6's counting (a lever with any neighbour generated counts its live reads, so a wholly refused or
    wholly inert lever reads zero) rejects both toys the new rule accepts."""
    monkeypatch.setattr(PL, "lever_reads", lambda stepped, structural, generated, rows: (
        {n: sum(n in r["levers"] and not r["inert"] for r in rows) for n in stepped if n not in structural}, {}))
    v, _ = run(plateau_fn, sd=0.0, inert=_inert_c)
    assert not v.accepted and v.per_lever["c"] == 0                     # the inert test would fail
    sp = TY.slot_space(routing=("longest_wait", "fewest_trades"))
    v2, _ = run(lambda x: 0.0, design=slot_design(sp, s1_0=(0, 0)), r=slot_rule(sp), space=sp)
    assert not v2.accepted and v2.per_lever["s1.0.first"] == 0           # the refused-lever test would fail


def test_the_surveys_inert_check_reads_the_runs_journey():
    """E-323 m2-4 in the survey: `same_journey` compares the design arm's every key, start by seed, of two designs
    already read on the protocol; equal is inert, one cell different is not, a design not read refuses."""
    from types import SimpleNamespace

    from extended import survey as SV

    proto = TY.PROTOCOL
    a, b, c = dict(CENTRE), dict(CENTRE, c="a"), dict(CENTRE, x1=0.55)
    arm = {"net_month_12": np.arange(6.0).reshape(2, 3), "first_pass_days": np.array([[1.0, np.nan, 3.0]] * 2)}
    other = {**arm, "net_month_12": arm["net_month_12"] + np.eye(2, 3)}
    ctx = SimpleNamespace(E=SimpleNamespace(SS=SS), memo={})
    for d, arms in ((a, arm), (b, {k: v.copy() for k, v in arm.items()}), (c, other)):
        ctx.memo[SV.memo_key(ctx, d, proto)] = {"out": SimpleNamespace(arms={SV.DESIGN_ARM: arms})}
    assert SV.same_journey(ctx, b, a, proto) is True
    assert SV.same_journey(ctx, c, a, proto) is False
    with pytest.raises(SV.SurveyRefused):
        SV.same_journey(ctx, dict(CENTRE, x2=0.6), a, proto)


# ------------------------------------------------------------------------------------------------ Q-246: beside


def beside(**kw):
    return rule(categoricals=PL.BESIDE, **kw)


def cat_spike_fn(d):
    """Flat on every real and integer lever near the centre; the categorical's other cells far worse (another design,
    a toggle's real effect): a categorical drop."""
    return plateau_fn(d) + (0.0 if d["c"] == CENTRE["c"] else 1.0)


def n_drop_fn(d):
    """Flat everywhere but along the integer lever: one step of n either way is far worse (an integer drop)."""
    return plateau_fn(d) + (0.0 if d["n"] == CENTRE["n"] else 1.0)


#: the deciding fields of a verdict: everything but the beside report and the rule's mode
DECIDING = ("accepted", "reason", "selection_value", "reread_value", "neighbours", "outside", "refused", "inert",
            "evaluated", "held", "share", "per_lever", "unsteppable", "unsteppable_why", "size_at", "size_bound",
            "size_label", "reread_limits", "rule", "form", "reread_seeds")


def _deciding(v):
    return {k: getattr(v, k) for k in DECIDING if hasattr(v, k)}


def test_q246_a_categorical_drop_no_longer_refuses_and_is_reported_beside():
    tested, _ = run(cat_spike_fn, sd=0.0)
    assert not tested.accepted and tested.categoricals == PL.TESTED and tested.beside == []
    v, led = run(cat_spike_fn, sd=0.0, r=beside())
    assert v.accepted and v.categoricals == PL.BESIDE
    assert v.evaluated == 8 and set(v.per_lever) == {"x1", "x2", "x3", "n"}            # c is never counted
    assert all("c" not in n["levers"] for n in v.neighbours + v.refused + v.inert)
    assert sorted(b["moved"] for b in v.beside) == ["c -> 'a'", "c -> 'c'"]
    assert all(b["read"] and not b["holds_beside"] and b["delta"] == pytest.approx(1.0) for b in v.beside)
    # each beside neighbour is a cell of the plateau role, read on the re-read protocol
    role = f"plateau:{SS.design_id(CENTRE)}"
    assert led.counts()["by_role"][role] == 10
    assert {b["id"] for b in v.beside} <= {r["id"] for r in led.rows if r["role"] == role}


def test_q246_a_continuous_or_integer_drop_still_refuses():
    for fn in (spike_fn, n_drop_fn):
        v, _ = run(fn, sd=0.0, r=beside())
        assert not v.accepted and v.reason.startswith("refused"), fn.__name__
    v, _ = run(n_drop_fn, sd=0.0, r=beside())
    assert [n["levers"] for n in v.neighbours if not n["holds"]] == [["n"], ["n"]]


def test_q246_a_beside_reading_cannot_change_the_verdict():
    """The deciding fields are the same whatever the categorical's other cells read -- flat, a drop, a rise -- or
    whether they are refused or inert: the verdict is fixed before any beside neighbour is read."""
    base, _ = run(plateau_fn, sd=0.0, r=beside())
    for fn in (cat_spike_fn, lambda d: plateau_fn(d) - (0.0 if d["c"] == CENTRE["c"] else 1.0)):
        v, _ = run(fn, sd=0.0, r=beside())
        assert _deciding(v) == _deciding(base)
    inert, _ = run(cat_spike_fn, sd=0.0, r=beside(), inert=_inert_c)
    assert _deciding(inert) == _deciding(base) and all(b["inert"] for b in inert.beside)
    # and with a refusal of a beside design by the caller (its book or gate)
    class Booked(Exception):
        cls, reason = "book", "no account takes it"

    ev = TY.evaluator(plateau_fn, 0.0)

    def refusing(design, *, protocol):
        if design["c"] != CENTRE["c"]:
            raise Booked()
        return ev(design, protocol=protocol)

    r, _ = run(plateau_fn, sd=0.0, r=beside(), evaluate=refusing, beside_refused=(Booked,))
    assert _deciding(r) == _deciding(base)
    assert [b["refused"] for b in r.beside] == ["book: no account takes it"] * 2 and not any(b["read"] for b in r.beside)
    with pytest.raises(Booked):                          # undeclared, the caller's refusal propagates as before
        run(plateau_fn, sd=0.0, r=beside(), evaluate=refusing)
    with pytest.raises(PL.PlateauRefused, match="beside_refused"):
        run(plateau_fn, sd=0.0, r=beside(), beside_refused=Booked)


def test_q246_on_off_toggles_and_space_refusals_are_read_beside():
    """The slot toy: a slot's on/off, its source and the design-wide routing are categoricals -- read beside; a cell
    the space refuses (copying a trade across accounts) is recorded beside as refused, never read."""
    sp = TY.slot_space()
    d = slot_design(sp)
    v, led = run(lambda x: 0.0, design=d, r=slot_rule(sp, categoricals=PL.BESIDE), space=sp)
    cats = {x.name for x in sp.dims if x.kind == SS.CAT}
    assert v.accepted and not any(set(n["levers"]) & cats for n in v.neighbours + v.refused)
    moved = {b["moved"]: b for b in v.beside}
    assert "s2.0.on -> 'on'" in moved and moved["s2.0.on -> 'on'"]["read"]
    assert "s1.0.T1 -> 'b'" in moved
    bad = moved["routing -> 'copy_trade_across_accounts'"]
    assert not bad["read"] and bad["refused"].startswith("tier1: ")
    assert sp.dim("s1.0.on").kind == SS.CAT


def test_q246_the_rule_mode_is_validated_and_hashed():
    with pytest.raises(PlateauRefused, match="categoricals"):
        rule(categoricals="ignored")
    import hashlib
    import json
    from dataclasses import asdict

    r = rule()
    d = asdict(r)
    d.pop("categoricals")
    d["steps"] = sorted(r.steps.items())
    assert r.sha256() == hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    assert beside().sha256() != r.sha256()                 # a different rule, a different role sha


def test_mutation_beside_levers_still_tested_is_caught(monkeypatch):
    monkeypatch.setattr(PL, "_is_beside", lambda space, rule, name: False)
    v, _ = run(cat_spike_fn, sd=0.0, r=beside())
    assert not v.accepted                                  # the categorical drop refuses again: killed


def test_mutation_a_beside_reading_entering_the_verdict_is_caught(monkeypatch):
    real = PL._read_beside

    def leaky(*a, **kw):
        rows = real(*a, **kw)
        if any(r.get("read") and not r["holds_beside"] for r in rows):
            raise PL.PlateauRefused("refused: a categorical spike")
        return rows

    monkeypatch.setattr(PL, "_read_beside", leaky)
    with pytest.raises(PL.PlateauRefused):
        run(cat_spike_fn, sd=0.0, r=beside())               # the verdict test above would fail: killed

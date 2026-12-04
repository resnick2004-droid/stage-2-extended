"""E-325 (3), remedy (a) of the red team's B-1 on F-13's draft (`docs/reviews/F13_DRAFT_REDTEAM_2026-12-01.md`): the
plateau rule on the survey's own space, `survey_parts.make_space` at the draft's declared parameters (section 6's
survey-spec `parts.space.params`, S1 stood in by `tests/survey_route_world.py`'s synthetic ranges, no bars), with the
draft's declared plateau rule (section 7: the axes neighbourhood at radius one step -- one sixteenth of a real lever's
loaded range, one step of an integer lever, every other cell of a categorical -- side `worse`, min_share 1,
min_neighbours 4, min_per_lever 1, the tolerance `critical_value(0.05, K_MAX_DECLARED, 64)`).

A fake `evaluate` reads a **perfect plateau**: every design, the candidate and each neighbour, the same per-seed values.
What is asserted:
- **each of the six declared classes that always carries a lever with no admissible neighbour** -- an RL3 NY AM
  component; P-14 NY AM with `first` off 30; a single-component design; A12 above zero; A10 at `house_stop` or
  `house_zero`; A4 at `naf` -- and **a design with a wholly inert lever** is accepted, the named lever recorded as
  unsteppable for the candidate with its reason (`plateau.ALL_REFUSED` or `plateau.ALL_INERT`) and absent from
  `per_lever`;
- a candidate whose every lever is inert is refused as **unreadable**, never carried;
- **the mutant with the old counting** (fb654d6's: every lever with a generated neighbour counts its live reads, so a
  lever whose every step is refused or inert reads zero) rejects every class: the test would fail on it.

**Q-246 (the operator's directive E-339 (2)): F-13's rule reads the categoricals beside** (`categoricals="beside"`,
the tolerance `critical_value(0.05, K_STEPPED_DECLARED, 64)`). The tests above keep Wave 3.4's `tested` mode (the
default, every lever stepped) on the same space -- E-325 (3)'s classes are still its regression; the tests below are
the declared rule's:
- each class is accepted on a perfect plateau; a **continuous or integer** lever with no admissible step (RL3's
  `first`, A12 under A10's house cells or A4 `naf`) or wholly inert (A11, the integer class added) is unsteppable for
  the candidate with its reason; a **categorical** one (a source, a slot's on/off, A4, A10, A8) is never stepped,
  never counted, never unsteppable, and is reported in `PlateauVerdict.beside` -- read, or refused by the space;
- every tested neighbourhood is within `K_STEPPED_DECLARED`, the exact law's k.

The ledger's seeds are `tests/test_plateau.py`'s (imported, none typed here); the axes neighbourhood draws nothing.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_toys as TY  # noqa: E402
import survey_route_world as RW  # noqa: E402
import test_plateau as TP  # noqa: E402
import test_survey_parts as TSP  # noqa: E402

from extended import plateau as PL  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

#: the draft's section 7 rule, every field but the steps and the tolerance (computed below from the loaded space)
DECLARED = dict(radius=1, margin=0.0, side="worse", min_share=1.0, min_neighbours=4, min_per_lever=1,
                neighbourhood="axes", draws=0)
#: the declared re-read: 64 seed indices (section 6), the toys' 64 fresh seeds standing in
assert len(TY.REREAD_SEEDS) == 64


@pytest.fixture(scope="module")
def space():
    with RW.s1_loaded():
        return SP.make_space(slots=TSP.SLOTS, sources=TSP.SOURCES, held=SP.HELD, design_wide=list(SP.DESIGN_WIDE))


@pytest.fixture(scope="module")
def rule(space):
    steps = {}
    for d in space.dims:
        if d.kind == SS.CAT:
            steps[d.name] = PL.CELLS
        elif d.kind == SS.INT:
            steps[d.name] = d.step or 1
        else:
            steps[d.name] = (float(d.hi) - float(d.lo)) / 16.0
    tol = PL.critical_value(0.05, SP.K_MAX_DECLARED, len(TY.REREAD_SEEDS))
    return PL.PlateauRule(steps=steps, tolerance_se=tol, **DECLARED)


def _base(sp):
    """Every design-wide lever at its first cell or low end, A4 `standard`, A10 `replace`, A12 0, every slot off."""
    d = {n: None for n in sp.names()}
    for dim in sp.dims:
        if dim.slot is None:
            d[dim.name] = dim.values[0] if dim.kind == SS.CAT else (int(dim.lo) if dim.kind == SS.INT
                                                                   else float(dim.lo))
        else:
            d[dim.name] = SS.OFF if dim.name.endswith(".on") else None
    d.update({"A4": "standard", "A10": "replace", "A12": 0})
    return d


LONDON = dict(T1="p14", T4=5, T5="market", first=60, last=300, S1=0.5)
NY_RL3 = dict(T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120, S1=0.2)
NY_P14_30 = dict(T1="p14", T4=5, T5="market", first=30, last=120, S1=0.2)
NY_P14_60 = dict(T1="p14", T4=5, T5="market", first=60, last=120, S1=0.2)


def _design(sp, slots, **over):
    d = _base(sp)
    for slot, lv in slots.items():
        d = RW.with_slot(sp, d, slot, **lv)
    d.update(over)
    d = sp.repair(d, [SS.slot_dim(s, "on") for s in slots])
    assert sp.check(d) is None, sp.check(d)
    return d


def _two(sp, ny, **over):
    return _design(sp, {"london.0": LONDON, "ny_am.0": ny}, **over)


#: (label, the design's builder, the lever unsteppable for it, why, the caller's inert or None)
def _only_a8(nb, centre):
    return {k for k in nb if nb[k] != centre.get(k)} == {"A8"}


CLASSES = (
    ("an RL3 NY AM component", lambda sp: _two(sp, NY_RL3), {"ny_am.0.first": PL.ALL_REFUSED}, None),
    ("P-14 NY AM with first off 30", lambda sp: _two(sp, NY_P14_60), {"ny_am.0.T1": PL.ALL_REFUSED}, None),
    ("a single component", lambda sp: _design(sp, {"london.0": LONDON}), {"london.0.on": PL.ALL_REFUSED}, None),
    ("A12 above zero", lambda sp: _two(sp, NY_P14_30, A12=1),
     {"A10": PL.ALL_REFUSED, "A4": PL.ALL_REFUSED}, None),
    ("A10 house_stop", lambda sp: _two(sp, NY_P14_30, A10="house_stop"), {"A12": PL.ALL_REFUSED}, None),
    ("A10 house_zero", lambda sp: _two(sp, NY_P14_30, A10="house_zero"), {"A12": PL.ALL_REFUSED}, None),
    ("A4 naf", lambda sp: _two(sp, NY_P14_30, A4="naf"), {"A12": PL.ALL_REFUSED}, None),
    ("a wholly inert lever", lambda sp: _two(sp, NY_P14_30), {"A8": PL.ALL_INERT}, _only_a8),
)


def _old_lever_reads(stepped, structural, generated, rows):
    """fb654d6's counting: every lever with a neighbour generated counts its live reads; none is unsteppable for the
    candidate."""
    return {n: sum(n in r["levers"] and not r["inert"] for r in rows) for n in stepped if n not in structural}, {}


def _perfect(design):
    return 0.0


@pytest.mark.parametrize("label,build,want,inert", CLASSES, ids=[c[0] for c in CLASSES])
def test_each_class_passes_a_perfect_plateau(space, rule, label, build, want, inert):
    d = build(space)
    v, _ = TP.run(_perfect, design=d, r=rule, space=space, sd=0.0, inert=inert)
    assert v.accepted, (label, v.reason)
    for lever, why in want.items():
        assert lever in v.unsteppable and v.unsteppable_why[lever] == why, (label, lever, v.unsteppable_why)
        assert lever not in v.per_lever, (label, lever)
    assert all(n >= rule.min_per_lever for n in v.per_lever.values())
    assert v.evaluated >= rule.min_neighbours and v.share == 1.0
    if inert is None:                      # the structural classes: the lever's every generated step was refused
        for lever in want:
            assert any(lever in x["levers"] for x in v.refused), (label, lever)
    else:
        assert v.inert and all(x["levers"] == ["A8"] for x in v.inert)


def test_a_candidate_with_no_steppable_lever_is_unreadable(space, rule):
    d = _two(space, NY_P14_30)
    v, _ = TP.run(_perfect, design=d, r=rule, space=space, sd=0.0, inert=lambda nb, centre: True)
    assert not v.accepted and v.reason.startswith(f"refused: {PL.UNREADABLE}"), v.reason
    assert v.per_lever == {} and v.evaluated == 0
    assert set(v.unsteppable_why.values()) <= {PL.NO_STEP, PL.ALL_REFUSED, PL.ALL_INERT}
    assert PL.ALL_INERT in v.unsteppable_why.values()


@pytest.mark.parametrize("label,build,want,inert", CLASSES, ids=[c[0] for c in CLASSES])
def test_the_old_counting_rejects_each_class(space, rule, monkeypatch, label, build, want, inert):
    """The mutant: fb654d6's counting restored. Each class is rejected, on the lever the new rule names, so
    `test_each_class_passes_a_perfect_plateau` fails on it."""
    monkeypatch.setattr(PL, "lever_reads", _old_lever_reads)
    v, _ = TP.run(_perfect, design=build(space), r=rule, space=space, sd=0.0, inert=inert)
    assert not v.accepted and "levers with fewer than" in v.reason, (label, v.reason)
    for lever in want:
        assert v.per_lever[lever] == 0 and lever in v.reason, (label, lever)


# ------------------------------------------------------------------------------------------------ Q-246: F-13's rule


@pytest.fixture(scope="module")
def declared(space, rule):
    """F-13's declared rule (section 7 after Q-246): the categoricals read beside, the tolerance at the tested k."""
    from dataclasses import asdict

    kw = {**asdict(rule), "categoricals": PL.BESIDE,
          "tolerance_se": PL.critical_value(0.05, SP.K_STEPPED_DECLARED, len(TY.REREAD_SEEDS))}
    return PL.PlateauRule(**kw)


def _only_a11(nb, centre):
    return {k for k in nb if nb[k] != centre.get(k)} == {"A11"}


#: (label, builder, {tested lever unsteppable: why}, the categoricals expected beside, inert)
BESIDE_CLASSES = (
    ("an RL3 NY AM component", lambda sp: _two(sp, NY_RL3), {"ny_am.0.first": PL.ALL_REFUSED}, {"ny_am.0.T1"}, None),
    ("P-14 NY AM with first off 30", lambda sp: _two(sp, NY_P14_60), {}, {"ny_am.0.T1"}, None),
    ("a single component", lambda sp: _design(sp, {"london.0": LONDON}), {}, {"london.0.on"}, None),
    ("A12 above zero", lambda sp: _two(sp, NY_P14_30, A12=1), {}, {"A10", "A4"}, None),
    ("A10 house_stop", lambda sp: _two(sp, NY_P14_30, A10="house_stop"), {"A12": PL.ALL_REFUSED}, {"A10"}, None),
    ("A10 house_zero", lambda sp: _two(sp, NY_P14_30, A10="house_zero"), {"A12": PL.ALL_REFUSED}, {"A10"}, None),
    ("A4 naf", lambda sp: _two(sp, NY_P14_30, A4="naf"), {"A12": PL.ALL_REFUSED}, {"A4"}, None),
    ("a wholly inert categorical", lambda sp: _two(sp, NY_P14_30), {}, {"A8"}, _only_a8),
    ("a wholly inert integer", lambda sp: _two(sp, NY_P14_30), {"A11": PL.ALL_INERT}, set(), _only_a11),
)


@pytest.mark.parametrize("label,build,want,cats,inert", BESIDE_CLASSES, ids=[c[0] for c in BESIDE_CLASSES])
def test_q246_each_class_under_the_declared_rule(space, declared, label, build, want, cats, inert):
    d = build(space)
    v, _ = TP.run(_perfect, design=d, r=declared, space=space, sd=0.0, inert=inert)
    assert v.accepted and v.categoricals == PL.BESIDE, (label, v.reason)
    kinds = {x.name: x.kind for x in space.dims}
    stepped = set(v.per_lever) | set(v.unsteppable)
    assert all(kinds[n] != SS.CAT for n in stepped), (label, stepped)
    for x in v.neighbours + v.refused + v.inert:
        assert all(kinds[n] != SS.CAT for n in x["levers"]), (label, x)
    assert v.unsteppable_why == {k: w for k, w in v.unsteppable_why.items() if k in want or w == PL.NO_STEP}
    for lever, why in want.items():
        assert v.unsteppable_why.get(lever) == why and lever not in v.per_lever, (label, lever, v.unsteppable_why)
    besides = {lv for b in v.beside for lv in b["levers"]}
    assert cats <= besides, (label, cats - besides)
    assert all(kinds[n] == SS.CAT for n in besides)
    for b in v.beside:
        assert b["read"] or b["refused"], b
        if b["read"]:
            assert b["holds_beside"] and b["delta"] == 0.0
    if inert is _only_a8:
        assert not v.inert and {b["moved"] for b in v.beside if b["inert"]} == {"A8 -> 'off'"}
    nbs, outside, _ = PL.neighbours(space, d, declared)
    assert len(nbs) + len(outside) <= SP.K_STEPPED_DECLARED

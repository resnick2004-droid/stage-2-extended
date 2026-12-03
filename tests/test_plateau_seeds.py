"""Q-247 item 2 (E-339 (4)): the plateau's own seeds -- a subset of the re-read seeds declared by the survey's `begin`,
bound in the protocol's sha256 (`search_space.CellLedger.plateau`, `protocol_for(plateau=True)`, `admit_one(plateau=
True)`) -- and `plateau.check` reading the candidate's paired base and every neighbour on them, its n their count, the
finalist's limits still on every re-read seed. On Wave 3.4's synthetic toys only (`tests/search_toys.py`).

Refusals: plateau seeds outside the re-read seeds, repeated, fewer than the floor, declared by a role other than the
survey; a reading asked on both protocols; a neighbour read on the re-read seeds where the plateau's are declared. A
declaration without plateau seeds hashes as before (Wave 3.4's rule, unchanged).

The seeds here are small literals of these tests' own; none is a declared block.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_toys as TY  # noqa: E402

from extended import plateau as PL  # noqa: E402
from extended import search_space as SS  # noqa: E402

CENTRE = {"x1": 0.5, "x2": 0.5, "x3": 0.5, "n": 4, "c": "b"}
STEPS = {"x1": 0.05, "x2": 0.05, "x3": 0.05, "n": 1, "c": PL.CELLS}
PLATEAU_SEEDS = TY.REREAD_SEEDS[:16]
LSEED, SURVEY_SEED = 9, 4747


def ledger(plateau_seeds=PLATEAU_SEEDS, measures=()):
    led = SS.CellLedger()
    sha = SS.protocol_sha256(TY.PROTOCOL, TY.REREAD_SEEDS, measures, plateau_seeds=plateau_seeds)
    pen = led.begin("survey", SURVEY_SEED, protocol=TY.PROTOCOL, reread_seeds=TY.REREAD_SEEDS, measures=measures,
                    declaration_sha256=sha, **({"plateau_seeds": plateau_seeds} if plateau_seeds is not None else {}))
    pen.record(TY.toy_space(), CENTRE, refusal=None)
    pen.close()
    return led


def test_the_plateau_seeds_are_declared_bound_and_read():
    led = ledger()
    assert led.plateau.seeds == PLATEAU_SEEDS and led.plateau_seeds == PLATEAU_SEEDS
    assert led.reread.seeds == TY.REREAD_SEEDS and tuple(led.declared["plateau_seeds"]) == PLATEAU_SEEDS
    assert led.protocol_for(plateau=True).seeds == PLATEAU_SEEDS
    assert led.protocol_for(reread=True).seeds == TY.REREAD_SEEDS
    with pytest.raises(SS.OffProtocol):
        led.protocol_for(reread=True, plateau=True)
    # bound in the sha256: with and without differ; without them, the sha256 is Wave 3.4's, unchanged
    base = SS.protocol_sha256(TY.PROTOCOL, TY.REREAD_SEEDS)
    assert SS.protocol_sha256(TY.PROTOCOL, TY.REREAD_SEEDS, plateau_seeds=PLATEAU_SEEDS) != base
    assert SS.protocol_sha256(TY.PROTOCOL, TY.REREAD_SEEDS, plateau_seeds=None) == base == TY.SV["declaration_sha256"]
    old = ledger(plateau_seeds=None)
    assert old.plateau.seeds == TY.REREAD_SEEDS and old.plateau_seeds is None and "plateau_seeds" not in old.declared
    # a reading on the plateau's protocol passes the door asked so, and is refused on the re-read's
    r = TY.reading(CENTRE, 0.0, protocol=led.plateau, per_seed=[0.0] * 16, se=0.0)
    assert SS.admit_one(r, ledger=led, plateau=True).seeds == PLATEAU_SEEDS
    with pytest.raises(SS.OffProtocol):
        SS.admit_one(r, ledger=led, reread=True)


@pytest.mark.parametrize("bad,exc", [
    ((*TY.REREAD_SEEDS[:15], 999), SS.LedgerRefused),                  # one seed not a re-read seed
    ((*TY.REREAD_SEEDS[:15], TY.REREAD_SEEDS[0]), SS.LedgerRefused),   # repeated
    (TY.REREAD_SEEDS[:SS.MIN_REREAD_SEEDS - 1], SS.TooFewRereadSeeds),  # below the floor
    ((*TY.SEEDS, *TY.REREAD_SEEDS[:13]), SS.LedgerRefused),            # the selection seeds: never fresh
])
def test_refused_plateau_seeds(bad, exc):
    with pytest.raises(exc):
        ledger(plateau_seeds=bad)


def test_a_declaration_hashed_without_the_plateau_seeds_is_refused():
    led = SS.CellLedger()
    with pytest.raises(SS.DeclarationMismatch):
        led.begin("survey", SURVEY_SEED, protocol=TY.PROTOCOL, reread_seeds=TY.REREAD_SEEDS, measures=(),
                  declaration_sha256=TY.SV["declaration_sha256"], plateau_seeds=PLATEAU_SEEDS)


def test_only_the_survey_declares_the_plateau_seeds():
    led = ledger()
    with pytest.raises(SS.LedgerRefused):
        led.begin("round-1", SURVEY_SEED, plateau_seeds=PLATEAU_SEEDS)


def rule():
    return PL.PlateauRule(steps=STEPS, radius=1, tolerance_se=PL.critical_value(0.05, 10, len(PLATEAU_SEEDS)),
                          margin=0.0, side="worse", min_share=1.0, min_neighbours=4, min_per_lever=1)


def test_the_plateau_reads_its_own_seeds_and_the_limits_every_reread_seed():
    """`plateau.check` asks the base and every neighbour on the plateau's 16 seeds and the finalist's limits on all
    the re-read seeds; its verdict's seeds and n are the plateau's."""
    led = ledger(measures=("reach",))
    asked: list[tuple[str, tuple[int, ...]]] = []
    base_ev = TY.evaluator(lambda d: 0.0, 0.2)

    def evaluate(design, *, protocol):
        asked.append((protocol.measure, tuple(protocol.seeds)))
        return base_ev(design, protocol=protocol)

    f = TY.evaluator(lambda d: 0.0, 0.2)(CENTRE, protocol=TY.PROTOCOL)
    v = PL.check(f, TY.toy_space(), rule(), evaluate, ledger=led, ledger_seed=LSEED)
    assert v.reread_seeds == PLATEAU_SEEDS
    comp = [s for m, s in asked if m == TY.PROTOCOL.measure]
    lim = [s for m, s in asked if m == "reach"]
    assert comp and all(s == PLATEAU_SEEDS for s in comp), "the base and every neighbour on the plateau's seeds"
    assert lim == [TY.REREAD_SEEDS], "the finalist's limit on every re-read seed, once"
    assert len(comp) >= 1 + 4                                     # the base, then at least the rule's 4 neighbours


def test_a_neighbour_read_on_the_reread_seeds_is_refused_where_the_plateaus_are_declared():
    """The positive control: an evaluator that ignores the protocol asked and reads the re-read seeds is refused (the
    echo check), never admitted as a plateau reading."""
    led = ledger()
    ev = TY.evaluator(lambda d: 0.0, 0.2)

    def wrong(design, *, protocol):
        return ev(design, protocol=led.reread if tuple(protocol.seeds) == PLATEAU_SEEDS else protocol)

    f = ev(CENTRE, protocol=TY.PROTOCOL)
    with pytest.raises((PL.PlateauRefused, SS.OffProtocol, SS.ReadingRefused)):
        PL.check(f, TY.toy_space(), rule(), wrong, ledger=led, ledger_seed=LSEED)

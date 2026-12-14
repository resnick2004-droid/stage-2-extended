"""Q-297b part 2: the combined survey's driver (`extended/combined_survey.py`) -- its run spec against the draft's
prose and modules, and section 6's procedure on a synthetic reader (planted readings, no bar, no engine), each step
with a planted defect that its scenario catches.

The seeds here are small literals of these tests' own; none is a declared block.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import combined_space as CSP  # noqa: E402
from extended import combined_survey as CV  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
LIMIT = ("not_paid_within_B", 0.5, "<=")


@pytest.fixture(scope="module")
def spec():
    return CV.load_spec(DRAFT.read_bytes())


def _block() -> dict:
    return CV._block(DRAFT.read_bytes())


# ------------------------------------------------------------------------------------------------ the spec


def test_the_drafts_spec_loads_and_equals_the_modules(spec):
    assert len(spec.cells) == 48 and spec.cells == tuple(CSP.cells())
    assert spec.sizes["screen"] == (tuple(range(80, 96)), 10) and spec.sizes["deciding"] == (tuple(range(16)), 5)
    assert spec.sizes["reread"] == (tuple(range(16, 80)), 5) and spec.plateau_seeds == tuple(range(16, 32))
    assert spec.f1 and spec.f2 and spec.probes == ("rl3", "L3", "L2") and spec.latencies == (3, 2)
    assert spec.control == CSP.Cell(2000.0, "table", "off", 1)


def _prose_values(text: str) -> dict:
    flat = " ".join(text.split())
    return {"screen": "the seed indices **80 to 95** (16) on **every 10th start**" in flat,
            "deciding": "the seed indices **0 to 15** (16) on **every 5th start**" in flat,
            "reread": "the seed indices **16 to 79** (64) on every 5th start" in flat,
            "plateau": "**16 to 31**" in flat and "`plateau.critical_value(0.05, 2, 16)`" in flat,
            "promote": "the **8** grid cells with the best screen composite" in flat,
            "candidates": "**the top 2** by the deciding-size zero-edge composite" in flat,
            "sets": "the four for A14 `off`, the six for A14 `elected`" in flat,
            "control": "the cell `p14` / $2,000 / `table` / `off` / setting 1" in flat,
            "F1F2": "F1 and F2 in force at Q-297a's filled rates" in flat,
            "probes": "L = 3 against L = 5, then L = 2 against the adopted one" in flat,
            "z": "z = `wave42.RESOLVE_Z`" in flat,
            "n": "**3 x 4 x 2 x 2 = 48**" in flat,
            "pair_cap": CV.PAIR_CAP_PHRASE in flat and CV.PAIR_CAP_PHRASE.startswith(f"capped at {CV.PAIR_CAP * 100:g} %"),
            "block": "2023-12-29" in flat and "2020-01-02" in flat}


def test_each_spec_value_is_the_proses():
    text = DRAFT.read_text(encoding="utf-8")
    got = _prose_values(text)
    assert all(got.values()), {k: v for k, v in got.items() if not v}
    b = _block()
    assert b["screen"]["seeds"] == list(range(80, 96)) and b["screen"]["start_stride"] == 10
    assert b["screen"]["promote"] == 8 and b["finalists"]["candidates"] == 2
    assert b["protocol"]["seeds"] == list(range(16)) and b["protocol"]["start_stride"] == 5
    assert b["finalists"]["reread_seeds"] == list(range(16, 80)) and b["plateau"]["seeds"] == list(range(16, 32))
    assert b["grid"]["control"] == {"S3": 2000, "S2": "table", "A14": "off", "A15_A17": 1}
    assert b["fallback"] == {"F1": True, "F2": True} and b["survey"]["n"] == 48
    assert b["gate"] == {"pair_cap": CV.PAIR_CAP} and CV.load_spec(DRAFT.read_bytes()).pair_cap == 0.05
    # no seed literal: every seed a role's name of section 12
    for k in ("survey", "rounds", "plateau"):
        assert isinstance(b[k]["seed"], str) and b[k]["seed"].startswith("combined_")
    assert not re.search(r"\b2026\d{4}\b", json.dumps(b))


def _planted(path: tuple, value) -> dict:
    b = copy.deepcopy(_block())
    d = b
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = value
    return b


@pytest.mark.parametrize("path, value", [
    (("grid", "S3"), [1000, 1250, 2000]),
    (("grid", "A15_A17"), [[1, "longest_waiting", "none"], [2, "most_room", "floor_target"]]),
    (("screen", "start_stride"), 5),
    (("screen", "promote"), 10),
    (("baselines", "comparison_sets", "off"), ["naive_coin", "p14", "p15", "p16", "p14e"]),
    (("fallback", "F2"), False),
    (("survey", "seed"), "a_seed_literal"),          # a seed is named by its role, never a number
    (("protocol", "blocks"), [["2020-01-02", "2024-06-28"]]),
    (("grid", "control", "S3"), 1500),
    (("gate", "pair_cap"), 0.1),                      # the pair rule's cap is section 5's 5 %
    (("gate", "pair_cap"), True),
])
def test_a_planted_spec_value_is_refused(path, value):
    assert CV.spec_problems(_planted(path, value)) != []


def test_one_block_exactly():
    raw = DRAFT.read_bytes()
    with pytest.raises(CV.CombinedRefused, match="exactly one"):
        CV.load_spec(raw + b"\n```survey-spec\n{}\n```\n")


# ------------------------------------------------------------------------------------------------ the reader


class Synthetic:
    """A synthetic reader: each arm's composite per seed index is its planted level plus noise keyed by the arm and
    the index (so every arm's readings pair on the same seeds); planted limits, floors and refusals."""

    def __init__(self, spec, *, levels=None, base=None, limit_out=(), floors_off=None, refused=(), diff=("cap",),
                 probe_levels=None, starts=None, noise=0.05):
        self.spec, self.levels, self.base = spec, dict(levels or {}), dict(base or {})
        self.limit_out, self.floors_off = set(limit_out), dict(floors_off or {})
        self.refused, self.diff, self.noise = set(refused), list(diff), noise
        self.probe_levels = dict(probe_levels or {})
        self._starts = starts or ["2020-01-02", "2023-12-28"]
        self.calls: list[tuple] = []

    def _idx(self, size):
        return {"plateau": self.spec.plateau_seeds}.get(size) or self.spec.sizes[size][0]

    def _reading(self, rid, level, size, refused=None, floors=None):
        idx = np.asarray(self._idx(size), float)
        rng = np.random.default_rng(abs(hash((rid, size))) % (2 ** 32))
        comp = level + self.noise * np.sin(idx * 1.7 + 0.3) + self.noise * 0.2 * rng.standard_normal(idx.size)
        lim = {LIMIT[0]: (0.9 if rid in self.limit_out else 0.1, LIMIT[1], LIMIT[2])}
        fl = {CV.NO_HARM: True, CV.DO_NOTHING: True}
        fl.update(floors or {})
        return CV.Reading(rid, comp, lim, fl, refused)

    def starts(self, size):
        return self._starts

    def cell(self, c, size):
        self.calls.append(("cell", CV.cell_id(c), size))
        lv = self.levels.get(c, 0.0)
        fl = self.floors_off.get((c, size)) or self.floors_off.get((c, "*"))
        return self._reading(CV.cell_id(c), lv, "plateau" if size == "plateau" else size,
                             "a gate" if c in self.refused else None, fl)

    def baselines(self, size):
        self.calls.append(("baselines", size))
        return {b: self._reading(b, self.base.get(b, 0.5), size) for b in CV.BASELINES}

    def plateau(self, c):
        self.calls.append(("plateau", CV.cell_id(c)))
        return self._reading(CV.cell_id(c), self.levels.get(c, 0.0), "plateau")

    def probe(self, c, kind, size, base_kind):
        self.calls.append(("probe", CV.cell_id(c), kind, size, base_kind))
        return self._reading(f"{CV.cell_id(c)}:{kind}", self.probe_levels.get(kind, self.levels.get(c, 0.0)), size)

    def control_diff(self):
        return self.diff

    def delta_star(self):
        return 0.05

    def z_check(self):
        return 2.0


WIN = CSP.Cell(1500.0, "table", "off", 2)


def _run(r, spec, **kw):
    """The procedure on the reader, its pre-gate reading a twin's deciding-size baselines (section 9: keyed alike)."""
    twin = Synthetic(spec, base=r.base, limit_out=r.limit_out)
    return CV.run_procedure(r, spec, pre_gate=twin.baselines("deciding"), **kw)


def _flat_levels(win=WIN, height=1.0):
    lv = {c: 0.0 for c in CSP.cells()}
    lv[win] = height
    for n in CV.s3_neighbours(win):
        lv[n] = height - 0.03                              # a plateau along S3: within delta* of the winner
    return lv


def test_the_procedure_finds_a_planted_winner_in_order(spec):
    r = Synthetic(spec, levels=_flat_levels())
    out = _run(r, spec, go_row="E-999")
    assert out.exit is None and out.finalists[0]["cell"] == CV.cell_id(WIN)
    assert {f["cell"] for f in out.finalists[1:]} <= {CV.cell_id(n) for n in CV.s3_neighbours(WIN)}
    assert out.counts == {"cells": 48, "refused": 0, "promoted": 8, "candidates": 2, "finalists": 2}
    kinds = [c[0] if c[0] != "cell" else c[2] for c in r.calls]
    assert kinds[:48] == ["screen"] * 48 and kinds[48:50] == ["baselines", "baselines"]
    assert [c for c in r.calls if c[0] == "baselines"] == [("baselines", "screen"), ("baselines", "deciding"),
                                                          ("baselines", "reread")]
    assert [c[1] for c in r.calls[:48]] == [CV.cell_id(c) for c in CSP.cells()]     # the declared order


class _Stressed(Synthetic):
    """The synthetic reader with a flatten stress whose composite is far below every arm's (planted)."""

    def flatten_stress(self, c):
        self.calls.append(("flatten_stress", CV.cell_id(c)))
        return {"arm": "flatten_stress", "deciding": False, "composite": -9.0}


def test_the_flatten_stress_is_read_on_each_finalist_beside_only(spec):
    plain = _run(Synthetic(spec, levels=_flat_levels()), spec, go_row="E-999")
    r = _Stressed(spec, levels=_flat_levels())
    out = _run(r, spec, go_row="E-999")
    assert [f["cell"] for f in out.finalists] == [f["cell"] for f in plain.finalists] and out.counts == plain.counts
    st = [c for c in r.calls if c[0] == "flatten_stress"]
    assert st == [("flatten_stress", f["cell"]) for f in out.finalists] and r.calls[-len(st):] == st   # read last
    assert all(f["flatten_stress"]["deciding"] is False for f in out.finalists)       # a -9 composite keeps them
    assert all(f["flatten_stress"].startswith("not read") for f in plain.finalists)


def test_e015_exits_before_any_promoted_cell_is_read(spec):
    base = {b: 0.5 for b in CV.BASELINES}
    base["p15"] = 0.7                                        # the best registered baseline, outside the limit
    r = Synthetic(spec, levels=_flat_levels(), base=base, limit_out={"p15"})
    out = _run(r, spec, go_row="E-999")
    assert out.exit == CV.EXIT_B and out.finalists == []
    assert not any(c[0] == "cell" and c[2] != "screen" for c in r.calls)
    # control: the same baseline inside its limit, the survey goes on
    assert _run(Synthetic(spec, levels=_flat_levels(), base=base), spec, go_row="E-999").exit is None
    # P-14e outside a limit is beside only
    out2 = _run(Synthetic(spec, levels=_flat_levels(), limit_out={"p14e"}), spec, go_row="E-999")
    assert out2.exit is None and out2.beside["e015"]["matched_beside"]["p14e"] == {LIMIT[0]: False}


def test_the_reproducing_control_is_never_promoted(spec):
    lv = _flat_levels(spec.control, 2.0)
    r = Synthetic(spec, levels=lv, diff=["cap", "M3"])
    out = _run(r, spec, go_row="E-999")
    assert CV.cell_id(spec.control) not in [c[1] for c in r.calls if c[0] == "cell" and c[2] == "deciding"]
    assert out.beside["control"]["reproduces"]
    r2 = Synthetic(spec, levels=lv, diff=["cap", "S1"])          # an ordinary cell when another key differs
    out2 = _run(r2, spec, go_row="E-999")
    assert CV.cell_id(spec.control) in [f["cell"] for f in out2.finalists] and not out2.beside["control"]["reproduces"]


def test_the_comparison_sets_by_a14(spec):
    base = {b: 0.5 for b in CV.BASELINES}
    base["p14e"] = 3.0                                       # beats every cell, but faces only the elected half
    off_win, el_win = WIN, CSP.Cell(1500.0, "table", "elected", 2)
    for win, kept in ((off_win, True), (el_win, False)):
        out = _run(Synthetic(spec, levels=_flat_levels(win), base=base), spec, go_row="E-999")
        assert (CV.cell_id(win) in [f["cell"] for f in out.finalists]) is kept, win
    # the mutant: every cell faces all six -- the off winner is then lost
    orig = dict(CV.COMPARISON_SETS)
    try:
        CV.COMPARISON_SETS["off"] = CV.BASELINES
        out = _run(Synthetic(spec, levels=_flat_levels(off_win), base=base), spec, go_row="E-999")
        assert out.finalists == []
    finally:
        CV.COMPARISON_SETS.clear()
        CV.COMPARISON_SETS.update(orig)


def test_the_plateau_steps_s3_and_refuses_a_spike(spec):
    lv = {c: 0.0 for c in CSP.cells()}
    lv[WIN] = 1.0                                            # a spike: its S3 neighbours at the floor
    out = _run(Synthetic(spec, levels=lv), spec, go_row="E-999")
    assert out.finalists == [] and "does not hold" in out.beside["not_kept"][0]["plateau"]
    edge = CSP.Cell(1000.0, "table", "off", 2)
    assert CV.s3_neighbours(edge) == [CSP.Cell(1500.0, "table", "off", 2)]
    assert CV.s3_neighbours(WIN) == [CSP.Cell(1000.0, "table", "off", 2), CSP.Cell(2000.0, "table", "off", 2)]
    r = Synthetic(spec, levels=_flat_levels(), refused={CSP.Cell(2000.0, "table", "off", 2)})
    out = _run(r, spec, go_row="E-999")
    assert CV.cell_id(WIN) not in [f["cell"] for f in out.finalists]     # its refused neighbour refuses it
    assert "refused" in out.beside["not_kept"][0]["plateau"] and out.beside["not_kept"][0]["id"] == CV.cell_id(WIN)
    a = CV.Reading("a", np.array([1.0, 1.0, 1.0]))
    ok, why, _ = CV.plateau(a, {edge: CV.Reading("n", np.array([1.0, 1.0, 1.0]))}, delta_star=0.05, crit=2.0)
    assert not ok and why == "unreadable"                     # every neighbour inert


def test_f1_moves_the_no_harm_floor_to_the_deciding_size(spec):
    off = {(WIN, "screen"): {CV.NO_HARM: False}}
    r = Synthetic(spec, levels=_flat_levels(), floors_off=off)
    out = _run(r, spec, go_row="E-999")
    assert ("cell", CV.cell_id(WIN), "deciding") in r.calls               # promoted under F1
    off2 = {(WIN, "deciding"): {CV.NO_HARM: False}}
    out2 = _run(Synthetic(spec, levels=_flat_levels(), floors_off=off2), spec, go_row="E-999")
    assert CV.cell_id(WIN) not in [f["cell"] for f in out2.finalists]
    promoted, _ = CV.promote({WIN: CV.Reading("w", np.ones(3), {LIMIT[0]: (0.1, 0.5, "<=")},
                                              {CV.NO_HARM: False, CV.DO_NOTHING: True})},
                             control=spec.control, control_reproduced=False, f1=True)
    assert promoted == [WIN]
    with pytest.raises(CV.CombinedRefused, match=CV.EVERY_FAILED):
        CV.promote({WIN: CV.Reading("w", np.ones(3), {LIMIT[0]: (0.1, 0.5, "<=")},
                                    {CV.NO_HARM: False, CV.DO_NOTHING: True})},
                   control=spec.control, control_reproduced=False, f1=False)
    assert out.exit is None


def test_the_equal_winning_day_pairing():
    assert CV.equal_winning_day_pair(CSP.Cell(2000.0, "table", "off", 1)) == CSP.Cell(1500.0, "wide_eval", "off", 1)
    assert CV.equal_winning_day_pair(CSP.Cell(1500.0, "flat", "elected", 2)) == \
        CSP.Cell(1000.0, "flat_open", "elected", 2)
    assert CV.equal_winning_day_pair(CSP.Cell(1000.0, "table", "off", 1)) is None


def test_the_probes_in_order_under_f2(spec):
    r = Synthetic(spec, levels=_flat_levels(), probe_levels={"rl3": 3.0, "L3": 0.0, "L2": 5.0})
    out = _run(r, spec, go_row="E-999")
    probes = [c for c in r.calls if c[0] == "probe"][:3]
    assert [p[2] for p in probes] == ["rl3", "L3", "L2"] and all(p[3] == "deciding" for p in probes)
    assert probes[1][4] == "rl3" and probes[2][4] == "rl3"         # the latency probes on the adopted rl3 form
    assert out.finalists[0]["carries"] == {"T1_ny_am": "rl3", "L": 2}  # L = 2 read against the adopted one


def test_refusals_go_row_and_held_out_starts(spec):
    with pytest.raises(CV.CombinedRefused, match="go row"):
        _run(Synthetic(spec), spec, go_row=None)
    with pytest.raises(CV.CombinedRefused, match="sealed"):
        _run(Synthetic(spec, starts=["2023-12-28", "2024-01-02"]), spec, go_row="E-999")
    with pytest.raises(CV.CombinedRefused, match="paired"):
        CV.paired(CV.Reading("a", np.ones(3)), CV.Reading("b", np.ones(4)))


def test_the_survey_repeats_the_pre_gate_reading_or_refuses(spec):
    r = Synthetic(spec, levels=_flat_levels())
    out = _run(r, spec, go_row="E-999")
    assert out.beside["recompute"]["equal"] and set(out.beside["recompute"]["baselines"]) == set(CV.BASELINES)
    other = Synthetic(spec, base={"p16": 0.6}).baselines("deciding")        # a pre-gate read on other keys
    with pytest.raises(CV.CombinedRefused, match="differs from the pre-gate reading at p16"):
        CV.run_procedure(Synthetic(spec, levels=_flat_levels()), spec, go_row="E-999", pre_gate=other)
    with pytest.raises(CV.CombinedRefused, match="pre-gate"):
        CV.run_procedure(Synthetic(spec, levels=_flat_levels()), spec, go_row="E-999", pre_gate={})
    lim = dict(Synthetic(spec).baselines("deciding"))
    lim["p14"] = CV.Reading("p14", lim["p14"].composite, {LIMIT[0]: (0.2, LIMIT[1], LIMIT[2])})
    assert not CV.readings_equal(lim, Synthetic(spec).baselines("deciding"))["equal"]     # a limit differs

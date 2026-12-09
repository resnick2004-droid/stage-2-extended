"""Q-290 (F-13 text 3's head item 14): the narrowed survey's grid (`extended/survey_grid.py`) -- its form refused off
the declared one, its cells in the declared order on the space's own dependent spans, every cell recorded and a refused
one never replaced, the plateau's neighbours on it, and the pilot's sizes. Synthetic spaces only (no bar, no result);
the draft's block is read for its grid key alone. Every check has a planted control that fails it."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest

from extended import search_space as SS
from extended import survey_grid as SG

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "prereg" / "DRAFT_F-13_topstep_survey.md"


def _block() -> dict:
    t = DRAFT.read_bytes().decode("utf-8").replace("\r\n", "\n")
    m = re.findall(r"^```survey-spec[ \t]*\n(.*?)^```[ \t]*$", t, flags=re.M | re.S)
    assert len(m) == 1
    return json.loads(m[0])


def _grid(**over) -> dict:
    g = copy.deepcopy(_block()["grid"])
    g.update(over)
    return g


def _check(g: dict, n: int | None = None) -> SG.Grid:
    b = _block()
    n = b["survey"]["n"] if n is None else n
    return SG.check_grid(g, n=n, max_proposals=n)


# ------------------------------------------------------------------------------------------------ the form


def test_the_drafts_grid_loads_and_its_product_is_the_survey():
    b = _block()
    g = SG.check_grid(b["grid"], n=b["survey"]["n"], max_proposals=b["survey"]["max_proposals"],
                      method=b["survey"]["method"])
    assert g.n == len(b["grid"]["schedules"]) * len(b["grid"]["levels"]) ** 3 == b["survey"]["n"]
    assert g.stop_after == "screen" and g.joint_cap == b["grid"]["fixed"]["joint_cap"]
    assert "joint_cap" not in g.fixed and g.fixed["T4"] == b["grid"]["fixed"]["T4"]


@pytest.mark.parametrize("mutate, match", [
    (lambda g: g.pop("tied"), "holds exactly"),
    (lambda g: g.update(extra=1), "holds exactly"),
    (lambda g: g.update(schedules=[["ny_am", "ny_pm"], ["ny_am"], ["ny_am", "london"]]), "nested"),
    (lambda g: g.update(schedules=[["ny_am"], ["ny_am", "ny_am"], ["ny_am", "london", "asia"]]), "distinct"),
    (lambda g: g.update(levels=[[0, 6], [3, 6], [5, 6]]), "numerator"),
    (lambda g: g.update(levels=[[1, 6], [6, 6], [5, 6]]), "strictly inside"),
    (lambda g: g.update(levels=[[3, 6], [1, 6], [5, 6]]), "increasing"),
    (lambda g: g.update(order=["S2", "schedule", "S1", "S3"]), "order"),
    (lambda g: g.update(tied={"S4": "S2"}), "tie"),
    (lambda g: g.update(stop_after="deciding"), "stop"),
    (lambda g: g["fixed"].pop("joint_cap"), "shared cap"),
    (lambda g: g["fixed"].update(A7=6), "above the shared cap"),
    (lambda g: g["fixed"].update(S1=1.0), "steps"),
])
def test_an_off_form_grid_refuses(mutate, match):
    g = _grid()
    _check(g)                                               # the control: the draft's own grid loads
    mutate(g)
    with pytest.raises(SG.GridRefused, match=match):
        _check(g)


def test_n_and_max_proposals_are_the_grids_product():
    g = _grid()
    n = _block()["survey"]["n"]
    _check(g, n)
    with pytest.raises(SG.GridRefused, match="product"):
        SG.check_grid(g, n=n - 1, max_proposals=n - 1)
    with pytest.raises(SG.GridRefused, match="product"):
        SG.check_grid(g, n=n, max_proposals=n + 1)
    with pytest.raises(SG.GridRefused, match="method"):
        SG.check_grid(g, n=n, max_proposals=n, method="sobol")


def test_the_cells_in_the_declared_order():
    g = _check(_grid())
    cs = SG.cells(g)
    assert len(cs) == g.n and len({c.label for c in cs}) == g.n
    k = len(g.levels)
    assert cs[0] == SG.GridCell(0, 0, 0, 0) and cs[1] == SG.GridCell(0, 0, 0, 1)        # S3 innermost
    assert cs[k] == SG.GridCell(0, 0, 1, 0) and cs[k * k] == SG.GridCell(0, 1, 0, 0)    # then S1, then S2
    assert cs[k ** 3] == SG.GridCell(1, 0, 0, 0)                                          # the schedule outermost


# ------------------------------------------------------------------------------------------------ a synthetic space


def _space(*, b_feasible: bool = True, closed_before: int = 10, extra: bool = False) -> SS.Space:
    """Two slots `a.0` (session `ny_am`) and `b.0` (session `ny_pm`); S2's high end falls when `b` is on, each S1's
    with S2 (dependent spans); `a.0`'s first marks below `closed_before` refused (a session constraint)."""
    def act(s):
        return (SS.slot_dim(s, "on"), SS.ON)

    dims = [SS.Dim("A3", SS.CAT, values=("one", "all"), lever="A3"),
            SS.Dim("A6", SS.INT, lo=1, hi=5, step=1, lever="A6"),
            SS.Dim("a.0.on", SS.CAT, values=(SS.OFF, SS.ON), lever="T2", slot="a.0"),
            SS.Dim("b.0.on", SS.CAT, values=(SS.OFF, SS.ON) if b_feasible else (SS.OFF,), lever="T2", slot="b.0"),
            SS.Dim("S2", SS.REAL, lo=1.0, hi=3.0, lever="S2",
                   hi_of=lambda d: 2.0 if d.get("b.0.on") == SS.ON else 3.0, bound_on=("a.0.on", "b.0.on"))]
    for s in ("a.0", "b.0"):
        dims += [SS.Dim(f"{s}.T1", SS.CAT, values=("p14",), active_if=act(s), lever="T1", slot=s),
                 SS.Dim(f"{s}.first", SS.INT, lo=0, hi=20, step=5, active_if=act(s), lever="T3", slot=s),
                 SS.Dim(f"{s}.last", SS.INT, lo=0, hi=20, step=5, after=f"{s}.first", active_if=act(s), lever="T3",
                        slot=s),
                 SS.Dim(f"{s}.S1", SS.REAL, lo=0.5, hi=2.0, active_if=act(s), lever="S1", slot=s,
                        hi_of=lambda d: 2.0 - 0.25 * (float(d["S2"]) - 1.0), bound_on=("S2",))]
    dims += [SS.Dim("S3", SS.REAL, lo=100.0, hi=1000.0, lever="S3"), SS.Dim("S4", SS.REAL, lo=50.0, hi=500.0,
                                                                            lever="S4")]
    if extra:
        dims.append(SS.Dim("A11", SS.INT, lo=1, hi=20, step=1, lever="A11"))

    def closed(d):
        f = d.get("a.0.first")
        return None if f is None or d.get("a.0.on") != SS.ON or f >= closed_before else f"first mark {f} closed"

    return SS.Space(tuple(dims), slots=(SS.Slot("a.0", "ny_am", 0, 20, 5), SS.Slot("b.0", "ny_pm", 0, 20, 5)),
                    constraints=(SS.Constraint("a.0 closed window", "session", closed),))


def _toy_grid(**fixed) -> SG.Grid:
    fx = {"A3": "one", "A6": "max_active_funded_accounts", "T1": "p14", "T3": "whole", "joint_cap": 5}
    fx.update(fixed)
    g = {"schedules": [["ny_am"], ["ny_am", "ny_pm"]], "levels": [[1, 6], [3, 6], [5, 6]],
         "order": ["schedule", "S2", "S1", "S3"], "tied": {"S4": "S3"}, "stop_after": "screen", "fixed": fx}
    return SG.check_grid(g, n=2 * 27, max_proposals=2 * 27)


def _resolve(key):
    assert key == "max_active_funded_accounts"
    return 5


def test_a_cells_design_sits_on_the_spaces_own_dependent_spans():
    sp, g = _space(), _toy_grid()
    plan = SG.Plan.of(sp, g, resolve=_resolve)
    d, why = plan.design(SG.GridCell(1, 0, 2, 1))           # NY AM and NY PM; w low, k high, risk middle
    assert why is None and sp.check(d) is None
    assert d["a.0.on"] == SS.ON and d["b.0.on"] == SS.ON
    assert d["S2"] == pytest.approx(1.0 + (2.0 - 1.0) / 6)  # w's span [1, 2] with b on: the level's unit point
    k_hi = 2.0 - 0.25 * (d["S2"] - 1.0)
    for s in ("a.0", "b.0"):                                # each on slot's k at the same unit level of its own span
        assert d[f"{s}.S1"] == pytest.approx(0.5 + (k_hi - 0.5) * 5 / 6)
    assert d["S3"] == pytest.approx(100.0 + 900.0 * 3 / 6)
    assert d["S4"] == pytest.approx(50.0 + 450.0 * 3 / 6)   # tied to S3's unit level, on its own span
    assert d["A6"] == 5 and d["A3"] == "one" and d["a.0.T1"] == "p14"
    assert d["a.0.first"] == 10 and d["a.0.last"] == 20     # the whole window: the earliest admissible first mark
    assert d["b.0.first"] == 0 and d["b.0.last"] == 20
    alone, _ = plan.design(SG.GridCell(0, 0, 2, 1))         # NY AM alone: w's span [1, 3]
    assert alone["b.0.on"] == SS.OFF and alone["b.0.S1"] is None
    assert alone["S2"] == pytest.approx(1.0 + 2.0 / 6)


def test_a_fixed_value_off_its_cells_or_an_unplaced_dimension_refuses_the_build():
    sp = _space()
    with pytest.raises(SG.GridRefused, match="not one of its cells"):
        SG.Plan.of(sp, _toy_grid(A3="cap"), resolve=_resolve).design(SG.GridCell(0, 0, 0, 0))
    with pytest.raises(SG.GridRefused, match="neither steps nor fixes"):
        SG.Plan.of(_space(extra=True), _toy_grid(), resolve=_resolve)
    with pytest.raises(SG.GridRefused, match="does not hold"):
        SG.Plan.of(sp, _toy_grid(A11=20), resolve=_resolve)
    with pytest.raises(SG.GridRefused, match="above the shared cap"):
        SG.Plan.of(sp, _toy_grid(), resolve=lambda k: 6)
    with pytest.raises(SG.GridRefused, match="outside"):
        SG.Plan.of(sp, _toy_grid(A6=9, joint_cap=10), resolve=_resolve).design(SG.GridCell(0, 0, 0, 0))


class _Pen:
    def __init__(self):
        self.rows = []

    def record(self, space, design, *, refusal, round_index=None):
        self.rows.append((dict(design), refusal))


def test_every_cell_recorded_in_order_and_a_refused_cell_never_replaced():
    sp, g = _space(), _toy_grid()
    pen = _Pen()
    got = SG.enumerate_grid(sp, g, pen, resolve=_resolve)
    assert len(pen.rows) == g.n and len(got) == g.n and all(r is None for _, r in pen.rows)
    assert [c for c, _ in got] == SG.cells(g)
    # planted: the region holds NY PM off -- its schedule's cells are recorded refused, never replaced by a draw
    pen = _Pen()
    got = SG.enumerate_grid(_space(b_feasible=False), g, pen, resolve=_resolve)
    refused = [r for _, r in pen.rows if r is not None]
    assert len(pen.rows) == g.n and len(refused) == g.n // 2 and len(got) == g.n // 2
    assert all(r[0] == "invalid" and "holds off" in r[1] for r in refused)
    # planted: every NY AM first mark closed -- the space refuses every cell, each recorded once
    pen = _Pen()
    got = SG.enumerate_grid(_space(closed_before=99), g, pen, resolve=_resolve)
    assert len(pen.rows) == g.n and not got and all(r is not None and r[0] == "session" for _, r in pen.rows)


def test_the_ledger_admits_a_declared_stride_only_when_told():
    proto = SS.Protocol("composite", (("2020-01-02", "2023-12-29"),), (1, 2), 0, start_stride=5)
    reread = (3, 4, 5, 6, 7)
    sha = SS.protocol_sha256(proto, reread, ())
    from extended import survey_seeds as SVS

    seed = int(SVS.issue("survey_topstep_tests"))
    with pytest.raises(SS.LedgerRefused, match="a stride is the screen's alone"):
        SS.CellLedger().begin("survey", seed, protocol=proto, reread_seeds=reread, declaration_sha256=sha)
    pen = SS.CellLedger().begin("survey", seed, protocol=proto, reread_seeds=reread, declaration_sha256=sha,
                                strided=True)
    pen.close()
    flat = SS.Protocol("composite", proto.blocks, proto.seeds, 0)
    with pytest.raises(SS.DeclarationMismatch):              # the stride is bound in the protocol's sha256
        SS.CellLedger().begin("survey", seed, protocol=proto, reread_seeds=reread, strided=True,
                              declaration_sha256=SS.protocol_sha256(flat, reread, ()))


# ------------------------------------------------------------------------------------------------ the plateau


def test_the_plateau_on_the_grid():
    g = _check(_grid())
    centre = SG.GridCell(1, 1, 1, 1)
    nb = SG.neighbours(g, centre)
    assert len(nb["tested"]) == 6 and len(nb["beside"]) == 2
    assert all(sum(getattr(c, k) != getattr(centre, k) for k in ("S2", "S1", "S3")) == 1 for c in nb["tested"])
    corner = SG.neighbours(g, SG.GridCell(0, 0, 0, 0))
    assert len(corner["tested"]) == 3 and len(corner["beside"]) == 1
    assert SG.k_tested(g) == SG.K_TESTED_DECLARED == 6 and SG.k_max(g) == 8


def test_k_above_the_declared_refuses(monkeypatch):
    g = _check(_grid())
    monkeypatch.setattr(SG, "K_TESTED_DECLARED", 5)        # planted: a declared k below the grid's
    with pytest.raises(SG.GridRefused, match="tested neighbours"):
        SG.k_tested(g)


def test_the_pilot_sizes_read_the_block():
    b = _block()
    got = SG.pilot_sizes(b)
    assert got["grid_cells"] == b["survey"]["n"] and got["stop_after"] == b["grid"]["stop_after"]
    assert got["deciding_stride"] == b["protocol"]["start_stride"] and got["k_tested"] == 6
    bad = copy.deepcopy(b)
    bad["survey"]["n"] += 1
    with pytest.raises(SG.GridRefused):
        SG.pilot_sizes(bad)

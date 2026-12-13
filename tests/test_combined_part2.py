"""Q-297b part 2 (E-414): the combined survey's items 13, 14, 15 and 18 and the driver's engine side, on synthetic data
only -- never the bar store, never an outcome.

In this process: **item 13** (`combined_reading`: the supply beside a cell, n_req at m = 54 per phase, the recompute's
equality, the read-ledger lines counted last), **item 18** (the realised-risk shares, the best-day counts, the
barrier pair under the election), **the scoring** (`combined_engine.Scorer` on a stand-in rule) and **the reader's
refusals** (`combined_engine.EngineReader` on a stand-in runner: the gate, a declared check and the book refuse the
reading, F1 skips the no-harm floor at the screen, a start from 2024 refuses), the latency probe. In a child
(`tests/combined_part2_child.py`, the vendored tree on its path): item 14 (`matched`), item 15 (`pregate`) and n_req
against F-15's own function (`nreq`). Each with a planted defect caught.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import combined_engine as CE  # noqa: E402
from extended import combined_reading as CR  # noqa: E402
from extended import combined_space as CSP  # noqa: E402
from extended import combined_survey as CV  # noqa: E402
from extended import search_space as SS  # noqa: E402

CHILD = ROOT / "tests" / "combined_part2_child.py"
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


@pytest.fixture(scope="module")
def spec():
    return CV.load_spec(DRAFT.read_bytes())


# ------------------------------------------------------------------------------------------------ item 14, 15 (child)


def test_item14_matched_baselines_in_a_child():
    out = _child("matched")
    assert out["ok"], out["problems"]
    assert set(out["matched"]) == {"p14e", "p16e"}


def test_item15_the_pre_gate_reading_is_keyed_as_the_deciding_baselines_in_a_child():
    out = _child("pregate")
    assert out["ok"], out["problems"]


def test_item13_n_req_equals_f15s_function_in_a_child():
    out = _child("nreq")
    assert out["ok"], out["problems"]
    assert out["values"] == 12                                 # four archetypes x three phases


# ------------------------------------------------------------------------------------------------ item 13


def test_n_req_by_phase_at_m_54():
    z = NormalDist().inv_cdf
    for w in (1.0, 1.5, 3.0):                                  # the formula, written out by hand here
        want = w * (z(1 - 0.025 / 54) + z(0.80)) ** 2 / (0.02 * (1 + w)) ** 2
        assert CR.n_req(54, w) == pytest.approx(want, rel=1e-12)
    arch = {"flat": (1.0, 1.0, 1.0), "table": (1.5, 3.0, 1.0), "wide_eval": (2.0, 3.0, 1.0),
            "flat_open": (1.5, 1.0, 1.0)}
    got = CR.n_req_by_phase(CSP.Cell(2000.0, "table", "off", 1), archetypes=arch)
    assert list(got) == list(CR.PHASES)
    assert got["funded_open"] == CR.n_req(54, 3.0) and got["evaluation"] == CR.n_req(54, 1.5)
    with pytest.raises(CR.ReadingRefused, match="m is the family's"):
        CR.n_req_by_phase(CSP.Cell(2000.0, "table", "off", 1), archetypes=arch, m=48)   # planted: the grid's 48
    with pytest.raises(CR.ReadingRefused):
        CR.n_req(54, 0.0)


def _counts():
    return {"london.0": {"offers": 30, "admitted": 20, "stand_aside": {"below_band": 3, "no_trail": 1},
                         "refused": {"late": 2}},
            "ny_am.0": {"offers": 50, "admitted": 40, "stand_aside": {"above_cap": 2}, "refused": {"late": 1}}}


def test_the_supply_beside():
    out = CR.supply_beside(_counts(), 100)
    t = out["total"]
    assert list(t) == list(CR.SUPPLY_KEYS)
    assert (t["offers"], t["admitted"], t["offers_a_session"]) == (80, 60, 0.6)
    assert t["stand_aside_days"]["below_band"] == 3 and t["stand_aside_days"]["above_cap"] == 2
    assert t["stand_aside_days"]["above_band"] == 0 and t["refused"] == {"late": 3}
    assert t["skipped_busy"] == CR.SKIPPED_BUSY_UNSURFACED                 # never a silent zero
    assert CR.supply_beside(_counts(), 100, skipped_busy=7)["total"]["skipped_busy"] == 7
    assert out["london.0"]["offers_a_session"] == 0.2
    bad = _counts()
    bad["london.0"]["stand_aside"]["a_new_reason"] = 1                     # planted: an undeclared reason
    with pytest.raises(CR.ReadingRefused, match="undeclared"):
        CR.supply_beside(bad, 100)


def test_the_recompute_equality():
    a = {"p14": {"k": np.array([[1.0, 2.0]])}, "p15": {"k": np.array([[3.0, 4.0]])}}
    same = {b: {k: v.copy() for k, v in x.items()} for b, x in a.items()}
    assert CR.recompute_equality(a, same)["equal"]
    for label, mutate in (("value", lambda d: d["p15"]["k"].__setitem__((0, 1), 4.0000001)),
                          ("dtype", lambda d: d["p14"].__setitem__("k", d["p14"]["k"].astype(np.float32))),
                          ("missing", lambda d: d.pop("p15"))):
        b = {x: {k: v.copy() for k, v in y.items()} for x, y in a.items()}
        mutate(b)
        eq = CR.recompute_equality(a, b)
        assert not eq["equal"], label
        with pytest.raises(CR.ReadingRefused, match="differs"):
            CR.check_recompute(eq)


def test_the_read_ledger_lines_are_counted_last(tmp_path):
    led = tmp_path / "read_ledger.jsonl"
    led.write_text('{"a": 1}\n{"a": 2}\n', encoding="utf-8")
    at_commit = CR.ledger_lines(led)
    with led.open("a", encoding="utf-8") as f:
        f.write('{"a": 3}\n')
    early = CR.manifest_beside(supply={}, n_req={}, recompute={"equal": True}, ledger_path=led,
                               ledger_at_commit=at_commit)                   # planted: counted before the last read
    with led.open("a", encoding="utf-8") as f:
        f.write('{"a": 4}\n')
    assert CR.ledger_count_problem(early, led, at_commit) is not None          # one short, as F-15's run 2
    last = CR.manifest_beside(supply={}, n_req={}, recompute={"equal": True}, ledger_path=led,
                              ledger_at_commit=at_commit)
    assert last["read_ledger_lines"] == 2 and CR.ledger_count_problem(last, led, at_commit) is None
    assert "EQUAL" in CR.log_line(last) and "appended: 2" in CR.log_line(last)
    assert "DIFFERS at p16" in CR.log_line({**last, "recompute": {"equal": False, "first_difference": "p16"}})


# ------------------------------------------------------------------------------------------------ item 18


def _row(kind="combine", index=0, day=0, pnl=0.0, ask=1000.0, cap=1000.0, real=1000.0, lane=0, **kw):
    return {"kind": kind, "index": index, "day": day, "pnl": pnl, "contracts": 1, "intended_risk": ask,
            "intended_capped_risk": cap, "realised_risk": real, "lane": lane, **kw}


def test_the_realised_risk_shares():
    rows = [_row(), _row(real=1050.0), _row(cap=600.0, real=600.0), _row(real=500.0), _row(cap=950.0, real=880.0)]
    got = CR.risk_shares(rows)
    assert got["booked"] == 5
    assert (got["share_asked"], got["share_micro_cap"], got["share_room_cut"], got["share_other"]) == \
        (0.4, 0.2, 0.2, 0.2)
    with pytest.raises(CR.ReadingRefused, match="lacks its risks"):
        CR.risk_shares([{"contracts": 1, "realised_risk": 1.0}])
    assert CR.risk_shares([{"contracts": 0}])["booked"] == 0                  # an unbooked row is not a trade


def test_the_best_day_counts_and_target_raises():
    # line = 0.55 x 3000 = 1650; account 0: +1000, +2000 (raise), +1800 (above, no new best), +2500 (raise); a loss
    rows = [_row(day=1, pnl=1000.0), _row(day=2, pnl=2000.0), _row(day=3, pnl=1800.0), _row(day=4, pnl=2500.0),
            _row(day=5, pnl=-900.0), _row(day=1, index=1, pnl=1700.0), _row(day=2, kind="funded", pnl=5000.0)]
    got = CR.best_day_counts(rows, profit_target=3000.0, frac=0.55)
    assert got == {"line": 0.55 * 3000.0, "winning_days": 5, "above_line": 4, "target_raises": 3}
    two = [_row(day=1, pnl=900.0), _row(day=1, pnl=900.0)]                     # one day, two trades: one day's gain
    assert CR.best_day_counts(two, profit_target=3000.0, frac=0.55)["target_raises"] == 1
    with pytest.raises(CR.ReadingRefused):
        CR.best_day_counts(rows, profit_target=3000.0, frac=1.5)


def test_the_barrier_pair_under_the_election():
    rows = [_row(real=1000.0, rr_used=1.5, dll_day_binds=False), _row(real=400.0, rr_used=1.5, dll_day_binds=True)]
    got = CR.barrier_pair(rows)
    assert got == {"booked": 2, "loss_barrier_mean": 700.0, "reward_g_mean": 1050.0, "share_room_set": 0.5}
    with pytest.raises(CR.ReadingRefused, match="dll_day_binds"):
        CR.barrier_pair([_row(rr_used=1.5)])
    run = SimpleNamespace(records=SimpleNamespace(paths=[SimpleNamespace(trades=[dict(r) for r in rows])]))
    rules = SimpleNamespace(profit_target=3000.0, consistency_max_day_frac=0.55)
    pr = CR.best_day_print(run, rules=rules, elected=True)
    assert set(pr) == {"risk", "best_day", "barrier"} and pr["barrier"]["booked"] == 2
    assert "barrier" not in CR.best_day_print(run, rules=rules, elected=False)


# ------------------------------------------------------------------------------------------------ the scoring, reader


class _W:
    """A stand-in rule: the composite per seed the column mean of key `c`, a limit the mean of key `x`."""

    @staticmethod
    def composite_per_seed(values, sl, arm):
        return np.asarray(arm["c"], float).mean(axis=0)

    @staticmethod
    def limit_estimate(values, sl, arm, name):
        return float(np.asarray(arm["x"], float).mean())

    @staticmethod
    def above_floor(c, floor):
        return c > floor


_OBJ = SimpleNamespace(values={}, limits=({"name": "L1", "bound": 0.5, "direction": "<="},), floor=0.0, delta=0.05)


def test_the_scorer():
    sc = CE.Scorer(_W, _OBJ, lambda st: np.ones(len(st)))
    r = sc.reading("a", {"c": np.array([[1.0, 3.0], [1.0, 3.0]]), "x": np.array([[0.2]])}, ("2020-01-02", "2020-01-09"),
                   no_harm=True)
    assert list(r.composite) == [1.0, 3.0] and r.limits == {"L1": (0.2, 0.5, "<=")}
    assert r.floors == {CV.DO_NOTHING: True, CV.NO_HARM: True} and r.refused is None
    assert sc.reading("b", {}, (), refused="gate: x").refused == "gate: x"


class _Runner:
    def __init__(self, starts=("2020-01-02",), arm=None):
        self.starts, self.arm, self.calls = starts, arm, []
        self.world = SimpleNamespace(dates=("2020-01-02",))

    def design_run(self, schedule, protocol):
        from extended import survey as SV

        self.calls.append(protocol)
        return SV.RunOutput(starts=tuple(self.starts), arms={SV.DESIGN_ARM: self.arm}, real_path={},
                            side_source=SV.TRIGGER, positions={}, data={}, seeds=tuple(protocol.seeds),
                            blocks=tuple(protocol.blocks), horizon=0)


def _reader(spec, runner, **kw):
    sc = CE.Scorer(_W, _OBJ, lambda st: np.ones(len(st)))
    base = dict(gate=lambda v: None, gate_keys=("g",), schedule_of=lambda d: {"design": d})
    base.update(kw)
    return CE.EngineReader(runner, spec, sc, base_design={}, **base)


def test_the_reader_refuses_and_reads(spec):
    arm = {"c": np.array([[0.4, 0.6]]), "x": np.array([[0.1]]), "g": np.array([[1.0]])}
    cell = CSP.Cell(2000.0, "table", "off", 1)
    seen = []
    rd = _reader(spec, _Runner(arm=arm), no_harm=lambda out: seen.append(1) or False)
    r = rd.cell(cell, "screen")
    assert r.refused is None and CV.NO_HARM not in r.floors and not seen              # F1: no no-harm at the screen
    r2 = rd.cell(cell, "deciding")
    assert r2.floors[CV.NO_HARM] is False and seen == [1]
    assert tuple(rd.rn.calls[0].seeds) == spec.sizes["screen"][0] and rd.rn.calls[0].starts == (10, 0)
    assert tuple(rd.rn.calls[1].seeds) == spec.sizes["deciding"][0] and rd.rn.calls[1].starts == (5, 0)
    assert _reader(spec, _Runner(arm=arm), gate=lambda v: "pair share").cell(cell, "screen").refused == "pair share"
    assert _reader(spec, _Runner(arm=arm), checks=(lambda o: "M3: 2 entries",)).cell(cell, "screen").refused == \
        "M3: 2 entries"
    with pytest.raises(CV.CombinedRefused, match="sealed"):
        _reader(spec, _Runner(starts=("2024-01-02",), arm=arm)).cell(cell, "screen")
    with pytest.raises(CE.EngineRefused):
        _reader(spec, _Runner(arm=arm), gate=None)
    p = CE.size_protocol(spec, "plateau")
    assert tuple(p.seeds) == tuple(range(16, 32)) and p.starts == (5, 0)


def test_the_latency_probe():
    d = {"london.0.on": SS.ON, "london.0.T1": "p14", "london.0.T4": 5, "ny_am.0.on": SS.ON, "ny_am.0.T1": "rl3",
         "ny_am.0.T4": None, "ny_pm.0.on": SS.OFF, "ny_pm.0.T1": "p14", "ny_pm.0.T4": 5}
    got = CE.latency_probe(d, 3)
    assert got["london.0.T4"] == 3 and got["ny_am.0.T4"] is None and got["ny_pm.0.T4"] == 5
    with pytest.raises(CE.EngineRefused):
        CE.latency_probe({"ny_am.0.on": SS.ON, "ny_am.0.T1": "rl3"}, 3)


def test_item2_the_playbook_lines_in_a_child():
    out = _child("playbook")
    assert out["ok"], out["problems"]


def _pregate_script():
    import importlib.util

    spec_ = importlib.util.spec_from_file_location("_combined_pregate_script", ROOT / "scripts" / "combined_pregate.py")
    mod = importlib.util.module_from_spec(spec_)
    sys.modules[spec_.name] = mod
    spec_.loader.exec_module(mod)
    return mod


def test_item15_the_runs_preflight_refuses(tmp_path):
    S = _pregate_script()
    assert S.preflight(DRAFT, lock=False) == {"holds": True, "problems": []}
    assert not S.preflight(tmp_path / "none.md", lock=False)["holds"]
    raw = DRAFT.read_text(encoding="utf-8")
    bad = tmp_path / "planted.md"                                  # planted: the deciding size at every 10th start
    bad.write_text(raw.replace('"horizon": 0, "start_stride": 5', '"horizon": 0, "start_stride": 10'), encoding="utf-8")
    assert bad.read_text(encoding="utf-8") != raw
    assert not S.preflight(bad, lock=False)["holds"]
    got = S.preflight(DRAFT, lock=True)                            # no run.lock held by this process
    assert not got["holds"] and any("run.lock" in p for p in got["problems"])

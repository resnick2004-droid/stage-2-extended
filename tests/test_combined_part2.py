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
    assert got["share_floor_cut"] == 0.0 and got["share_intention_floor_cut"] == 0.0     # one contract a trade here
    with pytest.raises(CR.ReadingRefused, match="lacks its risks"):
        CR.risk_shares([{"contracts": 1, "realised_risk": 1.0}])
    assert CR.risk_shares([{"contracts": 0}])["booked"] == 0                  # an unbooked row is not a trade


# ---------------------------------------------- Q-298's checkpoint: the realised-risk gate's whole-contract intention


def _trade(ask, rpc, n, cap=None):
    """A booked trade as the engine books it (`size_trade`: whole micros, rounded down): `n` contracts at `rpc`."""
    return {"contracts": n, "intended_risk": float(ask), "intended_capped_risk": float(ask if cap is None else cap),
            "risk_per_contract": float(rpc), "realised_risk": n * float(rpc)}


def _gate_on(units, intention):
    """The combined gate's realised-risk test (`survey_parts`'s own pooled share, start-clustered, and comparison) on
    one unit a start, each unit's ledger counted by `survey_reading.realised_counts` under `intention`."""
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    counts = [RD.realised_counts(u, intention=intention) for u in units]
    share = np.asarray([[1.0 if n == 0 else ok / n] for ok, n in counts])
    booked = np.asarray([[float(n)] for _, n in counts])
    p, se = SP.realised_pooled(*SP.realised_start_counts(share, booked))
    return p, SP.realised_refuses(p, se)


def _checkpoint_units(sizing=1.0):
    """The checkpoint's ledger, synthetic: per start, four combine trades at a $1,000 ask ($45 a micro) and four funded
    after-opening trades at S4_after = $250 ($42 to $60 a micro: 3 to 5 whole micros); `sizing` below one plants a
    sizing defect (the contracts booked at that share of the capped intention's, rounded down)."""
    import math

    out = []
    for i in range(110):
        u = [_trade(1000.0, 45.0, math.floor(sizing * 1000.0 / 45.0)) for _ in range(4)]
        for rpc in (42.0 + i % 3, 47.5 + i % 3, 55.0 + i % 3, 60.0 + i % 3):
            u.append(_trade(250.0, rpc, math.floor(sizing * 250.0 / rpc)))
        out.append([t for t in u if t["contracts"]])
    return out


def test_the_whole_contract_intention_passes_a_250_ask_at_whole_micros():
    """The checkpoint's finding (q298-checkpoint-b): at a $250 ask and $42-60 a micro the booked risk is 3 to 5 whole
    micros, so the allowance-capped form (F-13's) refuses the grid on whole-contract granularity alone; the combined
    survey's whole-contract intention (`intention="whole"`) passes it -- REALISED_TOL, _SHARE, _Z, _ALPHA unchanged."""
    from extended import survey_parts as SP

    units = _checkpoint_units()
    p_cap, refused_cap = _gate_on(units, "capped")
    p_whole, refused_whole = _gate_on(units, "whole")
    assert refused_cap and p_cap < SP.REALISED_SHARE, p_cap                  # the false refusal, reproduced
    assert not refused_whole and p_whole == 1.0, p_whole
    assert (SP.REALISED_TOL, SP.REALISED_SHARE, SP.REALISED_ALPHA) == (0.10, 0.90, 0.05)


def test_a_sizing_defect_below_the_whole_contract_floor_still_refuses():
    """A planted 0.75-headroom sizing defect: contracts below the floor of the capped intention -- refused."""
    p, refused = _gate_on(_checkpoint_units(sizing=0.75), "whole")
    assert refused and p < 0.5, p


def test_a_room_cut_trade_is_still_a_room_cut():
    from extended import survey_reading as RD

    room = _trade(250.0, 42.0, 2)                    # the room left two micros: 84 against the floor's 210
    assert RD.realised_counts([room], intention="whole") == (0, 1)
    got = CR.risk_shares([room])
    assert got["share_room_cut"] == 1.0 and got["share_floor_cut"] == 0.0


def test_the_floor_cut_share_by_hand():
    """Five trades, one a class: asked (4 x $60 = $240 of $250), micro cap ($600 of $1,000, 6 x $100), floor cut
    (5 x $42 = $210 of $250: the floor cut the intention by 16 %, the trade at it), room cut (2 x $42 of $250), other
    ($880 of $950 capped from $1,000, 2 x $440); the intention cut by the floor beyond the tolerance on two (the floor
    cut and the room cut, both at $42 a micro: $210 < 0.9 x $250)."""
    from extended import survey_reading as RD

    rows = [_trade(250.0, 60.0, 4), _trade(1000.0, 100.0, 6, cap=600.0), _trade(250.0, 42.0, 5),
            _trade(250.0, 42.0, 2), _trade(1000.0, 440.0, 2, cap=950.0)]
    got = CR.risk_shares(rows)
    assert got["booked"] == 5
    assert [got[f"share_{k}"] for k in CR.RISK_SHARES] == [0.2] * 5, got
    assert CR.RISK_SHARES == ("asked", "micro_cap", "floor_cut", "room_cut", "other")
    assert got["share_intention_floor_cut"] == 0.4
    assert RD.realised_counts(rows, intention="whole") == (4, 5)          # all but the room cut
    assert RD.realised_counts(rows) == RD.realised_counts(rows, intention="capped") == (3, 5)   # F-13's, unchanged


def test_a_need_scaled_trade_is_set_apart_from_the_gate():
    """E-434: a trade Q-304 #8 scaled down to meet the need at the least target (`need_scaled`, fewer contracts than
    `contracts_asked`) is a declared need cut, not off-intention -- set apart from the gate's within and booked counts
    and from the shares, counted beside; a need-scaled flag on a trade not scaled (contracts equal the ask) refuses.
    The gate's line is unchanged."""
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    rows = [_trade(250.0, 60.0, 4), _trade(1000.0, 100.0, 6, cap=600.0), _trade(250.0, 42.0, 5),
            _trade(250.0, 42.0, 2), _trade(1000.0, 440.0, 2, cap=950.0)]
    scaled = {**_trade(1000.0, 25.0, 5), "need_scaled": True, "contracts_asked": 40}   # 5 of 40: off-intention alone
    assert RD.realised_counts([scaled], intention="whole") == (0, 0)
    assert RD.realised_counts(rows + [scaled], intention="whole") == RD.realised_counts(rows, intention="whole")
    assert RD.realised_counts(rows + [scaled]) == RD.realised_counts(rows)
    assert RD.realised_need_scaled(rows + [scaled]) == 1 and RD.realised_need_scaled(rows) == 0
    got, base = CR.risk_shares(rows + [scaled]), CR.risk_shares(rows)
    assert got["need_scaled"] == 1 and got["share_need_scaled"] == pytest.approx(1 / 6) and base["need_scaled"] == 0
    assert {k: v for k, v in got.items() if "need_scaled" not in k} == {k: v for k, v in base.items()
                                                                       if "need_scaled" not in k}
    # without the flag the same trade is off-intention: what E-434 sets apart
    plain = {k: v for k, v in scaled.items() if k not in ("need_scaled", "contracts_asked")}
    assert RD.realised_counts([plain], intention="whole") == (0, 1)
    # the planted control: a flag on a trade not scaled (contracts equal the ask, or no ask) refuses
    for bad in ({**scaled, "contracts_asked": 5}, {**scaled, "contracts_asked": None}, {**scaled, "contracts_asked": 4}):
        with pytest.raises(RD.ReadingRefused, match="E-434"):
            RD.realised_counts([bad], intention="whole")
        with pytest.raises(CR.ReadingRefused, match="E-434"):
            CR.risk_shares([bad])
    assert not RD.need_scaled({**scaled, "need_scaled": "False"}) and RD.need_scaled({**scaled, "need_scaled": "True"})
    assert (SP.REALISED_TOL, SP.REALISED_SHARE, SP.REALISED_ALPHA) == (0.10, 0.90, 0.05)   # the line unchanged


def test_the_whole_contract_intention_is_the_combined_paths_alone():
    import inspect

    from extended import combined_news as CN
    from extended import survey_reading as RD
    from extended import survey_runner as RN

    assert RD.whole_intention(250.0, 42.0) == 210.0 and RD.whole_intention(250.0, 50.0) == 250.0
    assert RD.whole_intention(30.0, 42.0) == 42.0                             # at least one contract
    assert RD.whole_intention(3 * 0.1, 0.1) == 3 * 0.1                        # a whole count read whole
    with pytest.raises(RD.ReadingRefused):
        RD.realised_counts([{**_trade(250.0, 42.0, 5), "risk_per_contract": None}], intention="whole")
    with pytest.raises(RD.ReadingRefused):
        RD.realised_counts([_trade(250.0, 42.0, 5)], intention="floored")
    assert RD.INTENTIONS == ("capped", "whole")
    assert CE.CombinedRunner.realised_intention == "whole"
    assert getattr(RN.DesignRunner, "realised_intention", "capped") == "capped"   # F-13's runner: its own form
    assert 'intention=getattr(runner, "realised_intention", "capped")' in inspect.getsource(RD.design_output)
    assert 'intention=getattr(runner, "realised_intention", "capped")' in inspect.getsource(CN.flatten_stress)
    assert "intention: str = \"capped\"" in inspect.getsource(RD.design_arm)
    flat = " ".join(DRAFT.read_text(encoding="utf-8").split())
    assert "A17's cut where on, **then floored to whole contracts** at the trade's risk per contract" in flat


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
    def __init__(self, starts=("2020-01-02",), arm=None, news=None):
        self.starts, self.arm, self.calls, self.news = starts, arm, [], news
        self.world = SimpleNamespace(dates=("2020-01-02",))

    def design_run(self, schedule, protocol):
        from extended import survey as SV

        self.calls.append(protocol)
        return SV.RunOutput(starts=tuple(self.starts), arms={SV.DESIGN_ARM: self.arm}, real_path={},
                            side_source=SV.TRIGGER, positions={}, data={}, seeds=tuple(protocol.seeds),
                            blocks=tuple(protocol.blocks), horizon=0, news=self.news)


#: the floor's context for the stand-in runner (another runner id than the Topstep runner's, the reader's default)
_TEST_CTX = CE.news_context("tests:stand-in")


def _reader(spec, runner, **kw):
    sc = CE.Scorer(_W, _OBJ, lambda st: np.ones(len(st)))
    base = dict(gate=lambda v: None, gate_keys=("g",), schedule_of=lambda d: {"design": d}, news_ctx=_TEST_CTX)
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


def test_fix1_readings_state_their_provenance_and_the_rl3_fill_beside(spec, monkeypatch):
    """The red team's m-3 (each reading states its size, seed indices and starts; a run on other starts than its
    size's refuses) and m-6 (the rl3 ticket's fill stated beside the probe's reading)."""
    from extended import combined_probe as CP

    arm = {"c": np.array([[0.4, 0.6]]), "x": np.array([[0.1]]), "g": np.array([[1.0]])}
    cell = CSP.Cell(2000.0, "table", "off", 1)
    rd = _reader(spec, _Runner(arm=arm))
    r = rd.cell(cell, "screen")
    assert (r.size, r.seeds, r.starts) == ("screen", tuple(spec.sizes["screen"][0]), ("2020-01-02",))
    rf = _reader(spec, _Runner(arm=arm), gate=lambda v: "pair share").cell(cell, "deciding")
    assert rf.refused == "pair share" and rf.composite.size == 0       # an engine-shaped refusal, its provenance kept
    assert (rf.size, rf.seeds, rf.starts) == ("deciding", tuple(spec.sizes["deciding"][0]), ("2020-01-02",))
    rd.baseline_arms = lambda size: (("2020-01-02",), {x: arm for x in CV.BASELINES})   # the arms stood in
    b = rd.baselines("screen")
    assert all((x.size, x.seeds, x.starts) == (r.size, r.seeds, r.starts) for x in b.values())
    CV.paired(r, b["p14"])
    with pytest.raises(CV.CombinedRefused, match="m-3"):
        CV.paired(r, rd.cell(cell, "deciding"))
    with pytest.raises(CE.EngineRefused, match="m-3"):                  # planted: the run read another start
        _reader(spec, _Runner(starts=("2020-01-03",), arm=arm)).cell(cell, "screen")
    monkeypatch.setattr(CP, "rl3_probe", lambda d: dict(d))
    pr = rd.probe(cell, "rl3", "screen", None)
    rid = f"{CV.cell_id(cell)}|probe=rl3"
    assert pr.refused is None and rd.beside[rid]["rl3_fill"] == CV.RL3_FILL_BESIDE
    assert "fills at the open" in CV.RL3_FILL_BESIDE and "never void" in CV.RL3_FILL_BESIDE
    rd.base = {"london.0.on": SS.ON, "london.0.T1": "p14", "london.0.T4": 5}
    rd.probe(cell, "L3", "screen", "p14")
    assert "rl3_fill" not in rd.beside[f"{CV.cell_id(cell)}|probe=L3"]


# ------------------------------------------------------------------------------------------------ part 2b


def _report(violations=0, m3=0):
    from extended import combined_news as CN
    from extended import survey_parts as SP

    return {"calendars": list(SP.news_sources()), "checked": 3, "violations": violations,
            "first": [["2020-01-02", 1]] if violations else [], CN.M3_COUNT: m3}


def test_part2b_the_reader_reads_the_major_news_floor_on_every_design_reading(spec):
    from extended import combined_news as CN
    from extended import survey as SV

    arm = {"c": np.array([[0.4, 0.6]]), "x": np.array([[0.1]]), "g": np.array([[1.0]])}
    cell = CSP.Cell(2000.0, "table", "off", 1)
    rd = _reader(spec, _Runner(arm=arm, news=_report(m3=2)))
    assert rd.cell(cell, "screen").refused is None
    assert rd.beside[CV.cell_id(cell)]["news"][CN.M3_COUNT] == 2                  # M3's stand-asides beside
    r = _reader(spec, _Runner(arm=arm, news=_report(violations=1))).cell(cell, "screen")    # planted: a violation
    assert r.refused is not None and "major news" in r.refused
    with pytest.raises(SV.SurveyRefused):                     # the real run's context: a missing report never skips
        _reader(spec, _Runner(arm=arm, news=None), news_ctx=None).cell(cell, "screen")
    assert CE.news_context().spec.parts["runner"]["id"] == SV.TOPSTEP_RUNNER


def test_part2b_item7_m3s_calendar_and_the_floor_at_beas_state(monkeypatch):
    """Item 7, BEA landed (fix round 1, the red team's m-5): M3's calendar runs on the floor's own minutes (BLS, FOMC,
    BEA and Topstep's Tier 1 events, `combined_floor`), the floor's check under the Topstep runner -- the combined
    reader's default context -- reads a report on the declared calendars; at BEA's undeclared state it still refuses
    (survey._news_one), as the pre-gate and the survey would."""
    from extended import combined_floor as CFL
    from extended import survey as SV
    from extended import survey_parts as SP

    assert SP.BEA_DECLARED is True and SP.news_sources() == ("bls", "fomc", "bea")
    m3, cal = CFL.m3_spec(), CFL.floor_calendar()
    assert m3.calendars == ("bea", "bls", "fomc") and m3.minutes == tuple(int(x) for x in cal.minutes)
    assert set(SP.load_news().minutes) < set(m3.minutes) and len(m3.minutes) > 100
    SV.news_check(CE.news_context(), SimpleNamespace(news=_report()))
    SV.news_check_baselines(CE.news_context(), {b: _report() for b in CV.BASELINES}, names=CV.BASELINES)
    with pytest.raises(SV.SurveyRefused, match="calendars"):           # a count on BLS and FOMC alone: a defect
        SV.news_check(CE.news_context(), SimpleNamespace(news={**_report(), "calendars": ["bls", "fomc"]}))
    monkeypatch.setattr(SP, "BEA_DECLARED", False)
    with pytest.raises(SV.SurveyRefused, match="BEA"):
        SV.news_check(CE.news_context(), SimpleNamespace(news=_report()))
    with pytest.raises(SV.SurveyRefused, match="BEA"):
        SV.news_check_baselines(CE.news_context(), {b: _report() for b in CV.BASELINES}, names=CV.BASELINES)
    SV.news_check(_TEST_CTX, SimpleNamespace(news=_report()))          # another runner id reads the same report


def test_part2b_the_runner_holds_the_deciding_rule_and_m3():
    from extended import combined_news as CN
    from extended import combined_seeds as CSS
    from extended import survey_runner as RN
    from extended import walker as WK

    kw = dict(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
              source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": WK.slot(14, 30)}})
    rule, m3 = CN.NewsRule.load(CN.HOLD), CN.M3Spec.load()
    rn = CE.CombinedRunner(news_rule=rule, m3=m3, **kw)
    assert rn.news_rule is rule and rn.m3 is m3
    with pytest.raises(CE.EngineRefused, match="hold"):
        CE.CombinedRunner(news_rule=CN.NewsRule.load(CN.FLATTEN), m3=m3, **kw)
    with pytest.raises(CE.EngineRefused, match="M3"):
        CE.CombinedRunner(news_rule=rule, m3=None, **kw)


def test_part2b_one_list_of_named_keys():
    from extended import combined_baselines as CB
    from extended import combined_news as CN

    assert set(CB.named_keys()) == set(CN.NAMED_KEYS) and len(CB.named_keys()) == len(CN.NAMED_KEYS) == 3
    assert set(CB.NAMED) == set(CV.CONTROL_KEYS)
    reg = {"path": {"max_total_accounts": None, "max_concurrent_combines": 5}, "draws": {"a": 1}}
    sv = CN.with_keys(reg, cap=CN.SHARED_CAP)
    assert CB.named_of(CB.job_diff(reg, sv), election=False) == ({"cap": ["path.max_total_accounts"]}, [])
    seats = {**sv, "path": {**sv["path"], "max_concurrent_combines": 2}}          # planted: a seat count moved
    assert CB.named_of(CB.job_diff(reg, seats), election=False)[1] == ["path.max_concurrent_combines"]


def test_part2b_wiring_in_a_child():
    out = _child("wiring")
    assert out["ok"], out["problems"]
    assert out["design_keys"] == ["m3", "news_rule", "path.max_total_accounts"]


def test_part2b_the_survey_run_script_in_a_child():
    out = _child("runscript")
    assert out["ok"], out["problems"]
    assert out["readings"] == 12 and out["variants"] == 11     # 3 cells (4 readings), a plateau, a probe, 6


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


def _hand_region():
    """A region shaped like the re-run map's on the synthetic S1 reading (`survey_route_world.K_RANGES`)."""
    from extended import combined_base as CBS
    from extended import resolution_range as RES

    sp = CBS.survey_space()
    s2 = sp.dim("S2")
    ws = RES.w_grid(float(s2.lo), float(s2.hi))
    boxes = {sl.session: (float(sp.dim(SS.slot_dim(sl.name, "S1")).lo), float(sp.dim(SS.slot_dim(sl.name, "S1")).hi))
             for sl in sp.slots}
    envs = {s: tuple(lo + f * (hi - lo) for f in (0.6, 0.5, 0.4, 0.3, 0.2)) for s, (lo, hi) in boxes.items()}
    return sp, RES.Region(boxes, tuple(ws), envs)


def test_item15_the_runs_preflight_refuses(tmp_path, monkeypatch):
    import survey_route_world as RW

    from extended import combined_base as CBS
    from extended import survey_parts as SP

    S = _pregate_script()
    got0 = S.preflight(DRAFT, lock=False)                          # fix round 1: no map cited refuses (B-2)
    assert not got0["holds"] and got0["problems"] == ["the base design: no re-run map cited (--map, --map-sha256)"]
    got1 = S.preflight(DRAFT, tmp_path / "none.csv", "0" * 64, lock=False)
    assert not got1["holds"] and len(got1["problems"]) == 1 and "no resolution map" in got1["problems"][0]
    with RW.s1_loaded():
        sp, region = _hand_region()
        monkeypatch.setattr(CBS, "load_region", lambda path, sha: region)
        ok = S.preflight(DRAFT, tmp_path / "map.csv", "0" * 64, lock=False, space=sp)
        assert ok["holds"], ok["problems"]
        assert ok["base_sha256"] == CBS.base_sha256(ok["base"]) and ok["base"]["ny_am.0.T4"] == 5
        raw = DRAFT.read_text(encoding="utf-8")                    # planted: grid.fixed's T4 at 3
        t4 = tmp_path / "t4.md"
        t4.write_text(raw.replace('"T4": 5,', '"T4": 3,', 1), encoding="utf-8")
        assert t4.read_text(encoding="utf-8") != raw
        bad = S.preflight(t4, tmp_path / "map.csv", "0" * 64, lock=False, space=sp)
        assert not bad["holds"] and any("T4" in p for p in bad["problems"])
        monkeypatch.setattr(SP, "BEA_DECLARED", False)            # BEA undeclared still refuses (item 7)
        got = S.preflight(DRAFT, tmp_path / "map.csv", "0" * 64, lock=False, space=sp)
        assert not got["holds"] and any("BEA" in p for p in got["problems"])
    assert not S.preflight(tmp_path / "none.md", lock=False)["holds"]
    raw = DRAFT.read_text(encoding="utf-8")
    bad = tmp_path / "planted.md"                                  # planted: the deciding size at every 10th start
    bad.write_text(raw.replace('"horizon": 0, "start_stride": 5', '"horizon": 0, "start_stride": 10'), encoding="utf-8")
    assert bad.read_text(encoding="utf-8") != raw
    assert not S.preflight(bad, lock=False)["holds"]
    got = S.preflight(DRAFT, lock=True)                            # no run.lock held by this process
    assert not got["holds"] and any("run.lock" in p for p in got["problems"])

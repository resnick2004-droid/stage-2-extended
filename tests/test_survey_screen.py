"""Q-223 (E-294 (3), E-326 (3)): F-13's exact-bound screen (`extended/survey_screen.py`, its calls in
`extended/survey.py` and the gate's table stage in `extended/survey_parts.py`), on synthetic inputs only.

* **each dropping predicate**: its key function on synthetic tables -- a planted failure is refused, a planted near
  miss (a value exactly at the line, one trade in a year) is not; the real gate's table stage refuses only where the
  full gate refuses on every unit carrying the table's values, with the same first reason, whatever the path key
  (a seeded property check, with a positive control: the old key order breaks the reason);
* **the identity**: one declaration run with the savings (`survey.SAVINGS`) and without, on the synthetic survey world
  with a screen-capable runner (`tests/survey_screen_world.py`): the same finalists, candidates, floored cells, ledger
  rows, list and variants, and every reading the saved run takes equal to the reference's (tolerance zero); every
  reading it does not take is a plateau neighbour of a candidate refused gate-first; every design it drops is refused by
  the full gate on every unit (S-I3); the savings counted;
* **S-I1 and S-I2 refuse a planted defect**: a run reading another table, a unit whose table key differs; a runner
  whose baselines move with the design breaks the identity (the shared arms' positive control); the plateau's
  stand-ins never reach a verdict (a planted defect refuses the run).

The randomness is the survey build's tests' role (`survey_seeds`' `survey_topstep_tests`, a `test` key of its own
id); the survey world's seeds are its own small literals.
"""
from __future__ import annotations

import contextlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from extended import survey_screen as SCR

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

import survey_world as W   # noqa: E402  (tests/ is on sys.path under pytest's rootdir)
import survey_screen_world as SW   # noqa: E402

W42, _APPLY = W.load_w42(patch_shas=False)
from extended import survey as SV  # noqa: E402


TEST_ID = 223                                   # this file's `test` key id under the tests' role
SCREEN = {"seeds": [301, 302], "start_stride": 2, "start_offset": 0, "roles": ["survey", "round-1"], "promote": 8}


def rng(replicate: int) -> np.random.Generator:
    from extended import survey_seeds as SVS

    return np.random.default_rng(SVS.seed_key(SVS.issue("survey_topstep_tests"), "test", test=TEST_ID,
                                              replicate=int(replicate)))


# ------------------------------------------------------------------------------------------------ the key functions


def test_supply_counts_the_fewest_trades_in_a_search_year():
    years = ("2020", "2021", "2022", "2023")
    d = ["2020-03-02", "2021-05-04", "2022-01-03", "2023-12-29", "2023-06-01"]
    assert SCR.supply_key(d, years) == 1                       # a near miss: one trade in each of three years
    assert SCR.supply_key(d[1:], years) == 0                   # 2020 has none: the gate's supply <= 0
    assert SCR.supply_key([], years) == 0
    with pytest.raises(SCR.ScreenRefused):
        SCR.supply_key(d, ())


def test_unresolved_reads_the_worst_of_overall_and_every_year():
    years = ("2020", "2021")
    d = ["2020-01-02"] * 10 + ["2021-01-04"] * 10
    flat = [False] * 10 + [True] + [False] * 9
    assert SCR.unresolved_key(d, flat, years) == pytest.approx(0.1)        # 2021's share, not the overall 0.05
    assert SCR.unresolved_key(d, [False] * 20, years) == 0.0
    assert SCR.unresolved_key([], [], years) == 0.0
    with pytest.raises(SCR.ScreenRefused):
        SCR.unresolved_key(d, flat[:3], years)


def test_the_stop_band_counts_stops_outside_both_edges_inside():
    assert SCR.stop_band_key([10, 20, 30], 10, 30) == 0                     # the edges are inside
    assert SCR.stop_band_key([9, 20, 31], 10, 30) == 2
    with pytest.raises(SCR.ScreenRefused):
        SCR.stop_band_key([10], 30, 10)


def test_the_pair_share_is_the_worst_resting_components():
    comp = ["a", "a", "a", "a", "b", "b"]
    rest = [True, True, True, True, False, False]
    amb = [True, False, False, False, True, True]                           # b is a market component: not read
    assert SCR.pair_share_key(comp, rest, amb) == 0.25
    assert SCR.pair_share_key(comp, [False] * 6, amb) == 0.0
    with pytest.raises(SCR.ScreenRefused):
        SCR.pair_share_key(comp, rest, amb[:2])


def _route_table(rows):
    """A route table's columns the keys read (`survey_route.RouteTrades`: each row live at its own w only)."""
    from types import SimpleNamespace

    t = pd.DataFrame({"date": [r["date"] for r in rows], "flat": [r["kind"] == "f" for r in rows],
                      "o_1.5": [r["kind"] if r["w"] == 1.5 else np.nan for r in rows],
                      "o_2": [r["kind"] if r["w"] == 2.0 else np.nan for r in rows]})
    a = pd.DataFrame({"date": [r["date"] for r in rows], "rr": [r["w"] for r in rows],
                      "stop_ticks": [r["stop"] for r in rows], "component": [r["comp"] for r in rows],
                      "resting": [r["resting"] for r in rows]})
    return SimpleNamespace(trades=t, aux=a)


def test_the_route_table_keys_read_each_trade_at_its_own_w():
    rows = [{"date": "2020-02-03", "kind": "t", "w": 1.5, "stop": 40, "comp": "ny_am.0", "resting": True},
            {"date": "2020-02-04", "kind": "a", "w": 1.5, "stop": 40, "comp": "ny_am.0", "resting": True},
            {"date": "2021-02-03", "kind": "f", "w": 2.0, "stop": 60, "comp": "london.0", "resting": False},
            {"date": "2021-02-04", "kind": "s", "w": 2.0, "stop": 300, "comp": "london.0", "resting": False}]
    got = SCR.route_table_keys(_route_table(rows), years=("2020", "2021"), band=(20, 200))
    assert got == {"supply": 2, "unresolved_share": 0.5, "stop_band": 1, "pair_share": 0.5}
    got = SCR.route_table_keys(_route_table(rows), years=("2020", "2021", "2022"), band=(20, 400))
    assert got["supply"] == 0 and got["stop_band"] == 0
    empty = _route_table([])
    assert SCR.route_table_keys(empty, years=("2020",), band=(1, 2)) == \
        {"supply": 0, "unresolved_share": 0.0, "stop_band": 0, "pair_share": 0.0}
    assert len(SCR.table_hash(_route_table(rows))) == 64
    assert SCR.table_hash(_route_table(rows)) != SCR.table_hash(_route_table(rows[:3]))


def test_search_years_and_the_report_view():
    assert SCR.search_years((("2020-01-02", "2021-12-31"), ("2022-01-03", "2023-12-29"))) == \
        ("2020", "2021", "2022", "2023")
    rep = SCR.TableReport({"supply": 2, "stop_band": 0}, (("2020-01-02", "2023-12-29"),), "0" * 64)
    v = SCR.table_view(rep, ("supply",))
    assert set(v) == {"supply"} and v["supply"].tolist() == [2.0]
    with pytest.raises(SCR.ScreenRefused):
        SCR.table_view(rep, ("pair_share",))
    arm = {"supply": np.full((3, 2), 2.0), "stop_band": np.zeros((3, 2))}
    assert SCR.table_problems(rep, arm, ("supply", "stop_band")) == []
    arm["supply"][1, 1] = 1.0
    assert SCR.table_problems(rep, arm, ("supply",)) == ["supply: 1 of 6 units differ from the table's 2"]


def test_first_refused_stops_at_the_first_refused_neighbour():
    seen = []

    def refusal(nb):
        seen.append(nb["i"])
        return "no" if nb["i"] in (2, 4) else None

    assert SCR.first_refused([{"i": i} for i in range(6)], refusal) == (2, "no")
    assert seen == [0, 1, 2]                                     # nothing gated past the first refusal
    assert SCR.first_refused([{"i": 0}, {"i": 1}], refusal) is None


def test_lazy_arms_run_once_on_first_read_and_are_checked_then():
    calls, checked = [], []
    lazy = SCR.LazyArms(SCR.Deferred(lambda: calls.append(1) or {"a": {"k": np.ones((2, 2))}}),
                        lambda v: checked.append(sorted(v)))
    assert not lazy.computed and calls == []                    # never read: never run
    assert set(lazy) == {"a"} and lazy["a"]["k"].shape == (2, 2) and len(lazy) == 1
    assert lazy.computed and calls == [1] and checked == [["a"]]

    def bad(v):
        raise SCR.ScreenRefused("planted")

    with pytest.raises(SCR.ScreenRefused, match="planted"):
        SCR.LazyArms(SCR.Deferred(lambda: {"a": {}}), bad)["a"]
    with pytest.raises(SCR.ScreenRefused):
        SCR.Deferred(None)


def test_the_baseline_cache_runs_once_a_protocol_read_only():
    from types import SimpleNamespace

    runs = []

    def run(p):
        runs.append(p.seeds)
        return ("2020-01-02",), {"p14": {"k": np.zeros((1, len(p.seeds)))}}

    c, st = SCR.BaselineCache(), SCR.ScreenStats()
    p1 = SimpleNamespace(seeds=(1, 2), starts=(1, 0), blocks=(("2020-01-02", "2023-12-29"),), horizon=0)
    p2 = SimpleNamespace(seeds=(1, 2), starts=(2, 0), blocks=p1.blocks, horizon=0)
    a = c.get(p1, run, st)
    b = c.get(SimpleNamespace(**{**vars(p1), "measure": "other"}), run, st)
    c.get(p2, run, st)
    assert a is b and runs == [(1, 2), (1, 2)] and st.baseline_runs == 2 and st.baseline_reused == 1
    with pytest.raises(ValueError):
        a[1]["p14"]["k"][0, 0] = 1.0                           # shared: read-only


# ------------------------------------------------------------------------------------------------ the real gate


def _gate():
    from extended import survey_parts as SP

    return SP, SP.make_gate(pair_cap=0.05)


def test_the_real_gates_table_stage_refuses_only_where_every_unit_is_refused():
    """The exactness proof, checked: on random table values (one a design) broadcast over the units with any per-unit
    realised risk, `gate.table` refusing implies the full gate refusing with the same reason, and `gate.table` passing
    leaves the full gate to the path key alone. Values exactly at each line are near misses: never refused."""
    SP, g = _gate()
    assert tuple(g.table_keys) == SP.TABLE_KEYS == SCR.TABLE_KEYS and set(SP.TABLE_KEYS) | set(SP.PATH_KEYS) == \
        set(SP.GATE_KEYS)
    line, r = float(g.line), rng(0)
    n_ref = 0
    for _ in range(400):
        t = {"supply": float(r.integers(0, 3)), "unresolved_share": float(r.choice([0.0, line, line + 1e-6, 0.5])),
             "stop_band": float(r.integers(0, 2) * r.integers(0, 2)),
             "pair_share": float(r.choice([0.0, 0.05, 0.05 + 1e-6]))}
        why = g.table({k: np.array([v]) for k, v in t.items()})
        units = {k: np.full((6, 4), v) for k, v in t.items()}
        # Q-246 (B-1): each unit's share and booked count (the gate pools them)
        units["realised_risk"] = np.repeat(r.choice([0.5, SP.REALISED_SHARE, 0.99], size=(6, 1)), 4, axis=1)
        units["realised_booked"] = np.full((6, 4), 100.0)
        full = g(units)
        if why:
            n_ref += 1
            assert full == why
        else:
            assert full is None or full.startswith("realised_risk")
    assert 50 < n_ref < 350
    assert g.table({"supply": np.array([1.0]), "unresolved_share": np.array([line]), "stop_band": np.array([0.0]),
                    "pair_share": np.array([0.05])}) is None           # every value at its line: a near miss
    with pytest.raises(SP.PartsRefused, match="reads exactly"):
        g.table({k: np.array([1.0]) for k in SP.GATE_KEYS})


def test_the_old_key_order_would_break_the_first_reason():
    """A positive control for the reason's identity: a gate checking the path key before a table key gives another
    first reason than its table stage on a design failing both."""
    SP, g = _gate()
    units = {"supply": np.full((2, 2), 1.0), "unresolved_share": np.zeros((2, 2)), "stop_band": np.ones((2, 2)),
             "pair_share": np.zeros((2, 2)), "realised_risk": np.full((2, 2), 0.5),
             "realised_booked": np.full((2, 2), 10.0)}

    def old(view):                                              # the pre-Q-223 order: realised risk third
        x = {k: np.asarray(v, float) for k, v in view.items()}
        if (x["realised_risk"] < SP.REALISED_SHARE).any():
            return "realised_risk"
        return g(view)

    table = g.table({k: units[k][:1, 0] for k in SP.TABLE_KEYS})
    assert table.startswith("stop_band") and g(units) == table and old(units) != table


# ------------------------------------------------------------------------------------------------ the survey


@pytest.fixture(scope="module", autouse=True)
def _survey_world_w42_shas():
    with W.world_w42_shas():
        yield


@pytest.fixture(scope="module")
def eng():
    E = SV.Engine.default()
    E.check()
    return E


@pytest.fixture(scope="module")
def root(tmp_path_factory):
    r = tmp_path_factory.mktemp("screen_root")
    return dict(W.w42_root(r, 0.0, 0.0), root=r)


@contextlib.contextmanager
def at(root: Path):
    old = SV.ROOT
    SV.ROOT = root
    try:
        yield
    finally:
        SV.ROOT = old


def writer(df, name, *, script, seed, parameters, results_dir, **kw):
    d = Path(results_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.csv"
    p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    m = d / f"{name}.csv.manifest.json"
    m.write_text(json.dumps({"script": script, "seed": seed, "parameters": parameters, **kw}, sort_keys=True,
                            default=str), encoding="utf-8")
    return p, m


def variants(rows, results_dir):
    p = Path(results_dir) / "variants.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    return p


def declare(eng, tmp: Path, parts) -> Path:
    block = SV.declare_parts(parts, eng)
    pr, fi = W.SPEC["protocol"], W.SPEC["finalists"]
    p = eng.SS.Protocol(pr["measure"], tuple(tuple(b) for b in pr["blocks"]), tuple(pr["seeds"]), pr["horizon"])
    sc = eng.SS.Screen(SCREEN["seeds"], SCREEN["start_stride"], SCREEN["start_offset"], SCREEN["roles"],
                       SCREEN["promote"])
    psha = eng.SS.protocol_sha256(p, tuple(fi["reread_seeds"]), tuple(lim.name for lim in W42.LIMITS), screen=sc)
    s = W.spec(block, protocol_sha256=psha, code_sha256=SV.objective_code_sha(), screen=SCREEN)
    (tmp / "decl").mkdir(parents=True, exist_ok=True)
    decl = tmp / "decl" / "F-99_decl.md"
    decl.write_bytes(W.declaration(s).encode("utf-8"))
    return decl


def run(eng, root, decl: Path, out: Path, *, savings: bool, monkeypatch):
    monkeypatch.setattr(SV, "SAVINGS", savings)
    W.CALLS.clear()
    SW.LOG.clear()
    with at(root["root"]):
        got = SV.run_survey(decl, results_dir=out, name="F-99_survey", pin_fixture=SV.fixture_pin(decl), engine=eng,
                            writer=writer, variants_writer=variants)
    return got, list(SW.LOG), list(W.CALLS)


def _strip(x):
    return json.loads(json.dumps(x, sort_keys=True, default=str))


def _reads(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df["role"] = df["role"].str.replace("(memo)", "", regex=False)
    return df


@pytest.fixture(scope="module")
def pair(eng, root, tmp_path_factory):
    """One declaration, run with the savings and without (the identity's two arms)."""
    mp = pytest.MonkeyPatch()
    try:
        tmp = tmp_path_factory.mktemp("screen_pair")
        decl = declare(eng, tmp, SW.parts_of("plateau"))
        ref = run(eng, root, decl, tmp / "ref", savings=False, monkeypatch=mp)
        sav = run(eng, root, decl, tmp / "sav", savings=True, monkeypatch=mp)
    finally:
        mp.undo()
    return {"ref": ref, "sav": sav, "tmp": tmp}


def test_the_identity_the_saved_screen_gives_the_same_survivors_and_readings(pair, eng):
    (ref, _, _), (sav, _, _) = pair["ref"], pair["sav"]
    assert ref.finalists, "the world gives no finalist: the identity would be vacuous"
    assert _strip(sav.finalists) == _strip(ref.finalists)
    assert _strip(sav.candidates) == _strip(ref.candidates)
    assert _strip(sav.floored) == _strip(ref.floored)
    assert [_strip(eng.SS.thaw(r)) for r in sav.ledger.rows] == [_strip(eng.SS.thaw(r)) for r in ref.ledger.rows]
    assert sav.counts == ref.counts
    for f in ("list_path", "candidates_path", "variants_path"):
        assert Path(getattr(sav, f)).read_bytes() == Path(getattr(ref, f)).read_bytes(), f
    assert sav.list_sha256 == ref.list_sha256 and sav.token == ref.token


def test_every_reading_the_saved_screen_takes_is_the_references(pair):
    """Tolerance zero: each saved reading row (its role, design, measure, value, se, per-seed values, refusal) is a
    reference row; every reference row the saved run lacks is a plateau neighbour of a candidate refused gate-first."""
    (ref, _, _), (sav, _, _) = pair["ref"], pair["sav"]
    cols = ["role", "id", "measure", "value", "se", "per_seed", "refused", "design"]
    r, s = _reads(ref.readings_path)[cols], _reads(sav.readings_path)[cols]
    rk = r.apply(lambda x: tuple(x), axis=1).value_counts()
    sk = s.apply(lambda x: tuple(x), axis=1).value_counts()
    extra = [k for k, n in sk.items() if rk.get(k, 0) < n]
    assert extra == [], f"saved readings the reference lacks: {extra[:3]}"
    missing = [k for k, n in rk.items() if sk.get(k, 0) < n]
    assert all(k[0].startswith("plateau") for k in missing), [k[:3] for k in missing if not k[0].startswith("plateau")]
    gated = {g["candidate"] for g in sav.screen["plateau_gate_first"]}
    assert bool(missing) == bool(gated)


def test_every_design_the_screen_drops_fails_the_full_gate_on_every_unit(pair, eng):
    """S-I3 on the fixtures: each dropped design, run in full by the reference call, is refused by the gate on every
    unit, with the table's value on every unit; and no design of the near band is dropped."""
    (_, _, _), (sav, _, _) = pair["ref"], pair["sav"]
    dropped = sav.screen["dropped"]
    assert dropped, "the world drops nothing: S-I3 would be vacuous"
    ledger = {r["id"]: dict(r["design"]) for r in sav.ledger.rows}
    run_ = SW.make_runner("plateau")
    gate = SW.make_gate()
    protocol = eng.SS.Protocol("composite", tuple(tuple(b) for b in W.SPEC["protocol"]["blocks"]),
                               tuple(W.SPEC["protocol"]["seeds"]), 0)
    for d in dropped:
        design = ledger[d["id"]]
        assert SW.supply_of(design) < SW.FLOOR
        out = run_(("toy-schedule", json.dumps(design, sort_keys=True)), protocol)
        assert SW.unit_refused(gate, out.arms[SV.DESIGN_ARM])
        assert d["reason"] == gate({"supply": out.arms[SV.DESIGN_ARM]["supply"]})
    near = [i for i, dz in ledger.items() if "k" in dz and SW.supply_of(dz) == SW.FLOOR]
    assert near, "the world has no near miss"
    assert not {d["id"] for d in dropped} & set(near)
    read = set(_reads(sav.readings_path).query("refused == ''")["id"])
    assert read & set(near), "no near-miss design was read"


def test_the_savings_counted(pair):
    """The worktree measurement: design runs, units and plateau reads avoided (printed for the hand-back)."""
    (ref, rlog, rcalls), (sav, slog, scalls) = pair["ref"], pair["sav"]
    units = lambda log, kinds: sum(n for k, _, n in log if k in kinds)  # noqa: E731
    ru, su = units(rlog, {"call"}), units(slog, {"design", "baselines", "real"})
    st = sav.screen
    print("\nQ-223 savings:", json.dumps({
        "reference": {"design_runs": len(rcalls), "units": ru},
        "saved": {"design_runs": len(scalls), "units": su, "dropped": len(st["dropped"]),
                  "plateau_gate_first": len(st["plateau_gate_first"]), "stand_ins": st["stand_ins"],
                  "baseline_runs": st["baseline_runs"], "baseline_reused": st["baseline_reused"],
                  "real_deferred": st["real_deferred"], "real_computed": st["real_computed"]},
        "avoided": {"design_runs": len(rcalls) - len(scalls), "units": ru - su}}, sort_keys=True))
    assert len(scalls) < len(rcalls) and su < ru
    assert st["real_computed"] < st["real_deferred"] and st["baseline_reused"] > st["baseline_runs"]
    assert len(rcalls) - len(scalls) >= len(st["dropped"]) + st["stand_ins"]


# ------------------------------------------------------------------------------------------------ the refusals


@pytest.mark.parametrize("defect,match", [("hash", "S-I1"), ("unit", "S-I2")])
def test_a_planted_table_defect_refuses_the_run(eng, root, tmp_path, monkeypatch, defect, match):
    decl = declare(eng, tmp_path, SW.parts_of("plateau", defect=defect))
    with pytest.raises(SV.SurveyRefused, match=match):
        run(eng, root, decl, tmp_path / "out", savings=True, monkeypatch=monkeypatch)


def test_baselines_that_move_with_the_design_break_the_identity(eng, root, tmp_path, monkeypatch):
    """The shared arms' positive control: a runner whose baselines move with the design reads otherwise when they are
    shared, and the identity's comparison sees it."""
    decl = declare(eng, tmp_path, SW.parts_of("plateau", defect="baseline"))
    ref = run(eng, root, decl, tmp_path / "ref", savings=False, monkeypatch=monkeypatch)[0]
    sav = run(eng, root, decl, tmp_path / "sav", savings=True, monkeypatch=monkeypatch)[0]
    a, b = _reads(ref.readings_path), _reads(sav.readings_path)
    base = lambda df: df[df["role"].str.endswith(":baseline")]["value"].tolist()  # noqa: E731
    assert base(a) != base(b)


def test_a_gate_without_a_table_stage_takes_no_saving_1(eng, root, tmp_path, monkeypatch):
    decl = declare(eng, tmp_path, SW.parts_of("plateau", table=False))
    out = run(eng, root, decl, tmp_path / "out", savings=True, monkeypatch=monkeypatch)[0]
    assert out.screen["dropped"] == [] and out.screen["table_reports"] == 0
    assert out.screen["real_deferred"] > 0                      # saving 3 still taken


def test_a_stand_in_never_reaches_a_plateau_verdict(eng, root, tmp_path, monkeypatch):
    """A planted defect: inside a plateau gated first, the refused neighbour read as if it passed (its table refusal
    and its full gate skipped); the check then goes on past the stand-ins, and the run refuses (Q-223's guards: a
    neighbour past the gated one, or a verdict returned) -- never a verdict built on a stand-in."""
    real_refusal, real_screen = SV.table_refusal, SV.screen
    state = {"in": False, "fired": 0}

    def gate_first(ctx, finalist, rule):
        got = orig_gf(ctx, finalist, rule)
        state["in"] = got is not None
        state["fired"] += got is not None
        return got

    def refusal(ctx, design, protocol):
        if state["in"] and protocol.seeds == ctx.ledger.reread.seeds:
            return None
        return real_refusal(ctx, design, protocol)

    def screen(ctx, out):
        if not state["in"]:
            real_screen(ctx, out)

    orig_gf = SV.plateau_gate_first
    monkeypatch.setattr(SV, "plateau_gate_first", gate_first)
    monkeypatch.setattr(SV, "table_refusal", refusal)
    monkeypatch.setattr(SV, "screen", screen)
    decl = declare(eng, tmp_path, SW.parts_of("plateau"))
    with pytest.raises(SV.SurveyRefused, match="Q-223"):
        run(eng, root, decl, tmp_path / "out", savings=True, monkeypatch=monkeypatch)
    assert state["fired"] >= 1


# ------------------------------------------------------------------------------------------------ the real-bar part


def _identity_module():
    import importlib.util

    root = Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location("screen_identity_light", root / "identity" / "screen_identity.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_real_bar_identitys_verdict_and_unit_check_can_fail():
    ID = _identity_module()
    assert ID.taken_in_table([{"historical_day": 3, "trade_index": 1}], {(13, 1)}, start=10) == []
    assert ID.taken_in_table([{"historical_day": 3, "trade_index": 2}], {(13, 1)}, start=10) == [(13, 2)]
    ok = [{"s_i1": True, "dropped": True, "s_i3": True}, {"s_i1": True, "dropped": False, "s_i3": None}]
    assert ID.verdict(ok) == {"holds": True, "why": []}
    for bad, word in (([{**ok[0], "s_i1": False}, ok[1]], "S-I1"), ([{**ok[0], "s_i3": False}, ok[1]], "S-I3"),
                      ([ok[1]], "vacuous"), ([ok[0]], "near miss")):
        v = ID.verdict(bad)
        assert not v["holds"] and any(word in w for w in v["why"]), (bad, v)


def test_the_real_bar_identity_on_synthetic_bars():
    """`identity/screen_identity.py`'s comparisons in a child (the vendored tree on its path) on the toy world: the
    screen's table is the runner's (S-I1); a band one tick inside the widest stop drops the design and every unit of
    the full route takes only the table's trades (S-I3); the band at the table's own extremes counts no stop outside
    (the near miss); a planted screen route breaks S-I1."""
    import subprocess
    import sys

    root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, str(root / "tests" / "survey_screen_child.py"), "si3"], cwd=root,
                       capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    assert out["ok"], out["problems"]
    assert out["fired"]["dropped"] and out["fired"]["s_i3"] is True and out["fired"]["units"] > 0
    assert out["fired"]["keys"]["stop_band"] > 0 and out["near"]["keys"]["stop_band"] == 0
    assert out["near"]["s_i1"] and out["fired"]["s_i1"] and out["planted_s_i1"] is False


def test_the_screen_identitys_space_is_the_draft_blocks_and_refuses_while_the_map_is_not_cited():
    """The Q-264 red team's m-4: `SPACE_PARAMS` is exactly the draft block's `parts.space.params` (the resolution map
    and the stop reference cited), so the identity draws from the declared, bounded space; with the placeholders the
    space refuses before any design is drawn; once cited (E-357), the cites are raw sha256 and a synthetic S1 does not build
    on the real map."""
    import sys

    root = Path(__file__).resolve().parent.parent
    if str(root / "scripts") not in sys.path:
        sys.path.insert(0, str(root / "scripts"))
    import f13_pilot as FP

    from extended import survey_parts as SP

    ID = _identity_module()
    assert ID.SPACE_PARAMS == FP.block()["parts"]["space"]["params"]
    assert {"resolution", "stops"} <= set(ID.SPACE_PARAMS)
    import re

    import survey_route_world as RW

    uncited = [k for k in ("resolution", "stops") if str(ID.SPACE_PARAMS[k]["sha256"]).startswith("<")]
    if uncited:                                           # before the map's clean run (E-357): refused uncited
        with RW.s1_loaded():
            with pytest.raises(SP.PartsRefused, match="not cited"):
                SP.make_space(**ID.SPACE_PARAMS)
    else:                                                 # cited (E-357): both raw sha256, the real files' build
        # is held by test_f13_pilot's preflight test on the real S1; the synthetic S1 here must not build on them
        assert all(re.fullmatch(r"[0-9a-f]{64}", ID.SPACE_PARAMS[k]["sha256"]) for k in ("resolution", "stops"))
        with RW.s1_loaded():
            with pytest.raises(SP.PartsRefused):
                SP.make_space(**ID.SPACE_PARAMS)

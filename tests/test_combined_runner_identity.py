"""Q-297b item 16: the B-I1 to B-I3 runner (`identity/combined_baseline_runner_identity.py`) on synthetic data, and
`survey_reading.baseline_arm`'s B-I3 door. Each identity has a planted difference that fails it and a control that
holds; the start set's refusals come before any comparison. Nothing here reads a bar or a result file but the
registered constants, the search calendar and W42-R2's manifest (hashes and dates only) in the pre-flight test."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "identity")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import combined_baseline_runner_identity as IDN  # noqa: E402

from extended import h4_audit as HA  # noqa: E402
from extended import search_cut as SC  # noqa: E402


# ------------------------------------------------------------------------------------------------ the declared pieces


def test_the_declared_size_keys_and_tolerance_are_the_drafts():
    """Every 10th start from offset 0, every H4 seed index, the search block, horizon 0; every `wave42_r2.REQUIRED`
    key classed (net_month_12 among them), the dollar keys at a millionth of a dollar; the draft names each."""
    from extended import survey_reading as RD
    from extended import wave42_r2 as W2

    p = IDN.protocol()
    assert (p.start_stride, p.start_offset, p.horizon) == (10, 0, 0)
    assert p.seeds == tuple(range(HA.H4_J)) and p.blocks == (tuple(RD.SEARCH_BLOCK),)
    cls = IDN.key_classes(IDN.required_keys())
    assert set(cls) == set(W2.REQUIRED) and cls["net_month_12"] == "dollar"
    assert IDN.DOLLAR_KEYS | IDN.EXACT_KEYS == set(W2.REQUIRED) and not IDN.DOLLAR_KEYS & IDN.EXACT_KEYS
    assert IDN.DOLLAR_TOL == 1e-6 and IDN.ARM == "off"
    text = (ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md").read_text(encoding="utf-8")
    flat = " ".join(text.split())
    for s in ("every 10th search-year start (offset 0)", "a dollar key within a millionth of a dollar",
              "(the role `h4b_coins`, used only as H4 registers it)", HA.H4_REG_CONSTANTS_SHA256,
              "B-I3 runs at the registered keys, M3 and the election off"):
        assert s in flat, s


def test_an_unclassed_key_refuses():
    with pytest.raises(IDN.IdentityRefused, match="neither"):
        IDN.key_classes(IDN.required_keys() + ("new_key",))
    with pytest.raises(IDN.IdentityRefused, match="net_month_12"):
        IDN.key_classes(("net_month_1",))


def test_a_held_out_date_refuses():
    IDN.refuse_held_out(["2020-01-02", SC.LAST_DAY.isoformat()], "x")
    with pytest.raises(IDN.IdentityRefused, match="held-out"):
        IDN.refuse_held_out(["2023-12-29", "2024-01-02"], "x")
    with pytest.raises(IDN.IdentityRefused, match="held-out"):
        IDN.refuse_held_out(["2026-07-17"], "x")


# ------------------------------------------------------------------------------------------------ B-I1, B-I2


def _table(n=6):
    return pd.DataFrame({"date": [f"2021-03-0{1 + i % 5}" for i in range(n)], "entry_t": [600.0 + i for i in range(n)],
                         "decision_slot_minutes": [590 + i for i in range(n)], "side": ["long", "short"] * (n // 2),
                         "S": [100] * n, "g_1": [0.5 * i for i in range(n)]})


def test_b_i1_holds_on_the_registered_subhash_and_fails_on_a_planted_change():
    t = _table()
    reg = {"p14": {"search_trades": len(t), "search_trades_sha256": SC.trades_subhash(t)}}
    assert IDN.b_i1("p14", SC.trades_subhash(t), len(t), reg)["holds"] is True
    moved = t.copy()
    moved.loc[2, "entry_t"] = moved.loc[2, "entry_t"] + 1.0              # one time moved
    r = IDN.b_i1("p14", SC.trades_subhash(moved), len(moved), reg)
    assert r["holds"] is False and r["subhash_equal"] is False and r["count_equal"] is True
    fewer = t.iloc[1:]
    r = IDN.b_i1("p14", SC.trades_subhash(fewer), len(fewer), reg)
    assert r["holds"] is False and r["count_equal"] is False
    with pytest.raises(IDN.IdentityRefused):
        IDN.b_i1("naive_coin", "x", 1, reg)
    late = t.copy()
    late.loc[0, "date"] = "2024-01-02"
    with pytest.raises(SC.LateRow):
        SC.trades_subhash(late)


def test_b_i2_reads_h4s_i5_report_strictly():
    reg = {"p16": {"search_trades": 10}}
    ok = {"identity": "I-5", "holds": True, "differing": 0, "tolerance": 0.0, "compared": 10}
    assert IDN.b_i2(ok, reg)["holds"] is True
    for plant in ({"holds": False, "differing": 1}, {"differing": 1}, {"compared": 9}, {"tolerance": 1e-9},
                  {"identity": "I-4"}):
        assert IDN.b_i2({**ok, **plant}, reg)["holds"] is False, plant


def test_the_schedule_precondition_reads_h4bs_manifest():
    from types import SimpleNamespace

    b = SimpleNamespace(trades_sha256="a" * 64, meta={"kept_trades_sha256": "b" * 64})
    man = {"parameters": {"schedules_sha256": "a" * 64, "kept_schedule_sha256": "b" * 64}}
    assert IDN.schedule_problems(b, man) == []
    assert IDN.schedule_problems(b, {"parameters": {"schedules_sha256": "a" * 64, "kept_schedule_sha256": None}}) == []
    assert len(IDN.schedule_problems(b, {"parameters": {"schedules_sha256": "c" * 64}})) == 1
    assert len(IDN.schedule_problems(b, {"parameters": {"schedules_sha256": "a" * 64,
                                                        "kept_schedule_sha256": "c" * 64}})) == 1


def test_the_verdict_needs_every_identity():
    lines = [{"identity": "B-I1", "baseline": b, "holds": True} for b in IDN.SCHEDULED]
    lines += [{"identity": "B-I2", "baseline": "naive_coin", "holds": True}]
    lines += [{"identity": "B-I3", "baseline": b, "holds": True} for b in IDN.BASELINES]
    assert IDN.verdict(lines)["verdict"] == "HOLDS"
    assert IDN.verdict(lines[:-1])["verdict"] == "FAILS"
    assert IDN.verdict(lines[:-1] + [{"identity": "B-I3", "baseline": "p16", "holds": False,
                                      "refused": "x"}])["verdict"] == "REFUSED"


# ------------------------------------------------------------------------------------------------ the units files


def _units(tmp: Path, name="p14", sha_record=None):
    res = tmp / "results"
    res.mkdir(parents=True, exist_ok=True)
    p = res / IDN.UNITS_NAME.format(baseline=name)
    p.write_text("arm,start_idx,start,seed\noff,0,2020-01-02,0\n", encoding="utf-8")
    sha = IDN.sha256_file(p)
    Path(f"{p}.manifest.json").write_text(json.dumps({"sha256": sha}), encoding="utf-8")
    return p, sha


def test_a_units_file_is_read_only_at_its_manifest_and_w42s_record(tmp_path):
    p, sha = _units(tmp_path)
    got, _man = IDN.units_manifest(tmp_path, "p14", {"p14": sha})
    assert got == p
    with pytest.raises(IDN.IdentityRefused, match="W42-R2 recorded"):
        IDN.units_manifest(tmp_path, "p14", {"p14": "0" * 64})
    p.write_text("arm,start_idx,start,seed\noff,0,2020-01-02,1\n", encoding="utf-8")
    with pytest.raises(IDN.IdentityRefused, match="manifest's sha256"):
        IDN.units_manifest(tmp_path, "p14", {"p14": sha})
    with pytest.raises(IDN.IdentityRefused, match="both required"):
        IDN.units_manifest(tmp_path, "p15", {"p15": sha})


def test_the_preflight_refuses_without_the_supplied_units_files():
    """In this tree the units files are not supplied (they are H4-B's clean runs' outputs): the pre-flight reads the
    registered constants, the search calendar and W42-R2's record, then refuses on the first missing units file."""
    pf = IDN.preflight(ROOT)
    assert pf["holds"] is False and pf.get("constants") == "registered sha256"
    assert pf["sessions"] > 0 and pf["starts"] == -(-pf["sessions"] // IDN.STRIDE) and pf["seeds"] == HA.H4_J
    assert any("h4_units_p14.csv" in w and "both required" in w for w in pf["why"]), pf["why"]


def test_no_seed_literal_and_the_coin_is_h4bs():
    from extended import three_way_seeds as S

    src = (ROOT / "identity" / "combined_baseline_runner_identity.py").read_text(encoding="utf-8")
    for v in S.H4_ROLES.values():
        assert str(v) not in src
    seed, part = IDN.h4b_coin("h4b_coins", False)
    assert seed.role == "h4b_coins" and part == S.PARTS["H4-B"]
    assert IDN.h4b_coin("h4b_coins", True) is None and IDN.h4b_coin("combined_coins", False) is None


def test_the_registered_job_is_built_as_the_surveys_world_builds_it():
    """`registered_job` is `survey_reading.load_world`'s own line (held equal, so the two cannot drift)."""
    world = (ROOT / "extended" / "survey_reading.py").read_text(encoding="utf-8")
    assert ("jobs[b] = BaselineJob(b, tuple(str(d) for d in bd.dates), list(bd.blocks), dict(bd.args), "
            "dict(bd.facts))") in world
    mine = (ROOT / "identity" / "combined_baseline_runner_identity.py").read_text(encoding="utf-8")
    assert ("RD.BaselineJob(bd.name, tuple(str(d) for d in bd.dates), list(bd.blocks), dict(bd.args), "
            "dict(bd.facts))") in mine
    assert "h4.build_bundle(baseline, last_day=SC.LAST_DAY.isoformat(), root=root)" in mine


# ------------------------------------------------------------------------------------------------ the toy world's race


def _child(section: str) -> dict:
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "combined_runner_identity_child.py"), section], cwd=ROOT,
                       capture_output=True, text=True, timeout=1500, env=env)
    lines = [x for x in r.stdout.splitlines() if x.startswith("{")]
    assert lines, f"no output: {r.stdout[-2000:]} {r.stderr[-4000:]}"
    out = json.loads(lines[-1])
    assert r.returncode == 0 and out.get("ok"), out
    return out


def test_b_i3_reproduces_h4bs_way_and_each_plant_fails():
    """B-I3 on the toy world (its own process): the runner's arm at `VENDORED_D318` reproduces H4-B's way (the
    baseline mode's race called directly, H4's per-unit function) on every compared cell; an exact key one count off,
    a dollar key two millionths off and a blank for a number each fail at their unit; a dollar key off by less than
    the tolerance holds; a missing start, a moved date, a missing or repeated seed index, a held-out date and another
    offset each refuse before any comparison."""
    out = _child("bi3")
    assert out["control"]["holds"] is True and out["control"]["cells"] == out["starts"] * out["seeds"] * out["keys"]


def test_baseline_arms_b_i3_door():
    """`survey_reading.baseline_arm`: `VENDORED_D318` only under H4-B's role (the tests' on a synthetic world), H4-B's
    role only at it, only on a registered job with the election, the news rule, M3 and A17 off."""
    _child("door")


# ------------------------------------------------------------------------------------------------ the B-I3 parse fix


def _stored(x):
    """A value as H4-B's merge stored it: `repr` read back by pandas' default parser (built here apart from
    `merge_parse`, so the check is not the code's own output)."""
    import io

    import numpy as np

    v = np.asarray(x, dtype=float).ravel()
    text = "u,v,w\n" + "".join(f"a,{'' if np.isnan(a) else repr(float(a))},b\n" for a in v)    # a row among columns
    return pd.read_csv(io.StringIO(text))["v"].to_numpy(dtype=float).reshape(np.asarray(x).shape)


def test_the_merge_parse_reads_repr_449_over_126_as_h4bs_merge_stored_it():
    """The diagnosis's reference cell: `repr(449/126)` comes back as 3.563492063492064 (the exact quotient is
    3.5634920634920637) -- the parse moves it; a blank stays a blank, a whole number and the shape are kept; the
    run's check holds on it and refuses a parser that reads it otherwise."""
    import numpy as np

    got = IDN.merge_parse(np.array([449 / 126]))
    assert got[0] == 3.563492063492064 and got[0] != 449 / 126
    assert IDN.MERGE_PARSE_REFERENCE == (449, 126, 3.563492063492064)
    m = IDN.merge_parse(np.array([[np.nan, 3.0], [12.0, 7 / 12], [np.nan, np.nan]]))    # a blank first and last
    assert m.shape == (3, 2) and np.isnan(m[0, 0]) and m[0, 1] == 3.0 and m[1, 0] == 12.0 and np.isnan(m[2]).all()
    assert m[1, 1] == _stored(np.array([7 / 12]))[0]
    IDN.check_merge_parse()
    real = IDN.merge_parse
    try:
        IDN.merge_parse = lambda a: np.asarray(a, dtype=float)       # planted: a correctly rounded parser
        with pytest.raises(IDN.IdentityRefused, match="does not reproduce"):
            IDN.check_merge_parse()
    finally:
        IDN.merge_parse = real
    assert IDN.MERGE_PARSED == IDN.EXACT_KEYS and not IDN.MERGE_PARSED & IDN.DOLLAR_KEYS


def test_b_i3_holds_on_the_stored_parse_and_a_genuine_unit_still_fails():
    """Every k/126 for k in 0..1008 and m/12 for m in 0..12 as the runner computes them (exact) against the stored
    values (the merge's parse): exactly compared, the bare runner's ratio values differ (the q297b-bi failure
    reproduced: the control that the fix is what passes; `taken_mean`, and `share_months_positive` at the m the parse
    moves -- 1 and 2 -- never the whole-number key), the parsed ones hold; then one stored cell at (k + 1)/126 and one at
    (m + 1)/12 -- a genuine one-unit difference -- each still differs, at its unit; a dollar key is never parsed."""
    import numpy as np

    k = np.arange(0, 1008).reshape(63, 16)
    m = (np.arange(63 * 16) % 13).reshape(63, 16)
    exact = {"taken_mean": k / 126, "share_months_positive": m / 12, "orders_max": k.astype(float),
             "net_month_12": k * 0.37}
    classes = {"taken_mean": "exact", "share_months_positive": "exact", "orders_max": "exact", "net_month_12": "dollar"}
    want = {key: (_stored(v) if classes[key] == "exact" else v.copy()) for key, v in exact.items()}
    starts, seeds = list(range(63)), list(range(16))
    bare = IDN.compare(exact, want, classes, starts, seeds)
    assert not bare["holds"] and set(bare["differing"]) == {"taken_mean", "share_months_positive"}, bare
    assert bare["differing"]["share_months_positive"] == int(np.isin(m, (1, 2)).sum())   # the m the parse moves
    parsed = IDN.merge_parsed(exact, classes)
    assert parsed["net_month_12"] is exact["net_month_12"]
    ok = IDN.compare(parsed, want, classes, starts, seeds)
    assert ok["holds"] and ok["cells"] == 4 * 63 * 16, ok
    for key, d, (r, c) in (("taken_mean", 126, (5, 3)), ("share_months_positive", 12, (7, 2))):
        w2 = {kk: v.copy() for kk, v in want.items()}
        n = (k if key == "taken_mean" else m)[r, c]
        w2[key][r, c] = _stored(np.array([(n + 1) / d]))[0]               # planted: one unit off
        bad = IDN.compare(IDN.merge_parsed(exact, classes), w2, classes, starts, seeds)
        assert not bad["holds"] and bad["differing"] == {key: 1} and bad["first_differing"][key] == [r, c], bad

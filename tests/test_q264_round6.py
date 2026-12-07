"""Q-264 round 6: the red team's fix check of round 5 (n-1 to n-4), on synthetic data only.

* **n-1**: `results/f13_stop_reference.csv` and `results/f13_resolution_map.csv`, each with its manifest, are
  git-ignored beside `results/s1_range.csv` (E-245: licensed derivatives, supplied to a run, never committed); the
  text says "a licensed derivative", not only "no price level".
* **n-3**: `plateau.steppable` on the five-slot synthetic space under a resolution region whose every feasible k span
  is below one plateau step: S1 is `ALL_REFUSED` for every on slot of every drawn candidate (one step up refused by the
  space under `resolution`, one step down outside the static box); under a wide region (the positive control) S1 is
  steppable for some candidate; the pilot's preflight reports each candidate's steppable levers; the verdict's
  `steppable` is `per_lever`'s levers.
* **n-4**: the map and the stop reference must be one clean run's (`resolution_range.check_one_run`; `make_space`
  refuses otherwise, the positive control building the space); the survey's runner holds the stop reference equal to
  every world it takes (a changed day refuses, the world's own file holds); the draft's runner part cites the same
  file as the space part.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import json
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT / "tests"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from extended import plateau as PL  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_parts as SP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_route_world as RW  # noqa: E402
import test_resolved_draw as TD  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: reads a records file (the draft, .gitignore)

def _pilot():
    spec = importlib.util.spec_from_file_location("f13_pilot_round6", ROOT / "scripts" / "f13_pilot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PI = _pilot()


@pytest.fixture(scope="module")
def world():
    b = RW.bars()
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    kw = RW.build_kw(hist, cal)
    trail = SR.trailing(hist, day_kinds=kw["day_kinds"], cal=cal)
    return {"hist": hist, "cal": cal, "kinds": kw["day_kinds"], "trail": trail,
            "ref": RES.StopReference(hist.days, trail)}


def _written(tmp_path, frame, name, script=RES.SCRIPT):
    from extended import results as XR

    paths = XR.write_result(frame, name, script=script, seed=None, require_seed=False, parameters={"task": "test"},
                            results_dir=tmp_path, exploratory=False, variant_count=1, description="a test's file")
    return Path(paths[0])


def _stamp(path: Path, *, commit=None, run=None) -> None:
    mp = Path(str(path) + ".manifest.json")
    m = json.loads(mp.read_text(encoding="utf-8"))
    if commit is not None:
        m["git_commit"] = commit
    if run is not None:
        m["provenance"] = dict(m.get("provenance") or {}, clean_run={"name": run})
    mp.write_text(json.dumps(m), encoding="utf-8")


# ------------------------------------------------------------------------------------------------ n-1


def test_n1_the_stop_reference_and_the_map_are_git_ignored_licensed_derivatives():
    lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    files = ["results/f13_stop_reference.csv", "results/f13_resolution_map.csv"]
    for f in files:
        assert f in lines and f + ".manifest.json" in lines, f
    assert lines.index("results/s1_range.csv") < lines.index(files[0])          # beside s1_range's, E-245
    for f in files + [f + ".manifest.json" for f in files]:
        r = subprocess.run(["git", "check-ignore", "-q", f], cwd=ROOT)
        assert r.returncode == 0, f"{f} is not ignored"
    r = subprocess.run(["git", "check-ignore", "-q", "results/f13_pilot_cost.csv"], cwd=ROOT)
    assert r.returncode == 1                                                    # the control: not every result
    draft = (ROOT / "prereg" / "DRAFT_F-13_topstep_survey.md").read_text(encoding="utf-8")
    assert "no price level), and the space part's" not in draft
    assert "no price level, but a licensed derivative on E-245's rule" in draft
    assert "derivative (E-245): kept local, git-ignored" in (ROOT / "scripts" / "f13_resolution_map.py").read_text(encoding="utf-8")
    assert "licensed" in (ROOT / "extended" / "resolution_range.py").read_text(encoding="utf-8").split(
        "**Round 5 (the lead's ruling)")[1][:800]


# ------------------------------------------------------------------------------------------------ n-3


def _narrow_region(sp: SS.Space, frac: float = 0.5 / SP.PLATEAU_DIVISIONS) -> RES.Region:
    """Every session's feasible k span below one plateau step (`frac` of its box) at every w, one session off."""
    r = TD.hand_region(sp)
    envs = {}
    for sess, env in r.envelopes.items():
        lo, hi = r.boxes[sess]
        envs[sess] = tuple(None if e is None else lo + frac * (hi - lo) * (1.0 - 0.1 * i) for i, e in enumerate(env))
    return dataclasses.replace(r, envelopes=envs)


def _rule(sp):
    b = PI.block()
    return SP.plateau_rule(b["plateau"]["rule"], sp, len(b["plateau"]["seeds"]))


def _draw(sp, n=48):
    import screen_identity as SI  # noqa: F401  (identity/ on the path below)

    return list(SI.sample_designs(sp, n, int(TD.SEED)))


@pytest.fixture(scope="module")
def spaces(world):
    sys.path.insert(0, str(ROOT / "identity"))
    sp = TD.five_slot_space()
    return {"sp": sp, "narrow": RES.resolved_space(sp, _narrow_region(sp), world["ref"]),
            "wide": RES.resolved_space(sp, TD.hand_region(sp), world["ref"])}


def test_n3_the_declared_steps_are_a_sixteenth_of_the_static_range(spaces):
    st = SP.plateau_steps(spaces["narrow"])
    for d in spaces["narrow"].dims:
        if d.kind == SS.CAT:
            assert st[d.name] == PL.CELLS
        elif d.kind == SS.INT:
            assert st[d.name] == (d.step or 1)
        else:
            assert st[d.name] == pytest.approx((float(d.hi) - float(d.lo)) / 16.0)
    s1 = [d for d in spaces["narrow"].dims if d.name.endswith(".S1")]
    assert s1 and all((d.lo, d.hi) == (spaces["sp"].dim(d.name).lo, spaces["sp"].dim(d.name).hi) for d in s1)
    assert st == SP.plateau_steps(spaces["wide"])                                 # the region never changes a step


def test_n3_s1_is_all_refused_for_every_candidate_under_a_narrow_region(spaces):
    nar = spaces["narrow"]
    rule = _rule(nar)
    cands = _draw(nar)
    rep = SP.steppable_report(nar, cands, rule)
    assert len(rep) == len(cands) and [r["candidate"] for r in rep] == list(range(len(cands)))
    on_slots = 0
    for d, r in zip(cands, rep):
        assert r["design_id"] == SS.design_id(d)
        for sl in nar.slots:
            name = SS.slot_dim(sl.name, "S1")
            if d.get(SS.slot_dim(sl.name, "on")) == SS.ON:
                on_slots += 1
                assert r["unsteppable"].get(name) == PL.ALL_REFUSED, (name, r)
                assert name not in r["steppable"]
        assert r["steppable"], r                                     # other levers still steppable
    assert on_slots > len(cands)                                     # not vacuous: many on slots read
    # the refusal is the region's: one step up refused under `resolution`, one step down outside the box
    d = next(x for x in cands if x.get("ny_am.0.on") == SS.ON)
    nbs, outside, _ = PL.neighbours(nar, d, rule)
    up = [nb for nb, moved, lv in nbs if lv == ("ny_am.0.S1",)]
    assert all(nar.check(nb) is not None and nar.check(nb)[0] == RES.REFUSAL_CLASS for nb in up)
    assert any(o.startswith("ny_am.0.S1") for o in outside) or len(up) == 2


def test_n3_the_positive_control_a_wide_region_leaves_s1_steppable(spaces):
    wide = spaces["wide"]
    rep = SP.steppable_report(wide, _draw(wide), _rule(wide))
    assert any(n.endswith(".S1") for r in rep for n in r["steppable"])


def test_n3_steppable_is_the_checks_own_partition_by_the_space():
    """`plateau.steppable` takes every admitted neighbour as read and live: a lever with no admitted neighbour is
    `ALL_REFUSED`, one with no step generated `NO_STEP` -- `lever_reads`' reasons on the same rows."""
    stepped = ["a", "b", "c"]
    per, why = PL.lever_reads(stepped, ["c"], [("a",), ("b",)], [{"levers": ["a"], "inert": False}])
    assert per == {"a": 1} and why == {"b": PL.ALL_REFUSED}


def test_n3_the_verdicts_steppable_is_per_levers_levers():
    v = PL.PlateauVerdict(True, "", "f", 0.0, 0.0, "", "", (), {}, "", {}, 0.0, 0.0, "", 0, 0, 0.0,
                          per_lever={"S2": 2, "S3": 1}, unsteppable=["ny_am.0.S1"],
                          unsteppable_why={"ny_am.0.S1": PL.ALL_REFUSED})
    assert v.steppable == ["S2", "S3"]


def test_n3_the_pilots_preflight_reports_each_candidates_steppable_levers(spaces, monkeypatch, tmp_path):
    import extended
    from extended import survey_runner as RN

    folder = tmp_path / "results_elsewhere"                           # Q-276 (r-1): a pilot result committed in place
    folder.mkdir()                                                    # never meets the pre-flight's refusal here
    monkeypatch.setattr(extended, "RESULTS_DIR", folder)

    nar = spaces["narrow"]
    cands = _draw(nar, 12)
    monkeypatch.setattr(SP, "make_space", lambda **k: nar)
    monkeypatch.setattr(SP, "make_gate", lambda **k: None)
    monkeypatch.setattr(SP, "make_schedule", lambda **k: None)
    monkeypatch.setattr(SP, "make_runner", lambda **k: None)
    monkeypatch.setattr(RN, "design_job", lambda *a, **k: None)
    monkeypatch.setattr(SP, "route_space", lambda *a, **k: None)
    monkeypatch.setattr(PI, "designs", lambda space, seed, n: cands)
    monkeypatch.setattr(PI, "INPUTS", ())
    with RW.s1_loaded():                                              # S1 stood in, as the preflight requires it
        pf = PI.preflight()
    assert pf["holds"], pf["why"]
    assert [r["design_id"] for r in pf["steppable"]] == [SS.design_id(d) for d in cands]
    assert all(r["unsteppable"].get(SS.slot_dim(sl.name, "S1")) == PL.ALL_REFUSED
               for d, r in zip(cands, pf["steppable"]) for sl in nar.slots
               if d.get(SS.slot_dim(sl.name, "on")) == SS.ON)
    monkeypatch.setattr(SP, "steppable_report", lambda *a, **k: (_ for _ in ()).throw(ValueError("planted")))
    with RW.s1_loaded():
        bad = PI.preflight()                                          # a failure of the report refuses the preflight
    assert not bad["holds"] and any("steppable" in w for w in bad["why"])


# ------------------------------------------------------------------------------------------------ n-4


def test_n4_the_map_and_the_stop_reference_are_one_clean_runs(world, tmp_path):
    stops = _written(tmp_path, world["ref"].frame(), "f13_stop_reference")
    mp = _written(tmp_path, world["ref"].frame().head(3), "f13_resolution_map")
    with pytest.raises(RES.RangeRefused, match="one clean run"):                 # a test's write is no clean run
        RES.check_one_run(mp, stops)
    _stamp(stops, commit="a" * 40, run="q264-resolution-map")
    _stamp(mp, commit="a" * 40, run="q264-resolution-map")
    assert RES.check_one_run(mp, stops) == ("a" * 40, "q264-resolution-map")    # the positive control
    _stamp(stops, run="another-run")
    with pytest.raises(RES.RangeRefused, match="one clean run"):
        RES.check_one_run(mp, stops)
    _stamp(stops, commit="b" * 40, run="q264-resolution-map")
    with pytest.raises(RES.RangeRefused, match="one clean run"):
        RES.check_one_run(mp, stops)
    with pytest.raises(RES.RangeRefused, match="no manifest"):
        RES.check_one_run(tmp_path / "absent.csv", stops)


def test_n4_make_space_refuses_a_map_and_a_stop_reference_of_two_runs(world, tmp_path, monkeypatch):
    sp = TD.five_slot_space()
    region = TD.hand_region(sp)
    stops = _written(tmp_path, world["ref"].frame(), "f13_stop_reference")
    mp = _written(tmp_path, world["ref"].frame().head(3), "f13_resolution_map")
    monkeypatch.setattr(RES, "load_map", lambda *a, **k: region)
    monkeypatch.setattr(SP, "load_stops", lambda cite: world["ref"])
    kw = dict(slots=TD.SLOTS5, sources=TD.SOURCES5, held=SP.HELD, design_wide=["S2"],
              resolution={"result": str(mp), "sha256": "0" * 64}, stops={"result": str(stops), "sha256": "0" * 64})
    _stamp(stops, commit="a" * 40, run="q264-resolution-map")
    _stamp(mp, commit="a" * 40, run="q264-resolution-map")
    with RW.s1_loaded():
        got = SP.make_space(**kw)                                                  # the positive control
        assert any(c.name.endswith("resolution") for c in got.constraints)
        _stamp(stops, commit="c" * 40)
        with pytest.raises(SP.PartsRefused, match="one clean run"):
            SP.make_space(**kw)


def _runner_world(world, trail=None):
    return types.SimpleNamespace(hist=world["hist"], day_kinds=world["kinds"], cal=world["cal"])


def test_n4_the_survey_runner_holds_the_stop_reference_to_every_world(world, monkeypatch):
    from extended import survey_reading as RD
    from extended import survey_runner as RN
    from extended import walker as W

    monkeypatch.setattr(RD, "check_world", lambda w, role: None)
    kw = dict(coin_role="survey_topstep_coins", side_rules=RN.SIDE_RULES,
              source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    rn = SP.make_runner(**kw, stops=world["ref"])
    rn.world = _runner_world(world)                                              # the positive control: it holds
    assert rn._world is not None
    t2 = {k: v.copy() for k, v in world["trail"].items()}
    i = int(np.flatnonzero(np.isfinite(t2["ny"]))[0])
    t2["ny"][i] += 0.25
    other = RES.StopReference(world["hist"].days, t2)
    rn2 = SP.make_runner(**kw, stops=other)
    with pytest.raises(RN.RunnerRefused, match="round 5|stop reference"):
        rn2.world = _runner_world(world)
    assert rn2._world is None                                                    # refused before it is taken
    with pytest.raises(RN.RunnerRefused, match="not cited"):
        SP.make_runner(**kw, stops={"result": RES.STOPS_RESULT, "sha256": "<...> the map's clean run"})
    plain = SP.make_runner(**kw)                                                 # no cite: no identity, as before
    plain.world = _runner_world(world)


def test_n4_the_drafts_runner_part_cites_the_space_parts_stop_reference():
    b = PI.block()
    assert b["parts"]["runner"]["params"]["stops"] == b["parts"]["space"]["params"]["stops"]
    assert "f13_stop_reference.csv" in b["parts"]["runner"]["data"]

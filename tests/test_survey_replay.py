"""Q-234 (E-315): the survey's replay through RD-03's path (`extended/survey_replay.py`), A10 and A12 acting inside
it. Refusing, before any use: with every lever off it equals `three_way_baseline.replay` path for path on the same
units and seeds, every record field compared (the child's `identity`), and each of its mutants fails that identity;
with each lever on alone its counters move on a synthetic case built to trigger it and stay zero on one built not to;
RD-03's crossing rule refuses A10 with A12. The engine runs in a child process (the vendored tree on its path).
"""
from __future__ import annotations

import inspect
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from extended import levers_path as LP
from extended import survey_replay as SRP

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)

ROOT = Path(__file__).resolve().parent.parent
CHILD = ROOT / "tests" / "survey_replay_child.py"


def _child(arg: str) -> dict:
    r = subprocess.run([sys.executable, str(CHILD), arg], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert (r.returncode == 0) == bool(out["ok"]), r.stderr[-1500:]
    return out


def test_every_lever_off_equals_the_baseline_mode_path_for_path():
    out = _child("identity")
    assert out["ok"] and out["n_diffs"] == 0 and out["logged_trades"] > 0 and out["published"] == 3
    assert out["restored"] and out["lever_counts_zero"]


def test_each_mutant_of_the_replay_fails_the_identity():
    out = _child("identity-mutants")
    assert out["ok"] and len(out["mutants"]) == 4
    # E-323 m2-8: each killed by the identity's own path comparison, never by a crash
    assert all(v["killed"] and v["n_diffs"] > 0 and v["error"] is None for v in out["mutants"].values()), out
    assert out["control"] == {"n_diffs": 0, "error": None}           # the replay itself: no difference


def test_each_lever_on_alone_moves_its_counters_and_stays_zero_when_not_triggered():
    out = _child("levers")
    assert out["ok"] and out["crossing_refused"]
    for name in ("house_stop", "house_zero", "back2funded"):
        assert out[name]["triggering"] > 0 and out[name]["quiet"] == 0, (name, out[name])


def test_the_levers_are_the_designs():
    off = SRP.levers_of({"A10": "replace", "A12": 0})
    assert off.off and off.counters and off.expiry == "none"
    assert SRP.levers_of({"A10": "house_stop", "A12": 0}).house == "stop"
    assert SRP.levers_of({"A10": "house_zero", "A12": 0}).house == "zero"
    b2f = SRP.levers_of({"A10": "replace", "A12": 2})
    from extended import levers_terms as LT
    days = LT.reactivation_window_days()
    assert (b2f.reactivations, b2f.reactivation_fee, b2f.reactivation_window_days,
            b2f.reactivation_window_sessions) == (2, LT.reactivation_fee(), days, LT.sessions_for_days(days))
    for bad in ({"A10": "house_stop", "A12": 1}, {"A10": "other", "A12": 0}, {"A10": "replace", "A12": -1},
                {"A10": "replace", "A12": True}):
        with pytest.raises(SRP.ReplayRefused):
            SRP.levers_of(bad)
    with pytest.raises(SRP.ReplayRefused, match="A9"):
        SRP.levers_of({"A10": "replace", "A12": 0}, a9="exp_30")


def _edit(fn: str, old: str, new: str):
    src = textwrap.dedent(inspect.getsource(getattr(SRP, fn)))
    assert src.count(old) == 1, (fn, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SRP.__file__, "exec"), SRP.__dict__,
         ns)
    return ns[fn]


@pytest.mark.parametrize("old,new,design,check", [
    ('kw: dict[str, Any] = {"house": HOUSE[house],', 'kw: dict[str, Any] = {"house": "off",',
     {"A10": "house_stop", "A12": 0}, lambda lv: lv.house == "stop"),
    ("        kw.update(reactivations=int(n),", "        kw.update(reactivations=0,",
     {"A10": "replace", "A12": 1}, lambda lv: lv.reactivations == 1),
], ids=["house-ignored", "reactivations-ignored"])
def test_a_mutant_lever_map_fails(old, new, design, check):
    assert check(SRP.levers_of(design))
    try:
        got = _edit("levers_of", old, new)(design)
    except (SRP.ReplayRefused, LP.LeverRefused):
        return                                                       # refused: killed
    assert not check(got)


def test_the_replay_refuses_without_levers_and_a_reactivation_without_dates():
    with pytest.raises(SRP.ReplayRefused, match="takes the design's levers"):
        SRP.replay([], {}, 1, levers=None, min_rpc=SRP.VENDORED_D318)
    with pytest.raises(SRP.ReplayRefused, match="needs its dates"):
        SRP.replay([], {"seed": 1, "draws": {}}, 1, levers=SRP.levers_of({"A10": "replace", "A12": 1}),
                   min_rpc=SRP.VENDORED_D318,
                   outcome="vendored")


def test_the_vendored_offered_cache_source_is_pinned_and_a_change_refuses(monkeypatch):
    """E-321's ruling on the causal threshold: the source of the cache's construction and hand-over
    (`SharedDayDraws.__init__`, `draw_for`) and of the draw taking and reading it (`TierSizedDraw.__init__`,
    `_min_offered_rpc`) equals its pin; a planted change to the hand-over line trips it, and the fill then refuses."""
    import inspect

    assert SRP.cache_source_problems() == []
    assert set(SRP.CACHE_SOURCES_SHA256) == {"SharedDayDraws.__init__", "SharedDayDraws.draw_for",
                                              "TierSizedDraw.__init__", "TierSizedDraw._min_offered_rpc",
                                              "SharedDayDraws.factories", "SharedDayDraws.lockstep_kwargs",
                                              "TierSizedDraw.out_of_room", "TierSizedDraw.set_risk"}

    def planted(fn):
        src = inspect.getsource(fn)
        old = "offered_cache=self._offered[g]"
        return src.replace(old, "offered_cache={}") if old in src else src

    bad = SRP.cache_source_problems(planted)
    assert len(bad) == 1 and bad[0].startswith("SharedDayDraws.draw_for")
    monkeypatch.setattr(SRP, "cache_source_problems", lambda source=None: bad)
    with pytest.raises(SRP.ReplayRefused, match="source changed"):
        SRP.causal_offered(object(), (1.5,), 22.5)

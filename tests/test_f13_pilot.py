"""Q-247 item 1: F-13's runtime pilot (`scripts/f13_pilot.py`), light -- never its measurement on the bars (the lead's
heavy run). On synthetic runners and a manual clock only:

* **the timers** are exclusive (a nested part's seconds its own, never its caller's), restore every attribute they
  replace, and **every part they name exists in the code** (a renamed function would leave a part silently at zero);
* **the sizes** come from the draft's survey-spec block, the seed indices the coin role's declared ranges;
* **the projection** is section 6's T = c U / w by phase, its arithmetic checked on known costs;
* **the measurement's order**: the first candidate passing the table gate is the declared design, every earlier one's
  table timed and its reason kept and printed, none of `PILOT_DESIGNS_MAX` passing refuses with the reasons counted,
  none read past the cap (Q-263 (5)); the m-2 check after every timed call, its peak beside (f-6); the record's
  pickle naming only classes a fresh interpreter imports (f-5, a by-path and an unimportable module its positive
  controls); the record's bytes with and without positions;
* **the pre-flight** refuses cheaply where S1 is not supplied (this tree), and holds where it is -- cheaply read as
  no world loaded and no bar authorised, and its own CPU seconds (Q-273 (6)), a mutant loading the world caught;
* **Q-273**: the plateau's term without the real path (1) and on the counted reads a candidate (4), the plateau
  counts hand-checked on the toy space (4), the current memory beside the peak, the steady memory and the staggered
  worker count with its transient refusal (3);
* **Q-275** (the Q-273 re-read's minors): n-1 every pre-flight test reads its own empty results folder
  (`_results_elsewhere`), and a pilot result committed in place breaks none of them (the redirect dropped: killed);
  n-2 one route-space build a slot set on the holding pre-flight (the cache dropped: killed); n-3 each call's in-call
  peak commit sampled during the call (no sampler: the spike missed); n-4 the plan line and the help's re-read
  multiplier; n-5 the survey's own world load in T's world term and 1 + k_max on the no-count path; n-6 the closed
  list of the result's rows and the screen run's bytes only.
"""
from __future__ import annotations

import ast
import dataclasses
import importlib.util
import inspect
import json
import os
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))      # the tests' helpers (`survey_route_world`, the toys)


def _load():
    spec = importlib.util.spec_from_file_location("f13_pilot_under_test", ROOT / "scripts" / "f13_pilot.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


PI = _load()
#: f-5's fresh interpreter reads this folder too: the synthetic runner's classes live in this test module
FRESH = (str(Path(__file__).resolve().parent),)


class Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


def test_the_timers_are_exclusive_and_restored():
    clk = Clock()
    ns = types.SimpleNamespace()

    def inner():
        clk.t += 2.0

    def outer():
        clk.t += 1.0
        ns.inner()
        clk.t += 3.0

    ns.inner, ns.outer = inner, outer
    tm = PI.Timers(clock=clk)
    tm.wrap(ns, "inner", "draw")
    tm.wrap(ns, "outer", "walk")
    _, rows = PI.timed_call(tm, lambda: (ns.outer(), setattr(clk, "t", clk.t + 0.5)), label="world", units=10, seeds=2,
                            starts=5, peak=lambda: 123.0)             # Q-276 (r-4): a label on the closed list
    got = {r["metric"]: r["value"] for r in rows}
    assert got["wall_s"] == 6.5 and got["draw_s"] == 2.0 and got["walk_s"] == 4.0 and got["other_s"] == 0.5
    assert got["per_unit_s"] == 0.65 and got["peak_mb"] == 123.0 and got["load_s"] == 0.0
    tm.undo()
    assert ns.inner is inner and ns.outer is outer


def test_every_named_part_exists_in_the_code():
    tm = PI.Timers()
    from extended import survey_route as SR

    before = SR.AccountingDraw.__call__
    tm.wrap_named()
    try:
        assert tm.missing == [], tm.missing
        assert len(tm.wrapped) == len(PI.STAGES)
        assert {p for _, _, p in PI.STAGES} == set(PI.PARTS)
        assert SR.AccountingDraw.__call__ is not before
    finally:
        tm.undo()
    assert SR.AccountingDraw.__call__ is before
    bad = PI.Timers()                                         # the positive control: a renamed part is reported
    bad.wrap_named((("extended.survey_runner", "run_unit_renamed", "walk"),))
    assert bad.missing == ["extended.survey_runner.run_unit_renamed"] and bad.wrapped == []


def test_the_sizes_are_the_drafts_block():
    from extended import survey_parts as SP
    from extended import survey_seeds as SVS

    b = PI.block()
    sz = PI.sizes(b)
    assert sz["survey"] == b["survey"]["n"] and sz["batch"] == b["rounds"].get("batch", 0)   # Q-279: text 3, no rounds
    assert sz["screen_rounds"] == len(b["screen"]["roles"]) - 1
    from extended import survey_grid as SG                    # Q-290: under the grid, the grid's k (6 + 2) and stop
    assert sz["k_max"] == SG.k_max(SG.check_grid(b["grid"], n=b["survey"]["n"], max_proposals=b["survey"]["n"]))         and sz["k_max"] != SP.K_MAX_DECLARED and sz["stop_after"] == "screen"
    S, O = b["protocol"]["start_stride"], b["protocol"]["start_offset"]       # Q-290: the declared protocol's stride
    assert (sz["deciding_stride"], sz["deciding_offset"]) == (S, O)
    prot = PI.protocols(b)
    assert tuple(prot["screen"].seeds) == SVS.screen_range(sz["screen_seeds"])
    assert tuple(prot["deciding"].seeds) == SVS.index_range("deciding")
    assert tuple(b["plateau"]["seeds"]) == SVS.plateau_range() and sz["plateau_seeds"] == len(SVS.plateau_range())
    assert prot["screen"].starts == (b["screen"]["start_stride"], 0) and prot["deciding"].starts == (S, O)
    assert PI.protocols(b, 4)["deciding"].starts == (4 * S, O)
    # Q-273 part 2 (B-1): the re-read size, the finalists' re-read seeds, on the deciding size's stride
    assert tuple(prot["reread"].seeds) == SVS.index_range("reread") and len(prot["reread"].seeds) == sz["reread_seeds"]
    assert prot["reread"].starts == (S, O) and PI.protocols(b, 4)["reread"].starts == (4 * S, O)
    assert PI.SIZES == ("screen", "deciding", "reread") and set(prot) == set(PI.SIZES)


def _rows(**wall_units):
    out = []
    for label, (wall, units) in wall_units.items():
        out += [dict(kind="call", label=label.replace("_", ":"), metric="wall_s", value=wall),
                dict(kind="call", label=label.replace("_", ":"), metric="units", value=units)]
    return out


def test_the_projection_is_c_u_over_w():
    rows = _rows(design_screen=(10.0, 100), real_screen=(20.0, 100), baselines_screen=(40.0, 100),
                 design_deciding=(30.0, 300), real_deciding=(60.0, 300), baselines_deciding=(120.0, 300),
                 table_design=(1.0, 0), prune_screen=(0.5, 0), world=(100.0, 0))
    sz = {"survey": 10, "rounds": 4, "batch": 2, "screen_rounds": 2, "promote": 3, "screen_seeds": 2,
          "deciding_seeds": 2, "candidates": 1, "twins": 1, "reread_seeds": 4, "plateau_seeds": 2, "k_max": 5}
    got = PI.project(rows, sz, screen_starts=3, all_starts=6, stress_arms=2, workers=[1, 2])
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    u_s, u_d, u_r, u_p = 2 * 3, 2 * 6, 4 * 6, 2 * 6
    screen = 14 * (1.5 + u_s * (0.1 + 0.2)) + u_s * 0.4
    deciding = (3 + 4) * u_d * (0.1 + 0.2) + 4 * 1.5 + u_d * 0.4
    reread = 2 * u_r * 0.3 + u_r * 0.4
    plateau = (1 + 5) * (1.5 + u_p * 0.1) + u_p * 0.4     # Q-273 (1): the design arm only; Q-275 (n-5): 1 + k_max
    stress = 1 * 2 * u_d * 0.1
    for w in (1, 2):
        assert v[(f"screen:w{w}", "seconds")] == pytest.approx(screen / w)
        assert v[(f"deciding:w{w}", "seconds")] == pytest.approx(deciding / w)
        assert v[(f"reread:w{w}", "seconds")] == pytest.approx(reread / w)
        assert v[(f"plateau:w{w}", "seconds")] == pytest.approx(plateau / w)
        assert v[(f"stress:w{w}", "seconds")] == pytest.approx(stress / w)
        tot = (screen + deciding + reread + plateau + stress) / w + 100.0 * (w + 3) / 2   # Q-273 (3), Q-275 (n-5)
        assert v[(f"total:w{w}", "seconds")] == pytest.approx(tot)
        assert v[(f"total:w{w}", "hours")] == pytest.approx(tot / 3600.0)
    assert v[("screen:w1", "readings")] == 14 and v[("plateau:w1", "readings")] == 1 + 5
    with pytest.raises(PI.PilotRefused):
        PI.project(rows[:-2], sz, screen_starts=3, all_starts=6, stress_arms=2, workers=[1])


def test_the_plateau_term_charges_no_real_path_and_reads_the_counted_neighbours():
    """Q-273 (1) and (4): the plateau's projected seconds move with the design arm's deciding cost and not at all with
    the real path's (the plateau never computes one, `survey.NO_FLOOR_ROLES`) -- the positive control: the deciding
    phase, which does read the real path, moves; and with `plateau_reads` the plateau's reads a candidate are that
    count (not k_max), scaling its term linearly; a count that is not finite and non-negative refuses."""
    sz = {"survey": 10, "rounds": 4, "batch": 2, "screen_rounds": 2, "promote": 3, "screen_seeds": 2,
          "deciding_seeds": 2, "candidates": 2, "twins": 2, "reread_seeds": 4, "plateau_seeds": 2, "k_max": 5}

    def got(real_wall, reads=None):
        rows = _rows(design_screen=(10.0, 100), real_screen=(20.0, 100), baselines_screen=(40.0, 100),
                     design_deciding=(30.0, 300), real_deciding=(real_wall, 300), baselines_deciding=(120.0, 300),
                     table_design=(1.0, 0), prune_screen=(0.5, 0), world=(100.0, 0))
        out = PI.project(rows, sz, screen_starts=3, all_starts=6, stress_arms=2, workers=[1], plateau_reads=reads)
        return {(r["label"], r["metric"]): r["value"] for r in out}

    a, b = got(60.0), got(600.0)
    assert a[("plateau:w1", "seconds")] == b[("plateau:w1", "seconds")]
    assert a[("deciding:w1", "seconds")] < b[("deciding:w1", "seconds")]
    u_p = 2 * 6
    for reads in (0.0, 3.5, 7.0):
        c = got(60.0, reads)
        assert c[("plateau:w1", "readings")] == pytest.approx(2 * reads)
        assert c[("plateau:w1", "seconds")] == pytest.approx(2 * reads * (1.5 + u_p * 0.1) + u_p * 0.4)
    for bad in (-1.0, float("nan"), float("inf")):
        with pytest.raises(PI.PilotRefused, match="finite count"):
            got(60.0, bad)


@dataclasses.dataclass(frozen=True)
class Out:
    trades_hash: str
    positions: object
    real_path: object = None


class Runner:
    def __init__(self, passing):
        self.passing, self.calls, self._world = set(passing), [], None

    @property
    def world(self):
        self.calls.append(("world",))
        return "w"

    def table_keys(self, sch, p):
        self.calls.append(("table_keys", sch["i"]))
        return types.SimpleNamespace(keys={"supply": 0.0 if sch["i"] in self.passing else 1.0})

    def prune_report(self, sch, p):
        self.calls.append(("prune_report", sch["i"]))

    lie = False

    def _real(self):
        return {"as_traded": {"k": np.arange(6.0).reshape(2, 3)}, "reflected": {"k": np.zeros((2, 3))}}

    def design_run(self, sch, p):
        from extended import survey_screen as SCR

        self.calls.append(("design_run", sch["i"], len(p.seeds)))
        return Out("h", {f"d|{i}": list(range(50)) for i in range(20)}, SCR.Deferred(self._real))

    def real_path(self, sch, p, h):
        assert h == "h"
        self.calls.append(("real_path", sch["i"]))
        v = self._real()
        if self.lie:                                        # the positive control: another real path
            v["reflected"]["k"] = v["reflected"]["k"] + 1.0
        return v

    def baseline_arms(self, p):
        self.calls.append(("baseline_arms", len(p.seeds)))


class Gate:
    table_keys = ("supply",)

    def table(self, keys):
        return "refused" if float(np.asarray(keys["supply"])[0]) > 0 else None


def test_the_measurement_reads_the_first_candidate_passing_the_table_gate(tmp_path):
    b = PI.block()
    prot = PI.protocols(b)
    cands = [{"i": i} for i in range(5)]
    rn = Runner(passing={2, 4})
    rows, info = PI.measure(rn, lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7, peak=lambda: 1.0,
                            timers=PI.Timers(), scratch=tmp_path / "a", fresh_paths=FRESH)
    assert info["design_index"] == 2
    assert {(r["label"], r["metric"], r["value"]) for r in rows if r["kind"] == "check"} == {
        ("wrapped_identity", "holds", 1.0), ("wrapped_identity", "peak_mb_before", 1.0),
        ("wrapped_identity", "peak_mb_after", 1.0)}
    # Q-263 (5): every candidate read has its table reason kept, in order, the passing one None
    assert info["table_reasons"] == [{"candidate": 0, "block": 0, "table": "refused"},
                                     {"candidate": 1, "block": 0, "table": "refused"},
                                     {"candidate": 2, "block": 0, "table": None}]
    # f-6: the m-2 check after every timed call -- its reads of the runner come after the deciding baselines
    last_baselines = max(i for i, c in enumerate(rn.calls) if c[0] == "baseline_arms")
    assert any(c[0] == "real_path" for c in rn.calls[last_baselines + 1:]), rn.calls[last_baselines:]
    assert [c for c in rn.calls if c[0] == "table_keys"] == [("table_keys", 0), ("table_keys", 1), ("table_keys", 2)]
    assert ("design_run", 4) not in [c[:2] for c in rn.calls]
    labels = {r["label"] for r in rows}
    for lab in ("world", "table:0", "table:1", "table:2", "table:design", "prune:screen", "design:screen",
                "real:screen", "baselines:screen", "design:deciding", "real:deciding", "baselines:deciding",
                "design:reread", "real:reread", "baselines:reread"):      # Q-273 part 2 (B-1): every call size
        assert lab in labels, lab
    units = {r["label"]: r["value"] for r in rows if r["metric"] == "units"}
    assert units["design:screen"] == 7 * len(prot["screen"].seeds)
    assert units["design:deciding"] == 7 * len(prot["deciding"].seeds)
    assert units["design:reread"] == 7 * len(prot["reread"].seeds)
    by = {(r["label"], r["metric"]): r["value"] for r in rows if r["kind"] == "bytes"}
    assert by[(f"with_positions:{PI.MEASURED}", "pickled")] > by[(f"without_positions:{PI.MEASURED}", "pickled")] > 0
    with pytest.raises(PI.PilotRefused, match=r'reasons, counted: \{"refused": 5\}'):
        PI.measure(Runner(passing=()), lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7,
                   peak=lambda: 1.0, timers=PI.Timers(), scratch=tmp_path / "b", fresh_paths=FRESH)
    liar = Runner(passing={0})
    liar.lie = True
    with pytest.raises(PI.PilotRefused, match="m-2"):         # the positive control: a real path not the deferral's
        PI.measure(liar, lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7, peak=lambda: 1.0,
                   timers=PI.Timers(), scratch=tmp_path / "c", fresh_paths=FRESH)


def test_the_candidates_grow_only_by_the_declared_rule(tmp_path, capsys):
    """Q-263 (5): at most `PILOT_DESIGNS_MAX` read, in their order, each one's reason printed as a `pilot-table:` line;
    a candidate past the cap is never read."""
    b = PI.block()
    prot = PI.protocols(b)
    n = PI.PILOT_DESIGNS_MAX
    assert PI.PILOT_DESIGNS >= 1 and n % PI.PILOT_DESIGNS == 0
    cands = [{"i": i} for i in range(n + 3)]
    rn = Runner(passing={n + 1})                              # passing only beyond the cap
    with pytest.raises(PI.PilotRefused, match=f"none of the {n} declared candidates"):
        PI.measure(rn, lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7, peak=lambda: 1.0,
                   timers=PI.Timers(), scratch=tmp_path / "a", fresh_paths=FRESH)
    assert [c[1] for c in rn.calls if c[0] == "table_keys"] == list(range(n))
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.startswith("pilot-table: ")]
    got = [json.loads(ln.split(": ", 1)[1]) for ln in lines]
    assert [g["candidate"] for g in got] == list(range(n)) and {g["table"] for g in got} == {"refused"}
    assert [g["block"] for g in got] == [i // PI.PILOT_DESIGNS for i in range(n)]


class Ghost:
    """A class of a module a fresh interpreter cannot import (f-5's positive control): registered under a by-path
    script's name, as `survey_reading.load_script` registers H4's runner."""


def test_a_record_naming_a_by_path_or_unimportable_module_is_refused():
    """f-5: the stripped run's pickle may name only classes a fresh interpreter imports by module name."""
    import pickle

    assert PI.pickle_module_problems(pickle.dumps({"a": np.arange(3.0), "o": Out("h", {})}), extra_paths=FRESH) == []
    for name in ("_s2x_survey_reading_h4_rebaseline", "_q263_ghost_module"):
        mod = types.ModuleType(name)
        g = type("Ghost", (), {"__module__": name})
        mod.Ghost = g
        sys.modules[name] = mod
        try:
            bad = PI.pickle_module_problems(pickle.dumps({"x": g()}), extra_paths=FRESH)
        finally:
            sys.modules.pop(name, None)
        assert len(bad) == 1 and name in bad[0], bad


class Lossy:
    """A value whose pickle comes back changed (the m-2 check's second positive control)."""

    def __init__(self, v):
        self.v = v

    def __eq__(self, other):
        return isinstance(other, Lossy) and other.v == self.v

    def __reduce__(self):
        return (Lossy, (self.v + 1,))


def test_the_diff_is_byte_for_byte_and_a_lossy_pickle_is_caught():
    import pickle

    a = {"x": np.array([1.0, np.nan]), "y": [1, (2.0, float("nan"))], "z": Out("h", {"p": [1]})}
    assert PI.diff(a, pickle.loads(pickle.dumps(a))) == []
    assert PI.diff(np.array([1.0]), np.array([1.0], dtype=np.float32))                 # dtype differs
    assert PI.diff({"x": 1}, {"x": 1, "y": 2}) and PI.diff([1, 2], (1, 2)) and PI.diff(1.0, 1.0 + 1e-15)
    lossy = Out("h", {"p": Lossy(1)})
    assert PI.diff(pickle.loads(pickle.dumps(lossy)), lossy)


class WorldLoaded(RuntimeError):
    """Raised by the world-load sentinels (`_world_loads`): a load is recorded and never made."""


def _world_loads(monkeypatch) -> list[str]:
    """Q-273 (6): every door to the bars replaced by a sentinel that records its use and raises -- the world's load
    (`survey_reading.load_world`) and the search cut's authorisation and cut (`search_cut.authorise`, `cut`), through
    which every bar read of this repository passes. Returns the record."""
    from extended import search_cut as SC
    from extended import survey_reading as RD

    seen: list[str] = []
    for owner, name in ((RD, "load_world"), (SC, "authorise"), (SC, "cut")):
        def sentinel(*a, _n=f"{owner.__name__}.{name}", **k):
            seen.append(_n)
            raise WorldLoaded(_n)
        monkeypatch.setattr(owner, name, sentinel)
    return seen


#: Q-273 part 2 (the red team's m-5): the pre-flight's CPU seconds on any of its states (E-365: its wall, not asserted,
#: stretches under shared load; its CPU does not)
PREFLIGHT_CPU_S = 120.0
#: the cited map's citation stood in by a placeholder (the E-352 state: S1 held, the map's clean run not yet cited)
UNCITED = "<the map's clean run, not yet cited>"


def _s1_absent(monkeypatch, tmp_path) -> None:
    """S1's reading made absent in any tree: `lever_space.S1_PATH` pointed at a folder holding nothing."""
    from extended import lever_space as LS

    monkeypatch.setattr(LS, "S1_PATH", tmp_path / "no_s1" / "s1_range.csv")


def _block_with_map(monkeypatch, how: str) -> None:
    """The draft's block with its space part's map citations `how`: 'uncited' (each sha256 a placeholder, E-352) or
    'removed' (no map cited: the unresolved space, `survey_parts.make_space` without `resolution` and `stops`)."""
    import copy

    real = PI.block

    def patched(root=PI.ROOT, _real=real):
        b = copy.deepcopy(_real(root))
        params = b["parts"]["space"]["params"]
        for k in ("resolution", "stops"):
            if how == "removed":
                params.pop(k, None)
            else:
                params[k] = {"result": params[k]["result"], "sha256": UNCITED}
        return b

    monkeypatch.setattr(PI, "block", patched)


def _cheap(pf, loads) -> None:
    """The cheapness the pre-flight promises: no world loaded, no bar authorised (the sentinels), its CPU seconds
    under the bound; the wall's seconds reported beside."""
    assert loads == [], loads
    assert pf["cpu_seconds"] < PREFLIGHT_CPU_S and pf["seconds"] >= 0, pf


def _results_elsewhere(monkeypatch, tmp_path) -> None:
    """Q-275 (the re-read's n-1): the pre-flight's results folder (`extended.RESULTS_DIR`, read at call time by
    `f13_pilot.result_paths`) pointed at an empty folder of this test's own, so a pilot result committed in place (the
    purpose of the pilot's run, E-365 (2)) never meets the pre-flight's refusal of an existing result in a test that
    checks another state. Every test calling the pre-flight calls it first (held by
    `test_a_committed_pilot_result_breaks_no_preflight_test`)."""
    import extended

    folder = Path(tmp_path) / "results_elsewhere"
    folder.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(extended, "RESULTS_DIR", folder)


def test_the_preflight_refuses_cheaply_without_s1(monkeypatch, tmp_path):
    """State one (Q-273 part 2, m-5; any tree): S1 absent -- refused, S1 named, cheaply."""
    _results_elsewhere(monkeypatch, tmp_path)
    loads = _world_loads(monkeypatch)
    _s1_absent(monkeypatch, tmp_path)
    pf = PI.preflight()
    assert not pf["holds"] and len(pf["why"]) == 1 and "S1 does not load" in pf["why"][0], pf
    _cheap(pf, loads)
    assert PI.main(["--preflight"]) == 1 and loads == []


def test_the_preflight_refuses_cheaply_with_s1_before_the_map_is_cited(monkeypatch, tmp_path):
    """State two (E-352; any tree): S1 held (`survey_route_world.s1_loaded`'s synthetic reading) and the map not yet
    cited -- refused, the map's clean run named, cheaply."""
    import survey_route_world as RW

    _results_elsewhere(monkeypatch, tmp_path)
    loads = _world_loads(monkeypatch)
    _block_with_map(monkeypatch, "uncited")
    with RW.s1_loaded():
        pf = PI.preflight()
    assert not pf["holds"] and len(pf["why"]) == 1 and "is not cited" in pf["why"][0], pf
    _cheap(pf, loads)


def _route_space_builds(monkeypatch) -> list:
    """Q-275 (the re-read's n-2): every call of `survey_parts.route_space` (the build `f13_pilot.route_spaces` makes)
    recorded by its slot set's key (`slots_key`); the build served from a memo of the test's own on a repeated key, so a
    mutant that asks a build a design costs no more CPU than the code under test (the count, not the seconds, is
    read)."""
    import extended.survey_parts as SP

    real, memo, seen = SP.route_space, {}, []

    def counting(slots):
        key = PI.slots_key(slots)
        seen.append(key)
        if key not in memo:
            memo[key] = real(slots)
        return memo[key]

    monkeypatch.setattr(SP, "route_space", counting)
    return seen


def test_the_preflight_holds_cheaply_on_the_work_it_does_in_every_tree(monkeypatch, tmp_path):
    """State three (any tree): S1 held (synthetic) and no map cited (the unresolved space) -- the pre-flight does all
    its work (the space, the 64 candidates' route spaces and jobs, the steppable levers, the plateau's counts on the
    declared space: m-2) and holds; the cheapness asserted on this path (m-5), no world loaded; and (Q-275, n-2) the
    route space built **once a slot set** -- the speed fix's count, which a CPU bound with headroom cannot see undone
    (`test_the_preflight_with_its_route_cache_dropped_is_caught`)."""
    import survey_route_world as RW

    from extended import survey_seeds as SVS

    _results_elsewhere(monkeypatch, tmp_path)
    loads = _world_loads(monkeypatch)
    _block_with_map(monkeypatch, "removed")
    builds = _route_space_builds(monkeypatch)
    with RW.s1_loaded():
        pf = PI.preflight()
    assert pf["holds"], pf["why"]
    assert builds and len(builds) == len(set(builds)), (len(builds), len(set(builds)))   # n-2: one a slot set
    assert pf["role"] == SVS.PILOT_ROLE and pf["seed"] == int(SVS.pilot_coin()[0])
    assert pf["candidates"] == PI.PILOT_DESIGNS_MAX and len(pf["steppable"]) == PI.PILOT_DESIGNS_MAX
    pc = pf["plateau_counts"]
    assert pc["designs"] == PI.PILOT_DESIGNS_MAX and 1 <= pc["reads_max"] <= pc["space_bound"]
    assert pc["space_bound"] <= pc["declared_bound"], pc
    _cheap(pf, loads)


def test_the_preflight_holds_cheaply_on_the_real_s1_and_the_cited_map(monkeypatch, tmp_path):
    """State three on the real inputs: where this tree holds S1's reading and the cited map (git-ignored licensed
    derivatives: the main tree, a clean run's checkout), the unchanged pre-flight holds, cheaply, and `main
    --preflight` exits 0. Skipped, by name, in a tree without them (the state is then the test above's)."""
    from extended import lever_space as LS

    b = PI.block()
    params = b["parts"]["space"]["params"]
    need = [Path(LS.S1_PATH)] + [ROOT / params[k]["result"] for k in ("resolution", "stops")]
    missing = [str(x) for x in need if not x.is_file()]
    if missing:
        pytest.skip(f"the real S1 reading and cited map are absent from this tree: {missing}")
    _results_elsewhere(monkeypatch, tmp_path)
    loads = _world_loads(monkeypatch)
    pf = PI.preflight()
    assert pf["holds"], pf["why"]
    assert pf["candidates"] == PI.PILOT_DESIGNS_MAX
    _cheap(pf, loads)
    assert PI.main(["--preflight"]) == 0 and loads == []


def test_the_plateau_counts_run_on_the_declared_space():
    """Q-273 part 2 (the red team's m-2): `plateau_counts` on the survey's own space -- `survey_parts.make_space` at
    the draft's section 6 parameters (S1 stood in by `survey_route_world.s1_loaded`, no map cited) with the draft's
    declared plateau rule -- runs on designs of that space (eight Sobol points at the tests' role, part SV-T), each
    design's reads at least the centre and at most the space's bound, the bound within the declared one."""
    import survey_route_world as RW

    from extended import survey_parts as SP
    from extended import survey_seeds as SVS

    b = PI.block()
    params = {k: v for k, v in b["parts"]["space"]["params"].items() if k not in ("resolution", "stops")}
    with RW.s1_loaded():
        space = SP.make_space(**params)
        rule = SP.plateau_rule(b["plateau"]["rule"], space, len(b["plateau"]["seeds"]))
        cands = PI.designs(space, int(SVS.issue("survey_topstep_tests")), 8)
        got = PI.plateau_counts(space, cands, rule, twins=int(PI.sizes(b)["twins"]))
    assert got["designs"] == 8 and 1 <= got["reads_max"] <= got["space_bound"] == 1 + int(SP.k_max(space))
    assert got["space_bound"] <= got["declared_bound"] == 1 + int(SP.K_MAX_DECLARED)
    assert 1 <= got["reads_mean"] <= got["reads_max"] and got["twins_mean"] is None


def test_a_plateau_count_refusal_has_its_own_label(monkeypatch, tmp_path):
    """m-2: a refusal inside `plateau_counts` is the pre-flight's own line ("the plateau's counts"), the steppable
    report kept -- never filed under the steppable levers' label."""
    import survey_route_world as RW

    _results_elsewhere(monkeypatch, tmp_path)
    def broken(*a, **k):
        raise ValueError("planted")

    monkeypatch.setattr(PI, "plateau_counts", broken)
    _block_with_map(monkeypatch, "removed")
    with RW.s1_loaded():
        pf = PI.preflight()
    assert not pf["holds"] and len(pf["why"]) == 1, pf["why"]
    assert pf["why"][0].startswith("REFUSED: the plateau's counts") and "planted" in pf["why"][0]
    assert len(pf["steppable"]) == PI.PILOT_DESIGNS_MAX and "plateau_counts" not in pf


def _slot_design(**slots):
    """A design naming `slots` ({session: count}) by its `<session>.<i>.on` keys, in the order given."""
    return {f"{name}.{i}.on": "on" for name, n in slots.items() for i in range(n)}


def test_the_route_spaces_are_built_once_a_slot_set_and_each_is_the_designs_own(monkeypatch):
    """Q-273 part 2: `route_spaces` builds one route space a slot set, in the slots' order (`slots_key`), and serves
    each design the build its own call would make -- on a synthetic build that records its calls and returns its
    argument, so a served value is compared with the design's own call. The mutant keyed too coarsely (the sessions
    without their counts) serves {ny_am: 2} the build of {ny_am: 1}: killed; so is one keyed without the order."""
    import extended.survey_parts as SP

    calls = []

    def build(slots):
        calls.append(dict(slots))
        return ("space", tuple(dict(slots).items()))

    designs = [_slot_design(ny_am=1, ny_pm=1), _slot_design(ny_am=1, ny_pm=1), _slot_design(ny_am=2, ny_pm=1),
               _slot_design(ny_pm=1, ny_am=1), _slot_design(ny_am=1)]
    got = PI.route_spaces(designs, build)
    own = [("space", tuple(SP.slots_of(d).items())) for d in designs]
    assert got == own
    assert calls == [{"ny_am": 1, "ny_pm": 1}, {"ny_am": 2, "ny_pm": 1}, {"ny_pm": 1, "ny_am": 1}, {"ny_am": 1}]
    assert got[0] is got[1]                                    # one build served to both
    for coarse in (lambda slots: tuple(sorted(dict(slots))),                 # the sessions, not their counts
                   lambda slots: tuple(sorted(dict(slots).items()))):       # the counts, not the order
        monkeypatch.setattr(PI, "slots_key", coarse)
        assert PI.route_spaces(designs, build) != own          # the mutant serves a design another's build: killed
    monkeypatch.undo()
    assert PI.route_spaces(designs, build) == own


def test_the_preflight_refuses_a_result_already_written_in_seconds(monkeypatch, tmp_path, capsys):
    """Q-273 part 2 (the red team's m-1): a run's result (`<results>/<name>.csv`) or its manifest already written
    refuses the pre-flight at once, before the block is read (never a heavy run ending in `write_result`'s refusal);
    the name is `RESULT` or `RESULT_<suffix>`, any other refused; the paths are the result's and its manifest's."""
    import extended

    monkeypatch.setattr(extended, "RESULTS_DIR", tmp_path)
    csv, man = PI.result_paths(PI.RESULT)
    assert (csv, man) == (tmp_path / "f13_pilot_cost.csv", tmp_path / "f13_pilot_cost.csv.manifest.json")
    assert PI.result_paths("f13_pilot_cost_r10")[0].name == "f13_pilot_cost_r10.csv"
    for bad in ("f13_pilot", "f13_pilot_cost_R10", "f13_pilot_cost/x", "../f13_pilot_cost", "", 3):
        with pytest.raises(PI.PilotRefused, match="is named"):
            PI.result_paths(bad)
    read = []
    monkeypatch.setattr(PI, "block", lambda root=PI.ROOT: read.append(root) or {})
    for written in (csv, man):
        written.write_text("x", encoding="utf-8")
        pf = PI.preflight()
        assert not pf["holds"] and len(pf["why"]) == 1 and "exists" in pf["why"][0] and read == [], pf
        assert pf["cpu_seconds"] < 5.0
        written.unlink()
    pf = PI.preflight(result="f13_pilot_cost_R10")
    assert not pf["holds"] and "is named" in pf["why"][0] and read == []
    for written in PI.result_paths("f13_pilot_cost_r10"):     # Q-275 addendum: the r10 run's own name, refused
        written.write_text("x", encoding="utf-8")              # once written, by the pre-flight and by `main`
        pf = PI.preflight(result="f13_pilot_cost_r10")
        assert not pf["holds"] and len(pf["why"]) == 1 and "exists" in pf["why"][0] and read == [], pf
        capsys.readouterr()
        assert PI.main(["--preflight", "--result", "f13_pilot_cost_r10"]) == 1
        printed = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
        assert not printed["holds"] and len(printed["why"]) == 1 and "exists" in printed["why"][0], printed
        assert read == []                                      # Q-276 (r-3): `main` too reads no block before the refusal
        written.unlink()
    pf = PI.preflight(result="f13_pilot_cost_r10")             # not written: the pre-flight goes on, to the block
    assert read == [PI.ROOT] and not pf["holds"]


def test_a_preflight_that_loads_the_world_is_caught(monkeypatch, tmp_path):
    """Q-273 (6)'s positive control: a pre-flight mutated to load the world at its start (before any state's refusal,
    so in every tree) is seen by the sentinels; so is one that authorises the bars."""
    from extended import search_cut as SC
    from extended import survey_reading as RD

    _results_elsewhere(monkeypatch, tmp_path)
    for door in ("load_world", "authorise"):
        loads = _world_loads(monkeypatch)
        real = PI.block

        def loading(root=PI.ROOT, _door=door, _real=real):
            if _door == "load_world":
                RD.load_world()
            else:
                SC.authorise(purpose="mutant", declaration=None, what="the mutant's bars", last="2023-12-29",
                             bars=True)
            return _real(root)

        monkeypatch.setattr(PI, "block", loading)
        PI.preflight()
        monkeypatch.setattr(PI, "block", real)
        assert loads, door


def test_the_stop_reference_identity_runs_after_the_world_and_refuses_a_difference(tmp_path):
    """Q-264 round 5: `stop_identity(world)` runs right after the world's load, before any table is read; a difference
    (`resolution_range.RangeRefused`) refuses the pilot; the positive control holds and the measurement goes on."""
    from extended import resolution_range as RNG

    b = PI.block()
    prot = PI.protocols(b)
    cands = [{"i": i} for i in range(3)]
    seen = []

    def differs(w):
        seen.append(w)
        raise RNG.RangeRefused("REFUSED (Q-264 round 5): the stop reference differs from the route's trailing ranges")

    rn = Runner(passing={0})
    with pytest.raises(PI.PilotRefused, match="round 5"):
        PI.measure(rn, lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7, peak=lambda: 1.0,
                   timers=PI.Timers(), scratch=tmp_path / "a", fresh_paths=FRESH, stop_identity=differs)
    assert seen == [rn.world] and not [c for c in rn.calls if c[0] == "table_keys"]
    held = []
    rn = Runner(passing={0})
    rows, info = PI.measure(rn, lambda d: dict(d), cands, Gate(), prot, starts_of=lambda p: 7, peak=lambda: 1.0,
                            timers=PI.Timers(), scratch=tmp_path / "b", fresh_paths=FRESH,
                            stop_identity=held.append)
    assert held == [rn.world] and info["design_index"] == 0


# ------------------------------------------------------------------------------------------------ Q-264 round 9 (1)


class Seeing(Runner):
    """The stub runner, noting at each call's start the `pilot-call:` lines printed so far (read from the captured
    output as it is written)."""

    def __init__(self, passing, capsys):
        super().__init__(passing)
        self.capsys, self.printed, self.seen = capsys, [], []

    def _note(self, what):
        out = self.capsys.readouterr().out
        self.printed += [json.loads(ln[len(PI.CALL_LINE):]) for ln in out.splitlines() if ln.startswith(PI.CALL_LINE)]
        self.seen.append((what, [d["label"] for d in self.printed]))

    @property
    def world(self):
        self._note("world")
        return "w"

    def table_keys(self, sch, p):
        self._note(f"table:{sch['i']}")
        return super().table_keys(sch, p)

    def prune_report(self, sch, p):
        self._note("prune")
        return super().prune_report(sch, p)

    def design_run(self, sch, p):
        self._note("design")
        return super().design_run(sch, p)

    def real_path(self, sch, p, h):
        self._note("real")
        return super().real_path(sch, p, h)

    def baseline_arms(self, p):
        self._note("baselines")
        return super().baseline_arms(p)


#: the timed calls of a measurement whose second candidate passes, in their order
TIMED = ["world", "table:0", "table:1", "prune:screen", "design:screen", "real:screen", "baselines:screen",
         "design:deciding", "real:deciding", "baselines:deciding", "design:reread", "real:reread", "baselines:reread"]


def _seen_at_each_timed_call(tmp_path, capsys):
    rn = Seeing(passing={1}, capsys=capsys)
    rows, _ = PI.measure(rn, lambda d: dict(d), [{"i": i} for i in range(3)], Gate(), PI.protocols(PI.block()),
                         starts_of=lambda p: 7, peak=lambda: 321.0, timers=PI.Timers(), scratch=tmp_path,
                         fresh_paths=FRESH)
    rn._note("end")
    return rn, rows


def test_each_timed_call_prints_its_rows_before_the_next_call_starts(tmp_path, capsys):
    """Q-264 round 9 (1): every timed call's rows are printed as one `pilot-call:` line the moment it ends, in the
    order measured -- at the start of the k-th timed call exactly the k earlier calls' lines are in the log -- each
    line the call's own rows (every metric and value the result file gets, its peak memory among them); the
    positive control: lines held back to the end of the measurement fail the check."""
    rn, rows = _seen_at_each_timed_call(tmp_path / "a", capsys)
    starts = [labels for what, labels in rn.seen]
    timed_starts = starts[:len(TIMED)]                      # the timed calls come first, the m-2 check's after them
    assert timed_starts == [TIMED[:k] for k in range(len(TIMED))], rn.seen
    assert rn.seen[-1] == ("end", TIMED)                    # nothing printed twice, nothing after
    by_label = {}
    for r in rows:
        if r["kind"] == "call" and r["label"] != "table:design":
            by_label.setdefault(r["label"], {})[r["metric"]] = r["value"]
    printed = {d["label"]: {k: v for k, v in d.items() if k != "label"} for d in rn.printed}
    assert printed == by_label and all(v["peak_mb"] == 321.0 for v in printed.values())
    assert PI.call_line([r for r in rows if r["label"] == "world"]) == PI.CALL_LINE + json.dumps(
        {"label": "world", **by_label["world"]}, sort_keys=True)
    with pytest.raises(PI.PilotRefused, match="one call's rows"):
        PI.call_line(rows)


def test_a_pilot_holding_its_lines_to_the_end_fails_the_line_check(tmp_path, capsys, monkeypatch):
    """The positive control of the line check: `timed_call` emitting into a buffer printed only after the
    measurement -- the pre-round-9 behaviour, every row at the end -- leaves no line in the log when the next call
    starts."""
    held = []
    real = PI.timed_call

    def holding(*a, **k):
        return real(*a, **{**k, "emit": held.append})

    monkeypatch.setattr(PI, "timed_call", holding)
    rn, _ = _seen_at_each_timed_call(tmp_path / "b", capsys)
    starts = [labels for what, labels in rn.seen][:len(TIMED)]
    assert starts != [TIMED[:k] for k in range(len(TIMED))] and all(s == [] for s in starts)
    assert len(held) == len(TIMED)


def test_the_thinned_screen_and_the_deciding_stride_read_every_kth_declared_start(monkeypatch, tmp_path):
    """Q-264 round 9 (4): `--screen-thin K` reads every K-th of the declared screen's starts (its stride times K, its
    offset kept), `--deciding-stride S` every S-th start; each below 1 refuses; the declared sizes are (1, 1)."""
    _results_elsewhere(monkeypatch, tmp_path)                 # Q-275 (n-1): `main` is called below
    b = PI.block()
    d = PI.protocols(b)
    t = PI.protocols(b, 32, 4)
    assert t["screen"].starts == (d["screen"].starts[0] * 4, d["screen"].starts[1])
    S, O = b["protocol"]["start_stride"], b["protocol"]["start_offset"]       # Q-290: on the declared stride
    assert t["deciding"].starts == (32 * S, O) and d["deciding"].starts == (S, O)
    assert t["screen"].seeds == d["screen"].seeds and t["deciding"].seeds == d["deciding"].seeds
    days = [f"2021-01-{i:02d}" for i in range(1, 32)] + [f"2021-02-{i:02d}" for i in range(1, 29)]
    from extended import search_space as SS

    def starts(p):
        q = SS.Protocol(p.measure, (("2021-01-01", "2021-02-28"),), p.seeds, p.horizon, start_stride=p.starts[0],
                        start_offset=p.starts[1])
        return [s.date for s in __import__("extended.survey_reading", fromlist=["x"]).starts_of(days, q)]

    assert starts(t["screen"]) == starts(d["screen"])[::4]
    for bad in ((0, 1), (1, 0)):
        with pytest.raises(PI.PilotRefused):
            PI.protocols(b, *bad)
    for argv in (["--screen-thin", "0"], ["--deciding-stride", "0"]):
        with pytest.raises(SystemExit):
            PI.main(argv)


# ------------------------------------------------------------------------------------------------ Q-264 round 9, m-1


def _summary_inputs():
    rows = _rows(design_screen=(10.0, 100), real_screen=(20.0, 100), baselines_screen=(40.0, 100),
                 design_deciding=(30.0, 300), real_deciding=(60.0, 300), baselines_deciding=(120.0, 300),
                 table_design=(1.0, 0), prune_screen=(0.5, 0), world=(100.0, 0))
    rows += [dict(kind="call", label="design:deciding", metric="peak_mb", value=3072.0),
             dict(kind="call", label="design:screen", metric="peak_mb", value=1024.0),
             dict(kind="bytes", label=f"with_positions:{PI.MEASURED}", metric="pickled", value=9.0)]
    sz = {"survey": 10, "rounds": 4, "batch": 2, "screen_rounds": 2, "promote": 3, "screen_seeds": 2,
          "deciding_seeds": 2, "candidates": 1, "twins": 1, "reread_seeds": 4, "plateau_seeds": 2, "k_max": 5}
    return rows, sz


def test_the_projection_always_reports_one_and_two_workers_beside_w_e():
    """m-1: whatever E-320 (4)'s count -- read at the measured sizes -- the projection's T at 1 and 2 workers is
    reported beside it and at one less; a worker count below 1 is refused."""
    rows, sz = _summary_inputs()
    for w_e, want in ((7, {1, 2, 6, 7}), (1, {1, 2}), (3, {1, 2, 3})):
        got = PI.project(rows, sz, screen_starts=3, all_starts=6, stress_arms=2, workers=sorted({w_e, max(1, w_e - 1)}))
        totals = {r["label"] for r in got if r["label"].startswith("total:") and r["metric"] == "hours"}
        assert totals == {f"total:w{w}" for w in want}, (w_e, totals)
    with pytest.raises(PI.PilotRefused, match="at least 1"):
        PI.project(rows, sz, screen_starts=3, all_starts=6, stress_arms=2, workers=[0])


def test_the_rows_read_at_the_measured_sizes_say_so_and_are_printed():
    """m-1: the peak a worker, `w_e` and the one less, and the record bytes carry `MEASURED` in their labels; `w_e` is
    the worker rule's on the largest call's peak; each such row and each total T is one `pilot-call:` line."""
    rows, sz = _summary_inputs()
    seen = []

    def rule(peak_gb, available_gb, cores):
        seen.append((peak_gb, available_gb, cores))
        return 5

    got = PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                     worker_count=rule)
    assert seen == [(3.0, 11.0, 12)]
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert v[(f"peak:{PI.MEASURED}", "peak_gb_a_worker")] == 3.0
    assert v[(f"e320_4:{PI.MEASURED}", "workers")] == 5.0 and v[(f"e320_4_less_main:{PI.MEASURED}", "workers")] == 4.0
    assert {lab for lab, met in v if lab.startswith("total:") and met == "hours"} == {
        "total:w1", "total:w2", "total:w4", "total:w5"}
    assert not [lab for lab, _ in v if lab.split(":")[0] in ("peak", "e320_4", "e320_4_less_main")
                and not lab.endswith(PI.MEASURED)]
    lines = PI.summary_lines(rows + got)
    printed = {json.loads(ln[len(PI.CALL_LINE):])["label"] for ln in lines}
    assert all(ln.startswith(PI.CALL_LINE) for ln in lines)
    assert printed == {f"with_positions:{PI.MEASURED}", f"peak:{PI.MEASURED}", f"e320_4:{PI.MEASURED}",
                       f"e320_4_less_main:{PI.MEASURED}", "cores", "available",
                       "total:w1", "total:w2", "total:w4", "total:w5"}


# ------------------------------------------------------------------------------------------------ Q-273 (3) and (4)


def test_each_call_reports_its_private_commit_beside_its_peak_when_asked():
    """Q-273 (3), part 2 (the red team's B-1): with `now` and `now_peak`, every timed call carries `private_mb` and
    `private_peak_mb` (the process's private commit after it, and its high-water mark) beside its `peak_mb`, in its
    rows and its `pilot-call:` line; without them, no such row; no working-set reading (`ws_mb`) any more."""
    lines = []
    _, rows = PI.timed_call(PI.Timers(), lambda: None, label="world", units=0, seeds=0, starts=0,
                            peak=lambda: 900.0, now=lambda: 250.0, now_peak=lambda: 950.0, emit=lines.append)
    got = {r["metric"]: r["value"] for r in rows}
    assert got["peak_mb"] == 900.0 and got["private_mb"] == 250.0 and got["private_peak_mb"] == 950.0
    line = json.loads(lines[0][len(PI.CALL_LINE):])
    assert line["private_mb"] == 250.0 and line["private_peak_mb"] == 950.0 and "ws_mb" not in line
    _, rows = PI.timed_call(PI.Timers(), lambda: None, label="world", units=0, seeds=0, starts=0, peak=lambda: 1.0,
                            emit=None)
    assert not {"private_mb", "private_peak_mb", "ws_mb"} & {r["metric"] for r in rows}


def test_the_steady_memory_is_the_largest_commit_after_every_call_at_every_size(tmp_path):
    """Q-273 part 2 (the red team's B-1, its assertion inverted): `measure(now=...)` reads the private commit after
    every timed call, at every size (`SIZES`: the screen, the deciding size and the re-read); `steady_gb` is the
    **largest** of them all -- here the last call's, the re-read's baselines -- never a subset's; no reading, None."""
    marks = iter(range(1, 1000))
    seen = {}

    def now():
        return float(next(marks)) * 1024.0

    rows, _ = PI.measure(Runner(passing={0}), lambda d: dict(d), [{"i": 0}], Gate(), PI.protocols(PI.block()),
                         starts_of=lambda p: 7, peak=lambda: 1.0, timers=PI.Timers(), scratch=tmp_path,
                         fresh_paths=FRESH, now=now, now_peak=lambda: 1.0)
    for r in rows:
        if r["metric"] == "private_mb":
            seen[r["label"]] = r["value"] / 1024.0
    assert {f"{arm}:{size}" for arm in ("design", "real", "baselines") for size in PI.SIZES} <= set(seen)
    assert PI.steady_gb(rows) == max(seen.values()) == seen["baselines:reread"]
    assert PI.steady_gb([r for r in rows if r["metric"] != "private_mb"]) is None
    assert not hasattr(PI, "STEADY_AFTER")


def _memory_rows(steady_mb: float = 2900.0):
    """The red team's B-1 inputs: the largest call's peak 3 GB, the commit after the world 1.5 GB, after the screen's
    run 2 GB and after a later call `steady_mb` (2.9 GB)."""
    rows, sz = _summary_inputs()
    rows += [dict(kind="call", label="world", metric="private_mb", value=1536.0),
             dict(kind="call", label="design:screen", metric="private_mb", value=2048.0),
             dict(kind="call", label="baselines:deciding", metric="private_mb", value=steady_mb)]
    return rows, sz


def test_the_count_of_record_is_e320_4s_and_the_staggered_one_is_exploratory(capsys):
    """Q-273 part 2 (the red team's B-1): on its inputs (peak 3 GB, a later call's commit 2.9 GB, 11 GB free, 12
    cores) the count of record is E-320 (4)'s on the peak -- 3 -- labelled `MEASURED`, and T is projected at 1, 2,
    3 and 2 only; the staggered count, read on the steady memory (the largest commit, 2.9 GB, not the subset's 2 GB),
    is printed beside, labelled `EXPLORATORY` (not E-320 (4)'s, not `MEASURED`), and no T is projected at it. The
    positive control: the subset's 2 GB would have given the staggered count 4 -- the overcommit B-1 found."""
    import math

    from extended import survey_parallel as SPL

    rows, sz = _memory_rows()
    m = {"cores": 12, "available_gb": 11.0}
    got = PI.summary(rows, sz, m, screen_starts=3, all_starts=6, stress_arms=2, worker_count=SPL.worker_count,
                     worker_count_staggered=SPL.worker_count_staggered)
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert v[(f"e320_4:{PI.MEASURED}", "workers")] == 3.0 and v[(f"e320_4_less_main:{PI.MEASURED}", "workers")] == 2.0
    assert {lab for lab, met in v if lab.startswith("total:") and met == "hours"} == {"total:w1", "total:w2",
                                                                                    "total:w3"}
    steady = 2900.0 / 1024.0
    assert v[(f"{PI.EXPLORATORY}/steady", "private_gb_a_worker")] == pytest.approx(steady)
    assert v[(f"{PI.EXPLORATORY}/peak", "gb_a_worker")] == 3.0
    assert v[(f"{PI.EXPLORATORY}/staggered", "workers")] == SPL.worker_count_staggered(3.0, steady, 11.0, 12) == 3
    assert SPL.worker_count_staggered(3.0, 2.0, 11.0, 12) == 4             # the subset's reading: B-1's overcommit
    labels = {lab for lab, _ in v}
    assert not [lab for lab in labels if "stagger" in lab and (PI.MEASURED in lab or lab.startswith("e320_4"))]
    assert not [lab for lab in labels if lab.startswith(PI.EXPLORATORY) and "total" in lab]

    def refusing(*a):
        raise SPL.ParallelRefused("REFUSED (the transient bound): planted")

    got = PI.summary(rows, sz, m, screen_starts=3, all_starts=6, stress_arms=2, worker_count=SPL.worker_count,
                     worker_count_staggered=refusing)
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert math.isnan(v[(f"{PI.EXPLORATORY}/staggered", "workers")]) and v[(f"e320_4:{PI.MEASURED}", "workers")] == 3
    assert "the transient bound" in capsys.readouterr().out


def test_the_exploratory_peak_is_the_larger_of_the_working_set_and_the_commit():
    """B-1: the staggered count's peak is the larger of the working set's peak and the commit's (`private_peak_mb`), so
    a commit above the resident set never passes as a smaller transient; E-320 (4)'s count of record keeps the working
    set's peak (`peak_mb`, unchanged)."""
    rows, sz = _memory_rows()
    rows += [dict(kind="call", label="design:reread", metric="private_peak_mb", value=4096.0)]
    seen, record = [], []
    PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
               worker_count=lambda *a: record.append(a) or 3,
               worker_count_staggered=lambda *a: seen.append(a) or 2)
    assert record == [(3.0, 11.0, 12)] and seen == [(4.0, 2900.0 / 1024.0, 11.0, 12)]


def test_the_projection_reads_the_plateau_at_the_spaces_bound_and_labels_the_mean_an_estimate():
    """Q-273 part 2 (the red team's B-2): with the counts, T's plateau term is read at `space_bound` (an upper bound on
    any design's reads), so the T rows stay a bound; the plateau and total at the Sobol mean are written beside under
    `ESTIMATE`, never in a T row, each no larger than the bound's; without the counts, one plus the declared k_max
    (Q-275, n-5)."""
    rows, sz = _summary_inputs()
    counts = {"space_bound": 11, "reads_mean": 6.5, "rows": {"plateau_reads": {"space_bound": 11.0, "reads_mean": 6.5}}}
    got = PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                     worker_count=lambda *a: 2, counts=counts)
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    u_p = sz["plateau_seeds"] * 6

    def plateau(reads):
        return sz["candidates"] * reads * (1.5 + u_p * 0.1) + u_p * 0.4

    for w in (1, 2):
        assert v[(f"plateau:w{w}", "seconds")] == pytest.approx(plateau(11) / w)
        assert v[(f"plateau:w{w}", "readings")] == sz["candidates"] * 11
        assert v[(f"{PI.ESTIMATE}/plateau:w{w}", "seconds")] == pytest.approx(plateau(6.5) / w)
        assert v[(f"{PI.ESTIMATE}/total:w{w}", "seconds")] == pytest.approx(
            v[(f"total:w{w}", "seconds")] - (plateau(11) - plateau(6.5)) / w)
        assert v[(f"{PI.ESTIMATE}/total:w{w}", "hours")] < v[(f"total:w{w}", "hours")]
    assert {lab.split("/")[1].split(":")[0] for lab, _ in v if lab.startswith(PI.ESTIMATE)} == {"plateau", "total"}
    assert v[("plateau_reads", "space_bound")] == 11.0
    printed = {json.loads(ln[len(PI.CALL_LINE):])["label"] for ln in PI.summary_lines(got)}
    assert {f"{PI.ESTIMATE}/total:w1", "total:w1"} <= printed
    plain = PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                       worker_count=lambda *a: 2)
    pv = {(r["label"], r["metric"]): r["value"] for r in plain}
    assert pv[("plateau:w1", "readings")] == sz["candidates"] * (1 + sz["k_max"])          # Q-275 (n-5): the centre
    assert not [lab for lab, _ in pv if lab.startswith(PI.ESTIMATE)]


def test_the_staggered_worker_count_is_the_steady_memory_plus_one_transient():
    """Q-273 (3), the function itself (**exploratory**, part 2: never the count of record, which is E-320 (4)'s -- see
    the summary's test above): min(cores - 2, floor((available - 2 - (peak - steady)) / steady)), at least one; the
    transient bound a
    refusal (one peak not fitting the free memory less the margin), as is a steady reading above the peak; without a
    steady reading, E-320 (4)'s own rule. The positive control: E-320 (4)'s rule on the peak alone gives fewer."""
    from extended import survey_parallel as SPL

    assert SPL.worker_count_staggered(3.4, 1.2, 14.0, 24) == 8            # floor((14 - 2 - (3.4 - 1.2)) / 1.2)
    assert SPL.worker_count(3.4, 14.0, 24) == 3                           # floor(12 / 3.4)
    assert SPL.worker_count_staggered(3.0, 1.0, 15.0, 6) == 4             # the cores bind: 6 - 2
    assert SPL.worker_count_staggered(3.0, 3.0, 15.0, 24) == SPL.worker_count(3.0, 15.0, 24) == 4
    assert SPL.worker_count_staggered(3.0, None, 15.0, 24) == SPL.worker_count(3.0, 15.0, 24)
    assert SPL.worker_count_staggered(3.0, 1.0, None, 24) == 1 and SPL.worker_count_staggered(3.0, 1.0, 15.0, None) == 1
    with pytest.raises(SPL.ParallelRefused, match="transient bound"):
        SPL.worker_count_staggered(3.4, 1.2, 5.0, 24)                     # 5 - 2 < 3.4
    with pytest.raises(SPL.ParallelRefused, match="mis-measurement"):
        SPL.worker_count_staggered(1.0, 2.0, 15.0, 24)
    for bad in ((0.0, 1.0), (3.0, 0.0), (float("nan"), 1.0), (3.0, float("inf"))):
        with pytest.raises(SPL.ParallelRefused):
            SPL.worker_count_staggered(*bad, 15.0, 24)


def test_the_plateau_counts_are_the_designs_neighbourhoods_from_the_space_alone():
    """Q-273 (4): for each design, the centre, its tested neighbours inside the bounds and its categoricals read beside
    (hand-counted on the toy space: the centre 1 + 8 + 2, the corner, each real and the integer at their lower bound,
    1 + 4 + 2); the most and the mean over the designs; the space's bound one plus k_max; under the `tested` mode the
    same reads (the categoricals tested instead of beside); the twins' most the declared count and no mean."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import search_toys as TY

    from extended import plateau as PL

    sp = TY.toy_space()
    steps = {"x1": 0.05, "x2": 0.05, "x3": 0.05, "n": 1, "c": PL.CELLS}
    centre = {"x1": 0.5, "x2": 0.5, "x3": 0.5, "n": 4, "c": "b"}
    corner = {"x1": 0.0, "x2": 0.0, "x3": 0.0, "n": 1, "c": "a"}
    for mode, tested, beside in ((PL.BESIDE, (8, 4), (2, 2)), (PL.TESTED, (10, 6), (0, 0))):
        rule = PL.PlateauRule(steps=steps, radius=1, tolerance_se=3.0, margin=0.0, side="worse", min_share=1.0,
                              min_neighbours=1, min_per_lever=1, categoricals=mode)
        got = PI.plateau_counts(sp, [centre, corner], rule, twins=4)
        assert (got["tested_max"], got["beside_max"]) == (tested[0], beside[0]), (mode, got)
        assert got["reads_max"] == 11 and got["reads_mean"] == 9.0 and got["designs"] == 2
        assert got["space_bound"] == 11 and got["twins_max"] == 4 and got["twins_mean"] is None
        assert got["rows"]["plateau_reads"]["reads_mean"] == 9.0 and got["rows"]["twins"] == {"max": 4.0}
    with pytest.raises(PI.PilotRefused):
        PI.plateau_counts(sp, [], rule, twins=4)


# ------------------------------------------------------------------------------------------------ Q-275


ALIASES = ("PI", "FP")                  # the names a test file gives the loaded `scripts/f13_pilot.py`


def _reaches_preflight(call: ast.Call) -> bool:
    """A call of `<alias>.preflight`, or of `<alias>.main` with any argument but a literal list asking `--help`
    (argparse exits before the pre-flight)."""
    f = call.func
    if not (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ALIASES):
        return False
    if f.attr == "preflight":
        return True
    if f.attr != "main":
        return False
    a = call.args[0] if call.args else None
    return not (isinstance(a, ast.List) and any(isinstance(x, ast.Constant) and x.value == "--help" for x in a.elts))


def _redirects(call: ast.Call) -> bool:
    """`_results_elsewhere(...)`, or `monkeypatch.setattr(extended, "RESULTS_DIR", ...)` (the m-1 test's own)."""
    f = call.func
    if isinstance(f, ast.Name) and f.id == "_results_elsewhere":
        return True
    return (isinstance(f, ast.Attribute) and f.attr == "setattr" and len(call.args) >= 2
            and isinstance(call.args[1], ast.Constant) and call.args[1].value == "RESULTS_DIR")


def _preflight_callers(text: str | None = None) -> dict[str, tuple[int | None, int]]:
    """The tests of a file (this one, or `text`'s) that can reach the pre-flight (`_reaches_preflight`), by name, in
    their order -- read from the file's own syntax tree, so a new caller is found without a list kept by hand -- each
    with the line of its first redirect of the results folder (`_redirects`; None without one) and of its first call
    reaching the pre-flight."""
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8") if text is None else text)
    out = {}
    for fn in tree.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_")):
            continue
        calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
        reach = [n.lineno for n in calls if _reaches_preflight(n)]
        if reach:
            red = [n.lineno for n in calls if _redirects(n)]
            out[fn.name] = (min(red) if red else None, min(reach))
    return out


def _other_callers() -> dict[str, dict[str, tuple[int | None, int]]]:
    """Q-276 (the review's r-1): the same scan over every other `tests/*.py` that loads `scripts/f13_pilot.py` (its
    text names the file), by file name -- a caller outside this file is found without a list kept by hand."""
    out = {}
    for f in sorted(Path(__file__).resolve().parent.glob("test_*.py")):
        if f.name == Path(__file__).name:
            continue
        text = f.read_text(encoding="utf-8")
        if "f13_pilot" not in text:
            continue
        got = _preflight_callers(text)
        if got:
            out[f.name] = got
    return out


#: the four pre-flight state tests the re-read's n-1 named
STATE_TESTS = ("test_the_preflight_refuses_cheaply_without_s1",
               "test_the_preflight_refuses_cheaply_with_s1_before_the_map_is_cited",
               "test_the_preflight_holds_cheaply_on_the_work_it_does_in_every_tree",
               "test_the_preflight_holds_cheaply_on_the_real_s1_and_the_cited_map")


def _call_test(name: str, tmp_path: Path) -> str:
    """Run this file's test `name` with a monkeypatch of its own (undone after it) and a fresh folder: 'passed',
    'skipped', or the failure's text."""
    fn = globals()[name]
    folder = Path(tmp_path) / name
    folder.mkdir(parents=True, exist_ok=True)
    with pytest.MonkeyPatch.context() as mp:
        kw = {"monkeypatch": mp, "tmp_path": folder}
        try:
            fn(**{k: v for k, v in kw.items() if k in inspect.signature(fn).parameters})
        except pytest.skip.Exception:
            return "skipped"
        except AssertionError as e:
            return f"failed: {str(e)[:200]}"
    return "passed"


def test_a_committed_pilot_result_breaks_no_preflight_test(monkeypatch, tmp_path):
    """Q-275 (the re-read's n-1): a pilot result committed in place -- here a temporary tree's `results/` holding the
    default run's csv and manifest, made the package's results folder -- arms the pre-flight's refusal of an existing
    result (the trap: the default name refuses there); the four state tests still pass (or skip by their own reason,
    the real-input one in a tree without S1), and every test of this file that can reach the pre-flight (found by
    `_preflight_callers`, the four among them) redirects its results folder before its first call. The mutant
    dropping the redirect (`_results_elsewhere` a no-op) fails each state test that ran: killed."""
    import extended

    tree = tmp_path / "tree" / "results"
    tree.mkdir(parents=True)
    for x in PI.result_paths(PI.RESULT, tree):
        x.write_text("a pilot result committed in place (a stand-in)", encoding="utf-8")
    monkeypatch.setattr(extended, "RESULTS_DIR", tree)
    trapped = PI.preflight()                                                      # the trap is armed
    assert not trapped["holds"] and "exists" in trapped["why"][0], trapped
    callers = _preflight_callers()
    assert set(STATE_TESTS) <= set(callers), sorted(callers)
    late = {n: v for n, v in callers.items() if n != "test_a_committed_pilot_result_breaks_no_preflight_test"
            and (v[0] is None or v[0] > v[1])}
    assert late == {}, late                                  # every caller redirects before its first call
    got = {n: _call_test(n, tmp_path / "fixed") for n in STATE_TESTS}
    assert all(v in ("passed", "skipped") for v in got.values()), got
    assert all(got[n] == "passed" for n in STATE_TESTS[:3]), got
    monkeypatch.setitem(globals(), "_results_elsewhere", lambda mp, tmp: None)    # the mutant: no redirect
    dropped = {n: _call_test(n, tmp_path / "mutant") for n in STATE_TESTS if got[n] == "passed"}
    assert all(v.startswith("failed") for v in dropped.values()), dropped


def test_the_preflight_with_its_route_cache_dropped_is_caught(monkeypatch, tmp_path):
    """Q-275 (the re-read's n-2): the mutant undoing the speed fix's route-space cache (`route_spaces` building once a
    design, as before Q-273 part 2) asks the build again for a slot set already built on the holding pre-flight:
    the state-three test's count (`len(builds) == len(set(builds))`) refuses it -- killed, at no extra CPU (the
    counter's memo serves the repeats)."""
    import survey_route_world as RW

    import extended.survey_parts as SP

    _results_elsewhere(monkeypatch, tmp_path)
    _block_with_map(monkeypatch, "removed")
    builds = _route_space_builds(monkeypatch)
    monkeypatch.setattr(PI, "route_spaces", lambda designs, build=None: [SP.route_space(SP.slots_of(d))
                                                                       for d in designs])
    with RW.s1_loaded():
        pf = PI.preflight()
    assert pf["holds"], pf["why"]                          # the mutant's outputs are the same: only the count sees it
    assert len(builds) == PI.PILOT_DESIGNS_MAX and len(set(builds)) < len(builds), (len(builds), len(set(builds)))


def test_the_in_call_peak_is_sampled_during_the_call_and_exact_when_the_mark_rises():
    """Q-275 (the re-read's n-3): a call whose commit spikes and falls before it returns -- the reading after it sees
    the fall only -- has its spike in `call_peak_private_mb`, sampled during the call (`CommitSampler`); the mutant
    without the sampler (`sample_s=None`) misses it: killed. When the process's high-water mark rises inside the call,
    the in-call peak is that mark, exactly (`call_peak_exact` 1); the sampler's thread is gone after the call; a bad
    interval refuses."""
    import threading

    def spiking(wait_s):
        level = {"v": 100.0}
        high = threading.Event()

        def now():
            v = level["v"]
            if v >= 900.0:
                high.set()
            return v

        def fn():
            level["v"] = 900.0
            high.wait(wait_s)
            level["v"] = 150.0
        return now, fn

    threads = threading.active_count()
    now, fn = spiking(10.0)
    _, rows = PI.timed_call(PI.Timers(), fn, label="design:reread", units=1, seeds=1, starts=1, peak=lambda: 1.0,
                            now=now, now_peak=lambda: 1000.0, emit=None, sample_s=0.001)
    got = {r["metric"]: r["value"] for r in rows}
    assert got["private_mb"] == 150.0 and got["call_peak_private_mb"] == 900.0, got
    assert got["call_peak_exact"] == 0.0 and got["call_peak_samples"] >= 2
    assert threading.active_count() == threads
    now, fn = spiking(0.05)                                 # the mutant: no sampler, the spike is missed
    _, rows = PI.timed_call(PI.Timers(), fn, label="design:reread", units=1, seeds=1, starts=1, peak=lambda: 1.0,
                            now=now, now_peak=lambda: 1000.0, emit=None, sample_s=None)
    got = {r["metric"]: r["value"] for r in rows}
    assert got["call_peak_private_mb"] == 150.0 < 900.0 and got["call_peak_samples"] == 0
    marks = iter((500.0, 950.0))                             # the high-water mark rose inside the call: exact
    _, rows = PI.timed_call(PI.Timers(), lambda: None, label="world", units=0, seeds=0, starts=0, peak=lambda: 1.0,
                            now=lambda: 150.0, now_peak=lambda: next(marks), emit=None, sample_s=None)
    got = {r["metric"]: r["value"] for r in rows}
    assert got["call_peak_private_mb"] == 950.0 and got["call_peak_exact"] == 1.0
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(PI.PilotRefused, match="interval"):
            PI.CommitSampler(lambda: 1.0, bad)


def test_the_in_call_peaks_are_written_by_size_exploratory_and_at_the_measured_sizes(tmp_path):
    """Q-275 (n-3, n-4): `measure(now=...)` writes every timed call's in-call peak; `summary` writes each size's
    largest (and `all`, the world's and the tables' included) in GB under `EXPLORATORY` and `MEASURED`, and reads no
    count on them (the count of record and the staggered count unchanged by them)."""
    marks = iter(range(1, 1000))
    rows, _ = PI.measure(Runner(passing={0}), lambda d: dict(d), [{"i": 0}], Gate(), PI.protocols(PI.block()),
                         starts_of=lambda p: 7, peak=lambda: 1.0, timers=PI.Timers(), scratch=tmp_path,
                         fresh_paths=FRESH, now=lambda: float(next(marks)) * 1024.0, now_peak=lambda: 1.0)
    calls = {r["label"] for r in rows if r["kind"] == "call"}
    peaks = {r["label"] for r in rows if r["metric"] == "call_peak_private_mb"}
    assert peaks == calls
    want = PI.in_call_peaks(rows)
    assert set(want) == {*PI.SIZES, "all"} and want["all"] == max(want.values())
    by = {}
    for r in rows:
        if r["metric"] == "call_peak_private_mb":
            by.setdefault(r["label"].rsplit(":", 1)[-1], []).append(r["value"] / 1024.0)
    assert all(want[s] == max(by[s]) for s in PI.SIZES)
    rows2, sz = _memory_rows()
    rows2 += [dict(kind="call", label="design:reread", metric="call_peak_private_mb", value=5120.0),
              dict(kind="call", label="world", metric="call_peak_private_mb", value=6144.0)]
    seen = []
    got = PI.summary(rows2, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                     worker_count=lambda *a: seen.append(a) or 3, worker_count_staggered=lambda *a: seen.append(a) or 2)
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert v[(f"{PI.EXPLORATORY}/in_call_peak:reread:{PI.MEASURED}", "private_gb_a_worker")] == 5.0
    assert v[(f"{PI.EXPLORATORY}/in_call_peak:all:{PI.MEASURED}", "private_gb_a_worker")] == 6.0
    assert seen == [(3.0, 11.0, 12), (3.0, 2900.0 / 1024.0, 11.0, 12)]          # no count read on the in-call peaks


def test_the_plan_states_each_sizes_units_and_the_reread_multiplier(tmp_path, capsys, monkeypatch):
    """Q-275 (the re-read's n-4): `plan` gives each size's seeds, starts and units at the run's stride, and the
    re-read part's multiplier over the deciding part's -- the block's re-read seeds over its deciding seeds, whatever
    the stride; `measure` prints it as one `pilot-plan:` line before the first table is read; the help states the
    multiplier read from the block (a block that does not read: the same sentence without numbers)."""
    b = PI.block()
    sz = PI.sizes(b)
    for stride in (1, 64):
        prot = PI.protocols(b, stride, 8)
        pl = PI.plan(prot, starts_of=lambda p: 1000 // p.starts[0] + 1)
        for size in PI.SIZES:
            s = pl["sizes"][size]
            assert s["units"] == s["seeds"] * s["starts"] and s["seeds"] == len(prot[size].seeds)
        assert pl["reread_over_deciding"] == sz["reread_seeds"] / sz["deciding_seeds"]
        S = b["protocol"]["start_stride"]                      # Q-290: the run's stride on the declared one
        assert pl["sizes"]["reread"]["starts"] == pl["sizes"]["deciding"]["starts"] == 1000 // (stride * S) + 1
        assert pl["units"] == sum(s["units"] for s in pl["sizes"].values())
    rn = Runner(passing={0})
    lines = []

    def printing(line):                                    # the plan's printer, its line noted among the runner's calls
        lines.append(line)
        rn.calls.append(("printed", line[:len(PI.PLAN_LINE)]))
    monkeypatch.setattr(PI, "print_line", printing)
    PI.measure(rn, lambda d: dict(d), [{"i": 0}], Gate(), PI.protocols(b), starts_of=lambda p: 7, peak=lambda: 1.0,
               timers=PI.Timers(), scratch=tmp_path, fresh_paths=FRESH)
    monkeypatch.undo()
    plans = [ln for ln in lines if ln.startswith(PI.PLAN_LINE)]
    assert len(plans) == 1
    assert rn.calls.index(("printed", PI.PLAN_LINE)) < rn.calls.index(("table_keys", 0)), rn.calls[:4]
    got = json.loads(plans[0][len(PI.PLAN_LINE):])
    assert got["sizes"]["reread"]["units"] == 7 * sz["reread_seeds"]
    text = " ".join(PI.reread_multiplier_text(b).split())
    assert f"{sz['reread_seeds']} seeds a start against the deciding size's {sz['deciding_seeds']}" in text
    assert "divides both" in text
    _results_elsewhere(monkeypatch, tmp_path)
    read = []                                                # Q-276 (r-3): the block is read for `--help` only
    real_block = PI.block
    PI.block = lambda root=PI.ROOT: read.append(root) or real_block(root)
    try:
        PI.main(["--preflight", "--result", "f13_pilot_cost_R10"])   # a refused name: the parser only, no block read
        assert read == [], read
        capsys.readouterr()
        with pytest.raises(SystemExit):
            PI.main(["--help"])
        assert read, "--help must read the block for the multiplier"
    finally:
        PI.block = real_block
    with pytest.raises(SystemExit):
        PI.main(["--help"])
    assert "against the deciding size's" in " ".join(capsys.readouterr().out.split())
    assert "seeds a start against" in " ".join(PI.reread_multiplier_text({"broken": True}).split())


def test_the_result_rows_are_a_closed_list_and_the_only_run_statistic_is_the_screen_runs_bytes(tmp_path):
    """Q-275 (the re-read's n-6): every row the pilot writes -- `measure`'s, `summary`'s and the run's wall, here on
    the synthetic runner with every reading on -- is on `ROWS_ALLOWED` (kind, label, metric), and `main` checks the
    list before `write_result`; a planted statistic is caught, whether a new kind, a call row's value, a projection
    of an outcome or a run's bytes at the re-read size. The bytes rows are the **screen** run's (`sizes_of_run` of the
    design run at the screen size; a runner whose run grows with its seeds tells the sizes apart)."""

    class Growing(Runner):
        def design_run(self, sch, p):
            from extended import survey_screen as SCR

            self.calls.append(("design_run", sch["i"], len(p.seeds)))
            return Out("h", {f"d|{i}": list(range(50)) for i in range(len(p.seeds))}, SCR.Deferred(self._real))

    prot = PI.protocols(PI.block())
    rn = Growing(passing={0})
    rows, _ = PI.measure(rn, lambda d: dict(d), [{"i": 0}], Gate(), prot, starts_of=lambda p: 7,
                         peak=lambda: 1024.0, timers=PI.Timers(), scratch=tmp_path, fresh_paths=FRESH,
                         now=lambda: 900.0, now_peak=lambda: 950.0)
    counts = {"space_bound": 11, "reads_mean": 6.5,
              "rows": {"plateau_reads": {"designs": 8.0, "reads_max": 9.0, "reads_mean": 6.5, "tested_mean": 4.0,
                                         "beside_mean": 1.5, "space_bound": 11.0, "declared_bound": 76.0},
                       "twins": {"max": 4.0}}}
    from extended import survey_parallel as SPL

    sz = PI.sizes(PI.block())
    rows += PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                       worker_count=SPL.worker_count, worker_count_staggered=SPL.worker_count_staggered,
                       counts=counts)
    rows += [dict(kind="run", label="pilot", metric="wall_s", value=1.0)]
    assert PI.row_problems(rows) == []
    assert {r["kind"] for r in rows} == {"call", "check", "bytes", "projection", "machine", "count", "run"}
    for plant in (dict(kind="outcome", label="design:reread", metric="composite", value=1.0),
                  dict(kind="call", label="design:reread", metric="pass_rate", value=0.5),
                  dict(kind="projection", label="lift:w1", metric="seconds", value=1.0),
                  dict(kind="bytes", label="with_positions:reread", metric="pickled", value=1.0),
                  dict(kind="machine", label="design:reread", metric="workers", value=1.0)):
        assert PI.row_problems(rows + [plant]) == [f"{plant['kind']} {plant['label']!r} {plant['metric']!r}"]
    screen = PI.sizes_of_run(rn.design_run({"i": 0}, prot["screen"]))
    reread = PI.sizes_of_run(rn.design_run({"i": 0}, prot["reread"]))
    wrote = {(r["label"], r["metric"]): r["value"] for r in rows if r["kind"] == "bytes"}
    assert wrote == {(r["label"], r["metric"]): r["value"] for r in screen}
    assert wrote != {(r["label"], r["metric"]): r["value"] for r in reread}         # the sizes told apart


def test_the_log_lines_and_the_parameters_are_held_to_closed_lists_too(monkeypatch, tmp_path, capsys):
    """Q-276 (the Q-275 review's r-4): the closed list covers the log's `pilot-call:` lines (`call_line` refuses a row
    off the list, so a planted statistic never prints), the `pilot-plan:` line's keys and the manifest's parameters'
    keys (`main` refuses before `write_result`). Plants: a call row's pass rate, a plan size's `pass_rate` key, a
    parameter `reread_pass_rate`; a real plan and the real parameters pass. The limit is stated in the docstring."""
    ok = [dict(kind="call", label="world", metric="wall_s", value=1.0)]
    assert PI.call_line(ok).startswith(PI.CALL_LINE)
    for plant in (dict(kind="call", label="design:reread", metric="pass_rate", value=0.5),
                  dict(kind="call", label="design:other", metric="wall_s", value=0.5)):
        with pytest.raises(PI.PilotRefused, match="r-4"):
            PI.call_line([plant])
    prot = PI.protocols(PI.block())
    good = PI.plan(prot, lambda p: 7)
    assert PI.plan_problems(good) == [] and PI.plan_problems({}) == []
    bad = {**good, "sizes": {**good["sizes"], "reread": {**good["sizes"]["reread"], "pass_rate": 0.5}}}
    assert PI.plan_problems(bad) == ["plan size 'reread' key 'pass_rate'"]
    assert PI.plan_problems({**good, "lift": 1.0}) == ["plan key 'lift'"]
    params = {k: None for k in PI.PARAMS_ALLOWED}
    params["plan"] = good
    assert PI.param_problems(params) == []
    assert PI.param_problems({**params, "reread_pass_rate": 0.4}) == ["parameter 'reread_pass_rate'"]
    assert PI.param_problems({**params, "plan": bad}) == ["plan size 'reread' key 'pass_rate'"]
    assert "reviewed, not guarded" in PI.param_problems.__doc__ and "outcome statistic" in PI.__doc__
    # `main` itself: the stubs of the closed-list test, parameters with one planted key
    import extended.results as XR
    import extended.survey_parts as SP
    import extended.survey_reading as RD

    _results_elsewhere(monkeypatch, tmp_path)
    world = types.SimpleNamespace(dates=["2020-01-02"])
    info = {"design_index": 0, "design_id": "x", "design": {}, "table_reasons": [], "plan": good}
    monkeypatch.setattr(PI, "preflight", lambda result=PI.RESULT: {"holds": True})
    monkeypatch.setattr(PI, "designs", lambda space, seed, n: [{}])
    monkeypatch.setattr(PI, "summary", lambda *a, **k: [])
    monkeypatch.setattr(PI, "machine", lambda: {"cores": 1, "available_gb": 1.0})
    for name in ("make_space", "make_gate", "load_stops"):
        monkeypatch.setattr(SP, name, lambda *a, **k: object())
    monkeypatch.setattr(SP, "make_schedule", lambda *a, **k: (lambda d: dict(d)))
    monkeypatch.setattr(SP, "make_runner", lambda *a, **k: types.SimpleNamespace(world=world))
    monkeypatch.setattr(RD, "starts_of", lambda dates, p: [0])
    monkeypatch.setattr(PI, "measure", lambda *a, **k: (list(ok), dict(info)))
    written = []
    monkeypatch.setattr(XR, "write_result", lambda df, name, **k: written.append((name, k["parameters"])))
    assert PI.main(["--result", "f13_pilot_cost_stub"]) == 0 and len(written) == 1
    written.clear()
    monkeypatch.setattr(PI, "PARAMS_ALLOWED", PI.PARAMS_ALLOWED - {"task"})       # a key the list does not hold
    capsys.readouterr()
    assert PI.main(["--result", "f13_pilot_cost_stub"]) == 1 and written == []
    assert "parameter 'task'" in capsys.readouterr().out


def test_main_refuses_a_row_off_the_closed_list_before_any_file_is_written(monkeypatch, tmp_path, capsys):
    """Q-275 (n-6), `main` itself: on stubs standing in for every heavy step (the pre-flight held, the space, the
    runner, the measurement, the summary and `write_result`), a measurement whose rows carry one statistic off the
    closed list makes `main` exit 1, the refusal naming the row, and `write_result` is never called; the same rows
    without it are written once. The mutant that skips the check writes the planted row: killed by the first half."""
    import extended.results as XR
    import extended.survey_parts as SP
    import extended.survey_reading as RD

    _results_elsewhere(monkeypatch, tmp_path)
    good = [dict(kind="call", label="world", metric="wall_s", value=1.0)]
    plant = dict(kind="call", label="design:reread", metric="pass_rate", value=0.5)
    world = types.SimpleNamespace(dates=["2020-01-02"])
    info = {"design_index": 0, "design_id": "x", "design": {}, "table_reasons": [], "plan": {}}
    monkeypatch.setattr(PI, "preflight", lambda result=PI.RESULT: {"holds": True})
    monkeypatch.setattr(PI, "designs", lambda space, seed, n: [{}])
    monkeypatch.setattr(PI, "summary", lambda *a, **k: [])
    monkeypatch.setattr(PI, "machine", lambda: {"cores": 1, "available_gb": 1.0})
    for name in ("make_space", "make_gate", "load_stops"):
        monkeypatch.setattr(SP, name, lambda *a, **k: object())
    monkeypatch.setattr(SP, "make_schedule", lambda *a, **k: (lambda d: dict(d)))
    monkeypatch.setattr(SP, "make_runner", lambda *a, **k: types.SimpleNamespace(world=world))
    monkeypatch.setattr(RD, "starts_of", lambda dates, p: [0])
    written = []
    monkeypatch.setattr(XR, "write_result", lambda df, name, **k: written.append((name, df.copy())))
    for rows, code in ((good + [plant], 1), (good, 0)):
        monkeypatch.setattr(PI, "measure", lambda *a, _rows=rows, **k: (list(_rows), dict(info)))
        assert PI.main(["--result", "f13_pilot_cost_stub"]) == code
    out = capsys.readouterr().out
    assert "outside the closed list" in out and "pass_rate" in out
    assert len(written) == 1 and written[0][0] == "f13_pilot_cost_stub"
    assert set(written[0][1]["metric"]) == {"wall_s"}


PLUGIN = """import os
from pathlib import Path

import pytest


def pytest_configure(config):
    import extended

    extended.RESULTS_DIR = Path(os.environ["S2X_PLANTED_RESULTS"])
"""


def test_every_preflight_caller_in_every_test_file_redirects_its_results_folder(monkeypatch, tmp_path):
    """Q-276 (the Q-275 review's r-1): n-1's guard reaches past this file. (1) Every test of any `tests/test_*.py`
    that loads the pilot and can reach the pre-flight redirects the results folder before its first call (the scan
    `_other_callers`), `test_q264_round6.py`'s among them, and the scan finds it. (2) The mutant -- that file's text
    with its redirect removed -- is flagged late. (3) With a pilot result committed in place under its default name
    as the package's results folder (a pytest plugin of this test's own, in a subprocess), every such caller still
    passes."""
    import subprocess

    others = _other_callers()
    assert "test_q264_round6.py" in others and "test_n3_the_pilots_preflight_reports_each_candidates_steppable_levers"         in others["test_q264_round6.py"], sorted(others)
    late = {(f, n): v for f, d in others.items() for n, v in d.items() if v[0] is None or v[0] > v[1]}
    assert late == {}, late
    here = Path(__file__).resolve().parent
    src = (here / "test_q264_round6.py").read_text(encoding="utf-8")
    assert 'monkeypatch.setattr(extended, "RESULTS_DIR", folder)' in src
    mutant = src.replace('monkeypatch.setattr(extended, "RESULTS_DIR", folder)', "pass")
    flagged = {n for n, v in _preflight_callers(mutant).items() if v[0] is None or v[0] > v[1]}
    assert flagged == {"test_n3_the_pilots_preflight_reports_each_candidates_steppable_levers"}, flagged
    planted = tmp_path / "planted_results"
    planted.mkdir()
    import extended

    monkeypatch.setattr(extended, "RESULTS_DIR", planted)
    for x in PI.result_paths(PI.RESULT):
        x.write_text("a pilot result committed in place (a stand-in)", encoding="utf-8")
    plug = tmp_path / "plug"
    plug.mkdir()
    (plug / "s2x_planted_results.py").write_text(PLUGIN, encoding="utf-8")
    env = {**os.environ, "S2X_PLANTED_RESULTS": str(planted), "PYTHONPATH": str(plug), "OMP_NUM_THREADS": "1"}
    for f, d in others.items():
        ids = [f"tests/{f}::{n}" for n in d]
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                            "-p", "s2x_planted_results", *ids], cwd=here.parent, env=env, capture_output=True,
                           text=True, timeout=900)
        assert r.returncode == 0, (f, r.stdout[-1500:], r.stderr[-500:])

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
  worker count with its transient refusal (3).
"""
from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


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
    _, rows = PI.timed_call(tm, lambda: (ns.outer(), setattr(clk, "t", clk.t + 0.5)), label="x", units=10, seeds=2,
                            starts=5, peak=lambda: 123.0)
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
    assert sz["survey"] == b["survey"]["n"] and sz["batch"] == b["rounds"]["batch"]
    assert sz["screen_rounds"] == len(b["screen"]["roles"]) - 1 and sz["k_max"] == SP.K_MAX_DECLARED
    prot = PI.protocols(b)
    assert tuple(prot["screen"].seeds) == SVS.screen_range(sz["screen_seeds"])
    assert tuple(prot["deciding"].seeds) == SVS.index_range("deciding")
    assert tuple(b["plateau"]["seeds"]) == SVS.plateau_range() and sz["plateau_seeds"] == len(SVS.plateau_range())
    assert prot["screen"].starts == (b["screen"]["start_stride"], 0) and prot["deciding"].starts == (1, 0)
    assert PI.protocols(b, 4)["deciding"].starts == (4, 0)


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
    plateau = 5 * (1.5 + u_p * 0.1) + u_p * 0.4           # Q-273 (1): the design arm only, no real path
    stress = 1 * 2 * u_d * 0.1
    for w in (1, 2):
        assert v[(f"screen:w{w}", "seconds")] == pytest.approx(screen / w)
        assert v[(f"deciding:w{w}", "seconds")] == pytest.approx(deciding / w)
        assert v[(f"reread:w{w}", "seconds")] == pytest.approx(reread / w)
        assert v[(f"plateau:w{w}", "seconds")] == pytest.approx(plateau / w)
        assert v[(f"stress:w{w}", "seconds")] == pytest.approx(stress / w)
        tot = (screen + deciding + reread + plateau + stress) / w + 100.0 * (w + 1) / 2   # Q-273 (3): staggered loads
        assert v[(f"total:w{w}", "seconds")] == pytest.approx(tot)
        assert v[(f"total:w{w}", "hours")] == pytest.approx(tot / 3600.0)
    assert v[("screen:w1", "readings")] == 14 and v[("plateau:w1", "readings")] == 5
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
                "real:screen", "baselines:screen", "design:deciding", "real:deciding", "baselines:deciding"):
        assert lab in labels, lab
    units = {r["label"]: r["value"] for r in rows if r["metric"] == "units"}
    assert units["design:screen"] == 7 * len(prot["screen"].seeds)
    assert units["design:deciding"] == 7 * len(prot["deciding"].seeds)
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


def test_the_preflight_refuses_cheaply_without_s1_and_holds_with_it(monkeypatch):
    """Three states: S1 absent (refused, S1 named); S1 present but the map not yet cited (refused, the map's clean run
    named: E-352, a tree holding S1 before the map's run); S1 present and the map cited (holds). **Cheaply** (Q-273
    (6)): it loads no world and authorises no bar (`_world_loads`: none of the doors used), and its own CPU seconds
    stay under the bound -- the process's work, which a loaded machine does not stretch as it stretches the wall
    (the wall's seconds, which failed in a hook under shared load, E-365, are reported beside and not asserted)."""
    loads = _world_loads(monkeypatch)
    pf = PI.preflight()
    cites = PI.block()["parts"]["space"]["params"]
    uncited = any(str(cites[k]["sha256"]).startswith("<") for k in ("resolution", "stops"))
    if (ROOT / "results" / "s1_range.csv").is_file() and uncited:
        assert not pf["holds"] and len(pf["why"]) == 1 and "is not cited" in pf["why"][0], pf
    elif (ROOT / "results" / "s1_range.csv").is_file():
        assert pf["holds"], pf["why"]
        from extended import survey_seeds as SVS

        assert pf["role"] == SVS.PILOT_ROLE and pf["seed"] == int(SVS.pilot_coin()[0])
        assert pf["candidates"] == PI.PILOT_DESIGNS_MAX
    else:
        assert not pf["holds"] and len(pf["why"]) == 1 and "S1 does not load" in pf["why"][0], pf
    assert loads == [], loads
    assert pf["cpu_seconds"] < 120 and pf["seconds"] >= 0
    assert PI.main(["--preflight"]) == (0 if pf["holds"] else 1)
    assert loads == [], loads


def test_a_preflight_that_loads_the_world_is_caught(monkeypatch):
    """Q-273 (6)'s positive control: a pre-flight mutated to load the world at its start (before any state's refusal,
    so in every tree) is seen by the sentinels; so is one that authorises the bars."""
    from extended import search_cut as SC
    from extended import survey_reading as RD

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
         "design:deciding", "real:deciding", "baselines:deciding"]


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


def test_the_thinned_screen_and_the_deciding_stride_read_every_kth_declared_start():
    """Q-264 round 9 (4): `--screen-thin K` reads every K-th of the declared screen's starts (its stride times K, its
    offset kept), `--deciding-stride S` every S-th start; each below 1 refuses; the declared sizes are (1, 1)."""
    b = PI.block()
    d = PI.protocols(b)
    t = PI.protocols(b, 32, 4)
    assert t["screen"].starts == (d["screen"].starts[0] * 4, d["screen"].starts[1])
    assert t["deciding"].starts == (32, 0) and d["deciding"].starts == (1, 0)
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


def test_each_call_reports_its_current_memory_beside_its_peak_when_asked():
    """Q-273 (3): with `now`, every timed call carries `ws_mb` (the process's current memory after it) beside its
    `peak_mb`, in its rows and its `pilot-call:` line; without `now`, no such row (the rows before Q-273)."""
    lines = []
    _, rows = PI.timed_call(PI.Timers(), lambda: None, label="world", units=0, seeds=0, starts=0,
                            peak=lambda: 900.0, now=lambda: 250.0, emit=lines.append)
    got = {r["metric"]: r["value"] for r in rows}
    assert got["peak_mb"] == 900.0 and got["ws_mb"] == 250.0
    assert json.loads(lines[0][len(PI.CALL_LINE):])["ws_mb"] == 250.0
    _, rows = PI.timed_call(PI.Timers(), lambda: None, label="world", units=0, seeds=0, starts=0, peak=lambda: 1.0,
                            emit=None)
    assert "ws_mb" not in {r["metric"] for r in rows}


def test_the_measurement_reads_the_memory_after_the_world_and_after_the_first_reading(tmp_path):
    """Q-273 (3): `measure(now=...)` reads the current memory after every timed call; `steady_gb` is the larger of the
    readings after the world's load and after the first reading (`STEADY_AFTER`), never a later call's."""
    marks = iter(range(1, 1000))
    seen = {}

    def now():
        return float(next(marks)) * 1024.0

    rows, _ = PI.measure(Runner(passing={0}), lambda d: dict(d), [{"i": 0}], Gate(), PI.protocols(PI.block()),
                         starts_of=lambda p: 7, peak=lambda: 1.0, timers=PI.Timers(), scratch=tmp_path,
                         fresh_paths=FRESH, now=now)
    for r in rows:
        if r["metric"] == "ws_mb":
            seen[r["label"]] = r["value"] / 1024.0
    assert set(PI.STEADY_AFTER) <= set(seen) and len(seen) >= 8
    assert PI.steady_gb(rows) == max(seen[k] for k in PI.STEADY_AFTER) < max(seen.values())
    assert PI.steady_gb([r for r in rows if r["metric"] != "ws_mb"]) is None


def test_the_staggered_count_reads_the_steady_memory_and_its_refusal_is_reported(capsys):
    """Q-273 (3): the summary's steady memory and E-320 (4)'s count read on it with staggered loads
    (`worker_count_staggered(peak, steady, available, cores)`), labelled `MEASURED`, T at that count and one less; a
    refusal of the count (the transient bound) is printed and its rows NaN, the rest of the summary kept."""
    import math

    rows, sz = _summary_inputs()
    rows += [dict(kind="call", label="world", metric="ws_mb", value=1536.0),
             dict(kind="call", label="design:screen", metric="ws_mb", value=2048.0),
             dict(kind="call", label="baselines:deciding", metric="ws_mb", value=2900.0)]
    seen = []

    def staggered(peak_gb, steady_gb, available_gb, cores):
        seen.append((peak_gb, steady_gb, available_gb, cores))
        return 9

    got = PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                     worker_count=lambda *a: 5, worker_count_staggered=staggered)
    assert seen == [(3.0, 2.0, 11.0, 12)]
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert v[(f"steady:{PI.MEASURED}", "steady_gb_a_worker")] == 2.0
    assert v[(f"e320_4_staggered:{PI.MEASURED}", "workers")] == 9.0
    assert v[(f"e320_4_staggered_less_main:{PI.MEASURED}", "workers")] == 8.0
    assert {lab for lab, met in v if lab.startswith("total:") and met == "hours"} == {
        f"total:w{w}" for w in (1, 2, 4, 5, 8, 9)}

    def refusing(*a):
        from extended import survey_parallel as SPL

        raise SPL.ParallelRefused("REFUSED (the transient bound): planted")

    got = PI.summary(rows, sz, {"cores": 12, "available_gb": 11.0}, screen_starts=3, all_starts=6, stress_arms=2,
                     worker_count=lambda *a: 5, worker_count_staggered=refusing)
    v = {(r["label"], r["metric"]): r["value"] for r in got}
    assert math.isnan(v[(f"e320_4_staggered:{PI.MEASURED}", "workers")]) and v[(f"e320_4:{PI.MEASURED}", "workers")] == 5
    assert "the transient bound" in capsys.readouterr().out


def test_the_staggered_worker_count_is_the_steady_memory_plus_one_transient():
    """Q-273 (3): min(cores - 2, floor((available - 2 - (peak - steady)) / steady)), at least one; the transient bound a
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

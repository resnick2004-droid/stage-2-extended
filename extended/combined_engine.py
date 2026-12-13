"""Q-297b part 2 (E-414 (2)): **the combined survey's engine side** -- the runner the family reads through, each size's
protocol from the run spec, the rule's scoring of an arm into a `combined_survey.Reading`, and the engine-backed reader
`combined_survey.run_procedure` walks.

    from extended import combined_engine as CE
    rn = CE.CombinedRunner(side_rules=RN.SIDE_RULES, source_params=PARAMS)   # the family's coin role and one band
    p = CE.size_protocol(spec, "deciding")          # SEED-1's indices 0 to 15 on every 5th start of 2020-2023
    sc = CE.Scorer(W, objective, sessions_left)     # W42-R2's composite and limits by the rule's own functions
    rd = CE.EngineReader(rn, spec, sc, base_design=base, gate=gate, checks=(...,), no_harm=fn)
    out = CV.run_procedure(rd, spec, go_row=row, pre_gate=pre)

**The runner** (`CombinedRunner`): F-13's `survey_runner.DesignRunner` with this family's coin role (`combined_seeds`:
the coin field `combined_coins`, part CS-C; the identities' `combined_identity`, part CS-I) through the world's coin
source (`combined_seeds.world_coin`, issued and checked there), and every design's job on the one stop band
(`combined_space.BAND`, item 9). **The sizes** (`size_protocol`): the screen, the deciding size, the re-read and the
plateau -- each its seed indices and start stride from the spec (section 6), offset 0, the one block 2020-2023;
nothing else. **The scoring** (`Scorer`): the composite per seed by the rule's `composite_per_seed`, each limit's point
estimate by its `limit_estimate` with its bound and direction, the do-nothing floor by `above_floor` -- the same calls
`survey.composite` and `survey.limit_value` make, on the sessions left of the pinned calendar. **The reader**
(`EngineReader`): a cell's design (`combined_space.design_of` on the base design) through the runner at the size's
protocol, the user's book checked (`survey.book_check`), the gate on its declared keys and each declared check
(`checks`: the news floor and M3's count, part 3's) -- a refusal makes the reading refused, counted, never replaced;
the no-harm floor from the real path where given (F1: not read at the screen); the baselines -- the six of section 1
(`combined_baselines.six_jobs`) -- through `survey_reading.baseline_arm` on the same protocol, once a size; the probes
(`rl3` by `combined_probe.rl3_probe`; L = 3 and L = 2 on every `p14` component); the control's diff
(`combined_baselines.control_check` against P-14's registered job). Nothing here writes a file; the real world is the
lead's clean run's (heavy), the tests' worlds synthetic.
"""
from __future__ import annotations

from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import combined_baselines as CB
from extended import combined_seeds as CSS
from extended import combined_space as CSP
from extended import combined_survey as CV
from extended import survey_runner as RN

TASK = "Q-297b"
SIZES = ("screen", "deciding", "reread", "plateau")
P14 = "p14"


class EngineRefused(RuntimeError):
    """A defect of the engine side: never a refused cell."""


class CombinedRunner(RN.DesignRunner):
    """F-13's runner with this family's coin role and band (the module docstring)."""

    @staticmethod
    def coin_roles() -> tuple[str, ...]:
        return (CSS.COIN_ROLE, CSS.IDENTITY_ROLE)

    @property
    def world(self) -> Any:
        if getattr(self, "_world", None) is None:
            from extended import survey_reading as RD

            self.world = RD.load_world(coin_role=self.coin_role, coin_source=CSS.world_coin,
                                       base_seed=CSS.issue(self.coin_role))
        return self._world

    @world.setter
    def world(self, w: Any) -> None:
        if getattr(w, "coin_source", None) is not CSS.world_coin:
            raise EngineRefused("REFUSED (Q-297b): the combined runner reads a world whose coin source is "
                                "combined_seeds.world_coin")
        RN.DesignRunner.world.fset(self, w)

    def job(self, schedule: Mapping[str, Any], base: Any) -> Any:
        from extended import survey_parts as SP

        rspace = SP.route_space(schedule["slots"])
        if SP.expand(rspace, schedule["design"]) != dict(schedule["route_design"]):
            raise RN.RunnerRefused("REFUSED: the schedule's route design is not survey_parts.expand's")
        return RN.design_job(schedule["design"], rspace, base=base, side_rules=self.side_rules,
                             source_params=self.source_params, band=CSP.BAND)


def size_protocol(spec: CV.CombinedSpec, size: str) -> Any:
    """The size's protocol (the module docstring)."""
    from extended import search_space as SS

    if size not in SIZES:
        raise EngineRefused(f"REFUSED: {size!r} is not one of the sizes {SIZES}")
    if size == "plateau":
        seeds, stride = tuple(spec.plateau_seeds), int(spec.sizes["reread"][1])
    else:
        seeds, stride = tuple(spec.sizes[size][0]), int(spec.sizes[size][1])
    return SS.Protocol("composite", tuple(spec.blocks), seeds, 0, start_stride=stride, start_offset=0)


class Scorer:
    """W42-R2's scoring of an arm (the module docstring): `W` the rule module (`survey.ObjectiveRule`), `objective` its
    pinned values (`survey.Objective`), `sessions_left` the pinned calendar's (dates -> counts)."""

    def __init__(self, W: Any, objective: Any, sessions_left: Callable[[Sequence[str]], Any]):
        self.W, self.obj, self.sessions_left = W, objective, sessions_left

    def reading(self, rid: str, arm: Mapping[str, Any], starts: Sequence[str], *, no_harm: bool | None = None,
                refused: str | None = None) -> CV.Reading:
        if refused is not None:
            return CV.Reading(rid, np.zeros(0), refused=str(refused))
        sl = [int(x) for x in np.asarray(self.sessions_left(starts)).ravel()]
        comp = np.asarray(self.W.composite_per_seed(self.obj.values, sl, arm), float).ravel()
        lims = {}
        for lim in self.obj.limits:
            v = float(self.W.limit_estimate(self.obj.values, sl, arm, lim["name"]))
            lims[lim["name"]] = (v, float(lim["bound"]), str(lim["direction"]))
        floors = {CV.DO_NOTHING: bool(self.W.above_floor(float(comp.mean()), float(self.obj.floor)))}
        if no_harm is not None:
            floors[CV.NO_HARM] = bool(no_harm)
        return CV.Reading(rid, comp, lims, floors)


def latency_probe(design: Mapping[str, Any], L: int) -> dict[str, Any]:
    """Section 6's latency probe: every on `p14` component at L (T4); `rl3` components latency-free, unchanged."""
    from extended import search_space as SS

    out = dict(design)
    moved = 0
    for k, v in design.items():
        if k.endswith(".T1") and v == P14:
            slot = k[: -len(".T1")]
            if design.get(f"{slot}.on") == SS.ON:
                out[f"{slot}.T4"] = int(L)
                moved += 1
    if not moved:
        raise EngineRefused("REFUSED: the latency probe found no p14 component to move")
    return out


class EngineReader:
    """The engine-backed reader of `combined_survey.run_procedure` (the module docstring)."""

    def __init__(self, runner: Any, spec: CV.CombinedSpec, scorer: Scorer, *, base_design: Mapping[str, Any],
                 gate: Callable[[Mapping[str, Any]], str | None], gate_keys: Sequence[str],
                 checks: Sequence[Callable[[Any], str | None]] = (), no_harm: Callable[[Any], bool] | None = None,
                 schedule_of: Callable[[Mapping[str, Any]], Any] | None = None, z_check: float | None = None):
        from extended import survey_parts as SP

        if gate is None:
            raise EngineRefused("REFUSED: the reader reads the declared gate (never none)")
        self.rn, self.spec, self.sc = runner, spec, scorer
        self.base = dict(base_design)
        self.gate, self.gate_keys, self.checks, self.no_harm = gate, tuple(gate_keys), tuple(checks), no_harm
        self.schedule_of = SP.make_schedule() if schedule_of is None else schedule_of
        self._z = z_check
        self._base_cache: dict[str, Mapping[str, CV.Reading]] = {}
        self.arms: dict[str, Mapping[str, Mapping[str, Any]]] = {}

    def starts(self, size: str) -> Sequence[str]:
        from extended import survey_reading as RD

        return [s.date for s in RD.starts_of(self.rn.world.dates, size_protocol(self.spec, size))]

    def _read(self, rid: str, design: Mapping[str, Any], size: str) -> CV.Reading:
        from extended import survey as SV

        p = size_protocol(self.spec, size)
        try:
            out = self.rn.design_run(self.schedule_of(design), p)
        except RN.RunnerRefused as e:
            return self.sc.reading(rid, {}, (), refused=f"runner: {e}")
        CV.check_starts(out.starts)
        try:
            SV.book_check(out)
        except SV._Refused as e:                          # tier 1 or an overlap: the cell refused, counted
            return self.sc.reading(rid, {}, (), refused=str(e))
        arm = out.arms[SV.DESIGN_ARM]
        why = self.gate({k: np.asarray(arm[k]) for k in self.gate_keys})
        for chk in self.checks:
            why = why or chk(out)
        if why:
            return self.sc.reading(rid, {}, (), refused=str(why))
        nh = None
        if self.no_harm is not None and not (size == "screen" and self.spec.f1):
            nh = bool(self.no_harm(out))
        return self.sc.reading(rid, arm, out.starts, no_harm=nh)

    def cell(self, cell: CSP.Cell, size: str) -> CV.Reading:
        return self._read(CV.cell_id(cell), CSP.design_of(cell, self.base), size)

    def plateau(self, cell: CSP.Cell) -> CV.Reading:
        return self.cell(cell, "plateau")

    def probe(self, cell: CSP.Cell, kind: str, size: str, base_kind: str | None) -> CV.Reading:
        from extended import combined_probe as CP

        d = CSP.design_of(cell, self.base)
        if base_kind == "rl3" or kind == "rl3":
            d = CP.rl3_probe(d)
        if kind in ("L3", "L2"):
            d = latency_probe(d, int(kind[1:]))
        elif kind != "rl3":
            raise EngineRefused(f"REFUSED: the probes are {CV.PROBE_ORDER}, got {kind!r}")
        return self._read(f"{CV.cell_id(cell)}|probe={kind}", d, size)

    def baseline_arms(self, size: str) -> tuple[tuple[str, ...], dict[str, Mapping[str, Any]]]:
        """The six baselines' arms at the size (section 1), on the size's protocol: the same call the pre-gate
        reading makes (`combined_pregate`)."""
        from extended import survey_reading as RD

        p = size_protocol(self.spec, size)
        w = self.rn.world
        starts = RD.starts_of(w.dates, p)
        seeds = tuple(int(c) for c in p.seeds)
        arms = {b: RD.baseline_arm(j, starts, seeds, world=w) for b, j in CB.six_jobs(w).items()}
        return tuple(s.date for s in starts), arms

    def baselines(self, size: str) -> Mapping[str, CV.Reading]:
        if size not in self._base_cache:
            starts, arms = self.baseline_arms(size)
            CV.check_starts(starts)
            self.arms[size] = arms
            self._base_cache[size] = {b: self.sc.reading(b, a, starts) for b, a in arms.items()}
        return self._base_cache[size]

    def control_diff(self) -> Sequence[str]:
        w = self.rn.world
        job = self.rn.job(self.schedule_of(CSP.design_of(self.spec.control, self.base)), w.base)
        got = CB.control_check(job.args, w.baselines[P14].args)
        return list(got["named_keys"]) + [f"other:{k}" for k in got["other"]]

    def delta_star(self) -> float:
        return float(self.sc.obj.delta)

    def z_check(self) -> float:
        if self._z is not None:
            return float(self._z)
        from extended import wave42 as W42

        return float(W42.RESOLVE_Z)


__all__ = ["TASK", "SIZES", "P14", "EngineRefused", "CombinedRunner", "size_protocol", "Scorer", "latency_probe",
           "EngineReader"]

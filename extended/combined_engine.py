"""Q-297b part 2 (E-414 (2)): **the combined survey's engine side** -- the runner the family reads through, each size's
protocol from the run spec, the rule's scoring of an arm into a `combined_survey.Reading`, and the engine-backed reader
`combined_survey.run_procedure` walks.

    from extended import combined_engine as CE
    rn = CE.CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=PARAMS,
                           news_rule=CN.NewsRule.load(CN.HOLD), m3=CFL.m3_spec())   # coin role, band, news, M3
    p = CE.size_protocol(spec, "deciding")          # SEED-1's indices 0 to 15 on every 5th start of 2020-2023
    sc = CE.Scorer(W, objective, sessions_left)     # W42-R2's composite and limits by the rule's own functions
    rd = CE.EngineReader(rn, spec, sc, base_design=base, gate=gate, checks=(...,), no_harm=fn)
    out = CV.run_procedure(rd, spec, go_row=row, pre_gate=pre)

**The runner** (`CombinedRunner`): F-13's `survey_runner.DesignRunner` with this family's coin role (`combined_seeds`:
the coin field `combined_coins`, part CS-C; the identities' `combined_identity`, part CS-I) through the world's coin
source (`combined_seeds.world_coin`, issued and checked there), and every design's job on the one stop band
(`combined_space.BAND`, item 9). **Q-297b part 2b, part 3's pieces wired:** the runner holds the deciding news rule
(`combined_news.NewsRule`, mode `hold`) and M3's spec; every world it takes reads the rule's windows on the route
(`NewsRule.for_days`, as the resolution map's wrapper installs them) and M3's release minutes are the floor's calendar's
(`World.news`); every design's job carries section 1's three named keys (`combined_news.with_keys`: the rule's calendar
key, M3, the shared cap of five live accounts -- the draft's A6/A7 row, "five each inside the shared cap of five live
accounts"), its provenance saying so. **Q-297b part 3b, the calendar-aware baselines:** the six baselines are read
from the registered four's bundles built under the rule (`CombinedRunner.rule_bundles`: `scripts/h4_rebaseline.py`
`build_rule_bundle(name, news_rule=rule)`, never the pinned `build_bundle`; each job `combined_news.rule_baseline_job`,
P-14e and P-16e elected from those), and their flatten-stress arms from the bundles under the flatten rule
(`EngineReader.baseline_flatten`, `combined_news.baseline_flatten_stress`), beside each finalist's stress, never
deciding. **The sizes** (`size_protocol`): the screen, the deciding size, the re-read and the
plateau -- each its seed indices and start stride from the spec (section 6), offset 0, the one block 2020-2023;
nothing else. **The scoring** (`Scorer`): the composite per seed by the rule's `composite_per_seed`, each limit's point
estimate by its `limit_estimate` with its bound and direction, the do-nothing floor by `above_floor` -- the same calls
`survey.composite` and `survey.limit_value` make, on the sessions left of the pinned calendar. **The reader**
(`EngineReader`): a cell's design (`combined_space.design_of` on the base design) through the runner at the size's
protocol, the user's book checked (`survey.book_check`), **the major-news floor** (`survey.news_check` on the arm's
report, M3's stand-asides beside it; a violation refuses the reading as conduct tier 1, a defect -- no report, BEA's
calendar undeclared under the Topstep runner -- refuses the run), the gate on its declared keys and each declared check
(`checks`) -- a refusal makes the reading refused, counted, never replaced; **beside each reading** (`beside`): the
major-news report with M3's count, the race router's D-429 count (skipped while busy, `survey_reading.busy_add`) and the
supply (`combined_reading.supply_beside` on the route's counts);
the no-harm floor from the real path where given (F1: not read at the screen); the baselines -- the six of section 1
as the survey reads them (`combined_baselines.survey_jobs`: the cap, the calendar and M3 set, the job-diff test held)
-- through `survey_reading.baseline_arm` on the same protocol, once a size, **`survey.news_check_baselines` on every
one** (a violation is a defect of the family's M3, refusing the run), each one's report, M3 count and D-429 count kept
beside (`baseline_beside`); **the flatten stress** (`flatten_stress`, item 12: a finalist's arm at the deciding size
under the rule of mode `flatten`, `combined_news.flatten_stress`, beside only); the probes
(`rl3` by `combined_probe.rl3_probe`; L = 3 and L = 2 on every `p14` component); the control's diff
(`combined_baselines.control_check` against P-14's registered job). Nothing here writes a file; the real world is the
lead's clean run's (heavy), the tests' worlds synthetic.
"""
from __future__ import annotations

import dataclasses
from types import SimpleNamespace
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from extended import combined_baselines as CB
from extended import combined_conventions as CC
from extended import combined_news as CN
from extended import combined_seeds as CSS
from extended import combined_space as CSP
from extended import combined_survey as CV
from extended import survey_runner as RN

TASK = "Q-297b"
SIZES = ("screen", "deciding", "reread", "plateau")
P14 = "p14"
#: the flatten stress's size (section 6 (b): read once at the deciding size)
STRESS_SIZE = "deciding"
#: the provenance of a combined design's account cap (Q-297b part 2b; replaces F-13's `survey_runner.JOINT_CAP`)
SHARED_CAP_TEXT = (f"max_total_accounts {CN.SHARED_CAP}: the shared cap of five live accounts, evaluations and funded "
                   "together (the operator's ruling, E-372 (5); the combined survey's section 1 and its A6/A7 row), on "
                   "every design and baseline alike")


def news_context(runner_id: str | None = None) -> Any:
    """The context `survey.news_check` reads (its `_topstep`): by default the Topstep runner's id, so the floor is
    never skipped (no report refuses) and BEA's state is checked (`survey_parts.BEA_DECLARED`; the red team's m-2) --
    the real run's; a test's synthetic world names another runner id."""
    from extended import survey as SV

    rid = SV.TOPSTEP_RUNNER if runner_id is None else str(runner_id)
    return SimpleNamespace(spec=SimpleNamespace(parts={"runner": {"id": rid}}))


class EngineRefused(RuntimeError):
    """A defect of the engine side: never a refused cell."""


class CombinedRunner(RN.DesignRunner):
    """F-13's runner with this family's coin role, band, news rule, M3 and shared cap (the module docstring)."""

    #: the realised-risk gate's intention on every design this runner reads (`survey_reading.realised_counts`):
    #: whole contracts (Q-298's checkpoint, the lead's ruling) -- F-13's runner keeps its allowance-capped form
    realised_intention = "whole"

    def __init__(self, *, news_rule: Any, m3: Any, rule_bundles: Mapping[str, Mapping[str, Any]] | None = None,
                 **kw: Any):
        if not isinstance(news_rule, CN.NewsRule) or news_rule.mode != CN.HOLD:
            raise EngineRefused("REFUSED (Q-297b part 2b): the combined runner reads the deciding news rule "
                                f"(combined_news.NewsRule, mode 'hold'), got {news_rule!r}")
        if not isinstance(m3, CN.M3Spec):
            raise EngineRefused(f"REFUSED (Q-297b part 2b): the combined runner reads M3's spec (combined_news.M3Spec), "
                                f"got {type(m3).__name__}")
        self.news_rule, self.m3 = news_rule, m3
        self._rule_bundles = {str(k): dict(v) for k, v in (rule_bundles or {}).items()}
        super().__init__(**kw)

    def rule_bundles(self, rule: Any) -> dict[str, Any]:
        """Q-297b part 3b: the registered four's bundles built under `rule` (mode `hold`, the deciding baselines; mode
        `flatten`, the stress's), `scripts/h4_rebaseline.py` `build_rule_bundle(name, news_rule=rule)` on the search
        years (**heavy**: the bars inside the search cut, once a mode; never `build_bundle`, pinned since eda7477), or
        a test's (`rule_bundles` by mode). Refused unless each was built under this very rule."""
        if not isinstance(rule, CN.NewsRule):
            raise EngineRefused(f"REFUSED (Q-297b part 3b): the baselines' bundles are built under a NewsRule, got "
                                f"{type(rule).__name__}")
        if rule.mode not in self._rule_bundles:
            from extended import survey_reading as RD

            h4 = RD.h4_runner()
            self._rule_bundles[rule.mode] = {b: h4.build_rule_bundle(b, news_rule=rule, last_day=RD.SEARCH_BLOCK[1])
                                             for b in CB.REGISTERED}
        got = self._rule_bundles[rule.mode]
        want = {"mode": rule.mode, "files": dict(rule.key["files"])}
        bad = [b for b in CB.REGISTERED
               if b not in got or (getattr(got[b], "meta", None) or {}).get(CN.NEWS_KEY) != want]
        if bad or set(got) != set(CB.REGISTERED):
            raise EngineRefused(f"REFUSED (Q-297b part 3b): the bundles {bad or sorted(got)} are not the registered "
                                f"four built under this rule ({rule.mode})")
        return got

    @staticmethod
    def coin_roles() -> tuple[str, ...]:
        return (CSS.COIN_ROLE, CSS.IDENTITY_ROLE)

    @property
    def world(self) -> Any:
        if getattr(self, "_world", None) is None:
            from extended import survey_reading as RD

            from extended import combined_floor as CFL

            w = RD.load_world(coin_role=self.coin_role, coin_source=CSS.world_coin, base_seed=CSS.issue(self.coin_role))
            self.world = dataclasses.replace(w, news=CFL.floor_calendar())   # fix round 1: the Tier 1 events counted
        return self._world

    @world.setter
    def world(self, w: Any) -> None:
        if getattr(w, "coin_source", None) is not CSS.world_coin:
            raise EngineRefused("REFUSED (Q-297b): the combined runner reads a world whose coin source is "
                                "combined_seeds.world_coin")
        news = getattr(w, "news", None)
        if news is not None and tuple(int(x) for x in news.minutes) != tuple(self.m3.minutes):
            raise EngineRefused("REFUSED (Q-297b part 2b): M3's release minutes are not the major-news floor's "
                                "calendar's (World.news): M3 stands aside where the floor counts")
        nw = getattr(w, "news_windows", None)
        if isinstance(nw, CC.HalfDayWindows):                     # Q-304 #11: set once, below
            nw = nw.inner
        if not (isinstance(nw, CN.DayWindows) and nw.news_rule is self.news_rule):
            nw = self.news_rule.for_days(w.dates)                 # the route under the rule
        # Q-304 #11: the design route's verified half-days (the baselines' bundles never read the world's windows)
        w = dataclasses.replace(w, news_windows=CC.half_day_windows(nw, self.conventions))
        RN.DesignRunner.world.fset(self, w)

    def job(self, schedule: Mapping[str, Any], base: Any) -> Any:
        from extended import survey_parts as SP

        rspace = SP.route_space(schedule["slots"])
        if SP.expand(rspace, schedule["design"]) != dict(schedule["route_design"]):
            raise RN.RunnerRefused("REFUSED: the schedule's route design is not survey_parts.expand's")
        # Q-304 #7: the family's A3 (`cap`, every cell's by `combined_space.design_keys`) at one trade a session; a
        # design at another A3 (a toy's) runs at its own, as before
        one = CSP.A3_CAP_ONE and schedule["design"].get("A3") == CSP.A3_FIXED
        j = RN.design_job(schedule["design"], rspace, base=base, side_rules=self.side_rules,
                          source_params=self.source_params, band=CSP.BAND, a3_cap_one=one)
        args = CN.with_keys(j.args, rule=self.news_rule, m3=self.m3, cap=CN.SHARED_CAP)   # section 1's named keys
        args = CC.apply(args, self.conventions)          # Q-304: the design arms' account conventions (section 3)
        return dataclasses.replace(j, args=args, provenance={**dict(j.provenance), "joint_cap": SHARED_CAP_TEXT,
                                                             CC.KEY: CC.TEXT})

    @property
    def conventions(self) -> Any:
        """Q-304: the family's declared account conventions (`combined_conventions.declared`), read once."""
        if getattr(self, "_conventions", None) is None:
            self._conventions = CC.declared()
        return self._conventions

    @property
    def regime_scale(self) -> Mapping[str, float] | None:
        """Q-304 #13 (E-429): the world's regime scale, {date: s_d} (`combined_conventions.world_scale`), read once
        and shared by the design arms and the re-read baselines; None with the regime off."""
        if not self.conventions.regime:
            return None
        if getattr(self, "_regime_scale", None) is None:
            self._regime_scale = CC.world_scale(self.world)
        return self._regime_scale

    def prepared_hook(self, prep: Any) -> Any:
        """`survey_reading.prepared`'s and the flatten stress's hook: a design's prepared job at the world's regime
        scale (#13), unchanged with the regime off or on a job without the conventions."""
        if CC.KEY not in prep.args or self.regime_scale is None:
            return prep
        return CC.scale_prepared(prep, self.regime_scale)

    def baseline_jobs(self, jobs: Mapping[str, Any]) -> dict[str, Any]:
        """E-429 (A): the re-read baselines' jobs (`combined_baselines.survey_jobs`) under the design's mechanics
        (`combined_conventions.mechanics_job`, the switch `combined_conventions.BASELINE_CONVENTIONS`), each at the
        world's regime scale where it is on; their registered policy kept."""
        if CC.BASELINE_CONVENTIONS != "mechanics":
            raise EngineRefused(f"REFUSED (E-429): the re-read baselines take the mechanics, got "
                                f"{CC.BASELINE_CONVENTIONS!r}")
        return {b: CC.mechanics_job(j, self.conventions, self.regime_scale) for b, j in jobs.items()}

    def design_run(self, schedule: Mapping[str, Any], protocol: Any, busy_out: dict | None = None) -> Any:
        """F-13's `design_run` (the design's arm alone, its real path deferred), with `busy_out` (Q-297b item 13)
        filled with the race router's D-429 count over every path."""
        from extended import survey_reading as RD

        return RD.design_output(self, schedule, protocol, deferred=True, busy_out=busy_out)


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
                refused: str | None = None, size: str | None = None, seeds: Sequence[int] | None = None
                ) -> CV.Reading:
        """The arm's reading; with `size` (and the protocol's `seeds`) it states what it was read on, its size, seed
        indices and `starts` (the red team's m-3: `combined_survey.paired` holds two readings to them)."""
        prov: dict[str, Any] = {}
        if size is not None:
            prov = {"size": str(size), "seeds": tuple(int(s) for s in (seeds or ())),
                    "starts": tuple(str(s) for s in starts)}
        if refused is not None:
            return CV.Reading(rid, np.zeros(0), refused=str(refused), **prov)
        sl = [int(x) for x in np.asarray(self.sessions_left(starts)).ravel()]
        comp = np.asarray(self.W.composite_per_seed(self.obj.values, sl, arm), float).ravel()
        lims = {}
        for lim in self.obj.limits:
            v = float(self.W.limit_estimate(self.obj.values, sl, arm, lim["name"]))
            lims[lim["name"]] = (v, float(lim["bound"]), str(lim["direction"]))
        floors = {CV.DO_NOTHING: bool(self.W.above_floor(float(comp.mean()), float(self.obj.floor)))}
        if no_harm is not None:
            floors[CV.NO_HARM] = bool(no_harm)
        return CV.Reading(rid, comp, lims, floors, **prov)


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
                 schedule_of: Callable[[Mapping[str, Any]], Any] | None = None, z_check: float | None = None,
                 news_ctx: Any = None, flatten_rule: Any = None):
        from extended import survey_parts as SP

        if gate is None:
            raise EngineRefused("REFUSED: the reader reads the declared gate (never none)")
        self.rn, self.spec, self.sc = runner, spec, scorer
        self.base = dict(base_design)
        self.gate, self.gate_keys, self.checks, self.no_harm = gate, tuple(gate_keys), tuple(checks), no_harm
        self.schedule_of = SP.make_schedule() if schedule_of is None else schedule_of
        self._z = z_check
        self.news_ctx = news_context() if news_ctx is None else news_ctx
        self._flatten = flatten_rule
        self._baseline_flatten: dict[str, Any] | None = None
        self._base_cache: dict[str, Mapping[str, CV.Reading]] = {}
        self.arms: dict[str, Mapping[str, Mapping[str, Any]]] = {}
        #: beside each reading (by its id) and each size's baselines: the major-news report with M3's count, the D-429
        #: count, the supply -- printed, never deciding
        self.beside: dict[str, dict[str, Any]] = {}
        self.baseline_beside: dict[str, dict[str, Any]] = {}

    def _paired(self, jobs: Mapping[str, Any]) -> dict[str, Any]:
        """E-429 (A): on the combined runner, the re-read baselines under the design's mechanics, each checked paired
        with the designs' (`combined_conventions.baseline_problems`: what `CombinedRunner.job` and the prepared scale
        give every design) before any arm is read; a stand-in runner (no conventions: its designs carry none) keeps
        them as built."""
        if not isinstance(self.rn, CombinedRunner):
            return dict(jobs)
        out = self.rn.baseline_jobs(jobs)
        for b, j in out.items():
            bad = CC.baseline_problems(self.rn.conventions, self.rn.m3, j.args, j.dates, self.rn.regime_scale)
            if bad:
                raise EngineRefused(f"REFUSED (E-429): baseline {b} is not paired with the designs' mechanics: {bad}")
        return out

    def starts(self, size: str) -> Sequence[str]:
        from extended import survey_reading as RD

        return [s.date for s in RD.starts_of(self.rn.world.dates, size_protocol(self.spec, size))]

    def _read(self, rid: str, design: Mapping[str, Any], size: str) -> CV.Reading:
        from extended import survey as SV

        p = size_protocol(self.spec, size)
        st = tuple(self.starts(size))                     # the red team's m-3: every reading states its starts
        prov = {"size": size, "seeds": tuple(p.seeds)}
        sched = self.schedule_of(design)
        busy: dict = {}
        combined = isinstance(self.rn, CombinedRunner)
        try:
            out = self.rn.design_run(sched, p, busy_out=busy) if combined else self.rn.design_run(sched, p)
        except RN.RunnerRefused as e:
            return self.sc.reading(rid, {}, st, refused=f"runner: {e}", **prov)
        CV.check_starts(out.starts)
        if tuple(str(s) for s in out.starts) != st:
            raise EngineRefused(f"REFUSED (m-3): {rid}'s run read other starts than its size's protocol")
        side: dict[str, Any] = {"news": None if out.news is None else dict(out.news),
                                "busy": dict(busy) if busy else None}
        if combined:
            side["supply"] = self._supply(sched, busy)
        self.beside[rid] = side
        try:
            SV.book_check(out)
        except SV._Refused as e:                          # tier 1 or an overlap: the cell refused, counted
            return self.sc.reading(rid, {}, st, refused=str(e), **prov)
        try:
            SV.news_check(self.news_ctx, out)             # the major-news floor: a defect (SurveyRefused) refuses
        except SV._Refused as e:                          # the run; a violation the reading, as conduct tier 1
            return self.sc.reading(rid, {}, st, refused=str(e), **prov)
        arm = out.arms[SV.DESIGN_ARM]
        why = self.gate({k: np.asarray(arm[k]) for k in self.gate_keys})
        for chk in self.checks:
            why = why or chk(out)
        if why:
            return self.sc.reading(rid, {}, st, refused=str(why), **prov)
        nh = None
        if self.no_harm is not None and not (size == "screen" and self.spec.f1):
            nh = bool(self.no_harm(out))
        return self.sc.reading(rid, arm, st, no_harm=nh, **prov)

    def _supply(self, schedule: Any, busy: Mapping[str, Any]) -> dict[str, Any]:
        """Item 13's supply beside a design (`combined_reading.supply_beside`): the route's counts on the world's
        sessions, skipped while busy the reading's D-429 count where every path carried it."""
        from extended import combined_reading as CR
        from extended import survey_reading as RD

        prep = RD.prepared(self.rn, schedule)
        n = busy.get("skipped_busy") if busy and not busy.get("paths_unsurfaced") else None
        return CR.supply_beside(prep.table.counts, len(prep.dates), skipped_busy=n)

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
        rid = f"{CV.cell_id(cell)}|probe={kind}"
        r = self._read(rid, d, size)
        if base_kind == "rl3" or kind == "rl3":            # the red team's m-6: the ticket's fill, stated beside
            self.beside.setdefault(rid, {})["rl3_fill"] = CV.RL3_FILL_BESIDE
        return r

    def baseline_arms(self, size: str) -> tuple[tuple[str, ...], dict[str, Mapping[str, Any]]]:
        """The six baselines' arms at the size (section 1), on the size's protocol: the same call the pre-gate
        reading makes (`combined_pregate`)."""
        from extended import survey_reading as RD

        from extended import survey as SV

        p = size_protocol(self.spec, size)
        w = self.rn.world
        starts = RD.starts_of(w.dates, p)
        seeds = tuple(int(c) for c in p.seeds)
        try:
            rb = self.rn.rule_bundles(self.rn.news_rule) if isinstance(self.rn, CombinedRunner) else None
            jobs = CB.survey_jobs(w, rule=self.rn.news_rule, m3=self.rn.m3, bundles=rb)
        except CB.BaselineRefused as e:
            raise EngineRefused(str(e)) from e
        jobs = self._paired(jobs)                         # E-429 (A): the design's mechanics on every baseline
        arms, reps, busy = {}, {}, {}
        for b, j in jobs.items():
            reps[b], busy[b] = {}, {}
            arms[b] = RD.baseline_arm(j, starts, seeds, world=w, news_out=reps[b], busy_out=busy[b])
        try:
            SV.news_check_baselines(self.news_ctx, reps, names=CB.SIX)
        except SV._Refused as e:                          # under M3 no baseline holds full size into a release
            raise EngineRefused(f"REFUSED (section 1): a baseline arm breaks the major-news floor under M3: {e}") from e
        self.baseline_beside[size] = {"news": reps, "busy": busy}
        return tuple(s.date for s in starts), arms

    def baselines(self, size: str) -> Mapping[str, CV.Reading]:
        if size not in self._base_cache:
            starts, arms = self.baseline_arms(size)
            CV.check_starts(starts)
            self.arms[size] = arms
            seeds = tuple(size_protocol(self.spec, size).seeds)
            self._base_cache[size] = {b: self.sc.reading(b, a, starts, size=size, seeds=seeds)
                                      for b, a in arms.items()}
        return self._base_cache[size]

    def flatten_stress(self, cell: CSP.Cell) -> dict[str, Any]:
        """Item 12 (section 6 (b)): the cell's arm at the deciding size under the flatten stress
        (`combined_news.flatten_stress`, M3 on, its arm keyed `combined_news.STRESS_ARM`), scored as every reading is,
        its major-news floor read and recorded -- **beside only**: nothing here refuses, ranks or keeps the cell (a
        defect of the floor, `survey.SurveyRefused`, still refuses the run); a runner's refusal of the stress arm (no
        trade left under the flatten rule) is recorded as the stress's reading, `refused`."""
        return self._stress(cell, size_protocol(self.spec, STRESS_SIZE), baselines=True)

    def _stress(self, cell: CSP.Cell, p: Any, *, baselines: bool) -> dict[str, Any]:
        """`flatten_stress` on the protocol `p` (Q-299: the smoke's one start and two seed indices, `flatten_smoke`;
        the deciding size's otherwise), the six baselines' stress beside when `baselines`."""
        from extended import survey as SV

        if self._flatten is None:
            self._flatten = CN.NewsRule.load(CN.FLATTEN)
        d = CSP.design_of(cell, self.base)
        try:
            st = CN.flatten_stress(self.rn, self.schedule_of(d), p, self._flatten, m3=self.rn.m3)
        except RN.RunnerRefused as e:                  # e.g. no trade left under the flatten rule: recorded, beside
            return {"arm": CN.stress_key(CN.STRESS_ARM), "deciding": False, "refused": f"runner: {e}",
                    "calendar": dict(self._flatten.key)}
        floor = "holds"
        try:
            SV.news_check_arms(self.news_ctx, {st["arm"]: st["news"]})
        except SV._Refused as e:
            floor = str(e)
        r = self.sc.reading(f"{CV.cell_id(cell)}|{st['arm']}", st["values"], st["starts"])
        out = {"arm": st["arm"], "deciding": False, "composite": float(r.value), "limits": dict(r.limits),
               "floors": dict(r.floors), "news": st["news"], "news_floor": floor, "calendar": st["calendar"]}
        if baselines:
            out["baselines"] = self.baseline_flatten()
        return out

    def baseline_flatten(self) -> dict[str, Any]:
        """Q-297b part 3b (item 12 for the baselines; section 6 (b)): the six baselines' arms under the flatten stress,
        read once at the deciding size and kept -- each job from its bundle built under the flatten rule
        (`CombinedRunner.rule_bundles`, `combined_baselines.survey_jobs(..., stress=True)`, P-14e and P-16e elected
        from those), its arm `combined_news.baseline_flatten_stress` on the stress's world, scored as every reading
        is, its major-news floor read and recorded -- **beside only**: nothing here ranks, keeps or refuses anything.
        A stand-in runner (no rule bundles) records that it was not read."""
        if self._baseline_flatten is not None:
            return self._baseline_flatten
        if not isinstance(self.rn, CombinedRunner):
            self._baseline_flatten = {"not_read": "the runner holds no bundles under the flatten rule"}
            return self._baseline_flatten
        self._baseline_flatten = self._baseline_flatten_on(size_protocol(self.spec, STRESS_SIZE))
        return self._baseline_flatten

    def _baseline_flatten_on(self, p: Any) -> dict[str, Any]:
        """`baseline_flatten`'s reading on the protocol `p`, never kept (Q-299: the smoke's, `flatten_smoke`)."""
        from extended import survey as SV

        if self._flatten is None:
            self._flatten = CN.NewsRule.load(CN.FLATTEN)
        rule, w = self._flatten, self.rn.world
        try:
            jobs = CB.survey_jobs(w, rule=rule, m3=self.rn.m3, bundles=self.rn.rule_bundles(rule), stress=True)
        except CB.BaselineRefused as e:
            raise EngineRefused(str(e)) from e
        jobs = self._paired(jobs)                         # E-429 (A): as the deciding baselines
        sw = CN.stress_world(w, rule)
        out: dict[str, Any] = {}
        for b in CB.SIX:
            st = CN.baseline_flatten_stress(jobs[b], p, world=sw, rule=rule)
            floor = "holds"
            try:
                SV.news_check_baselines(self.news_ctx, {b: st["news"]}, names=(b,))
            except SV._Refused as e:
                floor = str(e)
            r = self.sc.reading(f"{b}|{st['arm']}", st["values"], st["starts"])
            out[b] = {"arm": st["arm"], "deciding": False, "composite": float(r.value), "limits": dict(r.limits),
                      "floors": dict(r.floors), "news": st["news"], "news_floor": floor, "calendar": st["calendar"]}
        return out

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


# ---------------------------------------------------------------------------------------------- Q-299: the run's reader


def real_part(declaration: str, base: Mapping[str, Any]) -> dict[str, Any]:
    """Q-299: the run's reader as a part a worker builds (`build_reader`): the declaration's path and the base design
    the preflight built in code (the red team's B-2) -- plain values, pickled to each worker and bound in the
    checkpoint's header."""
    try:
        plain = json_plain(base)
    except (TypeError, ValueError) as e:                 # e.g. keys of mixed types: not sortable plain JSON
        raise EngineRefused(f"REFUSED (Q-299, m-11): the base design is not plain JSON values ({e})") from e
    if plain != base:                                    # Q-299 fix round 1 (m-11): a worker reads the base the
        raise EngineRefused("REFUSED (Q-299, m-11): the base design is not plain JSON values (a tuple, a numpy value "
                            "or a NaN would reach each worker changed): the base the preflight built differs from "
                            "the one a worker builds")
    return {"factory": "extended.combined_engine:real_reader",
            "kwargs": {"declaration": str(declaration), "base": plain}}


def force_one_thread() -> dict[str, str]:
    """Q-299 fix round 1 (m-9): one BLAS thread, forced (never a default the caller's environment overrides), in the
    survey's process and in each worker -- the run's values never depend on a thread count; returns the three
    variables as set, which the checkpoint's header binds. Set before numpy loads where it can be (the entry script
    and the workers' environment, inherited at their spawn)."""
    import os

    from extended import BLAS_VARS

    for k in BLAS_VARS:
        os.environ[k] = "1"
    return {k: os.environ[k] for k in BLAS_VARS}


def json_plain(x: Any) -> Any:
    """`x` as plain JSON values (the base design's levels: str, int, float, bool, None)."""
    import json

    return json.loads(json.dumps(x, sort_keys=True, default=str))


def build_reader(part: Mapping[str, Any]) -> Any:
    """Q-299: the reader a part names (`{"factory": "module:callable", "kwargs": {...}}`), built -- in the survey's
    process and in each worker alike, so every process reads through the same construction."""
    import importlib

    mod, _, fn = str(part["factory"]).partition(":")
    if not mod or not fn:
        raise EngineRefused(f"REFUSED (Q-299): a reader part names 'module:callable', got {part['factory']!r}")
    return getattr(importlib.import_module(mod), fn)(**dict(part.get("kwargs") or {}))


def real_reader(declaration: str, base: Mapping[str, Any]) -> EngineReader:
    """Q-299 (moved from `scripts/combined_survey_run.py`'s `main`, unchanged): the run's reader -- the runner under
    the deciding news rule and M3 (`combined_news`), W42-R2's scoring on the pinned calendar, the gate on its declared
    keys at the spec's pair cap, the no-harm floor from the design's real path (O-4's form: the as-traded composite
    less the reflected one, not below -delta*). Every construction a run makes before its once-record. **Heavy** only
    when read (the world loads at its first call)."""
    from pathlib import Path

    from extended import combined_floor as CFL
    from extended import survey as SV
    from extended import survey_parts as SP
    from extended import survey_screen as SCR
    from extended import walker as W

    spec = CV.load_spec(Path(declaration).read_bytes())
    rule, m3 = CN.NewsRule.load(CN.HOLD), CFL.m3_spec()       # fix round 1: Tier 1 counted
    rn = CombinedRunner(coin_role=CSS.COIN_ROLE, side_rules=RN.SIDE_RULES,
                        source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}},
                        news_rule=rule, m3=m3)
    Wr = SV._wave42()
    obj = SV.load_objective(Wr)
    cal = SV.load_calendar(Wr, obj.values)

    def sessions_left(st: Sequence[str]) -> list[int]:
        return [int(cal.sessions_left(d)) for d in st]

    def comp(arm: Mapping[str, Any], st: Sequence[str]) -> Any:
        return np.asarray(Wr.composite_per_seed(obj.values, sessions_left(st), arm), float).ravel()

    def no_harm(out: Any) -> bool:                       # O-4's form, on the design's real path (beside the deciding)
        rp = out.real_path.thunk() if isinstance(out.real_path, SCR.Deferred) else out.real_path
        d = float(np.mean(comp(rp[SV.AS_TRADED], out.starts) - comp(rp[SV.REFLECTED], out.starts)))
        return out.side_source == SV.TRIGGER and d >= -float(obj.delta)

    reader = EngineReader(rn, spec, Scorer(Wr, obj, sessions_left), base_design=dict(base),
                          gate=SP.make_gate(pair_cap=spec.pair_cap), gate_keys=SP.GATE_KEYS, no_harm=no_harm)
    reader.objective = obj
    return reader


#: Q-299 (3): the smoke's protocol -- the deciding size's first two seed indices on its first start alone
SMOKE_SEEDS = 2


def smoke_protocol(reader: EngineReader) -> Any:
    """The stress size's protocol cut to its first `SMOKE_SEEDS` seed indices on the calendar's first start (one start:
    the stride the calendar's length) -- the same code path, a sliver of its work."""
    p = size_protocol(reader.spec, STRESS_SIZE)
    n = max(1, len(reader.rn.world.dates))
    return dataclasses.replace(p, seeds=tuple(p.seeds)[:SMOKE_SEEDS], start_stride=n, start_offset=0)


def flatten_smoke(reader: Any, *, keep: bool = False) -> dict[str, Any]:
    """Q-299 (3), before the once-record: the flatten stress's late path exercised at the start, so a defect there
    cannot first appear at the run's end -- the registered four's bundles built under the flatten rule
    (`CombinedRunner.rule_bundles`, the bars' cut and `NEWS_KEY`'s check), the six baselines' stress arms
    (`baseline_flatten`'s code) and the control cell's (`flatten_stress`'s) on `smoke_protocol`, scored. **Nothing is
    kept or printed but that it held**: the values are dropped (never `baseline_flatten`'s cache), and the bundles this
    built are dropped too unless `keep` (memory: a worker reads the finalists' stress and builds its own; the
    survey's process would hold them all run) -- bundles a test supplied stay. Not a reading: no value leaves here. A
    stand-in runner (no bundles) records that it was not read."""
    rn = getattr(reader, "rn", None)
    if not isinstance(rn, CombinedRunner):
        return {"smoke": "not read: the runner holds no bundles under the flatten rule"}
    if reader._flatten is None:
        reader._flatten = CN.NewsRule.load(CN.FLATTEN)
    mode = reader._flatten.mode
    had = mode in rn._rule_bundles
    try:
        p = smoke_protocol(reader)
        rn.rule_bundles(reader._flatten)
        base = reader._baseline_flatten_on(p)
        des = reader._stress(reader.spec.control, p, baselines=False)
    finally:
        if not keep and not had:
            rn._rule_bundles.pop(mode, None)
    return {"smoke": "holds", "baselines": sorted(base), "control": "refused" if des.get("refused") else "read",
            "bundles_kept": bool(keep or had)}


def reader_params(reader: Any) -> dict[str, Any]:
    """The run's parameters the reader states (the news rule's key, M3's calendars, the objective's values sha256);
    empty for a stand-in."""
    rn, obj = getattr(reader, "rn", None), getattr(reader, "objective", None)
    out: dict[str, Any] = {}
    if isinstance(rn, CombinedRunner):
        out.update(news_rule=dict(rn.news_rule.key), m3_calendars=list(rn.m3.calendars))
    if obj is not None:
        out["objective_values_sha256"] = obj.values_sha256
    return out


# ------------------------------------------------------------------------------------------------ Q-299: in parallel

#: Q-299: the reader's calls a run journals and may compute in a worker -- the survey's own reads (`Recorder`'s
#: roles: a grid cell, a plateau reading, a probe, a size's baselines; and the finalists' flatten stress), each a pure
#: function of its arguments on one construction (`build_reader`): every draw is keyed by the coin role, the start and
#: the seed index, never by the process, the order or the time
READER_CALLS = ("cell", "plateau", "probe", "baselines", "flatten_stress")


def reader_key(method: str, *args: Any) -> str:
    """A reader call's key: the method and its arguments (a cell, a size, a probe's kind) in canonical JSON, hashed."""
    import hashlib
    import json

    from extended import survey_parallel as SPL

    if method not in READER_CALLS:
        raise EngineRefused(f"REFUSED (Q-299): {method!r} is not a journaled reader call {READER_CALLS}")
    blob = json.dumps([method, SPL._plain(list(args))], sort_keys=True, separators=(",", ":"), default=repr)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _touches(method: str, args: tuple) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """(the `beside` ids, the `baseline_beside` sizes) a reader call writes: a cell's and a plateau reading's id, a
    probe's `<cell>|probe=<kind>`, a size's baselines."""
    if method in ("cell", "plateau"):
        return (CV.cell_id(args[0]),), ()
    if method == "probe":
        return (f"{CV.cell_id(args[0])}|probe={args[1]}",), ()
    if method == "baselines":
        return (), (str(args[0]),)
    return (), ()


def compute(reader: Any, method: str, args: tuple) -> tuple[Any, dict[str, dict[str, Any]]]:
    """One reader call, with what it wrote beside: (its value, {"beside": {id: the entry or None}, "baseline_beside":
    {size: the entry or None}}) -- None when the call left the entry untouched. The entry is popped before the call and
    read after it, so the record is the call's own whatever the process read before (a design's entry is replaced
    whole by `EngineReader._read`; the `rl3` probe's fill is set on it, and a probe's id is read once)."""
    rids, sizes = _touches(method, args)
    bs, bb = getattr(reader, "beside", None), getattr(reader, "baseline_beside", None)
    bs, bb = (bs if isinstance(bs, dict) else None), (bb if isinstance(bb, dict) else None)
    for r in rids:
        if bs is not None:
            bs.pop(r, None)
    for s in sizes:
        if bb is not None:
            bb.pop(s, None)
    value = getattr(reader, method)(*args)
    side = {"beside": {r: (None if bs is None else bs.get(r)) for r in rids},
            "baseline_beside": {s: (None if bb is None else bb.get(s)) for s in sizes}}
    return value, side


def _mem() -> dict[str, float]:
    from extended import procmem as PM

    return {"private_gb": PM.private_mb() / 1024.0, "peak_private_gb": PM.private_mb(peak=True) / 1024.0}


_WORKER: dict[str, Any] = {}


def _init_reader(part: Mapping[str, Any], gate: Any = None) -> None:
    from extended import survey_parallel as SPL

    force_one_thread()                                   # m-9: inherited forced from the parent; forced again here
    SPL._watch_parent()
    _WORKER["reader"] = build_reader(dict(part))
    rn = getattr(_WORKER["reader"], "rn", None)
    if rn is not None:
        SPL.load_world_staggered(rn, gate)                 # Q-273 (3): one world load's transient at a time


def _work_reader(calls: Sequence[tuple[str, tuple]]) -> list[tuple[str, Any, dict[str, float]]]:
    """In a worker: each (method, args) on the worker's reader, in order: ("ok", (value, beside), memory) or ("err",
    the exception, memory), made safe to cross back (`survey_parallel._portable`)."""
    from extended import survey_parallel as SPL

    rd = _WORKER["reader"]
    out = []
    for method, args in calls:
        if method not in READER_CALLS:
            raise EngineRefused(f"a worker makes only the reader calls {READER_CALLS}, not {method!r}")
        try:
            st, v = SPL._portable(("ok", compute(rd, method, tuple(args))))
        except Exception as e:                              # noqa: BLE001 -- raised at the survey's own call
            st, v = SPL._portable(("err", e))
        out.append((st, v, _mem()))
    return out


class CachedReader:
    """Q-299: the run's reader wrapped as F-13's runner part is (`survey_parallel.CachedRunner`'s form, at the reader's
    calls): each of `READER_CALLS` served **in the procedure's own order** -- from the journal while resuming (the
    journal's next record must be this call's, else `ParallelRefused`: the run diverged), else a worker's value
    computed ahead (`prefetch`, told by `combined_survey.run_procedure` what it reads next), else sent to a worker and
    waited for (with a pool: the survey's process computes no reading), else computed here -- and journaled
    (`survey_parallel.Journal`, synced at each record). What each call wrote beside (`compute`) is replayed onto this
    reader's own `beside` and `baseline_beside` in the same order, so the emit reads the serial run's. A worker's
    exception is raised at the survey's call, where the serial run raises it; a worker's death or `MemoryError` is
    `survey_parallel.WorkerCrashed` (resumable, never a refusal), noted in the checkpoint, and a call that crashed a
    worker `survey_parallel.SERIAL_AFTER` times is computed here on the resume. Every other attribute (`starts`,
    `control_diff`, `delta_star`, `z_check`) the inner reader's, its world loaded under the workers' lock. Each call
    computed prints one `combined-survey-rss:` line to the run's log (the survey's process's private commit and its
    peak, and the worker's that computed it) -- beside, never in a result."""

    def __init__(self, inner: Any, *, part: Mapping[str, Any] | None = None, workers: int = 1, journal: Any = None,
                 log: Callable[[str], None] | None = None, stagger_loads: bool = True):
        from extended import survey_parallel as SPL

        if int(workers) < 1:
            raise SPL.ParallelRefused(f"at least one worker, got {workers}")
        if int(workers) > 1 and part is None:
            raise SPL.ParallelRefused("a worker builds its reader from the run's part: give the part")
        self.inner, self.part, self.workers, self.journal = inner, part, int(workers), journal
        self.beside: dict[str, Any] = {}
        self.baseline_beside: dict[str, Any] = {}
        self.stagger_loads = bool(stagger_loads)
        self._log = log or (lambda s: print(s, flush=True))
        self._pending: dict[str, tuple[Any, int]] = {}
        self._consumed: set[str] = set()
        self._pool: Any = None
        self._gate: Any = None
        self._serial = SPL.serial_calls(journal.folder) if journal is not None else set()
        self.counts = {"computed": 0, "prefetched": 0, "sent": 0, "replayed": 0, "dropped": 0, "serial": 0}
        if callable(getattr(inner, "flatten_stress", None)):
            self.flatten_stress = lambda c: self._call("flatten_stress", c)

    # -- the procedure's reads
    def cell(self, c: Any, size: str) -> Any:
        return self._call("cell", c, size)

    def plateau(self, c: Any) -> Any:
        return self._call("plateau", c)

    def probe(self, c: Any, kind: str, size: str, base_kind: str | None) -> Any:
        return self._call("probe", c, kind, size, base_kind)

    def baselines(self, size: str) -> Any:
        return self._call("baselines", size)

    def starts(self, size: str) -> Any:
        self._own_world()
        return self.inner.starts(size)

    def control_diff(self) -> Any:
        self._own_world()
        return self.inner.control_diff()

    def delta_star(self) -> float:
        return self.inner.delta_star()

    def z_check(self) -> float:
        return self.inner.z_check()

    # -- the survey's own world (Q-273 part 2's form)
    def _own_world(self) -> None:
        from extended import survey_parallel as SPL

        rn = getattr(self.inner, "rn", None)
        if self._gate is None or rn is None or not SPL.lazy_world(rn):
            return
        got = False
        while not got:
            got = bool(self._gate.acquire(timeout=SPL.GATE_POLL_S))
            if not got and not self._workers_alive():
                break
        try:
            rn.world
        except Exception:                                   # noqa: BLE001 -- raised again at the call
            pass
        finally:
            if got:
                self._gate.release()

    def _workers_alive(self) -> bool:
        pool = self._pool
        if pool is None or getattr(pool, "_broken", False):
            return False
        return any(p.is_alive() for p in dict(getattr(pool, "_processes", None) or {}).values())

    # -- one call, in the procedure's order
    def _call(self, method: str, *args: Any) -> Any:
        from extended import survey_parallel as SPL

        key = reader_key(method, *args)
        self._consumed.add(key)
        pos = None
        if self.journal is not None:
            pos = int(self.journal._at + self.journal.appended)
            have, got = self.journal.take(key, method)
            if have:
                self.counts["replayed"] += 1
                self._pending.pop(key, None)
                return self._served(got)
        mem: dict[str, float] | None = None
        if (key, pos) in self._serial:                      # f-2's form: a call that crashed a worker twice, here
            self._pending.pop(key, None)
            self.counts["serial"] += 1
            self._own_world()
            got, where = compute(self.inner, method, args), "here (after two crashes)"
            self.counts["computed"] += 1
        elif key in self._pending or self.workers > 1:
            if key in self._pending:
                fut, i = self._pending.pop(key)
                kind = "prefetched"
            else:
                fut, i, kind = self._submit([[(method, args)]])[0], 0, "sent"
            try:
                status, got, mem = SPL._result(fut)[i]
                if status == "err" and isinstance(got, MemoryError):
                    raise SPL._crashed(got) from got
            except SPL.WorkerCrashed:
                if self.journal is not None:
                    SPL.note_crash(self.journal.folder, key, method, pos)
                raise
            if status == "err":
                raise got
            self.counts[kind] += 1
            where = f"a worker ({kind})"
        else:
            got, where = compute(self.inner, method, args), "here"
            self.counts["computed"] += 1
        if self.journal is not None:
            self.journal.append(key, method, got)
            self.journal.checkpoint(f"{method}:{len(self._consumed)}")
        self._rss(method, args, where, mem)
        return self._served(got)

    def _served(self, got: tuple[Any, Mapping[str, Mapping[str, Any]]]) -> Any:
        value, side = got
        for rid, e in (side.get("beside") or {}).items():
            if e is not None:
                self.beside[rid] = e
        for size, e in (side.get("baseline_beside") or {}).items():
            if e is not None:
                self.baseline_beside[size] = e
        return value

    def _rss(self, method: str, args: tuple, where: str, worker: Mapping[str, float] | None) -> None:
        import json

        from extended import survey_parallel as SPL

        here = _mem()
        line = {"call": method, "args": SPL._plain(list(args)), "where": where, "survey": here}
        if worker is not None:
            line["worker"] = dict(worker)
        self._log("combined-survey-rss: " + json.dumps(line, sort_keys=True, default=str))

    # -- ahead, in workers
    def prefetch(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> None:
        """Compute ahead, in the workers, what the procedure reads next (`combined_survey.run_procedure`'s hook): each
        batch's calls in one worker, in order (a size's baselines together, so one worker builds the bundles once).
        Changes nothing the survey reads: every call is still the survey's, in its order; a value never asked for is
        dropped. Calls already pending, consumed, or in the journal still to replay are not sent again."""
        if self.workers <= 1 or not batches:
            return
        known = set(self._pending) | self._consumed | \
            (self.journal.pending_keys() if self.journal is not None else set())
        todo = []
        for b in batches:
            calls, seen = [], set()
            for m, a in b:
                if m not in READER_CALLS or not callable(getattr(self.inner, m, None)):
                    continue
                k = reader_key(m, *a)
                if k in known or k in seen:
                    continue
                seen.add(k)
                calls.append((m, tuple(a)))
            known |= seen
            if calls:
                todo.append(calls)
        for calls, f in zip(todo, self._submit(todo)):
            for i, (m, a) in enumerate(calls):
                self._pending[reader_key(m, *a)] = (f, i)

    def _pool_(self) -> Any:
        if self._pool is None:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor

            force_one_thread()                           # m-9: the workers inherit it at their spawn, before numpy
            ctx = mp.get_context("spawn")
            self._gate = ctx.Lock() if self.stagger_loads else None
            self._pool = ProcessPoolExecutor(max_workers=self.workers, mp_context=ctx, initializer=_init_reader,
                                             initargs=(dict(self.part), self._gate))
        return self._pool

    def _submit(self, batches: Sequence[Sequence[tuple[str, tuple]]]) -> list[Any]:
        from concurrent.futures.process import BrokenProcessPool

        from extended import survey_parallel as SPL

        pool = self._pool_()
        try:
            return [pool.submit(_work_reader, list(b)) for b in batches]
        except BrokenProcessPool as e:
            raise SPL._crashed(e) from e

    def close(self) -> None:
        if self._pool is not None:
            self._pool.shutdown(wait=True, cancel_futures=True)
            self._pool = None
            self._gate = None
        self.counts["dropped"] += len(self._pending)
        self._pending.clear()
        if self.journal is not None:
            self.journal.close()


__all__ = ["TASK", "SIZES", "P14", "STRESS_SIZE", "SHARED_CAP_TEXT", "news_context", "EngineRefused", "CombinedRunner",
           "size_protocol", "Scorer", "latency_probe", "EngineReader", "real_part", "force_one_thread", "json_plain", "build_reader",
           "real_reader", "SMOKE_SEEDS", "smoke_protocol", "flatten_smoke", "reader_params", "READER_CALLS",
           "reader_key", "compute", "CachedReader"]

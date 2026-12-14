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
        if not (isinstance(nw, CN.DayWindows) and nw.news_rule is self.news_rule):
            w = dataclasses.replace(w, news_windows=self.news_rule.for_days(w.dates))   # the route under the rule
        RN.DesignRunner.world.fset(self, w)

    def job(self, schedule: Mapping[str, Any], base: Any) -> Any:
        from extended import survey_parts as SP

        rspace = SP.route_space(schedule["slots"])
        if SP.expand(rspace, schedule["design"]) != dict(schedule["route_design"]):
            raise RN.RunnerRefused("REFUSED: the schedule's route design is not survey_parts.expand's")
        j = RN.design_job(schedule["design"], rspace, base=base, side_rules=self.side_rules,
                          source_params=self.source_params, band=CSP.BAND)
        args = CN.with_keys(j.args, rule=self.news_rule, m3=self.m3, cap=CN.SHARED_CAP)   # section 1's named keys
        return dataclasses.replace(j, args=args, provenance={**dict(j.provenance), "joint_cap": SHARED_CAP_TEXT})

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
        from extended import survey as SV

        if self._flatten is None:
            self._flatten = CN.NewsRule.load(CN.FLATTEN)
        d = CSP.design_of(cell, self.base)
        try:
            st = CN.flatten_stress(self.rn, self.schedule_of(d), size_protocol(self.spec, STRESS_SIZE), self._flatten,
                                   m3=self.rn.m3)
        except RN.RunnerRefused as e:                  # e.g. no trade left under the flatten rule: recorded, beside
            return {"arm": CN.stress_key(CN.STRESS_ARM), "deciding": False, "refused": f"runner: {e}",
                    "calendar": dict(self._flatten.key)}
        floor = "holds"
        try:
            SV.news_check_arms(self.news_ctx, {st["arm"]: st["news"]})
        except SV._Refused as e:
            floor = str(e)
        r = self.sc.reading(f"{CV.cell_id(cell)}|{st['arm']}", st["values"], st["starts"])
        return {"arm": st["arm"], "deciding": False, "composite": float(r.value), "limits": dict(r.limits),
                "floors": dict(r.floors), "news": st["news"], "news_floor": floor, "calendar": st["calendar"],
                "baselines": self.baseline_flatten()}

    def baseline_flatten(self) -> dict[str, Any]:
        """Q-297b part 3b (item 12 for the baselines; section 6 (b)): the six baselines' arms under the flatten stress,
        read once at the deciding size and kept -- each job from its bundle built under the flatten rule
        (`CombinedRunner.rule_bundles`, `combined_baselines.survey_jobs(..., stress=True)`, P-14e and P-16e elected
        from those), its arm `combined_news.baseline_flatten_stress` on the stress's world, scored as every reading
        is, its major-news floor read and recorded -- **beside only**: nothing here ranks, keeps or refuses anything.
        A stand-in runner (no rule bundles) records that it was not read."""
        from extended import survey as SV

        if self._baseline_flatten is not None:
            return self._baseline_flatten
        if not isinstance(self.rn, CombinedRunner):
            self._baseline_flatten = {"not_read": "the runner holds no bundles under the flatten rule"}
            return self._baseline_flatten
        if self._flatten is None:
            self._flatten = CN.NewsRule.load(CN.FLATTEN)
        rule, w = self._flatten, self.rn.world
        p = size_protocol(self.spec, STRESS_SIZE)
        try:
            jobs = CB.survey_jobs(w, rule=rule, m3=self.rn.m3, bundles=self.rn.rule_bundles(rule), stress=True)
        except CB.BaselineRefused as e:
            raise EngineRefused(str(e)) from e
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
        self._baseline_flatten = out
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


__all__ = ["TASK", "SIZES", "P14", "STRESS_SIZE", "SHARED_CAP_TEXT", "news_context", "EngineRefused", "CombinedRunner",
           "size_protocol", "Scorer", "latency_probe", "EngineReader"]

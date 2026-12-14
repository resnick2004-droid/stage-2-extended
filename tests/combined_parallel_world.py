"""Q-299's synthetic world for `tests/test_combined_parallel.py`: a reader of the combined survey with no engine and no
bar -- every reading a pure function of its call (its composite per seed index a planted level plus noise keyed by
sha256 of the reading's id and size, never Python's salted `hash`), so a worker process builds the same reader from
the part `{"factory": "combined_parallel_world:reader", "kwargs": {...}}` and reads the same bytes. It writes beside as
the engine reader does (`combined_engine.EngineReader`): a design's entry replaced whole at each read, the `rl3`
probe's fill set on it, each size's baselines' reports; and a flatten stress with the six baselines' stress read once
and kept.

The planted defects a test may switch on (`kwargs`): `impure` (a cell's noise counts the calls this process made --
the parallel identity's positive control: two workers must then differ from the serial run; on the cells only, so the
pre-gate's recompute still holds), `oom_at` (a cell id
whose reading raises `MemoryError` in a worker process only: a worker's crash), `refuse_at` (a size at which every
cell's reading raises: a late refusal), `fail_build` (the construction raises: a run that fails before its once-record).

No seed of a declaration: the noise is keyed by the reading's own id; nothing here draws.
"""
from __future__ import annotations

import hashlib
import multiprocessing as mp
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
STARTS = ("2020-01-02", "2023-12-28")
LIMIT = ("not_paid_within_B", 0.5, "<=")


def _noise(rid: str, size: str, n: int) -> np.ndarray:
    h = hashlib.sha256(f"{rid}|{size}".encode("utf-8")).digest()
    u = np.frombuffer(hashlib.sha256(h + b"noise").digest() * (1 + n // 32), dtype=np.uint8)[:n].astype(float)
    return (u - 127.5) / 127.5


class World:
    def __init__(self, *, impure: bool = False, oom_at: str | None = None, refuse_at: str | None = None,
                 fail_build: bool = False):
        from extended import combined_space as CSP
        from extended import combined_survey as CV

        if fail_build:
            raise RuntimeError("planted: the reader's construction fails")
        self.spec = CV.load_spec(DRAFT.read_bytes())
        self.CV, self.CSP = CV, CSP
        self.win = CSP.Cell(1500.0, "table", "off", 2)
        self.levels = {c: 0.0 for c in CSP.cells()}
        self.levels[self.win] = 1.0
        for n in CV.s3_neighbours(self.win):
            self.levels[n] = 0.97                       # a plateau along S3, within delta* of the winner
        self.impure, self.oom_at, self.refuse_at = bool(impure), oom_at, refuse_at
        self._n = 0
        self.beside: dict = {}
        self.baseline_beside: dict = {}
        self._bf: dict | None = None

    def _idx(self, size: str):
        return self.spec.plateau_seeds if size == "plateau" else self.spec.sizes[size][0]

    def _reading(self, rid: str, level: float, size: str, refused: str | None = None, bump: bool = False):
        idx = np.asarray(self._idx(size), float)
        comp = level + 0.05 * np.sin(idx * 1.7 + 0.3) + 0.01 * _noise(rid, size, idx.size)
        if self.impure and bump:                        # planted: the process's own call count leaks into a cell
            self._n += 1
            comp = comp + 1e-9 * self._n
        lim = {LIMIT[0]: (0.1, LIMIT[1], LIMIT[2])}
        fl = {self.CV.NO_HARM: True, self.CV.DO_NOTHING: True}
        return self.CV.Reading(rid, comp, lim, fl, refused)

    def starts(self, size):
        return list(STARTS)

    def cell(self, c, size):
        rid = self.CV.cell_id(c)
        if self.oom_at == rid and mp.parent_process() is not None:
            raise MemoryError("planted: a worker out of memory")
        if self.refuse_at == size:
            raise RuntimeError(f"planted: a refusal at the {size} size")
        self.beside[rid] = {"size": size, "m3": int(_noise(rid, size, 1)[0] * 100)}
        return self._reading(rid, self.levels.get(c, 0.0), size, bump=True)

    def plateau(self, c):
        return self.cell(c, "plateau")

    def probe(self, c, kind, size, base_kind):
        rid = f"{self.CV.cell_id(c)}|probe={kind}"
        self.beside[rid] = {"size": size, "base_kind": base_kind}
        r = self._reading(rid, self.levels.get(c, 0.0), size)
        if kind == "rl3":
            self.beside.setdefault(rid, {})["rl3_fill"] = "planted fill"
        return r

    def baselines(self, size):
        self.baseline_beside[size] = {b: {"m3": i} for i, b in enumerate(self.CV.BASELINES)}
        return {b: self._reading(b, 0.5, size) for b in self.CV.BASELINES}

    def flatten_stress(self, c):
        if self._bf is None:
            self._bf = {b: {"composite": float(self._reading(f"{b}|flatten", 0.4, "deciding").value)}
                        for b in self.CV.BASELINES}
        r = self._reading(f"{self.CV.cell_id(c)}|flatten", 0.3, "deciding")
        return {"arm": "flatten_stress", "deciding": False, "composite": float(r.value), "baselines": self._bf}

    def control_diff(self):
        return ["cap"]

    def delta_star(self):
        return 0.05

    def z_check(self):
        return 2.0


def reader(**kw) -> World:
    return World(**kw)


def part(**kw) -> dict:
    return {"factory": "combined_parallel_world:reader", "kwargs": dict(kw)}


# ------------------------------------------------------------- Q-299 fix round 1 (m-7): the toy world's engine reader


def _arm_digest(arm) -> "np.ndarray":
    """A reading's composite on the toy engine: each arm key's sha256 (its dtype, shape and bytes) as an exact float --
    so two readings are equal only when their arms are byte for byte."""
    out = []
    for k in sorted(arm):
        a = np.ascontiguousarray(np.asarray(arm[k]))
        h = hashlib.sha256(f"{k}|{a.dtype}|{a.shape}|".encode("utf-8") + (a.tobytes() if a.dtype != object
                                                                         else repr(a.tolist()).encode("utf-8")))
        out.append(float(int(h.hexdigest()[:12], 16)))
    return np.asarray(out or [0.0], dtype=float)


class _DigestScorer:
    """The toy engine's scorer: the reading carries its arm's digest (`_arm_digest`), so the identity reads the arms."""

    def reading(self, rid, arm, starts, no_harm=None, refused=None, size=None, seeds=None):
        from extended import combined_survey as CV

        prov = {} if size is None else {"size": size, "seeds": tuple(seeds or ()), "starts": tuple(starts)}
        return CV.Reading(rid, _arm_digest(arm), {}, {} if no_harm is None else {"no_harm": bool(no_harm)}, refused,
                          **prov)


_ORIG: dict = {}


def toy_engine(refuse=None):
    """m-7: `combined_engine.EngineReader` itself on the toy world (`tests/combined_part2_child.py`'s: its runner, its
    bundles stood in, the light protocol a size -- an offset each, so every size reads other starts), the band set
    aside so the toy route trades (as part 2b's wiring test does), every cell the toy design; `refuse` the (reading
    id, size) pairs whose run the runner refuses (planted: `EngineReader._read` returns before it writes `beside`).
    The module patches are this process's (a worker builds its own through the same call)."""
    import combined_part2_child as P2

    from extended import combined_engine as CE
    from extended import combined_survey as CV
    from extended import survey_parts as SP
    from extended import survey_runner as RN

    for k, v in _ORIG.items():                           # the spec loads against the module as declared
        setattr(CE, k, v) if k == "size_protocol" else setattr(CE.CSP, k, v)
    _ORIG.setdefault("size_protocol", CE.size_protocol)
    _ORIG.setdefault("design_of", CE.CSP.design_of)
    _ORIG.setdefault("BAND", CE.CSP.BAND)
    spec = CV.load_spec(DRAFT.read_bytes())
    rule, m3 = P2._news()
    w = P2.RDC.world()
    d = P2.RDC.toy(P2.RDC._W["sp"])
    rn = P2._runner(w, rule, m3)
    offsets = {"screen": 0, "deciding": 1, "reread": 2, "plateau": 3}
    CE.size_protocol = lambda s, size: P2._light(rn.world, offsets[size])
    CE.CSP.design_of = lambda cell, base, *x: d
    CE.CSP.BAND = None
    planted = {tuple(x) for x in (refuse or ())}

    class ToyEngine(CE.EngineReader):
        def _read(self, rid, design, size):
            if (rid, size) not in planted:
                return super()._read(rid, design, size)

            def refused(*a, **k):
                raise RN.RunnerRefused(f"planted (m-7): the runner refuses {rid} at {size}")

            self.rn.design_run = refused
            try:
                return super()._read(rid, design, size)
            finally:
                del self.rn.design_run

    return ToyEngine(rn, spec, _DigestScorer(), base_design=d, gate=lambda v: None, gate_keys=(),
                     news_ctx=P2._toy_ctx(), schedule_of=SP.make_schedule())


def toy_engine_part(refuse=None) -> dict:
    return {"factory": "combined_parallel_world:toy_engine", "kwargs": {"refuse": [list(x) for x in (refuse or ())]}}

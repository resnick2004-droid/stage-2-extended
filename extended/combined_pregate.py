"""Q-297b item 15 (E-411 (6), E-412 (1); the combined survey's draft, sections 6, 9 and 14 step 3): **the pre-gate
baseline reading's runner** -- the six baselines of section 1 at the deciding size under this family's convention, one
clean run under `run.lock` before the go row, and E-015's re-check on it, refusing.

    from extended import combined_pregate as PG
    p = PG.protocol(spec)                          # SEED-1's indices 0 to 15, every 5th start: the deciding size's
    starts, arms = PG.read(reader)                 # the reader's own deciding-size baseline call, nothing else
    got = PG.readings(scorer, starts, arms)        # {baseline: combined_survey.Reading}
    info = PG.check(got)                           # E-015: the best of the registered four inside every limit, else
                                                   # PreGateExitB (exit (B), before the go row)

**Keyed exactly as the survey's deciding-size baseline arm** (section 9): `protocol` is `combined_engine.size_protocol`
at the deciding size, refused unless its seed indices are `combined_seeds.pre_gate_range()` and its stride the
deciding size's; `read` is `combined_engine.EngineReader.baseline_arms("deciding")` -- the very call the survey's
reader makes before its promotion -- so the survey's own reading repeats it and must equal it byte for byte
(`combined_reading.recompute_equality`, section 6). **The refusing limit check** (`check`): the best baseline is the
highest deciding-size composite among the registered four (ties by name); it sits inside every limit at its point
estimate, else `PreGateExitB` -- the search closes by exit (B), its k unspent, before the go row (E-015). P-14e's and
P-16e's limits are printed beside; what the check does not cover (P-14e or P-16e the best of six) is stated beside it
(`NOT_COVERED`, the red team's n-6). **The rows** (`rows`): per baseline its composite (mean and standard error over
the seeds), each limit's value, bound, direction and inside; the run's script writes them with a sidecar
(`scripts/combined_pregate.py`). Nothing here writes a file or reads a bar; the reader's world is the lead's clean
run's.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

import numpy as np

from extended import combined_engine as CE
from extended import combined_seeds as CSS
from extended import combined_survey as CV

TASK = "Q-297b"
SIZE = CSS.PRE_GATE_SIZE
NOT_COVERED = ("E-015's check covers the best of the registered four; if P-14e or P-16e is the best of the six and "
               "sits outside a limit, an elected design equal to it cannot pass -- a loss of power for the elected "
               "half, never a false pass (the red team's n-6; E-412 (5))")
ROW_KEYS = ("baseline", "measure", "value", "bound", "direction", "inside")


class PreGateExitB(RuntimeError):
    """E-015's re-check failed: the best registered baseline sits outside a limit -- exit (B)."""

    def __init__(self, info: Mapping[str, Any]):
        super().__init__(f"{CV.EXIT_B}: {info.get('best')} outside {sorted(k for k, v in info['limits'].items() if not v)}")
        self.info = dict(info)


class PreGateRefused(RuntimeError):
    """A defect of the pre-gate reading's keying or rows."""


def protocol(spec: CV.CombinedSpec) -> Any:
    """The pre-gate reading's protocol: the survey's deciding size's, checked against section 12's pre-gate range."""
    p = CE.size_protocol(spec, SIZE)
    if tuple(p.seeds) != CSS.pre_gate_range() or tuple(p.starts) != (int(CSS.START_STRIDE[SIZE]), 0):
        raise PreGateRefused(f"REFUSED (Q-297b item 15): the pre-gate protocol {tuple(p.seeds)}, {tuple(p.starts)} is "
                             "not the deciding size's (section 9)")
    return p


def read(reader: CE.EngineReader) -> tuple[tuple[str, ...], dict[str, Mapping[str, Any]]]:
    """The six baselines' arms at the deciding size: the reader's own deciding-size baseline call."""
    protocol(reader.spec)
    starts, arms = reader.baseline_arms(SIZE)
    CV.check_starts(starts)
    if tuple(arms) != CV.BASELINES:
        raise PreGateRefused(f"REFUSED (Q-297b item 15): the pre-gate reads the six of section 1 in order, got "
                             f"{tuple(arms)}")
    return starts, arms


def readings(scorer: CE.Scorer, starts: Sequence[str], arms: Mapping[str, Mapping[str, Any]]
             ) -> dict[str, CV.Reading]:
    return {b: scorer.reading(b, arms[b], starts) for b in CV.BASELINES}


def check(got: Mapping[str, CV.Reading]) -> dict[str, Any]:
    """E-015's re-check, refusing (the module docstring)."""
    ok, best, info = CV.best_baseline_check(got)
    info = {**info, "not_covered": NOT_COVERED}
    if not ok:
        raise PreGateExitB(info)
    return info


def rows(got: Mapping[str, CV.Reading]) -> list[dict[str, Any]]:
    """The result's rows: per baseline its composite's mean and standard error, each limit's value against its bound."""
    out: list[dict[str, Any]] = []
    for b in CV.BASELINES:
        r = got[b]
        c = np.asarray(r.composite, float)
        se = float(c.std(ddof=1) / math.sqrt(c.size)) if c.size > 1 else float("nan")
        out.append({"baseline": b, "measure": "composite", "value": float(c.mean()), "bound": float("nan"),
                    "direction": "", "inside": True})
        out.append({"baseline": b, "measure": "composite_se", "value": se, "bound": float("nan"), "direction": "",
                    "inside": True})
        for name, (v, bd, d) in sorted(r.limits.items()):
            out.append({"baseline": b, "measure": name, "value": float(v), "bound": float(bd), "direction": d,
                        "inside": bool(v <= bd if d == "<=" else v >= bd)})
    return out


__all__ = ["TASK", "SIZE", "NOT_COVERED", "ROW_KEYS", "PreGateExitB", "PreGateRefused", "protocol", "read", "readings",
           "check", "rows"]

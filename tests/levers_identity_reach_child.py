"""Q-238b's synthetic reach check, the child of `tests/test_levers_identity_sample.py` (its own process: the job builds
on the vendored engine). The real-bar levers identity's own body (`identity/topstep_fast_levers_identity.py`: its
space, base point, variants with their reach settings, `run_variant` and Q-238b's sample rule `sample_units`) on a
synthetic world (`tests/survey_parts_world.py`'s long span, S1 stood in by `survey_route_world.s1_loaded`, the route's
stop band by the caps, `band_at_caps`: the toys' stops lie below the midpoint risks' band), under the
tests' role (`survey_topstep_tests`, part SV-T) and the tests' share-one audit spec (`tests_all`: every lane compared
with F-13's replay, values included) -- never the identity's role on a toy. No bar store, no result file.

    python tests/levers_identity_reach_child.py [numba|numpy]

Prints one JSON line last: every job's lanes, compared lanes, required branch counts, idle groups and verdict, and the
identity's own `verdict` over them.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

T0 = time.perf_counter()
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

if __name__ == "__main__":
    # E-328 m2-1: the tests' audit spec is admitted under pytest only, which needs pytest loaded as well as its
    # variable; this helper runs as a child of a pytest test (its variable inherited), so it loads pytest
    import pytest  # noqa: E402, F401

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

from extended import survey_parts as SP  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402
from extended import triggers as T  # noqa: E402

TESTS_SPEC = "tests_all"


def identity_module():
    spec = importlib.util.spec_from_file_location("q238b_levers_identity_child",
                                                  ROOT / "identity" / "topstep_fast_levers_identity.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tests_coin() -> tuple:
    """(seed, part) of the tests' role: the survey block's tests seed, checked to draw coin keys in part SV-T."""
    seed, part = SVS.issue("survey_topstep_tests"), SVS.PARTS["SV-T"]
    SVS.check_use(seed, "coin", part)
    return seed, part


def reach(kernel: str) -> dict:
    m = identity_module()
    b = PW.bars(long=True)
    hist = T.History.from_bars(b)
    cal = RW.fake_sources(b)
    kinds = RW.day_kinds(hist)
    days = [str(x) for x in hist.days]
    units = m.sample_units(days)
    out: dict = {"kernel": kernel, "sessions": len(days), "units": len(units), "lanes_a_unit": len(m.IDENTITY_SEEDS),
                 "lane_sessions": m.lane_sessions(units), "jobs": []}
    # the route's stop band stood in by the caps (`survey_route_world.band_at_caps`, as the runner child's engine checks
    # do): the toy bars' stops lie below the band of the identity's midpoint risks, which would stand every day aside;
    # the subject here is the levers' reach on the identity's sample, not the band
    with RW.s1_loaded(), RW.band_at_caps():
        sp = SP.make_space(slots=m.SLOTS, sources=m.SOURCES, held=SP.HELD, design_wide=SP.DESIGN_WIDE)
        rsp = SP.route_space(m.SLOTS)
        base = m.design_point(sp)
        results = []
        for name, over in m.VARIANTS.items():
            d = m.variant(sp, base, over)
            recs = m.run_variant(name, d, rsp, hist, kinds, cal, lambda s: RW.FEE, RW.TICK_VALUE, RW.ENTRY_TICKS,
                                 coin_of=tests_coin, audit_spec=TESTS_SPEC, kernel=kernel)
            for r in recs:
                r["reach"] = {k: d[k] for k in over}
            results.extend(recs)
    holds, said, vac = m.verdict(results)
    out.update(jobs=results, holds=holds, verdict=said, vacuous=vac,
               scopes={k: v for k, v in m.SCOPES.items() if any(r["variant"] == k for r in results)},
               a8_seats=next(r["reach"]["A6"] for r in results if r["variant"] == "A8_on"),
               least_seats=int(sp.dim("A6").lo))
    return out


def main(argv: list[str]) -> int:
    kernel = argv[1] if len(argv) > 1 else "numba"
    if kernel == "numba":
        try:
            import numba  # noqa: F401
        except ImportError:
            kernel = "numpy"
    res = reach(kernel)
    res["child_s"] = round(time.perf_counter() - T0, 1)
    print(json.dumps(res, sort_keys=True, default=str), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

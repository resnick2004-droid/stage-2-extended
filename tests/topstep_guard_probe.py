"""Q-237 (E-323 (3) B-1): the run-time guard's probe. Run by `tests/test_topstep_guard.py` in its own process **with
pytest's variable removed from its environment**, so no named exemption applies (its main file is this one): every way
of reaching the fast path or its kernel outside an open `Audit` -- the red team's bypass forms executed, not only read
-- must refuse, and a run through `Audit` must not. Prints one JSON line {case: "refused" | "ran" | "error: ..."}.
Synthetic only (`tests/topstep_fast_fixture.py`); no bar, no result."""
from __future__ import annotations

import functools
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

import topstep_fast_fixture as FX  # noqa: E402
from extended import topstep_audit as TA  # noqa: E402
from extended import topstep_fast as TF2  # noqa: E402
from extended import topstep_kernel as KN  # noqa: E402

BLOCKS, ARGS, FACTS = FX.job("base")
KW = dict(seed=FX.SEED, part=FX.PART, history=0)


def _sim(fn=None, **extra):
    f = fn or TF2.simulate
    return f(BLOCKS, ARGS, FACTS, 0, range(2), 5, **KW, **extra)


def _pool_child(_):
    return TF2.simulate(BLOCKS, ARGS, FACTS, 0, range(2), 5, **KW)


def _try(fn) -> str:
    try:
        fn()
    except TA.GuardRefused:
        return "refused"
    except TA.AuditRefused as e:
        return "refused" if "REFUSED" in str(e) else f"error: {e}"[:200]
    except Exception as e:                                   # noqa: BLE001
        if "REFUSED (E-323 B-1)" in str(e):                  # a pool child's refusal, re-raised in the parent
            return "refused"
        return f"error: {type(e).__name__}: {e}"[:200]
    return "ran"


def main() -> None:
    import concurrent.futures as cf

    out: dict = {"exemption": TA.exemption()}
    keys = np.zeros((2, 2), np.uint64)
    out["direct simulate"] = _try(lambda: _sim())
    out["private body"] = _try(lambda: TF2._simulate(BLOCKS, ARGS, FACTS, 0, range(2), 5, **KW))
    out["bound alias"] = _try(lambda: _sim(fn=TF2.simulate))
    out["partial"] = _try(lambda: functools.partial(TF2.simulate, BLOCKS, ARGS, FACTS)(0, range(2), 5, **KW))
    out["getattr"] = _try(lambda: _sim(fn=getattr(TF2, "simulate")))
    out["sys.modules"] = _try(lambda: _sim(fn=sys.modules["extended." + "topstep_fast"].simulate))
    out["dynamic import"] = _try(lambda: _sim(fn=importlib.import_module("extended." + "topstep_fast").simulate))

    def pool():
        with cf.ProcessPoolExecutor(max_workers=1) as ex:
            list(ex.map(_pool_child, [0]))
    out["pool map (a child process)"] = _try(pool)
    out["kernel make"] = _try(lambda: KN.make(0))
    out["kernel uniforms"] = _try(lambda: KN.uniforms(keys, 0, 4, False))
    out["kernel walk"] = _try(lambda: KN.walk(keys, 0, 4, np.ones(2), np.ones(2), 1.0, False))
    out["kernel walk_ib"] = _try(lambda: KN.walk_ib(np.zeros((2, 4), np.uint64), np.ones(2), np.ones(2), 1.0))
    out["tests spec outside pytest"] = _try(lambda: TA.Audit("tests"))
    out["run outside the with block"] = _try(lambda: TA.Audit("q237_identity_rate").run(BLOCKS, ARGS, FACTS, 0,
                                                                                        range(2), 5, **KW))

    def inside_but_direct():
        with TA.Audit("q237_identity_rate"):
            _sim()
    out["direct call inside an open audit"] = _try(inside_but_direct)

    def mutant_through_audit():
        with TA.Audit("q237_identity_rate") as au:
            au.run(BLOCKS, ARGS, FACTS, 0, range(16), 63, **KW, kernel="numpy", logic_mutant="fee_log")
    out["planted defect through an audit"] = _try(mutant_through_audit)
    out["mutant ledger"] = _try(lambda: _sim(rules=ARGS["path"]["rules"]))
    out["kernel mutant"] = _try(lambda: _sim(kernel_mutant=1))

    def clean():
        with TA.Audit("q237_identity_rate") as au:
            au.run(BLOCKS, ARGS, FACTS, 0, range(32), 63, **KW, kernel="numpy")
        out["clean audit result"] = au.result
    out["clean run through an audit"] = _try(clean)
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    main()

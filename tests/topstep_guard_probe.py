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
#: history 1: the run's own audit role (`q237_identity_rate`) is drawn here at a history the run never reads (E-328
#: m2-2: the run's is 0)
KW = dict(seed=FX.SEED, part=FX.PART, history=1)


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
        out["clean audit results"] = [len(r.lanes) for r in au.results]
    out["clean run through an audit"] = _try(clean)
    out.update(b2_1())
    out.update(m3())
    out.update(m2_reference())
    print(json.dumps(out, default=str))


def m2_reference() -> dict:
    """Q-238 fix round (the red team's m-2), under no exemption: a lever job's audit runs clean, and each store into
    its TB side -- F-13's replay, RD-03's lever path, TB's replay reached through it, a LeverState method -- refuses the
    audit, a `functools.wraps` wrapper (which copies the name and the module) included."""
    import topstep_lever_fixture as LX
    from extended import levers_path as LP
    from extended import survey_replay as SRP

    out: dict = {}
    blocks, args, facts, spec = LX.lever_job("react_one")
    kw = dict(seed=FX.SEED, part=FX.PART, history=1, kernel="numpy", levers=spec["levers"], min_rpc=spec["min_rpc"],
              block_sessions=len(blocks), dates=spec["dates"], calendar=spec["calendar"])

    def go():
        with TA.Audit("q237_identity_rate") as au:
            au.run(blocks, args, facts, 0, range(32), 63, **kw)
        out["m-2 the clean lever audit's result"] = au.result

    out["m-2 a lever job's audit, clean"] = _refused_b2(go)

    def wrapped(f):
        @functools.wraps(f)
        def w(*a, **k):
            return f(*a, **k)
        return w

    cases = {"m-2 survey_replay.simulate wrapped": (SRP, "simulate", wrapped),
             "m-2 survey_replay.replay replaced": (SRP, "replay", lambda f: (lambda *a, **k: f(*a, **k))),
             "m-2 levers_path.simulate_lockstep_path wrapped": (LP, "simulate_lockstep_path", wrapped),
             "m-2 TB's replay replaced through survey_replay": (SRP.TB, "replay", wrapped),
             "m-2 a LeverState method replaced": (LP.LeverState, "reactivate", wrapped)}
    for label, (obj, name, mk) in cases.items():
        orig = vars(obj)[name] if isinstance(obj, type) else getattr(obj, name)
        setattr(obj, name, mk(orig))
        try:
            out[label] = _refused_b2(go)
        finally:
            setattr(obj, name, orig)
    out["m-2 restored, clean again"] = _refused_b2(go)
    out["m-2 TB's replay restored"] = SRP.TB.replay is SRP.REPLAY
    return out


def m3() -> dict:
    """Q-238, the fix check's m3-1 to m3-3 at run time, under no exemption: a function the audit calls replaced
    through `Audit.run.__globals__` refuses the audit; a context copied inside an admitted call admits nothing once
    the call returned (the body, the kernel); a refused re-entrant call caught inside the audit's run fails the audit."""
    import contextvars

    out: dict = {}

    def go(au, args=None, lanes=32):
        au.run(BLOCKS, ARGS if args is None else args, FACTS, 0, range(lanes), 63, **KW, kernel="numpy")

    def globals_replaced():
        g = TA.Audit.run.__globals__
        orig = g["compare_lanes"]
        g["compare_lanes"] = lambda a, b, v=True: [None] * len(a)
        try:
            with TA.Audit("q237_identity_rate") as au:
                go(au)
        finally:
            g["compare_lanes"] = orig
    out["m3-1 a function the audit calls replaced through its globals"] = _refused_b2(globals_replaced)

    captured: dict = {}

    class Spy(dict):
        def __getitem__(self, k):
            captured.setdefault("ctx", contextvars.copy_context())
            if captured.get("reenter"):
                try:
                    _sim()
                except TA.GuardRefused:
                    captured["refused"] = captured.get("refused", 0) + 1
            return dict.__getitem__(self, k)

    def capture():
        with TA.Audit("q237_identity_rate") as au:
            go(au, args=Spy(ARGS))
        captured["clean"] = au.result is not None
    out["m3-2 the capturing run itself"] = _refused_b2(capture)
    ctx = captured.get("ctx")
    keys = np.zeros((2, 2), np.uint64)
    out["m3-2 the private body from a copied context"] = _try(
        lambda: ctx.run(TF2._simulate, BLOCKS, ARGS, FACTS, 0, range(2), 5, **KW))
    out["m3-2 the kernel from a copied context"] = _try(lambda: ctx.run(KN.uniforms, keys, 0, 4, False))
    captured.clear()
    captured["reenter"] = True

    def reentrant_caught():
        with TA.Audit("q237_identity_rate") as au:
            go(au, args=Spy(ARGS))
    out["m3-3 a refused re-entrant call caught inside the run"] = _refused_b2(reentrant_caught)
    out["m3-3 re-entrant calls refused"] = int(captured.get("refused", 0))
    return out


def _refused_b2(fn) -> str:
    """E-328 B2-1's controls: "refused" when the form raises the audit's refusal (`AuditRefused`, `GuardRefused`, or
    the spec module's `AuditSeedRefused`); "ran" when it completes; else the error."""
    from extended import topstep_seeds as TS

    try:
        fn()
    except (TA.AuditRefused, TS.AuditSeedRefused) as e:
        return "refused" if "REFUSED" in str(e) else f"error: {e}"[:200]
    except Exception as e:                                   # noqa: BLE001
        return f"error: {type(e).__name__}: {e}"[:200]
    return "ran"


def b2_1() -> dict:
    """E-328 B2-1: every way of emptying an `Audit` refuses, under no exemption. Each case would otherwise run lanes
    on the fast path with none audited, or hand out results the audit did not clear."""
    import dataclasses

    from extended import topstep_seeds as TS

    out: dict = {}
    run = dict(blocks=BLOCKS, args=ARGS, facts=FACTS)

    def go(au, lanes=32):
        au.run(run["blocks"], run["args"], run["facts"], 0, range(lanes), 63, **KW, kernel="numpy")

    def share_reassigned():
        with TA.Audit("q237_identity_rate") as au:
            au.share = 0.0
            go(au)
    out["B2-1 share reassigned"] = _refused_b2(share_reassigned)

    def least_count_reassigned():
        with TA.Audit("q237_identity_rate") as au:
            au.min_lanes = 0
            go(au)
    out["B2-1 least count reassigned"] = _refused_b2(least_count_reassigned)

    def counter_reassigned():
        with TA.Audit("q237_identity_rate") as au:
            au.audited = 10 ** 6
    out["B2-1 counter reassigned"] = _refused_b2(counter_reassigned)

    def subclass():
        class Quiet(TA.Audit):
            def pick(self, *a, **k):
                return []

        with Quiet("q237_identity_rate") as au:
            go(au)
    out["B2-1 subclass"] = _refused_b2(subclass)

    def spec_replaced_on_the_audit():
        with TA.Audit("q237_identity_rate") as au:
            au.spec = TS.AUDIT_SPECS["tests_tiny"]
            go(au)
    out["B2-1 spec replaced on the audit"] = _refused_b2(spec_replaced_on_the_audit)

    def spec_replaced_in_the_table():
        sp = TS.AUDIT_SPECS["q237_identity_rate"]
        try:
            TS.AUDIT_SPECS["q237_identity_rate"] = dataclasses.replace(sp, share=1e-12)    # type: ignore[index]
        except TypeError:
            raise TS.AuditSeedRefused("REFUSED: the spec table is read-only") from None
        with TA.Audit("q237_identity_rate") as au:
            go(au)
    out["B2-1 spec replaced in the table"] = _refused_b2(spec_replaced_in_the_table)

    def spec_altered_in_place():
        sp = TS.AUDIT_SPECS["q237_identity_rate"]
        was = sp.share
        object.__setattr__(sp, "share", 1e-12)
        try:
            with TA.Audit("q237_identity_rate") as au:
                go(au)
        finally:
            object.__setattr__(sp, "share", was)
    out["B2-1 spec altered in place"] = _refused_b2(spec_altered_in_place)

    def member_replaced_on_the_class():
        TA.Audit.pick = lambda self, *a, **k: []
    out["B2-1 member replaced on the class"] = _refused_b2(member_replaced_on_the_class)

    def member_replaced_past_the_seal():
        orig = vars(TA.Audit)["pick"]
        type.__setattr__(TA.Audit, "pick", lambda self, *a, **k: [])
        try:
            with TA.Audit("q237_identity_rate") as au:
                go(au)
        finally:
            type.__setattr__(TA.Audit, "pick", orig)
    out["B2-1 member replaced past the seal"] = _refused_b2(member_replaced_past_the_seal)

    def fake_open_run():
        class Fake:
            is_open = True

        tok = getattr(TA, "_RUN").set(Fake())
        try:
            _sim()
        finally:
            getattr(TA, "_RUN").reset(tok)
    out["B2-1 a fake open run"] = _refused_b2(fake_open_run)

    def stale_ticket():
        with TA.Audit("q237_identity_rate") as au:
            tok = getattr(TA, "_RUN").set((au, object()))
            try:
                _sim()
            finally:
                getattr(TA, "_RUN").reset(tok)
    out["B2-1 an open audit's run variable without its ticket"] = _refused_b2(stale_ticket)

    held: dict = {}

    def exception_swallowed():
        try:
            with TA.Audit("q237_identity_rate") as au:
                held["au"] = au
                go(au)
                raise KeyboardInterrupt
        except KeyboardInterrupt:
            pass
        held["result"], held["failed"] = au.result, au.failed
        return au.results
    out["B2-1 exception swallowed: results"] = _refused_b2(exception_swallowed)
    out["B2-1 exception swallowed: result"] = held.get("result", "unset")
    out["B2-1 exception swallowed: failed"] = held.get("failed", "unset")

    def refusal_caught_inside():
        # every refusal inside the block caught there: the block then exits normally, and its exit refuses
        with TA.Audit("q237_identity_rate") as au:
            held["caught"] = au
            try:
                au.run(BLOCKS, ARGS, FACTS, 0, range(2), 5, **KW, kernel="numpy", logic_mutant="fee_log")
            except TA.AuditRefused:
                pass
            try:
                go(au)
            except TA.AuditRefused:
                pass
    out["B2-1 refusal caught inside the block"] = _refused_b2(refusal_caught_inside)
    out["B2-1 refusal caught inside the block: results"] = _refused_b2(lambda: held["caught"].results)

    def results_before_the_exit():
        with TA.Audit("q237_identity_rate") as au:
            go(au)
            return au.results
    out["B2-1 results read inside the block"] = _refused_b2(results_before_the_exit)

    def closed_early_by_hand():
        with TA.Audit("q237_identity_rate") as au:
            go(au)
            au.__exit__(None, None, None)                    # its own exit then refuses: an Audit is closed once
    out["B2-1 closed by hand inside the block"] = _refused_b2(closed_early_by_hand)

    def reinitialised():
        with TA.Audit("q237_identity_rate") as au:
            go(au)
            au.__init__("q237_identity_rate")
    out["B2-1 reinitialised inside the block"] = _refused_b2(reinitialised)
    return out


if __name__ == "__main__":
    main()

"""The child process of `tests/test_survey_cross.py` (Q-234, E-317 (2)): the survey runner's crossed designs -- an
inventory or pricing lever (A7, A8, A4, the vendored path's own arguments) with house money (A10) or Back2Funded (A12,
the lever path's options) -- on RD-03's toy campaigns (the engine's binary draws, `lockstep.binary_draw_factories`),
the vendored tree on its path; no bar, no result. Prints one JSON line last.

    python tests/survey_cross_child.py cross            # (a) each admitted pair triggered, the lever path's counters
                                                        #     clean, cash and the fees debited together; (b) with house
                                                        #     money and Back2Funded off, equal to the vendored path
    python tests/survey_cross_child.py cross-mutants    # (c) each planted mutant fails (a) or (b)

The toys' draws take seeds derived from the survey build's tests' role (`survey_parts_world.derived`, stream `CROSS`).
"""
from __future__ import annotations

import dataclasses
import inspect
import json
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402

from extended import levers_path as LP  # noqa: E402
from extended import levers_terms as LT  # noqa: E402
from extended import survey_runner as RN  # noqa: E402
from propedge.campaign import lockstep as V  # noqa: E402
from propedge.campaign.lockstep import binary_draw_factories  # noqa: E402

import survey_parts_world as PW  # noqa: E402

#: this child's stream of the tests' role (`survey_parts_world.derived`): the toys' draw seeds
CROSS = 2
HORIZON = 253
EDGE = 0.05                                        # RD-03's toys' edge (`tests/cl_synthetic.py`): passes, payouts, losses
BASE = {"S2": 2.0, "S3": 1000.0, "S4": 1000.0, "A3": "all", "A4": "standard", "A5": "standard", "A6": 5, "A7": 5,
        "A8": "off", "A10": "replace", "A11": 20, "A12": 0, "A18": "elig"}
#: the inventory and pricing settings crossed (each with its toy's other settings), the lever each moves; E-321 m-6
#: adds the other vendored arguments the space admits crossed: A5, A6, A11 and A18
INVENTORY = {"A7": {"A7": 7}, "A8": {"A8": "on", "A6": 1}, "A4": {"A4": "naf"}, "A5": {"A5": "consistency"},
             "A6": {"A6": 1}, "A11": {"A11": 8, "A7": 7}, "A18": {"A18": "lock", "S4": 150.0}}
#: the settings each m-6 lever is compared against (the base's own)
UNCROSSED = {"A5": {"A5": "standard"}, "A6": {"A6": 5}, "A11": {"A11": 20}, "A18": {"A18": "elig"}}
HOUSE = ("house_stop", "house_zero")
B2F = (1, 2)
#: the admitted pairs (E-315 (6): A10 with A12 refused; the space: A4 naf with A12 above zero refused)
PAIRS = ([(inv, "A10", h) for inv in INVENTORY for h in HOUSE]
         + [(inv, "A12", n) for inv in INVENTORY if inv != "A4" for n in B2F])
SEEDS = 3
_BASE_JOB: list = []


def base_job() -> RN.BaseJob:
    if not _BASE_JOB:
        _BASE_JOB.append(RN.base_job(seed=PW.derived(CROSS, 99), bankroll=1e9))
    return _BASE_JOB[0]


def design(inv: str, lever: str | None = None, value=None, **over) -> dict:
    d = {**BASE, **INVENTORY[inv]}
    if lever is not None:
        d[lever] = value
    d.update(over)
    return d


def toy_args(d: dict, job_args=None) -> tuple[dict, LP.Levers, object]:
    """The design's path arguments and levers from the runner's mapping, on the engine's binary draws (no policy: the
    binary draw reads the protocol's legs)."""
    job_args = job_args or RN.job_args
    args, lv, _ = job_args(d, base_job(), trades_per_day=1)
    path = dict(args["path"])
    path["risk_policy"] = None
    return path, lv, args["draws"]["protocol"]


def run(d: dict, k: int, *, vendored: bool = False, path_fn=None, job_args=None):
    path, lv, proto = toy_args(d, job_args)
    seed = PW.derived(CROSS, k)
    c, f = binary_draw_factories(proto, EDGE, seed, path["rules"])
    kw = {**path, "combine_draw_factory": c, "funded_draw_factory": f}
    if vendored:
        return V.simulate_lockstep_path(proto, seed=seed, horizon_days=HORIZON, **kw), None
    LP.take_published()
    fn = path_fn or LP.simulate_lockstep_path
    lp = fn(proto, seed=seed, horizon_days=HORIZON, **kw, levers=lv)
    return lp, LP.take_published()


def diff(a, b, where: str = "") -> str | None:
    """The first difference between two engine objects, field by field (arrays exactly, NaN equal to NaN)."""
    if dataclasses.is_dataclass(a) and dataclasses.is_dataclass(b):
        for f in dataclasses.fields(b):
            if f.name == "lever_counts":
                continue
            d = diff(getattr(a, f.name), getattr(b, f.name), f"{where}.{f.name}")
            if d:
                return d
        return None
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        x, y = np.asarray(a), np.asarray(b)
        if x.shape != y.shape or not np.array_equal(x, y, equal_nan=x.dtype.kind == "f"):
            return where
        return None
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return f"{where} keys"
        for k in a:
            d = diff(a[k], b[k], f"{where}[{k!r}]")
            if d:
                return d
        return None
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return f"{where} length"
        for i, (x, y) in enumerate(zip(a, b)):
            d = diff(x, y, f"{where}[{i}]")
            if d:
                return d
        return None
    if isinstance(a, float) and isinstance(b, float) and a != a and b != b:
        return None
    return None if a == b else where


def bought_while_queued(c: dict) -> int:
    """Closes at which an evaluation was bought while a pass waited (the lever path's per-close counts)."""
    acts = np.asarray(c["acts"])
    days = set(int(x) for x in c["purchase_days"])
    return int(sum(1 for d in days if d < len(acts) and int(acts[d][2]) > 0))


def lever_acts(inv: str, d: dict, lp, c: dict, k: int = 0, **kw) -> str | None:
    """The crossed inventory or pricing lever acting in its toy (else the case does not cross)."""
    if inv in UNCROSSED:
        if inv == "A6" and int(c["max_funded_live"]) != 1:
            return f"max_funded_live {c['max_funded_live']} is not A6 1"
        if inv == "A11" and not int(lp.purchase_budget.get("purchase_days_blocked", 0)):
            return "the purchase budget blocks no purchase day"
        other, _ = run({**d, **UNCROSSED[inv]}, k, **kw)
        return None if diff(lp, other, "path") is not None else f"{inv} = {d[inv]} runs as {UNCROSSED[inv]}"
    if inv == "A7":
        return None if int(c["max_running"]) == int(d["A7"]) else f"max_running {c['max_running']} is not A7 {d['A7']}"
    if inv == "A8":
        return None if bought_while_queued(c) > 0 else "no evaluation bought while a pass waited (banking on)"
    sub, act = LT.naf_prices()
    subs = float(c["fees_subscription"]) / float(sub)
    if abs(subs - round(subs)) > 1e-9 or round(subs) < 1:
        return f"the subscriptions {c['fees_subscription']} are not whole multiples of the naf price {sub}"
    if abs(float(c["fees_activation"]) - float(act) * int(c["activations"])) > 1e-6:
        return f"the activations {c['fees_activation']} are not {c['activations']} at the naf price {act}"
    return None


def case_a(inv: str, lever: str, value, k: int, *, path_fn=None, job_args=None) -> list[str]:
    """(a) on one crossed toy: the pair triggered, the counters clean, cash and the fees debited together."""
    d = design(inv, lever, value)
    lp, c = run(d, k, path_fn=path_fn, job_args=job_args)
    tag = f"{inv} x {lever}={value} (toy {k})"
    out = []
    if lever == "A10" and int(c["house_triggered"]) != 1:
        out.append(f"{tag}: house money never triggers")
    if lever == "A12" and int(c["reactivations"]) < 1:
        out.append(f"{tag}: no reactivation")
    if lever == "A10" and value == "house_stop" and int(c["house_purchases_after_trigger"]):
        out.append(f"{tag}: house_purchases_after_trigger = {c['house_purchases_after_trigger']} under house_stop")
    if lever == "A12" and abs(float(c["reactivation_fees"]) - LT.reactivation_fee() * int(c["reactivations"])) > 1e-6:
        out.append(f"{tag}: the reactivation fees are not the record's price a reactivation")
    for key in ("house_fees_not_ahead", "house_closes_not_ahead"):
        if int(c[key]):
            out.append(f"{tag}: {key} = {c[key]}")
    if c["fees_by_kind_problem"]:
        out.append(f"{tag}: fees_by_kind_problem (the fees by kind are not the engine's total)")
    cash = np.asarray(lp.path.cash_series, float)
    if abs((lp.path.initial_bankroll - cash[-1]) + lp.path.total_payouts - lp.path.total_fees) > 1e-6:
        out.append(f"{tag}: cash and total_fees are not debited together")
    why = lever_acts(inv, d, lp, c, k, path_fn=path_fn, job_args=job_args)
    if why:
        out.append(f"{tag}: {why}")
    return out


def case_b(inv: str, k: int, *, path_fn=None, job_args=None) -> list[str]:
    """(b): the crossed design with house money and Back2Funded off equals the vendored path at the same arguments."""
    d = design(inv)
    lp, _ = run(d, k, path_fn=path_fn, job_args=job_args)
    vp, _ = run(d, k, vendored=True, job_args=job_args)
    w = diff(lp, vp, "path")
    return [] if w is None else [f"{inv} with A10 replace and A12 0 (toy {k}): differs from the vendored path at {w}"]


def controls() -> list[str]:
    """The checks bite: A8 off buys nothing while a pass waits on the same toy; A4 standard's fees fail the naf-price
    check on the same toy; the space refuses A10 with A12, and the lever loader A4 naf with A12 above zero."""
    out = []
    lp, c = run(design("A8", "A10", "house_zero", A8="off"), 0)
    if bought_while_queued(c):
        out.append("control: A8 off bought an evaluation while a pass waited")
    d = design("A4", "A10", "house_stop", A4="standard")
    lp, c = run(d, 0)
    if lever_acts("A4", d, lp, c) is None:
        out.append("control: A4 standard's fees pass the naf-price check")
    from extended import lever_space as LS
    from extended import survey_parts as SP

    if SP.uncrossed({"A10": "house_stop", "A12": 1}) is None:
        out.append("control: the space admits A10 with A12")
    try:                                                         # E-323 m2-9: its refusal type and its term only
        LS.check_design({"A4": "naf", "A12": 1})
        out.append("control: the lever loader admits A4 naf with A12 above zero")
    except LS.UnverifiedTerm as e:
        if "back2funded_fee_by_pricing_path" not in str(e):
            out.append(f"control: the naf refusal names another term: {e}")
    try:
        LS.check_design({"A4": "naf", "A12": 0})
    except LS.UnverifiedTerm as e:
        out.append(f"control: the loader refuses A4 naf with A12 zero: {e}")
    return out


def cross() -> dict:
    problems: list[str] = []
    counted = {}
    for inv, lever, value in PAIRS:
        for k in range(SEEDS):
            problems += case_a(inv, lever, value, k)
        counted[f"{inv} x {lever}={value}"] = SEEDS
    for inv in INVENTORY:
        for k in range(SEEDS):
            problems += case_b(inv, k)
    problems += controls()
    return {"ok": not problems, "problems": problems[:12], "pairs": counted, "identity_cases": len(INVENTORY) * SEEDS}


# ------------------------------------------------------------------------------------------------ (c) the mutants


def _src(fn) -> str:
    return textwrap.dedent(inspect.getsource(fn))


def _path_mutant(old: str, new: str, state_cls=None):
    """The lever path with one text edit (and, if given, its lever state class swapped), exec'd in a copy of its
    module's names: `levers_path.py` itself is never edited."""
    src = _src(LP.simulate_lockstep_path)
    assert src.count(old) == 1, old
    g = dict(LP.__dict__)
    if state_cls is not None:
        g["LeverState"] = state_cls
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), LP.__file__, "exec"), g, ns)
    return ns["simulate_lockstep_path"]


def _state_mutant(method: str, old: str, new: str):
    src = _src(getattr(LP.LeverState, method))
    assert src.count(old) == 1, (method, old)
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), LP.__file__, "exec"),
         dict(LP.__dict__), ns)
    cls = type("MutantLeverState", (LP.LeverState,), {method: ns[method]})
    cls.begin = staticmethod(lambda levers, **kw: (None if LP.LeverState.begin(levers, **kw) is None
                                                    else cls(levers, initial_bankroll=kw["initial_bankroll"],
                                                             horizon_days=kw["horizon_days"])))
    return _path_mutant("    _guard()  # Q-119\n", "    _guard()  # Q-119\n", state_cls=cls)


def _job_args_mutant(old: str, new: str):
    src = _src(RN.job_args)
    assert src.count(old) == 1, old
    ns: dict = {}
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), RN.__file__, "exec"),
         dict(RN.__dict__), ns)
    return ns["job_args"]


HOUSE_BUDGET = "            and not _budget_spent(day)                       # D-501: the self-imposed purchase budget\n"
HOUSE_CHECK = "            and not (lv is not None and lv.withholds_purchase(cash, subscription))  # Q-119\n"


def mutants() -> dict:
    """Each planted defect, and the cases it must fail."""
    act_old = "                cash -= activation\n                total_fees += activation\n"
    return {
        "reactivation-fee-not-in-the-total": (
            {"path_fn": _state_mutant("reactivate", "total_fees += fee\n", "pass\n")},
            [("a", ("A7", "A12", 1))]),
        "house-never-triggers": (
            {"path_fn": _state_mutant("after_arrivals", "self._net(cash) > EPS", "False")},
            [("a", ("A7", "A10", "house_zero"))]),
        "activation-debited-from-cash-only": (
            {"path_fn": _path_mutant(act_old, "                cash -= activation\n")},
            [("a", ("A7", "A10", "house_stop")), ("b", ("A7",))]),     # standard prices: an activation fee
        "inventory-dropped-under-house-money": (
            {"job_args": _job_args_mutant("max_concurrent_combines=combines,",
                                          "max_concurrent_combines=combines if design['A10'] == 'replace' else 1,")},
            [("a", ("A7", "A10", "house_stop"))]),
        "house-purchase-check-removed": (                   # the red team's m-5: the purchase loop's house check
            {"path_fn": _path_mutant(HOUSE_BUDGET + HOUSE_CHECK, HOUSE_BUDGET)},
            [("a", ("A7", "A10", "house_stop")), ("a", ("A7", "A10", "house_zero"))]),
        "banking-inverted": (
            {"job_args": _job_args_mutant("stop_buying_when_queued=A8_STOP_BUYING[a8],",
                                          "stop_buying_when_queued=not A8_STOP_BUYING[a8],")},
            [("a", ("A8", "A12", 1))]),
    }


def cross_mutants() -> dict:
    out = {}
    for name, (kw, cases) in mutants().items():
        failed = False
        for kind, case in cases:
            try:
                got = case_a(*case, 0, **kw) if kind == "a" else case_b(*case, 0, **kw)
            except Exception as e:                                     # a mutant may also crash: killed
                got = [f"{type(e).__name__}: {e}"[:160]]
            failed = failed or bool(got)
        out[name] = {"killed": failed}
    return {"ok": all(v["killed"] for v in out.values()), "mutants": out}


def main(argv: list[str]) -> int:
    if argv == ["cross"]:
        out = cross()
    elif argv == ["cross-mutants"]:
        out = cross_mutants()
    else:
        raise SystemExit("usage: survey_cross_child.py cross | cross-mutants")
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

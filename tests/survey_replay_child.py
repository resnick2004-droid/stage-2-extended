"""The child process of `tests/test_survey_replay.py` (Q-234, E-315): the vendored tree on its path, synthetic bars
only (`tests/survey_parts_world.py`), never the bar store. Prints one JSON line last.

    python tests/survey_replay_child.py identity          # every lever off: equal to the baseline mode, every field
    python tests/survey_replay_child.py identity-mutants  # each mutant of the replay: the identity fails
    python tests/survey_replay_child.py levers            # each lever on alone: its counters move, or stay zero
    python tests/survey_replay_child.py draws-state       # Q-273 (2): a lane mutates its SharedDayDraws; sharing fails

The job is `early_look`'s toy job on the route's table of one RL3 component (w = 1.5) on the synthetic bars, the
race's coin field the tests' role's (`survey_seeds`' `survey_topstep_tests`, part SV-T).
"""
from __future__ import annotations

import dataclasses as dc
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

from extended import levers_path as LP  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import survey_route as SR  # noqa: E402
from extended import survey_seeds as SVS  # noqa: E402
from extended import three_way_baseline as TB  # noqa: E402
from extended import triggers as T  # noqa: E402

import survey_parts_world as PW  # noqa: E402
import survey_route_world as RW  # noqa: E402

W_RR = 1.5
SEEDS = (0, 1, 2)


def job(risk: float = 500.0, long: bool = False):
    import score_fv3_grid as gf
    import zero_edge_decomposition as zd
    from propedge.campaign.risk_policy import RiskPolicy

    spec = importlib.util.spec_from_file_location("early_look_for_replay", ROOT / "scripts" / "early_look.py")
    el = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = el
    spec.loader.exec_module(el)
    bars = PW.bars(long=long)
    hist = T.History.from_bars(bars)
    cal = RW.fake_sources(bars)
    sp = RW.space()
    d = RW.with_slot(sp, RW.base_point(sp), "ny_am.0", T1="rl3", T4=None, T5=SS.TICKET, first=30, last=120,
                     S1=0.2, S2=W_RR)
    if long:                                                       # more trades a day: passes, payouts, losses
        d = RW.with_slot(sp, d, "london.0", T1="p14", T4=5, T5="market", first=60, last=300, S1=0.5, S2=W_RR)
        d = RW.with_slot(sp, d, "ny_pm.0", T1="p14", T4=2, T5="market", first=0, last=120, S1=0.15, S2=W_RR)
    rt = SR.route(sp, d, side_rules=RW.SIDE_RULES, source_params={"rl3": RW.RL3_PARAMS})
    one = SR.build(rt, hist, **RW.build_kw(hist, cal))
    days = list(hist.days)
    keys = [1.0, W_RR]
    blocks, _ = gf.gate_blocks(zd.pad(one.trades, keys), days, RW.TICK_VALUE, keys, require_sides=True,
                               require_exits=True)
    facts = SR.facts(one, days, tick_value=RW.TICK_VALUE)
    args = el.toy_args()
    busiest = int(one.trades["date"].astype(str).value_counts().max())
    proto = dc.replace(args["draws"]["protocol"], combine_rr=W_RR, funded_rr=W_RR, combine_risk=risk,
                       funded_risk=risk, trades_per_day=max(1, busiest))
    args["draws"]["protocol"] = proto
    args["path"]["risk_policy"] = RiskPolicy.from_protocol(proto, with_rr=True)
    first = min(facts)[0]
    start, horizon = max(0, first - 1), len(days) - max(0, first - 1)
    run = dict(seed=int(SVS.issue("survey_topstep_tests")), part=SVS.PARTS["SV-T"], history=0,
               block_sessions=len(days), dates=days, calendar=frozenset(date.fromisoformat(x) for x in days))
    return list(blocks), args, facts, start, horizon, run


def _eq(a, b, path="") -> list[str]:
    """Every field equal, recursively (arrays element for element, NaN equal to NaN)."""
    if dc.is_dataclass(a) and not isinstance(a, type):
        if type(a) is not type(b) and not (dc.is_dataclass(b)):
            return [f"{path}: {type(a).__name__} vs {type(b).__name__}"]
        out = []
        for f in dc.fields(a):
            out += _eq(getattr(a, f.name), getattr(b, f.name, None), f"{path}.{f.name}")
        return out
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        x, y = np.asarray(a), np.asarray(b)
        if x.shape != y.shape:
            return [f"{path}: shape {x.shape} vs {y.shape}"]
        if x.dtype.kind in "fc":
            return [] if np.array_equal(x, y, equal_nan=True) else [f"{path}: arrays differ"]
        return [] if np.array_equal(x, y) else [f"{path}: arrays differ"]
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [f"{path}: keys {sorted(set(a) ^ set(b))[:5]}"]
        return [p for k in a for p in _eq(a[k], b[k], f"{path}[{k!r}]")]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} vs {len(b)}"]
        return [p for i, (x, y) in enumerate(zip(a, b)) for p in _eq(x, y, f"{path}[{i}]")]
    if isinstance(a, float) and isinstance(b, float) and np.isnan(a) and np.isnan(b):
        return []
    return [] if a == b else [f"{path}: {a!r} vs {b!r}"]


#: the identity's mutants of `survey_replay.replay` (one exact text each): each must make the identity fail
#: (Q-304: re-aimed at the replay's one `account_draw` factory -- the same four faults: an account kind's draws left
#: unwrapped, the horizon a day short, the race reading the walked outcome; the last now on both kinds' one door)
REPLAY_MUTANTS = {
    "combine-draw-unwrapped": ('    kw["combine_draw_factory"] = account_draw(cf)\n', ""),
    "funded-draw-unwrapped": ('    kw["funded_draw_factory"] = account_draw(ff)\n', ""),
    "horizon-short": ("horizon_days=n + 1", "horizon_days=n"),
    "outcome-as-walked": ("TB.RaceOver(draw, unit, lane, outcome,",
                          "TB.RaceOver(draw, unit, lane, \"as_walked\","),
}


def _mutated_replay(name: str):
    import dataclasses
    import inspect
    import textwrap

    old, new = REPLAY_MUTANTS[name]
    src = textwrap.dedent(inspect.getsource(SRP.replay))
    assert src.count(old) == 1, name
    ns: dict = {}
    g = dict(SRP.__dict__, dc_replace=dataclasses.replace)
    exec(compile("from __future__ import annotations\n" + src.replace(old, new), SRP.__file__, "exec"), g, ns)
    return ns["replay"]


def identity(mutant: str | None = None) -> dict:
    blocks, args, facts, start, horizon, run = job()
    base = TB.simulate(blocks, args, facts, start, SEEDS, horizon, keep_paths=True, log=True, **run)
    lv = SRP.levers_of({"A10": "replace", "A12": 0})
    orig = SRP.replay
    if mutant is not None:
        SRP.replay = _mutated_replay(mutant)
    pub: list = []
    try:
        got = SRP.simulate(blocks, args, facts, start, SEEDS, horizon, levers=lv, keep_paths=True, log=True,
                           min_rpc=SRP.VENDORED_D318,
                           published=pub, **run)
    except Exception as e:                                          # a mutant may also crash: killed
        SRP.replay = orig
        return {"ok": False, "n_diffs": -1, "error": f"{type(e).__name__}: {e}"[:200]}
    finally:
        SRP.replay = orig
    diffs = _eq(base, got, "records")
    restored = TB.replay is SRP.REPLAY
    trades = sum(len(lg) for lg in base.logs)
    counts_zero = all(all(v == 0 for k, v in c.items() if k in LP.LEVER_KEYS) for c in pub)
    return {"ok": (not diffs) and restored and trades > 0 and len(pub) == len(SEEDS) and counts_zero,
            "diffs": diffs[:8], "n_diffs": len(diffs), "restored": restored, "logged_trades": trades,
            "published": len(pub), "lever_counts_zero": counts_zero}


def path_identity(mutant: str | None) -> dict:
    """E-323 m2-8: a mutant of the replay against the baseline mode's replay, lane by lane, **path for path** (every
    field of the vendored `LockstepPath`), before any record is built -- so a mutant is killed by the identity's own
    comparison, never by a later reshape. Returns its differences (0: the mutant survives) and any error."""
    from extended import three_way_journey as J

    blocks, args, facts, start, horizon, run = job()
    sl = blocks[start:start + horizon]
    fn = _mutated_replay(mutant) if mutant else SRP.replay           # None: the replay itself, the control
    lv = SRP.levers_of({"A10": "replace", "A12": 0})
    diffs, err = [], None
    for lane in range(len(SEEDS)):
        def unit():
            coins = J.CoinLanes(run["seed"], run["part"], run["history"], start, SEEDS, None, False)
            return TB._Unit(facts, blocks, start, coins, J.ArmSpec())
        cnt = {k: 0 for k in ("move_trades", "b_redrawn", "b_historical", "be_differs", "be_unrecorded", "overlaps")}
        base = TB.replay(sl, args, horizon, unit=unit(), lane=lane, outcome="race", log=[], counts=dict(cnt))
        try:
            got = fn(sl, args, horizon, levers=lv.with_dates(list(run["dates"])[start:start + horizon]),
                     unit=unit(), lane=lane, outcome="race", log=[], counts=dict(cnt), min_rpc=SRP.VENDORED_D318)
        except Exception as e:                                       # recorded, never counted as a kill
            err = f"{type(e).__name__}: {e}"[:200]
            break
        diffs += [f"lane {lane}{d}" for d in _eq(base, got, "")]
    return {"n_diffs": len(diffs), "diffs": diffs[:4], "error": err}


def levers() -> dict:
    out: dict = {}
    cases = {"house_stop": ({"A10": "house_stop", "A12": 0}, "house_triggered"),
             "house_zero": ({"A10": "house_zero", "A12": 0}, "house_triggered"),
             "back2funded": ({"A10": "replace", "A12": 1}, "eligible_losses")}
    for name, (design, key) in cases.items():
        res = {}
        for label, risk in (("triggering", 600.0), ("quiet", 50.0)):   # large risk: losses and payouts; tiny: none
            blocks, args, facts, start, horizon, run = job(risk, long=True)
            pub: list = []
            SRP.simulate(blocks, args, facts, start, SEEDS, horizon, levers=SRP.levers_of(design), published=pub,
                         min_rpc=SRP.VENDORED_D318,
                         **run)
            res[label] = int(sum(int((c or {}).get(key, 0)) for c in pub))
        out[name] = {"key": key, **res}
    try:
        SRP.levers_of({"A10": "house_stop", "A12": 1})
        out["crossing_refused"] = False
    except SRP.ReplayRefused:
        out["crossing_refused"] = True
    out["ok"] = all(v["triggering"] > 0 and v["quiet"] == 0 for k, v in out.items() if isinstance(v, dict)) \
        and out["crossing_refused"]
    return out


# ------------------------------------------------------------------------------------------------ Q-273 (2)


def _state(x, seen=None, depth=0):
    """Q-273 (2): a comparable picture of an object's whole state -- scalars as they are, arrays by dtype, shape and
    bytes' sha256, a generator by its bit state, containers and objects (their `__dict__`, dataclass fields or slots)
    recursively, functions by their qualified name; an object met again on the way marked by its type (a cycle)."""
    import hashlib
    import inspect

    seen = set() if seen is None else seen
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, float):
        return "nan" if x != x else x
    if isinstance(x, np.generic):
        return _state(x.item(), seen, depth)
    if isinstance(x, np.ndarray):
        if x.dtype == object:
            return ("objects", x.shape, [_state(v, seen, depth + 1) for v in x.ravel().tolist()])
        return ("array", x.dtype.str, x.shape, hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest())
    if isinstance(x, np.random.Generator):
        return ("rng", json.dumps(x.bit_generator.state, sort_keys=True, default=str))
    if inspect.isfunction(x) or inspect.ismethod(x) or inspect.isbuiltin(x):
        return ("fn", getattr(x, "__qualname__", repr(x)))
    if depth > 14:
        return ("deep", type(x).__qualname__)
    if id(x) in seen:
        return ("seen", type(x).__qualname__)
    seen.add(id(x))
    if isinstance(x, dict):
        items = sorted(x.items(), key=lambda kv: repr(kv[0]))
        return ("dict", [(repr(k), _state(v, seen, depth + 1)) for k, v in items])
    if isinstance(x, (list, tuple)):
        return (type(x).__name__, [_state(v, seen, depth + 1) for v in x])
    if isinstance(x, (set, frozenset)):
        return ("set", sorted(repr(v) for v in x))
    if dc.is_dataclass(x) and not isinstance(x, type):
        return (type(x).__qualname__, [(f.name, _state(getattr(x, f.name), seen, depth + 1)) for f in dc.fields(x)])
    d = getattr(x, "__dict__", None)
    if isinstance(d, dict):
        return (type(x).__qualname__, _state(d, seen, depth + 1))
    slots = [n for c in type(x).__mro__ for n in getattr(c, "__slots__", ())]
    if slots:
        return (type(x).__qualname__, [(n, _state(getattr(x, n, None), seen, depth + 1)) for n in slots])
    return ("repr", type(x).__qualname__, repr(x)[:200])


def _attrs(sd) -> dict:
    return {k: _state(v) for k, v in vars(sd).items()}


#: Q-273 (2): a declared out-of-room threshold for the toy (dollars a micro, below any stop the toy issues), the
#: survey's form of the replay (`min_rpc` a number, `causal_offered` filling the draws' cache)
TOY_MIN_RPC = 1.0


def draws_state() -> dict:
    """Q-273 (2), E-365's lever 5: whether one vendored `SharedDayDraws` a start could serve every lane of that start.

    For each form of the threshold (the vendored D-318 and the survey's declared one), the toy job's lanes replayed
    through `survey_replay.simulate`, every draws object built (`draws_for_window`) captured: (a) **its inputs are not
    the lane's** -- every lane's window is the same day blocks, by identity, and the same job arguments; (b) **a lane
    leaves it unlike a fresh build** -- the attributes whose state differs from a fresh build on the same inputs, after
    the lane (the control: two fresh builds alike); (c) **the share mutant** -- one object built once and handed to
    every lane -- against the replay as built, record for record: killed by a difference or a refusal."""
    blocks, args, facts, start, horizon, run = job()
    lv = SRP.levers_of({"A10": "replace", "A12": 0})
    real = SRP.draws_for_window
    out: dict = {}
    for label, min_rpc in (("vendored_d318", SRP.VENDORED_D318), ("declared", TOY_MIN_RPC)):
        built: list = []

        def capture(window, a):
            sd, lifted = real(window, a)
            built.append((list(window), a, sd))
            return sd, lifted

        SRP.draws_for_window = capture
        try:
            base = SRP.simulate(blocks, args, facts, start, SEEDS, horizon, levers=lv, keep_paths=True, log=True,
                                min_rpc=min_rpc, **run)
        finally:
            SRP.draws_for_window = real
        w0, a0, _ = built[0]
        same = all(len(w) == len(w0) and all(x is y for x, y in zip(w, w0)) and a is a0 for w, a, _ in built)
        f1, f2 = _attrs(real(w0, a0)[0]), _attrs(real(w0, a0)[0])
        changed = [sorted(k for k in f1 if f1[k] != _attrs(sd).get(k)) for _, _, sd in built]
        shared: dict = {}

        def share(window, a):
            if "sd" not in shared:
                shared["sd"] = real(window, a)
            return shared["sd"]

        SRP.draws_for_window = share
        err, diffs = None, []
        try:
            got = SRP.simulate(blocks, args, facts, start, SEEDS, horizon, levers=lv, keep_paths=True, log=True,
                               min_rpc=min_rpc, **run)
            diffs = _eq(base, got, "records")
        except Exception as e:                                       # a refusal kills the mutant too
            err = f"{type(e).__name__}: {e}"[:200]
        finally:
            SRP.draws_for_window = real
        trades = sum(len(lg) for lg in base.logs)
        out[label] = {"lanes": len(built), "same_inputs": same, "control_equal": f1 == f2, "changed": changed,
                      "logged_trades": trades,
                      "shared": {"killed": bool(diffs) or err is not None, "n_diffs": len(diffs), "diffs": diffs[:4],
                                 "error": err}}
    out["ok"] = all(v["lanes"] == len(SEEDS) and v["same_inputs"] and v["control_equal"] and v["logged_trades"] > 0
                    and all(c for c in v["changed"]) and v["shared"]["killed"] for v in out.values())
    return out


def main(argv: list[str]) -> int:
    if argv == ["identity"]:
        out = identity()
    elif argv == ["identity-mutants"]:
        got = {name: path_identity(name) for name in REPLAY_MUTANTS}
        out = {"mutants": {k: {"killed": v["n_diffs"] > 0 and v["error"] is None, "n_diffs": v["n_diffs"],
                               "error": v["error"]} for k, v in got.items()}}
        ctl = path_identity(None)
        out["control"] = {"n_diffs": ctl["n_diffs"], "error": ctl["error"]}
        out["ok"] = all(v["killed"] for v in out["mutants"].values()) and ctl["n_diffs"] == 0 and ctl["error"] is None
    elif argv == ["levers"]:
        out = levers()
    elif argv == ["draws-state"]:
        out = draws_state()
    else:
        raise SystemExit("usage: survey_replay_child.py identity | identity-mutant | levers")
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

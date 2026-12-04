"""The child process of `tests/test_survey_replay.py` (Q-234, E-315): the vendored tree on its path, synthetic bars
only (`tests/survey_parts_world.py`), never the bar store. Prints one JSON line last.

    python tests/survey_replay_child.py identity          # every lever off: equal to the baseline mode, every field
    python tests/survey_replay_child.py identity-mutants  # each mutant of the replay: the identity fails
    python tests/survey_replay_child.py levers            # each lever on alone: its counters move, or stay zero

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

_BAND = RW.band_at_caps()
_BAND.__enter__()     # Q-264: the toys' table as before the band (the subject here is the replay, not the stop)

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
REPLAY_MUTANTS = {
    "combine-draw-unwrapped": ('    kw["combine_draw_factory"] = lambda i, d: TB.RaceOver(own(cf(i, d)), unit, lane, '
                               'outcome, log, counts, book)\n', ""),
    "funded-draw-unwrapped": ('    kw["funded_draw_factory"] = lambda i, d: TB.RaceOver(own(ff(i, d)), unit, lane, '
                              'outcome, log, counts, book)\n', ""),
    "horizon-short": ("horizon_days=n + 1", "horizon_days=n"),
    "outcome-as-walked": ("TB.RaceOver(own(ff(i, d)), unit, lane, outcome,",
                          "TB.RaceOver(own(ff(i, d)), unit, lane, \"as_walked\","),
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
    else:
        raise SystemExit("usage: survey_replay_child.py identity | identity-mutant | levers")
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

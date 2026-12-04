"""Q-263 (the pilot's table-gate failure, diagnosed): bounded real-bar probes of the survey route's table -- **heavy**
(the search years' bars), run under `run.lock` by the worker, writing nothing under `results/` and no outcome beyond
the table's own resolution flags (no coin, no account, no evaluation). **Disclosed** (the Q-264 red team's m-1 (b)):
`walk` logs, per design, `route_reference.check_table`'s counts of stop, target and flatten exits on the real path --
for the identity only, used by no ruling, listed in the F-13 draft's section-2 ledger; `decompose` and `map` count
trades and flattened trades only.

    python scripts/q263_probe.py walk --out DIR          # goal (1): the route's table against the reference walk
    python scripts/q263_probe.py decompose --out DIR     # goal (2): the unresolved share by cause, session, k and w
    python scripts/q263_probe.py map --out DIR           # goal (4): the resolution map and the narrowed space's gate

**walk** -- the declared designs (`WALK_DESIGNS`, fixed here before any run: one P-14 component a design, in each of
the five sessions, its whole window, S1 at its range's two ends and S2 at its grid's two ends, market at L = 5, and four
limit designs at L = 2), each built by the runner's own route (`survey_reading._built_table`'s call) and compared row for
row with `extended.route_reference` (the fill bar, the own-w kind, the exit, the gross ticks, `flat`, the walk's end).
Any difference prints `DIFFERS` and exits 1.

**decompose** -- the pilot's first `DECOMPOSE_N` Sobol candidates (`f13_pilot.designs` at the pilot's seed, the lead's
probe's draw), each design's table keys (`survey_screen.route_table_keys`, the gate's) and, per component and search
year, its trades and its flattened trades by cause: `closed` (the 08:30-08:59 window's flatten), `news` (any other
window's), `base` (the 15:08 CT walk end, Topstep's 15:10 flatten) and `day_end` (the day's bars ending before the
walk's end). Counts only.

**map** -- `extended.resolution_range`: per session, the declared reference cell's brackets walked at the declared k
grid and S2's two grid ends (`resolution_range.MAP_*`), their unresolved share overall and in every search year;
the rule's k ceilings; the narrowed space's kept share of the old (the first `KEPT_N` Sobol points of the old space at
the pilot's seed, no bars, each read by `resolution_range.inside`); then the narrowed space's first `GATE_N` Sobol
points at the pilot's seed, each design's table gate (`survey_parts.make_gate`'s `table`) read and its reason counted.

**both** -- decompose then map in one process, the world loaded once.

`S1` is read from the main tree's verified `results/s1_range.csv` (`--s1`, its raw sha256 the draft's, checked by the
loader), never copied into this checkout. Output: one JSON a mode under `--out`, outside every checkout's `results/`.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Mapping

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_k, "1")

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

TASK = "Q-263"
SESSIONS = ("evening", "asia", "london", "ny_am", "ny_pm")
#: goal (1)'s designs: (session, entry, L, k end, w end) -- k and w at their range's "lo" or "hi"
WALK_DESIGNS = tuple((s, "market", 5, k, w) for s in SESSIONS for k in ("lo", "hi") for w in ("lo", "hi")) + (
    ("london", "limit", 2, "lo", "hi"), ("london", "limit", 2, "hi", "lo"),
    ("ny_am", "limit", 2, "lo", "hi"), ("ny_am", "limit", 2, "hi", "lo"))
DECOMPOSE_N = 64
GATE_N = 64
KEPT_N = 1024


def _log(**kw: Any) -> None:
    print(json.dumps(kw, sort_keys=True, default=str), flush=True)


def setup(s1: Path) -> dict[str, Any]:
    """The pilot's block, space, gate, schedule builder and runner, S1 read from `s1` (verified by its loader)."""
    import f13_pilot as FP
    from extended import lever_space as LS
    from extended import survey_parts as SP
    from extended import survey_runner as RN
    from extended import survey_seeds as SVS
    from extended import walker as W

    LS.S1_PATH = Path(s1)
    b = FP.block()
    parts = b["parts"]
    space = SP.make_space(**parts["space"]["params"])
    gate = SP.make_gate(pair_cap=float(parts["gate"]["params"]["pair_cap"]))
    runner = SP.make_runner(coin_role=SVS.PILOT_ROLE, side_rules=dict(parts["runner"]["params"]["side_rules"]),
                            source_params={"rl3": {"kind": RN.RL3_KIND, "cutoff": W.slot(14, 30)}})
    seed, _ = SVS.pilot_coin()
    return {"block": b, "space": space, "gate": gate, "build": SP.make_schedule(), "runner": runner,
            "seed": int(seed), "params": parts["space"]["params"]}


def load(env: dict[str, Any]) -> Any:
    from extended import survey_reading as RD
    from extended import survey_route as SR
    from extended import survey_seeds as SVS

    if env.get("world") is not None:
        return env["world"]
    t0 = time.perf_counter()
    w = RD.load_world(coin_role=SVS.PILOT_ROLE)
    env["runner"].world = w
    env["trail"] = SR.trailing(w.hist, day_kinds=w.day_kinds, cal=w.cal)
    _log(stage="world", seconds=round(time.perf_counter() - t0, 1), days=len(w.hist))
    env["world"] = w
    return w


def table(env: dict[str, Any], design: Mapping[str, Any]) -> Any:
    """The design's route table, the runner's own route (`survey_reading._built_table`'s call), the trailing range
    computed once (the same values: `survey_route.trailing` is deterministic; `check_trail` holds its shape)."""
    from extended import survey_route as SR

    w, rn = env["runner"].world, env["runner"]
    sch = env["build"](dict(design))
    job = rn.job(sch, w.base)
    return job, SR.build(job.route, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                         fee_for_stop=w.fee_for_stop, tick_value=w.tick_value,
                         market_entry_ticks=w.market_entry_ticks, trail=env["trail"])


def one_component(space: Any, base: Mapping[str, Any], session: str, entry: str, L: int, k: float, w: float
                  ) -> dict[str, Any]:
    """`base` with every slot off but `session`'s first, which takes P-14 at (entry, L), its whole window, k and w."""
    from extended import search_space as SS

    d = dict(base)
    for sl in space.slots:
        for key in ("on", "T1", "T4", "T5", "first", "last", "S1"):
            n = SS.slot_dim(sl.name, key)
            if n in d:
                d[n] = SS.OFF if key == "on" else None
    name = f"{session}.0"
    first, last = space.dim(SS.slot_dim(name, "first")), space.dim(SS.slot_dim(name, "last"))
    d.update({SS.slot_dim(name, "on"): SS.ON, SS.slot_dim(name, "T1"): "p14", SS.slot_dim(name, "T4"): int(L),
              SS.slot_dim(name, "T5"): entry, SS.slot_dim(name, "last"): int(last.hi),
              SS.slot_dim(name, "S1"): float(k), "S2": float(w)})
    step = int(first.step or 5)
    for a in range(int(first.lo), int(first.hi) + 1, step):    # the earliest first the space admits (the closed
        d[SS.slot_dim(name, "first")] = a                       # window refuses a NY AM mark inside 08:30-08:59)
        why = space.check(d)
        if why is None:
            return d
    raise SystemExit(f"REFUSED: the probe's design for {session} is refused by the space: {why}")


def windows_fn(w: Any) -> Any:
    from extended import route_reference as RR
    from extended import survey_route as SR
    from extended import triggers as T

    probe = T.P14Breakout(latency=5, entry="market", first=T.RTH_OPEN, last=T.P14_LAST)
    return lambda i: RR.windows_from_context(SR._context(probe, w.cal, w.hist, i, w.news_windows))


def run_walk(env: dict[str, Any], out: Path) -> int:
    from extended import route_reference as RR
    from extended import search_space as SS
    from extended import survey_route as SR

    import f13_pilot as FP

    w = load(env)
    space = env["space"]
    base = FP.designs(space, env["seed"], 1)[0]
    s2 = space.dim("S2")
    wins = windows_fn(w)
    rows, bad = [], 0
    for (sess, entry, L, kend, wend) in WALK_DESIGNS:
        k1 = space.dim(SS.slot_dim(f"{sess}.0", "S1"))
        k = float(k1.lo if kend == "lo" else k1.hi)
        rr = float(s2.lo if wend == "lo" else s2.hi)
        d = one_component(space, base, sess, entry, L, k, rr)
        t0 = time.perf_counter()
        job, rt = table(env, d)
        secs = time.perf_counter() - t0
        comps = {s.name: {"latency": s.latency, "entry": s.entry} for s in job.route.slots}
        problems = SR.masked_problems(rt) if len(rt.trades) else []
        diffs, counts = RR.check_table(rt, w.hist, wins, comps) if len(rt.trades) else ([], {"rows": 0})
        bad += len(diffs) + len(problems)
        row = {"session": sess, "entry": entry, "L": L, "k": k, "w": rr, "k_end": kend, "w_end": wend,
               "build_s": round(secs, 1), "counts": counts, "diffs": len(diffs), "first_diffs": diffs[:5],
               "masked_problems": problems}
        rows.append(row)
        _log(stage="walk", **{k_: v for k_, v in row.items() if k_ != "first_diffs"})
        if diffs:
            _log(stage="walk", DIFFERS=diffs[:5])
    (out / "q263_walk.json").write_text(json.dumps({"task": TASK, "designs": rows, "differences": bad},
                                                   indent=1, default=str), encoding="utf-8")
    _log(stage="walk-done", differences=bad)
    return 0 if bad == 0 else 1


def causes(rt: Any, hist: Any) -> list[dict[str, Any]]:
    """Per row: its component, year, own w, k, whether flat, and the flatten's cause (the module docstring)."""
    from extended import route_reference as RR
    from extended import walker as W

    t, a = rt.trades, rt.aux
    at = {str(d): i for i, d in enumerate(hist.days)}
    out = []
    for p in range(len(t)):
        d = str(t["date"].iloc[p])
        lim = int(a["time_limit"].iloc[p])
        flat = bool(t["flat"].iloc[p])
        cause = ""
        if flat:
            lb = W.last_bar(hist.o[at[d]])
            if lb is None or lb < lim:
                cause = "day_end"
            elif lim == RR.BASE_END:
                cause = "base"
            elif lim == 930:
                cause = "closed"
            else:
                cause = "news"
        out.append({"component": str(a["component"].iloc[p]), "year": d[:4], "flat": flat, "cause": cause})
    return out


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by: dict[str, dict[str, Counter]] = {}
    for r in rows:
        c = by.setdefault(r["component"], {}).setdefault(r["year"], Counter())
        c["trades"] += 1
        if r["flat"]:
            c[f"flat_{r['cause']}"] += 1
    return {comp: {y: dict(c) for y, c in sorted(ys.items())} for comp, ys in by.items()}


def run_decompose(env: dict[str, Any], out: Path) -> int:
    from extended import search_space as SS
    from extended import survey_screen as SCR

    import f13_pilot as FP

    w = load(env)
    space, gate = env["space"], env["gate"]
    prot = FP.protocols(env["block"], 8)["screen"]
    years = SCR.search_years(prot.blocks)
    cands = FP.designs(space, env["seed"], DECOMPOSE_N)
    res, tally = [], Counter()
    for i, d in enumerate(cands):
        t0 = time.perf_counter()
        job, rt = table(env, d)
        secs = time.perf_counter() - t0
        keys = SCR.route_table_keys(rt, years=years, band=tuple(w.band))
        import numpy as np

        why = gate.table({k: np.array([float(keys[k])]) for k in gate.table_keys})
        tally[(why or "PASS").split(":")[0].split(" ")[0]] += 1
        comps = []
        for s in job.route.slots:
            comps.append({"component": s.name, "session": s.session, "source": s.source, "entry": s.entry,
                          "L": s.latency, "first": s.first, "last": s.last, "k": s.k, "w": s.w})
        rec = {"i": i, "design_id": SS.design_id(dict(d)), "keys": keys, "why": why, "components": comps,
               "by_component": summarise(causes(rt, w.hist)) if len(rt.trades) else {}, "build_s": round(secs, 1),
               "table_sha256": SCR.table_hash(rt)}
        res.append(rec)
        _log(stage="decompose", i=i, why=why, keys=keys, build_s=rec["build_s"])
    (out / "q263_decompose.json").write_text(json.dumps({"task": TASK, "n": DECOMPOSE_N, "years": list(years),
                                                         "designs": res, "tally": dict(tally)}, indent=1,
                                                        default=str), encoding="utf-8")
    _log(stage="decompose-done", tally=dict(tally))
    return 0


def run_map(env: dict[str, Any], out: Path) -> int:
    """Goal (4): the resolution map (`resolution_range`'s rule, declared in its docstring), the ceilings, the narrowed
    space, its kept share of the old space (`KEPT_N` Sobol points of the old space at the pilot's seed, no bars), and
    the table gate on the narrowed space's first `GATE_N` Sobol points."""
    import numpy as np

    from extended import resolution_range as RES
    from extended import search_space as SS
    from extended import survey_screen as SCR

    import f13_pilot as FP

    w = load(env)
    space, gate = env["space"], env["gate"]
    prot = FP.protocols(env["block"], 8)["screen"]
    years = SCR.search_years(prot.blocks)
    line = float(gate.line)
    base = FP.designs(space, env["seed"], 1)[0]
    s2 = space.dim("S2")
    ws = (float(s2.lo), float(s2.hi))
    t0 = time.perf_counter()
    m: dict[str, list[dict[str, Any]]] = {}
    ceil: dict[str, Any] = {}
    for sess in SESSIONS:
        k1 = space.dim(SS.slot_dim(f"{sess}.0", "S1"))
        pts = []
        for k in RES.k_grid(float(k1.lo), float(k1.hi)):
            d = one_component(space, base, sess, RES.MAP_ENTRY, RES.MAP_LATENCY, k, ws[0])
            job = env["runner"].job(env["build"](dict(d)), w.base)
            if [s.source for s in job.route.slots] != [RES.MAP_SOURCE]:
                raise SystemExit(f"REFUSED: the map's cell for {sess} is not one {RES.MAP_SOURCE} component")
            c = RES.session_counts(job.route, w.hist, cal=w.cal, day_kinds=w.day_kinds, news_windows=w.news_windows,
                                   fee_for_stop=w.fee_for_stop, tick_value=w.tick_value,
                                   market_entry_ticks=w.market_entry_ticks, trail=env["trail"], ws=ws)
            c = {x: {y: v for y, v in by.items() if y in years} for x, by in c.items()}
            row = {"k": k, "counts": {f"{x:g}": by for x, by in c.items()},
                   "share": {f"{x:g}": RES.unresolved_share(by, years) for x, by in c.items()}}
            pts.append(row)
            _log(stage="map", session=sess, k=round(k, 4), share=row["share"],
                 seconds=round(time.perf_counter() - t0, 1))
        m[sess] = pts
        ceil[sess] = RES.k_ceiling([(r["k"], r["share"][f"{ws[1]:g}"]) for r in pts], line)
        _log(stage="ceiling", session=sess, ceiling=ceil[sess], lo=float(k1.lo), hi=float(k1.hi))
    narrow = RES.narrowed(space, ceil)
    old = FP.designs(space, env["seed"], KEPT_N)
    kept = sum(RES.inside(space, narrow, d) for d in old)
    _log(stage="kept", kept=kept, of=len(old))
    try:
        cands = FP.designs(narrow, env["seed"], GATE_N)
    except Exception as e:                                      # noqa: BLE001 -- recorded, not hidden
        cands, gate_err = [], f"{type(e).__name__}: {e}"
    else:
        gate_err = None
    tally, recs = Counter(), []
    for i, d in enumerate(cands):
        _, rt = table(env, d)
        keys = SCR.route_table_keys(rt, years=years, band=tuple(w.band))
        why = gate.table({k: np.array([float(keys[k])]) for k in gate.table_keys})
        tally[(why or "PASS").split(":")[0].split(" ")[0]] += 1
        recs.append({"i": i, "design_id": SS.design_id(dict(d)), "keys": keys, "why": why})
        _log(stage="gate", i=i, why=why, keys=keys)
    (out / "q263_map.json").write_text(json.dumps(
        {"task": TASK, "years": list(years), "line": line, "ws": list(ws), "k_points": RES.MAP_K_POINTS,
         "cell": [RES.MAP_SOURCE, RES.MAP_ENTRY, RES.MAP_LATENCY], "map": m, "ceilings": ceil,
         "kept": kept, "kept_of": len(old), "gate_n": GATE_N, "gate_error": gate_err, "gate": recs,
         "tally": dict(tally)}, indent=1, default=str), encoding="utf-8")
    _log(stage="map-done", tally=dict(tally), kept=kept, kept_of=len(old), gate_error=gate_err)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mode", choices=("walk", "decompose", "map", "both"))
    ap.add_argument("--out", required=True, type=Path, help="a folder outside every checkout's results/")
    ap.add_argument("--s1", type=Path, required=True, help="the verified results/s1_range.csv to read S1 from")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    if "results" in out.parts:
        ap.error("--out lies under a results folder: the probe writes outside results/")
    out.mkdir(parents=True, exist_ok=True)
    env = setup(a.s1)
    if a.mode == "both":
        return run_decompose(env, out) or run_map(env, out)
    return {"walk": run_walk, "decompose": run_decompose, "map": run_map}[a.mode](env, out)


if __name__ == "__main__":
    sys.exit(main())

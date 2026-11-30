"""Q-233 (E-310 (3)), exploratory, deciding nothing: H3-A1's antithetic pool of one history, its machinery checked
outcome-neutrally -- whether the code built and drew the pool as declared (`prereg/H3_three_way.md` sections 8, 11, 15;
`scripts/h3a_run.py` `a1_history`). The criteria are the brief's, fixed before this script ran:

- **C1, the twin:** every twin uniform the pool's keys can give is exactly 1 minus the base's, bit for bit, through
  the run's own reader (`three_way_fastkeys.coin_uniforms`), on the **superset** of the pool's keys -- every seed
  index, every start, every trade of the start's window, every uniform up to the trade's bound (1 for a race, the
  walk's n for an R-10 walk), read in the walk's own chunks; a sample also against numpy's own Philox
  (`three_way_keys.uniforms`); and the journey itself instrumented (`instrumented_reads`): every read of the twin arm
  carries the twin flag, lies in the superset, and is 1 minus the base law's read.
- **C2, the seeds by role:** the roles re-derived from the declaration's seed table, the runner's tasks, the history
  and coin keys' words, and 128-bit key states disjoint from other histories', parts' and roles' keys.
- **C3, one code path:** every branch on a history index in the A1 path's modules, classified (`HISTORY_SITES`; a new
  one fails); the runner's tasks for every history equal but for the index; the S1 history the declared generator's.
- **C4, the count:** the pool's per-seed and per-set sizes from the code on synthetic arrays of the declared shape, each
  unit counted once, and the run's recorded counts (the `n` columns only).
- **C5, description:** the S1 history's descriptors (arrivals, trades, walks, their lengths) for every history of A1
  and A2, and the runs' recorded memory peaks.

**What it never reads:** no bar; no unit value, no premise statistic, no `abs_z`, no rejection count (the result files
are read through `usecols` that exclude every outcome column). The journey is run on a sample of lanes only to capture
its reads; its records are discarded unread. Seeds are issued by role (`three_way_seeds.issue`); none is printed.

    OMP_NUM_THREADS=1 python scripts/q233_h3a_twin_check.py --histories 10 3 15 --full 10 --out <file.json>

`--full` names the histories whose walk keys are checked on every seed index; the others' walk keys on a strided
sample (`WALK_SAMPLE_STRIDE`), their race keys on every seed index.
"""
from __future__ import annotations

import argparse
import ast
import inspect
import json
import re
import subprocess
import sys
import time
from dataclasses import fields, replace
from pathlib import Path
from typing import Callable, Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from extended import h3a_report as REP  # noqa: E402
from extended import procmem  # noqa: E402
from extended import three_way_fastkeys as F  # noqa: E402
from extended import three_way_h3a as H  # noqa: E402
from extended import three_way_journey as J  # noqa: E402
from extended import three_way_keys as K  # noqa: E402
from extended import three_way_s1 as S1  # noqa: E402
from extended import three_way_seeds as S  # noqa: E402

U64 = np.uint64
#: the commit A1 ran from (the A1 manifest's `named_commit`, read at run time; this is the code check's other end)
A1_FILES = ("scripts/h3a_run.py", "extended/three_way_journey.py", "extended/three_way_keys.py",
            "extended/three_way_fastkeys.py", "extended/three_way_s1.py", "extended/three_way_seeds.py",
            "extended/three_way_redraw.py", "extended/three_way_runner.py", "extended/h3a_report.py",
            "extended/three_way_stats.py", "extended/three_way_h3a.py", "extended/family_stats.py",
            "extended/procmem.py", "prereg/H3_three_way.md")
#: the non-full histories' walk keys: every this-many-th seed index (plus both sets' edges)
WALK_SAMPLE_STRIDE = 97
#: keys a call of the superset check reads at once (memory: a walk's 1024 outputs x this x 8 bytes, a few times)
CHUNK_KEYS = 2500


def load_runner():
    """`scripts/h3a_run.py` as a module (its `main` not run), imported as the tests import it."""
    from scripts import h3a_run

    return h3a_run


def bits_equal(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Element-wise bit identity of two float64 arrays."""
    return np.asarray(a, np.float64).view(U64) == np.asarray(b, np.float64).view(U64)


# ----------------------------------------------------------------------------------------- C1: the twin


def weyl_indices(n: int, modulus: int) -> np.ndarray:
    """n grid indices spread over 0 .. modulus - 1 with no seed: the Weyl sequence k x (an odd multiplier near the
    golden ratio's fraction of the modulus) mod the modulus (a power of two, so every k < modulus gives a distinct
    index)."""
    a = int(modulus * 0.6180339887498949) | 1
    k = np.arange(int(n), dtype=object)
    return np.array([(int(x) * a) % int(modulus) for x in k], dtype=np.uint64)


def float_identity(n_spread: int) -> dict:
    """The twin's arithmetic: `to_uniform(i, twin=True)` against `1 - to_uniform(i)`, bit for bit, on the grid's edges
    and n indices spread over the grid (`weyl_indices`; no seed). (Exact for every i: 2 i + 1 and 2^53 - 2 i - 1 are
    odd integers below 2^53, so both uniforms are representable, and an IEEE subtraction whose exact result is
    representable returns it exactly.)"""
    top = int(K.TOP)
    edges = np.array([0, 1, 2, 3, top // 2 - 1, top // 2, top // 2 + 1, top - 2, top - 1, top], dtype=np.uint64)
    i = np.concatenate([edges, weyl_indices(n_spread, top + 1)])
    ok = bits_equal(K.to_uniform(i, True), 1.0 - K.to_uniform(i, False))
    sums = (K.to_uniform(i, True) + K.to_uniform(i, False)) == 1.0
    half = (K.to_uniform(i, False) == 0.5).any()
    return {"indices": int(i.size), "mismatches": int((~ok).sum()), "sum_not_one": int((~sums).sum()),
            "a_half_on_the_grid": bool(half)}


def key_bounds(schedule: J.Schedule, start: int, horizon: int) -> list[tuple[J.Trade, int, int]]:
    """The superset of a start's coin reads: (trade, draw kind, the most uniforms the run can read on its key) for
    every trade of the start's window (sessions start .. start + horizon - 1, `three_way_journey.simulate`); a race
    reads one uniform, an R-10 walk at most its n steps (`three_way_redraw.walk_run`)."""
    out = []
    for t in schedule.trades:
        if start <= t.session < start + horizon:
            out.append((t, K.RACE, 1) if t.law == "race" else (t, K.WALK, int(t.walk_n)))
    return out


Reader = Callable[..., np.ndarray]


def superset_complement(seed, part: int, history: int, schedule: J.Schedule, starts: Sequence[int], horizon: int,
                        seed_indices: Sequence[int], walk_seed_indices: Sequence[int] | None = None,
                        twin_reader: Reader | None = None) -> dict:
    """C1 on the pool's key superset: for every start, every trade of its window and every seed index (a walk's keys at
    `walk_seed_indices` when given), the twin's uniforms read by `twin_reader` (default: the run's reader,
    `three_way_fastkeys.coin_uniforms(..., twin=True)`, in the walk's chunks of `WALK_CHUNK`) equal 1 minus the base's
    read by `coin_uniforms(..., twin=False)`, bit for bit. Counts keys, uniforms and mismatching keys."""
    read_twin = twin_reader if twin_reader is not None else F.coin_uniforms
    seeds = np.asarray(list(seed_indices), dtype=np.int64)
    wseeds = seeds if walk_seed_indices is None else np.asarray(list(walk_seed_indices), dtype=np.int64)
    n_race = n_walk = n_unif = bad = 0
    for s in starts:
        bounds = key_bounds(schedule, int(s), horizon)
        races = [t for t, kind, _ in bounds if kind == K.RACE]
        if races:                                           # every race key of the start at once, chunked
            mom = np.repeat(np.array([t.moment for t in races], dtype=np.int64), seeds.size)
            und = {t.underlying for t in races}
            if und != {"NQ"}:
                raise ValueError(f"an underlying other than the declared one: {sorted(und)}")
            sid = np.tile(seeds, len(races))
            for a in range(0, sid.size, CHUNK_KEYS * 40):
                b = min(sid.size, a + CHUNK_KEYS * 40)
                base = F.coin_uniforms(seed, part, history, sid[a:b], int(s), mom[a:b], K.RACE, 1, False)
                tw = read_twin(seed, part, history, sid[a:b], int(s), mom[a:b], K.RACE, 1, True)
                bad += int((~bits_equal(tw, 1.0 - base)).any(axis=1).sum())
                n_race += b - a
                n_unif += b - a
        for t, kind, nmax in bounds:
            if kind != K.WALK:
                continue
            for a in range(0, wseeds.size, CHUNK_KEYS):
                sid = wseeds[a:a + CHUNK_KEYS]
                miss = np.zeros(sid.size, bool)
                for first in range(0, nmax, J.WALK_CHUNK):  # the walk's own reads (walk_run: chunks from 0)
                    c = min(J.WALK_CHUNK, nmax - first)
                    base = F.coin_uniforms(seed, part, history, sid, int(s), t.moment, K.WALK, c, False, t.underlying,
                                           first)
                    tw = read_twin(seed, part, history, sid, int(s), t.moment, K.WALK, c, True, t.underlying, first)
                    miss |= (~bits_equal(tw, 1.0 - base)).any(axis=1)
                    n_unif += sid.size * c
                bad += int(miss.sum())
                n_walk += sid.size
    return {"race_keys": n_race, "walk_keys": n_walk, "uniforms": n_unif, "mismatching_keys": bad,
            "ok": bool(n_race + n_walk > 0 and bad == 0)}


def numpy_philox_sample(seed, part: int, history: int, schedule: J.Schedule, starts: Sequence[int], horizon: int,
                        seed_indices: Sequence[int], n_keys: int) -> dict:
    """C1's independent leg: on `n_keys` keys spread over the superset (strided, no seed), the run's reader (base and twin)
    against numpy's own `Philox(SeedSequence(key))` (`three_way_keys.uniforms`, the scalar path), every uniform up to
    the key's bound, bit for bit."""
    seeds = list(seed_indices)
    pairs = [(int(s), t, kind, nmax) for s in starts for t, kind, nmax in key_bounds(schedule, int(s), horizon)]
    walks = [p for p in pairs if p[2] == K.WALK]
    pick = [pairs[i] for i in np.linspace(0, len(pairs) - 1, n_keys).astype(int)]
    if walks:                                               # every sample holds walks, not races alone
        pick += [walks[i] for i in np.linspace(0, len(walks) - 1, max(1, n_keys // 10)).astype(int)]
    bad_base = bad_twin = n_unif = 0
    for q, (s, t, kind, nmax) in enumerate(pick):
        c = int(seeds[(q * 7919) % len(seeds)])
        key = K.Unit(seed, part, history, c, s).coin_key(t.moment, kind, t.underlying)
        ref = K.uniforms(key, nmax, False)
        ref_t = K.uniforms(key, nmax, True)
        got = F.coin_uniforms(seed, part, history, np.array([c]), s, t.moment, kind, nmax, False, t.underlying)[0]
        got_t = F.coin_uniforms(seed, part, history, np.array([c]), s, t.moment, kind, nmax, True, t.underlying)[0]
        bad_base += int(not bits_equal(got, ref).all())
        bad_twin += int(not bits_equal(got_t, ref_t).all() or not bits_equal(ref_t, 1.0 - ref).all())
        n_unif += nmax
    return {"keys": len(pick), "walk_keys": sum(p[2] == K.WALK for p in pick), "uniforms": n_unif,
            "base_mismatches": bad_base, "twin_mismatches": bad_twin, "ok": bool(pick and bad_base == bad_twin == 0)}


class ReadLog:
    """Every call of the fast generator's coin and enforcement readers while active (the module attributes the
    journey looks up at call time are wrapped, and restored on exit)."""

    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.enforce_calls = 0

    def __enter__(self) -> "ReadLog":
        self._coin, self._enf = F.coin_uniforms, F.enforce_uniforms
        coin, enf = self._coin, self._enf

        def coin_w(seed, part, history, seed_index, start, moment, draw_kind, n=1, twin=False, underlying="NQ",
                   first=0):
            out = coin(seed, part, history, seed_index, start, moment, draw_kind, n, twin, underlying, first)
            self.calls.append({"seed": seed, "part": int(part), "history": int(history),
                               "seed_index": np.array(seed_index, dtype=np.int64, copy=True).ravel(),
                               "start": int(start), "moment": int(np.asarray(moment).ravel()[0]),
                               "moments": np.unique(np.asarray(moment)), "draw_kind": np.unique(np.asarray(draw_kind)),
                               "n": int(n), "twin": bool(twin), "underlying": underlying, "first": int(first),
                               "out": np.array(out, copy=True)})
            return out

        def enf_w(*a, **k):
            self.enforce_calls += 1
            return enf(*a, **k)

        F.coin_uniforms, F.enforce_uniforms = coin_w, enf_w
        return self

    def __exit__(self, *exc) -> None:
        F.coin_uniforms, F.enforce_uniforms = self._coin, self._enf


def instrumented_reads(schedule: J.Schedule, rules: J.ToyRules, *, seed, part: int, history: int,
                       starts: Sequence[int], seed_indices: Sequence[int], horizon: int, block_sessions: int,
                       budget: float | None, twin_arm: J.ArmSpec = J.ArmSpec(twin=True),
                       simulate: Callable = J.simulate, keep_calls: bool = False, philox_cap: int = 400) -> dict:
    """C1's code-path leg: the journey (`three_way_journey.simulate`, as `h3a_run.unit_values` calls it) run for both
    arms on `starts` x `seed_indices`, every coin read captured (`ReadLog`); the records are discarded unread. Checked:
    every read of the base arm carries no twin flag and every read of the twin arm the twin flag; every read the run's
    seed, part and history, seed indices of its own lanes (distinct within a call), a (start, moment, draw kind) of
    the superset at most its bound; and every twin read equals 1 minus the base law's read at the same key, through
    the fast reader and, on the first `philox_cap` first reads, numpy's own Philox. A lane's uniforms at a key do not depend on the other lanes (the generator is keyed per unit); a
    race reads every lane of the call once any lane is active, so the run reads at least this sample's keys, and every
    key it reads is in the superset `superset_complement` checks."""
    bounds = {int(s): {(t.moment, kind): nmax for t, kind, nmax in key_bounds(schedule, int(s), horizon)}
              for s in starts}
    out: dict = {}
    for arm_name, arm in (("base", J.ArmSpec()), ("twin", twin_arm)):
        with ReadLog() as log:
            for s in starts:
                simulate(schedule, rules, int(s), tuple(seed_indices), horizon, seed=seed, part=part, history=history,
                         block_sessions=block_sessions, arm=arm, budget=budget, guard=None)
        bad = {"flag": 0, "provenance": 0, "lanes": 0, "outside_superset": 0, "complement": 0, "numpy_philox": 0}
        n_unif, kinds, philox_checked = 0, set(), 0
        lanes = set(int(c) for c in seed_indices)
        for c in log.calls:
            bad["flag"] += int(c["twin"] != (arm_name == "twin"))
            bad["provenance"] += int(int(c["seed"]) != int(seed) or c["part"] != int(part)
                                     or c["history"] != int(history) or c["underlying"] != "NQ")
            sid = c["seed_index"]
            bad["lanes"] += int(len(set(sid.tolist())) != sid.size or not set(sid.tolist()) <= lanes)
            dk = c["draw_kind"].tolist()
            kinds.update(int(x) for x in dk)
            if c["moments"].size != 1 or len(dk) != 1:
                bad["outside_superset"] += 1
                continue
            nmax = bounds.get(c["start"], {}).get((c["moment"], int(dk[0])))
            if nmax is None or c["first"] + c["n"] > nmax:
                bad["outside_superset"] += 1
            n_unif += sid.size * c["n"]
            if arm_name == "twin":
                base = F.coin_uniforms(seed, part, history, sid, c["start"], c["moment"], int(dk[0]), c["n"], False,
                                       c["underlying"], c["first"])
                bad["complement"] += int((~bits_equal(c["out"], 1.0 - base)).any(axis=1).sum())
                if c["first"] == 0 and philox_checked < philox_cap:   # the independent leg, the first reads
                    key = K.Unit(seed, part, history, int(sid[0]), c["start"]).coin_key(c["moment"], int(dk[0]))
                    ref = K.uniforms(key, c["n"], False)
                    bad["numpy_philox"] += int(not bits_equal(c["out"][0], 1.0 - ref).all())
                    philox_checked += 1
        out[arm_name] = {"calls": len(log.calls), "uniforms": n_unif, "enforce_calls": log.enforce_calls,
                         "draw_kinds": sorted(kinds), "numpy_philox_checked": philox_checked, "defects": bad,
                         "ok": bool(log.calls) and not any(bad.values()) and log.enforce_calls == 0}
        if keep_calls:
            out[arm_name]["calls_log"] = log.calls
    out["ok"] = out["base"]["ok"] and out["twin"]["ok"]
    return out


def lane_reads(calls: Sequence[dict], lane: int) -> dict:
    """One lane's reads in a captured log: (start, moment, draw kind, first, n) -> its uniforms' bits."""
    out = {}
    for c in calls:
        hit = np.flatnonzero(c["seed_index"] == int(lane))
        if hit.size:
            k = (c["start"], c["moment"], int(c["draw_kind"][0]), c["first"], c["n"])
            out[k] = c["out"][int(hit[0])].view(U64).tobytes()
    return out


def twin_premise_replica(runner, schedule: J.Schedule, rules: J.ToyRules, *, seed, part: int, history: int,
                         disjoint, starts: Sequence[int], horizon: int, block_sessions: int,
                         budget: float | None) -> dict:
    """The run's own premise (`h3a_run.check_twin_uniforms`) on the run's guards rebuilt: one sampled guard a set
    (`KeyGuard.sampled(starts, the set)`: the first start, the set's first 64 seed indices), both arms through it on
    the first start with every lane of the set (a race reads every lane of the call once any lane is active, so the
    sampled lanes' keys depend on the set's other lanes; the guard stores the sample's keys only, and no other start's),
    so its `n` should be the run's recorded `n`."""
    guards = []
    for lo, hi in disjoint:
        g = K.KeyGuard.sampled(starts, range(lo, hi))
        lanes = tuple(range(lo, hi))
        for arm in (J.ArmSpec(), J.ArmSpec(twin=True)):
            J.simulate(schedule, rules, int(starts[0]), lanes, horizon, seed=seed, part=part, history=history,
                       block_sessions=block_sessions, arm=arm, budget=budget, guard=g)
        guards.append(g)
    K.disjoint(*guards)
    res = runner.check_twin_uniforms(guards, seed)
    return {"n": int(res["n"]), "mismatches": int(res["mismatches"]), "ok": bool(res["ok"])}


# ----------------------------------------------------------------------------------------- C2: the seeds by role


def declared_seed_rows(text: str) -> dict[str, int]:
    """The declaration's section 15 table: its H3-A history and coin rows' seeds, parsed (never typed here)."""
    rows = {}
    for line in text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*([^|]+?)\s*\|$", line)
        if not m:
            continue
        if m.group(2).startswith("H3-A: the S1 histories of A1, A2 and A4"):
            rows["h3a_histories"] = int(m.group(1))
        elif m.group(2).startswith("H3-A: the coin fields of A1, A2 and A4"):
            rows["h3a_coins"] = int(m.group(1))
    return rows


def runner_tasks(runner, histories: Iterable[int]) -> list:
    """The A1 tasks exactly as `main()` makes them: `run_a1(stress=None, part_id=PARTS['A1'], roles=PART_ROLES['A1'],
    histories=..., M=SLOT_SPEC['A1']['M'], workers, out)` and `run_a1`'s own defaults for everything else."""
    d = {k: v.default for k, v in inspect.signature(runner.run_a1).parameters.items()
         if v.default is not inspect.Parameter.empty}
    spec = runner.SLOT_SPEC["A1"]
    cap = runner._cap_for(None, 2)
    return runner._tasks("A1", S.PARTS[spec["part"]], runner.PART_ROLES[spec["part"]], list(histories), spec["M"],
                         d["starts"], d["horizon"], d["j_prime"], d["disjoint"], d["s1_params"], d["rules"], cap,
                         twin_arm=d["twin_arm"])


def state_rows(keys: np.ndarray) -> np.ndarray:
    """Each key's 128-bit `generate_state(4)` (`three_way_keys.key_state`), as one structured row a key."""
    st = F.key_states(np.asarray(keys, dtype=np.uint64), 4)
    return np.ascontiguousarray(st).view([("w", np.uint32, 4)]).ravel()


def key_state_disjointness(c_seed, h_seed, part: int, history: int, schedule: J.Schedule, starts: Sequence[int],
                           horizon: int, seed_indices: Sequence[int], other_histories: Sequence[int],
                           other_parts: Sequence[int], other_seed_words: Sequence[int]) -> dict:
    """C2's key states: the pool's coin keys (the given starts' windows under the given seed indices) against the same
    fields with the history word of every other history, the part word of every other part, and the seed word of
    every other role (raw words: a state is computed, nothing is drawn) -- no 128-bit state shared; the pool's own
    keys distinct; the history keys (every history, these parts) distinct from each other and from the coin keys."""
    rows = []
    for s in starts:
        for t, kind, _ in key_bounds(schedule, int(s), horizon):
            for c in seed_indices:
                rows.append((int(c), int(s), t.moment, kind))
    f = np.array(rows, dtype=np.int64)

    def coin_keys(seed_word: int, part_word: int, hist_word: int) -> np.ndarray:
        M = np.empty((f.shape[0], 9), np.int64)
        M[:, 0], M[:, 1], M[:, 2], M[:, 3] = seed_word, K.KEY_KINDS["coin"][0], part_word, hist_word
        M[:, 4], M[:, 5], M[:, 6], M[:, 7], M[:, 8] = f[:, 0], f[:, 1], K.UNDERLYING["NQ"], f[:, 2], f[:, 3]
        return M

    pool = state_rows(coin_keys(int(c_seed), part, history))
    own_distinct = np.unique(pool).size == pool.size
    shared = {}
    for name, words in (("history", [(int(c_seed), part, h) for h in other_histories]),
                        ("part", [(int(c_seed), p, history) for p in other_parts]),
                        ("role", [(w, part, history) for w in other_seed_words])):
        n_sh = 0
        for sw, pw, hw in words:
            n_sh += int(np.isin(state_rows(coin_keys(sw, pw, hw)), pool).sum())
        shared[name] = {"variants": len(words), "keys_each": int(pool.size), "shared_states": n_sh}
    hist_keys = np.array([[int(h_seed), K.KEY_KINDS["history"][0], p, h]
                          for p in [part, *other_parts] for h in [history, *other_histories]], dtype=np.int64)
    hk = state_rows(hist_keys)
    return {"pool_keys": int(pool.size), "pool_keys_distinct": bool(own_distinct), "shared": shared,
            "history_keys": int(hk.size), "history_keys_distinct": bool(np.unique(hk).size == hk.size),
            "history_vs_coin_shared": int(np.isin(hk, pool).sum()),
            "ok": bool(own_distinct and all(v["shared_states"] == 0 for v in shared.values())
                       and np.unique(hk).size == hk.size and not np.isin(hk, pool).any())}


def plan_columns(runner, task, seed) -> dict:
    """C2/C4's seed indices: the two plans `a1_history` makes (`h3a_run._plan` on `task.disjoint`; a plan draws
    nothing), their seed indices as `np.hstack` lays their columns -- one seed index a column, for the base and the
    twin alike (both arms run on the same two plans)."""
    runner.check_disjoint_sets(task.disjoint, task.M)
    plans = [runner._plan(task, seed, lo, hi) for lo, hi in task.disjoint]
    stacked = np.hstack([np.asarray(p.seed_indices) for p in plans])
    return {"sets": [[p.seed_indices[0], p.seed_indices[-1] + 1] for p in plans], "columns": int(stacked.size),
            "column_is_seed_index": bool((stacked == np.arange(task.M)).all()),
            "sets_disjoint": not (set(plans[0].seed_indices) & set(plans[1].seed_indices)),
            "plans_same_but_seed_indices": all(replace(p, seed_indices=()) == replace(plans[0], seed_indices=())
                                               for p in plans),
            "plan_seed_role": getattr(plans[0].seed, "role", None), "plan_part": int(plans[0].part),
            "plan_history": int(plans[0].history)}


# ----------------------------------------------------------------------------------------- C3: one code path

#: every expression on a history index in the A1 path's modules (`find_history_sites`): its class and what it does.
#: Classes: `a1_write` (A1's records written, after they are computed), `report` (a report's reading of written
#: files), `a3`/`a4` (another part's code, not on A1's path), `a1_compute` (would change what A1 computes: none may).
#: A site not listed fails C3, and so does a listed site no longer found (the list cannot go stale).
HISTORY_SITES: dict[tuple[str, str, str], tuple[str, str]] = {
    ("scripts/h3a_run.py", "take", '{r["history"] for r in self.pending[b]} == want'):
        ("a1_write", "_Part.take: a block of records is written once all its histories have returned (A1: one a block)"),
    ("scripts/h3a_run.py", "a3_history", "task.history in task.shortcut"):
        ("a3", "A3's shortcut histories run in full (A3 only; deferred, E-295 (b))"),
    ("scripts/h3a_run.py", "build_final_report", "histories is None"):
        ("report", "the stop's report reads the declared histories by default"),
    ("scripts/h3a_run.py", "build_a3_report", "histories is None"): ("report", "A3's report's default histories"),
    ("scripts/h3a_run.py", "build_a4_report", "histories is None"): ("report", "A4's report's default histories"),
    ("scripts/h3a_run.py", "_size_rows", "per_history"):
        ("report", "a written file's rows read as per-history or pooled counts"),
    ("extended/h3a_report.py", "pool_counts", "c.history is None"):
        ("a1_write", "run_a1's pooling of the per-history rows, after every history returned: a row without an "
                     "index refused; every history alike"),
    ("extended/h3a_report.py", "score_pooled_cell", "c.history is not None"):
        ("report", "a pooled cell carries no history index (refused otherwise)"),
    ("extended/h3a_report.py", "score_per_history_beside", "c.history is None"):
        ("report", "a per-history cell carries its index (refused otherwise)"),
    ("extended/h3a_report.py", "stop_on_pooled", "c.history is not None"):
        ("report", "the stop reads pooled rows only (refused otherwise)"),
    ("extended/h3a_report.py", "evaluate_laxity_stop", "histories is None"):
        ("report", "the stop's declared histories by default"),
    ("extended/h3a_report.py", "evaluate_laxity_stop", 'row["history"] not in h_want.get(row["part"], ())'):
        ("report", "a per-history row of an undeclared history is refused"),
    ("extended/h3a_report.py", "summarise_a4", "histories is None"): ("a4", "A4's summary's default histories"),
    ("extended/h3a_report.py", "summarise_a3", "histories is None"): ("a3", "A3's summary's default histories"),
}


def find_history_sites(paths: Sequence[str], root: Path = ROOT) -> list[tuple[str, str, str]]:
    """Every branch test (if, while, conditional expression, comprehension filter, assert) and every comparison whose
    expression names a history index (a name or attribute containing 'histor', or the subscript 'history'), and every
    comparison with the integer 10, in the given files: (file, the innermost enclosing function, the expression as
    written)."""
    out = []

    def names_history(node: ast.AST) -> bool:
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and "histor" in n.id.lower():
                return True
            if isinstance(n, ast.Attribute) and "histor" in n.attr.lower():
                return True
            if isinstance(n, ast.Constant) and n.value == "history":
                return True
        return False

    def has_ten(node: ast.AST) -> bool:
        return any(isinstance(n, ast.Constant) and type(n.value) is int and n.value == 10 for n in ast.walk(node))

    for p in paths:
        src = (root / p).read_text(encoding="utf-8")
        tree = ast.parse(src)
        owner: dict[int, str] = {}

        def visit(node: ast.AST, name: str) -> None:
            for ch in ast.iter_child_nodes(node):
                nm = ch.name if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)) else name
                owner[id(ch)] = nm
                visit(ch, nm)

        visit(tree, "<module>")
        seen = set()
        for node in ast.walk(tree):
            tests = []
            if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
                tests.append(node.test)
            elif isinstance(node, ast.comprehension):
                tests.extend(node.ifs)
            elif isinstance(node, ast.Compare):
                tests.append(node)
            for t in tests:
                if names_history(t) or (isinstance(t, ast.Compare) and has_ten(t)):
                    seg = ast.get_source_segment(src, t) or ast.unparse(t)
                    key = (p, owner.get(id(t), "<module>"), seg)
                    if key not in seen:
                        seen.add(key)
                        out.append(key)
    return sorted(out)


def classify_sites(sites: Sequence[tuple[str, str, str]], table: dict | None = None) -> dict:
    """C3: each site found against `HISTORY_SITES`: the unclassified (a new branch on a history index: C3 fails),
    the stale (a listed site gone), and any classified site on A1's computation path (C3 fails)."""
    table = HISTORY_SITES if table is None else table
    found = set(sites)
    new = sorted(found - set(table))
    stale = sorted(set(table) - found)
    on_path = sorted(k for k in found & set(table) if table[k][0] == "a1_compute")
    return {"sites": len(found), "unclassified": [list(x) for x in new], "stale": [list(x) for x in stale],
            "on_a1_compute_path": [list(x) for x in on_path],
            "by_class": {c: sum(1 for k in found if table.get(k, ("?",))[0] == c)
                         for c in sorted({v[0] for v in table.values()})},
            "ok": not new and not stale and not on_path}


def task_differences(tasks: Sequence) -> dict:
    """C3: the runner's tasks compared field by field: the fields that differ between any two histories' tasks."""
    names = [f.name for f in fields(tasks[0])]
    differ = sorted({n for n in names for t in tasks[1:] if getattr(t, n) != getattr(tasks[0], n)})
    return {"tasks": len(tasks), "fields_that_differ": differ}


def s1_generator_check(h_seed, part: int, history: int, params: S1.S1Params, decl_text: str) -> dict:
    """C3's generator: the declared parameters as Appendix C prints them, the history drawn twice the same, and drawn
    from the one `history` key (part, history) under the histories' role."""
    a = S1.generate(h_seed, part, history, params)
    b = S1.generate(h_seed, part, history, params)
    same = bool(np.array_equal(a.vol, b.vol) and np.array_equal(a.regime, b.regime) and a.streams == b.streams)
    shown = dict(H.declared())["S1_PARAMS"].replace("S1Params(", "")
    in_decl = any(line.startswith("S1_PARAMS = S1Params(") and line.replace("S1_PARAMS = S1Params(", "") == shown
                  for line in decl_text.splitlines())
    key = K.seed_key(h_seed, "history", part=part, history=history)
    return {"deterministic": same, "params_as_declared": bool(in_decl), "key_words": len(key),
            "key_fields": [int(key[1]) == K.KEY_KINDS["history"][0], int(key[2]) == int(part),
                           int(key[3]) == int(history)]}


# ----------------------------------------------------------------------------------------- C4: the count


def count_check(M: int, n_starts: int, j_prime: int, disjoint, *, diffs: Callable = REP.composite_per_seed_diffs,
                size_counts: Callable = REP.size_counts) -> dict:
    """C4 from the code: synthetic matrices of the declared shape (no draw: each unit's value a fixed function of its
    start and seed index), laid out as `a1_history` lays the pool (`np.hstack` of the two sets' columns, base and twin
    alike), read by the run's own `h3a_report.size_counts`: each composite's per-seed pool's n and set pool's n, its
    sets a partition of the columns; and an impulse at one unit moves exactly one seed's value of the per-seed pool
    (`composite_per_seed_diffs`), by 1 / the starts (each unit counted once, in its own seed)."""
    halves = [(int(lo), int(hi)) for lo, hi in disjoint]
    s_ix = np.arange(n_starts)[:, None]

    def arm(shift: int) -> dict:
        cols = [np.arange(lo, hi)[None, :] for lo, hi in halves]
        v = [((s_ix * 31 + c * 17 + shift) % 97) / 97.0 for c in cols]
        return {"P_B": np.hstack(v), "paid_by_63": np.hstack([(x > 0.5).astype(float) for x in v]),
                "sessions_saved_to_payout": np.hstack([64.0 * x for x in v])}

    Xb, Xt = arm(0), arm(5)
    counts, pools = size_counts(Xb, Xt, tuple(range(n_starts)), j_prime=j_prime)
    out = {"composites": {}, "count_cells": len(counts),
           "count_n": sorted({int(n) for _, n in counts.values()})}
    for comp in REP.COMPOSITES:
        out["composites"][comp] = {"seed_pool_n": int(np.size(pools[comp]["seed"])),
                                   "set_pool_n": int(np.size(pools[comp]["set"]))}
    sets = [np.arange(i * j_prime, (i + 1) * j_prime) for i in range(M // j_prime)]
    out["sets_partition"] = bool(np.array_equal(np.sort(np.concatenate(sets)), np.arange(M)))
    dims = REP.composite_dims("p_b")
    zb = {d.name: np.zeros((n_starts, M)) for d in dims}
    once = True
    for s, c in ((0, 0), (n_starts - 1, halves[0][1] - 1), (n_starts // 2, halves[1][0]), (n_starts - 1, M - 1)):
        Xi = {k: v.copy() for k, v in zb.items()}
        Xi["P_B"][s, c] = 1.0
        d = diffs(Xi, zb, dims)
        once &= np.flatnonzero(d).tolist() == [c] and bool(np.isclose(d[c], 1.0 / n_starts))
    out["each_unit_once"] = bool(once)
    out["ok"] = bool(all(v["seed_pool_n"] == M and v["set_pool_n"] == M // j_prime
                         for v in out["composites"].values())
                     and out["count_n"] == [M // j_prime] and out["sets_partition"] and once)
    return out


#: the premise checks whose `n` is the pool's size (the symmetry check's `n` is the count of nonzero replicates, a
#: statistic of the outcomes: never read)
SIZE_CHECKS = ("twin_uniforms", "centring", "centring_beside", "serial_lag1_beside")


def recorded_counts(root: Path, histories: Sequence[int]) -> dict:
    """The run's recorded sizes, the `n` columns only of the checks whose `n` is a size (`SIZE_CHECKS`; no statistic,
    no rejection is read): the premise table's antithetic rows and each history's file's antithetic rows."""
    import pandas as pd

    pre = pd.read_csv(root / "results" / "h3a_a1_premises.csv",
                      usecols=["part", "history", "null_class", "composite", "pool", "check", "n"])
    out = {}
    for h in histories:
        p = pre[(pre.history == h) & (pre.null_class == "antithetic") & pre.check.isin(SIZE_CHECKS)]
        f = pd.read_csv(root / "results" / f"h3a_a1_h{int(h):03d}.csv",
                        usecols=["part", "history", "null_class", "composite", "bound", "level", "n"])
        f = f[f.null_class == "antithetic"]
        out[int(h)] = {
            "premise_n": {f"{r.composite}/{r.pool}/{r.check}": int(r.n) for r in p.itertuples()},
            "count_rows": int(len(f)), "count_n": sorted(set(int(x) for x in f.n))}
    return out


# ----------------------------------------------------------------------------------------- C5: description


def describe(h_seed, part: int, histories: Sequence[int], params: S1.S1Params, specs: Sequence[S1.DesignSpec],
             starts: Sequence[int], horizon: int) -> list[dict]:
    """Each S1 history's descriptors (no outcome): stream A's arrivals, and for each design its trades, its walks,
    the longest walk's n, the most trades in a session, and the (start, trade) pairs and walk uniforms a seed's units
    can read."""
    rows = []
    for h in histories:
        hist = S1.generate(h_seed, part, int(h), params)
        r = {"history": int(h), "sessions": int(params.n_sessions),
             "arrivals_A": int(sum(len(d) for d in hist.streams["A"]))}
        for sp in specs:
            sc = S1.schedule(sp, hist)
            walks = [t for t in sc.trades if t.law != "race"]
            per = np.bincount([t.session for t in sc.trades], minlength=params.n_sessions)
            pairs = sum(len(key_bounds(sc, int(s), horizon)) for s in starts)
            wunif = sum(nm for s in starts for _, k, nm in key_bounds(sc, int(s), horizon) if k == K.WALK)
            r[sp.name] = {"trades": len(sc.trades), "walks": len(walks),
                          "max_walk_n": max((t.walk_n for t in walks), default=0), "max_per_session": int(per.max()),
                          "start_trade_pairs": int(pairs), "walk_uniform_bound_per_seed": int(wunif)}
        rows.append(r)
    return rows


def recorded_memory(root: Path, part: str, histories: Sequence[int]) -> dict:
    """Each history's recorded worker peak (`mem_peak_mb` of its file's manifest): run facts, not outcomes."""
    out = {}
    for h in histories:
        p = root / "results" / f"h3a_{part.lower()}_h{int(h):03d}.csv.manifest.json"
        if p.exists():
            m = json.loads(p.read_text(encoding="utf-8"))["parameters"]
            out[int(h)] = float(m["mem_peak_mb"]) if not isinstance(m["mem_peak_mb"], dict) else m["mem_peak_mb"]
    return out


def code_unchanged(commit: str, root: Path = ROOT) -> dict:
    """The A1 path's files at HEAD against the commit A1 ran from (`git diff --quiet`)."""
    r = subprocess.run(["git", "diff", "--quiet", commit, "HEAD", "--", *A1_FILES], cwd=root, capture_output=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
    return {"commit": commit[:7], "head": head[:7], "unchanged": r.returncode == 0}


# ----------------------------------------------------------------------------------------- the note's tables


def _peak(v, h) -> float:
    return float(v.get(str(h), v.get(h))) if isinstance(v, dict) else float(v)


def _rank(rows: Sequence[dict], key: Callable[[dict], float], h: int) -> str:
    """History h's place among the rows by `key`, largest first, as 'r of n' (ties share the better place)."""
    vals = [key(r) for r in rows]
    mine = key(next(r for r in rows if int(r["history"]) == int(h)))
    return f"{1 + sum(v > mine for v in vals)} of {len(vals)}"


def render(res: dict) -> str:
    """The note's evidence tables, every number from the check's output file (nothing typed)."""
    L: list[str] = []
    w = L.append
    hs = [k for k in res["C1"]]
    fi = res["float_identity"]
    w(f"Code: the A1 path's {len(A1_FILES)} files at HEAD {res['code']['head']} unchanged since A1's commit "
      f"{res['code']['commit']}: **{res['code']['unchanged']}**. Run: {res.get('elapsed_s')} s, peak "
      f"{res.get('peak_mb')} MB, one process, `OMP_NUM_THREADS=1`.")
    w("")
    w("**C1.** The twin's arithmetic on the grid: "
      f"{fi['indices']} grid indices (the ten edges and a seedless spread), {fi['mismatches']} bit mismatches, "
      f"{fi['sum_not_one']} pairs not summing to one, a uniform of one half on the grid: {fi['a_half_on_the_grid']}.")
    w("")
    w("| history | superset: race keys | walk keys (seed indices) | uniforms | mismatching keys | s | numpy Philox: "
      "keys (walks), uniforms, mismatches base / twin | instrumented: lanes, reads base / twin, uniforms base / "
      "twin, draw kinds, defects, enforcement reads | the twin premise replica's n / the run's recorded n |")
    w("|---|---|---|---|---|---|---|---|---|")
    for h in hs:
        c = res["C1"][h]
        sup = c.get("superset", {})
        ph, ins, rp = c["numpy_philox"], c["instrumented"], c["premise_replica"]
        rec = res["C4"]["recorded"][str(h)]["premise_n"]["all/sample/twin_uniforms"]
        dfx = sum(sum(ins[a]["defects"].values()) for a in ("base", "twin"))
        w(f"| {h} | {sup.get('race_keys')} | {sup.get('walk_keys')} ({sup.get('walk_seeds')}) | {sup.get('uniforms')} "
          f"| **{sup.get('mismatching_keys')}** | {sup.get('seconds')} | {ph['keys']} ({ph['walk_keys']}), "
          f"{ph['uniforms']}, {ph['base_mismatches']} / {ph['twin_mismatches']} | {ins['capture_seeds']}, "
          f"{ins['base']['calls']} / {ins['twin']['calls']}, {ins['base']['uniforms']} / {ins['twin']['uniforms']}, "
          f"{ins['twin']['draw_kinds']}, **{dfx}**, {ins['base']['enforce_calls'] + ins['twin']['enforce_calls']} | "
          f"{rp['n']} / {rec} (mismatches {rp['mismatches']}) |")
    w("")
    r = res["C2"]["roles"]
    w(f"**C2.** Declared rows found: {r['declared_rows_found']}; each equal to the seed `issue` gives: "
      f"{r['declared_equals_issued']}; the runner's roles {r['runner_roles']}, the A1 manifest's {r['manifest_roles']}, "
      f"every task's {r['task_roles']}, part ids {r['task_part']} (A1's: {r['part_is_A1']}); the two blocks' seeds "
      f"distinct: {r['roles_distinct']}; packing problems: {r['packing_problems']}; the roles' kinds and parts: "
      f"{r['role_use']}.")
    w("")
    w("| history | pool keys sampled (starts x seed indices x trades) | distinct | states shared with: other histories "
      "/ other parts / other roles (variants) | history keys distinct, shared with coin keys | plans' columns = seed "
      "index, sets disjoint, plans equal but their seed indices, the plans' role, part, history |")
    w("|---|---|---|---|---|---|")
    for h in hs:
        k, cl, ss = res["C2"][h]["key_states"], res["C2"][h]["columns"], res["C2"][h]["state_sample"]
        sh = k["shared"]
        w(f"| {h} | {k['pool_keys']} ({ss['starts']} x {ss['seed_indices']}) | {k['pool_keys_distinct']} | "
          f"**{sh['history']['shared_states']} / {sh['part']['shared_states']} / {sh['role']['shared_states']}** "
          f"({sh['history']['variants']} / {sh['part']['variants']} / {sh['role']['variants']}) | "
          f"{k['history_keys_distinct']} ({k['history_keys']}), {k['history_vs_coin_shared']} | "
          f"{cl['column_is_seed_index']}, {cl['sets_disjoint']}, {cl['plans_same_but_seed_indices']}, "
          f"{cl['plan_seed_role']}, {cl['plan_part']}, {cl['plan_history']} |")
    w("")
    c3 = res["C3"]
    st = c3["history_sites"]
    w(f"**C3.** Branches and comparisons on a history index in the A1 path's modules: {st['sites']}, by class "
      f"{st['by_class']}; unclassified {len(st['unclassified'])}, stale {len(st['stale'])}, on A1's computation "
      f"path {len(st['on_a1_compute_path'])}. The 20 tasks `main()` makes differ in {c3['tasks']['fields_that_differ']}; "
      f"history 10's S1 parameters are the declared `S1_PARAMS`: {c3['task_s1_params_declared']}, its rules "
      f"`TOY_RULES`: {c3['task_rules_declared']}.")
    w("")
    w("| file | function | expression | class |")
    w("|---|---|---|---|")
    for f, fn, e, cls in st["classified"]:
        w(f"| `{f}` | `{fn}` | `{e}` | {cls} |")
    w("")
    w("| history | drawn twice the same | parameters as Appendix C prints them | key words, fields (kind, part, "
      "history) |")
    w("|---|---|---|---|")
    for h in hs:
        g = c3[h]
        w(f"| {h} | {g['deterministic']} | {g['params_as_declared']} | {g['key_words']}, {g['key_fields']} |")
    w("")
    c4 = res["C4"]
    w(f"**C4.** From the code on synthetic arrays of the declared shape: {c4['code']['composites']}; the count cells "
      f"{c4['code']['count_cells']} with n {c4['code']['count_n']}; sets a partition: {c4['code']['sets_partition']}; "
      f"each unit once: {c4['code']['each_unit_once']}. Declared {c4['declared']}; the A1 manifest's {c4['manifest']}.")
    w("")
    w("| history | recorded antithetic n: p_b seed / set, toy seed / set, serial (both), twin keys | count rows, "
      "their n |")
    w("|---|---|---|")
    for h, v in sorted(c4["recorded"].items(), key=lambda kv: int(kv[0])):
        p = v["premise_n"]
        w(f"| {h} | {p.get('p_b/seed/centring')} / {p.get('p_b/set/centring_beside')}, "
          f"{p.get('toy_composite/seed/centring')} / {p.get('toy_composite/set/centring')}, "
          f"{p.get('p_b/seed/serial_lag1_beside')} / {p.get('toy_composite/seed/serial_lag1_beside')}, "
          f"{p.get('all/sample/twin_uniforms')} | {v['count_rows']}, {v['count_n']} |")
    w("")
    c5 = res["C5"]
    a1 = c5["A1"]
    w("**C5.** A1's S1 histories (part A1, `S1_PARAMS`, `A1_DESIGN`) and the A1 run's recorded worker peak after "
      "each history -- a running peak of the worker process that ran it (`h3a_run`: a reused worker's reading is its "
      "peak so far), so it is not that history's own memory:")
    w("")
    w("| history | sessions | arrivals (stream A) | trades | walks | longest walk's n | most trades a session | "
      "(start, trade) pairs a seed | walk uniforms a seed, at most | A1 worker's running peak MB |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for r_ in a1:
        d = r_["a1_design"]
        w(f"| {r_['history']} | {r_['sessions']} | {r_['arrivals_A']} | {d['trades']} | {d['walks']} | "
          f"{d['max_walk_n']} | {d['max_per_session']} | {d['start_trade_pairs']} | "
          f"{d['walk_uniform_bound_per_seed']} | {_peak(c5['A1_mem_peak_mb'][str(r_['history'])], r_['history']):.0f} |")
    pk = {int(k): _peak(v, k) for k, v in c5["A1_mem_peak_mb"].items()}
    a1p = [dict(r_, peak=pk[int(r_["history"])]) for r_ in a1]
    w("")
    w("History 10's place, largest first: " + "; ".join(
        f"{nm} {_rank(a1p, f, 10)}" for nm, f in (
            ("arrivals", lambda r_: r_["arrivals_A"]), ("trades", lambda r_: r_["a1_design"]["trades"]),
            ("walks", lambda r_: r_["a1_design"]["walks"]), ("longest walk", lambda r_: r_["a1_design"]["max_walk_n"]),
            ("pairs a seed", lambda r_: r_["a1_design"]["start_trade_pairs"]),
            ("walk uniforms a seed", lambda r_: r_["a1_design"]["walk_uniform_bound_per_seed"]))) + ".")
    w("")
    a2 = c5["A2"]
    w("A2's S1 histories (part A2, `S1_PARAMS_EXACT`, `A2_PAIR`), for the memory question (E-305 (2)); A2's recorded "
      "peak after each history is the lean program's (after E-305's remedy) and a running peak of its one process "
      "(E-304: one worker in the parent's process, histories in order), so it rises only at a history whose own "
      "peak passes every earlier one:")
    w("")
    w("| history | arrivals | a2_x1: trades, walks, longest n, walk uniforms a seed | a2_x2: trades, walks, longest n, "
      "walk uniforms a seed | A2 running peak MB |")
    w("|---|---|---|---|---|")
    for r_ in a2:
        x1, x2 = r_["a2_x1"], r_["a2_x2"]
        pv = c5["A2_mem_peak_mb"].get(str(r_["history"]))
        pk2 = "" if pv is None else f"{_peak(pv, r_['history']):.0f}"
        w(f"| {r_['history']} | {r_['arrivals_A']} | {x1['trades']}, {x1['walks']}, {x1['max_walk_n']}, "
          f"{x1['walk_uniform_bound_per_seed']} | {x2['trades']}, {x2['walks']}, {x2['max_walk_n']}, "
          f"{x2['walk_uniform_bound_per_seed']} | {pk2} |")
    a2p = [dict(r_, peak=_peak(c5["A2_mem_peak_mb"][str(r_["history"])], r_["history"]))
           for r_ in a2 if str(r_["history"]) in c5["A2_mem_peak_mb"]]
    w("")
    w("A2's history 10's place, largest first: " + "; ".join(
        f"{nm} {_rank(a2, f, 10)}" for nm, f in (
            ("arrivals", lambda r_: r_["arrivals_A"]), ("a2_x2 trades", lambda r_: r_["a2_x2"]["trades"]),
            ("a2_x2 walks", lambda r_: r_["a2_x2"]["walks"]),
            ("a2_x2 longest walk", lambda r_: r_["a2_x2"]["max_walk_n"]),
            ("a2_x2 walk uniforms a seed", lambda r_: r_["a2_x2"]["walk_uniform_bound_per_seed"]),
            ("a2_x1 walks", lambda r_: r_["a2_x1"]["walks"]))) + ".")
    order = sorted(a2p, key=lambda r_: int(r_["history"]))
    rises = [int(b_["history"]) for a_, b_ in zip(order, order[1:]) if b_["peak"] > a_["peak"]]
    w("")
    w(f"A2's running peak (lean program) rose after histories {rises}; the largest is after history "
      f"{max(order, key=lambda r_: (r_['peak'], -int(r_['history'])))['history']}.")
    w("")
    w(f"A1's and A2's history 10 under equal parameters give the same volatility path: "
      f"**{c5['A1_vs_A2_history_10_same_draw']}** (their keys differ in the part word).")
    return "\n".join(L)


# ----------------------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--histories", type=int, nargs="+", default=[10, 3, 15])
    ap.add_argument("--full", type=int, nargs="*", default=[10])
    ap.add_argument("--capture-seeds", type=int, default=128)
    ap.add_argument("--state-seeds", type=int, default=500)
    ap.add_argument("--out")
    ap.add_argument("--render", help="print the note's tables from a finished output file, and stop")
    args = ap.parse_args(argv)
    if args.render:
        print(render(json.loads(Path(args.render).read_text(encoding="utf-8"))))
        return 0
    if not args.out:
        ap.error("--out is required unless --render is given")
    t00 = time.perf_counter()
    runner = load_runner()
    h_seed, c_seed = (S.issue(r) for r in runner.PART_ROLES["A1"])
    part = S.PARTS["A1"]
    decl = (ROOT / "prereg" / "H3_three_way.md").read_text(encoding="utf-8")
    a1_meta = json.loads((ROOT / "results" / "h3a_a1.csv.manifest.json").read_text(encoding="utf-8"))["parameters"]
    tasks = runner_tasks(runner, range(20))
    task_of = {t.history: t for t in tasks}
    res: dict = {"code": code_unchanged(a1_meta["named_commit"]), "float_identity": float_identity(10 ** 6)}
    M = H.SEEDS
    edges = sorted({0, 1, 63, 64, 4998, 4999, 5000, 5001, 5063, 5064, 9998, 9999})
    stride = int(np.ceil(M / max(1, args.capture_seeds - len(edges))))
    cap_seeds = sorted(set(range(0, M, stride)) | set(edges))
    walk_sample = sorted(set(range(0, M, WALK_SAMPLE_STRIDE)) | set(edges))
    declared = declared_seed_rows(decl)
    res["C2"] = {"roles": {
        "declared_rows_found": sorted(declared),
        "runner_roles": list(runner.PART_ROLES["A1"]), "manifest_roles": list(a1_meta["seed_roles"]),
        "declared_equals_issued": {r: declared.get(r) == int(S.issue(r)) for r in ("h3a_histories", "h3a_coins")},
        "task_roles": sorted({t.roles for t in tasks}), "task_part": sorted({t.part_id for t in tasks}),
        "part_is_A1": all(t.part_id == S.PARTS["A1"] for t in tasks),
        "roles_distinct": len(set(S.ROLES.values()) | set(S.H4_ROLES.values())) == len(S.ROLES) + len(S.H4_ROLES),
        "packing_problems": K.packing_problems(),
        "role_use": {r: [sorted(S.ROLE_USE[r][0]), sorted(S.ROLE_USE[r][1])] for r in ("h3a_histories", "h3a_coins")},
    }}
    sites = find_history_sites(A1_FILES[:-1])
    res["C3"] = {}
    res["C3"]["history_sites"] = classify_sites(sites)
    res["C3"]["history_sites"]["classified"] = [[f, fn, e, HISTORY_SITES.get((f, fn, e), ("?", ""))[0]]
                                                for f, fn, e in sites]
    res["C3"]["tasks"] = task_differences(tasks)
    res["C3"]["task_fields_10"] = {k: (str(v) if not isinstance(v, (int, float, str)) else v)
                                   for k, v in task_of[10].__dict__.items() if k not in ("s1_params", "rules")}
    res["C3"]["task_s1_params_declared"] = task_of[10].s1_params == H.S1_PARAMS
    res["C3"]["task_rules_declared"] = task_of[10].rules == H.TOY_RULES
    res["C4"] = {"code": count_check(H.SEEDS, len(H.STARTS), H.J_PRIME, H.DISJOINT),
                 "manifest": {"M": a1_meta["M"], "j": a1_meta["j"], "disjoint": a1_meta["disjoint"],
                              "histories": len(a1_meta["histories"])},
                 "declared": {"M": H.SEEDS, "j": H.J_PRIME, "disjoint": [list(d) for d in H.DISJOINT],
                              "starts": len(H.STARTS)},
                 "recorded": recorded_counts(ROOT, sorted(set(args.histories) | set(range(20))))}
    res["C5"] = {"A1": describe(h_seed, S.PARTS["A1"], range(20), H.S1_PARAMS, (H.A1_DESIGN,), H.STARTS, H.HORIZON),
                 "A2": describe(h_seed, S.PARTS["A2"], range(20), H.S1_PARAMS_EXACT, H.A2_PAIR, H.STARTS, H.HORIZON),
                 "A1_mem_peak_mb": recorded_memory(ROOT, "A1", range(20)),
                 "A2_mem_peak_mb": recorded_memory(ROOT, "A2", range(20)),
                 "A1_vs_A2_history_10_same_draw": bool(np.array_equal(
                     S1.generate(h_seed, S.PARTS["A1"], 10, H.S1_PARAMS_EXACT).vol,
                     S1.generate(h_seed, S.PARTS["A2"], 10, H.S1_PARAMS_EXACT).vol))}
    res["C1"] = {}
    out = Path(args.out)
    out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(f"global checks written ({time.perf_counter() - t00:.0f} s)", flush=True)
    for h in args.histories:
        task = task_of[h]
        hist = S1.generate(h_seed, task.part_id, task.history, task.s1_params)   # as a1_history makes it
        sched = S1.schedule(H.A1_DESIGN, hist)
        common = dict(seed=c_seed, part=part, history=h)
        phil = numpy_philox_sample(c_seed, part, h, sched, task.starts, task.horizon, range(M), 300)
        t1 = time.perf_counter()
        ins = instrumented_reads(sched, task.rules, starts=task.starts, seed_indices=cap_seeds, horizon=task.horizon,
                                 block_sessions=task.s1_params.n_sessions, budget=H.BUDGET, twin_arm=task.twin_arm,
                                 **common)
        ins["capture_seeds"] = len(cap_seeds)
        ins["seconds"] = round(time.perf_counter() - t1, 1)
        rep = twin_premise_replica(runner, sched, task.rules, disjoint=task.disjoint, starts=task.starts,
                                   horizon=task.horizon, block_sessions=task.s1_params.n_sessions, budget=H.BUDGET,
                                   **common)
        res["C1"][h] = {"numpy_philox": phil, "instrumented": ins, "premise_replica": rep}
        other_h = [x for x in range(20) if x != h]
        other_parts = [S.PARTS[p] for p in ("A2", "A4", "A3")]
        other_roles = [int(v) for r, v in {**S.ROLES, **S.H4_ROLES}.items() if r != "h3a_coins"]
        st_seeds = sorted(set(range(0, M, max(1, M // args.state_seeds))) | set(edges))
        res["C2"][h] = {"key_states": key_state_disjointness(c_seed, h_seed, part, h, sched, task.starts[:3],
                                                             task.horizon, st_seeds, other_h, other_parts,
                                                             other_roles),
                        "state_sample": {"starts": 3, "seed_indices": len(st_seeds)},
                        "columns": plan_columns(runner, task, c_seed)}
        res["C3"][h] = s1_generator_check(h_seed, task.part_id, h, task.s1_params, decl)
        out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
        print(f"history {h}: instrumented {ins['ok']}, replica n {rep['n']}", flush=True)
        t0 = time.perf_counter()
        sup = superset_complement(c_seed, part, h, sched, task.starts, task.horizon, range(M),
                                  None if h in args.full else walk_sample)
        sup["walk_seeds"] = "every seed index" if h in args.full else f"{len(walk_sample)} (stride {WALK_SAMPLE_STRIDE})"
        sup["seconds"] = round(time.perf_counter() - t0, 1)
        res["C1"][h]["superset"] = sup
        out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
        print(f"history {h}: superset {sup['ok']} ({sup['seconds']} s), peak "
              f"{procmem.working_set_mb(peak=True):.0f} MB", flush=True)
    res["elapsed_s"] = round(time.perf_counter() - t00, 1)
    res["peak_mb"] = round(float(procmem.working_set_mb(peak=True)), 0)
    out.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(f"done in {res['elapsed_s']} s, peak {res['peak_mb']} MB -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

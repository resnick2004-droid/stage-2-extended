"""Q-237 (E-319 (2)) step (a): the vectorised Topstep prototype (`extended/topstep_fast.py`). Synthetic; no bar, no
result. NOT the admitting identity (E-319 (2)(b)): these are the prototype's own checks.

In this process: the walk's block form against `three_way_redraw`'s step-by-step walker on random barriers, a residual
off the lattice by SNAP forcing the turn's fallback (its positive control: the plain cumulated walk alone differs
there); the per-lane C stream against `three_way_fastkeys.coin_uniforms` bit for bit, twin and a continued read
included; the refusals of options the prototype does not cover.

In its own process (`tests/topstep_fast_checks.py`; both paths import the vendored engine): the prototype against TB
lane for lane at tolerance zero on every fixture variant -- the cash series, the path's totals, every account's
record, every booked trade -- with the branches each fires counted, and every rule mutant of the ledger caught.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from extended import three_way_fastkeys as F
from extended import three_way_keys as K
from extended import three_way_redraw as RD
from extended import three_way_seeds as S
from extended import topstep_fast as TF2

ROOT = Path(__file__).resolve().parent.parent
SEED = S.issue("tests")
PART = S.PARTS["tests"]
CHECKS = ROOT / "tests" / "topstep_fast_checks.py"


def _streams_for(lanes: np.ndarray, moment: int, twin: bool = False) -> TF2._Streams:
    st = TF2._Streams(int(lanes.max()) + 1, twin)
    M = F.key_matrix(SEED, "coin", part=PART, history=0, seed_index=lanes, start=3, underlying=1, moment=moment,
                     draw_kind=K.WALK)
    st.seed(lanes, F.seed_state32(M, 4))
    return st


@pytest.mark.parametrize("twin", [False, True])
def test_the_lane_streams_are_the_declared_uniforms(twin):
    lanes = np.arange(40)
    st = _streams_for(lanes, 777, twin)
    a = st.read(lanes, 50)
    b = st.read(lanes[::2], 30)                                       # a continued read: outputs 50 .. 79
    want = F.coin_uniforms(SEED, PART, 0, lanes, 3, 777, K.WALK, 80, twin, "NQ")
    assert np.array_equal(a, want[:, :50])
    assert np.array_equal(b, want[::2, 50:80])
    st.seed(lanes[:5], F.seed_state32(F.key_matrix(SEED, "coin", part=PART, history=0, seed_index=lanes[:5], start=3,
                                                   underlying=1, moment=778, draw_kind=K.WALK), 4))   # re-keyed
    assert np.array_equal(st.read(lanes[:5], 9), F.coin_uniforms(SEED, PART, 0, lanes[:5], 3, 778, K.WALK, 9, twin))


def _walk_both(G, L, s, n, moment, chunks=None):
    lanes = np.arange(G.size)
    st = _streams_for(lanes, moment)
    v, k = TF2._walk_streams(st, lanes, G, L, float(s), int(n))
    U = F.coin_uniforms(SEED, PART, 0, lanes, 3, moment, K.WALK, int(n), False)
    v0, k0 = RD.walk_outcomes(U, G, L, int(s))
    return v, k, v0, k0, U


def test_the_block_walk_is_the_step_walk():
    rng = np.random.default_rng([int(SEED), 237, 101])
    for rep in range(6):
        m = 300
        s = int(rng.integers(1, 5))
        G = rng.uniform(0.3, 60.0, m)
        L = rng.uniform(0.3, 60.0, m)
        G[:10] = s * rng.integers(1, 8, 10)                            # barriers on the lattice
        L[10:20] = s * rng.integers(1, 8, 10)
        G[20:25], L[20:25] = 0.5 * s, 0.4 * s                         # both ends within one step: q_both
        G[25:30], L[25:30] = 1e6, 1e6                                 # out of reach: the time limit (kind 0) in every rep
        n = int(rng.integers(50, 1025))
        v, k, v0, k0, _ = _walk_both(G, L, s, n, 1000 + rep)
        assert np.array_equal(k, k0) and np.array_equal(v, v0)
        assert set(np.unique(k0).tolist()) == {-1, 0, 1}


def test_a_residual_off_the_lattice_takes_the_turn_fallback(monkeypatch):
    """G / s an integer plus less than SNAP: the last point's residual exceeds s and q_top falls below one half, so a
    uniform in [q_top, 1/2) turns the walk down where the plain walk goes up. On the declared uniforms that interval is
    about 1e-10 wide (no turn is seen); here the uniforms are planted in it. The block walk must equal the step walk --
    and a block walk that ignores the turn (the planted defect, the positive control) must not."""
    s, m, n = 1.0, 2000, 300
    G = np.full(m, 3.0 + 5e-10)
    L = np.full(m, 4.0 + 5e-10)
    G2, L2, u_, d, qt, qb, qbb = RD._ends_lanes(G, L, s, m)
    assert (qt < 0.5).all() and (qb > 0.5).all()
    rng = np.random.default_rng([int(SEED), 237, 102])
    U = rng.random((m, n))
    plant = rng.random((m, n)) < 0.3
    U = np.where(plant, np.where(rng.random((m, n)) < 0.5, 0.5 * (qt[0] + 0.5), 0.5 * (qb[0] + 0.5)), U)
    read = lambda rows, pos, c: U[rows, pos:pos + c]                  # noqa: E731
    v, k = TF2._walk_read(read, m, G, L, s, n)
    v0, k0 = RD.walk_outcomes(U, G, L, s)
    assert np.array_equal(k, k0) and np.array_equal(v, v0)
    assert TF2._walk_block(U[:, :48], np.zeros(m, np.int64), u_, d, qt, qb, qbb)[3].any()    # turns occur here
    real = TF2._walk_block

    def no_turn(*a):
        i_, k_, ab_, tr_ = real(*a)
        return i_, k_, ab_, np.zeros_like(tr_)

    monkeypatch.setattr(TF2, "_walk_block", no_turn)
    v1, k1 = TF2._walk_read(read, m, G, L, s, n)
    assert not (np.array_equal(k1, k0) and np.array_equal(v1, v0))


def _checks(*argv: str, timeout: int = 900) -> dict:
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    out = subprocess.run([sys.executable, str(CHECKS), *argv], capture_output=True, text=True, timeout=timeout,
                         cwd=str(ROOT), env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


#: the branches each variant must fire (counted on TB's side from its own records and log)
MUST_FIRE = {
    "base": ("trade race exit 1", "trade race exit -1", "trade walk exit 0", "trade move exit 1", "trade move exit -1",
             "trade move exit 0", "trade move exit 3", "trade fill_fail", "combine passed", "combine breached",
             "combine rebills", "funded activated", "funded breached", "funded payouts",
             "payouts arrived (lanes with a first)"),
    "table": ("combine out of room", "lanes with a pass waiting (peak queue > 0)", "passes on hold at the end",
              "funded payouts"),
    "tight": ("ruined lanes", "lanes with a pass waiting (peak queue > 0)"),
    "paths": ("funded payouts", "payouts arrived (lanes with a first)"),
    "missed": ("trade missed",),
}


@pytest.mark.parametrize("variant,start,horizon,lanes,arm", [
    ("base", 0, 126, 16, None), ("table", 0, 126, 24, None), ("tight", 0, 126, 16, None),
    ("paths", 0, 252, 16, None), ("base", 5, 126, 12, "twin"), ("base", 5, 126, 12, "plant"),
    ("base", 5, 126, 12, "worse"), ("base", 5, 126, 12, "missed")])
def test_the_prototype_equals_tb_lane_for_lane(variant, start, horizon, lanes, arm):
    r = _checks("compare", variant, str(start), str(horizon), str(lanes), *([arm] if arm else []))
    assert r["diff_lanes"] == 0, (r["diff_by_branch"], r["examples"])
    assert r["branches_fast"] == r["branches_tb"]
    assert r["lane_trades_fast"] == r["lane_trades_tb"] > 0
    missing = [b for b in MUST_FIRE.get(arm or variant, ()) if not r["branches_tb"].get(b)]
    assert not missing, missing


def test_every_ledger_mutant_is_caught():
    r = _checks("mutants")
    missed = [k for k, v in r["caught"].items() if v == 0]
    assert not missed, r["caught"]


def test_the_options_not_covered_refuse():
    r = _checks("refusals")
    assert all(r.values()), r

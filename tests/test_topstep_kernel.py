"""Q-237 (E-320 (2)): the compiled walk kernel's identity (`extended/topstep_kernel.py`), refusing and bit for bit
against the numpy prototype (`extended/topstep_fast.py`'s `_Streams` and block walk), the prototype the reference.
Synthetic; no bar, no result.

In this process: the kernel's uniforms equal the prototype's streams (twin, offsets, a re-key); its walk equals the
prototype's on random barriers, lattice-exact barriers and both ends within one step, a second phase read from its
offset equal to the streams continued; on planted draws (the turn: a residual off the lattice by SNAP, q_top below one
half and q_bot above) its compiled step equals `three_way_redraw`'s step walk; every compiled-in mutant differs from
the reference here (its positive control); without numba, or at another version, the kernel and the compiled path
refuse. In its own process (`tests/topstep_fast_checks.py`): the prototype on the compiled kernel equals TB lane for
lane, and every kernel mutant changes some lane against TB.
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

KN = pytest.importorskip("extended.topstep_kernel")
pytest.importorskip("numba")

ROOT = Path(__file__).resolve().parent.parent
SEED = S.issue("tests")
PART = S.PARTS["tests"]
CHECKS = ROOT / "tests" / "topstep_fast_checks.py"


def _state(lanes: np.ndarray, moment: int) -> np.ndarray:
    M = F.key_matrix(SEED, "coin", part=PART, history=0, seed_index=lanes, start=3, underlying=1, moment=moment,
                     draw_kind=K.WALK)
    return F.seed_state32(M, 4)


def _keys(st32: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(st32).view(np.uint64)


@pytest.mark.parametrize("twin", [False, True])
def test_the_kernels_uniforms_are_the_prototypes(twin):
    lanes = np.arange(64)
    st32 = _state(lanes, 4321)
    ref = TF2._Streams(64, twin)
    ref.seed(lanes, st32)
    a = ref.read(lanes, 37)
    b = ref.read(lanes, 300)                                         # a continued read
    ks = _keys(st32)
    assert np.array_equal(KN.uniforms(ks, 0, 37, twin), a)
    assert np.array_equal(KN.uniforms(ks, 37, 300, twin), b)
    assert np.array_equal(KN.uniforms(ks, 0, 337, twin), F.coin_uniforms(SEED, PART, 0, lanes, 3, 4321, K.WALK, 337,
                                                                         twin))
    st2 = _state(lanes[:7], 4322)                                    # re-keyed
    ref.seed(lanes[:7], st2)
    assert np.array_equal(KN.uniforms(_keys(st2), 0, 11, twin), ref.read(lanes[:7], 11))


def _barriers(rng, m, s):
    G = rng.uniform(0.3, 60.0, m)
    L = rng.uniform(0.3, 60.0, m)
    G[:20] = s * rng.integers(1, 8, 20)                              # lattice-exact
    L[20:40] = s * rng.integers(1, 8, 20)
    G[40:50], L[40:50] = 0.5 * s, 0.4 * s                            # both ends within one step: q_both
    return G, L


@pytest.mark.parametrize("twin", [False, True])
def test_the_kernels_walk_is_the_prototypes(twin):
    rng = np.random.default_rng([int(SEED), 237, 103])
    m = 400
    lanes = np.arange(m)
    kinds = set()
    for rep in range(6):
        s = float(rng.integers(1, 5))
        n = int(rng.integers(40, 1025))
        G, L = _barriers(rng, m, s)
        st32 = _state(lanes, 5000 + rep)
        ref = TF2._Streams(m, twin)
        ref.seed(lanes, st32)
        v0, k0 = TF2._walk_streams(ref, lanes, G, L, s, n)
        v, k, used = KN.walk(_keys(st32), 0, n, G, L, s, twin)
        assert np.array_equal(v, v0) and np.array_equal(k, k0)
        kinds |= set(np.unique(k0).tolist())
        # a second phase from the first's end: the survivors' streams continued, the kernel read from output n
        go = np.flatnonzero(k0 == 0)
        G2, L2 = _barriers(rng, go.size, s) if go.size >= 50 else (rng.uniform(1, 30, go.size),) * 2
        v1, k1 = TF2._walk_streams(ref, go, G2, L2, s, 300)
        w1, j1, _ = KN.walk(_keys(st32)[go], n, 300, G2, L2, s, twin)
        assert np.array_equal(w1, v1) and np.array_equal(j1, k1)
    assert kinds == {-1, 0, 1}


def _turn_fixture():
    s, m, n = 1.0, 2000, 300
    G = np.full(m, 3.0 + 5e-10)
    L = np.full(m, 4.0 + 5e-10)
    _, _, u_, d, qt, qb, qbb = RD._ends_lanes(G, L, s, m)
    assert (qt < 0.5).all() and (qb > 0.5).all()
    rng = np.random.default_rng([int(SEED), 237, 104])
    IB = rng.integers(0, 2 ** 52, size=(m, n), dtype=np.uint64)
    # planted on the grid inside [q_top, 1/2) and [1/2, q_bot): u = (2 ib + 1) 2^-53, ib = floor(u 2^52)
    lo = np.uint64(int(np.floor(float(qt[0]) * 2 ** 52)) + 1)
    hi = np.uint64(int(np.floor(float(qb[0]) * 2 ** 52)) - 1)
    plant = rng.random((m, n)) < 0.3
    which = rng.random((m, n)) < 0.5
    IB = np.where(plant, np.where(which, lo, hi), IB)
    U = (IB.astype(np.float64) * 2.0 + 1.0) * 2.0 ** -53
    assert ((U[plant & which] >= qt[0]) & (U[plant & which] < 0.5)).all()
    assert ((U[plant & ~which] >= 0.5) & (U[plant & ~which] < qb[0])).all()
    return G, L, s, IB, U


def test_the_kernels_step_takes_the_turn_as_the_step_walk_does():
    G, L, s, IB, U = _turn_fixture()
    v0, k0 = RD.walk_outcomes(U, G, L, s)
    v, k = KN.walk_ib(IB, G, L, s)
    assert np.array_equal(v, v0) and np.array_equal(k, k0)
    vb, kb = TF2._walk_read(lambda rows, pos, c: U[rows, pos:pos + c], G.size, G, L, s, U.shape[1])
    assert np.array_equal(vb, v0) and np.array_equal(kb, k0)       # the prototype's block walk, the same


@pytest.mark.parametrize("mutant", sorted(m for m in KN.MUTANTS if m))
def test_every_kernel_mutant_differs_from_the_reference(mutant):
    lanes = np.arange(300)
    st32 = _state(lanes, 6060)
    ks = _keys(st32)
    rng = np.random.default_rng([int(SEED), 237, 105])
    G, L = _barriers(rng, 300, 2.0)
    caught = False
    for twin in (False, True):
        ref = TF2._Streams(300, twin)
        ref.seed(lanes, st32)
        u_ref = ref.read(lanes, 600)
        caught |= not np.array_equal(KN.uniforms(ks, 0, 600, twin, mutant), u_ref)
        ref.seed(lanes, st32)
        v0, k0 = TF2._walk_streams(ref, lanes, G, L, 2.0, 600)
        v, k, _ = KN.walk(ks, 0, 600, G, L, 2.0, twin, mutant)
        caught |= not (np.array_equal(v, v0) and np.array_equal(k, k0))
    Gt, Lt, s, IB, U = _turn_fixture()
    v0, k0 = RD.walk_outcomes(U, Gt, Lt, s)
    v, k = KN.walk_ib(IB, Gt, Lt, s, mutant)
    caught |= not (np.array_equal(v, v0) and np.array_equal(k, k0))
    assert caught, KN.MUTANTS[mutant]


def test_without_numba_the_compiled_path_refuses(monkeypatch):
    monkeypatch.setitem(sys.modules, "numba", None)                  # an import of numba fails
    with pytest.raises(KN.KernelMissing):
        KN.require()
    import types

    monkeypatch.setitem(sys.modules, "numba", types.SimpleNamespace(__version__="0.0.0"))
    with pytest.raises(KN.KernelMissing, match="pinned"):
        KN.require()


def _checks(*argv: str, timeout: int = 900) -> dict:
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    out = subprocess.run([sys.executable, str(CHECKS), *argv], capture_output=True, text=True, timeout=timeout,
                         cwd=str(ROOT), env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("variant,start,horizon,lanes,arm", [
    ("base", 0, 126, 16, "-"), ("race", 0, 126, 16, "-"), ("table", 0, 126, 16, "-"), ("tight", 0, 126, 12, "-"),
    ("paths", 0, 252, 12, "-"), ("base", 5, 126, 12, "twin"), ("base", 5, 126, 12, "missed")])
def test_the_compiled_path_equals_tb_lane_for_lane(variant, start, horizon, lanes, arm):
    r = _checks("compare", variant, str(start), str(horizon), str(lanes), arm, "numba")
    assert r["kernel"] == "numba"
    assert r["diff_lanes"] == 0, (r["diff_by_branch"], r["examples"])
    assert r["branches_fast"] == r["branches_tb"] and r["lane_trades_fast"] == r["lane_trades_tb"] > 0


def test_every_kernel_mutant_is_caught_against_tb():
    r = _checks("kernel_mutants")["differing_lanes"]
    assert r.pop("none") == 0
    assert all(v > 0 for v in r.values()), r

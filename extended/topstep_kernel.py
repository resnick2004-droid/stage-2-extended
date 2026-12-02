"""Q-237 (E-320 (2)): the compiled walk kernel -- numba's compiled form of `extended/topstep_fast.py`'s walk and its
draws, the numpy prototype kept as its reference.

    from extended import topstep_kernel as KN
    KN.require()                                   # refuses (KernelMissing) when numba or llvmlite is missing or
                                                   # not the pinned version: no fallback
    U = KN.uniforms(keys, first, n, twin)          # == topstep_fast._Streams' read, bit for bit
    val, kind = KN.walk(keys, first, n, G, L, s, twin)   # == topstep_fast._walk_streams on the same streams

**The draws** are the declared law's (`three_way_keys.uniforms`, `three_way_fastkeys`): the key's SeedSequence state
(`three_way_fastkeys.seed_state32`, computed in numpy, outside the kernel) is the key of Philox4x64-10, counter zero;
raw output j is word j mod 4 of the block at counter (1 + j // 4, 0, 0, 0); its top 52 bits i give the uniform
(2 i + 1) 2^-53, the twin's (2 (2^52 - 1 - i) + 1) 2^-53. The 64 x 64 -> 128-bit multiply's high word is exact,
`three_way_fastkeys._mulhilo` does it -- here as LLVM's 128-bit multiply, the same exact product
(`_intrinsics`). Counter-based, so a move's second phase reads from output n1 directly.

**The walk** is R-10's stopped walk exactly as `three_way_redraw._walk_lanes` steps it, one lane at a time: up where
u < q, q one half except at the last lattice points (q_top, q_bot, q_both, computed by `three_way_redraw._ends_lanes` in
numpy and passed in, so the kernel does no barrier arithmetic of its own); absorbed at the target on an up step from the
top, at the floor side on a down step from the bottom; the value at the time limit i s.

**Admitted only by its identity** (`tests/test_topstep_kernel.py`): refusing and bit for bit against the numpy
prototype's streams and block walk on the planted corners -- lattice-exact barriers, both ends within one step, the turn
(a residual off the lattice by SNAP) -- with mutants (`make(mutant=...)`: a defect compiled in, each of which the
identity must catch). No draw of its own beyond the declared law; no file, no bar.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

TASK = "Q-237"
#: the versions E-320 (2) pins (pyproject.toml, optional group `fast`): numba and the llvmlite it compiles with
NUMBA_VERSION = "0.68.1"
LLVMLITE_VERSION = "0.50.0"
#: the defects the identity's mutants compile in (0: none, the kernel)
MUTANTS = {0: "none", 1: "nine Philox rounds", 2: "the uniform from 53 bits (>> 11)", 3: "the first block at counter 0",
           4: "the twin ignored", 5: "the plain step's sides swapped (up at u >= 1/2)", 6: "q_top read as q_bot",
           7: "absorbed at the top on a down step", 8: "the second Weyl constant dropped",
           9: "the value at the limit one step short"}


class KernelMissing(RuntimeError):
    """numba is not installed (or not the pinned version): the compiled path refuses; it never falls back."""


def require() -> None:
    try:
        import numba
    except ImportError as e:                                   # pragma: no cover - the refusal itself
        raise KernelMissing("REFUSED (E-320 (2)): the compiled walk needs numba, which is not installed; the "
                            f"numpy prototype is the reference and is not substituted silently ({e})") from None
    if numba.__version__ != NUMBA_VERSION:
        raise KernelMissing(f"REFUSED (E-320 (2)): numba {numba.__version__} is not the pinned {NUMBA_VERSION}")
    try:                                                       # E-323 m-6: the compiler beside it, pinned too
        import llvmlite
    except ImportError as e:                                   # pragma: no cover - the refusal itself
        raise KernelMissing(f"REFUSED (E-320 (2)): llvmlite is not installed ({e})") from None
    if llvmlite.__version__ != LLVMLITE_VERSION:
        raise KernelMissing(f"REFUSED (E-320 (2), E-323 m-6): llvmlite {llvmlite.__version__} is not the pinned "
                            f"{LLVMLITE_VERSION}")


def _admit(what: str) -> None:
    """E-323 B-1: the kernel runs only inside an admitted fast-path call, or under pytest
    (`extended.topstep_audit.admit_kernel`)."""
    from extended import topstep_audit as TA

    TA.admit_kernel(what)


def _intrinsics():
    """The high word of a 64 x 64-bit product as LLVM's 128-bit multiply (zero-extended, multiplied, shifted down 64,
    truncated): exact, as `three_way_fastkeys._mulhilo`'s 32-bit halves are, and one instruction."""
    from llvmlite import ir
    from numba import types
    from numba.extending import intrinsic

    @intrinsic
    def umulhi(typingctx, a, b):
        sig = types.uint64(types.uint64, types.uint64)

        def codegen(context, builder, signature, args):
            i128 = ir.IntType(128)
            p = builder.mul(builder.zext(args[0], i128), builder.zext(args[1], i128))
            return builder.trunc(builder.lshr(p, ir.Constant(i128, 64)), ir.IntType(64))

        return sig, codegen

    return umulhi


_umulhi = None


def make(mutant: int = 0):
    """(uniforms, walk, walk_ib) compiled with `mutant`'s defect (0: none), admitted first (E-323 B-1). Cached a
    process."""
    _admit("make")
    return _make(int(mutant))


@lru_cache(maxsize=None)
def _make(mutant: int = 0):
    require()
    import numba

    global _umulhi
    if _umulhi is None:
        _umulhi = _intrinsics()

    if mutant not in MUTANTS:
        raise ValueError(f"unknown mutant {mutant}")
    U64 = np.uint64
    M32 = U64(0xFFFFFFFF)
    S32 = U64(32)
    M0, M1 = U64(0xD2E7470EE14C6C93), U64(0xCA5A826395121157)
    W0 = U64(0x9E3779B97F4A7C15)
    W1 = U64(0 if mutant == 8 else 0xBB67AE8584CAA73B)
    ROUNDS = 9 if mutant == 1 else 10
    SHIFT = U64(11 if mutant == 2 else 12)
    C0 = 0 if mutant == 3 else 1
    TOP = U64(2 ** 52 - 1)
    HALF = U64(2 ** 51)
    SCALE = 2.0 ** -53
    MUT = int(mutant)

    @numba.njit(inline="always")
    def mulhilo(a, b):
        return _umulhi(a, b), a * b

    @numba.njit(inline="always")
    def block(ctr0, k0, k1, out):
        c0, c1, c2, c3 = ctr0, U64(0), U64(0), U64(0)
        for r in range(ROUNDS):
            if r:
                k0 = k0 + W0
                k1 = k1 + W1
            hi0, lo0 = mulhilo(c0, M0)
            hi1, lo1 = mulhilo(c2, M1)
            c0, c1, c2, c3 = hi1 ^ c1 ^ k0, lo1, hi0 ^ c3 ^ k1, lo0
        out[0], out[1], out[2], out[3] = c0, c1, c2, c3

    @numba.njit(inline="always")
    def to_u(raw, twin):
        i = raw >> SHIFT
        if twin and MUT != 4:
            i = TOP - i
        return (np.float64(np.int64(i)) * 2.0 + 1.0) * SCALE      # i < 2^52: exact through int64

    @numba.njit
    def uniforms(keys, first, n, twin):
        m = keys.shape[0]
        out = np.empty((m, n), np.float64)
        buf = np.empty(4, np.uint64)
        for r in range(m):
            k0, k1 = keys[r, 0], keys[r, 1]
            b_now = -1
            for t in range(n):
                j = first + t
                b = j // 4
                if b != b_now:
                    block(U64(b + C0), k0, k1, buf)
                    b_now = b
                out[r, t] = to_u(buf[j % 4], twin)
        return out

    @numba.njit(inline="always")
    def step(ib, i, top_i, bot_i, qt_r, qb_r, qbb_r):
        """One step of `RD._walk_lanes` from lattice index i on the draw's 52-bit integer ib: (the new i, the kind:
        1 target, -1 floor side, 0 still walking)."""
        top = i == top_i
        bot = i == bot_i
        if not (top or bot):
            # u = (2 ib + 1) 2^-53 < 1/2 exactly when ib < 2^51: the plain step reads the integer
            up = (ib >= HALF) if MUT == 5 else (ib < HALF)
        else:
            u = (np.float64(np.int64(ib)) * 2.0 + 1.0) * SCALE
            if top and bot:
                q = qbb_r
            elif top:
                q = qb_r if MUT == 6 else qt_r
            else:
                q = qb_r
            up = u < q
        if up and top:
            return i, 1
        if MUT == 7 and top and not bot and not up:
            return i, 1
        if (not up) and bot:
            return i, -1
        return (i + 1 if up else i - 1), 0

    @numba.njit(inline="always")
    def value(kd, i, G_r, L_r, s):
        if kd == -1:
            return -L_r
        if kd == 1:
            return G_r
        return np.float64(i - 1 if MUT == 9 else i) * s

    @numba.njit
    def walk(keys, first, n, u_, d, qt, qb, qbb, G, L, s, twin):
        m = keys.shape[0]
        val = np.empty(m, np.float64)
        kind = np.zeros(m, np.int64)
        used = 0
        buf = np.empty(4, np.uint64)
        for r in range(m):
            k0, k1 = keys[r, 0], keys[r, 1]
            b_now = -1
            i = 0
            kd = 0
            for t in range(n):
                j = first + t
                b = j // 4
                if b != b_now:
                    block(U64(b + C0), k0, k1, buf)
                    b_now = b
                ib = buf[j % 4] >> SHIFT
                if twin and MUT != 4:
                    ib = TOP - ib
                used += 1
                i, kd = step(ib, i, u_[r], -d[r], qt[r], qb[r], qbb[r])
                if kd != 0:
                    break
            kind[r] = kd
            val[r] = value(kd, i, G[r], L[r], s)
        return val, kind, used

    @numba.njit
    def walk_ib(IB, u_, d, qt, qb, qbb, G, L, s):
        """The same steps on given draws (IB: one row a lane, one 52-bit integer a step): the identity's planted corners
        reach the compiled step through it."""
        m, n = IB.shape
        val = np.empty(m, np.float64)
        kind = np.zeros(m, np.int64)
        for r in range(m):
            i = 0
            kd = 0
            for t in range(n):
                i, kd = step(IB[r, t], i, u_[r], -d[r], qt[r], qb[r], qbb[r])
                if kd != 0:
                    break
            kind[r] = kd
            val[r] = value(kd, i, G[r], L[r], s)
        return val, kind

    return uniforms, walk, walk_ib


def uniforms(keys: np.ndarray, first: int, n: int, twin: bool, mutant: int = 0) -> np.ndarray:
    """The declared uniforms first .. first + n - 1 of every key row (`keys`: n x 2 uint64, the Philox keys)."""
    _admit("uniforms")
    return _make(int(mutant))[0](np.ascontiguousarray(keys, np.uint64), int(first), int(n), bool(twin))


def walk(keys: np.ndarray, first: int, n: int, G, L, s: float, twin: bool, mutant: int = 0):
    """R-10's walk of every key row on its uniforms from output `first`: (values in ticks, kinds 1 / -1 / 0, the
    uniforms read)."""
    from extended import three_way_redraw as RD

    _admit("walk")
    keys = np.ascontiguousarray(keys, np.uint64)
    m = keys.shape[0]
    G, L, u_, d, qt, qb, qbb = RD._ends_lanes(G, L, float(s), m)
    return _make(int(mutant))[1](keys, int(first), int(n), np.ascontiguousarray(u_, np.int64),
                           np.ascontiguousarray(d, np.int64), np.ascontiguousarray(qt, float),
                           np.ascontiguousarray(qb, float), np.ascontiguousarray(qbb, float),
                           np.ascontiguousarray(G, float), np.ascontiguousarray(L, float), float(s), bool(twin))


def walk_ib(IB: np.ndarray, G, L, s: float, mutant: int = 0):
    """The compiled step on given 52-bit draws (the identity's planted corners only)."""
    from extended import three_way_redraw as RD

    _admit("walk_ib")
    IB = np.ascontiguousarray(IB, np.uint64)
    G, L, u_, d, qt, qb, qbb = RD._ends_lanes(G, L, float(s), IB.shape[0])
    return _make(int(mutant))[2](IB, np.ascontiguousarray(u_, np.int64), np.ascontiguousarray(d, np.int64),
                           np.ascontiguousarray(qt, float), np.ascontiguousarray(qb, float),
                           np.ascontiguousarray(qbb, float), np.ascontiguousarray(G, float),
                           np.ascontiguousarray(L, float), float(s))


__all__ = ["TASK", "NUMBA_VERSION", "LLVMLITE_VERSION", "MUTANTS", "KernelMissing", "require", "make", "uniforms", "walk", "walk_ib"]

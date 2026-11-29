"""H3-D's seed uses and sizes (Q-235; the red team's B-7 on the draft, E-313's ruling that H3's frozen
`extended/three_way_seeds.py` is never edited).

H3-D draws only H3's deciding roles (`h3d_histories`, `h3d_coins`, `h3d2_history_null`, `h3d3_plants`) in H3's parts
D1, D2 and D3, and H3-A's roles for the items deferred to it (A3 in part A3; A1's stress in part A1). The seeds, the
roles, the part ids and the key kinds are `three_way_seeds`' and are imported unchanged: `seed(role)` is
`three_way_seeds.issue(role)`, and every key is still built by `three_way_keys.seed_key`, which applies
`three_way_seeds.check_use` (each role's kinds and parts). **This module adds no seed, no role and no part id.** It
narrows each role's use further: every H3-D draw belongs to exactly one declared **use** -- a role, a key kind, a part
and a half-open range for each field it fixes -- and the uses of one (role, kind, part) never overlap, so no two of
H3-D's streams share a key. H3-D's runner calls `check` on every key's fields before any draw (a build item of the
draft's section 17), on top of `three_way_seeds.check_use`.

Nothing here draws, reads a bar or reads an outcome. The sizes are the draft's section 7 and Appendix A declarations
(`prereg/DRAFT_H3_three_way_deciding.md`), held equal to it by `tests/test_h3d_draft.py`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from extended import three_way_h3a as H
from extended import three_way_keys as K
from extended import three_way_seeds as S
from extended import wave42

# ----------------------------------------------------------------------------- the sizes (the draft's section 7)
#: J, the deciding test's seeds: W42-R1's, pinned at E-283 before H4 was read
J: int = wave42.TEST_SEEDS
#: D1's seed-set size for the size counts (the pinned note's 2.6 item 2; H3-A's precedent)
J_PRIME: int = H.J_PRIME
#: the two history classes, in their index order inside every part
CLASSES: tuple[str, ...] = ("S1", "S2")

D1_R_CLASS = 10          # D1's histories a class
D1_M = 4000              # D1's seeds a history: floor(D1_M / J') antithetic and floor(D1_M / 2 / J') disjoint tests
D1_N_MIN = 200           # the floor on every pooled count's n (B-3)
D1_PROBE_R = 2           # the D-probe's histories, in D1 after D1's own (costs only, no outcome column)

D2_R_CLASS = 100         # D2's histories a class
D2_M = 500               # D2's seeds a history (the shortcut's pool)
D2_SHORTCUT = 5          # D2's first histories of each class run in full at J (the shortcut's error)

D3_R_CLASS = 10          # D3's histories a class
D3_REPS = 20             # D3's seed sets of J a history (M = D3_REPS x J)
D3_N_MIN = 200           # the floor on every deciding rate's draws (B-2)
FULLJ_R = 5              # the full-J check's histories (S1 fitted)
FULLJ_REPS = 20          # its seed sets of J a history
FULLJ_N_MIN = 100        # the floor on its draws
P3_POOL_SETS = 100       # P3's pool: a hundred times J seeds a history (the pinned note's 4.2)
PIPE_R = 200             # the whole-pipeline simulation's worlds (S2), one pipeline replicate a world
PIPE_N_MIN = 200         # the floor on its draws
D_MEAN_BLOCK = 252       # S2's mean block in sessions (h*, the pinned note's 2.6)

#: D3's grid, in multiples of delta* (beside; the deciding rate is at delta* itself, B-2), with the size control at 0
SIZE_MULTIPLES: tuple[float, ...] = (0.0, 0.5, 0.75, 1.0, 1.5, 2.0)
#: the lax control's level factor (B-3): a normal interval at this multiple of each feasible level
LAX_FACTOR = 10.0


# ----------------------------------------------------------------------------- the history index layout
def _span(lo: int, n: int) -> tuple[int, int]:
    return (lo, lo + n)


D1_HIST = {"S1": _span(0, D1_R_CLASS), "S2": _span(D1_R_CLASS, D1_R_CLASS)}
D1_PROBE = _span(2 * D1_R_CLASS, D1_PROBE_R)
D2_HIST = {"S1": _span(0, D2_R_CLASS), "S2": _span(D2_R_CLASS, D2_R_CLASS)}
D3_HIST = {"S1": _span(0, D3_R_CLASS), "S2": _span(D3_R_CLASS, D3_R_CLASS)}
FULLJ_HIST = _span(2 * D3_R_CLASS, FULLJ_R)
#: P3's pool coins: the pool of D3 history r (or full-J history) is keyed at coin history word P3_POOL_BASE + r, so it
#: shares its history's schedule (drawn at r) and none of its coin keys; one pool for every bisection step
P3_POOL_BASE = FULLJ_HIST[1]
P3_POOL_HIST = _span(P3_POOL_BASE, FULLJ_HIST[1])
PIPE_HIST = _span(P3_POOL_HIST[1], PIPE_R)

#: D3's seed indices: every arm paired on [0, D3_REPS J); E-015's equal design on the next D3_REPS J
D3_ARM_SEEDS = (0, D3_REPS * J)
D3_E015_SEEDS = (D3_REPS * J, 2 * D3_REPS * J)
P3_POOL_SEEDS = (0, P3_POOL_SETS * J)
#: D3's plant ids: 0 is the smaller-J key's alone; P4's regime sign of a history is plant 1
SMALLER_J_PLANT = 0
P4_SIGN_PLANT = 1


class H3DSeedRefused(RuntimeError):
    """A key outside every declared H3-D use, or two declared uses that overlap."""


@dataclass(frozen=True)
class Use:
    """One H3-D stream: a role, a key kind, a part, and half-open ranges [lo, hi) for the fields it fixes."""

    name: str
    role: str
    kind: str
    part: str
    ranges: Mapping[str, tuple[int, int]] = field(default_factory=dict)

    def holds(self, fields: Mapping[str, object]) -> bool:
        for f, (lo, hi) in self.ranges.items():
            if f not in fields:
                return False
            v = fields[f]
            vals = set(int(x) for x in v) if isinstance(v, (set, frozenset, list, tuple)) else {int(v)}
            if not vals or min(vals) < lo or max(vals) >= hi:
                return False
        return True


def _u(name: str, role: str, kind: str, part: str, **ranges: tuple[int, int]) -> Use:
    return Use(name, role, kind, part, dict(ranges))


_HIST_KINDS = ("history",)
_COIN_KINDS = ("coin", "enforce")


def _uses() -> tuple[Use, ...]:
    out: list[Use] = []
    for c in CLASSES:
        out.append(_u(f"D1 {c} histories", "h3d_histories", "history", "D1", history=D1_HIST[c]))
        for k in _COIN_KINDS:
            out.append(_u(f"D1 {c} {k}", "h3d_coins", k, "D1", history=D1_HIST[c], seed_index=(0, D1_M)))
        out.append(_u(f"D2 {c} histories", "h3d_histories", "history", "D2", history=D2_HIST[c]))
        for k in _COIN_KINDS:
            out.append(_u(f"D2 {c} {k}", "h3d2_history_null", k, "D2", history=D2_HIST[c]))
        out.append(_u(f"D3 {c} histories", "h3d_histories", "history", "D3", history=D3_HIST[c]))
        for k in _COIN_KINDS:
            out.append(_u(f"D3 {c} arms {k}", "h3d_coins", k, "D3", history=D3_HIST[c], seed_index=D3_ARM_SEEDS))
            out.append(_u(f"D3 {c} E-015 {k}", "h3d_coins", k, "D3", history=D3_HIST[c],
                          seed_index=D3_E015_SEEDS))
    out.append(_u("D2 S2 mirror", "h3d2_history_null", "symmetry", "D2", history=D2_HIST["S2"]))
    out.append(_u("D-probe histories", "h3d_histories", "history", "D1", history=D1_PROBE))
    for k in _COIN_KINDS:
        out.append(_u(f"D-probe {k}", "h3d_coins", k, "D1", history=D1_PROBE, seed_index=(0, D1_M)))
    out.append(_u("full-J histories", "h3d_histories", "history", "D3", history=FULLJ_HIST))
    for k in _COIN_KINDS:
        out.append(_u(f"full-J {k}", "h3d_coins", k, "D3", history=FULLJ_HIST, seed_index=(0, FULLJ_REPS * J)))
        out.append(_u(f"P3 pool {k}", "h3d_coins", k, "D3", history=P3_POOL_HIST, seed_index=P3_POOL_SEEDS))
    out.append(_u("pipeline histories", "h3d_histories", "history", "D3", history=PIPE_HIST))
    for k in _COIN_KINDS:
        out.append(_u(f"pipeline {k}", "h3d_coins", k, "D3", history=PIPE_HIST))
    out.append(_u("P4 regime signs", "h3d3_plants", "plant", "D3", history=(0, FULLJ_HIST[1]),
                  plant=(P4_SIGN_PLANT, P4_SIGN_PLANT + 1), replicate=(0, 1)))
    out.append(_u("smaller-J (H3-D)", "h3d3_plants", "plant", "D3", history=(0, 1),
                  plant=(SMALLER_J_PLANT, SMALLER_J_PLANT + 1), replicate=(0, 1)))
    # H3-A's deferred items, under H3-A's roles and parts (E-295 (b), (c))
    a3 = (0, H.A3_HISTORIES)
    out.append(_u("A3 histories", "h3a3_history_null", "history", "A3", history=a3))
    out.append(_u("A3 stream swaps", "h3a3_history_null", "symmetry", "A3", history=a3))
    for k in _COIN_KINDS:
        out.append(_u(f"A3 {k}", "h3a3_history_null", k, "A3", history=a3))
    out.append(_u("stress history", "h3a_histories", "history", "A1", history=(0, 1)))
    for k in _COIN_KINDS:
        out.append(_u(f"stress {k}", "h3a_coins", k, "A1", history=(0, 1), seed_index=(0, H.SEEDS)))
    return tuple(out)


def overlap(a: Use, b: Use) -> bool:
    """Two uses of one (role, kind, part) share a key when every field both fix overlaps, and a field one leaves open
    is open (so a use that fixes fewer fields overlaps wherever the other's ranges do)."""
    if (a.role, a.kind, a.part) != (b.role, b.kind, b.part):
        return False
    for f in set(a.ranges) & set(b.ranges):
        (alo, ahi), (blo, bhi) = a.ranges[f], b.ranges[f]
        if ahi <= blo or bhi <= alo:
            return False
    return True


def validate(uses: tuple[Use, ...]) -> tuple[Use, ...]:
    """Refused when a use's role, kind or part is outside `three_way_seeds.ROLE_USE`, a range is empty, a field is
    not its kind's, or two uses overlap."""
    names = [u.name for u in uses]
    if len(set(names)) != len(names):
        raise H3DSeedRefused("REFUSED: a use named twice")
    for u in uses:
        if u.role not in S.ROLES or S.ROLE_USE.get(u.role) is None:
            raise H3DSeedRefused(f"REFUSED: {u.name}: {u.role!r} is no drawing role of H3's block")
        kinds, parts = S.ROLE_USE[u.role]
        if u.kind not in kinds or u.part not in parts:
            raise H3DSeedRefused(f"REFUSED: {u.name}: {u.role} draws {sorted(kinds)} in {sorted(parts)}")
        fields = K.KEY_KINDS[u.kind][1]
        for f, (lo, hi) in u.ranges.items():
            if f not in fields or f == "part" or not 0 <= lo < hi:
                raise H3DSeedRefused(f"REFUSED: {u.name}: the range {f} = [{lo}, {hi}) is not a field range")
    for i, a in enumerate(uses):
        for b in uses[i + 1:]:
            if overlap(a, b):
                raise H3DSeedRefused(f"REFUSED: the uses {a.name!r} and {b.name!r} share keys")
    return uses


USES: tuple[Use, ...] = validate(_uses())
#: the roles H3-D draws, and the parts, all `three_way_seeds`' own
ROLES_USED: frozenset[str] = frozenset(u.role for u in USES)
PARTS_USED: frozenset[str] = frozenset(u.part for u in USES)


def seed(role: str) -> S.RoleSeed:
    """The role's seed, issued by `three_way_seeds.issue` unchanged; refused for a role H3-D does not draw."""
    if role not in ROLES_USED:
        raise H3DSeedRefused(f"REFUSED: H3-D draws no {role!r} key")
    return S.issue(role)


def check(role: str, kind: str, part: str, fields: Mapping[str, object]) -> Use:
    """The one declared use a key (or a key matrix's field values) belongs to; refused otherwise. Called by H3-D's
    runner on every key before any draw, beside `three_way_seeds.check_use`."""
    hits = [u for u in USES if (u.role, u.kind, u.part) == (role, kind, part) and u.holds(fields)]
    if len(hits) != 1:
        raise H3DSeedRefused(f"REFUSED: a {role} {kind} key in {part} at {dict(fields)} lies in "
                             f"{'no' if not hits else 'more than one'} declared H3-D use")
    return hits[0]


__all__ = ["J", "J_PRIME", "CLASSES", "USES", "Use", "H3DSeedRefused", "check", "seed", "validate", "overlap",
           "ROLES_USED", "PARTS_USED", "SIZE_MULTIPLES", "LAX_FACTOR", "D_MEAN_BLOCK"]

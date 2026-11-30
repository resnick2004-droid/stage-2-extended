"""H3-D's seed uses and sizes (Q-235; the red team's B-7, N-1 and N-4 on the draft; E-313's ruling that H3's frozen
`extended/three_way_seeds.py` is never edited; E-316 (4): Topstep's H3-D draws in H3's D parts, "keys of its own").

H3-D draws only H3's deciding roles (`h3d_histories`, `h3d_coins`, `h3d2_history_null`, `h3d3_plants`) in H3's parts
D1, D2 and D3, and H3-A's roles for the items deferred to it (A3 in part A3; A1's stress in part A1). The seeds, the
roles, the part ids and the key kinds are `three_way_seeds`' and are imported unchanged: `seed(role)` is
`three_way_seeds.issue(role)`, and every key is still built by `three_way_keys.seed_key`, which applies
`three_way_seeds.check_use` (each role's kinds and parts). **This module adds no seed, no role and no part id.** It
narrows each role's use further: every H3-D draw belongs to exactly one declared **use** -- a stream's name, a role, a
key kind, a part and a half-open range for each field it fixes -- and the uses of one (role, kind, part) never overlap
(`validate`, refused at import). **Each use is one stream** (N-4): H3-D's runner names the stream it draws for, and
`check(stream, ...)` refuses a key outside that stream's own use -- so a key that lies in another stream's range is
refused even though it lies in a declared use.

Nothing here draws, reads a bar or reads an outcome. The sizes are the draft's section 7 and Appendix A declarations
(`prereg/DRAFT_H3_three_way_deciding.md`), held equal to it by `tests/test_h3d_draft.py`.
"""
from __future__ import annotations

import importlib
import importlib.util
from dataclasses import dataclass, field
from typing import Iterable, Mapping

from extended import h3d_rules as RU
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

D1_R_CLASS = 10          # D1's histories a class (pooled: valid by stochastic dominance, E-316 (3)(b))
D1_M = 4000              # D1's seeds a history: floor(D1_M / J') antithetic and floor(D1_M / 2 / J') disjoint tests
D1_N_MIN = 200           # the floor on every pooled count's n (B-3)
D1_PROBE_R = 2           # the D-probe's histories, in D1 after D1's own (costs only, no outcome column)

D2_R_CLASS = 100         # D2's histories a class
D2_M = 500               # D2's seeds a history (the shortcut's pool)
D2_SHORTCUT = 5          # D2's first histories of each class run in full at J (the shortcut's error)

#: D3's histories a class: **the history is the replicate** (N-2, E-316 (3)(b)); **a searched size** (E-316 (3)(f), as
#: amended): the least size at which all the gate's power lines pass together with probability at least 0.8 when every
#: line's true power is pi* + 0.03 (`h3d_rules.least_histories`, exact arithmetic from declared constants), never below
#: the floor; the fallback size at margin 0.05 by the same rule, read only when the D-probe prices the first beyond the
#: budget (then each class's first D3_R_CLASS_FALLBACK histories of its range are read)
D3_N_MIN = RU.SIZE_FLOOR  # the floor on every deciding rate's histories (text 3's 200, kept)
D3_R_CLASS = RU.least_histories()
D3_R_CLASS_FALLBACK = RU.least_histories(margin=RU.SIZE_MARGIN_FALLBACK)
#: D3's declared machine-time budget at two workers, the lead's (E-316 (3)(f)): the 0.03 size priced above it falls to
#: the 0.05 size, by price alone; that one priced above it is reported, and the lead rules under a new row before D3
#: runs; the size rule is never loosened to fit
D3_BUDGET_HOURS = 96
FULLJ_R = 100            # the full-J check's histories (S1 fitted), one seed set of J each
FULLJ_N_MIN = 100        # the floor on its histories
P3_POOL_SETS = 100       # P3's pool: a hundred times J seeds a history (the pinned note's 4.2)
PIPE_N_MIN = RU.SIZE_FLOOR  # the floor on the pipeline's worlds
PIPE_R = D3_R_CLASS      # the pipeline's worlds (S2): one of the gate's power lines, sized by the joint rule with them
D_MEAN_BLOCK = 252       # S2's mean block in sessions (h*, the pinned note's 2.6)
#: the pipeline's search-stage seed index of cell c at F-13's index i is c * PIPE_STRIDE + i (N-1); F-13's indices
#: must lie below PIPE_STRIDE and its cells below PIPE_CELLS_MAX, else the runner refuses (R-8)
PIPE_STRIDE = 128
PIPE_CELLS_MAX = 2 ** 14
#: the reduced form's switch (n-9): taken when the D-probe projects the journey form above this many hours of the
#: machine at two workers
PIPE_JOURNEY_MAX_HOURS = 48
#: the reduced form's normal draws a world (each a plant key's replicate)
PIPE_NORMAL_DRAWS_MAX = 2 ** 24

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
D2_SHORT = {c: _span(D2_HIST[c][0], D2_SHORTCUT) for c in CLASSES}
D3_HIST = {"S1": _span(0, D3_R_CLASS), "S2": _span(D3_R_CLASS, D3_R_CLASS)}
FULLJ_HIST = _span(2 * D3_R_CLASS, FULLJ_R)
#: P3's pool coins: the pool of D3 or full-J history r is keyed at coin history word P3_POOL_BASE + r, so it shares
#: history r's schedule (drawn at r) and none of its coin keys; one pool for every bisection step
P3_POOL_BASE = FULLJ_HIST[1]
P3_POOL_HIST = _span(P3_POOL_BASE, FULLJ_HIST[1])
#: the pipeline's worlds (N-1): each world w has two histories at distinct history words -- its search-shaped one at
#: PIPE_SEARCH_HIST[0] + w and its held-out-shaped one at PIPE_HELD_HIST[0] + w -- each drawn from its own key, so
#: neither is a prefix of the other
PIPE_SEARCH_HIST = _span(P3_POOL_HIST[1], PIPE_R)
PIPE_HELD_HIST = _span(PIPE_SEARCH_HIST[1], PIPE_R)

#: D3's seed indices (one seed set of J a history): every arm paired on [0, J); E-015's equal design on [J, 2 J)
D3_ARM_SEEDS = (0, J)
D3_E015_SEEDS = (J, 2 * J)
P3_POOL_SEEDS = (0, P3_POOL_SETS * J)
D2_POOL_SEEDS = (0, D2_M)
D2_FULLJ_SEEDS = (D2_M, D2_M + J)
#: the pipeline's coins: the search stages at [0, PIPE_CELLS_MAX * PIPE_STRIDE) on the search-shaped history's word;
#: the held-out pass line at a disjoint range on the held-out-shaped history's word
PIPE_SEARCH_INDICES = (0, PIPE_CELLS_MAX * PIPE_STRIDE)
PIPE_PASS_INDICES = (PIPE_SEARCH_INDICES[1], PIPE_SEARCH_INDICES[1] + J)
#: D3's plant ids: 0 the smaller-J key's alone; 1 P4's regime sign of a history; 2 the pipeline's reduced-form draws
SMALLER_J_PLANT = 0
P4_SIGN_PLANT = 1
PIPE_NORMAL_PLANT = 2


class H3DSeedRefused(RuntimeError):
    """A key outside its stream's declared use, two declared uses that overlap, or a seed shared with F-13's block."""


@dataclass(frozen=True)
class Use:
    """One H3-D stream: its name, a role, a key kind, a part, and half-open ranges [lo, hi) for the fields it fixes."""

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


_COIN_KINDS = ("coin", "enforce")


def _uses() -> tuple[Use, ...]:
    out: list[Use] = []
    for c in CLASSES:
        out.append(_u(f"D1 {c} histories", "h3d_histories", "history", "D1", history=D1_HIST[c]))
        for k in _COIN_KINDS:
            out.append(_u(f"D1 {c} {k}", "h3d_coins", k, "D1", history=D1_HIST[c], seed_index=(0, D1_M)))
        out.append(_u(f"D2 {c} histories", "h3d_histories", "history", "D2", history=D2_HIST[c]))
        for k in _COIN_KINDS:
            out.append(_u(f"D2 {c} pool {k}", "h3d2_history_null", k, "D2", history=D2_HIST[c],
                          seed_index=D2_POOL_SEEDS))
            out.append(_u(f"D2 {c} full-J {k}", "h3d2_history_null", k, "D2", history=D2_SHORT[c],
                          seed_index=D2_FULLJ_SEEDS))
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
        out.append(_u(f"full-J {k}", "h3d_coins", k, "D3", history=FULLJ_HIST, seed_index=(0, J)))
        out.append(_u(f"P3 pool {k}", "h3d_coins", k, "D3", history=P3_POOL_HIST, seed_index=P3_POOL_SEEDS))
    out.append(_u("pipeline search histories", "h3d_histories", "history", "D3", history=PIPE_SEARCH_HIST))
    out.append(_u("pipeline held-out histories", "h3d_histories", "history", "D3", history=PIPE_HELD_HIST))
    for k in _COIN_KINDS:
        out.append(_u(f"pipeline search {k}", "h3d_coins", k, "D3", history=PIPE_SEARCH_HIST,
                      seed_index=PIPE_SEARCH_INDICES))
        out.append(_u(f"pipeline pass line {k}", "h3d_coins", k, "D3", history=PIPE_HELD_HIST,
                      seed_index=PIPE_PASS_INDICES))
    out.append(_u("P4 regime signs", "h3d3_plants", "plant", "D3", history=(0, FULLJ_HIST[1]),
                  plant=(P4_SIGN_PLANT, P4_SIGN_PLANT + 1), replicate=(0, 1)))
    out.append(_u("smaller-J (H3-D)", "h3d3_plants", "plant", "D3", history=(0, 1),
                  plant=(SMALLER_J_PLANT, SMALLER_J_PLANT + 1), replicate=(0, 1)))
    out.append(_u("pipeline reduced-form normals", "h3d3_plants", "plant", "D3", history=PIPE_SEARCH_HIST,
                  plant=(PIPE_NORMAL_PLANT, PIPE_NORMAL_PLANT + 1), replicate=(0, PIPE_NORMAL_DRAWS_MAX)))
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
    """Refused when a stream is named twice, a use's role, kind or part is outside `three_way_seeds.ROLE_USE`, a
    range is empty or out of a key word's range, a field is not its kind's, or two uses overlap."""
    names = [u.name for u in uses]
    if len(set(names)) != len(names):
        raise H3DSeedRefused("REFUSED: a stream named twice")
    for u in uses:
        if u.role not in S.ROLES or S.ROLE_USE.get(u.role) is None:
            raise H3DSeedRefused(f"REFUSED: {u.name}: {u.role!r} is no drawing role of H3's block")
        kinds, parts = S.ROLE_USE[u.role]
        if u.kind not in kinds or u.part not in parts:
            raise H3DSeedRefused(f"REFUSED: {u.name}: {u.role} draws {sorted(kinds)} in {sorted(parts)}")
        fields = K.KEY_KINDS[u.kind][1]
        for f, (lo, hi) in u.ranges.items():
            if f not in fields or f == "part" or not 0 <= lo < hi <= K.WORD:
                raise H3DSeedRefused(f"REFUSED: {u.name}: the range {f} = [{lo}, {hi}) is not a field range")
    for i, a in enumerate(uses):
        for b in uses[i + 1:]:
            if overlap(a, b):
                raise H3DSeedRefused(f"REFUSED: the uses {a.name!r} and {b.name!r} share keys")
    return uses


USES: tuple[Use, ...] = validate(_uses())
STREAMS: dict[str, Use] = {u.name: u for u in USES}
#: the roles H3-D draws, and the parts, all `three_way_seeds`' own
ROLES_USED: frozenset[str] = frozenset(u.role for u in USES)
PARTS_USED: frozenset[str] = frozenset(u.part for u in USES)


def seed(role: str) -> S.RoleSeed:
    """The role's seed, issued by `three_way_seeds.issue` unchanged; refused for a role H3-D does not draw."""
    if role not in ROLES_USED:
        raise H3DSeedRefused(f"REFUSED: H3-D draws no {role!r} key")
    return S.issue(role)


def check(stream: str, role: str, kind: str, part: str, fields: Mapping[str, object]) -> Use:
    """The named stream's use, when a key (or a key matrix's field values) of that role, kind and part lies inside
    it; refused otherwise -- an unknown stream, another role, kind or part, or fields outside the stream's own ranges
    (inside another stream's or none). Called by H3-D's runner on every key before any draw, beside
    `three_way_seeds.check_use` (N-4)."""
    u = STREAMS.get(stream)
    if u is None:
        raise H3DSeedRefused(f"REFUSED: {stream!r} is no declared H3-D stream")
    if (u.role, u.kind, u.part) != (role, kind, part) or not u.holds(fields):
        other = [v.name for v in USES if (v.role, v.kind, v.part) == (role, kind, part) and v.holds(fields)]
        raise H3DSeedRefused(f"REFUSED: a {role} {kind} key in {part} at {dict(fields)} is outside the stream "
                             f"{stream!r}" + (f" (it lies in {other[0]!r})" if other else ""))
    return u


def block_collisions(block: Iterable[int]) -> list[int]:
    """The seeds of `block` that H3's or H4's block holds (n-7): F-13's `survey_seeds.BLOCK` must share none."""
    return sorted(int(s) for s in block if int(s) in S.BLOCK or int(s) in S.H4_BLOCK)


def refuse_unless_f13_disjoint(module: str = "extended.survey_seeds") -> None:
    """The runner's refusal (n-7): F-13's seed module must exist (H3-D runs after F-13's pin) and its `BLOCK` share
    no seed with H3's or H4's."""
    if importlib.util.find_spec(module) is None:
        raise H3DSeedRefused(f"REFUSED: {module} (F-13's seed block) is absent; H3-D runs only after F-13's pin")
    hit = block_collisions(getattr(importlib.import_module(module), "BLOCK"))
    if hit:
        raise H3DSeedRefused(f"REFUSED: F-13's block shares the seeds {hit} with H3's or H4's")


__all__ = ["J", "J_PRIME", "CLASSES", "USES", "STREAMS", "Use", "H3DSeedRefused", "check", "seed", "validate",
           "overlap", "ROLES_USED", "PARTS_USED", "SIZE_MULTIPLES", "LAX_FACTOR", "D_MEAN_BLOCK",
           "block_collisions", "refuse_unless_f13_disjoint"]

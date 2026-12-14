"""Q-297b item 11 (E-413; the combined survey's draft, `prereg/DRAFT_F-XX_combined_survey.md`, section 12 and the
head's item 11): **this family's seed module** -- section 12's block registered under roles and part ids of its own,
as `extended/survey_seeds.py` registers F-13's (E-313 (1)), the guard test's declared uses extended to it in the same
commit (`tests/test_combined_survey_draft.py`'s `DERIVED_USES`).

**No literal of the block is written here** (the brief's out-of-scope line; F-15's form, where the block is read from
the pinned text, `ts_screen.seed_block`): the block is built by the house's arithmetic form -- the dated prefix times
ten plus the role's place in section 12's table -- exactly as the guard builds it, and `section_12_rows` reads section
12's ten rows from the declaration's text so a test holds the two equal row for row. The guard's fold finds the
construction here and in the guard only (`DERIVED_USES`).

**Section 12's roles, one each, in its order** (`ROLES`; every role a status, `STATUS`):

| place | role | section 12 | drawn |
|---|---|---|---|
| 0 | `combined_tests` | the unit tests of this family's build, synthetic only | keys of every kind, part CS-T |
| 1 | `combined_grid` | `SEED-0`: the grid, enumerated in its declared order | nothing (no space-filling sample) |
| 2 | `combined_coins` | `SEED-1`: the coin field on the search years, every design, probe and baseline | coin and enforce keys, part CS-C |
| 3 | `combined_surrogate` | `SEED-2`: the surrogate and the rounds | nothing (none run) |
| 4 | `combined_plateau` | `SEED-3`: the plateau's ledger seed | no key (the ledger's seed only; the grid steps S3 by rule) |
| 5 | `combined_heldout` | `SEED-4`: proposed to F-HT's declaration | nothing here |
| 6 | `combined_reserved_5` | `SEED-5`: reserved (the gate's declaration takes a fresh block, section 9) | nothing |
| 7 | `combined_identity` | the real-bar identities and heavy checks before the first screen read | coin and enforce keys, part CS-I |
| 8 | `combined_reserved_8` | reserved (Q-297a drew under F-13's pilot role instead) | nothing |
| 9 | `combined_spare_9` | spare | nothing |

A role drawn by nothing is never issued (`issue` refuses it): no code path can read its seed. **The coin role's seed
indices** are section 6's sizes and section 12's `SEED-1` row: **0 to 15** the deciding size and the pre-gate baseline
reading (keyed identically, section 9; F2's probes read these too, section 6), **16 to 79** the re-read (its first
16, **16 to 31**, the plateau's), **80 to 95** the screen -- three disjoint ranges (`INDEX_RANGES`, `plateau_range`).

**The guard** (`survey_seeds`' form, H3's role derivation imported unchanged): a seed of this block enters a key only
as a `CombinedSeed`, which only `issue` makes, through `seed_key` -- its provenance and its role's kinds and parts
checked, then `three_way_keys.seed_key` builds the key. The race's coin keys are built by `three_way_keys` itself
from a seed this module issued, so the reading call checks that seed's role and part with `check_use` before any
draw (`survey_reading.World.coin`). **Disjoint** (`collisions`): no role name, seed or part id of this module is one of
`three_way_seeds`' (H3's and H4's) or `survey_seeds`' (F-13's); a planted collision refuses. Pure Python, numpy-free.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

from extended import survey_seeds as SVS
from extended import three_way_keys as K
from extended import three_way_seeds as H3S

ProvenanceRefused = H3S.ProvenanceRefused

TASK = "Q-297b"
ROOT = Path(__file__).resolve().parent.parent
#: the declaration whose section 12 this module registers (renamed at the pin; `section_12_rows` reads either)
DECLARATION_REL = "prereg/DRAFT_F-XX_combined_survey.md"

#: the block, by the house's arithmetic (the guard's own form): the dated prefix, then ten consecutive seeds
_BLOCK_PREFIX = 2026 * 1000 + 370
_BLOCK_VALUES = tuple(_BLOCK_PREFIX * 10 + place for place in range(10))
#: section 12's roles in its table's order (each its place in the block)
ROLE_ORDER: tuple[str, ...] = ("combined_tests", "combined_grid", "combined_coins", "combined_surrogate",
                               "combined_plateau", "combined_heldout", "combined_reserved_5", "combined_identity",
                               "combined_reserved_8", "combined_spare_9")
ROLES: dict[str, int] = dict(zip(ROLE_ORDER, _BLOCK_VALUES))
BLOCK = frozenset(ROLES.values())
#: each role's status: what draws it (a status beginning `drawn by nothing` is never issued)
STATUS: dict[str, str] = {
    "combined_tests": "tests: the unit tests of this family's build, synthetic only",
    "combined_grid": "drawn by nothing: SEED-0, the grid enumerated in its declared order (no space-filling sample)",
    "combined_coins": "reading: SEED-1, the coin field on the search years, every design, probe and baseline alike",
    "combined_surrogate": "drawn by nothing: SEED-2, the surrogate and the rounds (none run)",
    "combined_plateau": "ledger: SEED-3, the plateau's ledger seed; no key drawn (the grid steps S3 by rule)",
    "combined_heldout": "drawn by nothing here: SEED-4, proposed to F-HT's declaration for the held-out coin field",
    "combined_reserved_5": "drawn by nothing: SEED-5, reserved (the power gate's declaration takes a fresh block)",
    "combined_identity": "identity: the real-bar identities and heavy checks before the first screen read",
    "combined_reserved_8": "drawn by nothing: reserved (Q-297a drew under F-13's pilot role)",
    "combined_spare_9": "drawn by nothing: spare",
}
#: this block's part ids (every key carries its part): the build's tests, the coin field, the identities
PARTS: dict[str, int] = {"CS-T": 19, "CS-C": 20, "CS-I": 21}
#: each issued role's key kinds and parts; the plateau's ledger seed draws no key
ROLE_USE: dict[str, tuple[frozenset, frozenset]] = {
    "combined_tests": (frozenset(H3S.ALL_KINDS), frozenset({"CS-T"})),
    "combined_coins": (frozenset({"coin", "enforce"}), frozenset({"CS-C"})),
    "combined_identity": (frozenset({"coin", "enforce"}), frozenset({"CS-I"})),
    "combined_plateau": (frozenset(), frozenset()),
}
TESTS_ROLE = "combined_tests"
COIN_ROLE = "combined_coins"
IDENTITY_ROLE = "combined_identity"
PLATEAU_ROLE = "combined_plateau"
#: the coin role's seed indices by size (section 6; section 12's SEED-1 row): (first, last), inclusive, disjoint
INDEX_RANGES: dict[str, tuple[int, int]] = {"deciding": (0, 15), "reread": (16, 79), "screen": (80, 95)}
#: the pre-gate baseline reading is keyed exactly as the deciding size (section 9)
PRE_GATE_SIZE = "deciding"
#: the plateau reads the first 16 of the re-read range (section 6)
PLATEAU_SEED_COUNT = 16
#: the start strides by size (section 6): the screen every 10th start, the deciding size and the re-read every 5th
START_STRIDE: dict[str, int] = {"screen": 10, "deciding": 5, "reread": 5}


class CombinedSeed(int):
    """A seed of the block with its role; made only by `issue`."""

    role: str

    def __new__(cls, value: int, role: str, _token: object = None):
        if _token is not _ISSUER:
            raise ProvenanceRefused("REFUSED: a CombinedSeed is made only by extended.combined_seeds.issue")
        obj = super().__new__(cls, int(value))
        obj.role = role
        return obj

    def __repr__(self) -> str:
        return f"CombinedSeed({self.role})"


_ISSUER = object()


def drawn_by_nothing(role: str) -> bool:
    return STATUS[role].startswith("drawn by nothing")


def issue(role: str) -> CombinedSeed:
    """The role's seed; refused for an unknown role and for a role drawn by nothing (section 12)."""
    if role not in ROLES:
        raise ProvenanceRefused(f"REFUSED: {role!r} is no role of the combined survey's block")
    if drawn_by_nothing(role):
        raise ProvenanceRefused(f"REFUSED: the role {role!r} is drawn by nothing (section 12): {STATUS[role]}")
    return CombinedSeed(ROLES[role], role, _ISSUER)


#: Q-297b part 2: the roles whose seed labels a role of the survey's cell ledger (`search_space.CellLedger.begin` takes
#: an explicit integer a role) -- each drawn by nothing (section 12), so the label never keys a draw: `seed_key`
#: refuses it (not issued)
LEDGER_LABELS = ("combined_grid", "combined_surrogate", "combined_plateau")


def ledger_label(role: str) -> int:
    """The ledger label of a role drawn by nothing (`LEDGER_LABELS`), a plain integer that no key accepts."""
    if role not in LEDGER_LABELS:
        raise ProvenanceRefused(f"REFUSED: {role!r} labels no ledger role; the labels are {LEDGER_LABELS}")
    if drawn_by_nothing(role):
        return int(ROLES[role])
    if STATUS[role].startswith("ledger:"):                       # the plateau's ledger seed, issued, drawing no key
        return int(issue(role))
    raise ProvenanceRefused(f"REFUSED: the role {role!r} draws, so it is issued, never a label")


def is_issued(seed: object) -> bool:
    return isinstance(seed, CombinedSeed) and ROLES.get(getattr(seed, "role", ""), None) == int(seed) \
        and not drawn_by_nothing(seed.role)


def check_use(seed: CombinedSeed, kind: str, part: int | None) -> None:
    """Refused unless the issued seed draws one of its role's kinds in one of its role's parts."""
    if not is_issued(seed):
        raise ProvenanceRefused("REFUSED: the seed was not issued by extended.combined_seeds")
    kinds, parts = ROLE_USE[seed.role]
    if kind not in kinds:
        raise ProvenanceRefused(f"REFUSED: the {seed.role} seed draws {sorted(kinds)} keys, not {kind!r}")
    if kind == "test":
        return
    names = {v: k for k, v in PARTS.items()}
    if part is None or names.get(int(part)) not in parts:
        raise ProvenanceRefused(f"REFUSED: the {seed.role} seed draws in the parts {sorted(parts)}, not {part!r}")


def coin(role: str = COIN_ROLE) -> tuple[CombinedSeed, int]:
    """(seed, part) of a coin-drawing role -- the survey's coin field (CS-C), the identities' (CS-I) or the tests'
    (CS-T) -- checked to draw coin keys in that part."""
    part = {COIN_ROLE: "CS-C", IDENTITY_ROLE: "CS-I", TESTS_ROLE: "CS-T"}.get(role)
    if part is None:
        raise ProvenanceRefused(f"REFUSED: {role!r} draws no coin field (section 12)")
    seed = issue(role)
    check_use(seed, "coin", PARTS[part])
    return seed, PARTS[part]


def world_coin(role: str, synthetic: bool) -> tuple[CombinedSeed, int]:
    """Q-297b part 2: a world's coin source (`survey_reading.World.coin_source`): a real world draws the survey's coin
    field or the identities' (`coin`), a synthetic world the tests' alone; any other pairing refused."""
    allowed = (TESTS_ROLE,) if synthetic else (COIN_ROLE, IDENTITY_ROLE)
    if role not in allowed:
        raise ProvenanceRefused(f"REFUSED: a {'synthetic' if synthetic else 'real'} world draws the coin roles "
                                f"{allowed}, got {role!r}")
    return coin(role)


def seed_key(seed: Any, kind: str, **fields: int) -> list[int]:
    """A key of this block: provenance and role checked here, then `three_way_keys.seed_key` (H3's, unchanged)."""
    if int(seed) in BLOCK:
        if not is_issued(seed):
            raise ProvenanceRefused(f"REFUSED: seed {int(seed)} lies in the combined survey's block but was not "
                                    "issued by extended.combined_seeds (a literal or a derived value)")
        check_use(seed, kind, fields.get("part"))
    return K.seed_key(int(seed), kind, **fields)


def index_range(size: str) -> tuple[int, ...]:
    """The coin role's seed indices of one size (`INDEX_RANGES`: `deciding`, `reread`, `screen`)."""
    if size not in INDEX_RANGES:
        raise ProvenanceRefused(f"REFUSED: {size!r} is not a size of the combined survey's coin role "
                                f"{sorted(INDEX_RANGES)}")
    lo, hi = INDEX_RANGES[size]
    return tuple(range(lo, hi + 1))


def plateau_range() -> tuple[int, ...]:
    """The plateau's seed indices: the first `PLATEAU_SEED_COUNT` of the re-read range (16 to 31)."""
    return index_range("reread")[:PLATEAU_SEED_COUNT]


def pre_gate_range() -> tuple[int, ...]:
    """The pre-gate baseline reading's seed indices: the deciding size's, keyed identically (section 9)."""
    return index_range(PRE_GATE_SIZE)


def ranges_problems(ranges: Mapping[str, tuple[int, int]] | None = None) -> list[str]:
    """The three sizes pairwise disjoint and contiguous; the plateau inside the re-read. Empty when all hold."""
    r = dict(INDEX_RANGES if ranges is None else ranges)
    out: list[str] = []
    seen: dict[int, str] = {}
    for size, (lo, hi) in r.items():
        if lo > hi or lo < 0:
            out.append(f"{size}: ({lo}, {hi}) is not a range")
        for i in range(lo, hi + 1):
            if i in seen:
                out.append(f"index {i} is in both {seen[i]} and {size}")
                break
            seen[i] = size
    return out


def collisions(other_roles: Mapping[str, int] | None = None, other_parts: Mapping[str, int] | None = None
               ) -> list[str]:
    """Every role name, seed or part id (name or number) this module shares with `three_way_seeds` (H3's and H4's)
    and `survey_seeds` (F-13's) by default: the disjointness, refused by `check_disjoint`."""
    roles = dict(other_roles) if other_roles is not None else {**H3S.ROLES, **H3S.H4_ROLES, **SVS.ROLES}
    parts = dict(other_parts) if other_parts is not None else {**H3S.PARTS, **SVS.PARTS}
    out = [f"role {r}" for r in set(ROLES) & set(roles)]
    out += [f"seed {s}" for s in BLOCK & set(roles.values())]
    out += [f"part {p}" for p in set(PARTS) & set(parts)]
    out += [f"part id {i}" for i in set(PARTS.values()) & set(parts.values())]
    if any(H3S.in_block(s) for s in BLOCK):
        out.append("a seed of the block lies in a three-way block")
    return sorted(out)


def check_disjoint(other_roles: Mapping[str, int] | None = None, other_parts: Mapping[str, int] | None = None) -> None:
    bad = collisions(other_roles, other_parts) + ranges_problems()
    if bad:
        raise ProvenanceRefused(f"REFUSED: the combined survey's seed block collides: {bad}")


def section_12_rows(text: str | None = None) -> tuple[tuple[int, str], ...]:
    """Section 12's table rows of the declaration, in order: (the seed, its role's text) -- read from the text, so a
    test holds `ROLES` to the declaration row for row (this module writes no literal of the block)."""
    if text is None:
        text = (ROOT / DECLARATION_REL).read_text(encoding="utf-8")
    i = text.index("\n## 12. Seeds")
    j = text.find("\n## ", i + 1)
    sec = text[i:] if j < 0 else text[i:j]
    return tuple((int(m.group(1)), m.group(2).strip()) for m in re.finditer(r"^\| (\d{8}) \| (.+?) \|$", sec, re.M))


check_disjoint()                                            # at import: the disjointness holds or nothing runs

__all__ = ["TASK", "ProvenanceRefused", "DECLARATION_REL", "ROLE_ORDER", "ROLES", "BLOCK", "STATUS", "PARTS",
           "ROLE_USE", "TESTS_ROLE", "COIN_ROLE", "IDENTITY_ROLE", "PLATEAU_ROLE", "INDEX_RANGES", "PRE_GATE_SIZE",
           "PLATEAU_SEED_COUNT", "START_STRIDE", "CombinedSeed", "drawn_by_nothing", "LEDGER_LABELS", "ledger_label", "world_coin", "issue", "is_issued",
           "check_use", "coin", "seed_key", "index_range", "plateau_range", "pre_gate_range", "ranges_problems",
           "collisions", "check_disjoint", "section_12_rows"]

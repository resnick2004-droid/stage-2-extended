"""Q-298 (E-418): **the checkpoint's own exploratory seed block** -- never a survey role. The checkpoint
(`extended/combined_checkpoint.py`) reads one grid design before the survey is pinned, so it draws nothing of the
survey's block (`combined_seeds`, section 12: its coin field CS-C is the survey's, and a draw of it before the pin
would make the declaration "chosen after a look"). Its seeds are its own, two roles, each one use:

| place | role | drawn |
|---|---|---|
| 0 | `combined_checkpoint` | the coin field of the checkpoint's reading on the search years, part CK-C |
| 1 | `combined_checkpoint_draw` | the sample journeys' draw: a hash salt (`studio_export.draw_journeys`), no key |

**No literal of the block is written here** (`combined_seeds`' form): the block is the house's arithmetic -- the dated
prefix (the year times a thousand plus the decision row that dispatched Q-298, `ROW`) times ten plus the role's place.
The lead's decision row declares the roles and this derivation. **Disjoint** (`collisions`): no role, seed or part id
here is one of `three_way_seeds`' (H3's, H4's), `survey_seeds`' (F-13's) or `combined_seeds`' (the survey's), and no
seed lies in a three-way block; a planted collision refuses. On a synthetic world the checkpoint draws the combined
build's tests' role (`combined_seeds.TESTS_ROLE`, part CS-T: "the unit tests of this family's build, synthetic only").
"""
from __future__ import annotations

from typing import Any, Mapping

from extended import combined_seeds as CSS
from extended import survey_seeds as SVS
from extended import three_way_seeds as H3S

ProvenanceRefused = H3S.ProvenanceRefused
TASK = "Q-298"
#: the decision row that dispatched Q-298 (the dated prefix's second term)
ROW = 418
_PREFIX = 2026 * 1000 + ROW
ROLE_ORDER = ("combined_checkpoint", "combined_checkpoint_draw")
ROLES: dict[str, int] = {r: _PREFIX * 10 + place for place, r in enumerate(ROLE_ORDER)}
BLOCK = frozenset(ROLES.values())
COIN_ROLE, DRAW_ROLE = ROLE_ORDER
PARTS: dict[str, int] = {"CK-C": 22}


class CheckpointSeed(int):
    """A seed of the checkpoint's block with its role; made only by `issue`."""

    role: str

    def __new__(cls, value: int, role: str, _token: object = None):
        if _token is not _ISSUER:
            raise ProvenanceRefused("REFUSED: a CheckpointSeed is made only by extended.checkpoint_seeds.issue")
        obj = super().__new__(cls, int(value))
        obj.role = role
        return obj

    def __repr__(self) -> str:
        return f"CheckpointSeed({self.role})"


_ISSUER = object()


def issue(role: str) -> CheckpointSeed:
    if role not in ROLES:
        raise ProvenanceRefused(f"REFUSED: {role!r} is no role of the checkpoint's block {ROLE_ORDER}")
    return CheckpointSeed(ROLES[role], role, _ISSUER)


def world_coin(role: str, synthetic: bool) -> tuple[Any, int]:
    """The checkpoint world's coin source (`survey_reading.World.coin_source`): a real world draws the checkpoint's
    coin role in part CK-C; a synthetic world the combined build's tests' role (`combined_seeds.coin`); any other
    pairing refused."""
    if synthetic:
        if role != CSS.TESTS_ROLE:
            raise ProvenanceRefused(f"REFUSED: a synthetic checkpoint world draws {CSS.TESTS_ROLE!r}, got {role!r}")
        return CSS.coin(CSS.TESTS_ROLE)
    if role != COIN_ROLE:
        raise ProvenanceRefused(f"REFUSED: a real checkpoint world draws {COIN_ROLE!r}, got {role!r}")
    return issue(COIN_ROLE), PARTS["CK-C"]


def draw_salt() -> int:
    """The sample journeys' draw salt (`studio_export.draw_journeys`' `seed`)."""
    return int(issue(DRAW_ROLE))


def collisions(other_roles: Mapping[str, int] | None = None, other_parts: Mapping[str, int] | None = None
               ) -> list[str]:
    """Every role, seed or part id (name or number) shared with H3's, H4's, F-13's and the survey's blocks."""
    roles = dict(other_roles) if other_roles is not None else {**H3S.ROLES, **H3S.H4_ROLES, **SVS.ROLES, **CSS.ROLES}
    parts = dict(other_parts) if other_parts is not None else {**H3S.PARTS, **SVS.PARTS, **CSS.PARTS}
    out = [f"role {r}" for r in set(ROLES) & set(roles)]
    out += [f"seed {s}" for s in BLOCK & set(roles.values())]
    out += [f"part {p}" for p in set(PARTS) & set(parts)]
    out += [f"part id {i}" for i in set(PARTS.values()) & set(parts.values())]
    if any(H3S.in_block(s) for s in BLOCK):
        out.append("a seed of the block lies in a three-way block")
    if any(not 0 <= s < 2 ** 32 for s in BLOCK):
        out.append("a seed of the block is off the key's word")
    return sorted(out)


def check_disjoint() -> None:
    bad = collisions()
    if bad:
        raise ProvenanceRefused(f"REFUSED: the checkpoint's seed block collides: {bad}")


__all__ = ["TASK", "ROW", "ROLE_ORDER", "ROLES", "BLOCK", "COIN_ROLE", "DRAW_ROLE", "PARTS", "CheckpointSeed", "issue",
           "world_coin", "draw_salt", "collisions", "check_disjoint", "ProvenanceRefused"]

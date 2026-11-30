"""Q-234 item 8 (E-313, the lead's ruling): the Topstep $50K design survey's seed block -- **its own module**, so H3's
frozen build files (`extended/h3a_report.py`'s `H3_BUILD_FILES`, `extended/three_way_seeds.py` among them) stay
untouched. The draft declaration's section 12 (`prereg/DRAFT_F-13_topstep_survey.md`, wt/wt-fs1 cf0de24): ten
consecutive seeds, one role each, its roles named without the F-number (the survey-spec block's runner names its coin
role `survey_topstep_coins`).

**H3's role derivation, imported unchanged** (`three_way_seeds`): its refusal (`ProvenanceRefused`), its key kinds
(`ALL_KINDS`) and its field-rule builder (`field_rules`). **The guard**: a seed of this block enters a key only as a
`SurveySeed`, which only `issue` makes, through this module's `seed_key` -- its provenance and its role's kinds and
parts checked, then `three_way_keys.seed_key` builds the key (H3's module, unchanged). `three_way_keys` itself does
not know this block (a frozen file): a literal of the block handed to it directly is not refused there, so every key of
the survey's draws goes through `seed_key` here, which the survey code does.

**Disjoint from H3's and H4's** (`collisions`): no role name, seed or part id of this module is one of
`three_way_seeds`'; a planted collision refuses. Pure Python and numpy-free; imports H3's seed module and key builder.
"""
from __future__ import annotations

from typing import Any, Mapping

from extended import three_way_keys as K
from extended import three_way_seeds as H3S

ProvenanceRefused = H3S.ProvenanceRefused

#: the block, by role (section 12's order: the tests, SEED-0 to SEED-4, SEED-6, three spares)
ROLES: dict[str, int] = {
    "survey_topstep_tests": 20264510,     # the build's unit tests and the reachability check (synthetic toys only)
    "survey_topstep_sample": 20264511,    # SEED-0: the survey's space-filling sample (the Sobol scramble)
    "survey_topstep_coins": 20264512,     # SEED-1: the search-year coin role, every design and baseline alike
    "survey_topstep_fit": 20264513,       # SEED-2: the surrogate's fit and the round proposer's optimiser
    "survey_topstep_plateau": 20264514,   # SEED-3: the plateau rule's ledger seed
    "survey_topstep_heldout": 20264515,   # SEED-4: proposed for the held-out test's coin field, drawn by nothing here
    "survey_topstep_spare_6": 20264516,   # SEED-6
    "survey_topstep_spare_7": 20264517,
    "survey_topstep_spare_8": 20264518,
    "survey_topstep_spare_9": 20264519,
}
STATUS: dict[str, str] = {
    "survey_topstep_tests": "tests",
    "survey_topstep_sample": "sample",
    "survey_topstep_coins": "reading",
    "survey_topstep_fit": "fit",
    "survey_topstep_plateau": "ledger",
    "survey_topstep_heldout": "spare, drawn by nothing here: proposed for the held-out test's coin field",
    **{r: "spare, drawn by nothing" for r in ROLES if "_spare_" in r},
}
BLOCK = frozenset(ROLES.values())
#: this block's part ids (every key carries its part): the build's tests, and the coin field (designs and baselines)
PARTS: dict[str, int] = {"SV-T": 15, "SV-C": 16}
#: each role's key kinds and parts; the sample, fit and plateau seeds seed the engine's own samplers and draw no key
ROLE_USE: dict[str, tuple[frozenset, frozenset]] = {
    "survey_topstep_tests": (frozenset(H3S.ALL_KINDS), frozenset({"SV-T"})),
    "survey_topstep_coins": (frozenset({"coin", "enforce"}), frozenset({"SV-C"})),
    "survey_topstep_sample": (frozenset(), frozenset()),
    "survey_topstep_fit": (frozenset(), frozenset()),
    "survey_topstep_plateau": (frozenset(), frozenset()),
}
#: no use of this block is fixed field by field (H3's builder, so a row given twice is refused there)
FIELD_RULES = H3S.field_rules(())
#: the coin role's seed indices by size (the survey-spec block's `protocol.seeds`, `finalists.reread_seeds`,
#: `screen.seeds`): (first, last), inclusive, pairwise disjoint
INDEX_RANGES: dict[str, tuple[int, int]] = {"deciding": (0, 15), "reread": (16, 79), "screen": (80, 83)}
#: which survey-spec key carries which role's seed
SPEC_SEEDS: dict[tuple[str, str], str] = {
    ("survey", "seed"): "survey_topstep_sample",
    ("baselines", "seed"): "survey_topstep_coins",
    ("rounds", "seed"): "survey_topstep_fit",
    ("plateau", "seed"): "survey_topstep_plateau",
}
COIN_ROLE = "survey_topstep_coins"


class SurveySeed(int):
    """A seed of the block with its role; made only by `issue`."""

    role: str

    def __new__(cls, value: int, role: str, _token: object = None):
        if _token is not _ISSUER:
            raise ProvenanceRefused("REFUSED: a SurveySeed is made only by extended.survey_seeds.issue")
        obj = super().__new__(cls, int(value))
        obj.role = role
        return obj

    def __repr__(self) -> str:
        return f"SurveySeed({self.role})"


_ISSUER = object()


def issue(role: str) -> SurveySeed:
    """The role's seed; refused for an unknown role and for a spare (drawn by nothing)."""
    if role not in ROLES:
        raise ProvenanceRefused(f"REFUSED: {role!r} is no role of the Topstep survey's block")
    if STATUS[role].startswith("spare"):
        raise ProvenanceRefused(f"REFUSED: the spare seed {role!r} is drawn by nothing")
    return SurveySeed(ROLES[role], role, _ISSUER)


def is_issued(seed: object) -> bool:
    return isinstance(seed, SurveySeed) and ROLES.get(getattr(seed, "role", ""), None) == int(seed) \
        and not STATUS[seed.role].startswith("spare")


def check_use(seed: SurveySeed, kind: str, part: int | None) -> None:
    """Refused unless the issued seed draws one of its role's kinds in one of its role's parts."""
    kinds, parts = ROLE_USE[seed.role]
    if kind not in kinds:
        raise ProvenanceRefused(f"REFUSED (m-9): the {seed.role} seed draws {sorted(kinds)} keys, not {kind!r}")
    if kind == "test":
        return
    names = {v: k for k, v in PARTS.items()}
    if part is None or names.get(int(part)) not in parts:
        raise ProvenanceRefused(f"REFUSED (m-9): the {seed.role} seed draws in the parts {sorted(parts)}, not "
                                f"{part!r}")


def seed_key(seed: Any, kind: str, **fields: int) -> list[int]:
    """A key of this block: provenance and role checked here, then `three_way_keys.seed_key` (H3's, unchanged)."""
    if int(seed) in BLOCK:
        if not is_issued(seed):
            raise ProvenanceRefused(f"REFUSED: seed {int(seed)} lies in the survey's block but was not issued by "
                                    "extended.survey_seeds (a literal or a derived value)")
        check_use(seed, kind, fields.get("part"))
    return K.seed_key(int(seed), kind, **fields)


def index_range(size: str) -> tuple[int, ...]:
    """The coin role's seed indices of one size (`INDEX_RANGES`: `deciding`, `reread`, `screen`)."""
    if size not in INDEX_RANGES:
        raise ProvenanceRefused(f"REFUSED: {size!r} is not a size of the survey's coin role {sorted(INDEX_RANGES)}")
    lo, hi = INDEX_RANGES[size]
    return tuple(range(lo, hi + 1))


def collisions(roles: Mapping[str, int] | None = None, parts: Mapping[str, int] | None = None) -> list[str]:
    """Every role name, seed or part id (name or number) this module shares with `three_way_seeds` (H3's and H4's
    blocks and parts by default): the disjointness E-313 requires, refused by `check_disjoint`."""
    other_roles = dict(roles) if roles is not None else {**H3S.ROLES, **H3S.H4_ROLES}
    other_parts = dict(parts) if parts is not None else dict(H3S.PARTS)
    out = [f"role {r}" for r in set(ROLES) & set(other_roles)]
    out += [f"seed {s}" for s in BLOCK & set(other_roles.values())]
    out += [f"part {p}" for p in set(PARTS) & set(other_parts)]
    out += [f"part id {i}" for i in set(PARTS.values()) & set(other_parts.values())]
    return sorted(out)


def check_disjoint(roles: Mapping[str, int] | None = None, parts: Mapping[str, int] | None = None) -> None:
    bad = collisions(roles, parts)
    if bad:
        raise ProvenanceRefused(f"REFUSED (E-313): the survey's seed block collides with three_way_seeds': {bad}")


def check_spec_seeds(spec: dict) -> dict[str, int]:
    """Refused unless a survey-spec block's seeds are this block's roles: each `SPEC_SEEDS` key its role's seed, the
    runner's coin role `survey_topstep_coins`, and the protocol's, re-read and screen indices exactly the coin role's
    three ranges, pairwise disjoint. Returns {spec key: seed}."""
    out: dict[str, int] = {}
    for (block, key), role in SPEC_SEEDS.items():
        got = spec.get(block, {}).get(key) if isinstance(spec.get(block), dict) else None
        if isinstance(got, bool) or not isinstance(got, int) or got != ROLES[role]:
            raise ProvenanceRefused(f"REFUSED: the survey-spec {block}.{key} is {got!r}, not the {role} seed")
        out[f"{block}.{key}"] = int(got)
    try:
        coin_role = spec["parts"]["runner"]["params"]["coin_role"]
    except (KeyError, TypeError):
        coin_role = None
    if coin_role != COIN_ROLE:
        raise ProvenanceRefused(f"REFUSED: the runner's coin role is {coin_role!r}, not {COIN_ROLE!r}")
    sizes = {"deciding": (spec.get("protocol") or {}).get("seeds"),
             "reread": (spec.get("finalists") or {}).get("reread_seeds"),
             "screen": (spec.get("screen") or {}).get("seeds")}
    for size, got in sizes.items():
        if not isinstance(got, list) or tuple(got) != index_range(size):
            raise ProvenanceRefused(f"REFUSED: the survey-spec's {size} indices are {got!r}, not the coin role's "
                                    f"{INDEX_RANGES[size]} range")
    flat = [i for got in sizes.values() for i in got]
    if len(set(flat)) != len(flat):
        raise ProvenanceRefused("REFUSED: the coin role's three index ranges overlap")
    return out


check_disjoint()                                            # at import: E-313's disjointness holds or nothing runs

__all__ = ["ProvenanceRefused", "ROLES", "STATUS", "BLOCK", "PARTS", "ROLE_USE", "FIELD_RULES", "INDEX_RANGES",
           "SPEC_SEEDS", "COIN_ROLE", "SurveySeed", "issue", "is_issued", "check_use", "seed_key", "index_range",
           "collisions", "check_disjoint", "check_spec_seeds"]

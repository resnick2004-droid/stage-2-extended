"""Q-234 item 8 (E-313, the lead's ruling): the Topstep $50K design survey's seed block -- **its own module**, so H3's
frozen build files (`extended/h3a_report.py`'s `H3_BUILD_FILES`, `extended/three_way_seeds.py` among them) stay
untouched. The draft declaration's section 12 (`prereg/DRAFT_F-13_topstep_survey.md`, wt/wt-fs1 cf0de24): ten
consecutive seeds, one role each, its roles named without the F-number (the survey-spec block's runner names its coin
role `survey_topstep_coins`).

**H3's role derivation, imported unchanged** (`three_way_seeds`): its refusal (`ProvenanceRefused`), its key kinds
(`ALL_KINDS`) and its field-rule builder (`field_rules`). **The guard**: a seed of this block enters a key only as a
`SurveySeed`, which only `issue` makes, through this module's `seed_key` -- its provenance and its role's kinds and
parts checked, then `three_way_keys.seed_key` builds the key (H3's module, unchanged). `three_way_keys` itself does
not know this block (a frozen file): a literal of the block handed to it directly is not refused there. **Two doors
use this block** (the red team's m-4): a key built here goes through `seed_key`; the race's coin keys are built by
`three_way_keys` itself (`CoinLanes`, through `three_way_baseline.simulate`) from a seed this module issued, so the
reading call checks that seed's role and part with `check_use` before any draw (`survey_reading.World.coin`), and the
real-bar identities do the same (`identity_coin`).

**Disjoint from H3's and H4's** (`collisions`): no role name, seed or part id of this module is one of
`three_way_seeds`'; a planted collision refuses. Pure Python and numpy-free; imports H3's seed module and key builder.
"""
from __future__ import annotations

from typing import Any, Mapping

from extended import three_way_keys as K
from extended import three_way_seeds as H3S

ProvenanceRefused = H3S.ProvenanceRefused

#: the block, by role (section 12's order: the tests, SEED-0 to SEED-4, SEED-6, the real-bar identities' role (a
#: spare until Q-234's fix round, the red team's m-5), the runtime pilot's role (a spare until Q-247), one spare)
ROLES: dict[str, int] = {
    "survey_topstep_tests": 20264510,     # the build's unit tests and the reachability check (synthetic toys only)
    "survey_topstep_sample": 20264511,    # SEED-0: the survey's space-filling sample (the Sobol scramble)
    "survey_topstep_coins": 20264512,     # SEED-1: the search-year coin role, every design and baseline alike
    "survey_topstep_fit": 20264513,       # SEED-2: the surrogate's fit and the round proposer's optimiser
    "survey_topstep_plateau": 20264514,   # SEED-3: the plateau rule's ledger seed
    "survey_topstep_heldout": 20264515,   # SEED-4: proposed for the held-out test's coin field, drawn by nothing here
    "survey_topstep_spare_6": 20264516,   # SEED-6
    "survey_topstep_identity": 20264517,  # the real-bar identities' draws (never a survey reading)
    "survey_topstep_pilot": 20264518,     # Q-247: the runtime pilot's draws (one design's cost; never a reading)
    "survey_topstep_spare_9": 20264519,
}
STATUS: dict[str, str] = {
    "survey_topstep_tests": "tests",
    "survey_topstep_sample": "sample",
    "survey_topstep_coins": "reading",
    "survey_topstep_fit": "fit",
    "survey_topstep_plateau": "ledger",
    "survey_topstep_heldout": "spare, drawn by nothing here: proposed for the held-out test's coin field",
    "survey_topstep_identity": "identity: the real-bar identities' own draws (Q-223's screen identity, Q-234's "
                               "stop-column check) -- their sample's Sobol scramble, their base job and their race's "
                               "coin keys in part SV-I; never a survey reading, never a toy",
    "survey_topstep_pilot": "pilot: Q-247's runtime pilot (`scripts/f13_pilot.py`, heavy, the lead's, under the lock) "
                            "-- its design's Sobol scramble and its race's coin keys in part SV-P; it times one design "
                            "and reports no measure, never a survey reading, never a toy",
    **{r: "spare, drawn by nothing" for r in ROLES if "_spare_" in r},
}
BLOCK = frozenset(ROLES.values())
#: this block's part ids (every key carries its part): the build's tests, the coin field (designs and baselines), and
#: the real-bar identities
PARTS: dict[str, int] = {"SV-T": 15, "SV-C": 16, "SV-I": 17, "SV-P": 18}
#: each role's key kinds and parts; the sample, fit and plateau seeds seed the engine's own samplers and draw no key
ROLE_USE: dict[str, tuple[frozenset, frozenset]] = {
    "survey_topstep_tests": (frozenset(H3S.ALL_KINDS), frozenset({"SV-T"})),
    "survey_topstep_coins": (frozenset({"coin", "enforce"}), frozenset({"SV-C"})),
    "survey_topstep_identity": (frozenset({"coin", "enforce"}), frozenset({"SV-I"})),
    "survey_topstep_pilot": (frozenset({"coin", "enforce"}), frozenset({"SV-P"})),
    "survey_topstep_sample": (frozenset(), frozenset()),
    "survey_topstep_fit": (frozenset(), frozenset()),
    "survey_topstep_plateau": (frozenset(), frozenset()),
}
#: no use of this block is fixed field by field (H3's builder, so a row given twice is refused there)
FIELD_RULES = H3S.field_rules(())
#: the coin role's seed indices by size (the survey-spec block's `protocol.seeds`, `finalists.reread_seeds`):
#: (first, last), inclusive, pairwise disjoint. The screen's are not fixed here (E-326 (3)): `screen_range`
INDEX_RANGES: dict[str, tuple[int, int]] = {"deciding": (0, 15), "reread": (16, 79)}
#: E-326 (3), coarse to fine on the search years: the screen's size is read from the survey-spec block's `screen` key,
#: never fixed in code -- its seed count and its start stride each inside the operator's band (inclusive), its indices
#: the coin role's next ones above every fixed range (`screen_range`), so no screen index is chosen
SCREEN_SEED_COUNT: tuple[int, int] = (16, 32)
SCREEN_STRIDE: tuple[int, int] = (5, 10)
#: which survey-spec key carries which role's seed
SPEC_SEEDS: dict[tuple[str, str], str] = {
    ("survey", "seed"): "survey_topstep_sample",
    ("baselines", "seed"): "survey_topstep_coins",
    ("rounds", "seed"): "survey_topstep_fit",
    ("plateau", "seed"): "survey_topstep_plateau",
}
COIN_ROLE = "survey_topstep_coins"
#: Q-247 item 2 (E-339 (4)): the plateau reads at the deciding size's count, its seed indices the first of the re-read
#: range (fresh: disjoint from the selection and screen indices; `plateau_range`)
PLATEAU_SEED_COUNT = 16
#: Q-247 item 1: the runtime pilot's role (`pilot_coin`, part SV-P)
PILOT_ROLE = "survey_topstep_pilot"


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


#: the real-bar identities' role (the red team's m-5): its seed drawn only through `identity_coin`
IDENTITY_ROLE = "survey_topstep_identity"


def identity_coin() -> tuple[SurveySeed, int]:
    """(seed, part) of the real-bar identities' draws: the identity role, checked to draw coin keys in part SV-I."""
    seed, part = issue(IDENTITY_ROLE), PARTS["SV-I"]
    check_use(seed, "coin", part)
    return seed, part


def pilot_coin() -> tuple[SurveySeed, int]:
    """(seed, part) of the runtime pilot's draws (Q-247): its own role, checked to draw coin keys in part SV-P."""
    seed, part = issue(PILOT_ROLE), PARTS["SV-P"]
    check_use(seed, "coin", part)
    return seed, part


def plateau_range() -> tuple[int, ...]:
    """Q-247 item 2: the plateau's seed indices -- the first `PLATEAU_SEED_COUNT` of the re-read range."""
    return index_range("reread")[:PLATEAU_SEED_COUNT]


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
    """The coin role's seed indices of one fixed size (`INDEX_RANGES`: `deciding`, `reread`); the screen's are
    `screen_range`'s."""
    if size not in INDEX_RANGES:
        raise ProvenanceRefused(f"REFUSED: {size!r} is not a fixed size of the survey's coin role "
                                f"{sorted(INDEX_RANGES)} (the screen's indices: screen_range)")
    lo, hi = INDEX_RANGES[size]
    return tuple(range(lo, hi + 1))


def screen_range(n: int) -> tuple[int, ...]:
    """E-326 (3): the screen's `n` seed indices -- the coin role's next `n` above every fixed range, `n` inside
    `SCREEN_SEED_COUNT` -- so the spec chooses the count and nothing else."""
    lo, hi = SCREEN_SEED_COUNT
    if isinstance(n, bool) or not isinstance(n, int) or not lo <= n <= hi:
        raise ProvenanceRefused(f"REFUSED (E-326 (3)): the screen reads {lo} to {hi} seed indices, got {n!r}")
    first = max(b for _, b in INDEX_RANGES.values()) + 1
    return tuple(range(first, first + n))


def check_screen_size(screen: Any) -> dict[str, int]:
    """E-326 (3): the survey-spec block's `screen` key read, never a constant: its seeds `screen_range(len(seeds))`
    exactly and its start stride inside `SCREEN_STRIDE` (its offset below the stride, `survey.load_spec`'s rule).
    Returns {"seeds": count, "start_stride": stride}."""
    if not isinstance(screen, dict):
        raise ProvenanceRefused("REFUSED (E-326 (3)): the survey-spec block declares its screen")
    got = screen.get("seeds")
    if not isinstance(got, list) or not got or tuple(got) != screen_range(len(got)):
        raise ProvenanceRefused(f"REFUSED: the screen's indices are {got!r}, not the coin role's next indices above "
                                f"its fixed ranges, {SCREEN_SEED_COUNT[0]} to {SCREEN_SEED_COUNT[1]} of them")
    stride = screen.get("start_stride")
    lo, hi = SCREEN_STRIDE
    if isinstance(stride, bool) or not isinstance(stride, int) or not lo <= stride <= hi:
        raise ProvenanceRefused(f"REFUSED (E-326 (3)): the screen's start stride is {lo} to {hi}, got {stride!r}")
    return {"seeds": len(got), "start_stride": int(stride)}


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
    runner's coin role `survey_topstep_coins`, the protocol's and re-read indices exactly the coin role's two fixed
    ranges, the screen's its size's (`check_screen_size`, E-326 (3)), all pairwise disjoint. Returns {spec key: seed}."""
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
             "reread": (spec.get("finalists") or {}).get("reread_seeds")}
    for size, got in sizes.items():
        if not isinstance(got, list) or tuple(got) != index_range(size):
            raise ProvenanceRefused(f"REFUSED: the survey-spec's {size} indices are {got!r}, not the coin role's "
                                    f"{INDEX_RANGES[size]} range")
    check_screen_size(spec.get("screen"))                   # E-326 (3): the screen's size, read from the spec
    sizes["screen"] = spec["screen"]["seeds"]
    pl = (spec.get("plateau") or {}).get("seeds") if isinstance(spec.get("plateau"), dict) else None
    if not isinstance(pl, list) or tuple(pl) != plateau_range():           # Q-247 item 2, E-339 (4)
        raise ProvenanceRefused(f"REFUSED: the plateau's seed indices are {pl!r}, not the first "
                                f"{PLATEAU_SEED_COUNT} of the re-read range (the deciding size's count)")
    flat = [i for got in sizes.values() for i in got]
    if len(set(flat)) != len(flat):
        raise ProvenanceRefused("REFUSED: the coin role's three index ranges overlap")
    return out


check_disjoint()                                            # at import: E-313's disjointness holds or nothing runs

__all__ = ["ProvenanceRefused", "ROLES", "STATUS", "BLOCK", "PARTS", "ROLE_USE", "FIELD_RULES", "INDEX_RANGES",
           "SPEC_SEEDS", "COIN_ROLE", "IDENTITY_ROLE", "identity_coin", "SCREEN_SEED_COUNT", "SCREEN_STRIDE", "SurveySeed", "issue", "is_issued",
           "PLATEAU_SEED_COUNT", "plateau_range", "PILOT_ROLE", "pilot_coin",
           "check_use", "seed_key", "index_range", "screen_range", "check_screen_size",
           "collisions", "check_disjoint", "check_spec_seeds"]

"""Q-237 (E-323 (3) m-8): the standing TB audit's **declared specs** -- the role whose draws choose the audited lanes,
the part its keys carry, the share of lanes re-run on TB and the least number audited -- one row a use, read by
`extended.topstep_audit.Audit(spec)` and nowhere typed at the call.

    from extended import topstep_seeds as TS
    TS.AUDIT_SPECS["q237_identity_rate"]     # AuditSpec(role, part, share, min_lanes, tests_only)
    TS.issue("q237_audit")                   # the role's seed, carrying its role (an AuditSeed); refused otherwise

**The block** (one role, one seed): `q237_audit` -- Q-237's audit sample, one `plant` key a unit (the start as the
plant, the seed index as the replicate: the form of H4's audit sample, `extended/h4_audit.sample_uniform`), in the part
`AUDIT_PART` only. It draws nothing else: no coin, no history, no plant of a design. It is not a role of H3's, H3-D's
or H4's block (`extended/three_way_seeds.py`, frozen with H3's build); its value was searched before it was written,
as a literal over every ref's tip, the full history (`git log -S`) and the working tree with the vendored snapshot, and
found nowhere. This file is its one written use (`tests/test_topstep_seeds.py`).

**The specs** (`AUDIT_SPECS`):
- `q237_identity_rate` -- the real-job identity script's rate pass at H4-B's width (`scripts/topstep_fast_identity.py`,
  m-3): its lanes audited at the identity sample's share, at least one lane a baseline;
- `q238_levers_identity` -- Q-238's real-bar identity of the path widened to F-13's options
  (`identity/topstep_fast_levers_identity.py`): share one, every lane compared, the role's draws choosing nothing;
- `f13_screen` -- F-13's stage-1 screen on the fast evaluator (`extended/survey_fast.py`), were a row to adopt it
  (E-336 (1); Q-246 wrote it, F-13's draft states the option and does not adopt it): one lane in eight re-run on
  F-13's replay and compared, at least one audited lane -- every fast lane a design's, the baselines running on the
  replay, so at least one a design's;
- `f13_screen_64` -- Q-247 item 8's switch (E-339 (4)): the same screen with the smaller standing audit the lead may
  choose from the pilot's measured T, one lane in 64 re-run on the replay and compared, at least one audited lane;
  neither spec is adopted by the draft, and the fast evaluator reads no journey until its records adapter is built
  under its own identity (`survey_reading.check_evaluator` refuses it until then);
- `tests`, `tests_all`, `tests_min1`, `tests_tiny` -- the unit tests' synthetic audits under the tests' role
  (`three_way_seeds.issue("tests")`, part `tests`): admitted **only under pytest** (`tests_only`). `tests_tiny` audits
  almost nothing, so its least count refuses (the positive control of the lane count).

A spec's role is this block's or the tests' -- never a role that plants or reads a design (H3's, H3-D's, H4's): an
audit's lanes are never chosen on the uniforms a plant or a coin of the run draws (the red team's m-8). A run that
needs its own audit (H3-D's deciding runs) adds its own spec and role under its own decision row.

**Read-only (E-328 B2-1).** `AUDIT_SPECS` is a read-only mapping, and `declared(spec)` admits a spec only as the very
object the table holds with its fields as declared at import -- `Audit` reads its share, least count, part and seed
through it at each use. The tests that draw the run's role (`q237_identity_rate`) do so at a history the run never
reads (E-328 m2-2: the run's is 0).

Pure Python; imports only `extended.three_way_seeds` for the tests' role.
"""
from __future__ import annotations

from dataclasses import astuple, dataclass
from types import MappingProxyType

TASK = "Q-237"

#: the block: one role, its seed (searched before it was written; see the docstring)
Q237_AUDIT = 20262371
ROLES: dict[str, int] = {"q237_audit": Q237_AUDIT}
STATUS: dict[str, str] = {"q237_audit": "audit sample (Q-237's standing TB audit: which lanes TB re-runs)"}
BLOCK = frozenset(ROLES.values())
#: the part every key of the block carries (not an index of `three_way_seeds.PARTS`; the seed word already separates
#: the block's keys from every other block's)
AUDIT_PART = 15
#: the one key kind the block draws
AUDIT_KIND = "plant"


class AuditSeedRefused(RuntimeError):
    """A spec, a role or a seed outside this module's declarations."""


class AuditSeed(int):
    """A seed of the block with its role; made only by `issue`."""

    role: str

    def __new__(cls, value: int, role: str, _token: object = None):
        if _token is not _ISSUER:
            raise AuditSeedRefused("REFUSED: an AuditSeed is made only by extended.topstep_seeds.issue")
        obj = super().__new__(cls, int(value))
        obj.role = role
        return obj

    def __repr__(self) -> str:
        return f"AuditSeed({self.role})"


_ISSUER = object()


def issue(role: str) -> AuditSeed:
    """The block's role seed, carrying its role; refused for any other role."""
    if role not in ROLES:
        raise AuditSeedRefused(f"REFUSED: {role!r} is no role of Q-237's audit block ({sorted(ROLES)})")
    return AuditSeed(ROLES[role], role, _ISSUER)


def is_issued(seed: object) -> bool:
    return isinstance(seed, AuditSeed) and ROLES.get(getattr(seed, "role", ""), None) == int(seed)


@dataclass(frozen=True)
class AuditSpec:
    """One declared use of the standing audit: its role (this block's, or `tests`), the part its keys carry, the share
    of lanes re-run on TB, the least number of lanes audited over the run, and whether it is the tests' (pytest only)."""

    name: str
    role: str
    part: int
    share: float
    min_lanes: int
    tests_only: bool
    purpose: str

    def seed(self):
        """The spec's role seed: this block's `issue`, or the tests' (`three_way_seeds.issue("tests")`)."""
        if self.role == "tests":
            from extended import three_way_seeds as S

            return S.issue("tests")
        return issue(self.role)


def _tests_part() -> int:
    from extended import three_way_seeds as S

    return int(S.PARTS["tests"])


#: the declared specs, one row a use -- a read-only mapping (E-328 B2-1: no spec is replaced or added after import)
AUDIT_SPECS = MappingProxyType({
    "q237_identity_rate": AuditSpec(
        "q237_identity_rate", "q237_audit", AUDIT_PART, 0.125, 1, False,
        "the real-job identity script's rate pass at H4-B's width (m-3): every lane it runs on the fast path audited "
        "at the identity sample's share, at least one lane a baseline; its mix read from the audited lanes' TB side"),
    "q238_levers_identity": AuditSpec(
        "q238_levers_identity", "q237_audit", AUDIT_PART, 1.0, 1, False,
        "Q-238's real-bar identity of the path widened to F-13's options (its levers identity under identity/): "
        "share one, so every lane it runs on the fast path is re-run on F-13's replay and compared -- the sample's "
        "draws choose nothing"),
    "f13_screen": AuditSpec(
        "f13_screen", "q237_audit", AUDIT_PART, 0.125, 1, False,
        "F-13's stage-1 screen on the fast evaluator, were a row to adopt it (E-336 (1); Q-246, not adopted): one lane "
        "in eight re-run on F-13's replay and compared at tolerance zero, at least one audited lane -- every fast lane "
        "a design's (the baselines run on the replay), so at least one audited lane a design's"),
    "f13_screen_64": AuditSpec(
        "f13_screen_64", "q237_audit", AUDIT_PART, 1.0 / 64.0, 1, False,
        "Q-247 item 8 (E-339 (4)): F-13's stage-1 screen on the fast evaluator with the smaller standing audit, were "
        "the lead to choose it from the pilot's measured T: one lane in 64 re-run on F-13's replay and compared at "
        "tolerance zero, at least one audited lane, every fast lane a design's; not adopted by the draft"),
    "tests": AuditSpec("tests", "tests", _tests_part(), 0.5, 2, True, "the unit tests' clean audit"),
    "tests_all": AuditSpec("tests_all", "tests", _tests_part(), 1.0, 1, True,
                           "Q-238: the unit tests' full comparison through the audit (share one: every lane)"),
    "tests_min1": AuditSpec("tests_min1", "tests", _tests_part(), 0.5, 1, True,
                            "the unit tests' planted defects (each refused by the audit)"),
    "tests_tiny": AuditSpec("tests_tiny", "tests", _tests_part(), 1e-9, 1, True,
                            "the lane count's positive control: a share that audits almost nothing"),
})
#: each spec's fields as declared, an immutable copy taken at import (E-328 B2-1): `declared` holds a spec to it, so a
#: frozen spec altered in place (`object.__setattr__`) is refused at its use
_DECLARED: tuple = tuple((k, astuple(v)) for k, v in AUDIT_SPECS.items())


def spec(name: str) -> AuditSpec:
    """The declared spec `name`; refused for any other value (a literal seed, an int, an undeclared name)."""
    if not isinstance(name, str) or name not in AUDIT_SPECS:
        raise AuditSeedRefused(f"REFUSED (m-8): the audit takes a declared spec of extended.topstep_seeds.AUDIT_SPECS "
                               f"({sorted(AUDIT_SPECS)}), not {type(name).__name__} {name!r}")
    return AUDIT_SPECS[name]


def declared(sp: object) -> AuditSpec:
    """`sp` itself if it is a declared spec -- the very object `AUDIT_SPECS` holds under its name, its fields as
    declared at import, its share in (0, 1] and its least count at least one; refused otherwise (E-328 B2-1: the audit
    reads its share, least count, part and seed from here at each use, never from a copy its caller could change)."""
    name = getattr(sp, "name", None)
    if type(sp) is not AuditSpec or not isinstance(name, str) or AUDIT_SPECS.get(name) is not sp:
        raise AuditSeedRefused(f"REFUSED (E-328 B2-1): {sp!r} is not a declared spec of AUDIT_SPECS")
    if dict(_DECLARED).get(name) != astuple(sp):
        raise AuditSeedRefused(f"REFUSED (E-328 B2-1): the spec {name!r} differs from its declaration")
    if not (0.0 < float(sp.share) <= 1.0) or int(sp.min_lanes) < 1:
        raise AuditSeedRefused(f"REFUSED (E-328 B2-1): the spec {name!r}'s share or least count is out of range")
    return sp


def check_specs() -> None:
    """Every spec's role is this block's or the tests', its tests flag agrees with its role, its share in (0, 1] and its
    least count at least one."""
    for k, s in AUDIT_SPECS.items():
        if k != s.name:
            raise AuditSeedRefused(f"REFUSED: the spec {k!r} is named {s.name!r}")
        if s.role != "tests" and s.role not in ROLES:
            raise AuditSeedRefused(f"REFUSED (m-8): the spec {k!r} reads the role {s.role!r}: an audit's role is Q-237's "
                                   "audit block's or the tests', never a role that plants or reads a design")
        if (s.role == "tests") != bool(s.tests_only):
            raise AuditSeedRefused(f"REFUSED (m-8): the spec {k!r}'s tests flag disagrees with its role")
        if s.role != "tests" and int(s.part) != AUDIT_PART:
            raise AuditSeedRefused(f"REFUSED: the spec {k!r} draws outside the block's part")
        if not (0.0 < float(s.share) <= 1.0) or int(s.min_lanes) < 1:
            raise AuditSeedRefused(f"REFUSED: the spec {k!r}'s share is in (0, 1] and its least count at least 1")


check_specs()

__all__ = ["TASK", "Q237_AUDIT", "ROLES", "STATUS", "BLOCK", "AUDIT_PART", "AUDIT_KIND", "AuditSeedRefused",
           "AuditSeed", "issue", "is_issued", "AuditSpec", "AUDIT_SPECS", "spec", "declared", "check_specs"]

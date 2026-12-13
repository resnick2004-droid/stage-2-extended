"""Q-237 (E-323 (3) m-8): the standing audit's declared specs and its own seed block (`extended/topstep_seeds.py`).

- The block's seed is written in one file only (`extended/topstep_seeds.py`): no other tracked or untracked text file of
  this tree holds its literal, the vendored snapshot included; it lies in neither H3's nor H4's block.
- It is issued only by `topstep_seeds.issue`, carrying its role; a plain integer is not an issued seed.
- Every spec's role is the block's or the tests'; the tests' specs are flagged tests-only; no spec reads a role of H3's,
  H3-D's or H4's block (none plants or reads a design); shares in (0, 1], least counts at least one.
- `Audit` takes a declared spec's name only (an int, a literal seed, an undeclared name refused) and reads its role,
  share and least count from the spec.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from extended import three_way_seeds as S
from extended import topstep_audit as TA
from extended import topstep_seeds as TS

pytestmark = pytest.mark.records  # Q-240: reads a records file (scripts/records_scan.py)


ROOT = Path(__file__).resolve().parent.parent
OWN = "extended/topstep_seeds.py"


def _tree_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True,
                         cwd=str(ROOT), timeout=300)
    assert out.returncode == 0, out.stderr
    return [x for x in out.stdout.splitlines() if x]


def test_the_block_is_written_in_its_own_file_only():
    lit = str(int(TS.Q237_AUDIT))
    holders = []
    for rel in _tree_files():
        p = ROOT / rel
        try:
            if p.is_file() and p.stat().st_size < 50_000_000 and lit in p.read_text(encoding="utf-8", errors="ignore"):
                holders.append(rel)
        except OSError:
            continue
    assert holders == [OWN], holders


def _folder():
    """H3's arithmetic fold (`tests/test_three_way_design.py`'s `_Folder`), loaded under its own name."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("_q237_h3_design_fold", ROOT / "tests" / "test_three_way_design.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod._Folder


def _fold_hits(folder, source: str) -> list[int]:
    import ast
    import warnings

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(source)
    except SyntaxError:
        return []
    f = folder(set(int(v) for v in TS.BLOCK))
    f.visit(tree)
    return sorted(set(f.lines))


def test_the_block_is_built_by_arithmetic_nowhere_and_bound_only_in_its_file():
    """Every `.py` of the tree (tracked and untracked), folded: the block's value is bound or built only in its own
    file (where it is written); a planted construction is found (the positive control)."""
    folder = _folder()
    found = []
    for rel in _tree_files():
        if rel.endswith(".py") and (ROOT / rel).is_file():
            if _fold_hits(folder, (ROOT / rel).read_text(encoding="utf-8", errors="replace")):
                found.append(rel)
    assert found == [OWN], found
    head, tail = divmod(int(TS.Q237_AUDIT), 10)
    assert _fold_hits(folder, f"P = {head}\nS = P * 10 + {tail}\n") == [2]


def test_the_block_lies_outside_h3s_and_h4s():
    for v in TS.BLOCK:
        assert not S.in_block(v)
    assert int(TS.AUDIT_PART) not in set(S.PARTS.values())


def test_the_role_is_issued_only_by_its_module():
    sd = TS.issue("q237_audit")
    assert TS.is_issued(sd) and sd.role == "q237_audit"
    assert not TS.is_issued(int(sd))
    with pytest.raises(TS.AuditSeedRefused):
        TS.AuditSeed(int(sd), "q237_audit")
    for role in ("tests", "h4_sample", "h3d3_plants", "h3d_coins"):
        with pytest.raises(TS.AuditSeedRefused):
            TS.issue(role)


def test_every_spec_reads_the_block_or_the_tests_role_never_a_design_role():
    TS.check_specs()
    design_roles = set(S.ROLES) | set(S.H4_ROLES)
    for name, sp in TS.AUDIT_SPECS.items():
        assert sp.role == "tests" or sp.role in TS.ROLES, name
        assert sp.role == "tests" or sp.role not in design_roles, name
        assert sp.tests_only == (sp.role == "tests"), name
        assert 0.0 < sp.share <= 1.0 and sp.min_lanes >= 1, name
    assert not TS.AUDIT_SPECS["q237_identity_rate"].tests_only


def test_an_undeclared_spec_and_a_literal_are_refused():
    for bad in (int(S.issue("tests")), int(TS.issue("q237_audit")), TS.issue("q237_audit"), "no_such_spec",
                S.issue("tests"), None):
        with pytest.raises(TS.AuditSeedRefused):
            TA.Audit(bad)


def test_the_audit_reads_its_role_share_and_count_from_the_spec():
    au = TA.Audit("q237_identity_rate")                  # under pytest: a non-tests spec is admitted too
    sp = TS.AUDIT_SPECS["q237_identity_rate"]
    assert au.share == sp.share and au.min_lanes == sp.min_lanes and au.sample_part == sp.part
    assert TS.is_issued(au.sample_seed) and au.sample_seed.role == "q237_audit"
    t = TA.Audit("tests")
    assert S.is_issued(t.sample_seed) and t.sample_seed.role == "tests"


def test_the_spec_table_is_read_only_and_an_altered_spec_is_refused():
    """E-328 B2-1: no spec is replaced in the table, and a spec altered in place (past its frozen dataclass) is refused
    at its use by `declared` -- and so by `Audit`."""
    import dataclasses

    sp = TS.AUDIT_SPECS["q237_identity_rate"]
    with pytest.raises(TypeError):
        TS.AUDIT_SPECS["q237_identity_rate"] = dataclasses.replace(sp, share=1e-12)   # type: ignore[index]
    assert TS.declared(sp) is sp
    with pytest.raises(TS.AuditSeedRefused):
        TS.declared(dataclasses.replace(sp))                     # an equal copy is not the declared object
    was = sp.share
    object.__setattr__(sp, "share", 1e-12)
    try:
        with pytest.raises(TS.AuditSeedRefused):
            TS.declared(sp)
        with pytest.raises(TS.AuditSeedRefused):
            TA.Audit("q237_identity_rate")
    finally:
        object.__setattr__(sp, "share", was)
    assert TS.declared(sp) is sp


def test_q246_the_f13_screen_spec_is_e336s_and_refuses_a_run_auditing_no_lane():
    """E-336 (1), written by Q-246: role `q237_audit`, share one in eight, at least one audited lane (every fast lane a
    design's); the Audit reads it from the table, and a run that audits no lane is refused at the exit."""
    sp = TS.AUDIT_SPECS["f13_screen"]
    assert (sp.name, sp.role, sp.part, sp.share, sp.min_lanes, sp.tests_only) == (
        "f13_screen", "q237_audit", TS.AUDIT_PART, 0.125, 1, False)
    assert TS.declared(sp) is sp
    au = TA.Audit("f13_screen")
    assert au.share == 0.125 and au.min_lanes == 1 and au.sample_part == TS.AUDIT_PART
    assert TS.is_issued(au.sample_seed) and au.sample_seed.role == "q237_audit"
    with pytest.raises(TA.AuditRefused, match="0 lanes audited"):
        with TA.Audit("f13_screen"):
            pass

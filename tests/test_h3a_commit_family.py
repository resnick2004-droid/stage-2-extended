"""Synthetic unit tests for E-306 in `scripts/h3a_run.py`: the start-up commit check (c2 m-6) bound to the part's
report family.

A report's inputs come from one commit (`h3a_report.verify_inputs`, at the report, unchanged); the start-up check is
its early form, so a part is bound to the outputs of its own report's family alone: A1, A2 and `h3a_summary`; A3's
slots and `h3a_a3_summary`; A4's slots and `h3a_a4_rates`, `h3a_a4_mdl`. The manifests here are fakes (a name ->
commit map); no result is read or written. No seed is drawn.
"""
from __future__ import annotations

import ast
import sys
import types
from pathlib import Path

import pytest

from extended import h3a_report as REP
from scripts import h3a_run as HR

ROOT = Path(__file__).resolve().parent.parent
OTHER = "0" * 40


def _head() -> str:
    return HR.check_commit("HEAD", "A1", results_dir=ROOT / "no-such-folder")


def _files(d: Path, names) -> None:
    for n in names:
        (d / n).write_text("a\n1\n", encoding="utf-8")


def _manifests(commits: dict[str, str], default: str):
    """A fake manifest reader: each file's commit from `commits` (else `default`), clean."""
    return lambda f: {"git_commit": commits.get(f.name, default), "git_dirty": False}


def test_the_families_are_declared_once_and_cover_every_part() -> None:
    assert set(HR.FAMILY_OF) == set(HR.SLOT_SPEC)
    assert {HR.FAMILY_OF[p] for p in ("A1", "A2", "report")} == {"report"}
    assert {HR.FAMILY_OF[p] for p in ("A3_1", "A3_2", "report_a3")} == {"report_a3"}
    assert {HR.FAMILY_OF[p] for p in ("A4_1", "A4_2", "report_a4")} == {"report_a4"}
    fams = {f: HR.family_files(f) for f in HR.REPORT_FAMILIES}
    names = [n for v in fams.values() for n in v]
    assert len(names) == len(set(names))                    # no file in two families
    assert {"h3a_a1.csv", "h3a_a1_h019.csv", "h3a_a2_premises.csv", "h3a_summary.csv",
            "h3a_summary_per_history.csv"} <= fams["report"]
    assert {"h3a_a4_1_h000.csv", "h3a_a4_2_h009_p1.csv", "h3a_a4_rates.csv", "h3a_a4_mdl.csv"} <= fams["report_a4"]
    assert {f"h3a_a3_1_h{h:03d}.csv" for h in range(0, 100, HR.A3_BLOCK)} <= fams["report_a3"]
    assert "h3a_a4_1_h000.csv" not in fams["report"] and "h3a_a1.csv" not in fams["report_a4"]


def test_each_reports_declared_outputs_are_the_names_main_writes() -> None:
    """The report outputs in `REPORT_FAMILIES` are exactly the names `main`'s sink writes (read from its syntax
    tree, not from the constant)."""
    tree = ast.parse((ROOT / "scripts" / "h3a_run.py").read_text(encoding="utf-8"))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    written = {c.args[1].value for c in ast.walk(main) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
               and c.func.id == "sink" and len(c.args) > 1 and isinstance(c.args[1], ast.Constant)}
    declared = {o for spec in HR.REPORT_FAMILIES.values() for o in spec["outputs"]}
    assert written == declared


def _assert_family_rule(mod, tmp_path: Path) -> None:
    """The ruling's cases, on module `mod` (the runner or a mutant)."""
    head = _head()
    d = tmp_path / "results"
    d.mkdir(exist_ok=True)
    for f in d.iterdir():
        f.unlink()
    a4 = ["h3a_a4_1_h000.csv", "h3a_a4_1_premises.csv", "h3a_a4_rates.csv", "h3a_a4_mdl.csv"]
    _files(d, a4 + ["h3a_a1.csv"])
    # A1 at X beside A4's files from another commit: passes
    other_a4 = {n: OTHER for n in a4}
    assert mod.check_commit("HEAD", "A1", results_dir=d, read_manifest=_manifests(other_a4, head)) == head
    # A1 at X beside an A2 file from another commit, and beside an h3a_summary from another: refused
    for name in ("h3a_a2_h003.csv", "h3a_summary.csv"):
        _files(d, [name])
        with pytest.raises(REP.H3ReportRefused, match=f"{name} was written from"):
            mod.check_commit("HEAD", "A1", results_dir=d, read_manifest=_manifests({**other_a4, name: OTHER}, head))
        (d / name).unlink()
    # report_a4 on a mixed A4 family: refused; on one commit: passes
    _files(d, ["h3a_a4_2_h005.csv"])
    with pytest.raises(REP.H3ReportRefused, match="h3a_a4_2_h005.csv was written from"):
        mod.check_commit("HEAD", "report_a4", results_dir=d, read_manifest=_manifests({"h3a_a4_2_h005.csv": OTHER},
                                                                                      head))
    assert mod.check_commit("HEAD", "report_a4", results_dir=d, read_manifest=_manifests({}, head)) == head
    # A4_2 at X beside the stop's family from another commit: passes
    assert mod.check_commit("HEAD", "A4_2", results_dir=d, read_manifest=_manifests({"h3a_a1.csv": OTHER}, head)) \
        == head


def test_a_part_is_bound_to_its_own_report_family(tmp_path) -> None:
    _assert_family_rule(HR, tmp_path)


def test_a_part_in_no_family_and_a_wrong_head_refuse(tmp_path) -> None:
    with pytest.raises(REP.H3ReportRefused, match="no report family"):
        HR.check_commit("HEAD", "A5", results_dir=tmp_path)
    with pytest.raises(REP.H3ReportRefused, match="not the named commit"):
        HR.check_commit(REP.H3_BUILD_COMMIT, "A1", results_dir=tmp_path)


def _mutant(name: str, old: str, new: str, monkeypatch) -> types.ModuleType:
    src = (ROOT / "scripts" / "h3a_run.py").read_text(encoding="utf-8")
    assert src.count(old) == 1, name
    mod = types.ModuleType(f"h3a_run_family_mutant_{name}")
    mod.__file__ = str(ROOT / "scripts" / "h3a_run.py")
    monkeypatch.setitem(sys.modules, mod.__name__, mod)
    exec(compile(src.replace(old, new), mod.__file__, "exec"), mod.__dict__)
    return mod


@pytest.mark.parametrize("name, old, new", [
    ("checks_no_family", "    names = family_files(FAMILY_OF[part])\n", "    names = frozenset()\n"),
    ("checks_the_wrong_family", "    names = family_files(FAMILY_OF[part])\n",
     "    names = family_files(\"report_a4\")\n"),
    ("checks_every_family", "    names = family_files(FAMILY_OF[part])\n",
     "    names = frozenset().union(*(family_files(f) for f in REPORT_FAMILIES))\n"),
])
def test_each_mutant_fails_the_family_rule(name, old, new, monkeypatch, tmp_path) -> None:
    mod = _mutant(name, old, new, monkeypatch)
    with pytest.raises((AssertionError, pytest.fail.Exception, REP.H3ReportRefused)):
        _assert_family_rule(mod, tmp_path)

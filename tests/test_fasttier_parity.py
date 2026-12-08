"""Q-266a: the fast tier's darwin-win32 parity check (`extended/fasttier_parity.py`, its plugin
`extended/fasttier_parity_plugin.py`, the script `identity/fasttier_parity.py`).

Tested, on synthetic records and a throwaway pytest project only (no bars, no result, no run of the real tier):
the selection is the hook's (`scripts/pre-commit`'s FAST_TIER, `scripts/fasttier_xdist.py`'s base and dist); the
verdict lines stay inside the Mac's check route (at most `VERDICTS_MAX` lines, none shrunk) and are **parsed back by
the compare** -- plainly, as the agent ships them in `run.json` (scrubbed and masked objects) and in `run.log`
(scrubbed and masked text, a masked bare number not JSON) -- with every hash intact; **each kind of planted
difference is reported** and only an exact match stands; **the collected-id hash changes when one id is added**; the
plugin records each outcome and reason, serially and under xdist alike; the run writes nothing in the checkout, strips
run_clean's markers, and says when a test dirtied the tree; the script's exit codes; the platform scan.

The red team's cycle 1 on Q-266a (its note, outside the repository): **B-1** a test that reaches a platform branch is
listed in `platform_branch` and never vouched for, its outcomes equal or not (a planted tree: an `os.name` branch and
the tests that reach it by import, through a helper, a relative import, a package, the conftest, a name; the red
team's named cases in the real tree); **B-2** two sides of one platform, or swapped, never stand; **m-1** a selection
other than the hook's, unequal workers, a side not under run_clean; **m-2** git's repository variables never reach the
tool's git; **m-3/m-4** the docstring's differences, bytecode off; the scan's exactness and its digest.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import fasttier_xdist as X  # noqa: E402
import mac_agent as AG  # noqa: E402
from extended import fasttier_parity as FP  # noqa: E402
from extended import fasttier_parity_plugin as FPP  # noqa: E402
from extended import mac_assignments as MA  # noqa: E402
from extended import mac_checks as MC  # noqa: E402

LIMIT = 300
CLI = ROOT / "identity" / "fasttier_parity.py"


def _load_cli():
    """The script as a module; the process's `sys.dont_write_bytecode`, which the script sets, restored after."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("fasttier_parity_cli", CLI)
    mod = importlib.util.module_from_spec(spec)
    was = sys.dont_write_bytecode
    try:
        spec.loader.exec_module(mod)
        mod.set_bytecode = sys.dont_write_bytecode
    finally:
        sys.dont_write_bytecode = was
    return mod


# ------------------------------------------------------------------------------------------------ synthetic records

PLAT_PC = {"sys_platform": "win32", "os_name": "nt", "machine": "AMD64", "python": "3.12.7", "implementation": "cpython",
           "packages": {"numpy": "2.1.3", "pytest": "9.1.1"}, "packages_sha256": "a" * 64}
PLAT_MAC = {"sys_platform": "darwin", "os_name": "posix", "machine": "arm64", "python": "3.12.7",
            "implementation": "cpython", "packages": {"numpy": "2.1.3", "pytest": "9.1.1"}, "packages_sha256": "a" * 64}
COMMIT, TREE = "c" * 40, "d" * 40
#: a scan's summary: one test file reaches a platform branch
BRANCH = {"files": ["tests/test_f2.py"], "files_sha256": FP.sha256_text("tests/test_f2.py"), "sites": 3,
          "sites_sha256": "b" * 64}


def ids(n_files: int = 3, per: int = 4, extra: tuple[str, ...] = ()) -> list[str]:
    out = [f"tests/test_f{i}.py::test_{j}" for i in range(n_files) for j in range(per)]
    return out + list(extra)


#: node ids a ship would alter: a level-like parameter (masked) and a long integer (scrubbed)
ODD = ("tests/test_f0.py::test_level[15000.25]", "tests/test_f1.py::test_big[123456]")


def record(collected=None, outcomes=None, reasons=None, platform=None, branch=None, **run) -> FP.Record:
    collected = list(collected if collected is not None else ids(extra=ODD))
    out = {nid: "passed" for nid in collected}
    out.update(outcomes or {})
    base = {"commit": COMMIT, "tree": TREE, "clean_before": True, "clean_after": True, "changed": "",
            "selection": FP.FAST_TIER, "workers": 1, "clean_run": True, "minutes": 12.5, "exitstatus": 0, "pytest_exit": 0,
            "env_removed": [], "pytest_summary": "x passed", "report": "written"}
    base.update(run)
    return FP.Record(platform=dict(platform or PLAT_PC), run=base, collected=collected, outcomes=out,
                     reasons=dict(reasons or {}), branch=json.loads(json.dumps(BRANCH if branch is None else branch)))


SKIP = "tests/test_f2.py::test_1"
XF = "tests/test_f2.py::test_2"


def pair_records(**mac_changes):
    """A PC record and the Mac's same record, with one skip and one xfail on both sides."""
    common = dict(outcomes={SKIP: "skipped", XF: "xfailed"},
                  reasons={SKIP: "the atlas is not copied", XF: "xfail: a known gap"})
    pc = record(platform=PLAT_PC, **common)
    mac = record(platform=PLAT_MAC, **common)
    return mac, pc


def as_text(lines: list[dict]) -> list[str]:
    """The lines as the script prints them."""
    return ["fasttier_parity: a header"] + [json.dumps(x, sort_keys=True) for x in lines]


def via_run_json(lines: list[dict]) -> list[dict]:
    """The lines as the agent puts them in run.json (`scripts/mac_agent.py` check_package): the last VERDICTS_MAX,
    each shrunk, scrubbed and masked."""
    vs = MC.verdict_lines(as_text(lines))[-MC.VERDICTS_MAX:]
    return [MC.mask_obj(AG.scrub_obj(MC.shrink(v)))[0] for v in vs]


def via_run_log(lines: list[dict]) -> list[str]:
    """The lines as the agent ships them in run.log: each text line scrubbed, then masked."""
    return [MC.mask_text(AG.scrub(x))[0] for x in as_text(lines)]


def side(rec: FP.Record, how: str = "plain") -> FP.Side:
    lines = FP.build_lines(rec)
    items = {"plain": as_text, "json": via_run_json, "log": via_run_log}[how](lines)
    return FP.parse_side(items)


# ------------------------------------------------------------------------------------------------ the selection

def test_the_selection_and_command_are_the_hooks():
    hook = (SCRIPTS / "pre-commit").read_text(encoding="utf-8")
    got = re.findall(r'^FAST_TIER="([^"]+)"$', hook, re.M)
    assert got == [FP.FAST_TIER]
    cmd = FP.tier_command(Path("r.json"), python="py")
    assert tuple(cmd[1:1 + len(X.BASE)]) == X.BASE and cmd[len(X.BASE) + 1:len(X.BASE) + 3] == ["-m", FP.FAST_TIER]
    assert "-n" not in cmd and ["-p", "no:cacheprovider"] == cmd[len(X.BASE) + 3:len(X.BASE) + 5]
    assert cmd[-4:] == ["-p", FP.PLUGIN, FP.REPORT_OPTION, "r.json"]
    par = FP.tier_command(Path("r.json"), workers=3, python="py")
    assert par[-4:] == ["-n", "3", "--dist", X.DIST] and par[:-4] == cmd
    assert FPP.OPTION == FP.REPORT_OPTION and FP.PLUGIN == "extended.fasttier_parity_plugin"


def test_the_shipping_constants_are_the_agents():
    assert FP.LONG_INT.pattern == AG._LONG_INT.pattern
    assert FP.MAX_LINES == MC.VERDICTS_MAX and FP.LINE_CHARS < MC.VERDICT_CHARS
    assert MC.LEVEL in FP.SHIPPED_TOKENS and "<n>" in FP.SHIPPED_TOKENS
    assert AG.scrub("x 123456 y") == "x <n> y"                       # the token the scrub writes


def test_the_check_command_passes_the_schema_because_its_script_is_reviewed(monkeypatch):
    """Q-278: the script is in CHECK_SCRIPTS (the review row, Q-265 m-3), so the check command parses; removing it
    from the table (the mutant) refuses with `has no review row`."""
    entry = {"name": "q266a-mac-parity", "commit": "7ed79fb6e5a8179311548e3574f76a503b38a115",
             "command": "python identity/fasttier_parity.py --workers 1", "hours": 6.0, "mem_gb": 2.0, "task": "Q-266a",
             "outputs": []}
    text = json.dumps({"version": 1, "about": "x", "runs": [entry], "failures_acknowledged": []})
    assert "identity/fasttier_parity.py" in MA.CHECK_SCRIPTS
    run = MA.parse(text).runs[0]
    assert run.is_check and run.command == entry["command"]
    src = Path(MA.__file__).read_text(encoding="utf-8")
    assert "Q266A_REDTEAM_2026-12-06" in src and "Q266A_REREAD_REDTEAM_2026-12-07" in src and "carries no supply" in src
    monkeypatch.setattr(MA, "CHECK_SCRIPTS", tuple(x for x in MA.CHECK_SCRIPTS if x != "identity/fasttier_parity.py"))
    with pytest.raises(MA.AssignmentError, match="has no review row"):
        MA.parse(text)


# ------------------------------------------------------------------------------------------------ the lines

def test_the_lines_parse_back_plainly_every_field_kept():
    mac, pc = pair_records()
    lines = FP.build_lines(pc)
    assert [x["part"] for x in lines] == ["platform", "run", "collected", "files", "platform_branch", "not_passed",
                                          "verdict"]
    assert all(x["check"] == FP.CHECK for x in lines) and lines[-1]["holds"] is True
    s = FP.parse_side(as_text(lines))
    assert not s.problems and s.files_complete and s.listing_complete
    assert s.collected["ids_sha256"] == FP.ids_sha256(pc.collected)
    assert s.collected["outcomes_sha256"] == FP.outcomes_sha256(pc.outcomes)
    assert s.collected["count"] == len(pc.collected) and sum(int(v[0]) for v in s.files.values()) == len(pc.collected)
    assert s.not_passed == {SKIP: ("skipped", "the atlas is not copied"), XF: ("xfailed", "xfail: a known gap")}
    assert s.run["commit"] == COMMIT and s.platform["sys_platform"] == "win32" and s.verdict["verdict"] == "PASSED"
    assert s.branch_files == {"tests/test_f2.py"} and s.branch["files_sha256"] == BRANCH["files_sha256"]


@pytest.mark.parametrize("how", ["json", "log"])
def test_the_lines_survive_the_macs_route_and_the_compare_stands_on_an_exact_match(how):
    """The Mac's side shipped (run.json's objects, or run.log's text, scrubbed and masked; a collected count in the
    level band masked), the PC's plain: every hash intact, every listed id matched, the compare stands."""
    many = ids(n_files=3, per=4, extra=ODD + tuple(f"tests/test_big{k % 3}.py::test_n[{k}]" for k in range(6000)))
    common = dict(collected=many, outcomes={SKIP: "skipped", ODD[0]: "skipped"},
                  reasons={SKIP: "needs C:/data 123456", ODD[0]: "at 17500 points"})
    mac, pc = record(platform=PLAT_MAC, **common), record(platform=PLAT_PC, **common)
    ms, ps = side(mac, how), side(pc, "plain")
    assert not ms.problems and ms.files_complete and ms.listing_complete
    assert ms.collected["count"] == MC.LEVEL                          # the count is in the band: masked
    assert ms.collected["ids_sha256"] == ps.collected["ids_sha256"] == FP.ids_sha256(many)
    assert ms.collected["outcomes_sha256"] == ps.collected["outcomes_sha256"]
    assert sum(int(v[0]) for v in ms.files.values()) == len(many) and ms.files == ps.files
    assert set(ms.not_passed) == {SKIP, FP.shipped(ODD[0])} and FP.shipped(ODD[0]) != ODD[0]
    assert ms.not_passed == ps.not_passed                              # the PC's put through the same steps
    rep = FP.compare(ms, ps)
    assert rep.stands and not rep.differences and not rep.uncovered, rep.lines()
    assert [k for k, _ in rep.notes] == ["platform", "platform"]       # darwin / arm64: notes, never a difference
    assert rep.platform_branch == ["tests/test_f2.py"]                 # B-1: beside, never vouched
    assert rep.vouched_files == ["tests/test_big0.py", "tests/test_big1.py", "tests/test_big2.py", "tests/test_f0.py",
                                 "tests/test_f1.py"]
    assert rep.vouches(ODD[0]) and not rep.vouches(SKIP) and not rep.vouches("tests/test_f2.py::test_0")
    last = json.loads(rep.lines()[-1])
    assert last["stands"] is True and last["outcome_parity"] is True and last["differences"] == 0
    assert last["platform_branch_files"] == 1 and last["platform_branch_tests"] == 4 and last["vouched_files"] == 5


def test_a_digest_of_digits_only_survives_the_scrub_and_the_mask():
    for t in ('"h1234567890123456"', "h1234567890123456", '["tests/a.py", [12, "h0000000000000000"]]'):
        assert AG.scrub(t) == t and MC.mask_text(t)[0] == t
    assert AG.scrub('"1234567890123456"') != '"1234567890123456"'      # without the letter it would be scrubbed
    d = FP.file_digests(["tests/a.py::t"])
    assert d["tests/a.py"][1].startswith(FP.DIGEST_PREFIX) and len(d["tests/a.py"][1]) == 1 + FP.DIGEST_HEX


def test_requote_quotes_bare_tokens_only():
    line = '{"a": <level>, "b": [<n>, 3], "c": "x <level> y", "d": "q\\"<n>"}'
    assert json.loads(FP._requote(line)) == {"a": "<level>", "b": ["<n>", 3], "c": "x <level> y", "d": 'q"<n>'}


def test_the_limits_hold_for_a_large_listing():
    """30 000 tests over 400 files, 3 000 not passed with long reasons: at most VERDICTS_MAX lines, none longer
    than LINE_CHARS (so none shrunk by the agent), the listing flagged incomplete, the verdict not holding, and the
    compare of two such sides saying a truncated listing hides where they differ."""
    coll = [f"tests/test_{i:03d}.py::test_case_number_{j}" for i in range(400) for j in range(75)]
    bad = {nid: "skipped" for nid in coll[::10]}
    rec = record(collected=coll, outcomes=bad, reasons={nid: "a long reason " * 30 for nid in bad}, platform=PLAT_MAC)
    lines = FP.build_lines(rec)
    assert len(lines) <= MC.VERDICTS_MAX and all(len(json.dumps(x, sort_keys=True)) <= FP.LINE_CHARS for x in lines)
    assert all(MC.shrink(x) == x for x in lines)
    v = lines[-1]
    assert v["part"] == "verdict" and v["holds"] is False and v["listing_complete"] is False
    s = FP.parse_side(as_text(lines))
    assert not s.problems and not s.listing_complete and len(s.not_passed) < len(bad)
    other = dict(bad)
    other[coll[-1]] = "skipped"                                       # an unlisted difference
    s2 = FP.parse_side(as_text(FP.build_lines(record(collected=coll, outcomes=other))))
    rep = FP.compare(s, s2)                    # no reasons on s2: its listing fits whole, s's is cut off
    assert s2.listing_complete and rep.kinds() == ["outcome (unlisted)", "exit"] and not rep.stands, rep.kinds()[:5]
    assert rep.vouched_files == []                                    # nothing vouched when the sides do not stand
    assert rep.differences[1][1].startswith("the Mac's tier did not pass")   # s: its listing incomplete
    assert any("truncated" in t for k, t in rep.differences if k == "outcome (unlisted)")


# ------------------------------------------------------------------------------------------------ the hash

def test_the_collected_id_hash_changes_when_one_id_is_added():
    base = ids()
    h = FP.ids_sha256(base)
    assert h == hashlib.sha256(chr(10).join(sorted(base)).encode("utf-8")).hexdigest()   # computed apart
    assert FP.ids_sha256(base + ["tests/test_zz.py::test_last"]) != h                 # an id that sorts last
    assert FP.ids_sha256(list(reversed(base))) == h                    # order-free
    assert FP.ids_sha256(base + ["tests/test_f0.py::test_new"]) != h
    assert FP.ids_sha256(base[:-1]) != h
    d0, d1 = FP.file_digests(base), FP.file_digests(base + ["tests/test_f0.py::test_new"])
    assert [f for f in d0 if d0[f] != d1[f]] == ["tests/test_f0.py"] and d1["tests/test_f0.py"][0] == 5
    o = {nid: "passed" for nid in base}
    assert FP.outcomes_sha256(o) != FP.outcomes_sha256({**o, base[0]: "skipped"})


# ------------------------------------------------------------------------------------------------ planted differences

def _diff(mac: FP.Record, pc: FP.Record, how: str = "json") -> FP.Report:
    rep = FP.compare(side(mac, how), side(pc, "plain"))
    assert not rep.stands
    return rep


@pytest.mark.parametrize("key,value,kind", [("commit", "e" * 40, "commit"), ("tree", "f" * 40, "tree"),
                                            ("selection", "not slow", "selection"), ("clean_after", False, "dirty"),
                                            ("clean_before", False, "dirty"), ("workers", 2, "workers"),
                                            ("clean_run", False, "clean run"), ("clean_run", None, "clean run")])
def test_a_planted_run_difference_is_reported(key, value, kind):
    mac, pc = pair_records()
    mac.run[key] = value
    rep = _diff(mac, pc)
    assert kind in rep.kinds(), rep.lines()
    assert rep.vouched_files == [] and not rep.vouches("tests/test_f0.py::test_0")


def test_a_planted_extra_id_names_its_file():
    mac, pc = pair_records()
    mac.collected.append("tests/test_f1.py::test_extra")
    mac.outcomes["tests/test_f1.py::test_extra"] = "passed"
    rep = _diff(mac, pc)
    words = dict(rep.differences)["collected"]
    assert "files collected differently" in words and "tests/test_f1.py ['6', 'h" in words and "vs ['5', 'h" in words
    mac2, pc2 = pair_records()
    mac2.collected.append("tests/test_only_mac.py::test_x")
    mac2.outcomes["tests/test_only_mac.py::test_x"] = "passed"
    words2 = dict(_diff(mac2, pc2).differences)["collected"]
    assert "files only the Mac collected: tests/test_only_mac.py" in words2


def test_a_planted_failure_is_an_outcome_difference_and_an_exit():
    mac, pc = pair_records()
    nid = "tests/test_f0.py::test_0"
    mac.outcomes[nid], mac.reasons[nid] = "failed", "call: AssertionError: assert 1 == 2"
    mac.run["exitstatus"] = 1
    rep = _diff(mac, pc)
    assert {"outcome", "exit"} <= set(rep.kinds()) and "outcome (unlisted)" not in rep.kinds()
    assert any(nid in t and "failed on the Mac, passed on the PC" in t for k, t in rep.differences if k == "outcome")
    assert rep.uncovered == [nid]


@pytest.mark.parametrize("where", ["mac", "pc"])
def test_a_planted_platform_only_skip_is_named_and_uncovered_when_on_the_mac(where):
    mac, pc = pair_records()
    nid = "tests/test_f1.py::test_3"
    r = mac if where == "mac" else pc
    r.outcomes[nid], r.reasons[nid] = "skipped", "psapi is Windows only"
    rep = _diff(mac, pc)
    assert rep.kinds() == ["platform-only skip"], rep.lines()
    who = "the Mac" if where == "mac" else "the PC"
    assert f"{nid}: skipped on {who} only ('psapi is Windows only')" in rep.differences[0][1]
    assert rep.uncovered == ([nid] if where == "mac" else [])


def test_a_planted_missing_chunk_is_incomplete():
    mac, pc = pair_records()
    lines = [x for x in FP.build_lines(mac) if x["part"] != "files"]
    rep = FP.compare(FP.parse_side(as_text(lines)), side(pc))
    assert "incomplete" in rep.kinds() and not rep.stands
    two = FP.build_lines(mac)
    rep2 = FP.compare(FP.parse_side(as_text([x for x in two if x["part"] != "verdict"])), side(pc))
    assert any(k == "incomplete" and "0 verdict line(s)" in t for k, t in rep2.differences)


def test_a_different_skip_reason_or_platform_is_a_note_only():
    mac, pc = pair_records()
    mac.reasons[SKIP] = "the atlas is absent here"
    mac.platform["packages"] = {"numpy": "2.2.0", "pytest": "9.1.1"}
    rep = FP.compare(side(mac, "json"), side(pc))
    assert rep.stands and not rep.differences
    kinds = [k for k, _ in rep.notes]
    assert "skip reason" in kinds and "packages" in kinds and "platform" in kinds


def test_a_tier_that_failed_on_both_sides_alike_does_not_stand():
    mac, pc = pair_records()
    for r in (mac, pc):
        r.outcomes["tests/test_f0.py::test_0"], r.run["exitstatus"] = "failed", 1
    rep = FP.compare(side(mac), side(pc))
    assert rep.kinds() == ["exit", "exit"] and not rep.stands


# ------------------------------------------------------------------------------------------------ the files

def test_load_side_reads_run_json_and_a_log(tmp_path):
    mac, pc = pair_records()
    rj = tmp_path / "run.json"
    rj.write_text(json.dumps({"run": "x", "check": {"verdicts": via_run_json(FP.build_lines(mac))}}), encoding="utf-8")
    log = tmp_path / "pc.log"
    log.write_text("host: pc (win32)\n" + "\n".join(as_text(FP.build_lines(pc))) + "\nEXIT 0\n", encoding="utf-8")
    rl = tmp_path / "run.log"
    rl.write_text("\n".join(via_run_log(FP.build_lines(mac))) + "\n", encoding="utf-8")
    for m in (rj, rl):
        assert FP.compare(FP.load_side(m), FP.load_side(log)).stands
    cli = _load_cli()
    assert cli.main(["--compare", str(rj), str(log)]) == FP.EXIT_OK
    mac.run["tree"] = "f" * 40
    rj.write_text(json.dumps({"check": {"verdicts": via_run_json(FP.build_lines(mac))}}), encoding="utf-8")
    assert cli.main(["--compare", str(rj), str(log)]) == FP.EXIT_DIFFERS
    junk = tmp_path / "junk.txt"
    junk.write_text("nothing here\n", encoding="utf-8")
    assert cli.main(["--compare", str(junk), str(log)]) == FP.EXIT_UNUSABLE


@pytest.mark.parametrize("exitstatus,report,want", [(0, "written", 0), (1, "written", 0), (2, "written", 2),
                                                    (5, "written", 2), (0, "absent", 2)])
def test_the_scripts_exit_is_whether_the_tier_ran_to_its_end(monkeypatch, capsys, exitstatus, report, want):
    cli = _load_cli()
    rec = record(exitstatus=exitstatus, report=report)
    monkeypatch.setattr(cli.FP, "run_tier", lambda root, workers=1: rec)
    monkeypatch.setattr(cli.FP, "preflight", lambda w: {"holds": True})
    assert cli.main([]) == want
    out = capsys.readouterr().out.splitlines()
    parsed = FP.read_lines(out)
    assert parsed and parsed[-1]["part"] == "verdict" and parsed[-1]["holds"] is (exitstatus == 0 and report == "written")
    assert out[0].startswith("fasttier_parity: the fast tier")


@pytest.mark.parametrize("pt,xd,workers,holds", [("9.1.1", "3.8.0", 3, True), ("9.1.1", None, 1, True),
                                                  ("9.1.1", None, 3, False), (None, "3.8.0", 1, False)])
def test_the_preflight_says_whether_the_run_can_start(pt, xd, workers, holds):
    pf = FP.preflight(workers, version=lambda d: {"pytest": pt, "pytest-xdist": xd}[d])
    assert pf["holds"] is holds and pf["preflight"] and pf["check"] == FP.CHECK
    assert MC.summary([pf], 0)["preflight"] == pf["preflight"]          # the agent names it a preflight


def test_the_script_refuses_at_once_when_the_preflight_fails(monkeypatch, capsys):
    cli = _load_cli()
    monkeypatch.setattr(cli.FP, "preflight", lambda w: {"check": FP.CHECK, "preflight": "p", "holds": False})
    monkeypatch.setattr(cli.FP, "run_tier", lambda *a, **k: pytest.fail("the tier must not start"))
    assert cli.main(["--workers", "3"]) == FP.EXIT_UNUSABLE
    assert json.loads(capsys.readouterr().out.strip())["holds"] is False


def test_child_env_strips_run_cleans_markers_and_gits_repository_variables():
    env, gone = FP.child_env({"S2X_CLEAN_RUN": "x", "S2X_RUN_ID": "y", "S2X_LOCK_HOLDER": "z", "PATH": "p",
                              "OTHER": "o", "GIT_DIR": "/elsewhere", "GIT_WORK_TREE": "/w", "GIT_CONFIG_COUNT": "1",
                              "GIT_AUTHOR_NAME": "kept"})
    assert gone == ["GIT_CONFIG_COUNT", "GIT_DIR", "GIT_WORK_TREE", "S2X_CLEAN_RUN", "S2X_LOCK_HOLDER", "S2X_RUN_ID"]
    assert env == {"PATH": "p", "OTHER": "o", "GIT_AUTHOR_NAME": "kept", "PYTHONDONTWRITEBYTECODE": "1"}


def test_the_scan_finds_platform_sites(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("import sys\nif sys.platform == 'darwin':\n    pass\nx = 1\n",
                                                   encoding="utf-8")
    (tmp_path / "conftest.py").write_text("import os\nW = os.name == 'nt'\n", encoding="utf-8")
    assert FP.scan(tmp_path) == [("conftest.py", 2, "W = os.name == 'nt'"),
                                 ("tests/test_a.py", 2, "if sys.platform == 'darwin':")]
    real = {p for p, _, _ in FP.scan(ROOT)}
    assert {"tests/test_procmem.py", "tests/test_tree_peak_memory.py", "tests/test_fasttier_xdist.py"} <= real


# ------------------------------------------------------------------------------------------------ the real plugin

PROJECT_INI = "[pytest]\naddopts = -q\nmarkers =\n    slow: s\n    heavy: h\n"
PROJECT_TESTS = '''import os
from pathlib import Path
import pytest

def test_pass():
    assert True

@pytest.mark.parametrize("k", [1, 2])
def test_param(k):
    assert k

def test_skip():
    pytest.skip("not on this machine\\nsecond line")

@pytest.mark.xfail(reason="a known gap")
def test_xfail():
    assert False

@pytest.mark.xfail
def test_xfail_no_reason():
    assert False

def test_fails():
    assert 1 == 2, "one is not two"

def test_writes():
    if os.environ.get("PARITY_MODE") == "write":
        Path("left_behind.txt").write_text("x")

def test_marker_leak():
    assert "S2X_CLEAN_RUN" not in os.environ

@pytest.mark.slow
def test_slow():
    assert False

@pytest.mark.heavy
def test_heavy():
    assert False
'''


@pytest.fixture()
def project(tmp_path) -> Path:
    """A throwaway git repository holding a pytest project, with the two plugins importable as `extended.*`."""
    p = tmp_path / "proj"
    (p / "tests").mkdir(parents=True)
    (p / "extended").mkdir()
    for f in ("fasttier_report.py", "fasttier_parity_plugin.py"):
        shutil.copyfile(ROOT / "extended" / f, p / "extended" / f)
    (p / "extended" / "__init__.py").write_text("", encoding="utf-8")
    (p / "pytest.ini").write_text(PROJECT_INI, encoding="utf-8")
    (p / "tests" / "test_proj.py").write_text(PROJECT_TESTS, encoding="utf-8")
    (p / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    env = {**_env(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t"}
    for args in (["init", "-q"], ["add", "-A"], ["-c", "core.hooksPath=", "commit", "-q", "-m", "p"]):
        subprocess.run(["git", *args], cwd=p, check=True, capture_output=True, env=env, timeout=LIMIT)
    return p


def _env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "GIT_", "S2X_"))
           and k != "PYTHONPATH"}
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1"})
    env.update(extra)
    return env


def _CLEAN(root, env):
    """A stand-in for the stamp check (n-3): the throwaway project is no run_clean checkout."""
    return None


EXPECT = {"tests/test_proj.py::test_pass": "passed", "tests/test_proj.py::test_param[1]": "passed",
          "tests/test_proj.py::test_param[2]": "passed", "tests/test_proj.py::test_skip": "skipped",
          "tests/test_proj.py::test_xfail": "xfailed", "tests/test_proj.py::test_xfail_no_reason": "xfailed",
          "tests/test_proj.py::test_fails": "failed", "tests/test_proj.py::test_writes": "passed",
          "tests/test_proj.py::test_marker_leak": "passed"}


def _check_record(rec: FP.Record, project: Path) -> None:
    assert sorted(rec.collected) == sorted(EXPECT) and rec.outcomes == EXPECT      # slow and heavy deselected
    assert rec.exitstatus == 1 and rec.run["report"] == "written"
    assert rec.reasons == {"tests/test_proj.py::test_skip": "not on this machine",
                           "tests/test_proj.py::test_xfail": "xfail: a known gap",
                           "tests/test_proj.py::test_xfail_no_reason": "xfail:",
                           "tests/test_proj.py::test_fails": "call: AssertionError: one is not two"}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=project, capture_output=True, text=True).stdout.strip()
    assert rec.run["commit"] == head and rec.run["clean_before"] and rec.run["clean_after"]
    assert rec.run["env_removed"] == ["S2X_CLEAN_RUN", "S2X_LOCK_HOLDER"] and rec.run["clean_run"] is True
    assert rec.branch["files"] == ["tests/test_proj.py"]               # its own skip: a platform-branch file
    assert not (project / ".pytest_cache").exists()


def test_run_tier_records_each_outcome_and_reason_serially(project):
    rec = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), clean_problem=_CLEAN, timeout=LIMIT)
    _check_record(rec, project)
    lines = FP.build_lines(rec)
    assert lines[-1]["verdict"] == "FAILED" and lines[-1]["holds"] is False


@pytest.mark.skipif(not X.xdist_available(), reason="pytest-xdist is not installed")
def test_run_tier_under_xdist_records_the_same(project):
    serial = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), clean_problem=_CLEAN, timeout=LIMIT)
    par = FP.run_tier(project, workers=2, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), clean_problem=_CLEAN, timeout=LIMIT)
    _check_record(par, project)
    assert par.run["workers"] == 2
    s, p = FP.parse_side(as_text(FP.build_lines(serial))), FP.parse_side(as_text(FP.build_lines(par)))
    assert s.collected["outcomes_sha256"] == p.collected["outcomes_sha256"] and s.not_passed == p.not_passed


def test_run_tier_says_when_a_test_dirtied_the_checkout(project):
    rec = FP.run_tier(project, env=_env(PARITY_MODE="write"), timeout=LIMIT)
    assert rec.run["clean_before"] is True and rec.run["clean_after"] is False
    assert "left_behind.txt" in rec.run["changed"]
    v = FP.build_lines(rec)[-1]
    assert v["holds"] is False


def test_run_tiers_git_ignores_a_git_dir_in_the_callers_environment(project, tmp_path, monkeypatch):
    """m-2 (E-306): a GIT_DIR or GIT_WORK_TREE in the caller's environment never reaches the tool's git, so the record
    is the checkout's own."""
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=project, capture_output=True, text=True,
                          env=_env()).stdout.strip()
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "not_a_repository"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path))
    assert FP._git(project, "rev-parse", "HEAD").strip() == head
    assert FP.changed_paths(project) == []


# ------------------------------------------------------------------------------------------------ B-2: the platforms

@pytest.mark.parametrize("pair", ["pc-pc", "mac-mac", "swapped"])
def test_two_sides_of_one_platform_or_swapped_never_stand(pair):
    """B-2: the same file given twice, two PC runs, or the sides swapped: a `platform` difference, never stands."""
    mac, pc = pair_records()
    a, b = {"pc-pc": (pc, pc), "mac-mac": (mac, mac), "swapped": (pc, mac)}[pair]
    rep = FP.compare(side(a, "json"), side(b))
    assert "platform" in rep.kinds() and not rep.stands and rep.vouched_files == [], rep.lines()
    want = {"pc-pc": ["the Mac's"], "mac-mac": ["the PC's"], "swapped": ["the Mac's", "the PC's"]}[pair]
    assert sorted(t.split(" side")[0] for k, t in rep.differences if k == "platform") == want
    assert FP.compare(side(mac, "json"), side(pc)).stands                 # the right way round: stands


# ------------------------------------------------------------------------------------------------ m-1

def test_a_selection_other_than_the_hooks_on_both_sides_never_stands():
    mac, pc = pair_records()
    for r in (mac, pc):
        r.run["selection"] = "not slow"
    rep = FP.compare(side(mac, "json"), side(pc))
    assert rep.kinds() == ["selection", "selection"] and not rep.stands, rep.lines()


def test_a_different_platform_branch_scan_is_a_difference():
    mac, pc = pair_records()
    mac.branch = {**BRANCH, "files": ["tests/test_f1.py", "tests/test_f2.py"],
                  "files_sha256": FP.sha256_text("tests/test_f1.py\ntests/test_f2.py")}
    rep = FP.compare(side(mac, "json"), side(pc))
    assert rep.kinds() == ["platform_branch"] and not rep.stands
    assert rep.platform_branch == ["tests/test_f1.py", "tests/test_f2.py"]   # the union, reported all the same


def test_a_side_without_its_platform_branch_line_is_incomplete_and_does_not_hold():
    mac, pc = pair_records()
    lines = [x for x in FP.build_lines(mac) if x["part"] != "platform_branch"]
    rep = FP.compare(FP.parse_side(as_text(lines)), side(pc))
    assert any(k == "incomplete" and "no platform_branch line" in t for k, t in rep.differences)
    unscanned = record(branch={})
    assert FP.build_lines(unscanned)[-1]["holds"] is False
    empty = record(branch={"files": [], "files_sha256": FP.sha256_text(""), "sites": 0, "sites_sha256": "e" * 64})
    lines = FP.build_lines(empty)
    assert [x["part"] for x in lines].count("platform_branch") == 1 and lines[-1]["holds"] is True


# ------------------------------------------------------------------------------------------------ B-1: platform branches

def _tree(root: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


PLANTED = {
    "conftest.py": "import sys\nfrom extended import plain\n",
    "extended/__init__.py": '"""The package (sys.platform in a docstring is not a branch)."""\n',
    "extended/killer.py": "import os\n\ndef kill(pid):\n    if os.name == 'nt':\n        return 'job'\n"
                          "    return 'group'\n",
    "extended/plain.py": '"""A plain module: sys.platform named in its docstring only."""\n# os.name in a comment\n'
                         "def f():\n    '''os.name'''\n    return 1\n",
    "extended/wrap.py": "from . import killer\n",
    "extended/broken.py": "def (:\n    # win32\n",
    "scripts/runner.py": "import subprocess\nsubprocess.run(['x'], start_new_session=True)\n",
    "tests/helper.py": "from extended.killer import kill\n",
    "tests/test_kill.py": "from extended import killer\n\ndef test_x():\n    assert killer.kill(1)\n",
    "tests/test_plain.py": "from extended import plain\n\ndef test_y():\n    assert plain.f() == 1\n",
    "tests/test_via_helper.py": "import helper\n\ndef test_z():\n    assert helper.kill\n",
    "tests/test_relative.py": "import extended.wrap\n\ndef test_w():\n    pass\n",
    "tests/test_named.py": "SCRIPT = 'scripts/runner.py'\n\ndef test_v():\n    assert SCRIPT\n",
    "tests/test_named_broken.py": "def test_u():\n    assert 'extended.broken'\n",
    "tests/test_own_skip.py": "import pytest\n\n@pytest.mark.skipif(True, reason='x')\ndef test_t():\n    pass\n",
}


def test_the_platform_branch_scan_is_exact_on_a_planted_tree(tmp_path):
    """B-1 (the red team's remedy): an `os.name` branch, and every way a test reaches it -- a direct import, a test
    helper, a relative import inside the package, the name of a script, a module that does not parse, its own skip; a
    plain module (its platform words in a docstring and a comment only) reaches nothing."""
    pb = FP.platform_branch(_tree(tmp_path, PLANTED))
    assert pb.branched == ["extended/broken.py", "extended/killer.py", "scripts/runner.py", "tests/test_own_skip.py"]
    assert pb.files == ["tests/test_kill.py", "tests/test_named.py", "tests/test_named_broken.py",
                        "tests/test_own_skip.py", "tests/test_relative.py", "tests/test_via_helper.py"]
    assert pb.why["tests/test_via_helper.py"] == ["tests/test_via_helper.py", "tests/helper.py", "extended/killer.py"]
    assert pb.why["tests/test_relative.py"] == ["tests/test_relative.py", "extended/wrap.py", "extended/killer.py"]
    assert ("extended/killer.py", 4, "if os.name == 'nt':") in pb.sites
    assert ("extended/broken.py", 2, "# win32") in pb.sites            # unparsed: read whole
    assert not any(m == "extended/plain.py" or m == "extended/__init__.py" for m, _, _ in pb.sites)
    assert pb.direct == ["tests/test_kill.py", "tests/test_named.py", "tests/test_named_broken.py",
                         "tests/test_own_skip.py"]


def test_a_branch_in_the_package_or_the_conftest_lists_every_test(tmp_path):
    """When unsure, list it: a branch in a package's `__init__` reaches every test importing the package; one in the
    root conftest (which pytest loads for every test) reaches every test file."""
    root = _tree(tmp_path / "a", {**PLANTED, "extended/__init__.py": "import os\nHOME = os.environ['LOCALAPPDATA']\n",
                                  "tests/test_dotted.py": "import extended.plain\n"})
    pb = FP.platform_branch(root)
    assert {"tests/test_plain.py", "tests/test_dotted.py"} <= set(pb.files)
    assert pb.why["tests/test_dotted.py"] == ["tests/test_dotted.py", "extended/__init__.py"]
    root = _tree(tmp_path / "b", {**PLANTED, "conftest.py": "import sys\nWIN = sys.platform == 'win32'\n"})
    pb = FP.platform_branch(root)
    assert pb.files == sorted(f for f in PLANTED if f.startswith("tests/test_"))
    assert pb.why["tests/test_plain.py"] == ["tests/test_plain.py", "conftest.py"]


def test_a_new_platform_branch_changes_the_digests(tmp_path):
    root = _tree(tmp_path, PLANTED)
    before = FP.platform_branch(root).summary()
    (root / "extended" / "plain.py").write_text("import os\n\ndef f():\n    return os.path.normcase('A')\n",
                                                encoding="utf-8")
    after = FP.platform_branch(root).summary()
    assert after["files_sha256"] != before["files_sha256"] and after["sites_sha256"] != before["sites_sha256"]
    assert "tests/test_plain.py" in after["files"] and after["sites"] == before["sites"] + 1


def test_a_platform_branch_test_with_equal_outcomes_is_never_vouched(tmp_path):
    """B-1: the planted tree's tests pass on both sides alike; the sides stand (outcome parity), yet a Mac pass
    vouches only for the file that reaches no platform branch."""
    pb = FP.platform_branch(_tree(tmp_path, PLANTED))
    coll = ["tests/test_kill.py::test_x", "tests/test_plain.py::test_y", "tests/test_via_helper.py::test_z"]
    mac = record(collected=coll, platform=PLAT_MAC, branch=pb.summary())
    pc = record(collected=coll, platform=PLAT_PC, branch=pb.summary())
    rep = FP.compare(side(mac, "json"), side(pc))
    assert rep.stands and not rep.uncovered, rep.lines()
    assert rep.vouched_files == ["tests/test_plain.py"]
    assert rep.vouches("tests/test_plain.py::test_y")
    assert not rep.vouches("tests/test_kill.py::test_x") and not rep.vouches("tests/test_via_helper.py::test_z")
    last = json.loads(rep.lines()[-1])
    assert last["vouched_tests"] == 1 and last["platform_branch_files"] == len(pb.files)


@pytest.fixture(scope="module")
def real_scan():
    return FP.platform_branch(ROOT)


def test_the_real_scan_lists_the_red_teams_cases(real_scan):
    """B-1's named cases (the red team's note): the process-tree kill of extended/git_scan.py, fasttier_lock's
    pid_alive, the normcase checks of reader, clean_stamp and survey; the tests that reach them, test_h3a_run's own
    platform read, test_mac_supply's link branch, and the capability branches of test_fasttier_xdist and test_survey."""
    pb = real_scan
    for m in ("extended/git_scan.py", "scripts/fasttier_lock.py", "extended/reader.py", "extended/clean_stamp.py",
              "extended/survey.py"):
        assert m in pb.branched, m
    for m, word in (("extended/reader.py", "normcase"), ("extended/clean_stamp.py", "normcase"),
                    ("extended/survey.py", "normcase"), ("extended/git_scan.py", "taskkill"),
                    ("tests/test_mac_supply.py", "symlink")):
        assert any(p == m and word in t for p, _, t in pb.sites), (m, word)
    for f in ("tests/test_git_scan.py", "tests/test_fasttier_lock.py", "tests/test_h3a_run.py",
              "tests/test_mac_supply.py", "tests/test_fasttier_xdist.py", "tests/test_survey.py",
              "tests/test_reader.py", "tests/test_procmem.py"):
        assert f in pb.files and f in pb.direct, f
    assert set(pb.files) <= {p.as_posix() for p in (q.relative_to(ROOT) for q in (ROOT / "tests").glob("test_*.py"))}


def test_the_scan_reads_code_only(tmp_path):
    assert FP.code_lines('"""os.name"""\nx = 1  # os.name\n# win32\ny = "darwin"\n', "m.py") == \
        ["", "x = 1  # os.name", "", 'y = "darwin"']
    assert FP.code_lines("# win32\nset -e  # darwin\n", "scripts/pre-commit") == ["", "set -e  # darwin"]


# ------------------------------------------------------------------------------------------------ m-3, m-4

def test_the_docstring_says_every_way_the_run_differs_from_the_hook():
    doc = FP.__doc__
    for word in ("no rerun", "fasttier_report", "cacheprovider", "PYTHONDONTWRITEBYTECODE", "S2X_FASTTIER_TEE",
                 "S2X_FASTTIER_TOKEN", "S2X_CLEAN_RUN", "one BLAS thread", "fasttier_lock.py run", "same `--workers`",
                 "outcome parity", "outcome-uncovered", "never vouches",
                 "only through `scripts/run_clean.py`, inside the machine's fast-tier lock"):
        assert word in doc, word
    assert "fasttier_lock.py run" in _load_cli().__doc__ and "run_clean.py" in _load_cli().__doc__


def test_the_script_turns_bytecode_off_before_it_imports_the_package():
    import ast

    tree = ast.parse(CLI.read_text(encoding="utf-8"))
    stmts = [ast.unparse(n) for n in tree.body]
    at = stmts.index("sys.dont_write_bytecode = True")
    assert at < next(i for i, x in enumerate(stmts) if "extended" in x and x.startswith("from"))
    assert _load_cli().set_bytecode is True


# ------------------------------------------------------------------------------------------------ Q-278: the re-read's minors

def test_n1_a_collected_file_the_scan_never_read_is_never_vouched(tmp_path):
    """n-1: pytest collects `tests/**/test_*.py` and `*_test.py`; the scan reads `tests/test_*.py` alone. A collected
    file outside that set (a nested test, a `*_test.py`) is never vouched, though the sides stand."""
    pb = FP.platform_branch(_tree(tmp_path, PLANTED))
    coll = ["tests/test_plain.py::test_y", "tests/sub/test_nested.py::test_n", "tests/thing_test.py::test_t",
            "tests/test_plain.py::test_w"]
    mac = record(collected=coll, platform=PLAT_MAC, branch=pb.summary())
    pc = record(collected=coll, platform=PLAT_PC, branch=pb.summary())
    rep = FP.compare(side(mac, "json"), side(pc))
    assert rep.stands, rep.lines()
    assert rep.vouched_files == ["tests/test_plain.py"], rep.vouched_files
    assert rep.unscanned_files == ["tests/sub/test_nested.py", "tests/thing_test.py"]
    assert not rep.vouches("tests/sub/test_nested.py::test_n") and not rep.vouches("tests/thing_test.py::test_t")
    assert json.loads(rep.lines()[-1])["unscanned_files"] == 2


def test_n1_the_scans_universe_is_one_rule_shared_with_the_scan():
    assert FP.scanned_test("tests/test_a.py") and FP.scanned_test("tests/test_a_b.py")
    for p in ("tests/sub/test_a.py", "tests/a_test.py", "tests/conftest.py", "scripts/test_a.py", "test_a.py"):
        assert not FP.scanned_test(p), p


def test_n2_the_docstring_names_the_scans_blind_spots_and_the_conftest_edge():
    doc = FP.__doc__
    for word in ("os.linesep", "without `encoding`", "os.sep", "shutil.which", "computed", "vendor/", "n-2",
                 "extended/__init__.py", "not a property of the rule", "Q-266b"):
        assert word in doc, word


def test_n3_clean_run_is_the_stamps_verdict_not_the_variables_presence(project, monkeypatch):
    """n-3: `clean_run` is `extended.clean_stamp.problem` coming back None, read before the markers are stripped."""
    seen = []

    def refuse(root, env):
        seen.append((Path(root), env.get("S2X_CLEAN_RUN")))
        return "not the checkout scripts/run_clean.py made: no stamp"

    rec = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run"), clean_problem=refuse, timeout=LIMIT)
    assert rec.run["clean_run"] is False and "no stamp" in rec.run["clean_why"]
    assert rec.run["env_removed"] == ["S2X_CLEAN_RUN"]                       # the variable was there, and stripped
    assert seen == [(project, "a-run")]                                      # asked before the strip, of the real env
    ok = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run"), clean_problem=lambda r, e: None, timeout=LIMIT)
    assert ok.run["clean_run"] is True and "clean_why" not in ok.run
    mac, pc = pair_records()
    mac.run["clean_run"] = rec.run["clean_run"]                                # that side, in the compare
    assert "clean run" in FP.compare(side(mac, "json"), side(pc)).kinds()


def test_n3_the_real_check_refuses_a_hand_made_variable(project, monkeypatch):
    """The default check is the repository's own stamp check: a variable set by hand in a tree that is no
    run_clean checkout is refused (the presence test accepted any value)."""
    monkeypatch.delenv("S2X_RUN_ID", raising=False)
    rec = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run"), timeout=LIMIT)
    assert rec.run["clean_run"] is False and rec.run["clean_why"]
    none = FP.run_tier(project, env=_env(), timeout=LIMIT)
    assert none.run["clean_run"] is False
    from extended import clean_stamp as CS
    assert CS.problem(project, FP.RUNS_DIR, {"S2X_CLEAN_RUN": "anything"})


def test_n4_the_docstrings_say_a_parity_run_carries_no_supply():
    for doc in (FP.__doc__, _load_cli().__doc__):
        assert "carries no `supply`" in doc and "GIT_CONFIG" in doc
    assert "carries no supply" in Path(MA.__file__).read_text(encoding="utf-8")


def test_n5_the_slot_records_the_worker_count_before_the_tier_starts(tmp_path, monkeypatch):
    """n-5: with `--workers` N > 1 inside a fast-tier slot, the slot's record carries N (so a hook's tier admitted
    beside it reserves for N workers); serial, or outside a slot, writes nothing."""
    import fasttier_lock as L

    lock = tmp_path / "fasttier.lock"
    assert L.try_create(L.slot_path(lock, 0), {"token": "mine", "pid": os.getpid(), "workers": 1})
    assert FP.record_slot_workers(3, env={L.ENV_TOKEN: "mine"}, lock=lock) is True
    assert L.workers_of(L._parse(L.slot_path(lock, 0).read_text(encoding="utf-8"))) == 3
    assert FP.record_slot_workers(3, env={}, lock=lock) is False                  # outside a slot
    assert FP.record_slot_workers(1, env={L.ENV_TOKEN: "mine"}, lock=lock) is False   # serial: the slot's own default
    assert L.workers_of(L._parse(L.slot_path(lock, 0).read_text(encoding="utf-8"))) == 3


def test_n5_the_script_records_the_workers_before_it_runs_the_tier(monkeypatch, capsys):
    cli, order = _load_cli(), []
    monkeypatch.setattr(cli.FP, "preflight", lambda w: {"holds": True})
    monkeypatch.setattr(cli.FP, "record_slot_workers", lambda n, **k: order.append(("record", n)) or True)

    def tier(root, workers=1, **k):
        order.append(("tier", workers))
        return record()

    monkeypatch.setattr(cli.FP, "run_tier", tier)
    monkeypatch.setattr(cli.FP, "build_lines", lambda rec: [])
    cli.main(["--workers", "3"])
    assert order == [("record", 3), ("tier", 3)]
    order.clear()
    cli.main([])
    assert order == [("record", 1), ("tier", 1)]            # the call is made; serial, it writes nothing (n5 above)

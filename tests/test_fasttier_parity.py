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
    import importlib.util

    spec = importlib.util.spec_from_file_location("fasttier_parity_cli", CLI)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------------ synthetic records

PLAT_PC = {"sys_platform": "win32", "os_name": "nt", "machine": "AMD64", "python": "3.12.7", "implementation": "cpython",
           "packages": {"numpy": "2.1.3", "pytest": "9.1.1"}, "packages_sha256": "a" * 64}
PLAT_MAC = {"sys_platform": "darwin", "os_name": "posix", "machine": "arm64", "python": "3.12.7",
            "implementation": "cpython", "packages": {"numpy": "2.1.3", "pytest": "9.1.1"}, "packages_sha256": "a" * 64}
COMMIT, TREE = "c" * 40, "d" * 40


def ids(n_files: int = 3, per: int = 4, extra: tuple[str, ...] = ()) -> list[str]:
    out = [f"tests/test_f{i}.py::test_{j}" for i in range(n_files) for j in range(per)]
    return out + list(extra)


#: node ids a ship would alter: a level-like parameter (masked) and a long integer (scrubbed)
ODD = ("tests/test_f0.py::test_level[15000.25]", "tests/test_f1.py::test_big[123456]")


def record(collected=None, outcomes=None, reasons=None, platform=None, **run) -> FP.Record:
    collected = list(collected if collected is not None else ids(extra=ODD))
    out = {nid: "passed" for nid in collected}
    out.update(outcomes or {})
    base = {"commit": COMMIT, "tree": TREE, "clean_before": True, "clean_after": True, "changed": "",
            "selection": FP.FAST_TIER, "workers": 1, "minutes": 12.5, "exitstatus": 0, "pytest_exit": 0,
            "env_removed": [], "pytest_summary": "x passed", "report": "written"}
    base.update(run)
    return FP.Record(platform=dict(platform or PLAT_PC), run=base, collected=collected, outcomes=out,
                     reasons=dict(reasons or {}))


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


def test_the_check_command_passes_the_schema_once_its_script_is_reviewed(monkeypatch):
    entry = {"name": "q266a-mac-parity", "commit": "7ed79fb6e5a8179311548e3574f76a503b38a115",
             "command": "python identity/fasttier_parity.py", "hours": 6.0, "mem_gb": 2.0, "task": "Q-266a",
             "outputs": []}
    text = json.dumps({"version": 1, "about": "x", "runs": [entry], "failures_acknowledged": []})
    if "identity/fasttier_parity.py" not in MA.CHECK_SCRIPTS:      # the review row comes first (Q-265 m-3)
        with pytest.raises(MA.AssignmentError, match="has no review row"):
            MA.parse(text)
    monkeypatch.setattr(MA, "CHECK_SCRIPTS", MA.CHECK_SCRIPTS + ("identity/fasttier_parity.py",))
    run = MA.parse(text).runs[0]
    assert run.is_check and run.command == entry["command"]


# ------------------------------------------------------------------------------------------------ the lines

def test_the_lines_parse_back_plainly_every_field_kept():
    mac, pc = pair_records()
    lines = FP.build_lines(pc)
    assert [x["part"] for x in lines] == ["platform", "run", "collected", "files", "not_passed", "verdict"]
    assert all(x["check"] == FP.CHECK for x in lines) and lines[-1]["holds"] is True
    s = FP.parse_side(as_text(lines))
    assert not s.problems and s.files_complete and s.listing_complete
    assert s.collected["ids_sha256"] == FP.ids_sha256(pc.collected)
    assert s.collected["outcomes_sha256"] == FP.outcomes_sha256(pc.outcomes)
    assert s.collected["count"] == len(pc.collected) and sum(int(v[0]) for v in s.files.values()) == len(pc.collected)
    assert s.not_passed == {SKIP: ("skipped", "the atlas is not copied"), XF: ("xfailed", "xfail: a known gap")}
    assert s.run["commit"] == COMMIT and s.platform["sys_platform"] == "win32" and s.verdict["verdict"] == "PASSED"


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
    last = json.loads(rep.lines()[-1])
    assert last["stands"] is True and last["differences"] == 0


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
    rec = record(collected=coll, outcomes=bad, reasons={nid: "a long reason " * 30 for nid in bad})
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
                                            ("clean_before", False, "dirty")])
def test_a_planted_run_difference_is_reported(key, value, kind):
    mac, pc = pair_records()
    mac.run[key] = value
    rep = _diff(mac, pc)
    assert kind in rep.kinds(), rep.lines()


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


def test_child_env_strips_run_cleans_markers():
    env, gone = FP.child_env({"S2X_CLEAN_RUN": "x", "S2X_RUN_ID": "y", "S2X_LOCK_HOLDER": "z", "PATH": "p",
                              "OTHER": "o"})
    assert gone == ["S2X_CLEAN_RUN", "S2X_LOCK_HOLDER", "S2X_RUN_ID"]
    assert env == {"PATH": "p", "OTHER": "o", "PYTHONDONTWRITEBYTECODE": "1"}


def test_the_scan_finds_platform_sites(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("import sys\nif sys.platform == 'darwin':\n    pass\nx = 1\n",
                                                   encoding="utf-8")
    (tmp_path / "conftest.py").write_text("import os\nW = os.name == 'nt'\n", encoding="utf-8")
    assert FP.scan(tmp_path) == [("tests/test_a.py", 2, "if sys.platform == 'darwin':"),
                                 ("conftest.py", 2, "W = os.name == 'nt'")]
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
    assert rec.run["env_removed"] == ["S2X_CLEAN_RUN", "S2X_LOCK_HOLDER"]
    assert not (project / ".pytest_cache").exists()


def test_run_tier_records_each_outcome_and_reason_serially(project):
    rec = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), timeout=LIMIT)
    _check_record(rec, project)
    lines = FP.build_lines(rec)
    assert lines[-1]["verdict"] == "FAILED" and lines[-1]["holds"] is False


@pytest.mark.skipif(not X.xdist_available(), reason="pytest-xdist is not installed")
def test_run_tier_under_xdist_records_the_same(project):
    serial = FP.run_tier(project, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), timeout=LIMIT)
    par = FP.run_tier(project, workers=2, env=_env(S2X_CLEAN_RUN="a-run", S2X_LOCK_HOLDER="a-job"), timeout=LIMIT)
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

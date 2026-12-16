"""Q-298: the combined survey's checkpoint (`extended/combined_checkpoint.py`, `extended/checkpoint_seeds.py`,
`scripts/combined_checkpoint.py`) on synthetic data only.

What is held:
* **the seed block**: two roles of its own, built by arithmetic (no literal), disjoint from H3's, H4's, F-13's and the
  survey's blocks (a planted collision caught), inside the key's word; a real world draws the checkpoint's coin role
  in its own part, a synthetic world the combined build's tests' role; any other pairing refused;
* **the toy world** (its own process, `tests/combined_checkpoint_child.py`): the runner refuses the survey's coin
  source and a world holding a 2024 day; the per-signal table is one row a route trade and, at the design's own w,
  equals the route's table (`survey_route.build`) column for column; the draw is an order-free ranking of every unit;
  two journeys written as Studio logs into a guarded folder (reconciled by `studio_export.reconcile`); the taken
  columns mark one signal a booked trade; the licence guard finds nothing on the table;
* **the script's preflight** refuses a day from 2024-01-02 on and an out folder inside a git tree, before reading.

Q-305 (E-422) adds, on the toy world (the child):
* **#14 the per-R columns**: every journey log carries `r_net_`, `mae_r_`, `t_out_`, `exit_kind_` at every R of
  `W_GRID` after its own columns (`studio_export.check_columns`); at the trade's own R an uncut trade (the full target
  and stop, a race, walk or move law) reproduces its booked net exactly, its exit kind and its exit time; every
  excursion covers the loss at its R; no new number lies in the licence guard's level band;
* **#16 full-year journeys**: only starts with `FULL_YEAR_SESSIONS` left are drawn, the first eligible units of the
  salt's unchanged ranking (ineligible units ranked ahead are passed over); a rule no start meets refuses;
* **#23a the stand-aside sidecars**: one a journey, their columns, known reasons only, none a booked trade.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import checkpoint_seeds as CKS  # noqa: E402
from extended import combined_seeds as CSS  # noqa: E402
from extended import studio_export as SE  # noqa: E402


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    return env


def test_the_seed_block_is_its_own_and_disjoint():
    assert CKS.collisions() == [] and set(CKS.ROLES) == {CKS.COIN_ROLE, CKS.DRAW_ROLE}
    assert len(CKS.BLOCK) == 2 and not CKS.BLOCK & CSS.BLOCK
    planted = {"x": next(iter(CKS.BLOCK))}
    assert CKS.collisions(planted, {}) and CKS.collisions({}, {"y": CKS.PARTS["CK-C"]})
    seed, part = CKS.world_coin(CKS.COIN_ROLE, False)
    assert seed.role == CKS.COIN_ROLE and part == CKS.PARTS["CK-C"]
    s2, p2 = CKS.world_coin(CSS.TESTS_ROLE, True)
    assert s2.role == CSS.TESTS_ROLE and p2 == CSS.PARTS["CS-T"]
    for role, syn in ((CSS.COIN_ROLE, False), (CKS.COIN_ROLE, True), (CSS.TESTS_ROLE, False)):
        with pytest.raises(CKS.ProvenanceRefused):
            CKS.world_coin(role, syn)
    with pytest.raises(CKS.ProvenanceRefused):
        CKS.CheckpointSeed(1, CKS.COIN_ROLE)
    assert CKS.draw_salt() != int(CKS.issue(CKS.COIN_ROLE))


def test_the_checkpoint_on_the_toy_world(tmp_path):
    out = tmp_path / "studio"
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "combined_checkpoint_child.py"), str(out)],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=900)
    assert r.stdout.strip(), r.stderr[-3000:]
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["ok"], (got["problems"], r.stderr[-2000:])
    assert got["signals"] > 0 and got["booked"] > 0 and got["coin"][1] == CSS.PARTS["CS-T"]
    assert not any("price" in c or c.endswith(("_open", "_high", "_low", "_close")) for c in got["columns"])
    assert got["timestamp_findings"] == ["timestamp"]           # why the table sits in the guarded folder
    assert len([f for f in got["files"] if not f.endswith(("_days.csv", "_stand_asides.csv"))]) == 2
    # Q-305: the per-R identity held on the uncut trades (the child's problems list is empty), with cut trades beside
    assert got["uncut"] > 0 and got["cut"] > 0
    # Q-305b (item 1): the export is built under the regime scale (no longer refused), its trades at scales other
    # than 1, each column consistent with the session's scale (the child's problems list is empty)
    assert got["scale_min"] is not None and (got["scale_min"] != 1.0 or got["scale_max"] != 1.0)
    # Q-305 (#16): the full-year rule passed over ineligible units ranked ahead in the salt's order
    assert got["eligible_starts"] >= 1 and got["ranked_ineligible_before"] > 0
    # Q-305 (#23a): one sidecar a journey, M3's stand-asides in them
    assert len([f for f in got["files"] if f.endswith("_stand_asides.csv")]) == 2
    assert sum(v.get("m3", 0) for v in got["stand_asides"].values()) > 0
    # Q-298 fix round 1: the real grid's first cell id (with '|') names the files through its file-safe stem
    assert "|" in got["cell_id"] and all(f.startswith("zero-edge_" + got["export_name"]) for f in got["files"])
    assert all(SE.illegal_name(f) is None for f in got["files"])


def test_windows_illegal_names_are_refused_before_the_folder_is_made(tmp_path):
    from extended import combined_checkpoint as CK

    for bad in ("a|b.csv", "a?.csv", "a:b", "x.", "x ", "CON.csv", "t\tab"):
        assert SE.illegal_name(bad), bad
    assert SE.illegal_name("zero-edge_checkpoint_S3=1000__S2=flat_start-2021-01-04_seed-0.csv") is None
    with pytest.raises(SE.ExportRefused, match="Windows"):
        SE.write_export(tmp_path / "e", {"ok.csv": "x\n", "zero-edge_S3=1000|S2=flat.csv": "x\n"})
    assert not (tmp_path / "e").exists()                    # nothing made: the folder is created after the check
    stem = CK.export_name("S3=1000|S2=flat|A14=off|set=1")
    assert stem == "checkpoint_S3=1000__S2=flat__A14=off__set=1"
    CK.check_export_names(CK.export_names(stem, ["2020-01-02", "2023-12-29"], range(80, 96)))
    with pytest.raises(CK.CheckpointRefused, match="Windows refuses"):
        CK.check_export_names(CK.export_names("checkpoint_S3=1000|S2=flat", ["2020-01-02"], [80]))


PLANT = r'''
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
from extended import combined_checkpoint as CK
CK.export_name = lambda rid: "checkpoint_" + rid           # planted: the unsafe stem of eacf56c
spec = importlib.util.spec_from_file_location("ck_script", root / "scripts" / "combined_checkpoint.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
sys.exit(mod.main(sys.argv[2:]))
'''


def test_the_preflight_refuses_a_planted_illegal_name_before_the_world(tmp_path):
    drv = tmp_path / "plant.py"
    drv.write_text(PLANT, encoding="utf-8")
    out = tmp_path / "studio"
    r = subprocess.run([sys.executable, str(drv), str(ROOT), "--preflight", "--out", str(out), "--results-dir",
                        str(tmp_path / "res")], cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "Windows refuses" in r.stdout, (r.stdout[-1500:], r.stderr[-1500:])
    assert not out.exists()


@pytest.mark.parametrize("args", [["--last", "2024-01-02"], ["--out", str(ROOT / "studio_here")]])
def test_the_script_preflight_refuses_before_reading(args, tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "combined_checkpoint.py"), "--preflight",
                        "--results-dir", str(tmp_path), *(args if "--out" in args else
                                                          args + ["--out", str(tmp_path / "s")])],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "REFUSED" in r.stdout, (r.stdout[-1500:], r.stderr[-1500:])
    assert list(tmp_path.iterdir()) == []

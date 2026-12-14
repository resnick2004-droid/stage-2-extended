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
    assert len([f for f in got["files"] if not f.endswith("_days.csv")]) == 2


@pytest.mark.parametrize("args", [["--last", "2024-01-02"], ["--out", str(ROOT / "studio_here")]])
def test_the_script_preflight_refuses_before_reading(args, tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "combined_checkpoint.py"), "--preflight",
                        "--results-dir", str(tmp_path), *(args if "--out" in args else
                                                          args + ["--out", str(tmp_path / "s")])],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "REFUSED" in r.stdout, (r.stdout[-1500:], r.stderr[-1500:])
    assert list(tmp_path.iterdir()) == []

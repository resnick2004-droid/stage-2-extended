"""Q-306c (E-437): the stop-width dial (E-419 (2)) as a run option, and a signal list per setting -- on synthetic data
only (the hand region of `tests/test_combined_base.py` on F-13's five-slot space, and the checkpoint's toy world in a
child process). No bar, no outcome, no result file.

What is held:
* **the mapping**: `combined_base.DIAL_COORDS` is {1: 3/6, 2: 6/6}, setting 1 `S1_COORD` and the default of every
  function that takes it; the state solve's config names the same coordinates for the same settings, each one of
  Q-300's probe coordinates;
* **setting 1 is today's stops exactly**: `s1_stop` at the default and at 1 equals the section-3 arithmetic written out
  here (k at 3/6 of [lo, min(hi, k*(w_ref))]) and the probe's `k_at` at 3/6, bit for bit; the base and its sha256 at
  the default and at setting 1 are one;
* **setting 2 puts k at the top of the feasible span** (min(hi, k*(w_ref)), by hand), equal to the probe's `k_at` at
  6/6 bit for bit; a held-off session stays off; the base differs from setting 1's only in the on sessions' S1, its
  check holds at setting 2 and names every S1 at setting 1;
* **an unknown setting is refused** by `check_dial`, `s1_stop`, `build_base`, `check_base`, `declared_base` and the
  script's `--dial` (before anything is read);
* **the identities' door refuses the dial key** (`survey_reading.identity_arm`, with a job carrying it; admitted
  without), and the B-I identities' modules and the pre-gate name none of the dial's names;
* **the signals-only file** (the child): at setting 1 its rows are the full checkpoint run's signals file row for row
  (with a planted row change caught); its JSON names the cell, the setting, the commit, the span and the file's sha256;
  `state_solve_inputs.read_signals` reads it unchanged (and refuses the full file and a `side` request); a planted
  2024-01-02 row is refused; no cell dimension (S2, S3, A14, the setting) changes the rows, while the route's own w
  moves with S2 and another S1 does change them.
"""
from __future__ import annotations

import copy
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import combined_base as CBS  # noqa: E402
from extended import combined_survey as CV  # noqa: E402
from extended import q300_fill as QF  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import search_space as SS  # noqa: E402

import survey_route_world as RW  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
CONFIG = ROOT / "config" / "state_solve_v1.yaml"
#: the hand region's shapes (test_combined_base's): each session's k*(w) as a fraction of its box at the grid's w
SHAPES = {"evening": (0.6, 0.5, 0.4, 0.3, None), "asia": (0.3, 0.2, None, None, None),
          "london": (0.9, None, None, None, None), "ny_am": (0.9, 0.8, 0.7, 0.6, 0.5), "ny_pm": (None,) * 5}
BAD_SETTINGS = (0, 3, -1, "2", 2.0, 1.5, True, False, None)


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    return env


@pytest.fixture(scope="module")
def fixed():
    return copy.deepcopy(dict(CV.load_spec(DRAFT.read_bytes()).raw["grid"]["fixed"]))


@pytest.fixture(scope="module")
def world():
    with RW.s1_loaded():
        sp = CBS.survey_space()
        s2 = sp.dim("S2")
        ws = RES.w_grid(float(s2.lo), float(s2.hi))
        boxes, envs = {}, {}
        for sl in sp.slots:
            d1 = sp.dim(SS.slot_dim(sl.name, "S1"))
            lo, hi = float(d1.lo), float(d1.hi)
            boxes[sl.session] = (lo, hi)
            envs[sl.session] = tuple(None if f is None else lo + f * (hi - lo) for f in SHAPES[sl.session])
        yield {"sp": sp, "region": RES.Region(boxes, tuple(ws), envs), "ws": tuple(ws)}


def _top(world, s):
    """min(hi, k*(w_ref)), w_ref = min(3, w_max), by hand from the shapes (None: held off)."""
    shape, ws = SHAPES[s], world["ws"]
    feas = [w for w, f in zip(ws, shape) if f is not None]
    if not feas:
        return None
    lo, hi = world["region"].boxes[s]
    w_ref = min(3.0, max(feas))
    kstar = lo + shape[ws.index(next(w for w in ws if w >= w_ref))] * (hi - lo)
    return lo, min(hi, kstar)


def test_the_mapping_is_e419s_and_setting_1_the_drafts():
    assert CBS.DIAL_COORDS == {1: 3 / 6, 2: 6 / 6}
    assert CBS.DIAL_COORDS[1] == CBS.S1_COORD and CBS.DIAL_DEFAULT == 1
    for fn in (CBS.s1_stop, CBS.build_base, CBS.check_base, CBS.declared_base):
        assert inspect.signature(fn).parameters["dial"].default == 1, fn.__name__
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    assert sorted(int(x) for x in cfg["dial_settings"]) == sorted(CBS.DIAL_COORDS)
    labels = {int(k): str(v) for k, v in cfg["inputs"]["coordinates"].items()}
    assert sorted(labels) == sorted(CBS.DIAL_COORDS)
    for setting, lab in labels.items():               # the config's coordinate is the dial's, and one the probe read
        j, n = (int(x) for x in lab.split("/"))
        assert (j, n) in QF.COORDS and QF.coord_label((j, n)) == lab
        assert j / n == CBS.DIAL_COORDS[setting], (setting, lab)
    assert CBS.DIAL_KEY not in {d for d in CBS.DECLARED_FIXED}


def test_setting_1_equals_todays_stops_exactly(fixed, world):
    reg, sp = world["region"], world["sp"]
    for s in SHAPES:
        span = _top(world, s)
        got = (CBS.s1_stop(reg, s), CBS.s1_stop(reg, s, 1), QF.k_at(reg, s, QF.DECLARED))
        if span is None:
            assert got == (None, None, None), s
            continue
        lo, top = span
        today = float(lo) + CBS.S1_COORD * (top - float(lo))         # the S1 row before the dial, written out
        assert got[0] == got[1] == got[2] == pytest.approx(today, rel=1e-12), s
        assert got[0] == float(lo) + 0.5 * (QF.span(reg, s)[1] - float(lo)), s   # bit for bit on the span's own top
    with RW.s1_loaded():
        b0, b1 = CBS.build_base(fixed, reg, sp), CBS.build_base(fixed, reg, sp, 1)
        assert b0 == b1 and CBS.base_sha256(b0) == CBS.base_sha256(b1)
        assert CBS.check_base(b0, fixed, reg, sp) == [] and CBS.check_base(b0, fixed, reg, sp, 1) == []


def test_setting_2_puts_k_at_the_top_of_the_feasible_span(fixed, world):
    reg, sp = world["region"], world["sp"]
    on = []
    for s in SHAPES:
        span = _top(world, s)
        k2 = CBS.s1_stop(reg, s, 2)
        if span is None:
            assert k2 is None and QF.k_at(reg, s, (6, 6)) is None, s
            continue
        on.append(s)
        assert k2 == pytest.approx(span[1], rel=1e-12), s                 # the top, by hand
        assert k2 == QF.k_at(reg, s, (6, 6)), s                           # the probe's 6/6 k, bit for bit
        assert k2 > CBS.s1_stop(reg, s, 1), s
    assert on and set(on) != set(SHAPES)                                  # both kinds of session exercised
    with RW.s1_loaded():
        b1, b2 = CBS.build_base(fixed, reg, sp, 1), CBS.build_base(fixed, reg, sp, 2)
        diff = sorted(k for k in set(b1) | set(b2) if b1.get(k) != b2.get(k))
        assert diff == sorted(SS.slot_dim(f"{s}.0", "S1") for s in on)      # the dial moves S1 and nothing else
        assert CBS.check_base(b2, fixed, reg, sp, 2) == []
        named = CBS.check_base(b2, fixed, reg, sp, 1)                     # the check can fail: each S1 named
        assert sorted(x.split(" = ")[0] for x in named) == diff
        assert CBS.base_sha256(b2) != CBS.base_sha256(b1)


def test_an_unknown_setting_is_refused(fixed, world, tmp_path):
    reg, sp = world["region"], world["sp"]
    for bad in BAD_SETTINGS:
        with pytest.raises(CBS.BaseRefused, match="dial"):
            CBS.check_dial(bad)
        with pytest.raises(CBS.BaseRefused, match="dial"):
            CBS.s1_stop(reg, "ny_pm", bad)                               # refused even for a held-off session
        with RW.s1_loaded():
            with pytest.raises(CBS.BaseRefused, match="dial"):
                CBS.build_base(fixed, reg, sp, bad)
            got = CBS.check_base({}, fixed, reg, sp, bad)
            assert len(got) == 1 and "dial" in got[0], bad
        base, why = CBS.declared_base(fixed, tmp_path / "none.csv", "0" * 64, space=sp, dial=bad)
        assert base is None and len(why) == 1 and "dial" in why[0], bad
    assert CBS.check_dial(1) == 1 and CBS.check_dial(2) == 2
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "combined_checkpoint.py"), "--preflight", "--dial", "3",
                        "--signals-only", "--out", str(tmp_path / "s"), "--results-dir", str(tmp_path / "r")],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "invalid choice: '3'" in r.stderr, (r.stdout[-800:], r.stderr[-800:])
    assert not (tmp_path / "s").exists() and not (tmp_path / "r").exists()


#: the B-I identities' modules and the pre-gate (test_combined_conventions' list): they stay at the registered convention
IDENTITY_FILES = ("extended/combined_baselines.py", "extended/combined_pregate.py", "scripts/combined_pregate.py",
                  "identity/combined_baseline_runner_identity.py", "scripts/h4_rebaseline.py")


def test_the_identities_door_refuses_the_dial_key():
    from extended import survey_reading as RD
    from extended import survey_replay as SRP

    assert CBS.DIAL_KEY in RD.IDENTITY_OFF_KEYS
    world = NS(coin_role=RD.TESTS_ROLE, synthetic=True)
    name = sorted(RD.BASELINE_LATENCY)[0]
    assert RD.identity_arm(NS(name=name, args={}), world, SRP.VENDORED_D318) is True     # the control: admitted
    for v in (2, 1, "2"):
        with pytest.raises(RD.ReadingRefused, match=CBS.DIAL_KEY):
            RD.identity_arm(NS(name=name, args={CBS.DIAL_KEY: v}), world, SRP.VENDORED_D318)
    for rel in IDENTITY_FILES:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in ("DIAL_COORDS", "DIAL_KEY", CBS.DIAL_KEY, "check_dial", "dial=", "--dial"):
            assert token not in text, (rel, token)


def test_the_signals_only_file_on_the_toy_world(tmp_path):
    out = tmp_path / "signals"
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "stop_dial_signals_child.py"), str(out)],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=900)
    assert r.stdout.strip(), r.stderr[-3000:]
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["ok"], (got["problems"], r.stderr[-2000:])
    from extended import combined_checkpoint as CK
    from extended import state_solve_inputs as SI

    assert got["columns"] == list(CK.SIGNAL_COLUMNS) and got["rows"] > 0 and got["full_columns"] > len(CK.SIGNAL_COLUMNS)
    assert got["read_columns"] == list(SI.SIGNAL_ALLOWLIST)
    assert got["files"] == sorted(["signals.csv", CK.SIGNALS_MANIFEST])
    assert "HeldOutRow" in got["late_refusal"]
    from extended import combined_space as CSP

    moved = 1 + sum(len(x) - 1 for x in (CSP.ARCHETYPE_ORDER, CSP.S3_LEVELS, CSP.A14_LEVELS, CSP.SETTINGS))
    assert len(got["cells"]) == moved and all(got["cells"].values()) and len(got["route_ws"]) >= 3
    assert got["other_s1_rows"] > 0

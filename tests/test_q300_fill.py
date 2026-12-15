"""Q-300 items 1, 2 and 4 (`extended/q300_fill.py`, `extended/combined_cost.py`, `scripts/q300_fill.py`) on synthetic
inputs only -- a hand-built region and stop reference, never the committed map's values; the cost formula on the
committed cost files (rows of seconds, no outcome).

What is held:
* **the coordinates**: k at 3/6 of each span is `combined_base.s1_stop` exactly (the survey's declared k), the ends are
  the span's, a session with no feasible k is held off;
* **item 1**: every reason's count equals an independent vectorised statement of S1's rule (caps unrounded, whole
  ticks half up, the one band on the rounded stop), the counts sum to the days; a positive control: the same counts
  at the caps alone (the map's band) differ where the band binds;
* **item 2**: the sizing arithmetic equals the playbook's own statement of the registered rule
  (`survey_playbook.SizeRule.contracts`) on a grid of stops, kinds and risks, and fails on a planted headroom; known
  cases by hand (a fresh evaluation and a funded opening at a 100-tick stop); P-16's row at its registered stop;
* **item 4**: `combined_cost.project` equals the draft's guard (`tests/test_combined_survey_draft.py` `_cost`) at
  G = 48 on every key, in every reading; G = 96 doubles the screen's cell rows and nothing else; a measured per-phase
  rate equal to the stand-in changes nothing, a lower one lowers S; a G off a multiple of 48 refuses;
* **the script** on synthetic files in its own process: three exploratory results with manifests, the licence guard
  finding nothing.

No randomness: no seed.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

from extended import combined_base as CBS  # noqa: E402
from extended import combined_cost as CC  # noqa: E402
from extended import lever_space as LS  # noqa: E402
from extended import q300_fill as QF  # noqa: E402
from extended import resolution_range as RES  # noqa: E402
from extended import survey_route as SR  # noqa: E402

TICK = 0.25


def _days(n: int = 60) -> list[str]:
    d, out = date(2021, 2, 1), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _region() -> RES.Region:
    """A hand region: every session a box, its envelope falling with w; `ny_pm` feasible to w = 2 only (its w_max
    below 3, as the real map's), `asia` held off (no feasible k)."""
    ws = (1.0, 1.5, 2.0, 2.5, 3.0)
    boxes = {"evening": (0.4, 3.0), "asia": (0.2, 2.0), "london": (0.15, 1.5), "ny_am": (0.06, 0.6),
             "ny_pm": (0.06, 0.6)}
    env = {"evening": (2.0, 1.5, 1.2, 1.0, 0.8), "asia": (None,) * 5, "london": (0.6, 0.5, 0.4, 0.35, 0.3),
           "ny_am": (0.2, 0.15, 0.12, 0.1, 0.08), "ny_pm": (0.12, 0.1, 0.07, None, None)}
    return RES.Region(boxes, ws, env)


def _ref(days=None) -> RES.StopReference:
    """Trailing ranges in points spanning every reason: undefined days, tiny ranges, ordinary and huge ones."""
    days = days or _days()
    n = len(days)
    base = np.linspace(20.0, 2000.0, n)
    tr = {}
    for j, s in enumerate(("evening", "asia", "london", "ny")):
        a = base * (1.0 + 0.1 * j)
        a[:3] = np.nan
        a[5] = 1.0
        tr[s] = a
    return RES.StopReference(days, tr)


def _oracle(trail_pts: np.ndarray, k: float, caps) -> dict[str, int]:
    """S1's rule restated, vectorised (survey_route's docstring), independent of `stop_on`."""
    x = k * trail_pts
    fin = np.isfinite(trail_pts)
    lo, hi = caps["floor_ticks"] * TICK, caps["cap_ticks"] * TICK
    below, above = fin & (x < lo), fin & (x > hi)
    ok = fin & ~below & ~above
    s = np.floor(np.where(ok, x, 0.0) / TICK + 0.5)
    return {"no_trail": int((~fin).sum()), "below_floor": int(below.sum()), "above_cap": int(above.sum()),
            "below_band": int((ok & (s < caps["band_lo_ticks"])).sum()),
            "above_band": int((ok & (s > caps["band_hi_ticks"])).sum()),
            "traded": int((ok & (s >= caps["band_lo_ticks"]) & (s <= caps["band_hi_ticks"])).sum())}


def _by(rows, **kw):
    return {r["measure"]: r["value"] for r in rows if all(r.get(k) == v for k, v in kw.items())}


# ------------------------------------------------------------------------------------------------ the coordinates


def test_the_declared_coordinate_is_s1s_k_and_the_ends_are_the_spans():
    reg = _region()
    for s in QF.SESSIONS:
        want = CBS.s1_stop(reg, s)
        got = QF.k_at(reg, s, QF.DECLARED)
        if want is None:
            assert got is None and QF.span(reg, s) is None
            continue
        assert got == want                                       # exactly: one arithmetic
        lo, top, w_ref = QF.span(reg, s)
        assert QF.k_at(reg, s, (0, 6)) == lo and math.isclose(QF.k_at(reg, s, (6, 6)), top, rel_tol=1e-15)
        assert w_ref == (2.0 if s == "ny_pm" else 3.0)          # w_ref = min(3, w_max)
    assert [QF.coord_label(c) for c in QF.COORDS] == [f"{j}/6" for j in range(7)]


# ------------------------------------------------------------------------------------------------ item 1


def _measured_caps() -> dict:
    """E-420: Q-300 measured the one band as it stood at eacf56c (`stop_band`'s edges); E-420 moved the combined one
    band's lower edge to the cost floor (`one_band`). The counting rule is tested at the band Q-300 measured, stated
    explicitly, and the survey's limits are checked to carry the new band."""
    cur = QF.one_band_caps()
    assert (cur["band_lo_ticks"], cur["band_hi_ticks"]) == (LS.one_band()["lo_ticks"], LS.one_band()["hi_ticks"])
    return {**cur, "band_lo_ticks": LS.stop_band()["lo_ticks"], "band_hi_ticks": LS.stop_band()["hi_ticks"]}


def test_item1_counts_equal_an_independent_statement_of_the_rule():
    reg, ref, caps = _region(), _ref(), _measured_caps()
    rows = QF.stand_asides(ref, reg, caps)
    checked = 0
    for s in QF.SESSIONS:
        trail = ref.trail[{"ny_am": "ny", "ny_pm": "ny"}.get(s, s)]
        for c in QF.COORDS:
            got = _by(rows, session=s, coordinate=QF.coord_label(c))
            k = QF.k_at(reg, s, c)
            if k is None:
                assert got == {"held_off": 1.0}
                continue
            want = _oracle(trail, k, caps)
            for r in SR.STAND_ASIDE:
                assert got[f"aside_{r}"] == want[r], (s, c, r)
            assert got["traded_days"] == want["traded"]
            assert got["days"] == len(ref.days) == sum(want.values())
            checked += 1
    assert checked == 4 * 7
    # the rule's every reason occurs somewhere on this reference (the oracle is not vacuous)
    tot = {r: sum(v for (m, v) in ((x["measure"], x["value"]) for x in rows) if m == f"aside_{r}")
           for r in SR.STAND_ASIDE}
    assert tot["no_trail"] > 0 and tot["below_floor"] > 0 and tot["below_band"] > 0


def test_item1_positive_control_the_caps_alone_differ_where_the_band_binds():
    reg, ref = _region(), _ref()
    one = QF.stand_asides(ref, reg, _measured_caps())
    capsa = {**LS.stop_caps(), "band_lo_ticks": LS.stop_caps()["floor_ticks"],
             "band_hi_ticks": LS.stop_caps()["cap_ticks"]}
    alone = QF.stand_asides(ref, reg, capsa)
    a, b = _by(one, session="ny_am", coordinate="0/6"), _by(alone, session="ny_am", coordinate="0/6")
    assert a["aside_below_band"] > 0 and b["aside_below_band"] == 0 and a["traded_days"] < b["traded_days"]


# ------------------------------------------------------------------------------------------------ item 2


def _playbook_rule(rule, tv, headroom=None):
    from extended import survey_playbook as PBW

    lad = rule.ladder
    return PBW.SizeRule(risk={"combine": 0.0, "funded": 0.0}, tick_value=tv,
                        combine_micros=int(rule.combine_limit_micros),
                        tiers=tuple((float(t), int(m) * int(lad.micros_per_mini)) for t, m in zip(lad.thresholds,
                                                                                                    lad.minis)),
                        headroom=float(rule.headroom_frac if headroom is None else headroom),
                        stand_aside={k: (float(s), float(f)) for k, s, f in rule.stand_aside},
                        room_capped=tuple(rule.room_cap), mode=str(rule.mode), floor_rpc=1.0)


def test_item2_sizing_equals_the_playbooks_statement_and_a_planted_headroom_fails():
    import dataclasses

    sz = QF.registered()
    pb = _playbook_rule(sz.rule, sz.tick_value)
    planted = _playbook_rule(sz.rule, sz.tick_value, headroom=0.75)
    differs = 0
    for kind, bal, room in (("combine", 0.0, sz.combine_room), ("combine", 0.0, 700.0), ("funded", 0.0, 1e12),
                            ("funded", 6000.0, 1e12)):
        for risk in (250.0, 1000.0, 1500.0, 2000.0):
            for stop in (45, 60, 82, 100, 133, 150, 199, 200, 201, 400, 1000, 2900):
                n, why, _ = QF.size(sz.rule, kind, risk, stop, balance=bal, room=room, tick_value=sz.tick_value)
                r = dataclasses.replace(pb, risk={"combine": risk, "funded": risk})
                m, why2 = r.contracts(kind, bal, room, stop)
                assert (n, why or "") == (m, why2 or ""), (kind, bal, room, risk, stop)
                p = dataclasses.replace(planted, risk={"combine": risk, "funded": risk})
                differs += int(p.contracts(kind, bal, room, stop)[0] != n)
    assert differs > 0


def test_item2_known_cases_by_hand_and_p16s_row():
    sz = QF.registered()
    days = _days(10)
    tr = {s: np.full(len(days), 100 * TICK / 0.5) for s in ("evening", "asia", "london", "ny")}
    ref = RES.StopReference(days, tr)
    reg = RES.Region({s: (0.5, 0.5 + 1e-9) for s in ("evening", "asia", "london", "ny_am", "ny_pm")},
                     (1.0, 3.0), {s: (0.5, 0.5) for s in ("evening", "asia", "london", "ny_am", "ny_pm")})
    rows = QF.realised(ref, reg, QF.one_band_caps(), sz, sessions=("london",), coords=((0, 6),))
    # k = 0.5 on a range of 200 ticks: a 100-tick stop, $50 a micro
    ev = _by(rows, session="london", phase="evaluation", level="S3=1000")
    assert ev["stop_days"] == 10 and ev["realised_q50"] == 1000.0 and ev["at_cap_share"] == 0.0
    fo = _by(rows, session="london", phase="funded_open", level=f"S4={sz.opening:g}")
    cap = sz.rule.cap_micros("funded", 0.0)
    assert fo["realised_q50"] == min(int(sz.opening // 50.0), cap) * 50.0
    assert fo["at_cap_share"] == float(int(sz.opening // 50.0) >= cap)
    p16 = _by(rows, session="p16", phase="p16_funded_open")
    rpc = sz.p16_stop * sz.tick_value
    assert p16["realised_q50"] == min(int(math.floor(sz.p16_opening / rpc)), cap) * rpc
    assert {r["phase"] for r in rows} == set(QF.PHASES)


# ------------------------------------------------------------------------------------------------ item 4


def _guard():
    s = importlib.util.spec_from_file_location("_draft_guard_for_q300", ROOT / "tests" / "test_combined_survey_draft.py")
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


def test_item4_the_cost_equals_the_drafts_guard_at_48_in_every_reading():
    g = _guard()
    for name in ("M", "C", "N_PLATEAU", "SEEDS_SCREEN", "SEEDS_DECIDING", "SEEDS_REREAD", "N_BASELINES",
                 "N_BASELINES_TIMED", "STRIDE_SCREEN", "STRIDE_DECIDING", "PROBES", "COST_LINE_H", "CHAIN_LINE_H",
                 "STAND_IN_MARGIN", "FILL_CELLS", "ARCHETYPES", "PRE_GATE"):
        assert getattr(CC, name) == getattr(g, name), name
    assert CC.G_DECLARED == g.G
    for broadcast in (True, False):
        for filled in (False, True):
            want, got = g._cost(broadcast=broadcast, filled=filled), CC.project(48, broadcast=broadcast, filled=filled)
            assert set(want) == set(got)
            for k in want:
                assert math.isclose(got[k], want[k], rel_tol=1e-12, abs_tol=1e-12), (broadcast, filled, k)


def test_item4_g_scales_the_screens_cells_only_and_refuses_off_grid():
    for filled in (False, True):
        a, b = CC.project(48, filled=filled), CC.project(96, filled=filled)
        for k in a:
            if k in ("arm:the screen: the cells", "arm:the screen: the cells' real paths"):
                assert math.isclose(b[k], 2 * a[k], rel_tol=1e-12)
            elif k.startswith("arm:") or k == "N":
                assert math.isclose(b[k], a[k], rel_tol=1e-12), k
        assert b["S"] > a["S"] and b["T2_F1F2"] > a["T2_F1F2"]
    for bad in (0, 50, 47.5, -48):
        with pytest.raises(CC.CostRefused):
            CC.project(bad)


def test_item4_a_measured_phase_rate_replaces_the_stand_in():
    fr = CC.filled_rates()
    same = CC.project(48, filled=True, phase_rate=(fr["design"]["stand_in"], fr["real"]["stand_in"]))
    base = CC.project(48, filled=True)
    assert all(math.isclose(same[k], base[k], rel_tol=1e-12) for k in base)
    lower = CC.project(48, filled=True, phase_rate=(fr["design"]["stand_in"] / 2, fr["real"]["stand_in"] / 2))
    assert lower["S"] < base["S"]
    with pytest.raises(CC.CostRefused):
        CC.project(48, filled=False, phase_rate=(1.0, 1.0))
    rows = CC.rows_for((48, 96))
    assert {(r["G"], r["rates"]) for r in rows} == {(g, n) for g in (48, 96) for n in ("r10", "filled",
                                                                                         "filled_one_lane")}


# ------------------------------------------------------------------------------------------------ the script

DRIVER = r'''
import hashlib, json, sys
from pathlib import Path
root, tmp = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "tests"))
import pandas as pd
import test_q300_fill as TQ
from extended import combined_base as CBS, resolution_range as RES, price_levels as PL
reg, ref = TQ._region(), TQ._ref()
def put(df, name):
    p = tmp / name
    df.to_csv(p, index=False)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    man = {"sha256": sha, "script": RES.SCRIPT, "git_commit": "0" * 40,
           "provenance": {"clean_run": {"name": "synthetic"}}}
    Path(str(p) + ".manifest.json").write_text(json.dumps(man), encoding="utf-8")
    return p, sha
mp, msha = put(pd.DataFrame({"session": ["x"]}), "map.csv")
sp, ssha = put(ref.frame(), "stops.csv")
def load_region(path, sha256):                 # the hand region stands for the map (its loader has its own tests)
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha256:
        raise CBS.BaseRefused("REFUSED: synthetic sha")
    return reg
CBS.load_region = load_region
def load(path, *, sha256):                     # the real loader's checks bar its manifest's clean-run fields
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha256:
        raise RES.RangeRefused("REFUSED: synthetic sha")
    return RES.StopReference.from_csv(Path(path).read_bytes())
RES.StopReference.load = staticmethod(load)
import importlib.util
spec = importlib.util.spec_from_file_location("q300_script", root / "scripts" / "q300_fill.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
out = tmp / "res"; out.mkdir()
args = ["--map", str(mp), "--map-sha256", msha, "--stops", str(sp), "--stops-sha256", ssha, "--results-dir", str(out)]
code = mod.main(args)
again = mod.main(args)
other = tmp / "res2"; other.mkdir()
bad = mod.main(["--map", str(mp), "--map-sha256", "1" * 64, "--stops", str(sp), "--stops-sha256", ssha,
                "--results-dir", str(other)])
mans = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in out.glob("*.manifest.json")}
finds = [str(f) for p in out.glob("*.csv") for f in PL.scan_path(p)]
print(json.dumps({"code": code, "again": again, "bad": bad, "files": sorted(mans), "other": sorted(x.name for x in other.iterdir()),
                  "exploratory": sorted({bool(m.get("exploratory")) for m in mans.values()}), "findings": finds}))
'''


def test_the_script_writes_three_exploratory_results_on_synthetic_files(tmp_path):
    drv = tmp_path / "driver.py"
    drv.write_text(DRIVER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run([sys.executable, str(drv), str(ROOT), str(tmp_path)], cwd=str(ROOT), env=env,
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, (r.stdout[-2000:], r.stderr[-3000:])
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["code"] == 0 and got["again"] == 2 and got["bad"] == 2       # never overwritten; a wrong sha refused
    assert got["other"] == []                                                # a refused input writes nothing
    assert got["files"] == sorted(f"{n}.csv.manifest.json" for n in ("q300_stand_asides", "q300_realised_risk",
                                                                      "q300_cost"))
    assert got["exploratory"] == [True] and got["findings"] == []

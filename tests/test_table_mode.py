"""Q-306d round 2: the survey walker's table mode -- a solved state table executed as the solve modelled it -- on
synthetic data only (no bar store, no result file; every export and tree in a temporary folder).

What is held:
* **the collect bracket, exactly** (`three_way_baseline.table_collect` on `fractions.Fraction`, over fractional cushions
  and unequal exit costs): the target the shortfall's least whole tick, taken only within the widest R; the stop
  L = min(l, c - e - x_s), fractional, never rounded (E-237); **the gross zero** (p g d - (1 - p) L = 0), **the net
  minus the costs** (-(e + p x_t + (1 - p) x_s)), **no exit past the floor** (the loss at most the room), the win at
  least the need; and the planted controls (a target one tick shorter misses the need; a stop one tick wider, where
  the room binds, passes the floor);
* **the room sizing** (`table_room_n`) is the solve's `n_room` (`state_solve.py`) on seeded random rooms, units and
  caps, and on Fractions the strict bound n u < room <= (n + 1) u;
* **the walker** (`tests/table_mode_child.py walker`, its own process): a table of every action kind installed on the
  survey runner's toy design runs, every trade at its leaf's R, sized and bracketed as the solve does (the child's
  own recomputation from the facts), with counts of each so a vacuous pass shows;
* **no table, no change** (`tests/table_mode_child.py noop`, slow): the survey route's race, the runner's unit, B-I3's
  door with H4-B's way, and the screen's path, digested to the byte here and in the base commit's tree (`git archive`
  of `BASE_COMMIT`), equal; the digest itself bites on a one-byte change;
* **the refusals**: `with_table` on a per-phase route, a route under a table already, a bad or empty R, two R sharing
  a label; `set_table` twice, off the race, or not a `TableMode`; `TableMode`'s non-positive terms;
* **the plumbing**: the table key is one the reading refuses to identify across (`IDENTITY_OFF_KEYS`), the table laws
  are stand-asides the checkpoint books nothing for, the export's table columns pass the Studio check whole and in
  order only;
* **the audit** (`checkpoint_audit.table_rows`): a room-sized trade at min(the engine's count, the solve's room
  sizing), a collect trade at the shortfall's whole tick and the table's least R holding it, each planted mismatch a
  FAIL; **the elected funded rebuild** (A14 = elected, item 5): the design's terms carry the limit and the doubled
  cap, the room the nearer of the floor's and the day's, a loss liquidated at the limit, a trade after the day lost
  it a mismatch, the payout at the doubled cap; the same log under the unelected terms mismatches.
"""
from __future__ import annotations

import dataclasses
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import types
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from extended import results as XR  # noqa: E402,F401  (puts the vendored tree on the path)
from extended import three_way_baseline as TB  # noqa: E402

pytestmark = pytest.mark.records  # Q-240: the children's toy designs read a records file (scripts/records_scan.py)

CHILD = ROOT / "tests" / "table_mode_child.py"
#: the commit before Q-306d's walker change (master at the brief): the no-table outputs are held equal to its
BASE_COMMIT = "cba1c06"
#: the base tree's files: the code, the configs, the records and the vendored snapshot's committed part
ARCHIVE_PATHS = ("config", "conftest.py", "docs", "extended", "identity", "prereg", "pyproject.toml", "scripts",
                 "tests", "vendor/stage2/config", "vendor/stage2/data", "vendor/stage2/propedge",
                 "vendor/stage2/scripts", "vendor/stage2/vendor", "vendor/stage2/prereg",
                 "vendor/stage2/pyproject.toml", "vendor/MANIFEST_stage2.sha256", "results", "vendor/stage2/results",
                 "CHARTER.md", "DECISIONS.md", "DIRECTIVE.md", "README.md", ".gitattributes")
#: the git-ignored inputs the toy designs read (as `scripts/run_clean.py --supply` links them)
IGNORED_INPUTS = ("f13_resolution_map.csv", "f13_stop_reference.csv", "s1_range.csv")


def _env() -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    return env


def _child(section: str, root: Path = ROOT) -> dict:
    r = subprocess.run([sys.executable, str(root / "tests" / "table_mode_child.py"), section], cwd=str(root),
                       env=_env(), capture_output=True, text=True, timeout=900)
    assert r.stdout.strip(), r.stderr[-3000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


# ------------------------------------------------------------------------------------------------ the collect bracket


ROOMS = (Fr(1999, 3), Fr(41017, 100), Fr(250), Fr(9001, 7), Fr(31, 2), Fr(7, 2))   # the last under some costs
NEEDS = (Fr(150), Fr(2873, 20), Fr(1, 3), Fr(150) - Fr(9001, 1000))
COSTS = ((Fr(137, 100), Fr(5, 4), Fr(31, 10), Fr(47, 10)),       # (e, x_t, x_s, x_f): unequal on purpose
         (Fr(0), Fr(1, 8), Fr(9, 4), Fr(9, 4)), (Fr(53, 20), Fr(0), Fr(1, 2), Fr(7, 3)))
DS = (Fr(1, 2), Fr(5, 2), Fr(25, 4), Fr(14))                   # the position's dollars a tick
STOPS = (8, 20, 53)


def test_the_collect_bracket_is_driftless_net_of_its_costs_exactly():
    """B-1: the target placed at the solve's target-side cost `ct` (here also an unequal one, never the race's e + x_t),
    the race's own costs pricing the P&L: the gross zero, the net minus the race's costs, no exit past the floor."""
    seen = {"traded": 0, "out_of_menu": 0, "room_binds": 0, "no_room": 0, "solve_ct": 0}
    for room in ROOMS:
        for need in NEEDS:
            for e, xt, xs, xf in COSTS:
                for ct_given in (None, Fr(97, 40), Fr(0)):
                    ct = e + xt if ct_given is None else ct_given
                    for d in DS:
                        for stop in STOPS:
                            c = TB.table_collect(need, d, e, xt, xs, xf, room, stop, 3.0, ct_given)
                            g = c["g"]
                            assert g >= 1 and g * d >= need + ct and (g == 1 or (g - 1) * d < need + ct)
                            assert c["g_max"] == math.floor(3 * stop) and c["traded"] == (g <= c["g_max"])
                            assert c["L"] == min(stop * d, room - e - xs)               # fractional, never rounded
                            assert c["L_fill"] == min(stop * d, room - e - max(xs, xf))
                            if c["L"] <= 0:
                                seen["no_room"] += 1
                                assert "p" not in c
                                continue
                            p, L = c["p"], c["L"]
                            assert isinstance(p, Fr) and 0 < p < 1
                            assert p * g * d - (1 - p) * L == 0                           # the gross: zero
                            net = p * c["win"] + (1 - p) * c["loss"]
                            assert net == -(e + p * xt + (1 - p) * xs)                   # the net: minus the costs
                            assert c["loss"] >= -room                                    # never past the floor
                            assert c["win"] == -e + g * d - xt                           # the engine's costs price it
                            if ct_given is None:
                                assert c["win"] >= need                                  # a win makes the day
                                if g > 1:                                                # a tick shorter misses it
                                    assert -e + (g - 1) * d - xt < need
                            else:
                                seen["solve_ct"] += 1
                            if L < stop * d:                                             # a tick wider: past the floor
                                seen["room_binds"] += 1
                                assert -e - (L + d) - xs < -room
                            seen["traded" if c["traded"] else "out_of_menu"] += 1
    assert all(v > 0 for v in seen.values()), seen


def test_the_room_sizing_is_the_solves_n_room():
    from extended import state_solve as SS

    rng = np.random.default_rng(306_4)                  # the test's own seed, fixed here
    room = rng.uniform(0.0, 5000.0, 4000)
    rpc = rng.choice([2.5, 5.0, 12.5, 25.0, 50.0], 4000)
    side = rng.uniform(0.0, 3.0, 4000)
    room[:200] = (rpc[:200] + side[:200]) * rng.integers(1, 40, 200)   # rooms on a whole count of units
    want = SS.n_room(room, rpc + side)
    got = np.array([TB.table_room_n(float(a), float(b), float(c)) for a, b, c in zip(room, rpc, side)])
    assert np.array_equal(got, want.astype(int))
    caps = rng.integers(0, 60, 4000)
    capped = np.array([TB.table_room_n(float(a), float(b), float(c), int(k))
                       for a, b, c, k in zip(room, rpc, side, caps)])
    assert np.array_equal(capped, np.minimum(want.astype(int), caps))
    for r in ROOMS:
        for u_rpc, u_side in ((Fr(25, 2), Fr(137, 100)), (Fr(5), Fr(0)), (Fr(1, 3), Fr(1, 7))):
            n = TB.table_room_n(r, u_rpc, u_side)
            u = u_rpc + u_side
            assert n * u < r <= (n + 1) * u or (n == 0 and r <= u)
    assert TB.table_room_n(Fr(100), Fr(10), Fr(0)) == 9                  # strictly inside: 10 units fill it
    with pytest.raises(ValueError, match="positive"):
        TB.table_room_n(100.0, 0.0, 0.0)


# ------------------------------------------------------------------------------------------------ the walker


def test_the_walker_executes_a_table_of_every_kind_as_the_solve_does():
    got = _child("walker")
    assert got["ok"], (got.get("error"), got.get("problems"), got.get("trace", "")[-1500:])
    c = got["counts"]
    assert c["booked"] == c["dollar"] + c["room_sized"] + c["collect"] and min(
        c["dollar"], c["room_sized"], c["collect"], c["room_bites"]) > 0, c
    assert got["grid"] == sorted(got["grid"]) and len(got["grid"]) >= 3
    assert got["halves"] == {"route_only": "refused"} and got["no_table"] != "admitted"
    assert got["mode"]["r_max"] == 3.0
    # B-1: the solve's costs differ from the engine's at every table trade, so the counts and targets above were
    # sized on the solve's (checked against `state_solve.spec_from_inputs`' Cost in the child), not on the fee
    assert c["room_cost_differs"] == c["room_sized"] and c["collect_cost_differs"] == c["collect"]


def test_a_table_on_the_checkpoints_own_path_exports_and_audits_exact():
    """m-8: before any heavy run, the checkpoint's runner (`CombinedRunner` with Q-304's conventions, M3 and the regime
    scale, A14 off) on a tiny synthetic world, the toy table installed through a synthetic solve and its inputs,
    exported and audited: `table_match` exact on every trade, every leaf kind present (`table_mode_child.py
    checkpoint`)."""
    got = _child("checkpoint")
    assert got["ok"], (got.get("error"), got.get("problems"), got.get("trace", "")[-1500:])
    assert got["conventions"] == {"regime": True, "q304": True, "m3": True}
    tm = got["table_match"]
    assert tm and all(x["status"] == "PASS" and x["matched"] == x["trades"] > 0 and x["differ"] == 0
                      and x["rescaled_by_8"] == 0 for x in tm.values()), tm
    for kind in ("dollar", "room_sized", "collect"):
        assert sum(int(x["by_leaf_kind"].get(kind, 0)) for x in tm.values()) > 0, (kind, tm)
    # Q-306e: the non-trades against the leaf (none held at an abandon leaf, no account dry at a trading leaf, B-2);
    # the abandons are inferred from the table, never observed, so their count proves nothing and is not asserted
    assert all(x["idle"]["status"] != "FAIL" and x["idle"]["held_at_abandon_leaf"] == 0
               and x["idle"]["dry_at_trading_leaf"] == 0 for x in tm.values()), tm


def test_under_the_v1b_rule_no_account_is_held_at_an_absorbing_no_trade_band_and_the_cap_holds():
    """Q-306f: m-8's path under a tiny solve's table exported by config/state_solve_v1b.yaml's rule
    (`table_mode_child.py checkpoint_v1b`): every trade matched; no account held to the journey's end at a no-trade
    leaf except at a band kept for want of a legal action (the rule's counted exception); the five-account cap held;
    and the control -- the same table exported without the rule -- holds accounts to the end at bands the rule
    replaces (the Q-306e pathology reproduced, so the check is not vacuous)."""
    got = _child("checkpoint_v1b")
    assert got["ok"], (got.get("error"), got.get("problems"), got.get("trace", "")[-1500:])
    tm = got["table_match"]
    # every trade matched, or rescaled by #8 (m-9: reported apart, the audit's FLAG); none differs or is unrebuilt
    assert tm and all(x["status"] != "FAIL" and x["matched"] + x["rescaled_by_8"] == x["trades"] > 0
                      and x["differ"] == 0 and x["unknown_state"] == 0 for x in tm.values()), tm
    assert all(x["idle"]["status"] != "FAIL" and x["idle"]["held_at_abandon_leaf"] == 0
               and x["idle"]["dry_at_trading_leaf"] == 0 for x in tm.values()), tm
    assert all(h["class"] == "kept_no_legal" for x in tm.values() for h in x["idle"]["held"]), tm
    assert all(0 < x["live_max"] <= x["cap"] == 5 for x in tm.values()), tm
    assert any(h["class"] == "replaced" for h in got["control_held"]), got["control_held"]
    assert sum(v["replaced"] for v in got["absorbing"].values()) > 0, got["absorbing"]



def test_under_the_v1c_close_no_account_is_held_at_all_and_the_cap_holds():
    """E-448: m-8's path under the same tiny solve's table exported by config/state_solve_v1c.yaml (v1b plus
    `export.kept_no_legal: close`, `table_mode_child.py checkpoint_v1c`): every trade matched; no account held to the
    journey's end at a no-trade leaf at all, none trading at an abandon leaf; the five-account cap held; and the
    control -- the same table exported without the rule -- still holds accounts to the end (not vacuous)."""
    got = _child("checkpoint_v1c")
    assert got["ok"], (got.get("error"), got.get("problems"), got.get("trace", "")[-1500:])
    tm = got["table_match"]
    assert tm and all(x["status"] != "FAIL" and x["matched"] + x["rescaled_by_8"] == x["trades"] > 0
                      and x["differ"] == 0 and x["unknown_state"] == 0 for x in tm.values()), tm
    assert all(x["idle"]["status"] != "FAIL" and x["idle"]["held_at_abandon_leaf"] == 0
               and x["idle"]["traded_at_abandon_leaf"] == 0 and x["idle"]["dry_at_trading_leaf"] == 0
               and x["idle"]["held_to_end_at_no_trade"] == 0 and x["idle"]["held"] == [] for x in tm.values()), tm
    assert all(0 < x["live_max"] <= x["cap"] == 5 for x in tm.values()), tm
    assert got["control_held"], got["control_held"]


def _close_policy():
    """E-448's toy table: `_idle_policy`'s evaluation; a funded account abandoned below a $1,800 loss (v1c's close of a
    no-legal band), a $250 2R ask above."""
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded abandon", 0.0, None, 0, True)),
                                        (-1800.0, Leaf("funded $250 2R", 250.0, 2.0, 1))))
    return RiskPolicy(id="q306f_close_toy", root=Phase(combine=_idle_policy().root.combine, funded=funded))


def test_a_funded_close_inferred_from_the_table_ends_the_life_and_a_trade_after_it_fails():
    """E-448 (`checkpoint_audit.table_lives` with the rebuild, `table_idle`): a funded account trading on the third and
    fifth sessions, its rebuilt state from the sixth a $1,900 loss (the table's leaf there abandon) -- the life ends at
    the fifth's close, inferred from the table (not observed), its seat freed; without the rebuild it stays open (the
    control). The planted pair: the same account trading again on the seventh FAILs (a session held and a trade at the
    abandon leaf)."""
    from extended import checkpoint_audit as CA
    from extended import checkpoint_table as CT

    CA_, R, days, t, lv, _tb, sig = _idle_case(plant=False)
    pol = _close_policy()
    tb = CA.Table(pol.id, pol.id, pol, (), float(CT._config()["room_sized_sentinel"]), "synthetic")

    def case(trades: tuple[int, ...]):
        rows = t.copy()
        extra = pd.DataFrame({"row": range(len(rows), len(rows) + len(trades)), "date": [days[s] for s in trades],
                              "acct": "funded-0", "kind": "funded", "pnl_net": 0.0, "h4_room": 2000.0})
        rows = pd.concat([rows, extra], ignore_index=True)
        L = CA.Life("funded-0", "funded", 2, 2, max(trades), 9, "open", frozenset(trades))
        sess = {("funded-0", s): ((0.0 if s <= 4 else -1900.0), -2000.0, 0, 0.0, False, False, s, 2)
                for s in range(2, 10)}
        return rows, [*lv, L], CA.Rebuild("ok", sessions=sess)

    rows, lv2, fr = case((2, 4))
    got = {L.acct: L for L in CA.table_lives(lv2, rows, days, R, tb, fr)}
    assert (got["funded-0"].status, got["funded-0"].end) == (CA.ABANDONED, 4)
    assert not any(L.status == CA.UNTRADED for L in got.values())       # combine-1's pass is funded-0's
    assert {L.acct: L for L in CA.table_lives(lv2, rows, days, R, tb)}["funded-0"].status == "open"   # no rebuild
    c = CA.table_idle(list(got.values()), rows, days, R, tb, fr, sig)
    assert c.status != "FAIL" and c.counts["held_at_abandon_leaf"] == 0 and c.counts["traded_at_abandon_leaf"] == 0
    assert c.counts["abandons_inferred"] == 2 and "inferred from the table" in c.summary, c.summary
    z = CA.zombies(list(got.values()), days, R, 50.0, 5)
    assert z.counts["never_end"] == 0
    rows, lv2, fr = case((2, 4, 6))                                      # the plant: it trades after the close
    L2 = CA.table_lives(lv2, rows, days, R, tb, fr)
    bad = CA.table_idle(L2, rows, days, R, tb, fr, sig)
    assert bad.status == "FAIL" and bad.counts["held_at_abandon_leaf"] == 1, bad.summary
    assert bad.counts["traded_at_abandon_leaf"] == 1, bad.summary
    assert any("funded-0" in e and "trades at a state whose leaf is abandon" in e for e in bad.examples), bad.examples


def test_a_manifest_naming_v1c_reads_its_export_block_and_a_wrong_hash_refuses():
    """N-3 (E-448): a table whose manifest names config/state_solve_v1c.yaml (its line-ending-free hash) is read with
    v1c's export block, the close key in it; the same manifest with another hash refuses."""
    from extended import checkpoint_table as CT
    from extended import state_solve_inputs as SI

    rel = "config/state_solve_v1c.yaml"
    t = types.SimpleNamespace(manifest={"parameters": {"config": rel, "config_sha256": SI.sha256_file(ROOT / rel)}})
    ex = CT._config(t)["export"]
    assert ex["kept_no_legal"] == "close" and ex["absorbing_no_trade"] == "best_action", ex
    t.manifest["parameters"]["config_sha256"] = "0" * 64
    with pytest.raises(CT.TableRefused):
        CT._config(t)

def _base_tree(dest: Path) -> Path | None:
    """`BASE_COMMIT`'s tree in `dest` (`git archive`), the ignored inputs copied, the objects shared (alternates) so
    a pinned-commit read works, and this round's child script added -- or None where it cannot be built."""
    try:
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=str(ROOT), capture_output=True,
                                text=True, timeout=60, check=True).stdout.strip()
        subprocess.run(["git", "cat-file", "-e", f"{BASE_COMMIT}^{{commit}}"], cwd=str(ROOT), capture_output=True,
                       timeout=60, check=True)
        tar = subprocess.run(["git", "archive", "--format=tar", BASE_COMMIT, *ARCHIVE_PATHS], cwd=str(ROOT),
                             capture_output=True, timeout=600, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return None
    with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
        tf.extractall(dest, filter="data")
    for name in IGNORED_INPUTS:
        for f in (name, name + ".manifest.json"):
            src = ROOT / "results" / f
            if not src.is_file():
                return None
            shutil.copyfile(src, dest / "results" / f)
    subprocess.run(["git", "init", "-q", str(dest)], capture_output=True, timeout=60, check=True)
    objs = Path(common) if Path(common).is_absolute() else ROOT / common
    alt = str((objs / "objects").resolve()).replace("\\", "/") + "\n"
    (dest / ".git" / "objects" / "info" / "alternates").write_bytes(alt.encode("utf-8"))   # LF: git reads a CR in
    shutil.copyfile(CHILD, dest / "tests" / CHILD.name)
    return dest


@pytest.mark.slow
def test_without_a_table_the_walker_writes_what_the_base_commit_wrote(tmp_path):
    base = _base_tree(tmp_path / "base")
    if base is None:
        pytest.skip(f"the base commit {BASE_COMMIT}'s tree cannot be built in this clone")
    new = _child("noop")
    old = _child("noop", base)
    assert new["ok"] and old["ok"], (new.get("error"), old.get("error"), old.get("trace", "")[-1500:])
    assert set(new["digests"]) == {"route", "runner", "door", "screen"}
    assert new["digests"] == old["digests"]


def test_the_digest_bites_on_one_byte():
    import table_mode_child as C

    a = np.arange(12, dtype=float)
    b = a.copy()
    b[7] = np.nextafter(b[7], 1e9)
    assert C.digest({"x": a}) == C.digest({"x": a.copy()}) and C.digest({"x": a}) != C.digest({"x": b})
    f1 = pd.DataFrame({"a": [1.0, 2.0], "b": ["x", "y"]})
    f2 = f1.copy()
    f2.loc[1, "b"] = "z"
    assert C.digest([f1]) != C.digest([f2])


# ------------------------------------------------------------------------------------------------ the refusals


def test_the_table_mode_refuses_what_it_does_not_model():
    from extended import survey_route as SR

    rt = types.SimpleNamespace(phase_w=None, table_rs=None, slots=(types.SimpleNamespace(w=1.5),), provenance={},
                               design_id="d")
    for bad, match in (({"phase_w": object()}, "per-phase"), ({"table_rs": (1.0,)}, "already")):
        with pytest.raises(SR.RouteRefused, match=match):
            SR.with_table(types.SimpleNamespace(**{**vars(rt), **bad}), [1.0], "t")
    for rs, match in (([], "no R"), ([0.0], "positive"), ([True], "positive"), ([math.inf], "positive"),
                      ([1.0, 1.0000001], "label")):
        with pytest.raises(SR.RouteRefused, match=match):
            SR.with_table(rt, rs, "t")
    mode = TB.TableMode(sentinel=100000.0, r_max=3.0, table_id="t", rs=(1.0, 3.0), costs=toy_costs())
    for k in ("sentinel", "r_max"):
        for v in (0.0, -1.0, math.inf, True):
            with pytest.raises(ValueError, match=k):
                TB.TableMode(**{"sentinel": 100000.0, "r_max": 3.0, "rs": (3.0,), "costs": toy_costs(), k: v})
    with pytest.raises(ValueError, match="TableCosts"):                     # B-1: never without the solve's costs
        TB.TableMode(sentinel=100000.0, r_max=3.0, rs=(3.0,))
    for rs in ((), (0.0,), (True,)):
        with pytest.raises(ValueError, match="carried R"):
            TB.TableMode(sentinel=100000.0, r_max=3.0, rs=rs, costs=toy_costs())
    assert mode.room_sized(100000.0) and not mode.room_sized(99999.0) and not mode.room_sized(None)
    race = object.__new__(TB.RaceOver)
    object.__setattr__(race, "_table", None)
    object.__setattr__(race, "_mode", "race")
    with pytest.raises(ValueError, match="TableMode"):
        race.set_table({"sentinel": 1})
    race.set_table(mode)
    assert object.__getattribute__(race, "_table") is mode
    with pytest.raises(ValueError, match="already"):
        race.set_table(mode)
    walk = object.__new__(TB.RaceOver)
    object.__setattr__(walk, "_table", None)
    object.__setattr__(walk, "_mode", "walk")
    with pytest.raises(ValueError, match="race outcome"):
        walk.set_table(mode)


def test_the_table_laws_and_columns_are_plumbed():
    from extended import combined_checkpoint as CK
    from extended import studio_export as SE
    from extended import survey_reading as RD
    from extended import survey_route as SR

    assert TB.TABLE_KEY in RD.IDENTITY_OFF_KEYS
    assert set(TB.TABLE_LAWS) <= set(CK.RACE_STAND_ASIDES)
    assert tuple(CK.UNBOOKED_CONVENTION_LAWS) == ("below_min",) + tuple(TB.TABLE_LAWS) == tuple(SR.CONVENTION_LAWS)
    SE.check_columns(list(SE.COLUMNS) + list(SE.TABLE_COLUMNS))
    SE.check_columns(list(SE.COLUMNS) + list(SE.Q304_COLUMNS) + list(SE.TABLE_COLUMNS))
    for bad in (list(SE.COLUMNS) + list(reversed(SE.TABLE_COLUMNS)), list(SE.COLUMNS) + list(SE.TABLE_COLUMNS[:-1]),
                list(SE.COLUMNS) + list(SE.TABLE_COLUMNS) + list(SE.Q304_COLUMNS)):
        with pytest.raises(SE.ExportRefused):
            SE.check_columns(bad)


# ------------------------------------------------------------------------------------------------ the audit


ELECTED = "S3=1000|S2=flat|A14=elected|set=1"
OFF = "S3=1000|S2=flat|A14=off|set=1"


def _policy():
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

    from extended import checkpoint_table as CT

    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded $250 3R", 250.0, 3.0, 1)),
                                        (0.0, Leaf("funded collect $250", 250.0, None, 1, False, "collect"))))
    return RiskPolicy(id="q306d_audit_toy", root=Phase(combine=Leaf("combine room 3R", CT.room_sized_sentinel(), 3.0,
                                                                    1), funded=funded))


#: the toy's solve costs a micro (two rungs, stops 20 and 60 ticks at scale 1; per tier the target side, the stop
#: side its target side plus $0.50): the audit's and the race's alike
TOY_TIERS = (("combine", "combine", 50), ("funded_0", "funded", 20), ("funded_1500", "funded", 30),
             ("funded_2000", "funded", 50))
TOY_TARGET = {"combine": (0.80, 0.95), "funded_0": (0.30, 0.41), "funded_1500": (0.33, 0.44), "funded_2000": (0.36, 0.47)}


def toy_costs() -> "TB.TableCosts":
    return TB.TableCosts(stop_ticks=(20, 60), tick_scales=(1.0, 1.0), tick_value=0.5, tiers=TOY_TIERS,
                         target_side=tuple(TOY_TARGET[n] for n, _, _ in TOY_TIERS),
                         stop_side=tuple(tuple(x + 0.5 for x in TOY_TARGET[n]) for n, _, _ in TOY_TIERS),
                         source="toy")


def _table():
    from extended import checkpoint_audit as CA
    from extended import checkpoint_table as CT

    pol = _policy()
    cfg = CT._config()
    sc = CA.SolveCosts((20, 60), (1.0, 1.0), 0.5, TOY_TIERS, dict(TOY_TARGET),
                       {n: tuple(x + 0.5 for x in v) for n, v in TOY_TARGET.items()}, "toy")
    return CA.Table(pol.id, pol.id, pol, (), float(cfg["room_sized_sentinel"]), "synthetic",
                    max(float(r) for r in cfg["funded_menu"]["rrs"]), tuple(CT.table_rs(pol)), sc)


def _state(phase: str, balance: float) -> dict:
    from propedge.campaign.risk_policy import MLL, NO_LINE

    return {"phase": phase, "balance": balance, "cushion": 2000.0 + balance, "cushion_frac": (2000.0 + balance) / MLL,
            "days_in_state": 0, "win_days": 0, "line_gap": NO_LINE, "request_day": 0}


def _audit_rows():
    """Two trades: an evaluation's room-sized ask and a funded collect trade, each as the walker's table mode books it
    (the numbers chosen by hand, the expectations written out below)."""
    from extended import checkpoint_audit as CA

    R = CA.rules()
    stop, rpc = 20, 20 * 0.25 * 2.0                         # $10 a micro at the stop: rung 1 (20 ticks at scale 1)
    unit = TOY_TARGET["combine"][0] + 0.5                   # the solve's stop side a micro at the Combine: $1.30
    # the room-sized ask at a $300 room: the engine's count min(the cap, floor(300 / 10)) = 30, the solve's n x 11.30
    # strictly inside 300: 26 (the engine's own stop side, logged beside, $1.70: never sized on)
    assert R.combine_cap_micros >= 30 and "combine" in R.room_capped
    win = float(dict(R.funded_rules)["std_winning_day_min"])
    cap_f = CA.funded_cap(R, 500.0)
    tier = next(n for n, ph, c in TOY_TIERS if ph == "funded" and c == cap_f)
    n_f = min(25, cap_f)                                    # the $250 collect ask under the cap at $500
    d = n_f * rpc / stop
    ct = n_f * TOY_TARGET[tier][0]                          # the solve's target side for the position
    ct_eng = 7.3                                            # the engine's own, which prices the P&L
    g = math.ceil((win - 40.0 + ct) / d)                     # the session's P&L before it $40: the need $110
    rows = pd.DataFrame([
        {"row": 0, "date": "2021-03-01", "acct": "combine-0", "kind": "combine", "h4_R": 3.0, "h4_stop_ticks": stop,
         "scale": 1.0, "h4_room": 300.0, "contracts": 26, "cap_micros": R.combine_cap_micros, "h4_d": 26 * rpc / stop,
         "h4_G_ticks": 60.0, "h4_exit": "stop", "pnl_net": -26 * (rpc + 1.7), "h4_table_unit_cost": unit,
         "h4_table_unit_cost_engine": 1.7, "h4_table_contracts_engine": 30, "h4_table_collect": False,
         "h4_table_need": np.nan, "h4_table_collect_ct": np.nan, "h4_table_collect_ct_engine": np.nan,
         "h4_table_rung": 1, "h4_table_tier": "combine"},
        {"row": 1, "date": "2021-03-02", "acct": "funded-0", "kind": "funded", "h4_R": 3.0, "h4_stop_ticks": stop,
         "scale": 1.0, "h4_room": 2500.0, "contracts": n_f, "cap_micros": cap_f, "h4_d": d,
         "h4_G_ticks": float(g), "h4_exit": "target", "pnl_net": g * d - ct_eng, "h4_table_unit_cost": np.nan,
         "h4_table_unit_cost_engine": np.nan, "h4_table_contracts_engine": np.nan, "h4_table_collect": True,
         "h4_table_need": win - 40.0, "h4_table_collect_ct": ct, "h4_table_collect_ct_engine": ct_eng,
         "h4_table_rung": 1, "h4_table_tier": tier}])
    states = {0: _state("combine", -1000.0), 1: _state("funded", 500.0)}
    return R, rows, states, {1: 40.0}


def test_the_audit_reads_room_sized_and_collect_trades_as_the_walker_takes_them():
    from extended import checkpoint_audit as CA

    R, rows, states, day = _audit_rows()
    tb = _table()
    tr = CA.table_rows(rows, R, tb, states, day)
    assert list(tr["leaf_kind"]) == ["room_sized", "collect"]
    assert bool(tr["rr_ok"].all() and tr["risk_ok"].all()), tr["why"].tolist()
    assert list(tr["want_n"]) == [26.0, float(rows.loc[1, "contracts"])]
    c = CA.table_match(rows, R, tb, states, day)
    assert c.status == "PASS" and c.counts["matched"] == 2
    plants = {"the engine's count": (0, "contracts", 30), "the engine's count logged": (0, "h4_table_contracts_engine",
                                                                                        29),
              "no unit cost": (0, "h4_table_unit_cost", np.nan), "a target a tick wider": (1, "h4_G_ticks", None),
              "another R": (1, "h4_R", 1.0), "another need": (1, "h4_table_need", 150.0),
              "not marked collect": (1, "h4_table_collect", False), "a strategy trade marked": (0, "h4_table_collect",
                                                                                              True),
              "a target exit netting less": (1, "pnl_net", None), "another rung": (0, "h4_table_rung", 2),
              "another tier": (1, "h4_table_tier", "funded_2000"),
              "the engine's cost as the solve's": (0, "h4_table_unit_cost", 1.7)}
    for what, (i, col, val) in plants.items():
        p = rows.copy()
        if val is None:
            val = float(p.loc[i, col]) + (1.0 if col == "h4_G_ticks" else -1.0)
        p[col] = p[col].astype(object)
        p.loc[i, col] = val
        got = CA.table_match(p, R, tb, states, day)
        assert got.status == "FAIL" and got.counts["differ"] == 1, (what, got.summary)
    # without the session's P&L the need cannot be rebuilt: a FAIL, never a silent pass
    assert CA.table_match(rows, R, tb, states, None).status == "FAIL"
    # B-1's two plants (the red team's): each consistent with itself, each a FAIL -- the audit's cost is the solve's
    # input file's, never the log's
    p = rows.copy()
    p["h4_table_unit_cost"] = p["h4_table_unit_cost"].astype(object)
    p.loc[0, "h4_table_unit_cost"], p.loc[0, "contracts"] = 0.0, 29           # unit 0: ceil(300 / 10) - 1 = 29
    got = CA.table_match(p, R, tb, states, day)
    assert got.status == "FAIL" and got.counts["differ"] == 1 and "stop-side cost" in got.examples[0], got.summary
    q = rows.copy()
    dd = float(q.loc[1, "h4_d"])
    g0 = max(math.ceil((win_need(R) + 0.0) / dd - 1e-9), 1)
    assert (g0, int(q.loc[1, "h4_G_ticks"])) == (11, 12)                        # the red team's 11 against 12
    for col in ("h4_table_collect_ct", "h4_G_ticks", "pnl_net", "h4_table_collect_ct_engine"):
        q[col] = q[col].astype(object)
    q.loc[1, "h4_table_collect_ct"], q.loc[1, "h4_G_ticks"] = 0.0, float(g0)
    q.loc[1, "pnl_net"], q.loc[1, "h4_table_collect_ct_engine"] = g0 * dd, 0.0
    got = CA.table_match(q, R, tb, states, day)
    assert got.status == "FAIL" and got.counts["differ"] == 1 and "target-side cost" in got.examples[0], got.summary
    # m-9: a trade #8 rescaled (its count asked the leaf's, fewer traded) is reported apart, a FLAG, not matched
    r9 = rows.copy()
    r9["h4_contracts_asked"] = [26.0, np.nan]
    r9.loc[0, "contracts"] = 20
    got = CA.table_match(r9, R, tb, states, day)
    assert got.status == "FLAG" and got.counts["rescaled_by_8"] == 1 and got.counts["matched"] == 1


def win_need(R) -> float:
    return float(dict(R.funded_rules)["std_winning_day_min"]) - 40.0


def _idle_policy():
    """Q-306e's toy table: an evaluation abandoned below a $500 loss, a $500 2R ask above; a funded account at no
    trade from its start up to $100 of profit (absorbing: no session changes it), a $250 2R ask above."""
    from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

    combine = Tiers(on="balance", tiers=((-1e9, Leaf("combine abandon", 0.0, None, 0, True)),
                                         (-500.0, Leaf("combine $500 2R", 500.0, 2.0, 1))))
    funded = Tiers(on="balance", tiers=((-1e9, Leaf("funded no trade", 250.0, 1.0, 0)),
                                        (100.0, Leaf("funded $250 2R", 250.0, 2.0, 1))))
    return RiskPolicy(id="q306e_idle_toy", root=Phase(combine=combine, funded=funded))


def _idle_case(plant: bool, funded_trades: bool = False, signal_days: int = 8):
    """Ten sessions: combine-0 loses $600 on the first (its close at the abandon leaf: an abandon inferred there);
    combine-1 passes on the second (its funded account never trades: no row); combine-3 gains $100 on the fourth and
    sits at a trading leaf (signals on the first `signal_days` sessions). `plant`: combine-2 loses $600 on the third
    and trades again on the sixth -- the log contradicts the abandon inferred at its close. `funded_trades` (the red
    team's B-2 case): the funded leaf trades at every balance, as v1b's export makes the fresh funded band."""
    from extended import checkpoint_audit as CA
    from extended import checkpoint_table as CT

    days = [f"2021-03-{d:02d}" for d in range(1, 11)]
    rows = [(0, "combine-0", -600.0), (1, "combine-1", 3000.0), (3, "combine-3", 100.0)]
    lv = [CA.Life("combine-0", "combine", 0, 0, 0, 9, "open", frozenset({0})),
          CA.Life("combine-1", "combine", 1, 1, 1, 1, "passed", frozenset({1})),
          CA.Life("combine-3", "combine", 3, 3, 3, 9, "open", frozenset({3}))]
    if plant:
        rows += [(2, "combine-2", -600.0), (5, "combine-2", 50.0)]
        lv.append(CA.Life("combine-2", "combine", 2, 2, 5, 9, "open", frozenset({2, 5})))
    rows.sort()
    t = pd.DataFrame({"row": range(len(rows)), "date": [days[d] for d, _, _ in rows], "acct": [a for _, a, _ in rows],
                      "kind": "combine", "pnl_net": [x for _, _, x in rows], "h4_room": 2000.0})
    pol = _idle_policy()
    if funded_trades:
        from propedge.campaign.risk_policy import Leaf, Phase, RiskPolicy, Tiers

        pol = RiskPolicy(id="q306e_idle_trading_toy", root=Phase(
            combine=pol.root.combine, funded=Tiers(on="balance", tiers=((-1e9, Leaf("funded $250 2R", 250.0, 2.0, 1)),))))
    cfg = CT._config()
    tb = CA.Table(pol.id, pol.id, pol, (), float(cfg["room_sized_sentinel"]), "synthetic")
    sig = pd.DataFrame({"date": days[:signal_days]})
    return CA, CA.rules(), days, t, lv, tb, sig


def test_under_a_table_the_audit_ends_the_abandoned_and_counts_the_untraded_funded_seat():
    """Q-306e: the lives as the engine keeps them under a table (`checkpoint_audit.table_lives`): an evaluation whose
    leaf at its last close's state is abandon ends at that close (the engine's D-334 abandon, no log row); a pass's
    funded account with no log row holds its seat from the next session to the end; the live count then counts it."""
    CA, R, days, t, lv, tb, _sig = _idle_case(plant=False)
    got = {L.acct: L for L in CA.table_lives(lv, t, days, R, tb)}
    assert (got["combine-0"].status, got["combine-0"].end) == (CA.ABANDONED, 0)
    assert got["combine-3"].status == "open" and got["combine-3"].end == 9          # a trading leaf: it stays
    (f,) = [L for L in got.values() if L.status == CA.UNTRADED]
    assert (f.kind, f.start, f.end, f.traded, f.leaf) == ("funded", 2, 9, frozenset(), "no_trade")
    z = CA.zombies(list(got.values()), days, R, 50.0, 5)
    assert z.counts["never_end"] == 0 and z.counts["live_max"] == 2               # combine-3 and the funded seat
    assert CA.lives is not CA.table_lives and CA.table_lives(lv, t, days, R, tb) == list(got.values())


def test_the_table_reads_every_session_an_account_did_not_trade_and_a_planted_contradicted_abandon_fails():
    """Q-306e: `checkpoint_audit.table_idle` -- each untraded slot-session against the leaf at the account's state:
    the funded seat at its no-trade leaf to the end (a FLAG: held, absorbing), combine-3's sessions at its trading
    leaf by stated reason (rotation while signals come, no signal after; four in a row, under the line); the abandon
    at combine-0's close counted as inferred, never as executed. The planted control, an evaluation trading on after
    a close at the abandon leaf, FAILs on the two sessions it held its seat there."""
    CA, R, days, t, lv, tb, sig = _idle_case(plant=False)
    fr = CA.Rebuild("ok")
    c = CA.table_idle(CA.table_lives(lv, t, days, R, tb), t, days, R, tb, fr, sig)
    assert c.status == "FLAG" and c.counts["held_at_abandon_leaf"] == 0 and c.counts["dry_at_trading_leaf"] == 0
    assert c.counts["held_to_end_at_no_trade"] == 1 and c.counts["held_sessions"] == 8
    assert c.counts["by_reason"] == {"no_trade_leaf": 8, "rotation": 4, "no_signal": 2}, c.counts
    assert c.counts["abandons_inferred"] == 1 and c.counts["untraded_funded"] == 1
    assert "inferred from the table" in c.summary and "executed" not in c.summary
    CA2, R2, days2, t2, lv2, tb2, sig2 = _idle_case(plant=True)
    bad = CA2.table_idle(CA2.table_lives(lv2, t2, days2, R2, tb2), t2, days2, R2, tb2, fr, sig2)
    assert bad.status == "FAIL" and bad.counts["held_at_abandon_leaf"] == 2, bad.summary
    assert all("combine-2" in e for e in bad.examples[:2]) and "abandon" in bad.examples[0]
    assert CA.table_idle(lv, t, days, R, None, fr).status == "SKIP"


def test_an_account_idle_at_a_trading_leaf_on_signal_days_fails_logged_or_not():
    """B-2's planted controls (`checkpoint_audit.table_idle`, `seat_table`, `idle_seats`). (1) The red team's case:
    the funded leaf trades at every balance (v1b's fresh band), and the pass's funded account, absent from the log,
    never trades -- its seat is labelled by its leaf's actual kind (`idle_at_trading_leaf`, never `no_trade_leaf`),
    its sessions are not called rotation (the router replay never saw it), and its six signal sessions in a row FAIL
    (`dry_at_trading_leaf`), the seat table FLAGs. (2) A logged account: combine-3 at its trading leaf with signals on
    every date -- six signal sessions in a row without a trade FAIL as well. (3) The clean case (signals on eight
    dates: four in a row) does not."""
    from extended import checkpoint_audit as CA

    fr = CA.Rebuild("ok")
    CA_, R, days, t, lv, tb, sig = _idle_case(plant=False, funded_trades=True)
    L2 = CA.table_lives(lv, t, days, R, tb)
    (f,) = [L for L in L2 if L.status == CA.UNTRADED]
    assert f.leaf == "dollar"
    c = CA.table_idle(L2, t, days, R, tb, fr, sig)
    assert c.status == "FAIL" and c.counts["dry_at_trading_leaf"] == 1 and c.counts["dry_untraded"] == 1, c.summary
    # the untraded account's six signal sessions are its own reason, never rotation (combine-3's four are)
    assert c.counts["by_reason"] == {"untraded_at_trading_leaf": 6, "rotation": 4, "no_signal": 4}, c.counts
    assert c.detail["dry"] == [{"account": f.acct, "from": days[2], "sessions": 6, "leaf": "dollar"}], c.detail
    sx = CA.seat_table(t, L2, days, R, 5, 50.0, sig, None)
    labels = {x for occ, row in zip(sx.occupants, sx.causes) if f.acct in occ for x in row}
    assert "idle_at_trading_leaf" in labels and "no_trade_leaf" not in labels, labels
    assert CA.idle_seats(sx, days).status == "FLAG"
    # (2) a logged account: signals on all ten dates, combine-3 idle at its trading leaf from the fifth to the tenth
    CA_, R, days, t, lv, tb, sig = _idle_case(plant=False, signal_days=10)
    c = CA.table_idle(CA.table_lives(lv, t, days, R, tb), t, days, R, tb, fr, sig)
    assert c.status == "FAIL" and c.counts["dry_at_trading_leaf"] == 1 and c.counts["dry_untraded"] == 0, c.summary
    assert c.detail["dry"][0]["account"] == "combine-3" and c.detail["dry"][0]["sessions"] == 6, c.detail
    # (3) the untraded funded account at its no-trade leaf keeps its true label
    CA_, R, days, t, lv, tb, sig = _idle_case(plant=False)
    L3 = CA.table_lives(lv, t, days, R, tb)
    sx = CA.seat_table(t, L3, days, R, 5, 50.0, sig, None)
    (g,) = [L for L in L3 if L.status == CA.UNTRADED]
    labels = {x for occ, row in zip(sx.occupants, sx.causes) if g.acct in occ for x in row}
    assert "no_trade_leaf" in labels and "idle_at_trading_leaf" not in labels, labels


def test_the_audit_and_the_walker_read_the_same_solve_costs_from_the_real_inputs():
    """B-1: on the registered input file (`results/state_solve_inputs.csv`, its hash the config's), the walker's
    reader (`checkpoint_table.table_costs`, through `state_solve.spec_from_inputs`) and the audit's own
    (`checkpoint_audit.solve_costs`, pandas and the fills profile) give the same cost at every rung and tier, at both
    dial settings; and a trade's rung and tier read alike."""
    from extended import checkpoint_audit as CA
    from extended import checkpoint_table as CT

    cfg = CT._config()
    t = types.SimpleNamespace(csv=ROOT / "results" / "state_solve.csv",
                              manifest={"parameters": {"inputs_sha256": cfg["inputs"]["sha256"]}})
    for dial in (1, 2):
        w = CT.table_costs(t, dial)
        a = CA.solve_costs(t.csv, t.manifest, dial, cfg)
        assert w.stop_ticks == a.stop_ticks and w.tick_scales == a.tick_scales and w.tiers == a.tiers
        for ti, (n, _ph, _c) in enumerate(w.tiers):
            assert w.target_side[ti] == pytest.approx(a.target[n], abs=1e-12)
            assert w.stop_side[ti] == pytest.approx(a.stop[n], abs=1e-12)
        for rpc in (20.0, 26.0, 33.0, 41.5, 60.0):
            for kind, cap in (("combine", 50), ("funded", 20), ("funded", 30), ("funded", 50)):
                x, y = w.cost(kind, cap, rpc), a.at(kind, cap, rpc)
                assert (x["rung"], x["tier"]) == (y["rung"], y["tier"])
                assert x["stop_side"] == pytest.approx(y["stop_side"], abs=1e-12)


def test_the_elected_design_terms_carry_the_limit_and_the_doubled_cap():
    from extended import checkpoint_audit as CA
    from extended import dll_election as DE

    R = CA.rules()
    el, off = CA.design_terms(ELECTED), CA.design_terms(OFF)
    f = dict(R.funded_rules)
    assert el.vendored_funded and off.vendored_funded and el.payout_path == "standard"
    assert off.dll is None and off.std_cap is None
    assert el.dll == DE.election_terms(_engine_rules()).dll > 0 and el.std_cap == 2.0 * float(f["std_cap"])
    assert dataclasses.replace(el, dll=None, std_cap=None) == off      # the election and nothing else


def _engine_rules():
    from extended import studio_mirror as SM

    _, args, _ = SM.design_job(OFF)
    return args["path"]["rules"]


def _funded_rows(trades: list[tuple[int, float, float]]) -> tuple[pd.DataFrame, list[str]]:
    """A funded account's log: (day, net P&L, the room the log gives) a trade, in order."""
    from extended import checkpoint_audit as CA
    from extended import studio_export as SE

    days = [d.date().isoformat() for d in pd.bdate_range("2021-03-01", periods=max(t[0] for t in trades) + 3)]
    rows = []
    for k, (day, p, room) in enumerate(trades):
        r = {c: 0 for c in SE.COLUMNS}
        dd = days[day]
        r.update({"timestamp_in": SE.clock(dd, 540 + CA.LATENCY_MINUTES + k).isoformat(),
                  "timestamp_out": SE.clock(dd, 560 + k).isoformat(), "signal_time": SE.clock(dd, 540 + k).isoformat(),
                  "side": "long", "h4_trade_date": dd, "h4_acct": "funded-0", "h4_stop_ticks": 50, "h4_room": room,
                  "h4_R": 1.0, "pnl_net": p, "h4_exit": "target" if p > 0 else "stop", "contracts": 10,
                  "dollars_risked": 250.0})
        rows.append(r)
    return pd.DataFrame(rows, columns=list(SE.COLUMNS)), days


def test_the_elected_funded_rebuild_applies_the_limit_and_the_doubled_cap():
    from extended import checkpoint_audit as CA

    R = CA.rules()
    el, off = CA.design_terms(ELECTED), CA.design_terms(OFF)
    el = dataclasses.replace(el, crumb_room=None)           # the limit alone (the crumb's close has its own tests)
    off = dataclasses.replace(off, crumb_room=None)
    f = dict(R.funded_rules)
    dll, F0 = float(el.dll), float(f["xfa_mll_start"])
    cush = -F0
    assert dll < cush                                       # the day's limit binds the first trade's room
    # day 0: a loss, then a loss past what the day has left (liquidated at the limit); day 1: the room the floor's
    # (the limit whole again) -- written out by hand from the vendored rules
    a1 = -300.0
    room2 = min(cush + a1, dll + a1)
    trades = [(0, a1, min(cush, dll)), (0, -(room2 + 100.0), room2)]
    B = a1 - room2                                          # booked at the limit: the day lost dll
    assert B == -dll
    F = min(float(f["xfa_lock_at"]), max(F0, B - float(f["mll"])))
    trades.append((1, 20.0, min(B - F, dll)))
    log, days = _funded_rows(trades)
    t = CA.prepare(log)
    fr = CA.funded_rebuild(t, days, R, el)
    assert fr.status == "ok" and fr.mismatches == [] and fr.checked == 3, fr.mismatches
    assert fr.balance[2] == B and fr.day_before[1] == a1 and fr.day_before[2] == 0.0
    vend = CA.funded_rebuild(t, days, R, off)              # the control: the unelected rules give other rooms
    assert vend.status == "ok" and len(vend.mismatches) >= 1
    # a trade after the day lost the limit: the session ended there
    late, days2 = _funded_rows(trades[:2] + [(0, 5.0, 0.0)] + trades[2:])
    fr2 = CA.funded_rebuild(CA.prepare(late), days2, R, el)
    assert any("daily loss limit" in m for m in fr2.mismatches), fr2.mismatches
    # the payout at the doubled cap: winning days to a balance where the cap binds
    n, win = int(f["std_winning_days"]), float(f["std_winning_day_min"])
    gain = max(win, 2.0 * float(el.std_cap) / (float(f["payout_max_frac_of_balance"]) * n)) + 1.0
    rows, B, F = [], 0.0, F0
    for k in range(n):
        rows.append((k, gain, min(B - F, dll)))
        B += gain
        F = min(float(f["xfa_lock_at"]), max(F, B - float(f["mll"])))
    log3, days3 = _funded_rows(rows)
    fr3 = CA.funded_rebuild(CA.prepare(log3), days3, R, el)
    (pay,) = fr3.accounts["funded-0"]["payouts"]
    want = el.payout_frac * min(float(f["payout_max_frac_of_balance"]) * B, float(el.std_cap))
    if el.keep_balance > 0:
        want = min(want, max(B - el.keep_balance, 0.0))
    assert fr3.mismatches == [] and pay["request"] == pytest.approx(want, abs=1e-9)
    assert float(el.std_cap) > float(f["std_cap"]) and (
        float(f["payout_max_frac_of_balance"]) * B > float(f["std_cap"]))     # the doubled cap is what bites
    skip = CA.funded_rebuild(CA.prepare(log3), days3, R, dataclasses.replace(el, std_cap=float(f["std_cap"])))
    assert skip.status == "SKIP" and "double" in skip.why

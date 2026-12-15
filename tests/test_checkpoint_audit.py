"""Q-298b: the checkpoint export's machine audit (`extended/checkpoint_audit.py`, `scripts/checkpoint_audit.py`) on a
synthetic export only. The toy is built here by a small engine of its own, following the rules the audit checks; no
bar is read.

What is held:
* **a clean toy export passes everything**: every mechanics check, supply, timing, risk, conduct, exits and rotation
  PASS. It has at least one need-aware cut and one floor cut, so the exits check is exercised, not vacuous;
* **one planted defect per FAIL check makes that check FAIL**: each of the nine mechanics checks, a wrong need-aware
  cut, a wrong floor cut, and a wrong room;
* **a planted six-session dry run FLAGs supply**, naming its dates, with nothing FAILing;
* **the licence guard finds no price** in the written `audit.md` or `audit.json`, and finds a planted one (the
  positive control); the writer refuses a text holding one;
* the script writes into the folder, refuses to write over an earlier audit, and skips a Studio that does not answer;
* the Studio parity join on a payload built from the toy finds a planted difference;
* the engine reading's refusal is reported from a manifest.

Q-298c adds:
* **the latency against the bar calendar**: an entry a minute late because the bar at the alert plus the latency is
  missing PASSes (counted), the same entry with that bar present FAILs, and without a calendar the check is exact;
  the calendar comes from the bars' `ts` read through the one door (the script; the module reads no bar);
* **the gate's realised-risk prediction in its own form** (the whole-contract intention, E-420), pooled over the
  journeys as starts, agrees with an engine reading that did not refuse and is a FAIL against one that refused on
  realised risk; a planted under-sizing predicts refusal (FLAG; FAIL beside a reading that did not refuse);
* **the engine's capped intention**: an evaluation trade cut to its room is within the tolerance (the engine records
  the capped intention cut to the room), one below it is not;
* **conduct by phase**: an evaluation trade above the line is REPORTed, a funded one FLAGs;
* **the router replay**: the toy's router is the engine's (stamps at routing, an account first seen waiting since
  that day); a pass-over explained by a major-news stand-aside (M3: an untaken signal before a release, routed to the
  account first in line, which stood aside at full size) PASSes, and the same day without the release FLAGs;
* **each journey's line** in the headline: its sessions and its first and last trade dates.

Q-305 (E-422, #17 and #20) adds, each new check with a planted defect that FLAGs or FAILs and a clean case that passes:
* **placeable levels** (a half-tick stop FAILs), **the funded rebuild** (a funded room off by $10 FAILs; a payout
  before the floor locked and a death on the request day FLAG; a payout from a locked floor passes);
* **dead and zombie evaluations** (an evaluation left with a zombie's room that never trades again FLAGs or FAILs; a
  cap below the live accounts FAILs) and **idle seats** (a seat empty six sessions after its account left FLAGs, five
  passes);
* **shrunk evaluation trades**, **signals lost on news days** (a sidecar M3 row FLAGs, one that is a booked trade
  FAILs), **conduct warnings** (risk above the room and two accounts at the limit on one day FLAG; winners larger than
  losers pass), **purchases** (21 evaluations in a window above A11's 20 FLAG);
* **the funded micro cap from the ladder** at the balance, **the void dates beside the day set**, the sidecar never
  read as a journey, and **a whole-tick need cut** accepted (the smallest whole tick covering the need, Q-304).
The toy is the engine's in these respects: an evaluation sized within its room, a funded floor trailing to its lock, a
funded account never ended and sized at the ladder's cap, no more open accounts than the joint cap.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import checkpoint_audit as CA  # noqa: E402
from extended import studio_export as SE  # noqa: E402

CELL = "S3=1000|S2=flat|A14=off|set=1"
STOP = 50                                   # ticks: $25 a micro at MNQ's $0.50 a tick
SESSIONS = (("london", 540), ("ny_am", 930))  # (session, the alert's minute after 17:00 CT the evening before)
E_COST, X_COST = 0.50, 0.25                 # the toy's entry and exit costs, dollars a micro


def _days(n: int, first: str = "2021-03-01") -> list[str]:
    return [d.date().isoformat() for d in pd.bdate_range(first, periods=n)]


def toy(folder: Path, *, n_days: int = 30, dry: tuple[int, int] | None = None, seed_index: int = 81,
        newest: bool = False) -> dict:
    """A clean export: one journey traded by a toy engine of the audit's rules (the module docstring). Its router is
    the engine's (`shared_days.TradeRouter`): a stamp set at routing, an account first seen waiting since that day
    (opened at a pass or a failure, it is first seen the next session), ties in (start, funded first, index).
    `newest` plants a rotation defect: the account routed most recently is chosen first.

    Q-305: the evaluation sized within its room (the registered room cap); a funded account sized at the ladder's cap
    at its balance, its floor trailing at each close to the lock (`Rules.funded_rules`), never ended (one win in three:
    no payout in the toy's month); a new evaluation bought only while fewer than the joint cap's accounts are open."""
    R, want = CA.rules(), CA.intended_of(CELL)
    fr = dict(R.funded_rules)
    cap_all = CA._shared_cap()
    tv = R.tick * R.point_value
    days = _days(n_days)
    accts: list[dict] = []
    counter = {"combine": 0, "funded": 0}

    def open_acct(kind: str, start: int) -> None:
        accts.append({"name": f"{kind}-{counter[kind]}", "idx": counter[kind], "kind": kind, "cum": 0.0, "peak": 0.0,
                      "best": 0.0, "last_exit": None, "n": 0, "alive": True, "days": set(), "day_net": {},
                      "start": start, "F": float(fr["xfa_mll_start"])})
        counter[kind] += 1

    open_acct("combine", 0)
    open_acct("combine", 0)
    stamp: dict[str, int] = {}
    tick = 0
    rows, sigs = [], []
    k_all = 0
    for di, d in enumerate(days):
        skip = dry is not None and dry[0] <= di < dry[0] + dry[1]
        for a in accts:
            if a["alive"] and a["start"] <= di:
                stamp.setdefault(a["name"], tick)
        for si, (sess, m) in enumerate(SESSIONS):
            alert = SE.clock(d, m)
            sigs.append({"date": d, "session": sess, "component": f"{sess}.0", "alert_ct": alert.isoformat(),
                         "entry_ct": SE.clock(d, m + LAT).isoformat(), "side": "long", "stop_ticks": STOP})
            if skip:
                continue
            live = [a for a in accts if a["alive"] and a["start"] <= di and d not in a["days"]]
            if not live:
                continue
            a = min(live, key=lambda x: ((-1 if newest else 1) * stamp[x["name"]],
                                         (x["start"], 0 if x["kind"] == "funded" else 1, x["idx"])))
            tick += 1
            stamp[a["name"]] = tick
            t_in, t_out = SE.clock(d, m + LAT), SE.clock(d, m + LAT + 15)
            sd = 1 if k_all % 2 == 0 else -1
            k_all += 1
            rpc = STOP * tv
            if a["kind"] == "combine":
                floor = min(R.lock_at, a["peak"] - R.mll)
                room = a["cum"] - floor
                intended, cap = min(want.combine, room), R.combine_cap_micros      # the room cap
            else:
                room = a["cum"] - a["F"]
                intended = want.funded_opening if a["n"] == 0 else want.funded_after
                cap = CA.funded_cap(R, a["cum"])
            n = int(math.floor(min(intended, cap * rpc) / rpc + 1e-9))
            dpt = n * tv                                       # dollars a tick for the position
            e, xc = E_COST * n, X_COST * n
            G, L = float(STOP), float(STOP)
            # funded accounts win one trade in three; even evaluations win, odd ones lose to their floor
            win = a["n"] % 3 == 0 if a["kind"] == "funded" else a["idx"] % 2 == 0
            kind_x = "target" if win else "stop"
            if a["kind"] == "combine":
                eff = max(R.profit_target, a["best"] / R.consistency_frac)
                need = eff - a["cum"]
                if win and (need + e + xc) / dpt < G:
                    G = (need + e + xc) / dpt
                Lc = min(STOP * dpt, room - e - xc)
                if not win and Lc < STOP * dpt:
                    L, kind_x = Lc / dpt, "floor"
            gross = G * dpt if win else -L * dpt
            net = gross - e - xc
            entry = 13000.0 + 1.25 * di + 0.25 * si
            row = {"timestamp_in": t_in.isoformat(), "timestamp_out": t_out.isoformat(), "symbol": "MNQ",
                   "side": "long" if sd > 0 else "short", "entry_price": entry,
                   "exit_price": entry + sd * (G if win else -L) * R.tick, "stop": entry - sd * STOP * R.tick,
                   "target": entry + sd * G * R.tick, "contracts": n, "pnl_gross": gross, "pnl_net": net,
                   "exit_reason": {"target": "target", "stop": "stop", "floor": "other"}[kind_x],
                   "dollars_risked": STOP * dpt, "signal_time": alert.isoformat(), "h4_baseline": "toy",
                   "h4_start": 0, "h4_start_date": days[0], "h4_seed_index": seed_index, "h4_day_idx": di,
                   "h4_trade_date": d, "h4_trade_idx": si, "h4_acct": a["name"], "h4_law": "race",
                   "h4_exit_code": 1 if win else -1, "h4_exit": kind_x, "h4_R": 1.0, "h4_G_ticks": G,
                   "h4_L_ticks": L, "h4_stop_ticks": STOP, "h4_room": room, "h4_d": dpt}
            rows.append(row)
            a["cum"] += max(net, -room)
            a["n"] += 1
            a["days"].add(d)
            a["day_net"][d] = a["day_net"].get(d, 0.0) + net
            a["last_exit"] = t_out
            if a["kind"] == "combine":
                if a["cum"] >= max(R.profit_target, a["best"] / R.consistency_frac) - 0.005:
                    a["alive"] = False
                    open_acct("funded", di + 1)
                    if sum(x["alive"] for x in accts) < cap_all:
                        open_acct("combine", di + 1)
                elif kind_x == "floor":
                    a["alive"] = False
                    if sum(x["alive"] for x in accts) < cap_all:
                        open_acct("combine", di + 1)
        for a in accts:                                       # the end of the day: the peak and the best day
            if d in a["day_net"]:
                a["peak"] = max(a["peak"], a["cum"])
                a["best"] = max(a["best"], a["day_net"][d])
            if a["kind"] == "funded":                         # the funded floor trails to its lock at the close
                a["F"] = min(float(fr["xfa_lock_at"]), max(a["F"], a["cum"] - float(fr["mll"])))
    log = pd.DataFrame(rows, columns=list(SE.COLUMNS))
    name = f"zero-edge_checkpoint_toy_start-{days[0]}_seed-{seed_index}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.csv").write_text(log.to_csv(index=False, lineterminator="\n"), encoding="utf-8")
    (folder / f"{name}_days.csv").write_text(SE.day_set_text(days), encoding="utf-8")
    pd.DataFrame(sigs).to_csv(folder / "signals.csv", index=False, lineterminator="\n")
    (folder / "README.txt").write_text(f"EXPLORATORY (toy)\nDesign {CELL} (the grid's first cell; its files are named "
                                       "checkpoint_toy), size screen.\n", encoding="utf-8")
    return {"name": name, "log": log, "days": days}


LAT = CA.LATENCY_MINUTES


def _checks(a: dict) -> dict[str, dict]:
    (j,) = a["journeys"].values()
    return {c["key"]: c for c in j["checks"]}


def _plant(folder: Path, info: dict, fn) -> None:
    log = info["log"].copy()
    fn(log, info)
    (folder / f"{info['name']}.csv").write_text(log.to_csv(index=False, lineterminator="\n"), encoding="utf-8")


@pytest.fixture(scope="module")
def clean(tmp_path_factory):
    f = tmp_path_factory.mktemp("clean") / "export"
    info = toy(f)
    return f, info, CA.audit_export(f)


def test_a_clean_toy_export_passes_everything(clean):
    f, info, a = clean
    c = _checks(a)
    for key, _ in CA.CHECKS:
        if key in ("studio_parity", "engine_reading", "funded_timing", "conduct_rtp"):
            continue
        assert c[key]["status"] == "PASS", (key, c[key]["summary"], c[key]["examples"])
    assert c["studio_parity"]["status"] == "SKIP" and c["engine_reading"]["status"] == "SKIP"
    assert c["funded_timing"]["status"] == "REPORT"
    # the toy's evaluations trade at 1R: after fees a loser outweighs a winner -- the only conduct warning it raises
    cr = c["conduct_rtp"]
    assert cr["status"] == "FLAG" and cr["counts"]["losers_larger_in"] == ["evaluation"]
    assert cr["counts"]["multi_limit_days"] == 0 and cr["counts"]["risk_above_room"] == 0
    z = c["zombies"]["counts"]
    assert z["live_max"] <= z["cap"] == CA._shared_cap() and z["slot_sessions"] == 0
    fp = c["funded_payouts"]["counts"]
    assert fp["accounts"] >= 2 and fp["trades_checked"] >= 10 and fp["room_mismatches"] == 0
    ex = c["exits"]["counts"]
    assert ex["need_cuts_verified"] >= 1 and ex["floor_cuts"] >= 1 and ex["room_wrong"] == 0
    rf = c["risk_fidelity"]["counts"]
    assert rf["intention"] == "whole" and rf["within_lower"] == rf["trades"] == len(info["log"])
    assert rf["gate_line_holds"] and not rf["gate_predicts_refusal"]
    assert c["risk_fidelity"]["counts"]["by_phase"]["funded_opening"]["at_cap"] >= 1
    assert len(info["log"]) > 40 and c["eval_timing"]["counts"]["evaluations"] >= 3


def _first(log, mask):
    idx = np.flatnonzero(np.asarray(mask, bool))
    assert idx.size, "the toy has no row to plant on"
    return int(idx[0])


def _p_one_per_day(log, info):
    i = _first(log, log["h4_trade_idx"] == 1)
    other = log.index[(log["h4_trade_date"] == log.at[i, "h4_trade_date"]) & (log.index != i)][0]
    log.at[i, "h4_acct"] = log.at[other, "h4_acct"]


def _p_one_position(log, info):
    i = _first(log, log["h4_trade_idx"] == 0)
    log.at[i, "timestamp_out"] = log.at[i + 1, "timestamp_out"]


def _p_exit_at_bracket(log, info):
    i = _first(log, log["exit_reason"] == "stop")
    log.at[i, "exit_price"] = log.at[i, "exit_price"] + 0.25


def _p_gross(log, info):
    log.at[3, "pnl_gross"] = log.at[3, "pnl_gross"] + 0.02


def _p_latency(log, info):
    log.at[4, "signal_time"] = (pd.Timestamp(log.at[4, "signal_time"]) - pd.Timedelta(minutes=1)).isoformat()


def _p_cap(log, info):
    i = _first(log, log["h4_acct"].str.startswith("funded"))
    log.at[i, "contracts"] = 21


def _p_day_set(log, info):
    log.at[5, "h4_trade_date"] = "2021-03-06"                 # a Saturday: never in the day set


def _p_exit_after(log, info):
    log.at[6, "timestamp_out"] = log.at[6, "timestamp_in"]


def _p_bracket(log, info):
    i = _first(log, log["side"] == "long")
    log.at[i, "stop"], log.at[i, "target"] = log.at[i, "target"], log.at[i, "stop"]


def _p_need(log, info):
    full = np.floor(log["h4_R"] * log["h4_stop_ticks"] + 1e-9)
    i = _first(log, (log["h4_G_ticks"] < full) & (log["h4_exit"] == "target"))
    log.at[i, "pnl_net"] = log.at[i, "pnl_net"] - 5.0                 # short of the need


def _p_floor(log, info):
    i = _first(log, log["h4_exit"] == "floor")
    log.at[i, "pnl_net"] = log.at[i, "pnl_net"] - 5.0


def _p_room(log, info):
    i = _first(log, log["h4_acct"].str.startswith("combine") & (log["h4_exit"] != "floor"))
    log.at[i, "h4_room"] = log.at[i, "h4_room"] + 10.0


def _p_placeable(log, info):
    i = _first(log, log["exit_reason"] == "target")
    log.at[i, "stop"] = log.at[i, "stop"] + 0.125                    # half a tick


def _p_funded_room(log, info):
    i = _first(log, log["h4_acct"].str.startswith("funded") & (log.groupby("h4_acct").cumcount() > 0))
    log.at[i, "h4_room"] = log.at[i, "h4_room"] + 10.0


PLANTS = [("one_per_day", _p_one_per_day), ("one_position", _p_one_position),
          ("exit_at_bracket", _p_exit_at_bracket), ("gross_dollars", _p_gross), ("latency", _p_latency),
          ("micro_cap", _p_cap), ("in_day_set", _p_day_set), ("exit_after_entry", _p_exit_after),
          ("bracket_order", _p_bracket), ("placeable_levels", _p_placeable), ("exits", _p_need), ("exits", _p_floor),
          ("exits", _p_room), ("funded_payouts", _p_funded_room)]


def test_every_mechanics_check_has_a_plant():
    assert {k for k, _ in CA.MECHANICS} | {"exits", "funded_payouts"} == {k for k, _ in PLANTS}


@pytest.mark.parametrize("key,plant", PLANTS, ids=[f"{k}-{p.__name__}" for k, p in PLANTS])
def test_one_planted_defect_makes_its_check_fail(tmp_path, key, plant):
    f = tmp_path / "export"
    info = toy(f)
    _plant(f, info, plant)
    c = _checks(CA.audit_export(f))
    assert c[key]["status"] == "FAIL", (key, c[key]["summary"])
    assert c[key]["examples"], key


def test_a_planted_opposite_side_overlap_is_counted(tmp_path):
    f = tmp_path / "export"
    info = toy(f)
    _plant(f, info, _p_one_position)
    c = _checks(CA.audit_export(f))["one_position"]
    log = info["log"]
    i = _first(log, log["h4_trade_idx"] == 0)
    assert c["counts"]["opposite_sides"] == int(log.at[i, "side"] != log.at[i + 1, "side"])


def test_a_planted_rotation_defect_flags(tmp_path):
    f = tmp_path / "export"
    toy(f, newest=True)
    c = _checks(CA.audit_export(f))["rotation"]
    assert c["status"] == "FLAG" and c["counts"]["passed_over"] > 0 and c["examples"]


def _rot_log(room_x: float) -> pd.DataFrame:
    """X trades day 1 early, A day 1 late; on day 2 A is chosen while X (trading again on day 3) waited longer."""
    d = _days(3)
    rows = []
    for acct, day, m in (("combine-0", d[0], 540), ("combine-1", d[0], 930), ("combine-1", d[1], 540),
                         ("combine-0", d[2], 540)):
        r = {c: 0 for c in SE.COLUMNS}
        r.update({"timestamp_in": SE.clock(day, m + LAT).isoformat(), "timestamp_out": SE.clock(day, m + 20).isoformat(),
                  "signal_time": SE.clock(day, m).isoformat(), "side": "long", "h4_trade_date": day, "h4_acct": acct,
                  "h4_stop_ticks": STOP, "h4_room": 2000.0, "h4_R": 1.0, "h4_exit": "target"})
        rows.append(r)
    rows[3]["h4_room"] = room_x
    return pd.DataFrame(rows, columns=list(SE.COLUMNS))


def test_rotation_passes_over_only_an_account_that_can_take_the_trade():
    R = CA.rules()
    one = STOP * R.tick * R.point_value
    c = CA.rotation(CA.prepare(_rot_log(2000.0)), R)
    assert c.status == "FLAG" and c.counts["passed_over"] == 1
    c = CA.rotation(CA.prepare(_rot_log(one - 1.0)), R)     # X had no room for one micro at the stop: the engine's able
    assert c.status == "PASS" and c.counts["passed_over"] == 0


def _rot_signals(log: pd.DataFrame, m3: bool) -> pd.DataFrame:
    """The signal table of `_rot_log`: its four booked signals and, on day 2 before A's, one nobody booked whose entry
    precedes a major release when `m3`."""
    rows = [{"date": r.h4_trade_date, "alert_ct": r.signal_time, "entry_ct": r.timestamp_in, "stop_ticks": str(STOP),
             "m3_release_after_entry": "False"} for r in log.itertuples()]
    d1 = log["h4_trade_date"].iloc[2]
    rows.append({"date": d1, "alert_ct": SE.clock(d1, 500).isoformat(), "entry_ct": SE.clock(d1, 500 + LAT).isoformat(),
                 "stop_ticks": str(STOP), "m3_release_after_entry": str(bool(m3))})
    return pd.DataFrame(rows).astype(str)


def test_a_pass_over_explained_by_a_major_news_stand_aside_passes():
    R = CA.rules()
    log = _rot_log(2000.0)
    want = CA.Intended(combine=2000.0, funded_opening=2000.0, funded_after=250.0, paid=None)  # X at its 50-micro cap: full
    c = CA.rotation(CA.prepare(log), R, _rot_signals(log, m3=True), want)
    assert c.status == "PASS" and c.counts["m3_stand_asides_replayed"] == 1
    assert c.detail["m3_stand_asides"] == [f"{log['h4_trade_date'].iloc[2]} combine-0"]
    c = CA.rotation(CA.prepare(log), R, _rot_signals(log, m3=False), want)
    assert c.status == "FLAG" and c.counts["passed_over"] == 1 and c.counts["m3_stand_asides_replayed"] == 0
    # below its full size X would have booked the signal, so M3 does not explain the pass-over
    small = CA.Intended(combine=1000.0, funded_opening=2000.0, funded_after=250.0, paid=None)
    c = CA.rotation(CA.prepare(log), R, _rot_signals(log, m3=True), small)
    assert c.status == "FLAG" and c.counts["m3_stand_asides_replayed"] == 0


def _bar_calendar(t: pd.DataFrame, drop: list[pd.Timestamp]) -> np.ndarray:
    lo = int(t["signal_time"].min().timestamp()) - 3600
    hi = int(t["timestamp_out"].max().timestamp()) + 3600
    bars = np.arange(lo - lo % 60, hi, 60, dtype=np.int64)
    return bars[~np.isin(bars, [int(x.timestamp()) for x in drop])]


def test_the_latency_takes_the_first_bar_at_or_after_a_missing_bar(clean):
    _, info, _ = clean
    R = CA.rules()
    log = info["log"].copy()
    i = 4
    late = pd.Timestamp(log.at[i, "timestamp_in"]) + pd.Timedelta(minutes=1)
    log.at[i, "timestamp_in"] = late.isoformat()               # the fill a minute after alert + latency
    t = CA.prepare(log)
    lat = lambda bars: next(c for c in CA.mechanics(t, info["days"], R, bars) if c.key == "latency")  # noqa: E731
    gap = _bar_calendar(t, [late - pd.Timedelta(minutes=1)])  # no bar at alert + latency
    c = lat(gap)
    assert c.status == "PASS" and c.counts["after_a_missing_bar"] == 1 and "missing" in c.summary
    c = lat(_bar_calendar(t, []))                             # the bar is there: a minute late is a defect
    assert c.status == "FAIL" and c.counts["violations"] == 1
    assert lat(None).status == "FAIL"                         # no calendar: exact
    clean_t = CA.prepare(info["log"])
    assert next(c for c in CA.mechanics(clean_t, info["days"], R, _bar_calendar(clean_t, []))
                if c.key == "latency").status == "PASS"
    # two minutes late over a one-bar gap: still the first bar at or after, so a FAIL
    log.at[i, "timestamp_in"] = (late + pd.Timedelta(minutes=1)).isoformat()
    t2 = CA.prepare(log)
    assert next(c for c in CA.mechanics(t2, info["days"], R, _bar_calendar(t2, [late - pd.Timedelta(minutes=1)]))
                if c.key == "latency").status == "FAIL"


def test_the_bar_calendar_is_sorted_unique_epoch_seconds():
    ct = ["2021-03-03 16:00", "2021-03-02 17:00", "2021-03-03 09:30", "2021-03-02 17:00"]
    ts = [int(pd.Timestamp(x, tz=CA.CHICAGO).timestamp()) for x in ct]
    got = CA.bar_calendar(pd.Series(ts))
    assert got.dtype == np.int64 and list(got) == sorted(set(ts))
    # the module reads no bar: the script reads them through the one door (extended.reader.read_bars)
    src = (ROOT / "extended" / "checkpoint_audit.py").read_text(encoding="utf-8")
    assert "read_table" not in src and "read_parquet" not in src and "read_bars(" not in src
    script = (ROOT / "scripts" / "checkpoint_audit.py").read_text(encoding="utf-8")
    assert "RDR.read_bars(" in script and 'columns=["ts"]' in script


def test_the_gate_prediction_is_the_whole_contract_one_and_checked_against_the_reading(clean):
    f, info, _ = clean
    held = {"parameters": {"refused": None, "cell": CELL, "studio_folder": str(f)}}
    refused = {"parameters": {"refused": "realised_risk: the pooled share is below the line", "cell": CELL,
                              "studio_folder": str(f)}}
    c = _checks(CA.audit_export(f, reading=held))["risk_fidelity"]
    assert c["status"] == "PASS" and c["counts"]["agrees_with_reading"] is True
    c = _checks(CA.audit_export(f, reading=refused))["risk_fidelity"]
    assert c["status"] == "FAIL" and c["counts"]["agrees_with_reading"] is False and "DISAGREES" in c["summary"]
    # a planted under-sizing: every trade at half its contracts, far from the whole-contract intention
    R, want = CA.rules(), CA.intended_of(CELL)
    t = CA.prepare(info["log"]).assign(contracts=lambda x: (x["contracts"] // 2).clip(lower=1))
    rf = [CA.risk_fidelity(t, R, want), CA.risk_fidelity(t, R, want)]   # two journeys: the gate's two starts
    g = CA.risk_gate(rf)
    assert g["status"] == "FLAG" and rf[0].status == "FLAG" and rf[0].counts["gate_predicts_refusal"]
    rf = [CA.risk_fidelity(t, R, want), CA.risk_fidelity(t, R, want)]
    assert CA.risk_gate(rf, held)["status"] == "FAIL" and CA.risk_gate(
        [CA.risk_fidelity(t, R, want), CA.risk_fidelity(t, R, want)], refused)["status"] == "FLAG"


def test_an_evaluation_trade_cut_to_its_room_is_within_the_engines_intention(clean):
    """The engine records an evaluation's capped intention cut to the room (`sizing.py:596`): a trade sized to its room
    is within the gate's tolerance; one at half its room is not."""
    _, info, _ = clean
    R, want = CA.rules(), CA.intended_of(CELL)
    t = CA.prepare(info["log"])
    i = t.index[t["kind"] == "combine"][0]
    rpc = STOP * R.tick * R.point_value
    room = 24.5 * rpc                                         # room for 24 micros, below the 40 the design asks
    t.loc[i, "h4_room"], t.loc[i, "contracts"] = room, 24
    r = CA.risk_rows(t, R, want).loc[i]
    assert r["cls"] == "room_cut" and r["within_whole"] and r["within_capped"] and r["capped"] == room
    t.loc[i, "contracts"] = 12
    r = CA.risk_rows(t, R, want).loc[i]
    assert not r["within_whole"] and not r["within_capped"]


def test_conduct_reports_an_evaluation_trade_and_flags_a_funded_one(clean):
    _, info, _ = clean
    R = CA.rules()
    t = CA.prepare(info["log"])
    ev = t.copy()
    ev.loc[ev.index[ev["kind"] == "combine"][0], "dollars_risked"] = R.conduct_line + 1.0
    c = CA.conduct(ev, R)
    assert c.status == "REPORT" and c.counts["evaluation"] == 1 and c.counts["funded"] == 0
    assert "conduct.py:40" in c.summary
    fu = ev.copy()
    fu.loc[fu.index[fu["kind"] == "funded"][0], "dollars_risked"] = R.conduct_line + 1.0
    c = CA.conduct(fu, R)
    assert c.status == "FLAG" and c.counts["funded"] == 1 and c.counts["evaluation"] == 1


def test_the_headline_names_each_journey_with_its_sessions_and_trade_dates(clean):
    f, info, a = clean
    (line,) = a["journey_lines"]
    days = sorted(info["log"]["h4_trade_date"])
    assert line == (f"start {info['days'][0]}, seed 81: {len(info['days'])} sessions, {len(info['log'])} trades, "
                    f"trades {days[0]} to {days[-1]}")
    assert f"- {line}" in CA.render_md(a)


def test_a_planted_six_session_dry_run_flags(tmp_path):
    f = tmp_path / "export"
    info = toy(f, dry=(10, 6))
    c = _checks(CA.audit_export(f))
    s = c["supply"]
    assert s["status"] == "FLAG" and s["counts"]["longest_dry_run"] == 6 and s["counts"]["runs_over_line"] == 1
    (run,) = s["detail"]["runs_over_line"]
    assert (run["first"], run["last"], run["sessions"]) == (info["days"][10], info["days"][15], 6)
    assert run["signals"] == 12                               # the design's signals inside the run: two a session
    assert not [k for k, v in c.items() if v["status"] == "FAIL"]
    five = tmp_path / "five"
    toy(five, dry=(10, 5))
    assert _checks(CA.audit_export(five))["supply"]["status"] == "PASS"


def test_the_written_audit_holds_no_price_and_the_guard_bites(tmp_path):
    f = tmp_path / "export"
    toy(f)
    a = CA.audit_export(f)
    md, js = CA.write_audit(f, a)
    for p in (md, js):
        text = p.read_text(encoding="utf-8")
        keys = CA._keys(json.loads(text)) if p.suffix == ".json" else CA._md_headers(text)
        assert CA.price_findings(text, keys) == [], p.name
    # the positive controls: a toy price in the text, a level-named key
    assert CA.price_findings("entry 13000.25 here") and CA.price_findings("x", ["entry_price"])
    assert CA.price_findings("x", ["ask"]) and not CA.price_findings("run 20261215T014018Z, 2021-07-01, $1,000")
    bad = dict(a, cell="13000.25")
    with pytest.raises(CA.AuditRefused, match="licence guard"):
        CA.write_audit(tmp_path / "export", bad, replace=True)


def test_the_writer_refuses_a_results_folder_and_an_earlier_audit(tmp_path):
    f = tmp_path / "export"
    toy(f)
    a = CA.audit_export(f)
    CA.write_audit(f, a)
    with pytest.raises(CA.AuditRefused, match="already"):
        CA.write_audit(f, a)
    CA.write_audit(f, a, replace=True)
    r = tmp_path / "results" / "x"
    toy(r)
    with pytest.raises(SE.ExportRefused, match="results"):
        CA.write_audit(r, CA.audit_export(r))
    assert not (r / "audit.md").exists()


def test_the_studio_parity_join_finds_a_planted_difference(clean):
    f, info, _ = clean
    log = info["log"]
    trades = [{"entry_time": r.timestamp_in, "kind": r.h4_acct.rsplit("-", 1)[0], "contracts": int(r.contracts),
               "pnl": float(r.pnl_net)} for r in log.itertuples()]
    trades[7]["contracts"] += 1
    payload = {"log": {"source": f"upload: {info['name']}.csv on the day set"},
               "spec": {"need_aware_exits": False, "cross_account_rule": False, "fee_schedule": None},
               "replay": {"trades": trades}}
    a = CA.audit_export(f, studio=payload, studio_run="toy-run")
    c = _checks(a)["studio_parity"]
    assert c["status"] == "FLAG" and c["counts"]["differ"] == 1 and c["counts"]["contracts"] == 1
    assert c["counts"]["joined"] == len(log) and "need-aware exits off" in c["summary"]
    other = dict(payload, log={"source": "upload: another.csv"})
    assert _checks(CA.audit_export(f, studio=other, studio_run="toy-run"))["studio_parity"]["status"] == "FLAG"


def test_the_engine_reading_is_reported_from_its_manifest(clean):
    f, _, _ = clean
    man = {"parameters": {"refused": "realised_risk: the pooled share is below the line", "cell": CELL,
                          "studio_folder": str(f)}}
    c = _checks(CA.audit_export(f, reading=man))["engine_reading"]
    assert c["status"] == "REPORT" and "REFUSED -- realised_risk" in c["summary"] and c["counts"]["same_folder"]


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "S2X_CLEAN_RUN")}
    env["OMP_NUM_THREADS"] = "1"
    return env


def test_the_script_writes_the_audit_and_skips_a_silent_studio(tmp_path):
    f = tmp_path / "export"
    toy(f)
    cmd = [sys.executable, str(ROOT / "scripts" / "checkpoint_audit.py"), str(f), "--studio-run", "none-such",
           "--studio-url", "http://127.0.0.1:9", "--reading", str(tmp_path / "no_reading.csv"), "--bars", "none"]
    r = subprocess.run(cmd, cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, (r.stdout[-2000:], r.stderr[-2000:])
    a = json.loads((f / "audit.json").read_text(encoding="utf-8"))
    c = _checks(a)
    assert c["studio_parity"]["status"] == "SKIP" and "did not answer" in c["studio_parity"]["summary"]
    assert "PASS" in (f / "audit.md").read_text(encoding="utf-8")
    r2 = subprocess.run(cmd, cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r2.returncode == 2 and "already" in r2.stdout


def test_cells_are_chosen_from_the_draft_grid(tmp_path):
    from extended import combined_checkpoint as CK
    from extended import combined_survey as CV

    spec = CV.load_spec(CA.DRAFT.read_bytes())
    assert CK.pick_cell(spec) is CK.first_cell(spec)
    second = CV.cell_id(spec.cells[1])
    assert CK.pick_cell(spec, second) == spec.cells[1] and CK.export_name(second) != CK.export_name(CELL)
    with pytest.raises(CK.CheckpointRefused, match="not in the draft's grid"):
        CK.pick_cell(spec, "S3=999|S2=flat|A14=off|set=1")
    out = tmp_path / "studio"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "combined_checkpoint.py"), "--preflight", "--cell",
                        "S3=999|S2=flat|A14=off|set=1", "--out", str(out), "--results-dir", str(tmp_path / "res")],
                       cwd=str(ROOT), env=_env(), capture_output=True, text=True, timeout=600)
    assert r.returncode == 2 and "not in the draft's grid" in r.stdout, (r.stdout[-1500:], r.stderr[-1500:])
    assert not out.exists()
    assert CA.intended_of(second).combine == float(spec.cells[1].s3)


# ------------------------------------------------------------------------------------------------- Q-305


def _rewrite(f: Path, info: dict, log: pd.DataFrame) -> None:
    (f / f"{info['name']}.csv").write_text(log.to_csv(index=False, lineterminator="\n"), encoding="utf-8")


def test_the_sidecar_suffix_is_the_exports_and_never_a_journey(tmp_path):
    from extended import combined_checkpoint as CK

    assert CA.STAND_ASIDES_SUFFIX == CK.STAND_ASIDES_SUFFIX
    f = tmp_path / "export"
    info = toy(f)
    side = pd.DataFrame([{"date": info["days"][3], "session": "london", "signal_time": SE.clock(info["days"][3], 300)
                          .isoformat(), "account": "combine-0", "reason": "m3", "h4_day_idx": 3, "h4_trade_idx": 0}])
    side.to_csv(f / f"{info['name']}{CA.STAND_ASIDES_SUFFIX}", index=False, lineterminator="\n")
    ex = CA.load_export(f)
    assert len(ex.journeys) == 1 and ex.journeys[0].stand_asides is not None and len(ex.journeys[0].stand_asides) == 1


def test_news_losses_from_the_sidecar(tmp_path):
    f = tmp_path / "export"
    info = toy(f)
    log = info["log"]
    r = log.iloc[4]
    other = next(a for a in log["h4_acct"].unique() if a != r["h4_acct"])
    row = {"date": r["h4_trade_date"], "session": "ny_am", "signal_time": r["signal_time"], "account": other,
           "reason": "m3", "h4_day_idx": int(r["h4_day_idx"]), "h4_trade_idx": int(r["h4_trade_idx"])}
    side = f / f"{info['name']}{CA.STAND_ASIDES_SUFFIX}"
    pd.DataFrame([{**row, "reason": "unsized_room"}]).to_csv(side, index=False, lineterminator="\n")
    c = _checks(CA.audit_export(f))["news_losses"]                  # a stand-aside that is not news: clean
    assert c["status"] == "PASS" and c["counts"]["by_reason"] == {"unsized_room": 1}
    pd.DataFrame([row]).to_csv(side, index=False, lineterminator="\n")
    c = _checks(CA.audit_export(f))["news_losses"]                  # an M3 stand-aside: a signal lost to news
    assert c["status"] == "FLAG" and c["counts"]["news"] == 1 and c["counts"]["source"] == "sidecar"
    pd.DataFrame([{**row, "account": r["h4_acct"]}]).to_csv(side, index=False, lineterminator="\n")
    c = _checks(CA.audit_export(f))["news_losses"]                  # the stand-aside is a booked trade: a contradiction
    assert c["status"] == "FAIL" and c["counts"]["contradictions"] == 1 and c["examples"]


def test_a_zombie_evaluation_that_never_trades_again_is_found(tmp_path):
    f = tmp_path / "export"
    info = toy(f)
    log = info["log"].copy()
    R = CA.rules()
    # the last floor cut leaves the evaluation $23 of room, between the stand-aside floor and the median stop's risk a
    # micro; a smaller stop is offered in the signal table, so the engine does not end it out of room
    i = int(np.flatnonzero((log["h4_exit"] == "floor").to_numpy())[-1])
    log.at[i, "pnl_net"] = -(float(log.at[i, "h4_room"]) - 23.0)
    log.at[i, "h4_exit"], log.at[i, "exit_reason"] = "stop", "stop"
    _rewrite(f, info, log)
    sig = pd.read_csv(f / "signals.csv")
    sig.loc[0, "stop_ticks"] = 30
    sig.to_csv(f / "signals.csv", index=False, lineterminator="\n")
    c = _checks(CA.audit_export(f))
    z = c["zombies"]
    assert z["status"] in ("FLAG", "FAIL") and z["counts"]["zombie"] > 0 and z["counts"]["never_end"] == 1
    assert z["counts"]["offered_rpc"] == 30 * R.tick * R.point_value
    assert c["idle_seats"]["status"] == "FLAG" and c["idle_seats"]["counts"]["zombie"] == z["counts"]["zombie"]


def test_the_live_accounts_above_the_cap_fail(clean):
    _, info, a = clean
    R = CA.rules()
    t = CA.prepare(info["log"])
    lv = CA.lives(t, info["days"], R)
    live = max(sum(L.start <= s <= L.end for L in lv) for s in range(len(info["days"])))
    assert CA.zombies(lv, info["days"], R, 25.0, live).status == "PASS"
    c = CA.zombies(lv, info["days"], R, 25.0, live - 1)
    assert c.status == "FAIL" and c.counts["sessions_over_cap"] > 0 and c.examples


def test_an_empty_seat_past_the_line_flags():
    days = _days(9)
    five = CA.Seats([["traded"] + ["purchase_wait"] * CA.MAX_DRY_SESSIONS + ["traded"] * 3], [["combine-0"]], 0)
    six = CA.Seats([["traded"] + ["purchase_wait"] * (CA.MAX_DRY_SESSIONS + 1) + ["traded"] * 2], [["combine-0"]], 0)
    assert CA.idle_seats(five, days).status == "PASS"
    c = CA.idle_seats(six, days)
    assert c.status == "FLAG" and c.counts["empty_runs_over_line"] == 1 and c.examples


def test_a_shrunk_evaluation_trade_flags(clean):
    _, info, _ = clean
    R, want = CA.rules(), CA.intended_of(CELL)
    t = CA.prepare(info["log"])
    assert CA.shrunk(t, R, want).status == "PASS"
    i = t.index[t["kind"] == "combine"][0]
    t.loc[i, "contracts"] = 15                                       # 15 of the ask's 40 micros: below a half
    c = CA.shrunk(t, R, want)
    assert c.status == "FLAG" and c.counts["below_50pct"] == 1 and c.counts["below_25pct"] == 0 and c.examples


def _funded_log(pnls: list[float], rooms: list[float]) -> tuple[pd.DataFrame, list[str]]:
    days = _days(len(pnls) + 2)
    rows = []
    for k, (p, room) in enumerate(zip(pnls, rooms)):
        r = {c: 0 for c in SE.COLUMNS}
        d = days[k]
        r.update({"timestamp_in": SE.clock(d, 540 + LAT).isoformat(), "timestamp_out": SE.clock(d, 560).isoformat(),
                  "signal_time": SE.clock(d, 540).isoformat(), "side": "long", "h4_trade_date": d,
                  "h4_acct": "funded-0", "h4_stop_ticks": STOP, "h4_room": room, "h4_R": 1.0, "pnl_net": p,
                  "h4_exit": "target" if p > 0 else "stop", "contracts": 10, "dollars_risked": 250.0})
        rows.append(r)
    return pd.DataFrame(rows, columns=list(SE.COLUMNS)), days


def test_the_funded_rebuild_finds_an_early_payout_and_a_request_day_death():
    R = CA.rules()
    terms = CA.design_terms(CELL)
    f = dict(R.funded_rules)
    mll, win, n = float(f["mll"]), float(f["std_winning_day_min"]), int(f["std_winning_days"])
    # n winning days from a small balance: the payout before the floor locked; the next session, the request day, a loss
    # past the hardened floor ends the account
    small = [win + 50.0] * n
    bal = sum(small)
    req = terms.payout_frac * min(float(f["payout_max_frac_of_balance"]) * bal, float(f["std_cap"]))
    log, days = _funded_log(small + [-(bal - req) - 100.0], [mll] * n + [bal - req])
    fr = CA.funded_rebuild(CA.prepare(log), days, R, terms)
    c = CA.funded_payouts(fr, days)
    assert c.status == "FLAG" and c.counts["early_payouts"] == 1 and c.counts["request_day_deaths"] == 1
    assert c.counts["room_mismatches"] == 0 and c.counts["first_payout_median"] == n
    # the same from a balance past the lock: the floor already at the lock, the payout not early, no death
    big = [mll / (n - 1) + 1.0] * n
    lock = float(f["xfa_lock_at"])
    rooms, B, F = [], 0.0, float(f["xfa_mll_start"])
    for p in big:                                                   # the floor trails to the lock at each close
        rooms.append(B - F)
        B += p
        F = min(lock, max(F, B - mll))
    assert F == lock                                                # locked before the payout
    req = terms.payout_frac * min(float(f["payout_max_frac_of_balance"]) * B, float(f["std_cap"]))
    log, days = _funded_log(big + [50.0], rooms + [B - req - lock])
    c = CA.funded_payouts(CA.funded_rebuild(CA.prepare(log), days, R, terms), days)
    assert c.status == "PASS" and c.counts["payouts"] == 1 and c.counts["early_payouts"] == 0, c.summary
    t = CA.prepare(log)
    t["cap_micros"] = 20
    ft = CA.funded_timing(t, days, None, CA.funded_rebuild(t, days, R, terms))
    assert ft.status == "PASS" and ft.counts["first_payouts"] == 1


def test_the_funded_cap_is_the_ladders_at_the_balance():
    from extended import survey_runner as RN

    R = CA.rules()
    sz = RN.registered_sizing(RN.micro_tick_value())
    for b in (0.0, 1499.99, 1500.0, 1999.0, 2000.0, 9000.0):
        assert CA.funded_cap(R, b) == sz.cap_micros("funded", b)
    assert CA.funded_cap(R, 0.0) == R.funded_cap_micros < CA.funded_cap(R, 2000.0)


def test_conduct_warnings(clean):
    _, info, _ = clean
    R = CA.rules()
    t = CA.prepare(info["log"])
    lv = CA.lives(t, info["days"], R)
    calm = t.copy()
    calm.loc[calm["pnl_net"] < 0, "pnl_net"] = -50.0                 # losers smaller than winners
    assert CA.conduct_rtp(calm, R, lv, info["days"]).status == "PASS"
    over = calm.copy()
    i = over.index[over["kind"] == "funded"][1]
    over.loc[i, "dollars_risked"] = float(over.loc[i, "h4_room"]) + 1.0
    c = CA.conduct_rtp(over, R, lv, info["days"])
    assert c.status == "FLAG" and c.counts["risk_above_room"] == 1
    two = [L for L in lv if L.status == "failed"][:2]
    assert len(two) == 2
    same = [CA.Life(L.acct, L.kind, L.start, L.first, L.last, two[0].end, L.status, L.traded, L.rooms) for L in two]
    c = CA.conduct_rtp(calm, R, [L for L in lv if L not in two] + same, info["days"])
    assert c.status == "FLAG" and c.counts["multi_limit_days"] == 1


def test_purchases_above_the_budget_flag(clean):
    _, info, _ = clean
    terms = CA.design_terms(CELL)
    R = CA.rules()
    lv = CA.lives(CA.prepare(info["log"]), info["days"], R)
    assert CA.purchases(lv, info["days"], terms).status == "PASS"
    many = [CA.Life(f"combine-{k}", "combine", 1, 1, 1, 1, "failed", frozenset({1})) for k in range(terms.purchase_k + 1)]
    c = CA.purchases(many, info["days"], terms)
    assert c.status == "FLAG" and c.counts["max_in_window"] == terms.purchase_k + 1


def test_the_design_terms_are_the_engines():
    from extended import studio_mirror as SM

    terms = CA.design_terms(CELL)
    _, args, _ = SM.design_job(CELL)
    assert terms.seats == args["path"]["max_total_accounts"] == CA._shared_cap()
    assert (terms.purchase_k, terms.purchase_window) == tuple(args["path"]["purchase_budget"])
    assert terms.vendored_funded and terms.payout_path == args["draws"]["protocol"].payout_path


def test_void_dates_are_reported_beside_the_day_set(clean):
    _, info, _ = clean
    R = CA.rules()
    t = CA.prepare(info["log"])
    d = info["days"][3]
    c = next(x for x in CA.mechanics(t, info["days"], R, None, {d: {"day": "planted"}}) if x.key == "in_day_set")
    assert c.status == "PASS" and c.counts["void_day_dates"] == 1
    assert c.counts["trades_on_void_day"] == int((t["date"] == d).sum()) and "void dates" in c.summary
    c = next(x for x in CA.mechanics(t, info["days"], R) if x.key == "in_day_set")
    assert "not read" in c.summary


def test_a_whole_tick_need_cut_is_accepted(clean):
    _, info, _ = clean
    R = CA.rules()
    t = CA.prepare(info["log"])
    full = np.floor(t["h4_R"] * t["h4_stop_ticks"] + 1e-9)
    i = t.index[(t["h4_G_ticks"] < full) & (t["h4_exit"] == "target")][0]
    t.loc[i, "pnl_net"] += float(t.loc[i, "h4_d"]) / 2             # the whole tick past the need, within one tick
    assert CA.exits(t, R).status == "PASS"
    t.loc[i, "pnl_net"] += float(t.loc[i, "h4_d"])                 # past a whole tick: not the smallest
    assert CA.exits(t, R).status == "FAIL"

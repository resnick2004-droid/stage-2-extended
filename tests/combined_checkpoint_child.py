"""The child process of `tests/test_combined_checkpoint.py` (Q-298): the checkpoint on `survey_reading_child`'s toy
world (synthetic bars, the vendored tree on the path, never the bar store). Prints one JSON line last.

    python tests/combined_checkpoint_child.py <out dir>
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import combined_part2_child as P2  # noqa: E402  (the toy world, its news rule, M3 and the toy bundles)
import survey_reading_child as RDC  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from extended import checkpoint_seeds as CKS  # noqa: E402
from extended import combined_checkpoint as CK  # noqa: E402
from extended import combined_seeds as CSS  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_runner as RN  # noqa: E402

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"


def _name() -> tuple[str, str]:
    """(the real grid's first cell id, its file-safe export stem): the id carries '|' (Q-298 fix round 1)."""
    from extended import combined_survey as CV

    rid = CV.cell_id(CK.first_cell(CV.load_spec(DRAFT.read_bytes())))
    return rid, CK.export_name(rid)


def _runner(w):
    rule, m3 = P2._news()
    rn = CK.CheckpointRunner(coin_role=CKS.COIN_ROLE, side_rules=RN.SIDE_RULES, source_params=RDC.PARAMS,
                             news_rule=rule, m3=m3, rule_bundles=P2._toy_bundles(w))
    rn.world = dataclasses.replace(w, coin_role=CSS.TESTS_ROLE, coin_source=CKS.world_coin)
    return rn


def _refused(fn) -> str | None:
    try:
        fn()
    except Exception as e:                                   # noqa: BLE001
        return f"{type(e).__name__}: {e}"
    return None


def main(out_dir: str) -> dict:
    from extended import price_levels as PL
    from extended import studio_export as SE
    from extended import survey_parts as SP
    from extended import survey_route as SR

    problems: list[str] = []
    out: dict = {}
    w = RDC.world()
    rn = _runner(w)
    # the runner refuses the survey's coin source and a held-out day
    if _refused(lambda: setattr(rn, "world", dataclasses.replace(w, coin_role=CSS.TESTS_ROLE,
                                                                 coin_source=CSS.world_coin))) is None:
        problems.append("the survey's coin source is not refused by the checkpoint runner")
    seed, part = rn.world.coin()
    out["coin"] = [str(getattr(seed, "role", "")), int(part)]
    sp = RDC._W["sp"]
    # the toy design with `london` alone at the top of its S1 range: the one band (82 ticks up) admits its stops on the
    # toy bars (a stop below the band stands aside; the toy's own S1 gives no trade under the survey's band)
    d = RDC.RW.with_slot(sp, RDC.toy(sp, ny_am=False), "london.0", S1=float(sp.dim("london.0.S1").hi))
    if sp.check(d) is not None:
        problems.append(f"the toy design is refused by the space: {sp.check(d)}")
    sched = SP.make_schedule()(d)
    # (1) the per-signal table: at the design's own w, every row is the route table's
    prep = RD.prepared(rn, sched)
    trades, aux = CK.route_trades(rn, sched)
    ref = prep.table.trades
    own = sorted({float(x) for x in prep.table.aux["rr"]})
    out["own_w"] = own
    if len(trades) != len(ref):
        problems.append(f"the widened table has {len(trades)} rows, the route's {len(ref)}")
    else:
        for x in own:
            for col in ("date", "decision_slot_minutes", "entry_t", "side", "S", f"r_{x:g}", f"exit_t_{x:g}",
                        f"o_{x:g}"):
                a, b = trades[col].to_numpy(), ref[col].to_numpy()
                same = (a == b) | (np.asarray(a, dtype=object) != np.asarray(a, dtype=object))
                if col.startswith("r_"):
                    same = np.isclose(a.astype(float), b.astype(float), rtol=0, atol=1e-12, equal_nan=True)
                if not bool(np.all(same)):
                    problems.append(f"column {col} differs from the route's table at w {x:g}")
    table = CK.signal_table(rn, sched)
    out["signals"] = int(len(table))
    out["columns"] = list(table.columns)
    if len(table) != len(ref) or not len(table):
        problems.append("the signal table is not one row a route trade")
    for x in CK.W_GRID:
        if not set(table[f"result_w{x:g}"]) <= set(CK.RESULT_KIND.values()):
            problems.append(f"an unknown result at w {x:g}: {sorted(set(table[f'result_w{x:g}']))}")
    # (2) the journeys: drawn by the checkpoint's salt, written as the Studio's logs, reconciled
    rid, NAME = _name()
    out["cell_id"], out["export_name"] = rid, NAME
    if "|" not in rid or "|" in NAME or "__" not in NAME:
        problems.append(f"the export stem {NAME!r} of {rid!r} is not the file-safe slug")
    prot = P2._light(rn.world)
    starts = RD.starts_of(rn.world.dates, prot)
    keys = [(int(s.index), int(c)) for s in starts for c in prot.seeds]
    ranked = CK.draw(keys, NAME)
    if sorted(ranked) != sorted(set(keys)) or ranked != CK.draw(list(reversed(keys)), NAME):
        problems.append("the draw is not an order-free ranking of every unit")
    # Q-305b (item 1): under the regime scale (#13, the declared conventions) the export is built -- contracts the
    # engine's reference contracts, the scale in per-trade columns and the day set -- and reconciled (`journey_files`)
    from extended import combined_conventions as CC

    if CK.REGIME_KEY != CC.REGIME_KEY or not rn.conventions.regime:
        problems.append("the runner's conventions do not carry the regime scale")
    rx = rn
    # Q-305 (#16): the journeys only from starts with a full year left (the toy world holds a year and a session)
    out["toy_sessions"] = len(rn.world.dates)
    eligible = CK.full_year(starts)
    out["eligible_starts"] = len(eligible)
    if not eligible or len(eligible) == len(starts):
        problems.append("the toy's starts do not exercise the full-year rule (none or every one eligible)")
    if any(int(s.horizon) < CK.FULL_YEAR_SESSIONS for s in starts if int(s.index) in eligible):
        problems.append("full_year admits a start with less than a year left")
    top = max(int(s.horizon) for s in starts)
    if _refused(lambda: CK.journey_files(rx, sched, ranked, starts, NAME, n=1, min_sessions=top + 1)) is None:
        problems.append("journeys were drawn with no start holding the sessions the rule asks")
    files, journeys = CK.journey_files(rx, sched, ranked, starts, NAME, n=2)
    if not all(int(j["start"]) in eligible for j in journeys):
        problems.append("a journey was drawn from a start without a full year left")
    first_two = [k for k in ranked if int(k[0]) in eligible][:2]
    out["ranked_ineligible_before"] = sum(1 for k in ranked[: ranked.index(first_two[-1])] if int(k[0]) not in eligible)
    if [(int(j["start"]), int(j["seed_index"])) for j in journeys] != first_two:
        problems.append("the journeys are not the first eligible units in the salt's ranking (each with a trade)")
    written = SE.write_export(out_dir, files)
    out["files"] = sorted(x.name for x in written.iterdir())
    # Q-305b: the scale's columns and the day set's -- each trade's scale its session's, its dollars a tick a contract
    # a micro's times it, the position's the contracts times that, the risk the stop times the position's; #8's notes
    # beside; no below-minimum row booked; the manifest names the cell and the scale
    mtv = float(RN.micro_tick_value())
    scales_seen: list[float] = []
    n_notes = 0
    for name, text in files.items():
        if not name.endswith("_days.csv"):
            continue
        days_s, by_date = SE.read_day_set(Path(out_dir) / name)
        if by_date is None:
            problems.append(f"{name}: the day set carries no regime scale")
            continue
        log = SE.read_log_text(files[name[: -len("_days.csv")] + ".csv"])
        cols = list(log.columns)
        if cols[len(SE.COLUMNS): len(SE.COLUMNS) + len(SE.Q304_COLUMNS)] != list(SE.Q304_COLUMNS):
            problems.append(f"{name}: the Q-304 columns are not after the export's own")
        for r in log.to_dict("records"):
            s_ = float(r["h4_regime_scale"])
            scales_seen.append(s_)
            if abs(s_ - by_date[str(r["h4_trade_date"])[:10]]) > 1e-12:
                problems.append(f"{name}: a trade's scale is not its session's")
            ctv = float(r["h4_contract_tick_value"])
            if abs(ctv - mtv * s_) > 1e-12 * max(1.0, ctv):
                problems.append(f"{name}: dollars a tick a contract {ctv!r} is not a micro's times the scale")
            if abs(float(r["h4_d"]) - ctv * int(r["contracts"])) > 1e-9 * max(1.0, float(r["h4_d"])):
                problems.append(f"{name}: the position's dollars a tick are not the contracts times a contract's")
            if abs(float(r["dollars_risked"]) - float(r["h4_stop_ticks"]) * float(r["h4_d"])) > 1e-6:
                problems.append(f"{name}: the dollars risked are not the stop times the position's dollars a tick")
            if float(r["contracts"]) != int(r["contracts"]) or int(r["contracts"]) < 1:
                problems.append(f"{name}: contracts {r['contracts']!r} are not a whole count")
            if str(r["h4_law"]) == "below_min":
                problems.append(f"{name}: a below-minimum race row booked as a trade")
            n_notes += int(any(pd.notna(r.get(c)) and str(r.get(c)) != "" for c in
                               ("h4_G_whole", "h4_L_whole", "h4_room_placed", "h4_need_asked")))
    out["scale_min"], out["scale_max"] = (min(scales_seen), max(scales_seen)) if scales_seen else (None, None)
    out["q304_notes"] = n_notes
    if not scales_seen or not any(abs(x - 1.0) > 1e-9 for x in scales_seen):
        problems.append("the toy export's trades carry no regime scale other than 1")
    man = json.loads(CK.export_manifest(rid, NAME, "screen", files, journeys, regime=True, conventions=True))
    if man.get("cell") != rid or not (man.get("regime_scale") or {}):
        problems.append(f"the export manifest does not name the cell and the scale: {man}")
    # Q-305 (#14): the per-R columns -- at the trade's own R, an uncut trade's own outcome exactly
    from extended import three_way_baseline as TB

    uncut = cut = 0
    per_r_numbers: list[float] = []
    for name, text in files.items():
        if name.endswith("_days.csv") or name.endswith(CK.STAND_ASIDES_SUFFIX):
            continue
        log = SE.read_log_text(text)
        SE.check_columns(list(log.columns))
        if SE.per_r_grid(list(log.columns)) != [float(x) for x in CK.W_GRID]:
            problems.append(f"{name}: the per-R columns are not the grid {CK.W_GRID}")
            continue
        for r in log.to_dict("records"):
            lab = SE.rr_label(float(r["h4_R"]))
            for x in CK.W_GRID:
                for c in ("r_net", "mae_r"):
                    per_r_numbers.append(float(r[f"{c}_{SE.rr_label(x)}"]))
                if float(r[f"mae_r_{SE.rr_label(x)}"]) < -float(r[f"r_net_{SE.rr_label(x)}"]) - 1e-12:
                    problems.append(f"{name}: an excursion below the loss at R {x:g}")
                if str(r[f"exit_kind_{SE.rr_label(x)}"]) not in SE.PER_R_KINDS:
                    problems.append(f"{name}: an exit kind {r[f'exit_kind_{SE.rr_label(x)}']!r}")
                if pd.Timestamp(r[f"t_out_{SE.rr_label(x)}"]) < pd.Timestamp(r["timestamp_in"]):
                    problems.append(f"{name}: an exit at R {x:g} before the entry")
            full = TB.target_ticks(float(r["h4_R"]), int(r["h4_stop_ticks"]))
            is_uncut = (abs(float(r["h4_G_ticks"]) - full) < 1e-9 and abs(float(r["h4_L_ticks"]) - float(r["h4_stop_ticks"])) < 1e-9
                        and str(r["h4_law"]) in ("race", "walk", "move"))
            if not is_uncut:
                cut += 1
                continue
            uncut += 1
            got = float(r[f"r_net_{lab}"]) * float(r["dollars_risked"])
            if abs(got - float(r["pnl_net"])) > 1e-9 * max(1.0, abs(float(r["pnl_net"]))):
                problems.append(f"{name}: an uncut trade's own-R outcome {got!r} is not its net {r['pnl_net']!r}")
            want_kind = {"target": "target", "stop": "stop", "breakeven": "breakeven", "flatten": "flatten",
                         "time": "flatten"}.get(str(r["h4_exit"]))
            if str(r[f"exit_kind_{lab}"]) != want_kind:
                problems.append(f"{name}: an uncut trade's own-R exit {r[f'exit_kind_{lab}']!r}, booked {want_kind!r}")
            if pd.Timestamp(r[f"t_out_{lab}"]) != pd.Timestamp(r["timestamp_out"]):
                problems.append(f"{name}: an uncut trade's own-R exit time is not its booked exit")
    out["uncut"], out["cut"] = uncut, cut
    if not uncut:
        problems.append("no uncut trade to hold the own-R identity on")
    # no price level among the new numbers (the licence guard's level rule)
    lv = PL.on_level(np.array([v for v in per_r_numbers if np.isfinite(v)], float))
    if bool(np.any(lv)):
        problems.append("a per-R number lies in the level band")
    # Q-305 (#23a): the stand-aside sidecars -- their columns, known reasons, never a booked trade
    out["stand_asides"] = {}
    for j in journeys:
        side = j["stand_asides"]
        if list(side.columns) != list(CK.STAND_ASIDE_COLUMNS):
            problems.append(f"a sidecar's columns {list(side.columns)}")
        booked_keys = {(int(r["day_idx"]), int(r["trade_idx"]), f"{r['acct_kind']}-{int(r['acct_index'])}")
                       for r in j["rows"]}
        both = [k for k in zip(side["h4_day_idx"], side["h4_trade_idx"], side["account"]) if k in booked_keys]
        if both:
            problems.append(f"a stand-aside is also a booked trade: {both[:2]}")
        for reason in side["reason"]:
            if reason not in {"m3", SR.STAND_ASIDE_D272, SR.UNSIZED, *CK.RACE_STAND_ASIDES.values()}:
                problems.append(f"an unknown stand-aside reason {reason!r}")
        out["stand_asides"][str(j["start_date"])] = side["reason"].value_counts().to_dict()
    # E-430's planted control: M3 binding no account (its test planted off) leaves no "m3" row in any sidecar
    from extended import combined_news as CN

    keep_binds = CN.M3Draw.binds
    try:
        CN.M3Draw.binds = lambda self, lt: False
        rc = _runner(w)
        _f, ctrl = CK.journey_files(rc, sched, ranked, starts, NAME, n=2)
    finally:
        CN.M3Draw.binds = keep_binds
    out["control_m3_rows"] = int(sum(int((j["stand_asides"]["reason"] == "m3").sum()) for j in ctrl))
    if out["control_m3_rows"] != 0 or not ctrl:
        problems.append(f"the control (M3 binding none) kept {out['control_m3_rows']} m3 stand-asides")
    side_files = [f for f in files if f.endswith(CK.STAND_ASIDES_SUFFIX)]
    if len(side_files) != len(journeys):
        problems.append(f"{len(side_files)} sidecars for {len(journeys)} journeys")
    full = CK.taken_columns(table, journeys)
    took = sum(int((full[f"j{k}_account"] != "").sum()) for k in range(len(journeys)))
    booked = sum(len(j["rows"]) for j in journeys)
    out["took"], out["booked"] = took, booked
    if took != booked:
        problems.append(f"the taken columns mark {took} signals for {booked} booked trades")
    # (3) no price column in the table: the licence guard's name, level and pair rules find nothing on it
    tp = Path(out_dir).parent / "signals.csv"
    full.to_csv(tp, index=False)
    allf = PL.scan_path(tp)
    finds = [str(f) for f in allf if f.rule != "timestamp"]
    if finds:
        problems.append(f"the licence guard finds {finds[:3]}")
    # the timestamp rule fires (a clock time beside the stop's ticks): the table goes to the guarded Studio folder,
    # never `results/` -- held here so a change of the guard or the table is seen
    out["timestamp_findings"] = sorted({f.rule for f in allf})
    # (4) the held-out refusal
    if _refused(lambda: CK.check_dates(["2023-12-29", "2024-01-02"])) is None:
        problems.append("a 2024 day is not refused")
    late = dataclasses.replace(w, hist=dataclasses.replace(w.hist, days=tuple(w.hist.days[:-1]) + ("2024-01-02",)))
    if _refused(lambda: _runner(late)) is None:
        problems.append("a world holding a 2024 day is not refused")
    # (5) the first cell
    from types import SimpleNamespace as NS

    if CK.first_cell(NS(cells=("a", "b"))) != "a" or _refused(lambda: CK.first_cell(NS(cells=()))) is None:
        problems.append("first_cell is not the declared first")
    return {"ok": not problems, "problems": problems, **out}


if __name__ == "__main__":
    res = main(sys.argv[1])
    print(json.dumps(res, default=str))
    sys.exit(0 if res["ok"] else 1)

"""The child process of `tests/test_combined_rebaseline.py` (Q-297b part 3b): the vendored block builder on the rule's
rows, and the baselines' flatten stress on the reading call's toy world (`tests/survey_reading_child.py`'s). The
vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/combined_rebaseline_child.py blocks    # score_fv3_grid.gate_blocks on the house's and the rule's rows
    python tests/combined_rebaseline_child.py bstress   # a toy baseline's arm under the flatten stress, and its refusals
    python tests/combined_rebaseline_child.py p14gen    # P-14's additions by the vendored generator on synthetic bars
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)


def blocks() -> dict:
    import combined_news_fixtures as F

    from extended import combined_news as CN
    from extended import triggers as T
    from scripts import h4_rebaseline as H4R

    H4R._setup_vendor()
    import score_fv3_grid as gf

    rr = (1.0, 1.5)
    t = F.coin_out(lambda d, i: T.DayContext(i, d.isoformat())).trades
    raw, n_raw = gf.gate_blocks(t, list(F.DAYS), 0.5, list(rr), require_sides=True, require_exits=True)
    calls = []

    def gate(*a, **kw):
        calls.append(len(a[0]))
        return gf.gate_blocks(*a, **kw)

    rule = CN.NewsRule(NS(windows_on=lambda d: F.NEWS.get(F.DAYS.index(str(d)[:10]), ())), CN.HOLD,
                       {"mode": CN.HOLD, "files": {}})
    kw = dict(tick_value=0.5, entry_ticks=1.0, rr_cols=rr, gate_blocks=gate, design="p14")
    hk, _hf, hb, _hs = H4R.registered_parts(t, list(F.DAYS), F.arrays(), list(raw), **kw)
    house_rebuilt = bool(calls)
    rk, rf, rb, rs = H4R.registered_parts(t, list(F.DAYS), F.arrays(), list(raw), news_rule=rule, voids={}, **kw)
    used = calls[-1] if calls else -1
    problems = []
    if hb is not raw and list(hb) != list(raw):
        problems.append("the house's path did not keep the registered blocks")
    if len(rb) != len(raw):
        problems.append(f"{len(rb)} blocks under the rule against {len(raw)} registered")
    if n_raw != len(t):
        problems.append(f"the raw table's blocks used {n_raw} of {len(t)}")
    return {"ok": not problems, "problems": problems, "house_rebuilt": house_rebuilt, "house_kept": len(hk),
            "rule_kept": len(rk), "rule_used": used, "removed": rs["rule_removed"], "facts": len(rf)}


def bstress() -> dict:
    import survey_reading_child as C

    from extended import combined_news as CN
    from extended import survey_reading as RD

    w = C.world()
    reg = w.baselines["p16"]
    # the toy job's facts were built with no window, so a calendar of the search years would cross some of its fills
    # (the rule removes those first: `registered_cut`, the blocks rebuilt -- the `blocks` section); here one window a
    # day, starting the minute after the day's last fill, cuts the limits of the positions still open
    from extended import triggers as T
    from extended import walker as W

    last: dict[str, int] = {}
    for (di, _j), f in reg.facts.items():
        d = str(reg.dates[di])[:10]
        last[d] = max(last.get(d, 0), int(f.entry))
    wins = {d: (T.Window(e + 1, e + 10, "news", "toy"),) for d, e in last.items()
            if e + 10 < int(W.FLAT_ENTRY) and not (e < T.CLOSED_LAST)}
    cal = NS(windows_on=lambda d: wins.get(str(d)[:10], ()))
    flat = CN.NewsRule(cal, CN.FLATTEN, {"mode": CN.FLATTEN, "files": {"toy": "0"}})
    hold = CN.NewsRule(cal, CN.HOLD, {"mode": CN.HOLD, "files": {"toy": "0"}})
    keep = {k: f for k, f in reg.facts.items()}
    facts, cut = flat.baseline_facts(keep, reg.dates, latency=0)

    def bundle(rule, fx):
        meta = {} if rule is None else {CN.NEWS_KEY: {"mode": rule.mode, "files": dict(rule.key["files"])}}
        return NS(name=reg.name, dates=reg.dates, blocks=reg.blocks, args=reg.args, facts=fx, meta=meta)

    refused = []
    try:
        CN.rule_baseline_job(bundle(None, reg.facts), rule=flat)
    except CN.NewsRuleRefused:
        refused.append("house_bundle")
    pr = C.protocol(w, C.DECIDING_SEEDS, C.DECIDING_STRIDE, offset=1)
    hold_job = CN.rule_baseline_job(bundle(hold, reg.facts), rule=hold, m3=CN.M3Spec.load())
    try:
        CN.baseline_flatten_stress(hold_job, pr, world=w, rule=flat)
    except CN.NewsRuleRefused:
        refused.append("hold_job")
    try:
        CN.rule_baseline_job(bundle(flat, facts), rule=hold)
    except CN.NewsRuleRefused:
        refused.append("other_rule")
    job = CN.rule_baseline_job(bundle(flat, facts), rule=flat, m3=CN.M3Spec.load())
    diff = CN.check_job_diff(reg.args, job.args)
    st = CN.baseline_flatten_stress(job, pr, world=w, rule=flat)
    problems = []
    if job.facts is reg.facts or not any(job.facts[k] is not reg.facts[k] for k in reg.facts):
        problems.append("the stress job's facts are the registered ones")
    if set(st["values"]) != set(RD.baseline_arm(reg, RD.starts_of(reg.dates, pr), tuple(pr.seeds), world=w)):
        problems.append("the stress arm's keys are not a baseline arm's")
    if not st["news"] or "checked" not in st["news"]:
        problems.append("the stress arm's major-news count is not read")
    return {"ok": not problems, "problems": problems, "arm": st["arm"], "deciding": st["deciding"], "cut": int(cut),
            "refused": refused, "job_diff": [list(k) for k in diff], "starts": len(st["starts"]),
            "news_checked": int(st["news"].get("checked", -1))}


def p14gen() -> dict:
    """P-14's additions by the vendored generator on synthetic bars (`combined_additions.p14_additions`)."""
    import pandas as pd

    import combined_news_fixtures as F

    from extended import combined_additions as CA
    from scripts import h4_rebaseline as H4R

    H4R._setup_vendor()
    import atlas_a3 as A
    import atlas_cells as ac

    from propedge.outcomes import atlas_core as AC
    from propedge.research import atlas_walk as AW

    arrs = F.arrays()
    days = list(F.DAYS)
    kinds = {d: ("b" if i == 1 else "o" if i == 2 else "n") for i, d in enumerate(days)}
    P = {"patterns": [{"kind": "brk", "k": 30}], "first_slot": 0, "last_slot": 1260}
    pri = CA.prior_ranges(days, lambda d: arrs[d], kinds, rth_range=AC.a_rth_range, rth_open=int(AW.RTH_OPEN),
                           c_flat=int(AW.C_FLAT))
    walked = [d for d in days if kinds[d] in ("n", "b")]          # A1 finds events on these kinds only
    ev = CA.a1_events(walked, lambda d: arrs[d], P, pri, AC.a_events)
    f_ev = CA.a1_events([d for d in days if kinds[d] == "o"], lambda d: arrs[d], P, pri, AC.a_events)
    rr, stops = (1.0, 1.5), (50, 100)
    cell_args = {"rule": "follow", "rung": {ac.hour_label(m): 50 for m in range(0, 1441)},
                 "offered": {ac.hour_label(m): rr for m in range(0, 1441)}, "fees": {50: 1.0, 100: 1.0},
                 "rr_grid": rr, "fresh_rr": 1.5, "tick_value": 0.5, "entry_ticks": 1.0}
    mins = ev[["date", "slot"]].drop_duplicates().assign(day_kind=ev["date"].map(kinds))
    walks = A.walk_minutes(mins.sort_values(["date", "slot"]).reset_index(drop=True), lambda d: arrs[d], 5, 0.25,
                           stops, rr)
    days_df = pd.DataFrame({"date": days, "day_kind": [kinds[d] for d in days]})
    t_raw = A.cell_trades(ev, walks, days_df, 0, **cell_args)    # the registered mode: the BLS cut applies
    gen = {"pid": 0, "walk_minutes": A.walk_minutes, "cell_trades": A.cell_trades, "delay": 5, "tick": 0.25,
           "stops": stops, "rrs": rr, "cell_args": cell_args}
    kw = dict(days=days, kinds=kinds, arrays=lambda d: arrs[d], cached_events=ev, fomc_events=f_ev, cut=int(A.CUT),
              gen=gen, pad=lambda t, k: t, keys=())
    out = CA.p14_additions(t_raw=t_raw, **kw)
    a = out.table
    problems = []
    if (a.loc[a["date"] == days[1], "decision_slot_minutes"] >= int(A.CUT)).any():
        problems.append("a BLS-day addition at or after the cut (the registered table holds those)")
    if set(a["date"]) - {days[1], days[2]}:
        problems.append("an addition on a day the registered calendar does not exclude")
    if set(a.loc[a["date"] == days[2], "day_kind"]) != {"o"}:
        problems.append("the FOMC day's kind is not restored")
    bad = t_raw.copy()
    i = bad.index[bad["date"] == days[1]][0]
    bad.loc[i, "fee_micro_eq"] = float(bad.loc[i, "fee_micro_eq"]) + 0.01
    refused = False
    try:
        CA.p14_additions(t_raw=bad, **kw)
    except CA.AdditionRefused:
        refused = True
    return {"ok": not problems and refused, "problems": problems, "compared": out.identity["rows_compared"],
            "added_fomc": int((a["date"] == days[2]).sum()), "added_bls": int((a["date"] == days[1]).sum()),
            "registered": int(len(t_raw)), "refused": refused}


def p14events() -> dict:
    """f-2: A1's event code (`combined_additions.a1_events` with `prior_ranges`, as the FOMC days' additions call it)
    against A1's cached events (`check_events`): the cached table stood in by A1's own code run day by day on the
    synthetic bars with the prior carried as `atlas_walk.walk_days` carries it, in A1's dtypes; each planted change to
    one event of P-14's pattern refuses, a change to another pattern's is not read."""
    import numpy as np
    import pandas as pd

    import combined_news_fixtures as F

    from extended import combined_additions as CA
    from scripts import h4_rebaseline as H4R

    H4R._setup_vendor()
    from propedge.outcomes import atlas_core as AC
    from propedge.research import atlas_walk as AW

    arrs = F.arrays()
    days = list(F.DAYS)
    kinds = {d: ("b" if i == 1 else "o" if i == 2 else "n") for i, d in enumerate(days)}
    P = {"patterns": [{"kind": "brk", "k": 30}, {"kind": "brk", "k": 15}], "first_slot": 0, "last_slot": 1260}
    walked = [d for d in days if kinds[d] in ("n", "b")]
    # the cached stand-in: walk_days' own loop (every kind but x updates the prior; events on n and b only)
    rows, prior = [], None
    for d in days:
        o, h, l, c = (list(None if np.isnan(x) else float(x) for x in a) for a in arrs[d])
        if kinds[d] in ("n", "b"):
            for pid, t, sd in AC.a_events(o, h, l, c, {**P, "prior": prior}):
                rows.append((d, pid, t, sd))
        rng = AC.a_rth_range(o, h, l, int(AW.RTH_OPEN), int(AW.C_FLAT))
        if rng is not None:
            prior = rng
    cached = pd.DataFrame(rows, columns=["date", "pattern", "slot", "side"]).astype(
        {"pattern": "int16", "slot": "int16", "side": "int8"})
    pri = CA.prior_ranges(days, lambda d: arrs[d], kinds, rth_range=AC.a_rth_range, rth_open=int(AW.RTH_OPEN),
                           c_flat=int(AW.C_FLAT))
    got = CA.a1_events(walked, lambda d: arrs[d], P, pri, AC.a_events)
    pid = 0
    ok = CA.check_events(got, cached, walked, pid)
    mine = cached.index[cached["pattern"] == pid]
    plants = {
        "moved": lambda t: t.__setitem__("slot", t["slot"].where(t.index != mine[0], t.loc[mine[0], "slot"] + 1)),
        "side": lambda t: t.__setitem__("side", t["side"].where(t.index != mine[1], -t.loc[mine[1], "side"])),
        "dropped": lambda t: t.drop(index=mine[2], inplace=True),
        "extra": lambda t: t.loc.__setitem__(len(t) + 1000, [walked[0], pid, 7, 1]),
    }
    refused = []
    for name, fn in sorted(plants.items()):
        bad = cached.copy()
        fn(bad)
        try:
            CA.check_events(got, bad, walked, pid)
        except CA.AdditionRefused:
            refused.append(name)
    other = cached.copy()
    j = other.index[other["pattern"] != pid][0]
    other.loc[j, "slot"] = int(other.loc[j, "slot"]) + 1
    try:
        CA.check_events(got, other, walked, pid)
        ignored = True
    except CA.AdditionRefused:
        ignored = False
    return {"ok": len(mine) >= 3 and refused == ["dropped", "extra", "moved", "side"] and ignored,
            "compared": ok["events_compared"], "refused": refused, "other_pattern_ignored": ignored}


SECTIONS = {"blocks": blocks, "bstress": bstress, "p14gen": p14gen, "p14events": p14events}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: combined_rebaseline_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

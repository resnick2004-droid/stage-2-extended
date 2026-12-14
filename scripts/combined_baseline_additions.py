"""Q-297b fix round 1, B-1 (the red team's build review; the lead's step 1): **the light count** of the offers the
combined family's news rule admits that each registered baseline's table lacks, on the search years only. Light: the
vendored A1 and A3 caches through `search_cut` (every row past 2023-12-29 dropped as it is read), the registered
constants and the rule's calendar; **no bar is read**, no outcome column is read, nothing is written but `--out`.

    python scripts/combined_baseline_additions.py --out <file.jsonl>
    python scripts/combined_baseline_additions.py --fomc-p14 --out <file.jsonl>   # heavy, under run.lock (the bars)

**What the registered tables exclude** (their generators' own text and code):
- **P-14** (`a3_brk30`, cell `a3_brk30_cb20`): A1's events (`atlas_walk.walk_days` finds events only on day kinds `n`
  and `b`: FOMC days, kind `o`, and early closes, kind `e`, have none), and `atlas_a3.cell_trades` drops a BLS day's
  events before 07:30 CT (`CUT`). Its hours are the rung rule's (`decision_ct` in `rung`).
- **P-15** (`rc_s100_all`) and **P-16** (`rc_s150_all`): the coin at the registered offered marks on A1's walked days
  (`n`, `b`), a BLS day's marks before 07:30 CT dropped; P-16 also every BLS-day entry before 07:35 CT (D-533).
**What the rule admits** (`combined_news.NewsRule`, mode `hold`): FOMC days traded, no BLS cut, no entry inside a
window of its calendar or the closed window (`registered_removals`' test at the baseline's latency). Early closes stay
out for designs and baselines alike (the void calendar), so they are not additions.

**The count, per baseline:**
- `bls_precut`: on BLS days, the offers before the registered cut that the rule admits -- P-14 from A1's cached events
  (with how many of those minutes A3's cached rung walk holds: `bls_precut_walked`), P-15 and P-16 from the marks;
- `fomc_days`: the FOMC days of the search years; `fomc`: the offers on them the rule admits -- the marks for P-15
  and P-16; for P-14 **not countable without the bars** (A1 found no events there: `fomc_events_in_cache` is the check),
  so `fomc` is null and `fomc_needs_bars` true.
A mark's or an event's fill bar is taken as present (the count is an upper bound by the days' missing bars).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TASK = "Q-297b"
P14_LATENCY = 5


def admitted(rule, day: str, live: int, stamp: int) -> bool:
    """The rule admits an order going live at `live` filled on the bar stamped `stamp` (`registered_removals`' test)."""
    return not any(w.contains(live) or w.contains(stamp) or live < int(w.first) <= stamp for w in rule.day_windows(day))


def mark_counts(rule, days: dict[str, str], marks: list[int], *, cut: int, clear: int | None) -> dict:
    """P-15's and P-16's additions from the marks (latency 0: live at the mark, filled on the bar stamped at it)."""
    bls = fomc = 0
    for d, kind in days.items():
        if kind == "o":
            fomc += sum(admitted(rule, d, m, m) for m in marks)
        elif kind == "b":
            dropped = [m for m in marks if m < cut or (clear is not None and m < clear)]
            bls += sum(admitted(rule, d, m, m) for m in dropped)
    return {"bls_precut": int(bls), "fomc": int(fomc), "fomc_needs_bars": False}


def count(rule) -> list[dict]:
    from extended import h4_audit as HA
    from extended import h4_coin_source as CS
    from extended import search_cut as SC
    from scripts import h4_rebaseline as H4R

    vroot = H4R._setup_vendor()
    import a3_brk30 as B
    import atlas_a3 as A
    import atlas_cells as ac
    import rc_screen as RS

    SC.authorise(purpose="h4_search_years", declaration="E-287",
                 what="Q-297b B-1's light count: A1's and A3's caches through search_cut (no bars)", bars=False,
                 root=vroot)
    with SC.cut(root=vroot) as log:
        L = RS.inputs()["L"]
        probs = log.problems()
    if probs:
        raise SystemExit(f"REFUSED (search_cut): {probs}")
    days_df = L["days"]
    days = dict(zip(days_df["date"].astype(str), days_df["day_kind"].astype(str)))
    if max(days) > str(SC.LAST_DAY):
        raise SystemExit("REFUSED: a day past the search years")
    reg = SC.load_constants(ROOT / HA.H4_REG_CONSTANTS_REL, expected_sha256=HA.H4_REG_CONSTANTS_SHA256)
    fomc_days = sorted(d for d, k in days.items() if k == "o")
    bls_days = sorted(d for d, k in days.items() if k == "b")
    common = {"fomc_days": len(fomc_days), "bls_days": len(bls_days),
              "early_close_days": sum(k == "e" for k in days.values()), "days": len(days)}

    # P-14: A1's cached events of its pattern, at the rung's hours, inside its span
    cfg = L["cfg"]
    ev = L["events"]
    ev = ev[ev["pattern"].astype(int) == int(B.pattern_id(cfg))][["date", "slot", "side"]].drop_duplicates()
    ev = ev.assign(date=ev["date"].astype(str))
    ev = ev[[ac.hour_label(int(s)) in L["rung"] for s in ev["slot"]]]
    kinds = ev["date"].map(days)
    pre = ev[(kinds == "b") & (ev["slot"].astype(int) < int(A.CUT))]
    keep = [admitted(rule, d, int(s) + P14_LATENCY, int(s) + P14_LATENCY) for d, s in zip(pre["date"], pre["slot"])]
    pre_ok = pre[keep]
    wk = L["walks"]
    wk = wk[wk["delay"].astype(int) == int(ac.DELAY)][["date", "slot", "side"]].assign(date=lambda x: x["date"].astype(str))
    walked = pre_ok.merge(wk, on=["date", "slot", "side"], how="inner")
    p14 = {"baseline": "p14", **common, "bls_precut": int(len(pre_ok)), "bls_precut_walked": int(len(walked)),
           "fomc": None, "fomc_needs_bars": True, "fomc_events_in_cache": int((kinds == "o").sum())}

    out = [p14]
    for name, clear in (("p15", None), ("p16", int(CS.RELEASE_CLEAR_SLOT))):
        marks = sorted(int(m) for m in reg[name]["offered_marks"])
        out.append({"baseline": name, **common, "marks": len(marks),
                    **mark_counts(rule, days, marks, cut=int(CS.BLS_CUT_SLOT), clear=clear)})
    return out


def fomc_p14(rule) -> dict:
    """**Heavy** (`--fomc-p14`, under `run.lock`): P-14's FOMC-day events the rule admits, which A1's cache does not
    hold -- A1's own event code (`atlas_core.a_events`, A1's parameters, the prior-range state) on the search years'
    bars through `search_cut`, its pattern, the rung's hours, at P-14's latency. Counts only."""
    from extended import combined_additions as CA
    from extended import search_cut as SC
    from scripts import h4_rebaseline as H4R

    vroot = H4R._setup_vendor()
    import a3_brk30 as B
    import atlas_a3 as A
    import atlas_cells as ac
    import rc_screen as RS

    from propedge.outcomes import atlas_core as AC
    from propedge.research import atlas_walk as AW

    SC.authorise(purpose="h4_search_years", declaration="E-287",
                 what="Q-297b B-1's count of P-14's FOMC-day events (A1's event code on the search years' bars)",
                 bars=True, root=vroot)
    with SC.cut(root=vroot) as log:
        L = RS.inputs()["L"]
        kinds = {str(d): str(k) for d, k in zip(L["days"]["date"], L["days"]["day_kind"])}
        days = sorted(kinds)
        arrays = A.bar_arrays(L["cfg"], days)
        q = AW.params(AW.config("A1"))
        P = {"patterns": q["patterns"], "first_slot": q["first_slot"], "last_slot": q["last_slot"]}
        pri = CA.prior_ranges(days, arrays, kinds, rth_range=AC.a_rth_range, rth_open=int(AW.RTH_OPEN),
                              c_flat=int(AW.C_FLAT))
        fomc = [d for d in days if kinds[d] == "o"]
        ev = CA.a1_events(fomc, arrays, P, pri, AC.a_events)
        probs = log.problems()
    if probs:
        raise SystemExit(f"REFUSED (search_cut): {probs}")
    ev = ev[ev["pattern"].astype(int) == int(B.pattern_id(L["cfg"]))][["date", "slot", "side"]].drop_duplicates()
    ev = ev[[ac.hour_label(int(s)) in L["rung"] for s in ev["slot"]]]
    keep = [admitted(rule, d, int(s) + P14_LATENCY, int(s) + P14_LATENCY) for d, s in zip(ev["date"], ev["slot"])]
    return {"baseline": "p14", "part": "fomc", "fomc_days": len(fomc), "fomc_events": int(len(ev)),
            "fomc": int(sum(keep))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True, help="the JSON-lines file (outside every results/ folder)")
    ap.add_argument("--fomc-p14", action="store_true", help="heavy, under run.lock: P-14's FOMC-day events (the bars)")
    a = ap.parse_args(argv)
    if "results" in Path(a.out).resolve().parts:
        ap.error("--out is outside every results/ folder")
    from extended import combined_news as CN

    rule = CN.NewsRule.load(CN.HOLD)
    rows = [fomc_p14(rule)] if a.fomc_p14 else count(rule)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    for r in rows:
        print(json.dumps(r, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

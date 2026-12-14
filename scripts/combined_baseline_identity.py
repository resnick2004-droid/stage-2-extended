"""Q-297b part 3b: the baselines' bundles under the combined family's news rule, checked on the real search years
(the lead's clean run; **heavy**: it reads the search years' bars through `search_cut`, under `run.lock`, one BLAS
thread). Writes nothing; prints one JSON line a baseline and a last summary line; exit 0 only when every check holds.

    python scripts/run_clean.py --name q297-baseline-identity --new --task Q-297b --hours 2 --mem-gb 3 \\
        -- python scripts/combined_baseline_identity.py [--baselines p14 p15 p16 naive_coin]

For each registered baseline (P-14, P-15, P-16):
1. **the house's calendar** (`h4_rebaseline.build_bundle(name)`, `news_rule` None): the build's own I-1 -- the raw
   table's search-year sub-hash against the registered constants (`search_cut.verify_subhash`, refusing) -- and its
   kept table's sub-hash printed beside H4's;
2. **under the rule** (`news_rule=NewsRule.load("hold")`, then `"flatten"`): `combined_news.check_rule_bundle` -- the
   house's rows less the rule's removals plus exactly the admitted additions (B-1: the offers the registered calendar
   excluded, by the registered generator, `combined_additions`, whose in-build identity reproduces the BLS days'
   registered rows), every house row's facts the house's, the limits cut only under the flatten stress -- and the
   blocks one to one with the facts; the additions reported by day kind.
For the naive coin under each mode: no entry (its order's live minute or its fill bar) inside any window of the rule.
Counts only (rows, removals, limits cut): never a price, never an outcome.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _blocks_match(bundle) -> bool:
    per: dict[int, int] = {}
    for di, _j in bundle.facts:
        per[di] = per.get(di, 0) + 1
    return sum(per.values()) == len(bundle.trades)


def check_registered(name: str, rules: dict) -> dict:
    from extended import combined_news as CN
    from scripts import h4_rebaseline as H4R

    t0 = time.perf_counter()
    house = H4R.build_bundle(name)                      # I-1 inside: refuses unless the registered sub-hash holds
    out = {"baseline": name, "house_rows": len(house.trades), "raw_sha256": house.trades_sha256,
           "kept_sha256": house.meta.get("kept_trades_sha256"), "modes": {}}
    for mode, rule in rules.items():
        b = H4R.build_rule_bundle(name, news_rule=rule)
        add = b.rule_additions
        probs = CN.check_rule_bundle((house.trades, house.facts), (b.trades, b.facts), rule, house.dates,
                                     latency=H4R.BASELINE_LATENCY[name], additions=add,
                                     dropped=b.meta.get("dropped_sigma_rows", ()))
        if b.trades_sha256 != house.trades_sha256:
            probs.append("the raw table's sub-hash moved under the rule")
        if not _blocks_match(b):
            probs.append("the facts are not one to one with the kept rows")
        if add is None:
            probs.append("no additions were generated (B-1)")
        ident = dict(b.meta.get("rule_identity") or {})
        if ident.get("problems"):
            probs.append(f"the generator's identity: {ident['problems']}")
        kinds = {} if add is None or not len(add) else add["day_kind"].astype(str).value_counts().to_dict()
        out["modes"][mode] = {"rows": len(b.trades), "removed": b.meta["rule_removed"],
                              "limits_cut": b.meta["rule_limits_cut"], "added": b.meta.get("rule_added"),
                              "added_removed": b.meta.get("rule_added_removed"),
                              "generated_by_kind": {str(k): int(v) for k, v in kinds.items()},
                              "identity_rows_compared": ident.get("rows_compared"), "problems": probs}
    out["seconds"] = round(time.perf_counter() - t0, 1)
    out["ok"] = all(not m["problems"] for m in out["modes"].values())
    return out


def check_coin(rules: dict) -> dict:
    from scripts import h4_rebaseline as H4R

    t0 = time.perf_counter()
    out = {"baseline": "naive_coin", "modes": {}}
    lat = int(H4R.BASELINE_LATENCY["naive_coin"])
    for mode, rule in rules.items():
        b = H4R.build_rule_bundle("naive_coin", news_rule=rule)
        t = b.trades
        inside = 0
        for p in range(len(t)):
            d = str(t["date"].iloc[p])[:10]
            live = int(t["decision_slot_minutes"].iloc[p]) + lat
            stamp = int(round(float(t["entry_t"].iloc[p]))) - 1
            inside += any(w.contains(live) or w.contains(stamp) for w in rule.day_windows(d))
        out["modes"][mode] = {"rows": len(t), "inside": int(inside),
                              "problems": [] if inside == 0 else [f"{inside} entries inside a window"]}
    out["seconds"] = round(time.perf_counter() - t0, 1)
    out["ok"] = all(not m["problems"] for m in out["modes"].values())
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--baselines", nargs="+", default=["p14", "p15", "p16", "naive_coin"],
                    choices=["p14", "p15", "p16", "naive_coin"])
    a = ap.parse_args(argv)
    from extended import combined_news as CN

    rules = {m: CN.NewsRule.load(m) for m in CN.MODES}
    oks = []
    for name in a.baselines:
        r = check_coin(rules) if name == "naive_coin" else check_registered(name, rules)
        print(json.dumps(r, sort_keys=True, default=str), flush=True)
        oks.append(bool(r["ok"]))
    print(json.dumps({"stage": "summary", "ok": all(oks), "baselines": a.baselines}), flush=True)
    return 0 if all(oks) else 1


if __name__ == "__main__":
    sys.exit(main())

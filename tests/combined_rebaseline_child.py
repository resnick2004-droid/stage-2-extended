"""The child process of `tests/test_combined_rebaseline.py` (Q-297b part 3b): the vendored block builder on the rule's
rows, and the baselines' flatten stress on the reading call's toy world (`tests/survey_reading_child.py`'s). The
vendored tree on its path, never the bar store. Prints one JSON line last.

    python tests/combined_rebaseline_child.py blocks    # score_fv3_grid.gate_blocks on the house's and the rule's rows
    python tests/combined_rebaseline_child.py bstress   # a toy baseline's arm under the flatten stress, and its refusals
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
    rk, rf, rb, rs = H4R.registered_parts(t, list(F.DAYS), F.arrays(), list(raw), news_rule=rule, **kw)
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


SECTIONS = {"blocks": blocks, "bstress": bstress}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: combined_rebaseline_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

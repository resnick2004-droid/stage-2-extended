"""The separate replay of the Lucid finalists against prop-fastlane's own trades, 2020-2023 (stage 6's preparation).

    python scripts/replay_check.py run [--step 40]     everything: takes the run lock, makes the export, compares, plants
                                                       every fault, ties D17 and the switch to the vendored classes, frees the lock
    python scripts/replay_check.py compare FOLDER      the comparison alone, on an export that exists (under the lock)

The export and the report hold what licensed prices made, so both stay under %LOCALAPPDATA%/stage2-extended-runs and are
never committed; what is printed is counts. Exit 0: no difference, and every fault was found; 1: one of the two fails.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extended import RUNS_DIR, use_vendored_stage2  # noqa: E402

use_vendored_stage2()
import numpy as np  # noqa: E402

from extended import replay_compare as C, replay_sim as S  # noqa: E402

FINALISTS = ROOT / "config" / "replay_finalists_lucid_v1.json"
OTHER = Path(os.environ.get("LOCALAPPDATA", "")) / "prop-fastlane-wt" / "two-step"
JOB = "replay-check"


def lf(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_sources(other: Path) -> list[str]:
    """The finalists file against the files it was made from: their hashes, and every rule value read again."""
    import yaml

    f = json.loads(FINALISTS.read_text(encoding="utf-8"))
    bad = [f"{x['file']} is not the file named in {FINALISTS.name}" for x in (f["source"]["finalists"], f["source"]["rules"], f["source"]["sheets"])
           if not (other / x["file"]).is_file() or lf(other / x["file"]) != x["sha256_lf"]]
    table = yaml.safe_load((other / f["source"]["rules"]["file"]).read_text(encoding="utf-8"))
    for name, limit in (("plain", False), ("with_daily_limit", True)):
        if json.loads(json.dumps(asdict(S.rules_from_table(table, day_limit=limit)))) != f["rules"][name]:
            bad.append(f"the rule values '{name}' are not the rules file's")
    return bad


def say(*a):
    print(*a, flush=True)


def comparison(folder: Path, faults: bool, each: int) -> dict:
    t0 = time.time()
    plans = C.load_plans(FINALISTS)
    f = json.loads(FINALISTS.read_text(encoding="utf-8"))
    bars = S.read_days()
    table = S.real_table(ROOT, list(plans.values()), bars)
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    out: dict = {"export": {k: meta[k] for k in ("commit", "dirty", "seed", "table")}, "compared": {}, "found": {}}
    if meta["finalists_sha256_lf"] != f["source"]["finalists"]["sha256_lf"] or meta["seed"] != [f["seed"], f["stream"]]:
        raise SystemExit("REFUSED: the export is of other finalists or another seed")
    mine = [s.day for s in table.sessions]
    say(f"day table: {len(mine)} sessions, {len(table.limit) // 2} entries, {time.time() - t0:.0f} s")
    out["sessions equal"] = mine == meta["sessions"]
    if not out["sessions equal"]:
        out["sessions"] = {"only ours": sorted(set(mine) - set(meta["sessions"])), "only theirs": sorted(set(meta["sessions"]) - set(mine))}
        say("the lists of sessions differ:", out["sessions"])
        return out
    kept = {}
    for name, plan in plans.items():
        for ends in ("real", "fair"):
            t0 = time.time()
            _, theirs, coins, starts = C.years_of_export(folder, name, ends)
            ours = {u: S.simulate(table, plan, int(starts[u]), coins[u], ends=ends, books=name in ("D17", "switch") and ends == "real") for u in theirs}
            diffs = {u: C.compare(ours[u], theirs[u]) for u in ours}
            r = C.summary(diffs, ours)
            r["examples"] = [asdict(d) | {"user": u} for u, d in diffs.items() if d is not None][:8]
            out["compared"][f"{name}, {ends}"] = r
            say(f"{name}, {ends} ends: {r['users']} users, {r['trades']} trades, {r['events']} events; {r['users that differ']} users differ ({time.time() - t0:.0f} s)", *(f"\n    {n} x {w}" for w, n in r["first differences by rule"].items()))
            if name in ("D17", "switch") and ends == "real":
                tied = [C.tie(y, plan) for y in ours.values()]
                v = out.setdefault("vendored classes", {})[name] = {"evenings": sum(n for n, _ in tied), "differ": sum(len(b) for _, b in tied), "examples": [x for _, b in tied for x in b][:8],
                                           "terms that differ": [list(map(str, x)) for x in C.terms_beside((plan.then or plan.first)[1])]}
                say(f"{name} through the vendored classes: {v['evenings']} evenings, {v['differ']} differ; terms that differ: {v['terms that differ']}")
            if name in f["plans"]:
                # the account's loss level as the firm has it, to the tick: how much does the workshop's half point matter?
                exact = replace(plan, conduct=replace(plan.conduct, level="tick"))
                fine = {u: S.simulate(table, exact, int(starts[u]), coins[u], ends=ends) for u in ours}
                a, b = (np.array([y[u].cash[-1] for u in ours]) for y in (ours, fine))
                out.setdefault("loss level to the tick", {})[f"{name}, {ends}"] = t = {"users that differ": sum(C.compare(fine[u], theirs[u]) is not None for u in ours), "mean 12-month cash, change in %": round(100 * float((b - a).mean() / a.mean()), 3), "standard error of that, in %": round(100 * float((b - a).std(ddof=1) / len(a) ** 0.5 / a.mean()), 3)}
                say("    with the loss level to the tick in place of the half point:", t)
            if ends == "real":
                kept[name] = ({u: theirs[u] for u in list(theirs)[::max(1, len(theirs) // each)]}, coins, starts)
    if faults:
        for what, x in C.FAULTS.items():
            first = None
            tab = S.real_table(ROOT, [x.change(p) for p in plans.values()], bars) if x.table else table
            for name in x.only or plans:
                users, coins, starts = kept[name]
                for u, y in users.items():
                    try:
                        d = C.compare(S.simulate(tab, x.change(plans[name]), int(starts[u]), coins[u]), y)
                    except ValueError as e:                            # a size over the firm's limit is refused outright
                        first = f"{name}: refused, {e}"
                        break
                    if d is not None:
                        first = f"{name}: {d.field} ({d.rule})"
                        break
                if first:
                    break
            out["found"][what] = first
            say(f"  fault, {what}: {first or 'NOT FOUND'}")
    return out


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    sub = a.add_subparsers(dest="do", required=True)
    for n in ("run", "compare"):
        p = sub.add_parser(n)
        p.add_argument("--no-faults", action="store_true")
        p.add_argument("--each", type=int, default=20, help="users a fault is looked for on")
        p.add_argument("--other", type=Path, default=OTHER)
        if n == "run":
            p.add_argument("--step", type=int, default=1)
        else:
            p.add_argument("folder", type=Path)
    o = a.parse_args(argv)
    bad = check_sources(o.other)
    if bad:
        raise SystemExit("REFUSED: " + "; ".join(bad))
    if o.do == "compare":
        folder = o.folder
        return report(folder, comparison(folder, not o.no_faults, o.each))
    lock = [sys.executable, str(ROOT / "scripts" / "run_lock.py")]
    got = subprocess.run([*lock, "take", "--job", JOB, "--task", "stage-6-part-1", "--holder", ROOT.name, "--hours", "1", "--mem-gb", "3", "--cmd", "scripts/replay_check.py run"])
    if got.returncode:
        return got.returncode
    try:
        subprocess.run([*lock, "set-pid", "--job", JOB, "--pid", str(os.getpid())])
        folder = RUNS_DIR / "replay_check" / dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        folder.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, str(o.other / "research" / "replay_check" / "export_trades.py"), "--out", str(folder), "--step", str(o.step)], check=True, cwd=o.other)
        return report(folder, comparison(folder, not o.no_faults, o.each))
    finally:
        subprocess.run([*lock, "release", "--job", JOB])


def report(folder: Path, out: dict) -> int:
    from extended import git_env
    git_env.scrub()
    at = subprocess.run(["git", "describe", "--always", "--dirty", "--abbrev=12"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    (folder / f"report_{dt.datetime.now():%H%M%S}.json").write_text(json.dumps({"commit": at} | out, indent=1, default=str), encoding="utf-8")
    fine = out["sessions equal"] and not any(r["users that differ"] for r in out["compared"].values()) and not any(v["differ"] for v in out.get("vendored classes", {}).values()) and all(out["found"].values())
    say("RESULT:", "no difference, every fault found" if fine else "NOT CLEAN", f"(commit {at}); report in {folder}")
    return 0 if fine else 1


if __name__ == "__main__":
    raise SystemExit(main())

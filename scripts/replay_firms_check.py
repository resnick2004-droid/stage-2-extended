"""The separate replay of the other seven firms' designs against prop-fastlane's own trades, 2020-2023 (stage 6, part 2).

    python scripts/replay_firms_check.py run --firm Topstep [--step 40]     (or --firm all) the export, then the comparison,
                                                                            each under a run lock of its own (under 30 minutes)
    python scripts/replay_firms_check.py compare FOLDER                     the comparison alone, on an export that exists

Compared: trades, payouts, fees, cash and sessions, with real ends and with fair odds. Then: one planted fault for each
rule, Topstep's accounts through the vendored Topstep classes, and what each firm's words would cost where the workshop
plays them in another meaning. The export and the report hold what licensed prices made: they stay under
%LOCALAPPDATA%/stage2-extended-runs and are never committed. Exit 0: no difference and every fault found; 1: one fails.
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
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extended import RUNS_DIR, use_vendored_stage2  # noqa: E402
import numpy as np  # noqa: E402

from extended import replay_compare as C, replay_firms as F, replay_firms_compare as K, replay_sim as S  # noqa: E402

FINALISTS = ROOT / "config" / "replay_finalists_firms_v1.json"
OTHER = Path(os.environ.get("LOCALAPPDATA", "")) / "prop-fastlane-wt" / "two-step"
TREE = OTHER.parent / "firms-run"
JOB = "replay-firms"
#: the coins of the strict readings' costs, fixed before they were run; the comparison itself uses the study's own coins
COINS, KEY = 20270102, 62
EARLY = 60                                # start days a fault with a day table of its own is looked for on


def lf(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def say(*a):
    print(*a, flush=True)


def check_sources(other: Path, tree: Path) -> list[str]:
    """The finalists file against what it was made from: hashes, seeds, and every rule value read again."""
    import yaml

    f, bad = K.load(FINALISTS), []
    src = other / f["source"]["finalists"]["file"]
    if lf(src) != f["source"]["finalists"]["sha256_lf"]:
        return [f"{src.name} is not the file named in {FINALISTS.name}"]
    theirs = K.load(src)["firms"]
    for firm, x in f["firms"].items():
        y = theirs[firm]
        rules = tree / x["rules_file"]["file"]
        if lf(rules) != x["rules_file"]["sha256_lf"] or x["rules_file"]["sha256_lf"] != y["rules"]["sha256_lf"]:
            bad.append(f"{firm}: the rules file is another one")
        elif json.loads(json.dumps(asdict(F.rules_from_file(yaml.safe_load(rules.read_text(encoding="utf-8")), x["payout_path"])))) != x["rules"]:
            bad.append(f"{firm}: the rule values are not the rules file's")
        if x["seed"] != y["seed"] or list(x["designs"]) != list(y["designs"]):
            bad.append(f"{firm}: other designs or another seed")
    return bad


TABLES: dict = {}                         # a worker's day tables


def _load(tables: dict):
    TABLES.update(tables)


def _cash(job) -> list[float]:
    plan, key, starts, coins, ends = job
    return [F.simulate(TABLES[key], plan, int(s), c, ends=ends).cash[-1] for s, c in zip(starts, coins)]


def strict_costs(firm: str, plans: dict, table, bars, starts, k: int, workers: int) -> dict:
    out, free = {}, K.holidays(ROOT / "config" / "calendar_early_closes.csv")
    tables = {w: K.day_table(ROOT, [x.change(p) for p in plans.values()], bars, shut=free if x.no_holidays else frozenset())
              for w, x in K.STRICT.get(firm, {}).items() if x.table}
    at, all_tables = np.tile(starts, k), {None: table} | tables
    TABLES.update(all_tables)
    pool = ProcessPoolExecutor(workers, initializer=_load, initargs=(all_tables,)) if workers > 1 else None

    def cash(plan, key, coins, ends):
        jobs = [(plan, key, at[i::12], coins[i::12], ends) for i in range(12)]
        got = np.empty(len(at))
        for i, x in enumerate((pool.map if pool else map)(_cash, jobs)):
            got[i::12] = x
        return got
    for name, p in plans.items():
        g = np.random.default_rng(np.random.SeedSequence(COINS, spawn_key=(KEY,)))
        coins = g.random((len(at), p.conduct.days, p.conduct.accounts, 2))
        for ends in ("fair", "real"):
            played = cash(p, None, coins, ends)
            for what, x in {**K.STRICT.get(firm, {}), **K.FOR_ALL}.items():
                if x.has(p):
                    v = out.setdefault(what, {})[f"{name}, {ends}"] = K.cost(played, cash(x.change(p), what if x.table else None, coins, ends))
                    say(f"  strict, {what}, {name}, {ends} ends: {v}")
    if pool:
        pool.shutdown()
    return out


def comparison(folder: Path, faults: bool, each: int, k: int, workers: int = 1) -> dict:
    t0 = time.time()
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    f, firm = K.load(FINALISTS), meta["firm"]
    if meta["finalists_sha256_lf"] != f["source"]["finalists"]["sha256_lf"] or meta["seed"] != f["firms"][firm]["seed"]:
        raise SystemExit("REFUSED: the export is of other finalists or another seed")
    plans = K.plans_of(f, firm)
    bars = S.read_days()
    table = K.day_table(ROOT, list(plans.values()), bars)
    out: dict = {"firm": firm, "export": {x: meta[x] for x in ("commit", "dirty", "practice", "seed", "against the study")}, "compared": {}, "found": {}}
    mine = [s.day for s in table.sessions]
    say(f"{firm}: day table of {len(mine)} sessions, {len(table.limit) // 2} entries, {time.time() - t0:.0f} s")
    out["sessions equal"] = mine == meta["sessions"]
    if not out["sessions equal"]:
        out["sessions"] = {"only ours": sorted(set(mine) - set(meta["sessions"])), "only theirs": sorted(set(meta["sessions"]) - set(mine))}
        say("the lists of sessions differ:", out["sessions"])
        return out
    kept = {}
    for name, plan in plans.items():
        for ends in ("real", "fair"):
            t0, tie = time.time(), firm == "Topstep"
            _, theirs, coins, starts = K.years_of_export(folder, name, ends, plan.conduct.day_end)
            ours = {u: F.simulate(table, plan, int(starts[u]), coins[u], ends=ends, books=tie) for u in theirs}
            diffs = {u: C.compare(K.spelled(ours[u]), theirs[u]) for u in ours}
            r = out["compared"][f"{name}, {ends}"] = C.summary(diffs, ours)
            bad = {u: d for u, d in diffs.items() if d is not None}
            r["examples"] = [asdict(d) | {"user": u, "cash at 12 months, ours and theirs": [float(ours[u].cash[-1]), float(theirs[u].cash[-1])]} for u, d in bad.items()][:8]
            r["of them by rounding at the limit"] = sum(K.by_rounding(F.simulate(table, plan, int(starts[u]), coins[u], ends=ends, books=True), d) for u, d in bad.items())
            say(f"{name}, {ends} ends: {r['users']} users, {r['trades']} trades, {r['events']} events; {r['users that differ']} users differ, {r['of them by rounding at the limit']} of them by rounding at the limit ({time.time() - t0:.0f} s)",
                *(f"\n    {n} x {w}" for w, n in r["first differences by rule"].items()))
            if tie:
                tied = [K.tie_topstep(y, plan) for y in ours.values()]
                v = out.setdefault("vendored classes", {})[f"{name}, {ends}"] = {
                    "evenings": sum(n for n, _ in tied), "differ": sum(len(b) for _, b in tied), "examples": [x for _, b in tied for x in b][:8],
                    "terms that differ": [list(map(str, x)) for x in K.topstep_terms_beside(plan.rules)]}
                say(f"    through the vendored classes: {v['evenings']} evenings, {v['differ']} differ; terms that differ: {v['terms that differ']}")
            if ends == "real":
                kept[name] = theirs, coins, starts
    out["strict"] = strict_costs(firm, plans, table, bars, kept[next(iter(plans))][2], k, workers) if k else {}
    out["no design has it, or it cannot show"] = [w for w, x in K.FAULTS.items() if not any(x.has(p) for p in plans.values())]
    for what, x in K.FAULTS.items() if faults else ():
        who, first = [n for n, p in plans.items() if x.has(p)], {}
        if not who:
            continue
        tab = K.day_table(ROOT, [x.change(p) for p in plans.values()], bars, sessions=EARLY + 252) if x.table else table
        for name in who:
            theirs, coins, starts = kept[name]
            users = [u for u in theirs if not x.table or starts[u] < EARLY]
            some = users[::max(1, len(users) // each)]
            for u in [*some, *(() if x.table else sorted(set(users) - set(some)))]:      # every user, where a few do not show it
                try:
                    d = C.compare(K.spelled(F.simulate(tab, x.change(plans[name]), int(starts[u]), coins[u])), theirs[u])
                except NotImplementedError as e:
                    first[name] = f"refused, {e}"
                    break
                if d is not None:
                    first[name] = f"{d.field} ({d.rule})"
                    break
        out["found"][what] = {n: first.get(n) for n in who}
        say(f"  fault, {what}: {first or 'NOT FOUND'}" + (f"; not in {[n for n in who if n not in first]}" if first and len(first) < len(who) else ""))
    return out


def report(folder: Path, out: dict) -> int:
    from extended import git_env
    git_env.scrub()
    at = subprocess.run(["git", "describe", "--always", "--dirty", "--abbrev=12"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    path = folder / f"report_{dt.datetime.now():%H%M%S}.json"
    path.write_text(json.dumps({"commit": at} | out, indent=1, default=str), encoding="utf-8")
    fine = out["sessions equal"] and not any(r["users that differ"] for r in out["compared"].values()) and not any(
        v["differ"] for v in out.get("vendored classes", {}).values()) and all(any(v.values()) for v in out["found"].values())
    missed = [k for k, v in out["found"].items() if not any(v.values())]
    differ = sum(r["users that differ"] for r in out["compared"].values())
    rounding = sum(r["of them by rounding at the limit"] for r in out["compared"].values())
    say(f"RESULT {out['firm']}:", f"{differ} users differ ({rounding} by rounding at the limit), {len(out['found']) - len(missed)} of {len(out['found'])} faults found", *(f"(no user shows: {missed})" for _ in missed[:1]), "" if fine else "-- NOT CLEAN", f"(commit {at}{', PRACTICE' if out['export']['practice'] else ''}); report {path}")
    return 0 if fine else 1


def locked(what: str, wait: int, do) -> int:
    """`do()` under the run lock; the lock is waited for, never taken from its holder."""
    lock, until = [sys.executable, str(ROOT / "scripts" / "run_lock.py")], time.time() + 60 * wait
    while True:
        got = subprocess.run([*lock, "take", "--job", JOB, "--task", f"stage-6-part-2, {what}", "--holder", ROOT.name, "--hours", "0.5", "--mem-gb", "4",
                              "--cmd", "scripts/replay_firms_check.py run"], capture_output=True, text=True)
        if got.returncode == 0:
            break
        if got.returncode not in (3, 4) or time.time() > until:
            say(got.stdout, got.stderr)
            return got.returncode
        time.sleep(60)
    t0 = time.time()
    try:
        subprocess.run([*lock, "set-pid", "--job", JOB, "--pid", str(os.getpid())], capture_output=True)
        say(f"{dt.datetime.now(dt.timezone.utc):%H:%M:%S} UTC lock taken: {what}")
        return do()
    finally:
        subprocess.run([*lock, "release", "--job", JOB], capture_output=True)
        say(f"{dt.datetime.now(dt.timezone.utc):%H:%M:%S} UTC lock released: {what}, held {(time.time() - t0) / 60:.1f} minutes")


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    sub = a.add_subparsers(dest="do", required=True)
    for n in ("run", "compare"):
        p = sub.add_parser(n)
        p.add_argument("--no-faults", action="store_true")
        p.add_argument("--each", type=int, default=20, help="users a fault is first looked for on")
        p.add_argument("--coins", type=int, default=3, help="coins a start day for the strict readings; 0: none")
        p.add_argument("--workers", type=int, default=3, help="processes for the strict readings")
        p.add_argument("--other", type=Path, default=OTHER)
        p.add_argument("--tree", type=Path, default=TREE)
        p.add_argument("--wait", type=int, default=0, help="minutes to wait for the lock")
        if n == "run":
            p.add_argument("--firm", required=True)
            p.add_argument("--step", type=int, default=1)
            p.add_argument("--practice", action="store_true")
        else:
            p.add_argument("folder", type=Path)
    o = a.parse_args(argv)
    use_vendored_stage2()
    bad = check_sources(o.other, o.tree)
    if bad:
        raise SystemExit("REFUSED: " + "; ".join(bad))
    compare = lambda folder: locked(f"compare {folder.name}", o.wait, lambda: report(folder, comparison(folder, not o.no_faults, o.each, o.coins, o.workers)))  # noqa: E731
    if o.do == "compare":
        return compare(o.folder)
    firms, worst = list(K.load(FINALISTS)["firms"]), 0
    for firm in firms if o.firm == "all" else [o.firm]:
        folder = RUNS_DIR / "replay_check" / f"{firm.replace(' ', '_').lower()}_{dt.datetime.now():%Y%m%d_%H%M%S}"
        folder.parent.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, str(o.other / "research" / "replay_check" / "export_firms.py"), "--firm", firm, "--out", str(folder), "--step", str(o.step), "--tree", str(o.tree)]
        done = locked(f"export {firm}", o.wait, lambda: subprocess.run(cmd + ["--practice"] * o.practice, cwd=o.other).returncode)
        time.sleep(0 if done else 75)                                  # whoever waits for the lock may have it between two holds
        worst = max(worst, done or compare(folder))
        time.sleep(75 if firm != firms[-1] and o.firm == "all" else 0)
    return worst


if __name__ == "__main__":
    raise SystemExit(main())

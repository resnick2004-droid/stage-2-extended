"""Q-306 C0 and C (E-422 (5)): the state solve's four tables -- A14 {off, elected} x the dial {1, 2} -- each by Stage 2's
rent fixed point (`state_policy_dp.solve_rent` on `extended/state_solve.py`'s tables) and the tie-broken export at
lambda*. HEAVY: Stage 2's full state space. **Run by the lead only, under `run.lock`, from a clean checkout**, after
`scripts/state_solve_inputs.py` has written the input file and its sha256 is in the config.

    python scripts/run_clean.py <name> -- python scripts/state_solve.py --probe      # C0: one exact cell, A14 off, setting 1
    python scripts/run_clean.py <name> -- python scripts/state_solve.py              # C: the four tables
    python scripts/run_clean.py <name> -- python scripts/state_solve.py --config config/state_solve_v1b.yaml \
        --results-dir results/state_solve_v1b                                        # Q-306f: the two A14=off tables

Q-306f: `config/state_solve_v1b.yaml` (v1 with `export.absorbing_no_trade: best_action` and `a14: ["off"]`) exports
each absorbing no-trade band as the DP's best non-skip action (`state_solve.absorbing_project`); its dp rows carry the
rule's counts (`absorbing_*`: the bands replaced, kept for want of a legal action, only partly absorbing; the value
given up against the day-0 no-trade value and against each state's own best action, each as losses and gains -- its
largest and its visited-mass-weighted mean; the Combine's states worth less than abandon) and the manifest names the
config it ran (repository-relative, else its name), the rule, the ruling (E-444) and the counts per table. Without the
key every output is as before.

**Refusals, before anything is solved:** an input file whose sha256 differs from the config's `inputs.sha256` (a
blank one included); a manifest that fails verification or whose span reaches 2024-01-02; any input not meeting
`state_solve_inputs.load_inputs`. Per table, the zero-edge oracles on this model (fees and costs off) run first and a
failed one refuses the run.

**C0** (`--probe`) solves one exact cell (no tie-break) at a rent of the config's start at the full state space and
prints the seconds and this process's peak memory -- the note's section 3 measurement; it writes nothing.

**C** writes, with sidecar manifests (`extended.results.write_result`): `results/state_solve.csv` -- sections `oracle`,
`rent_round`, `dp` (one row a table: lambda*, the exported table's rate, the cycle's cash and slot-days, purchases per
21 sessions, the funded balance cap's visitation, the seconds and the peak memory), `readout` (the five choices per
state band, `state_solve.readout`), `comparison` (the model's forward pass of the four S2 archetypes, "close it" and the
elig / lock controls at the table's lambda*, `state_solve.comparisons`); and `results/state_solve_policies.json`, the
four exported policies (its sha256 in the CSV's manifest). Where a table's funded visitation at the balance cap is not
below `funded.cap_visitation_line`, that table is solved again with the cap at `funded.balance_cap_fallback` and both
are recorded. It reads no outcome: no bar, no walk, no direction. Nothing draws randomness.

**The convergence checks** (the note's 2.1; E-427): one table each, A14 off at the first dial setting, beside the
matching main table solved afresh the same way (oracles, `solve_rent`, the tie-broken export):

    python scripts/run_clean.py <name> -- python scripts/state_solve.py --check grid25   # the $25 grid (grid.check_step)
    python scripts/run_clean.py <name> -- python scripts/state_solve.py --check k12      # K = rungs.check_K rungs

Each writes its own result (`results/state_solve_check_grid25.csv`, `results/state_solve_check_k12.csv`, with a
manifest): the oracles and rent rounds of both tables and one `check` row a phase (Combine, funded) -- the share of the
main table's visited mass at whose states the check table's day-0 policy takes the same action
(`state_solve.policy_agreement`), the line `grid.check_agree_share`, held or not -- and an `all` row. `k12` reads its rungs
from `inputs.check_k12_file` (written by `scripts/state_solve_inputs.py --k12`), refused unless its sha256 is
`inputs.check_k12_sha256`.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from extended import state_solve as SS  # noqa: E402
from extended import state_solve_inputs as SI  # noqa: E402

SCRIPT = "scripts/state_solve.py"
TASK = "Q-306"
RESULT = "state_solve"
CHECK_RESULT = {"grid25": "state_solve_check_grid25", "k12": "state_solve_check_k12"}


def peak_bytes() -> int | None:
    """This process's peak private commit (Windows `GetProcessMemoryInfo`), else None."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        fn = ctypes.windll.psapi.GetProcessMemoryInfo
        fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
        m = PMC()
        m.cb = ctypes.sizeof(PMC)
        return int(m.PeakPagefileUsage) if fn(k32.GetCurrentProcess(), ctypes.byref(m), m.cb) else None
    except Exception:                                  # noqa: BLE001 -- a measurement, never a failure
        return None


def checked_input(cfg: dict, file_key: str = "file", sha_key: str = "sha256") -> Path:
    """The input file (`inputs.<file_key>`), refused unless its sha256 is the config's `inputs.<sha_key>` and its
    manifest verifies and spans the search years."""
    from extended.results import verify_result

    path = ROOT / cfg["inputs"][file_key]
    want = str(cfg["inputs"].get(sha_key) or "")
    if not path.is_file():
        raise SystemExit(f"REFUSED: {path} does not exist (scripts/state_solve_inputs.py writes it)")
    got = SI.sha256_file(path)
    if not want or got != want:
        raise SystemExit(f"REFUSED: {path.name} hashes {got}; the config names {want or '(blank)'}")
    ok, msg = verify_result(path)
    if not ok:
        raise SystemExit(f"REFUSED: {path.name}: {msg}")
    SI.check_manifest_span(path)
    return path


def table_problem(cfg: dict, path: Path, a14: str, setting: int, *, float32: bool | None = None,
                  sha_key: str = "sha256", K: int | None = None, suffix: str = ""):
    from propedge.campaign.payout_method import rules_for_method

    from extended import dll_election as DE

    rules = rules_for_method("aeropay")
    dll = None
    if a14 == "elected":
        e = DE.election_terms(rules)
        rules, dll = DE.elected_rules(rules, e), float(e.dll)
    elif a14 != "off":
        raise SystemExit(f"REFUSED: A14 is 'off' or 'elected', got {a14!r}")
    spec = SS.spec_from_inputs(SI.load_inputs(path, setting, cfg, expected_sha256=cfg["inputs"][sha_key]), cfg)
    want = int(cfg["rungs"]["K"]) if K is None else int(K)
    if spec.K != want:
        raise SystemExit(f"REFUSED: {path.name} carries {spec.K} rungs for setting {setting}; this table needs {want}")
    return SS.problem(cfg, rules, spec, dll=dll, float32=float32, name=f"a14_{a14}_set{setting}{suffix}")


def cap_visitation(f, ff) -> float:
    """The funded chain's visitation share at the balance cap (the note's 3: under 1e-4, or the fallback cap)."""
    vis = ff["visitation"].sum(axis=1)
    tot = float(vis.sum())
    return float(vis[f.B >= f.cap - SS.EPS].sum() / tot) if tot > 0 else 0.0


def config_rel(path: str | Path) -> str:
    """A path as the manifest names it: relative to the repository where it lies inside it (the default
    `config/state_solve_v1.yaml` exactly as before), else by its name only -- no absolute local path enters a manifest
    (m-22)."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.name


def solve_table(cfg: dict, prob, *, comparisons: bool, config_name: str = SS.CONFIG_REL
                ) -> tuple[list[dict], dict, str]:
    rows: list[dict] = []
    orows, ok = SS.oracles(prob)
    rows += [{**r, "table": prob.name} for r in orows]
    if not ok:
        raise SystemExit(f"REFUSED: an oracle failed for {prob.name}: {orows}")
    t0 = time.time()
    lam, objs, rounds = SS.solve_rent(prob)
    f, fsol, ff, c, csol, cf = objs
    cash, days, rate = SS.dp.cycle_rate(prob.rules, ff, cf)
    pid = f"state_solve_{prob.name}"
    pol, info, payload, sha = SS.export(prob, objs, pid, description=f"Q-306 state solve {prob.name} at lambda* "
                                                                     f"{lam:.6f} ({config_name})")
    cv = cap_visitation(f, ff)
    cc = cfg["comparisons"]
    dp_row = {**SS.dp.row_of("dp", 0.0, lam, "dp", prob.rules, fsol, ff, csol, cf), "table": prob.name,
              "rent_rate": rate, "cycle_cash": cash, "cycle_slot_days": days,
              "rent_rounds": sum(not r["tie_break"] for r in rounds),
              "rent_converged_by": rounds[-1].get("converged_by"), "combine_p_abandon": cf.get("p_abandon", 0.0),
              "xfa_payouts_half": ff.get("payouts_half"), "xfa_payouts_max": ff.get("payouts_max"),
              "funded_balance_cap": float(f.cap), "cap_visitation": cv, "policy_id": pid, "policy_sha256": sha,
              "no_trade_bands": len(info["idle_bands"]), "conduct_flags": "; ".join(pol.conduct_flags()),
              **SS.purchases_per(days, int(cc["sessions_window"]), int(cc["accounts"])),
              **SS.absorbing_columns(info)}                     # Q-306f: none without the export rule
    rows += [{"section": "rent_round", "table": prob.name, **r} for r in rounds]
    rows += [{**r, "table": prob.name} for r in SS.readout(prob, objs)]
    del objs, f, fsol, c, csol
    if comparisons:
        rows += [{**r, "table": prob.name} for r in SS.comparisons(prob, lam)]
    dp_row.update({"seconds": time.time() - t0, "peak_private_bytes": peak_bytes()})
    rows.append(dp_row)
    return rows, json.loads(payload), sha


def refuse_existing(target: Path, name: str, extra: tuple[str, ...] = ()) -> None:
    """A result already written there is refused before anything is solved (never overwritten)."""
    from extended.results import ResultExists, manifest_path_for

    for f in (target / f"{name}.csv", manifest_path_for(target / f"{name}.csv"), *(target / e for e in extra)):
        if f.exists():
            raise ResultExists(f"REFUSED: {f} exists; a result file is never overwritten (DIRECTIVE Part 1)")


def run_check(cfg: dict, a, path: Path) -> int:
    """One convergence check (module docstring): the main table (A14 off, the first dial setting) and the check table,
    each by the oracles, `solve_rent` and the tie-broken export; the day-0 policies' agreement on the main table's
    visited mass against `grid.check_agree_share`."""
    from extended.results import RESULTS_DIR, write_result

    name = CHECK_RESULT[a.check]
    target = Path(a.results_dir) if a.results_dir else RESULTS_DIR
    refuse_existing(target, name)
    a14, setting = "off", int(cfg["dial_settings"][0])
    main_prob = table_problem(cfg, path, a14, setting)
    if a.check == "grid25":
        cfg2 = copy.deepcopy(cfg)
        cfg2["grid"]["step"] = float(cfg["grid"]["check_step"])
        check_prob = table_problem(cfg2, path, a14, setting, suffix="_grid25")
        check_inputs = cfg["inputs"]["sha256"]
    else:
        kpath = checked_input(cfg, "check_k12_file", "check_k12_sha256")
        check_prob = table_problem(cfg, kpath, a14, setting, sha_key="check_k12_sha256", K=int(cfg["rungs"]["check_K"]),
                                   suffix="_k12")
        check_inputs = cfg["inputs"]["check_k12_sha256"]
    rows: list[dict] = []
    got: dict[str, dict] = {}
    view = None
    for tag, prob in (("main", main_prob), ("check", check_prob)):
        orows, ok = SS.oracles(prob)
        rows += [{**r, "table": prob.name, "role": tag} for r in orows]
        if not ok:
            raise SystemExit(f"REFUSED: an oracle failed for {prob.name}: {orows}")
        t0 = time.time()
        lam, objs, rounds = SS.solve_rent(prob)
        _, _, _, sha = SS.export(prob, objs, f"state_solve_{prob.name}")
        rows += [{"section": "rent_round", "table": prob.name, "role": tag, **r} for r in rounds]
        got[tag] = {"table": prob.name, "lambda_star": lam, "policy_sha256": sha, "seconds": time.time() - t0,
                    "states_combine": int(objs[3].nS), "states_funded": int(objs[0].nS)}
        if tag == "main":
            view = SS.policy_view(objs)                         # kept light: the main table's objects are freed
        else:
            agree = SS.policy_agreement(view, objs)
        del objs
    line = float(cfg["grid"]["check_agree_share"])
    base = {"section": "check", "check": a.check, "line": line,
            **{f"{k}_{t}": v for t in ("main", "check") for k, v in got[t].items()}}
    held_all = True
    for phase, r in agree.items():
        held = bool(r["agree_share"] >= line)
        held_all &= held
        rows.append({**base, "phase": phase, **r, "held": held})
    rows.append({**base, "phase": "all", "held": held_all, "peak_private_bytes": peak_bytes()})
    write_result(pd.DataFrame(rows), name, script=SCRIPT, seed=None, require_seed=False, results_dir=a.results_dir,
                 parameters={"task": TASK, "decision": "E-427", "config": SS.CONFIG_REL,
                             "config_sha256": SI.sha256_file(a.config), "check": a.check,
                             "inputs_sha256": cfg["inputs"]["sha256"], "check_inputs_sha256": check_inputs,
                             "line": line, "held": held_all, "a14": a14, "dial_setting": setting},
                 description=f"Q-306 convergence check {a.check}: the main table (A14 off, setting {setting}) and the "
                             "check table, each by Stage 2's rent fixed point; the day-0 policies' agreement on the "
                             "main table's visited mass; no outcome read")
    print(f"written: {name}.csv (held {held_all})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", default=str(ROOT / SS.CONFIG_REL))
    ap.add_argument("--probe", action="store_true", help="C0: one exact cell's seconds and peak memory; writes nothing")
    ap.add_argument("--no-float32", action="store_true", help="the probe's second arm: float64 weights")
    ap.add_argument("--no-comparisons", action="store_true")
    ap.add_argument("--check", choices=sorted(CHECK_RESULT), default=None,
                    help="a convergence check (one table, A14 off, the first dial setting) instead of C")
    ap.add_argument("--results-dir", default=None)
    a = ap.parse_args(argv)
    cfg = SS.config(a.config)
    path = checked_input(cfg)                                   # refused before anything is solved
    if a.probe:
        prob = table_problem(cfg, path, "off", int(cfg["dial_settings"][0]), float32=not a.no_float32)
        t0 = time.time()
        f, fsol, ff, c, csol, cf = SS.run_cell(prob, float(cfg["rent_fixed_point"]["start"]), tie_break=False)
        print(json.dumps({"probe": prob.name, "float32": prob.ov.float32, "seconds": time.time() - t0,
                          "peak_private_bytes": peak_bytes(), "combine_states": int(c.nS), "funded_states": int(f.nS),
                          "combine_actions": len(c.actions), "funded_actions": len(f.actions),
                          "rungs": prob.spec.K, "compact_bytes_combine": c.compact_bytes(),
                          "compact_bytes_funded": f.compact_bytes()}))
        return 0
    if a.check:
        return run_check(cfg, a, path)
    from extended.results import RESULTS_DIR

    refuse_existing(Path(a.results_dir) if a.results_dir else RESULTS_DIR, RESULT, (f"{RESULT}_policies.json",))
    cname = config_rel(a.config)
    rows, pols, shas = [], {}, {}
    for a14 in cfg["a14"]:
        for setting in cfg["dial_settings"]:
            prob = table_problem(cfg, path, str(a14), int(setting))
            r, pol, sha = solve_table(cfg, prob, comparisons=not a.no_comparisons, config_name=cname)
            rows += r
            pols.update(pol)
            dp_row = r[-1]
            if dp_row["cap_visitation"] >= float(cfg["funded"]["cap_visitation_line"]):
                fb = replace(prob, funded_kw={**prob.funded_kw, "balance_cap": float(cfg["funded"]["balance_cap_fallback"])},
                                name=prob.name + "_cap_fallback")
                r2, pol2, _ = solve_table(cfg, fb, comparisons=False, config_name=cname)
                rows += r2
                pols.update(pol2)
    payload = json.dumps(pols, indent=1).replace("\r\n", "\n")
    import hashlib

    from extended.results import RESULTS_DIR, write_result

    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    out_dir = Path(a.results_dir) if a.results_dir else RESULTS_DIR
    params = {"task": TASK, "decision": "E-422", "config": cname,
              "config_sha256": SI.sha256_file(a.config), "inputs_sha256": cfg["inputs"]["sha256"],
              "policies_json": f"{config_rel(out_dir)}/{RESULT}_policies.json", "policies_sha256": sha,
              "tables": [p for p in pols]}
    rule = (cfg.get("export") or {}).get("absorbing_no_trade")
    if rule is not None:                                        # Q-306f: the export rule and its counts per table
        params["decision"] = f"E-422; {SS.ABSORBING_DECISION}"   # m-22: the lead's ruling the rule runs under
        if (cfg.get("export") or {}).get("kept_no_legal") is not None:   # E-448: v1c's close of the no-legal bands
            params["decision"] += f"; {SS.CLOSE_DECISION}"
            params["kept_no_legal"] = str(cfg["export"]["kept_no_legal"])
        params["absorbing_no_trade"] = str(rule)
        params["absorbing"] = {str(r["policy_id"]): {k[len("absorbing_"):]: r[k] for k in r
                                                     if k.startswith("absorbing_") and k != "absorbing_by_phase"}
                               for r in rows if r.get("section") == "dp"}
    write_result(pd.DataFrame(rows), RESULT, script=SCRIPT, seed=None, require_seed=False, results_dir=a.results_dir,
                 parameters=params,
                 description="Q-306 C: the state solve's four tables (A14 x the dial), each by Stage 2's rent fixed "
                             "point and its tie-broken export; oracles, rent rounds, dp rows, the five-choice readout "
                             "and the model's comparison rows; no outcome read")
    (out_dir / f"{RESULT}_policies.json").write_text(payload, encoding="utf-8", newline="\n")
    print(f"written: {RESULT}.csv and its policies file (sha256 {sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""The child process of `tests/test_combined_runner_identity.py` (Q-297b item 16): B-I3 of
`identity/combined_baseline_runner_identity.py` on the toy world (`tests/survey_reading_child.py`'s: synthetic bars, the
four baselines stood in by toy jobs, the tests' coin role and part SV-T), the vendored tree on its path, never the bar
store. Prints one JSON line last.

    python tests/combined_runner_identity_child.py bi3      # the runner's arm against H4-B's way, and each plant
    python tests/combined_runner_identity_child.py door     # baseline_arm's B-I3 door: each wrong pairing refuses

**H4-B's way** (`h4_way`): each start's units as `scripts/h4_rebaseline.py` `_h4b_start_chunk` computes them -- the
baseline mode's race called directly (`three_way_baseline.simulate`, the arm `off`, the race outcome, H4-B's keywords,
the job's own calendar), each lane through `h4_audit.extract_unit_measures` at the baseline's H4 latency -- on the same
coin field as the runner's (the toy world's), written as a units file (`write_units`: every start of the job, each seed
index, the deciding arm and a decoy arm, as H4-B's `to_csv` writes them). The runner's arm (`run_arm`: the survey's
`baseline_arm` at `VENDORED_D318`) must reproduce it at the identity's tolerance, and each planted difference --
an exact key one count off, a dollar key two millionths off, a blank where a number was, a start missing, a start's
date moved, a seed index missing, a held-out date -- must fail or refuse; a dollar key off by less than the tolerance
is the control that holds.
"""
from __future__ import annotations

import dataclasses
import json
import math
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "tests"), str(ROOT / "identity")):
    if p not in sys.path:
        sys.path.insert(0, p)

import survey_reading_child as SRC  # noqa: E402  (the toy world; puts the vendored tree on the path)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import combined_baseline_runner_identity as IDN  # noqa: E402
from extended import h4_audit as HA  # noqa: E402
from extended import search_space as SS  # noqa: E402
from extended import survey_reading as RD  # noqa: E402
from extended import survey_replay as SRP  # noqa: E402
from extended import three_way_baseline as TB  # noqa: E402
from extended import three_way_journey as J  # noqa: E402

#: the toy's seed indices and start stride (declared here before any run): a few lanes on few starts keep the race light
SEEDS = (0, 1, 2)
STRIDE = 16
BASELINE = "p14"
#: the plants' keys (an exact key and a dollar key of `wave42_r2.REQUIRED`)
EXACT_KEY, DOLLAR_KEY = "orders_max", "net_month_1"


def toy() -> tuple:
    w = SRC.world()
    job = w.baselines[BASELINE]
    pr = SS.Protocol("composite", (SRC.block(w),), SEEDS, 0, start_stride=STRIDE, start_offset=0)
    return w, job, pr, RD.starts_of(w.dates, pr)


def h4_way(job, starts, seeds, *, world) -> dict[int, list[dict]]:
    """Each start's units as H4-B computes them (the module docstring), keyed by start index."""
    seed, part = world.coin()
    cal = frozenset(date.fromisoformat(d) for d in job.dates)
    n = len(job.dates)
    out = {}
    for st in starts:
        sl = n - int(st.index)
        obs = min(252, sl)
        rec = TB.simulate(job.blocks, job.args, job.facts, st.index, tuple(seeds), obs, seed=seed, part=part, history=0,
                          block_sessions=n, dates=job.dates, arm=J.ArmSpec(), outcome="race", keep_paths=True,
                          log=True, calendar=cal)
        rows = []
        for j, c in enumerate(seeds):
            lg = rec.logs[j]
            ov = HA.count_strict_overlaps(RD.intervals(lg, job.facts, job.blocks))
            rows.append(HA.extract_unit_measures(
                baseline=job.name, arm="off", reading="race", start=st.index, start_date=st.date, seed_index=c,
                sessions_left=sl, rel=rec.rel[j], first_pass=int(rec.first_pass[j]), first_pay=int(rec.first_pay[j]),
                arrivals=rec.arrivals[j], path=rec.paths[j], log_rows=lg, blocks=job.blocks,
                latency=RD.BASELINE_LATENCY[job.name], strict_overlaps=ov,
                payout_lag=int(job.args["path"]["payout_lag_days"])))
        out[int(st.index)] = rows
    return out


def write_units(path: Path, job, units: dict[int, list[dict]], seeds, keys) -> pd.DataFrame:
    """A units file of every start of the job (the computed starts' rows, a blank row elsewhere) and each seed index,
    the deciding arm and a decoy arm, written as H4-B writes it."""
    recs = []
    for arm in ("off", "worse_1"):
        for i, d in enumerate(job.dates):
            for b, c in enumerate(seeds):
                row = {"baseline": job.name, "arm": arm, "reading": "race", "block": "search", "start_idx": i,
                       "start": d, "seed": int(c)}
                src = units.get(i)
                for k in keys:
                    v = float(src[b][k]) if src is not None else math.nan
                    row[k] = v + (1000.0 if arm != "off" and src is not None and not math.isnan(v) else 0.0)
                row["tb_overlaps"] = 0
                recs.append(row)
    df = pd.DataFrame(recs)
    df.to_csv(path, index=False)
    return df


def _plant(df: pd.DataFrame, path: Path, fn) -> Path:
    d = df.copy()
    fn(d)
    d.to_csv(path, index=False)
    return path


def _first_cell(df, starts, key, seed=0):
    i = int(starts[0].index)
    return df.index[(df["arm"] == "off") & (df["start_idx"] == i) & (df["seed"] == seed)][0], key


def bi3() -> dict:
    t0 = time.perf_counter()
    w, job, pr, starts = toy()
    seeds = tuple(int(c) for c in pr.seeds)
    keys = IDN.required_keys()
    classes = IDN.key_classes(keys)
    units = h4_way(job, starts, seeds, world=w)
    got = IDN.run_arm(job, starts, seeds, world=w)
    checks: dict[str, object] = {}
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "h4_units_p14.csv"
        df = write_units(base, job, units, seeds, keys)

        def verdict(path) -> dict:
            rows = IDN.read_units(path, keys=keys)
            try:
                IDN.check_start_set(rows, job.dates, starts, seeds, stride=STRIDE)
            except IDN.IdentityRefused as e:
                return {"refused": str(e)[:160]}
            want = IDN.matrices_of(rows, [s.index for s in starts], seeds, keys)
            return IDN.compare(got, want, classes, [s.index for s in starts], seeds)

        ctl = verdict(base)
        checks["control_holds"] = ctl.get("holds") is True and ctl["cells"] == len(starts) * len(seeds) * len(keys)
        checks["decoy_arm_not_read"] = len(IDN.read_units(base)) == len(job.dates) * len(seeds)
        r, _ = _first_cell(df, starts, EXACT_KEY)
        live = {k: float(df.loc[r, k]) for k in (EXACT_KEY, DOLLAR_KEY)}
        checks["plant_values_finite"] = all(math.isfinite(v) for v in live.values())

        def at(key, delta):
            return lambda d: d.__setitem__(key, d[key].where(d.index != r, d.loc[r, key] + delta))

        plants = {
            "exact_one_count": (at(EXACT_KEY, 1.0), EXACT_KEY),
            "dollar_two_millionths": (at(DOLLAR_KEY, 2e-6), DOLLAR_KEY),
            "blank_for_number": (lambda d: d.__setitem__(DOLLAR_KEY, d[DOLLAR_KEY].where(d.index != r, np.nan)),
                                 DOLLAR_KEY),
        }
        for name, (fn, key) in plants.items():
            v = verdict(_plant(df, Path(td) / f"{name}.csv", fn))
            checks[f"plant_{name}_fails"] = (v.get("holds") is False and list(v["differing"]) == [key]
                                             and v["differing"][key] == 1
                                             and v["first_differing"][key] == [int(starts[0].index), 0])
        v = verdict(_plant(df, Path(td) / "under_tol.csv", at(DOLLAR_KEY, 4e-7)))
        checks["control_under_tolerance_holds"] = v.get("holds") is True
        i0, i1 = int(starts[0].index), int(starts[1].index)
        refusals = {
            "start_missing": lambda d: d.drop(d.index[(d["arm"] == "off") & (d["start_idx"] == i1)], inplace=True),
            "start_date_moved": lambda d: d.__setitem__("start", d["start"].where(
                ~((d["arm"] == "off") & (d["start_idx"] == i1)), job.dates[i1 + 1])),
            "seed_missing": lambda d: d.drop(d.index[(d["arm"] == "off") & (d["seed"] == seeds[-1])], inplace=True),
            "held_out_date": lambda d: d.__setitem__("start", d["start"].where(
                ~((d["arm"] == "off") & (d["start_idx"] == len(job.dates) - 1)), "2024-01-02")),
        }
        for name, fn in refusals.items():
            v = verdict(_plant(df, Path(td) / f"{name}.csv", fn))
            checks[f"refuse_{name}"] = "refused" in v and "holds" not in v
        v = verdict(_plant(df, Path(td) / "seed_repeated.csv",
                           lambda d: d.__setitem__("seed", d["seed"].where(~((d["arm"] == "off") & (d["seed"] == 1)), 0))))
        checks["refuse_seed_repeated"] = "refused" in v
        # the runner's starts against another stride's: refused before any comparison
        other = RD.starts_of(w.dates, SS.Protocol("composite", (SRC.block(w),), SEEDS, 0, start_stride=STRIDE,
                                                  start_offset=1))
        try:
            IDN.check_start_set(IDN.read_units(base), job.dates, other, seeds, stride=STRIDE)
            checks["refuse_other_offset"] = False
        except IDN.IdentityRefused:
            checks["refuse_other_offset"] = True
        # beside, not asserted: the same arm at the causal threshold (the survey's default)
        causal = RD.baseline_arm(job, starts, seeds, world=w)
        want = IDN.matrices_of(IDN.read_units(base, keys=keys), [s.index for s in starts], seeds, keys)
        beside = IDN.compare(causal, want, classes, [s.index for s in starts], seeds)
    return {"ok": all(v is True for v in checks.values()), "checks": checks, "starts": len(starts),
            "sessions": len(job.dates), "seeds": len(seeds), "keys": len(keys), "control": {k: v for k, v in ctl.items() if k != "first_differing"},
            "causal_threshold_differing_keys": sorted(beside["differing"]), "seconds": round(time.perf_counter() - t0, 1)}


def door() -> dict:
    """`baseline_arm`'s B-I3 door: H4-B's role only at `VENDORED_D318`, that threshold only under H4-B's role (the tests'
    on a synthetic world), on a registered job without the election, the news rule, M3 or A17."""
    w, job, pr, starts = toy()
    st = starts[:1]
    checks = {}

    def refuses(fn) -> bool:
        try:
            fn()
        except RD.ReadingRefused:
            return True
        return False

    real_survey = dataclasses.replace(w, coin_role="survey_topstep_coins", synthetic=False)
    h4_role = IDN.identity_world({BASELINE: job}, tick_value=w.tick_value)
    checks["d318_under_the_surveys_role_refuses"] = refuses(
        lambda: RD.baseline_arm(job, st, SEEDS, world=real_survey, min_rpc=SRP.VENDORED_D318))
    checks["h4_role_at_the_causal_threshold_refuses"] = refuses(lambda: RD.baseline_arm(job, st, SEEDS, world=h4_role))
    checks["another_threshold_refuses"] = refuses(lambda: RD.baseline_arm(job, st, SEEDS, world=w, min_rpc=1.0))
    checks["another_name_refuses"] = refuses(lambda: RD.baseline_arm(job, st, SEEDS, world=w, min_rpc="vendored"))
    for k in RD.IDENTITY_OFF_KEYS:
        j2 = dataclasses.replace(job, args={**dict(job.args), k: object()})
        checks[f"job_with_{k}_refuses"] = refuses(lambda j2=j2: RD.identity_arm(j2, w, SRP.VENDORED_D318))
    matched = dataclasses.replace(job, name="p14e")
    checks["matched_name_refuses"] = refuses(lambda: RD.identity_arm(matched, w, SRP.VENDORED_D318))
    checks["tests_role_admitted"] = RD.identity_arm(job, w, SRP.VENDORED_D318) is True
    checks["h4_role_admitted"] = RD.identity_arm(job, h4_role, SRP.VENDORED_D318) is True
    checks["default_is_causal"] = RD.identity_arm(job, w, None) is False
    seed, part = h4_role.coin()
    from extended import three_way_seeds as S

    checks["h4_world_coin_is_h4bs"] = seed.role == "h4b_coins" and part == S.PARTS["H4-B"]
    checks["h4_coin_source_synthetic_none"] = IDN.h4b_coin("h4b_coins", True) is None and \
        IDN.h4b_coin("survey_topstep_coins", False) is None
    return {"ok": all(v is True for v in checks.values()), "checks": checks}


SECTIONS = {"bi3": bi3, "door": door}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in SECTIONS:
        raise SystemExit(f"usage: combined_runner_identity_child.py {' | '.join(SECTIONS)}")
    out = SECTIONS[argv[0]]()
    print(json.dumps(out, sort_keys=True, default=str))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

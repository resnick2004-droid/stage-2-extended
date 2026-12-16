"""Q-306 B (E-422 (5), ruling (f)): the state solve's input file, `results/state_solve_inputs.csv` -- per dial setting
the K quantile rungs of the takeable signals' stops at Q-304's regime scale (each rung's stop in real ticks and its
tick scale, E-433), each rung's availability per R and its cost a micro per contract tier. **HEAVY**: it loads the
survey's world (the search years' bars, `survey_reading.load_world` as the combined runner loads it) for the regime
scale alone; it reads no outcome. **Run by the lead under `run.lock`, from a clean checkout.**

    python scripts/run_clean.py <name> -- python scripts/state_solve_inputs.py --signals 1=<path> --signals 2=<path>

**Read** (each named in the manifest with its sha256): the config `config/state_solve_v1.yaml`; the stop reference
(`inputs.stop_reference`: its day list, every day refused from 2024-01-02 on, and its trail measure, from which
`state_solve_inputs.regime_by_date` takes the cross-check's scale); **the world** -- the scale the rows are built at is
`combined_conventions.world_scale(world)` (E-433's ruling: the survey's own path, at the run's commit and its void
days; the config's `inputs.normaliser` must name Q-304's `regime_scale`, the function it calls; pooled over the S1
sessions, the reference 2023-10-02 to 2023-12-29; refused where the world's days do not cover that quarter or the world
is synthetic); the resolution map (`inputs.map`, the
grid's unresolved share by session, w and k, and its manifest's `line`); the 45-tick supply probe
(`inputs.supply_dir`/q300_supply_probe.csv: each session's k at the dial setting's coordinate, `inputs.coordinates`,
and the band its manifest's `caps` names); one signal list per dial setting, read only through
`state_solve_inputs.SIGNAL_ALLOWLIST` (never `side`, nor any outcome column; every date refused from 2024-01-02 on).
Costs: Stage 2's assumed fills profile (`FillModel.load("assumed")`'s MNQ and NQ round turns, mixed at the tier's cap
size by `orb5_exploratory.mini_mix_fee`, plus the profile's entry slippage at the rung's scaled tick) -- the target
side; the solve adds the stop side's slippage itself, at the same scaled tick.

**Written:** `results/state_solve_inputs.csv` (`state_solve_inputs.INPUT_COLUMNS`) with a sidecar manifest carrying the
span (`span_first`, `span_last`), every input's sha256, K, the band, the coordinates, the normaliser and the scale's
reference quarter, window and sessions, and a side section `regime_check` (the world's scale against the stop
reference file's, `state_solve_inputs.compare_scales`: days compared, days that differ, the largest relative gap; a
check only, nothing reads it) with `supply_days` (the supply's day list is the file's days the world also holds: the
file's count, the world's, the count used, the days dropped, and each setting's signals dropped with them). Its sha256
goes
into the config's `inputs.sha256` under a decision row before `scripts/state_solve.py` runs. With `--k12` the same at
K = `rungs.check_K` into `results/state_solve_inputs_k12.csv` (the K = 12 convergence check's rungs; its sha256 into
`inputs.check_k12_sha256`). Nothing draws randomness.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from extended import combined_conventions as CC  # noqa: E402
from extended import s1_range as S1R  # noqa: E402
from extended import state_solve_inputs as SI  # noqa: E402

SCRIPT = "scripts/state_solve_inputs.py"
TASK = "Q-306"
RESULT = "state_solve_inputs"


def manifest_params(path: Path) -> dict:
    return json.loads(Path(str(path) + ".manifest.json").read_text(encoding="utf-8")).get("parameters") or {}


def session_k(probe: pd.DataFrame, coordinate: str) -> dict[str, float]:
    """Each session's k at `coordinate` from the probe's `k` section (`k_<session>` rows)."""
    k = probe[(probe["section"].astype(str) == "k") & (probe["coordinate"].astype(str) == str(coordinate))]
    out = {str(m)[2:]: float(v) for m, v in zip(k["measure"], k["value"]) if str(m).startswith("k_")}
    if not out:
        raise SystemExit(f"REFUSED: the supply probe has no k at coordinate {coordinate}")
    return out


def cost_fn(cfg: dict):
    """Cents a micro pays on a target exit at a stop, a tier's cap and a rung's regime scale s: the mini mix at the cap
    size (a count of contracts: s cancels in it) plus the entry's slippage ticks at the scaled tick (Stage 2's assumed
    profile; Q-304's race: a fee in dollars, a slippage's ticks x the scaled dollars a tick)."""
    from orb5_exploratory import mini_mix_fee

    from propedge.data.orb_kit import params
    from propedge.execution.fills import FillModel

    q, fm = params("NQ"), FillModel.load("assumed")
    tv = float(cfg["rungs"]["tick_value"])
    fills = yaml.safe_load((ROOT / "vendor" / "stage2" / "config" / "fills.yaml").read_text(encoding="utf-8"))
    entry = float(fills["profiles"][str(cfg["costs"]["fills_profile"])]["entry_slippage_ticks"]) * tv
    f_micro = float(fm.round_turn_by_instrument[q["micro"]])
    f_mini = float(fm.round_turn_by_instrument["NQ"])

    def cents(stop: int, cap: int, scale: float) -> float:
        td = tv * float(scale)
        fee = float(mini_mix_fee(np.array([float(stop)]), float(cap) * float(stop) * td, int(cap), td, f_micro,
                                 f_mini)[0])
        return 100.0 * (fee + entry * float(scale))

    return cents


def load_scale_world() -> Any:
    """**Heavy**: the survey's real world as the combined runner loads it (`combined_engine`'s `world`: the combined
    coin role and its world coin; its news calendar, which the scale never reads, left as loaded)."""
    from extended import combined_seeds as CSS
    from extended import survey_reading as RD

    return RD.load_world(coin_role=CSS.COIN_ROLE, coin_source=CSS.world_coin, base_seed=CSS.issue(CSS.COIN_ROLE))


def world_scale_checked(world: Any, ref: pd.DataFrame, normaliser: str) -> tuple[dict[str, float], dict]:
    """(the scale the rows are built at -- `combined_conventions.world_scale(world)` --, the side section comparing it
    with the stop reference file's `regime_by_date`). Refused: a synthetic world, a world whose days do not cover the
    reference quarter, a normaliser not Q-304's. A file the cross-check cannot read is recorded, not refused."""
    SI.q304_normaliser(normaliser)
    if getattr(world, "synthetic", False):
        raise SystemExit("REFUSED (E-433): the scale is read on a real world, never a synthetic one")
    days = [str(d)[:10] for d in world.hist.days]
    if not any(CC.REF_FIRST <= d <= CC.REF_LAST for d in days):
        raise SystemExit(f"REFUSED (E-433): the world's {len(days)} days do not cover the reference quarter "
                         f"{CC.REF_FIRST} to {CC.REF_LAST}")
    SI.refuse_heldout(days, "the world's days")
    scale = CC.world_scale(world)
    try:
        side = {"source": "stop_reference", **SI.compare_scales(scale, SI.regime_by_date(ref, normaliser))}
    except (SI.R.ReadRefused, CC.ConventionRefused) as exc:
        side = {"source": "stop_reference", "refused": str(exc)}
    return scale, side


def supply_days(file_days: list[str], world: Any) -> tuple[list[str], dict]:
    """(the supply's day list -- the stop reference file's days the world also holds, in order --, its record: the
    file's count, the world's, the count used and the file's days dropped). Refused where none is left."""
    wd = {str(d)[:10] for d in world.hist.days}
    fd = [str(d)[:10] for d in file_days]
    used = [d for d in fd if d in wd]
    if not used:
        raise SystemExit("REFUSED (E-433): the stop reference's days and the world's share no day")
    dropped = [d for d in fd if d not in wd]
    return used, {"file": len(fd), "world": len(wd), "used": len(used), "dropped": dropped}


def main(argv: list[str] | None = None, *, world: Any = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", default=str(ROOT / "config" / "state_solve_v1.yaml"))
    ap.add_argument("--signals", action="append", default=[], help="SETTING=PATH, one per dial setting")
    ap.add_argument("--results-dir", default=None, help="where to write (default: this tree's results/, clean run only)")
    ap.add_argument("--k12", action="store_true", help="the K = rungs.check_K rungs of the convergence check")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    ic = cfg["inputs"]
    settings = [int(s) for s in cfg["dial_settings"]]
    paths = {}
    for item in a.signals:
        s, _, p = item.partition("=")
        paths[int(s)] = Path(p)
    if sorted(paths) != sorted(settings):
        raise SystemExit(f"REFUSED: one --signals SETTING=PATH per dial setting {settings}, got {sorted(paths)}")
    SI.q304_normaliser(str(ic.get("normaliser") or ""))        # Q-304's or refused, before anything is read (E-433)
    K = int(cfg["rungs"]["check_K"] if a.k12 else cfg["rungs"]["K"])
    result = RESULT + ("_k12" if a.k12 else "")
    ref_path, map_path = ROOT / ic["stop_reference"], ROOT / ic["map"]
    probe_path = ROOT / ic["supply_dir"] / "q300_supply_probe.csv"
    ref = SI.read_stop_reference(ref_path)
    days = sorted(set(ref["day"].astype(str)))
    span = SI.refuse_heldout(days, "the stop reference's days")
    res_map = pd.read_csv(map_path)
    line = float(manifest_params(map_path)["line"])
    probe = pd.read_csv(probe_path)
    caps = manifest_params(probe_path)["caps"]
    band = (float(caps["band_lo_ticks"]), float(caps["band_hi_ticks"]))
    sig = {s: SI.read_signals(paths[s]) for s in settings}
    coords = {int(k): str(v) for k, v in ic["coordinates"].items()}
    sk = {s: session_k(probe, coords[s]) for s in settings}
    # E-433's ruling: the scale is the world's (`world_scale`), loaded last, after every light input's refusal; the
    # stop reference file's is the cross-check only (`world` is handed in by the tests alone)
    w = load_scale_world() if world is None else world
    scale, regime_check = world_scale_checked(w, ref, str(ic["normaliser"]))
    # E-433's ruling: the supply's day list is the file's days the world also holds (the days the survey trades)
    days, regime_check["supply_days"] = supply_days(days, w)
    keep = set(days)                                         # a signal on a dropped day is one the survey never trades
    regime_check["supply_days"]["signals_dropped"] = {str(k): int((~v["date"].astype(str).str[:10].isin(keep)).sum())
                                                      for k, v in sig.items()}
    sig = {k: v[v["date"].astype(str).str[:10].isin(keep)] for k, v in sig.items()}
    rows = SI.build_inputs(sig, days, res_map, sk, K=K,
                           rrs=[float(x) for x in cfg["funded_menu"]["rrs"]], line=line, band=band,
                           supply_cap=int(ic["supply_cap"]), tiers=SI.tiers_of(cfg), cost_cents=cost_fn(cfg),
                           scale=scale)
    from extended.results import write_result

    files = {"config": Path(a.config), "stop_reference": ref_path, "map": map_path, "supply_probe": probe_path,
             **{f"signals_{s}": paths[s] for s in settings}}
    params = {"task": TASK, "decision": "E-422", "span_first": str(span[0]), "span_last": str(span[1]),
              "K": K, "band_ticks": list(band), "line": line, "coordinates": coords,
              "normaliser": str(ic["normaliser"]), "regime_reference": [CC.REF_FIRST, CC.REF_LAST],
              "regime_window": int(CC.LEVEL_SESSIONS), "regime_sessions": list(S1R.SESSIONS),
              "regime_source": "combined_conventions.world_scale", "regime_check": regime_check,
              "supply_cap": int(ic["supply_cap"]),
              "sha256": {k: SI.sha256_file(v) for k, v in files.items()},
              "files": {k: str(v) for k, v in files.items()}}
    csv, man = write_result(rows, result, script=SCRIPT, seed=None, require_seed=False, parameters=params,
                            results_dir=a.results_dir,
                            description="Q-306 B: the state solve's rungs (K quantile rungs of the takeable signals' "
                                        "stops at Q-304's regime scale, E-433), availability per R and cost a micro "
                                        "per tier, per dial setting; no direction, no walked result, no outcome read")
    print(f"written: {csv} (sha256 {SI.sha256_file(csv)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

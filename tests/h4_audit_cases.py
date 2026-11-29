"""Q-188c: the cases `tests/test_h4_audit_stream.py` reads, run in a process of their own (the audit imports the
vendored writer through the merge that builds its inputs): `python tests/h4_audit_cases.py <out.json> <work>`.

Each case builds two baselines' merged H4-B files (`p14`, `p15`) from small synthetic parts with the streamed merge
(`scripts/h4_merge_memory.py`'s generator: deterministic values, no randomness), the auditor's other inputs (the H4-0
probe and H4-A files with their manifests; H4-C's collection stubbed to the units' own deciding-arm matrices, as the
frozen adapter would read them), and runs the auditor -- the streamed `run_h4_audit` and the whole-frame reference
`_run_h4_audit_whole`, each on its own copy -- with `verify_replay=False` (the replay reads the bars) and `BASELINES`
narrowed to the two. The checks the synthetic values cannot pass are recorded instead of run: the strict-overlap
count and the scalar oracle (`HA.count_strict_overlaps`, `HA.verify_race_trade_row`) and the price-level scan
(`check_h4_price_levels`) are wrapped by recorders that keep every input they are handed, in order, and refuse where a
case plants a refusal. Recorded: the result or the refusal (class, message), and the sha256 of every recorded input
sequence (the summary each recomputes, the trades each overlap count and oracle call saw). Nothing here reads a bar,
a held file or `results/`.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from scripts import h4_merge_memory as MM  # noqa: E402

BASES = ("p14", "p15")
N_SEEDS = 4
N_STARTS = 9
#: the audit's read chunk in the identity cases (rows): smaller than every file, so every file is read in pieces
SMALL_CHUNK = 7


def _norm(v: Any) -> Any:
    """A value as the checks read it: a number as a float (blank as None), anything else as text."""
    if v is None:
        return None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, float, np.integer, np.floating)):
        return None if np.isnan(float(v)) else float(v)
    return str(v)


def _digest(items: list[Any]) -> str:
    return hashlib.sha256(json.dumps(items, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _write_with_manifest(path: Path, text: str, parameters: dict[str, Any] | None = None) -> None:
    path.write_text(text, encoding="utf-8")
    man = {"result_file": path.name, "sha256": MM.sha256_file(path), "parameters": parameters or {}}
    Path(f"{path}.manifest.json").write_text(json.dumps(man), encoding="utf-8")


def build(folder: Path, *, sorted_trades: bool = False) -> dict[str, Any]:
    """Two baselines' merged files in `folder`, the probe and H4-A files, and H4-C's stubbed collection."""
    from scripts import h4_rebaseline as H4R

    folder.mkdir(parents=True, exist_ok=True)
    dates = MM.synth_dates(N_STARTS)
    MM.stub_merge_inputs(dates)
    for b in BASES:
        for i, tag in enumerate(("p1", "p2", "p3")):
            lo, hi = 3 * i, 3 * i + 3
            u = MM.units_frame(b, dates, lo, hi, N_SEEDS, n_sessions=300)
            MM.write_part_file(u, folder / f"h4_units_{b}_{tag}.csv", MM.part_parameters(lo, hi))
            t = MM.trades_frame(b, dates, lo, hi, 40)
            k = np.arange(len(t))
            t["seed_index"] = (k // len(MM.ARMS)) % N_SEEDS          # the units' own (arm, start, seed) keys
            if sorted_trades:
                t = t.sort_values(["arm", "start", "seed_index"], kind="stable").reset_index(drop=True)
            MM.write_part_file(t, folder / f"h4_trades_{b}_{tag}.csv", MM.part_parameters(lo, hi))
        H4R.merge_h4_b_parts(b, ["p1", "p2", "p3"], results_dir=folder)
        for tag in ("p1", "p2", "p3"):
            for kind in ("units", "trades"):
                p = folder / f"h4_{kind}_{b}_{tag}.csv"
                p.unlink()
                Path(f"{p}.manifest.json").unlink()
    _write_with_manifest(folder / "h4_0_probe.csv", "x\nsealed\n")
    _write_with_manifest(folder / "h4_as_traded.csv", "x\nas_traded\n", {"h4_0_sealed_hash_matched": True})
    return {"dates": dates}


def collection(folder: Path, dates: list[str]) -> dict[str, Any]:
    """H4-C's collection as the frozen adapter reads it (stubbed): each baseline's deciding-arm matrix of every required
    measure from its units, the units files' sha256 and the starts in the sidecar."""
    from extended import wave42 as W42

    readings, shas = {}, {}
    for b in BASES:
        up = folder / f"h4_units_{b}.csv"
        u = pd.read_csv(up)
        off = u[(u["arm"] == W42.ARM) & (u["reading"] == W42.READING)].sort_values(["start", "seed"], kind="stable")
        readings[b] = {k: off.pivot(index="start", columns="seed", values=k).loc[dates].to_numpy(dtype=float)
                       for k in W42.REQUIRED}
        shas[b] = MM.sha256_file(up)
    w = folder / W42.COLLECTION_RESULT
    _write_with_manifest(w, "x\ncollection\n", {"starts": list(dates), "units_files_sha256": shas})
    return readings


# --------------------------------------------------------------------------------------------- planted defects
# each takes (folder, readings, ctx) after the build and before the run; ctx["plant"] names a recorder's refusal


def _rewrite_units(folder: Path, b: str, edit: Callable[[pd.DataFrame], pd.DataFrame]) -> None:
    """Edit a merged units file and re-bind its sha256 in the collection's sidecar (so the defect is the edit's)."""
    from extended import wave42 as W42

    up = folder / f"h4_units_{b}.csv"
    edit(pd.read_csv(up)).to_csv(up, index=False)
    w = folder / W42.COLLECTION_RESULT
    man = json.loads(Path(f"{w}.manifest.json").read_text(encoding="utf-8"))
    man["parameters"]["units_files_sha256"][b] = MM.sha256_file(up)
    Path(f"{w}.manifest.json").write_text(json.dumps(man), encoding="utf-8")


def d_none(folder: Path, readings: dict, ctx: dict) -> None:
    return None


def d_no_probe(folder: Path, readings: dict, ctx: dict) -> None:
    (folder / "h4_0_probe.csv").unlink()


def d_probe_sha(folder: Path, readings: dict, ctx: dict) -> None:
    with open(folder / "h4_0_probe.csv", "a", encoding="utf-8") as fh:
        fh.write("x\n")


def d_as_traded_sha(folder: Path, readings: dict, ctx: dict) -> None:
    with open(folder / "h4_as_traded.csv", "a", encoding="utf-8") as fh:
        fh.write("x\n")


def d_not_sealed(folder: Path, readings: dict, ctx: dict) -> None:
    p = folder / "h4_as_traded.csv"
    _write_with_manifest(p, p.read_text(encoding="utf-8"), {"h4_0_sealed_hash_matched": False})


def d_units_sha(folder: Path, readings: dict, ctx: dict) -> None:
    with open(folder / "h4_units_p15.csv", "a", encoding="utf-8") as fh:
        fh.write("\n")


def d_parity(folder: Path, readings: dict, ctx: dict) -> None:
    readings["p15"]["taken_mean"] = readings["p15"]["taken_mean"] + 1.0


def d_summary_length(folder: Path, readings: dict, ctx: dict) -> None:
    rp = folder / "h4_readings_p14.csv"
    pd.read_csv(rp).iloc[:-1].to_csv(rp, index=False)


def d_summary_value(folder: Path, readings: dict, ctx: dict) -> None:
    rp = folder / "h4_readings_p15.csv"
    r = pd.read_csv(rp)
    i = int(np.flatnonzero(r["r1_p50"].notna().to_numpy())[3])
    r.loc[i, "r1_p50"] = float(r.loc[i, "r1_p50"]) + 0.5
    r.to_csv(rp, index=False)


def d_runner_overlap(folder: Path, readings: dict, ctx: dict) -> None:
    """The runner's logged count is 1 on a sampled unit (the recomputed count 0): refused."""
    t = pd.read_csv(folder / "h4_trades_p15.csv")
    a, s, c = t.iloc[5][["arm", "start", "seed_index"]]

    def edit(u: pd.DataFrame) -> pd.DataFrame:
        u = u.copy()
        u.loc[(u["arm"] == a) & (u["start_idx"] == s) & (u["seed"] == c), "strict_overlaps"] = 1
        return u
    _rewrite_units(folder, "p15", edit)


def d_overlap_blank(folder: Path, readings: dict, ctx: dict) -> None:
    """A unit's logged count blank: the map's conversion refuses -- on a unit the trade log does NOT sample, so only
    a conversion of every unit's count (as `iterrows` makes it) catches it."""
    t = pd.read_csv(folder / "h4_trades_p14.csv")
    sampled = set(zip(t["arm"].astype(str), t["start"].astype(int), t["seed_index"].astype(int)))

    def edit(u: pd.DataFrame) -> pd.DataFrame:
        u = u.copy().astype({"strict_overlaps": float})
        keys = list(zip(u["arm"].astype(str), u["start_idx"].astype(int), u["seed"].astype(int)))
        i = next(j for j, k in enumerate(keys) if k not in sampled)
        u.loc[u.index[i], "strict_overlaps"] = np.nan
        return u
    _rewrite_units(folder, "p14", edit)


def d_recomputed_overlap(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("overlap", 7)                    # the 8th unit's recomputed count 1


def d_oracle(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("oracle", 11)                    # the 12th race row refused by the oracle


def d_price(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("price", 0)


IDENTITY = {"plain": (d_none, False), "sorted_trades": (d_none, True)}
_TEMPLATES: dict[Path, dict[str, Any]] = {}
REFUSALS = {"no_probe": d_no_probe, "probe_sha": d_probe_sha, "as_traded_sha": d_as_traded_sha,
            "not_sealed": d_not_sealed, "units_sha": d_units_sha, "parity": d_parity,
            "summary_length": d_summary_length, "summary_value": d_summary_value,
            "runner_overlap": d_runner_overlap, "overlap_blank": d_overlap_blank,
            "recomputed_overlap": d_recomputed_overlap, "oracle": d_oracle, "price": d_price}


def run_one(name: str, defect: Callable, impl: str, work: Path, *, sorted_trades: bool = False,
            chunk: int | None = None) -> dict[str, Any]:
    from extended import h4_audit as HA
    from extended import h4_collect as HC
    from scripts import h4_rebaseline as H4R

    folder = work / f"{name}_{impl}_{chunk or 'default'}"
    if folder.exists():
        shutil.rmtree(folder)
    tpl = work / f"template_{'sorted' if sorted_trades else 'plain'}"
    if tpl not in _TEMPLATES:                                            # built once, copied for each case
        if tpl.exists():
            shutil.rmtree(tpl)
        _TEMPLATES[tpl] = build(tpl, sorted_trades=sorted_trades)
    shutil.copytree(tpl, folder)
    info = _TEMPLATES[tpl]
    MM.stub_merge_inputs(info["dates"])
    readings = collection(folder, info["dates"])
    ctx: dict[str, Any] = {}
    defect(folder, readings, ctx)
    rec: dict[str, list[Any]] = {"summary": [], "overlap": [], "oracle": [], "price": []}
    saved = {"bl": H4R.BASELINES, "w42": HC.w42_readings, "ov": HA.count_strict_overlaps,
             "orc": HA.verify_race_trade_row, "price": H4R.check_h4_price_levels,
             "summ": H4R.summarise_baseline_readings, "chunk": H4R.AUDIT_READ_ROWS}
    plant = ctx.get("plant")

    def ov_rec(recs: Any, **kw: Any) -> int:
        rec["overlap"].append([{k: _norm(v) for k, v in r.items()} for r in recs])
        return 1 if plant == ("overlap", len(rec["overlap"]) - 1) else 0

    def orc_rec(row: Any, **kw: Any) -> float:
        rec["oracle"].append({"row": {k: _norm(v) for k, v in row.items()}, **{k: _norm(v) for k, v in kw.items()}})
        if plant == ("oracle", len(rec["oracle"]) - 1):
            raise HA.H4OracleRefused("REFUSED (planted): the oracle refuses this row")
        return 0.0

    def price_rec(rdir: Path, root: Path = ROOT) -> list[str]:
        names = sorted(p.name for p in Path(rdir).glob("h4_*.csv"))
        rec["price"].append(names)
        if plant == ("price", 0):
            raise HA.H4AuditRefused("price-level guard refused: planted")
        return names

    def summ_rec(*a: Any, **k: Any) -> pd.DataFrame:
        out = saved["summ"](*a, **k)
        rec["summary"].append(hashlib.sha256(out.to_csv(index=False).encode("utf-8")).hexdigest())
        return out

    H4R.BASELINES = BASES                                                 # type: ignore[assignment]
    HC.w42_readings = lambda csv_path, sidecar: readings                  # type: ignore[assignment]
    HA.count_strict_overlaps = ov_rec                                     # type: ignore[assignment]
    HA.verify_race_trade_row = orc_rec                                    # type: ignore[assignment]
    H4R.check_h4_price_levels = price_rec                                 # type: ignore[assignment]
    H4R.summarise_baseline_readings = summ_rec                            # type: ignore[assignment]
    if chunk:
        H4R.AUDIT_READ_ROWS = chunk
    fn = {"stream": H4R.run_h4_audit, "whole": H4R._run_h4_audit_whole}[impl]
    out: dict[str, Any] = {"case": name, "impl": impl, "chunk": chunk}
    try:
        out["result"] = fn(results_dir=folder, verify_replay=False)
        out["ok"] = True
    except Exception as exc:                                               # noqa: BLE001 -- recorded, not hidden
        out["ok"] = False
        out["exc"] = type(exc).__name__
        out["refused"] = isinstance(exc, HA.H4AuditRefused)
        out["msg"] = str(exc)[:400].replace(str(folder), "<folder>")
    finally:
        H4R.BASELINES = saved["bl"]                                       # type: ignore[assignment]
        HC.w42_readings = saved["w42"]                                    # type: ignore[assignment]
        HA.count_strict_overlaps = saved["ov"]                            # type: ignore[assignment]
        HA.verify_race_trade_row = saved["orc"]                           # type: ignore[assignment]
        H4R.check_h4_price_levels = saved["price"]                        # type: ignore[assignment]
        H4R.summarise_baseline_readings = saved["summ"]                   # type: ignore[assignment]
        H4R.AUDIT_READ_ROWS = saved["chunk"]
    out["recorded"] = {k: _digest(v) for k, v in rec.items()}
    out["recorded_n"] = {k: len(v) for k, v in rec.items()}
    shutil.rmtree(folder, ignore_errors=True)
    return out


def replay_inputs(work: Path) -> dict[str, Any]:
    """The replay's inputs the streamed auditor keeps (`_audit_unit_scan`: the logged units of each year's first start
    under the sample seeds, the largest seed, the runner's logged overlaps) against the whole frame's expressions on
    the same units file (`by_key`, `udf["seed"].max()`, the `iterrows` map), read in chunks of `SMALL_CHUNK` rows."""
    from extended import wave42 as W42
    from scripts import h4_rebaseline as H4R
    from extended import three_way_keys as K

    folder = work / "replay_inputs"
    if folder.exists():
        shutil.rmtree(folder)
    info = build(folder)
    up = folder / "h4_units_p14.csv"
    udf = pd.read_csv(up)
    first_of_year = [0, 4]                                             # two "years" of the synthetic calendar
    # a unit logged twice at a replayed start and seed, its second row's measures different: the last row is kept
    dup = udf[(udf["start_idx"] == 4) & (udf["seed"] == 1)].iloc[[0]].copy()
    for q in W42.REQUIRED:
        dup[q] = dup[q] + 1.0
    udf = pd.concat([udf, dup], ignore_index=True)
    udf.to_csv(up, index=False)
    udf = pd.read_csv(up)
    ov_whole = {(str(r["arm"]), int(r["start_idx"]), int(r["seed"])): int(r["strict_overlaps"])
                for _, r in udf.iterrows()}
    sample_seeds = tuple(range(min(K.SAMPLE_SEEDS, int(udf["seed"].max()) + 1)))
    by_whole = {(str(r["arm"]), int(r["start_idx"]), int(r["seed"])): r
                for _, r in udf[udf["start_idx"].isin(first_of_year) & udf["seed"].isin(sample_seeds)].iterrows()}
    saved = H4R.AUDIT_READ_ROWS
    H4R.AUDIT_READ_ROWS = SMALL_CHUNK
    try:
        wanted = set(list(ov_whole)[::3])
        ov, cand, seed_max = H4R._audit_unit_scan(up, wanted, first_of_year)
    finally:
        H4R.AUDIT_READ_ROWS = saved
    by_stream = {k: r for k, r in cand.items() if r["seed"] in tuple(range(min(K.SAMPLE_SEEDS, int(seed_max) + 1)))}
    same_by = sorted(by_stream) == sorted(by_whole) and all(
        float(by_stream[k][q]) == float(by_whole[k][q]) or (np.isnan(float(by_stream[k][q])) and
                                                            np.isnan(float(by_whole[k][q])))
        for k in by_whole for q in W42.REQUIRED)
    shutil.rmtree(folder, ignore_errors=True)
    return {"same_overlaps": ov == {k: ov_whole[k] for k in wanted}, "same_by_key": bool(same_by),
            "same_seed_max": int(seed_max) == int(udf["seed"].max()), "n_by_key": len(by_whole),
            "n_wanted": len(wanted), "dates": len(info["dates"])}


def main(argv: list[str]) -> int:
    out_path, work = Path(argv[0]), Path(argv[1])
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (defect, srt) in IDENTITY.items():
        rows.append(run_one(name, defect, "whole", work, sorted_trades=srt))
        rows.append(run_one(name, defect, "stream", work, sorted_trades=srt, chunk=SMALL_CHUNK))
    rows.append(run_one("plain", d_none, "stream", work))                # the default chunk as well
    for name, defect in REFUSALS.items():
        for impl in ("whole", "stream"):
            rows.append(run_one(name, defect, impl, work, chunk=SMALL_CHUNK if impl == "stream" else None))
    rows.append({"case": "replay_inputs", "impl": "both", "chunk": None, **replay_inputs(work)})
    out_path.write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

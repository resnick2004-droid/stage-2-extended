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


def _harness_writer(df: pd.DataFrame, name: str, *, results_dir: Path, parameters: dict[str, Any], **_: Any) -> tuple[Path, Path]:
    """The collector's `writer` seam: writes the frame and a sidecar of the registered shape (`sha256`, `parameters`)
    without the vendored writer (which wants a clean checkout and a seed)."""
    path = Path(results_dir) / f"{name}.csv"
    df.to_csv(path, index=False)
    man = {"result_file": path.name, "sha256": MM.sha256_file(path), "parameters": parameters}
    side = Path(f"{path}.manifest.json")
    side.write_text(json.dumps(man), encoding="utf-8")
    return path, side


def collection(folder: Path, dates: list[str]) -> None:
    """H4-C's collection as H4-C writes it: `scripts.h4_collect.collect_from_units` over four baselines' units (the two
    audited baselines' own; `naive_coin` and `p16` are copies of p14's with the baseline renamed, deleted after, since
    the real adapter wants all four), then verified through the REAL `extended.h4_collect.w42_readings` (its own
    round trip inside the collector). Nothing stubbed in the adapter (Q-188e)."""
    from extended import wave42 as W42
    from scripts import h4_collect as H4C

    up14 = folder / "h4_units_p14.csv"
    for extra in ("naive_coin", "p16"):
        u = pd.read_csv(up14)
        u["baseline"] = extra
        ep = folder / f"h4_units_{extra}.csv"
        u.to_csv(ep, index=False)
        Path(f"{ep}.manifest.json").write_text(json.dumps({"result_file": ep.name, "sha256": MM.sha256_file(ep),
                                                           "parameters": {}}), encoding="utf-8")
    H4C.collect_from_units(folder, calendar_dates=list(dates), expected_j=N_SEEDS, writer=_harness_writer)
    for extra in ("naive_coin", "p16"):
        (folder / f"h4_units_{extra}.csv").unlink()
        Path(f"{folder / f'h4_units_{extra}.csv'}.manifest.json").unlink()
    assert (folder / W42.COLLECTION_RESULT).is_file()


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
    """One cell of p15's taken_mean differs in h4_w42_input.csv from the units file: the file is rewritten the way the
    collector writes it (rows, the sha256 and the readings digest re-bound in the sidecar), so the adapter accepts it
    and the parity check alone must refuse."""
    from extended import h4_collect as HC
    from extended import wave42 as W42

    w = folder / W42.COLLECTION_RESULT
    side = Path(f"{w}.manifest.json")
    man = json.loads(side.read_text(encoding="utf-8"))
    rd = HC.w42_readings(w, man)
    rd["p15"].values["taken_mean"][2, 1] += 1.0
    cols, rows = HC.rows_from_readings(rd)
    pd.DataFrame(rows, columns=list(cols)).to_csv(w, index=False)
    man["sha256"] = MM.sha256_file(w)
    man["parameters"]["readings_sha256"] = W42.readings_digest(rd)
    side.write_text(json.dumps(man), encoding="utf-8")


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


def d_starts(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("starts", 0)                     # the REAL adapter's p14 reading comes back on shifted start days


def d_oracle(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("oracle", 11)                    # the 12th race row refused by the oracle


def d_price(folder: Path, readings: dict, ctx: dict) -> None:
    ctx["plant"] = ("price", 0)


IDENTITY = {"plain": (d_none, False), "sorted_trades": (d_none, True)}
_TEMPLATES: dict[Path, dict[str, Any]] = {}
REFUSALS = {"no_probe": d_no_probe, "probe_sha": d_probe_sha, "as_traded_sha": d_as_traded_sha,
            "not_sealed": d_not_sealed, "units_sha": d_units_sha, "parity": d_parity,
            "starts": d_starts, "summary_length": d_summary_length, "summary_value": d_summary_value,
            "runner_overlap": d_runner_overlap, "overlap_blank": d_overlap_blank,
            "recomputed_overlap": d_recomputed_overlap, "oracle": d_oracle, "price": d_price}


def run_one(name: str, defect: Callable, impl: str, work: Path, *, sorted_trades: bool = False,
            chunk: int | None = None) -> dict[str, Any]:
    from extended import h4_audit as HA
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
    collection(folder, info["dates"])
    readings: dict[str, Any] = {}
    ctx: dict[str, Any] = {}
    defect(folder, readings, ctx)
    rec: dict[str, list[Any]] = {"summary": [], "overlap": [], "oracle": [], "price": []}
    from extended import h4_collect as HC

    saved = {"hc": HC.w42_readings, "bl": H4R.BASELINES, "ov": HA.count_strict_overlaps,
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

    if plant == ("starts", 0):                       # wraps the real adapter; every other case reads it unwrapped
        def shifted(csv_path: Any, sidecar: Any) -> Any:
            import dataclasses

            out = saved["hc"](csv_path, sidecar)
            out["p14"] = dataclasses.replace(out["p14"], starts=tuple(reversed(out["p14"].starts)))
            return out
        HC.w42_readings = shifted                                         # type: ignore[assignment]
    H4R.BASELINES = BASES                                                 # type: ignore[assignment]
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
        HC.w42_readings = saved["hc"]                                     # type: ignore[assignment]
        H4R.BASELINES = saved["bl"]                                       # type: ignore[assignment]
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


def price_real(work: Path) -> dict[str, Any]:
    """The price-level scan the audit ends with, REAL (not the recorder), on the synthetic folder's h4_*.csv files
    (the audit's own inputs, the collection through the real collector): it must pass them, and refuse a planted
    price-like column (a positive control)."""
    from scripts import h4_rebaseline as H4R

    folder = work / "price_real"
    if folder.exists():
        shutil.rmtree(folder)
    info = build(folder)
    MM.stub_merge_inputs(info["dates"])
    collection(folder, info["dates"])
    # only the collector's own file is scanned for the pass: the synthetic merged units/readings/trades are patterned
    # values whose coincident ratios the real scan (rightly) flags, and the allowlist is the real files' (Q-188d)
    scan = work / "price_real_scan"
    if scan.exists():
        shutil.rmtree(scan)
    scan.mkdir()
    shutil.copy(folder / "h4_w42_input.csv", scan / "h4_w42_input.csv")
    out: dict[str, Any] = {"names": H4R.check_h4_price_levels(scan)}
    folder = scan
    bad = folder / "h4_planted.csv"
    bad.write_text("open,high,low,close" + chr(10) + "21000.25,21010.5,20990.75,21005.0" + chr(10), encoding="utf-8")
    try:
        H4R.check_h4_price_levels(folder)
        out["planted_refused"] = False
    except Exception as exc:                                                # noqa: BLE001 -- recorded
        out["planted_refused"] = type(exc).__name__ == "H4AuditRefused"
    shutil.rmtree(folder, ignore_errors=True)
    return out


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
    rows.append({"case": "price_real", "impl": "both", "chunk": None, **price_real(work)})
    out_path.write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

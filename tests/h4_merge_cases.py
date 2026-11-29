"""Q-188b: the cases `tests/test_h4_merge_stream.py` reads, run in a process of their own (the merge imports the
vendored writer): `python tests/h4_merge_cases.py <out.json> <work folder>`.

Each case builds small synthetic H4-B parts (`scripts/h4_merge_memory.py`'s generator: deterministic values, no
randomness) in a folder of its own and runs a merge on them -- the streamed `merge_h4_b_parts` and the in-memory
reference `_merge_h4_b_parts_in_memory`, each on its own copy -- recording the outputs' raw sha256, the manifests'
differences, or the refusal (its class and message), the merged files left behind, and how many CSV parses ran before
the merge ended. Nothing here reads a bar, a held part or `results/`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from scripts import h4_merge_memory as MM  # noqa: E402

B = "p14"
N_SEEDS = 4
#: the identity cases' write chunk (rows): smaller than every part, so every file is written in several pieces
SMALL_CHUNK = 7


def _part(folder: Path, tag: str, dates: list[str], lo: int, hi: int, *, units_kw: dict | None = None,
          trades_kw: dict | None = None, trades_rows: int = 30, pm_kw: dict | None = None,
          units_edit: Callable[[pd.DataFrame], pd.DataFrame] | None = None) -> None:
    u = MM.units_frame(B, dates, lo, hi, N_SEEDS, n_sessions=300, **(units_kw or {}))
    if units_edit is not None:
        u = units_edit(u)
    MM.write_part_file(u, folder / f"h4_units_{B}_{tag}.csv", MM.part_parameters(lo, hi, **(pm_kw or {})))
    t = MM.trades_frame(B, dates, lo, hi, trades_rows, **(trades_kw or {}))
    MM.write_part_file(t, folder / f"h4_trades_{B}_{tag}.csv", MM.part_parameters(lo, hi, **(pm_kw or {})))


def _three(folder: Path, **over: Any) -> tuple[list[str], list[str]]:
    """Three parts over nine starts (three each), `over[tag]` the keywords of one part."""
    dates = MM.synth_dates(9)
    for i, tag in enumerate(("p1", "p2", "p3")):
        _part(folder, tag, dates, 3 * i, 3 * i + 3, **over.get(tag, {}))
    return ["p1", "p2", "p3"], dates


def _odd_arms(u: pd.DataFrame) -> pd.DataFrame:
    """An arm with two readings, some blank readings and some blank arms (each kept in the units, as the sort keeps
    them; the readings read neither blank)."""
    extra = u[u["arm"] == "off"].copy()
    extra["arm"] = "zz_two_readings"
    extra["reading"] = np.where(extra["seed"] % 2 == 0, "b_reading", "a_reading")
    u = pd.concat([u, extra], ignore_index=True)
    u["reading"] = u["reading"].astype(object)
    u.loc[(u["arm"] == "worse_1") & (u["seed"] == 1), "reading"] = np.nan
    u["arm"] = u["arm"].astype(object)
    u.loc[(u["arm"] == "missed_0.1") & (u["seed"] == 2), "arm"] = np.nan
    return u


# ------------------------------------------------------------------------------------------- the cases: (build, extra)
# build(folder) -> (tags, dates); a case may also stub the calendar, patch the disk, or tamper a file mid-run


def c_plain(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder, p2={"pm_kw": {"tally": False, "kept": None}})


def c_types(folder: Path) -> tuple[list[str], list[str]]:
    """Each part's types differ where the real parts' do (a whole-number column with a blank in one part; a text
    column blank throughout one part; a column one part lacks; the trades' two late columns absent from the early
    parts; a numeric trades column with a word in one part; an empty trades part)."""
    return _three(folder,
                  p1={"units_kw": {"blank_ints": ["be_unrecorded"]}, "trades_kw": {"drop": ["need", "need_logged"]}},
                  p2={"units_kw": {"all_blank": ["block"], "drop": ["tb_overlaps"]}, "trades_rows": 0,
                      "trades_kw": {"drop": ["need", "need_logged"]}},
                  p3={"trades_kw": {"blank_ints": ["be_open"], "text_in": ["exit_code"]}})


def c_order(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    return ["p2", "p3", "p1"], dates


def c_odd_arms(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder, **{t: {"units_edit": _odd_arms} for t in ("p1", "p2", "p3")})


def c_missing_units(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    (folder / f"h4_units_{B}_p2.csv").unlink()
    return tags, dates


def c_missing_trades(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    (folder / f"h4_trades_{B}_p3.csv").unlink()
    return tags, dates


def _tamper(p: Path) -> None:
    with open(p, "ab") as fh:
        fh.write(b"\n")


def c_sha_units(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    _tamper(folder / f"h4_units_{B}_p3.csv")
    return tags, dates


def c_sha_trades(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    _tamper(folder / f"h4_trades_{B}_p3.csv")
    return tags, dates


def c_schedules(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder, p3={"pm_kw": {"schedules": "c" * 64}})


def c_kept(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder, p3={"pm_kw": {"kept": "d" * 64}})


def c_gap_at_boundary(folder: Path) -> tuple[list[str], list[str]]:
    """Part 2 lacks the deciding arm's first start (the start right after part 1's last)."""
    def drop_first(u: pd.DataFrame) -> pd.DataFrame:
        first = u["start"].min()
        return u[~((u["arm"] == "off") & (u["start"] == first))]
    return _three(folder, p2={"units_edit": drop_first})


def c_extra_start(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    return tags, dates[:-1]                      # the calendar lacks a start the parts hold


def c_dup_at_boundary(folder: Path) -> tuple[list[str], list[str]]:
    """Part 2 also holds part 1's last start (the boundary start twice); coverage itself is complete."""
    dates = MM.synth_dates(9)
    _part(folder, "p1", dates, 0, 3)
    _part(folder, "p2", dates, 2, 6)
    _part(folder, "p3", dates, 6, 9)
    return ["p1", "p2", "p3"], dates


def c_dup_one_seed(folder: Path) -> tuple[list[str], list[str]]:
    """One deciding-arm unit of part 1's last start repeated in part 2 (one (start, seed) twice, nothing else)."""
    dates = MM.synth_dates(9)

    def add_one(u: pd.DataFrame) -> pd.DataFrame:
        one = MM.units_frame(B, dates, 2, 3, N_SEEDS, n_sessions=300).iloc[[0]]
        return pd.concat([u, one], ignore_index=True)
    _part(folder, "p1", dates, 0, 3)
    _part(folder, "p2", dates, 3, 6, units_edit=add_one)
    _part(folder, "p3", dates, 6, 9)
    return ["p1", "p2", "p3"], dates


def c_overlap(folder: Path) -> tuple[list[str], list[str]]:
    def plant(u: pd.DataFrame) -> pd.DataFrame:
        u = u.copy()
        u.loc[u.index[(u["arm"] == "worse_1").to_numpy()][-1], "strict_overlaps"] = 1
        return u
    return _three(folder, p3={"units_edit": plant})


def c_disk(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder)


def c_reread_changed(folder: Path) -> tuple[list[str], list[str]]:
    return _three(folder)


def c_empty_units_file(folder: Path) -> tuple[list[str], list[str]]:
    tags, dates = _three(folder)
    p = folder / f"h4_units_{B}_p2.csv"
    p.write_bytes(b"")
    man = json.loads(Path(f"{p}.manifest.json").read_text(encoding="utf-8"))
    man["sha256"] = MM.sha256_file(p)
    Path(f"{p}.manifest.json").write_text(json.dumps(man), encoding="utf-8")
    return tags, dates


IDENTITY = {"plain": c_plain, "types": c_types, "order": c_order, "odd_arms": c_odd_arms}
REFUSALS = {"missing_units": c_missing_units, "missing_trades": c_missing_trades, "sha_units": c_sha_units,
            "sha_trades": c_sha_trades, "schedules": c_schedules, "kept": c_kept,
            "gap_at_boundary": c_gap_at_boundary, "extra_start": c_extra_start, "dup_at_boundary": c_dup_at_boundary,
            "dup_one_seed": c_dup_one_seed, "overlap": c_overlap, "disk": c_disk}
STREAM_ONLY = {"reread_changed": c_reread_changed, "empty_units_file": c_empty_units_file,
               "trades_reread_changed": c_reread_changed, "count_mismatch": c_reread_changed}
#: the reference merge, loaded once from git (`MM.merge_reference_at`)
_REFERENCE: dict[str, Any] = {}


def run_one(name: str, build: Callable[[Path], tuple[list[str], list[str]]], impl: str, work: Path,
            chunk: int | None) -> dict[str, Any]:
    from extended import h4_audit as HA
    from scripts import h4_rebaseline as H4R

    folder = work / f"{name}_{impl}_{chunk or 'default'}"
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    tags, dates = build(folder)
    MM.stub_merge_inputs(dates)
    # "memory": the in-memory merge end to end at 7ed79fb (its merge and its summariser from git, the red team's m-4);
    # "memory_here": the renamed copy in today's module (today's summariser)
    fn = {"stream": H4R.merge_h4_b_parts, "memory": _REFERENCE.get("fn"),
          "memory_here": H4R._merge_h4_b_parts_in_memory}.get(impl)
    stage = work / f"stage_{name}_{impl}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    parses = {"n": 0}
    real_read_csv = pd.read_csv

    def counting_read_csv(*a: Any, **k: Any) -> pd.DataFrame:
        parses["n"] += 1
        return real_read_csv(*a, **k)

    saved = {"read_csv": pd.read_csv, "disk_usage": HA.shutil.disk_usage, "layout": H4R._layout,
             "chunk": H4R.MERGE_WRITE_ROWS, "conform": H4R._conform, "stage_fn": H4R._stage,
             "arm_units": H4R._arm_units, "stage_dir": H4R.MERGE_STAGE_DIR}
    H4R.MERGE_STAGE_DIR = stage
    original: dict[Path, bytes] = {}
    if name == "trades_reread_changed":                # m-2: a trades part changed once the units are streamed
        def stage_then_change(path: Path, rows: int, write: Any) -> Any:
            if path.name.startswith("h4_trades_"):
                tp = folder / f"h4_trades_{B}_p2.csv"
                original[tp] = tp.read_bytes()
                _tamper(tp)
            return saved["stage_fn"](path, rows, write)
        H4R._stage = stage_then_change                                    # type: ignore[assignment]
    if name == "count_mismatch":                       # m-2: an arm's units one row short of the parts' count
        def arm_units_short(*a: Any, **k: Any) -> Any:
            fr = saved["arm_units"](*a, **k)
            return fr.iloc[:-1] if len(fr) else fr
        H4R._arm_units = arm_units_short                                  # type: ignore[assignment]
    if impl == "stream_nocast":                       # the positive control: the parts' own types, never cast
        fn = H4R.merge_h4_b_parts
        H4R._conform = lambda df, cols, dtypes: df.reindex(columns=list(cols))   # type: ignore[assignment]
    pd.read_csv = counting_read_csv                                      # type: ignore[assignment]
    if chunk:
        H4R.MERGE_WRITE_ROWS = chunk
    if name == "disk":
        HA.shutil.disk_usage = lambda p: SimpleNamespace(total=1, used=1, free=1)   # type: ignore[assignment]
    if name == "reread_changed":
        def layout_then_change(reps: Any) -> Any:                         # after every part was read once
            _tamper(folder / f"h4_units_{B}_p2.csv")
            return saved["layout"](reps)
        H4R._layout = layout_then_change                                  # type: ignore[assignment]
    out: dict[str, Any] = {"case": name, "impl": impl, "chunk": chunk}
    try:
        fn(B, tags, results_dir=folder)
        out["ok"] = True
        out["sha256"] = {n.format(b=B): MM.sha256_file(folder / n.format(b=B)) for n in MM.OUT_NAMES}
        out["manifests"] = {n.format(b=B): json.loads(Path(f"{folder / n.format(b=B)}.manifest.json").read_text(
            encoding="utf-8")) for n in MM.OUT_NAMES}
        out["rows"] = {k: v["rows"] for k, v in out["manifests"].items()}
    except Exception as exc:                                               # noqa: BLE001 -- recorded, not hidden
        out["ok"] = False
        out["exc"] = type(exc).__name__
        out["refused"] = isinstance(exc, HA.H4AuditRefused)
        out["msg"] = str(exc)[:400]
    finally:
        pd.read_csv = saved["read_csv"]                                   # type: ignore[assignment]
        HA.shutil.disk_usage = saved["disk_usage"]                        # type: ignore[assignment]
        H4R._layout = saved["layout"]                                     # type: ignore[assignment]
        H4R.MERGE_WRITE_ROWS = saved["chunk"]
        H4R._conform = saved["conform"]                                   # type: ignore[assignment]
        H4R._stage = saved["stage_fn"]                                    # type: ignore[assignment]
        H4R._arm_units = saved["arm_units"]                               # type: ignore[assignment]
        H4R.MERGE_STAGE_DIR = saved["stage_dir"]
    out["parses"] = parses["n"]
    out["outputs_left"] = sorted(p.name for p in folder.glob(f"h4_*_{B}.csv*"))
    out["stage_left"] = sorted(str(p.relative_to(stage)) for p in stage.rglob("*"))
    if name == "types":                                # m-1: the word makes p3's column text, not a blank
        out["p3_exit_code_dtype"] = str(pd.read_csv(folder / f"h4_trades_{B}_p3.csv")["exit_code"].dtype)
    if not out["ok"] and original:                     # m-3: the inputs restored, a rerun into the same folder
        for tp, b in original.items():
            tp.write_bytes(b)
        H4R.MERGE_STAGE_DIR = stage
        try:
            fn(B, tags, results_dir=folder)
            out["rerun_ok"] = True
            out["rerun_outputs"] = sorted(p.name for p in folder.glob(f"h4_*_{B}.csv*"))
        except Exception as exc:                                           # noqa: BLE001
            out["rerun_ok"] = False
            out["rerun_msg"] = str(exc)[:400]
        finally:
            H4R.MERGE_STAGE_DIR = saved["stage_dir"]
    shutil.rmtree(stage, ignore_errors=True)
    shutil.rmtree(folder, ignore_errors=True)
    return out


def summariser_refactor() -> dict[str, Any]:
    """`summarise_baseline_readings` as it stood at 7ed79fb (its source from git, run in this module's namespace)
    against today's, on the same units (four arms, an arm of two readings, blank readings and arms): Q-188b moved its
    loop body into `_one_group`, added `groups=`, and reads (31) through `funded_lifetime_compact`; the rows must be
    the same, byte for byte as CSV, by either route."""
    from scripts import h4_rebaseline as H4R

    old_fn = MM.summariser_at("7ed79fb")
    dates = MM.synth_dates(9)
    u = _odd_arms(MM.units_frame(B, dates, 0, 9, N_SEEDS, n_sessions=300))
    old = old_fn(u, dates, B).to_csv(index=False)
    new = H4R.summarise_baseline_readings(u, dates, B).to_csv(index=False)
    groups = iter(list(u.groupby(["arm", "reading"], sort=True)))
    via_groups = H4R.summarise_baseline_readings(None, dates, B, groups=groups).to_csv(index=False)
    return {"old_equals_new": old == new, "old_equals_groups": old == via_groups,
            "rows": len(old.splitlines()) - 1}


def main(argv: list[str]) -> int:
    out_path, work = Path(argv[0]), Path(argv[1])
    work.mkdir(parents=True, exist_ok=True)
    _REFERENCE["fn"] = MM.merge_reference_at("7ed79fb")
    rows = []
    for name, build in IDENTITY.items():
        for impl in ("memory", "stream"):
            rows.append(run_one(name, build, impl, work, SMALL_CHUNK if impl == "stream" else None))
    rows.append(run_one("plain", c_plain, "stream", work, None))         # the default chunk as well
    rows.append(run_one("plain", c_plain, "memory_here", work, None))    # the renamed copy beside the reference
    for name, build in REFUSALS.items():
        for impl in ("memory", "stream"):
            rows.append(run_one(name, build, impl, work, None))
    for name, build in STREAM_ONLY.items():
        rows.append(run_one(name, build, "stream", work, None))
    rows.append(run_one("types", c_types, "stream_nocast", work, SMALL_CHUNK))
    rows.append({"case": "summariser_refactor", "impl": "both", **summariser_refactor()})
    out_path.write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

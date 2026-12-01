"""The Wave 5 survey runner's synthetic world (no bar, no result file of the repository, no held-out calendar):
imported by `tests/test_survey.py`, and named by its declarations as factory ids (`survey_world:make_runner` ...),
which the survey builds itself from their declared parameters (F-2). A test fixture pin only: under a real pin a part
is `extended.`'s.

**W42-R2 as the survey binds it** (C-1; E-296, E-299): `load_w42()` returns the survey's own rule object
(`survey._wave42()`: W42-R2's tables and limits over W42-R1's code) and W42-R2's application script
(`scripts/wave42_r2_apply.py`), both this tree's. Q-197's loader is this tree's (`extended/search_calendar.py`). The
two calendar shas (`extended.wave42`'s `SEARCH_CALENDAR_SHA256` and `HELD_OUT_CALENDAR_SHA256`, read by both rules;
the held-out calendar is never read here) are set to this world's synthetic calendars. No stand-in remains.

**The fixture** is W42-R2's own application: `w42_root(path, spread, base_q)` writes a synthetic H4 collection result
over W42-R1's keys and its sidecar, H4-B's four units files carrying `net_month_12` beside them (the sidecar's
`units_files_sha256`), the two synthetic calendars, and runs `wave42_r2_apply.apply` with synthetic `Sources` (the
adapter returns this world's baselines on every calendar session, seeds 0..15), so `results/w42_r2_values.csv` and its
manifest are the real format.

**The parts**: `make_space`, `make_gate`, `make_schedule`, `make_runner`, `make_playbook`. The runner's per-unit
latent is u = q(design) + 0.3 common(seed) + SIGMA idio(start, seed); every W42-R2 key moves with u and its own noise.
It reports six starts on the calendar (`STARTS`), never their sessions left. Its kinds, beside ``plateau``,
``spike``, ``noise``: ``near`` (the bump at `A_NEAR`), ``strong`` (P-16 above every design), ``ceiling`` (accounts at
once raised there), ``floor`` (trades taken lowered there), ``risky`` (the floor crossed on the fresh seeds only),
``tail`` (accounts at once heavy-tailed there: its p90 crosses, its mean does not), ``censor`` (trades taken zero on
the starts incomplete over W), ``harm`` and ``mixed`` (the as-traded side worse), ``coin_side``, ``hedge``,
``overlap``, ``gated``, ``nothing`` (W42-R1's do-nothing journey there), ``meagre`` (a paid, cheap, poor journey: only
the do-nothing floor fails), ``unpaid`` (good but never paid: only `not_paid_within_B` fails), ``unpaired``,
``realkeys``, ``range`` (a share above one), ``data`` (a data file read and not declared), ``offcal`` (a start off the
calendar). Beside the kind: `report_seeds` (the seeds the runner says it ran, Q-186 m-7's ``offproto``) and
`report_data` (the data it says it read, Q-186 M-1). `CALLS` logs every design run.

The seeds here are small literals of these tests' own; none is a declared block.
"""
from __future__ import annotations

import copy
import hashlib
import importlib
import importlib.util
import inspect
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping

import numpy as np

from extended import ROOT

NET12 = "net_month_12"             # W42-R2's added key (`wave42_r2.NET12_KEY`): H4-B's units files carry it
A = 2.0
A_NEAR = 0.45                      # on the spread fixture: a gap past delta*, short of delta* + t se
A_NEAR6 = 1.1                      # at 6 re-read seeds: every t past the normal 3, one short of t(5)'s 5.51
SIGMA = 0.5
NO_HARM_MARGIN = 0.005
BASELINES = ("naive_coin", "p14", "p15", "p16")
N_CAL = 400                        # the synthetic search calendar's sessions, 2020-01-02 .. 2023-12-29
H4_SEEDS = 16
STARTS_LEFT = (320, 280, 240, 180, 130, 90)            # the runner's starts by sessions left: E_252 2, E_126 5, E_63 6
CALLS: list[str] = []
GATE_SEEN: list[tuple[str, ...]] = []
_W42: Any = None
W42_RULE = "W42-R2"                # the survey's rule (`survey.W42_RULE`), the spec's `objective.rule_id`


def calendar() -> tuple[str, ...]:
    d0, d1 = np.datetime64("2020-01-02"), np.datetime64("2023-12-29")
    span = int((d1 - d0) / np.timedelta64(1, "D"))
    days = sorted({int(round(i * span / (N_CAL - 1))) for i in range(N_CAL)})
    assert len(days) == N_CAL
    return tuple(str(d0 + np.timedelta64(k, "D")) for k in days)


def held_out_calendar() -> tuple[str, ...]:
    d0 = np.datetime64("2024-01-02")
    return tuple(str(d0 + np.timedelta64(k, "D")) for k in range(0, 900, 2))


def _csv(dates) -> bytes:
    return ("date\n" + "".join(f"{d}\n" for d in dates)).encode("utf-8")


CAL = calendar()
STARTS = tuple(CAL[N_CAL - s] for s in STARTS_LEFT)

def calendar_file(path: Path) -> str:
    """This world's search calendar in Q-197's form (`search_calendar.to_csv_text`, every column, regular days, no
    void), with the sidecar its loader requires (the file's sha256, the calendar's digest). Returns the file's
    sha256."""
    SC = importlib.import_module("extended.search_calendar")
    from datetime import date
    n = len(CAL)
    rows = [{"date": d, "weekday": SC.WEEKDAYS[date.fromisoformat(d).weekday()], "session": i + 1,
             "sessions_left": n - i, "day_kind": "regular", **{k: 0 for k in SC.FLAG_COLUMNS},
             **{k: "" for k in SC.LABEL_COLUMNS if k not in ("weekday", "day_kind")}} for i, d in enumerate(CAL)]
    rows = [{k: r[k] for k in SC.COLUMNS} for r in rows]
    path.write_bytes(SC.to_csv_text(rows).encode("utf-8"))
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    Path(f"{path}.manifest.json").write_text(json.dumps({"sha256": sha, "parameters": {
        "calendar_sha256": SC.calendar_digest(CAL)}}), encoding="utf-8")
    return sha


_WORLD_SHAS: tuple[str, str] | None = None


def load_w42(*, patch_shas: bool = True):
    """W42-R2 as the survey binds it (`survey._wave42()`: W42-R2's limits and tables over W42-R1's own code, E-296,
    E-299) and W42-R2's application script, both this tree's; W42-R1's two unpinned calendar shas (`extended.wave42`'s
    module globals, which W42-R2's application reads) set to this world's. When `patch_shas=False` (used during pytest
    collection of `test_survey.py` so `extended.wave42` is not mutated before `test_wave42_rule.py` imports it), the
    world SHAs are cached for `world_w42_shas()` instead of mutating module globals immediately.
    Returns (the survey's W42-R2 rule, wave42_r2_apply)."""
    global _W42, _WORLD_SHAS
    if _W42 is not None:
        if patch_shas and _WORLD_SHAS is not None:
            _r1().SEARCH_CALENDAR_SHA256, _r1().HELD_OUT_CALENDAR_SHA256 = _WORLD_SHAS
        return _W42
    import pytest

    for rel in ("extended/wave42.py", "extended/wave42_r2.py", "scripts/wave42_r2_apply.py",
                "extended/search_calendar.py"):
        if not (ROOT / rel).is_file():
            pytest.fail(f"{rel} is not in this tree: W42-R2 merged at 5ae351d (E-299), so a tree without it fails "
                        "the survey's binding tests, never skips them", pytrace=False)
    from extended import survey as SV

    R1 = _r1()
    root = Path(tempfile.mkdtemp(prefix="survey-w42-"))
    _WORLD_SHAS = (calendar_file(root / "search_calendar.csv"),
                   hashlib.sha256(_csv(held_out_calendar())).hexdigest())
    if patch_shas:
        R1.SEARCH_CALENDAR_SHA256, R1.HELD_OUT_CALENDAR_SHA256 = _WORLD_SHAS
    spec = importlib.util.spec_from_file_location("wave42_r2_apply", ROOT / SV.W42_SCRIPT)
    apply = importlib.util.module_from_spec(spec)
    sys.modules["wave42_r2_apply"] = apply
    spec.loader.exec_module(apply)
    _W42 = (SV._wave42(), apply)
    return _W42


def _r1():
    return importlib.import_module("extended.wave42")


def world_w42_shas():
    """Context manager setting `extended.wave42`'s two calendar SHAs to this synthetic world's and restoring them."""
    import contextlib

    @contextlib.contextmanager
    def _cm():
        load_w42(patch_shas=False)
        R1 = _r1()
        old = (R1.SEARCH_CALENDAR_SHA256, R1.HELD_OUT_CALENDAR_SHA256)
        assert _WORLD_SHAS is not None
        R1.SEARCH_CALENDAR_SHA256, R1.HELD_OUT_CALENDAR_SHA256 = _WORLD_SHAS
        try:
            yield
        finally:
            R1.SEARCH_CALENDAR_SHA256, R1.HELD_OUT_CALENDAR_SHA256 = old

    return _cm()


# ------------------------------------------------------------------------------------------------ the units


def _h(*parts: Any) -> int:
    return int(hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:15], 16)


def _noise(name: str, seeds, starts: int) -> np.ndarray:
    return np.array([np.random.default_rng(_h(name, int(s))).standard_normal(starts) for s in seeds]).T


def unit_values(name: str, q: float, seeds, starts: int, *, extra: Mapping[str, float] | None = None
                ) -> dict[str, np.ndarray]:
    """Every W42-R2 key of one arm, start by seed, from its latent u = q + 0.3 common + SIGMA idio."""
    common = np.array([np.random.default_rng(_h("common", int(s))).standard_normal() for s in seeds])
    u = q + 0.3 * common[None, :] + SIGMA * _noise(name, seeds, starts)
    e = {k: _noise(f"{name}/{k}", seeds, starts) for k in
         ("n1", "n2", "n3", "n12", "p1", "p2", "p3", "spent", "pass", "pay", "cash", "oop", "steady", "taken",
          "accounts", "orders")}
    x = extra or {}
    v = {f"net_month_{m}": u + 0.8 * e[f"n{m}"] for m in (1, 2, 3, 12)}
    v.update({f"peak_month_{m}": 100.0 + 20.0 * np.abs(e[f"p{m}"]) for m in (1, 2, 3)})
    v["spent_before_first_payout"] = np.maximum(0.0, 300.0 - 80.0 * u + 60.0 * e["spent"])
    v["first_pass_days"] = np.clip(40.0 - 12.0 * u + 10.0 * e["pass"], 0.0, 127.0)
    v["first_payout_days"] = np.minimum(127.0, v["first_pass_days"] + 10.0 + 15.0 * np.abs(e["pay"]))
    v["cash_to_first_pass"] = np.maximum(0.0, 200.0 - 40.0 * u + 40.0 * e["cash"])
    v["peak_oop_12_months"] = np.maximum(0.0, 800.0 - 150.0 * u + 120.0 * e["oop"])
    v["share_months_positive"] = np.clip(0.5 + 0.12 * u + 0.1 * e["steady"] - x.get("steady", 0.0), 0.0, 1.0)
    v["taken_mean"] = np.maximum(0.0, 5.0 + u + 0.8 * e["taken"] - x.get("taken", 0.0))
    v["accounts_max"] = np.maximum(0.0, 3.0 - 0.5 * u + 0.5 * e["accounts"] + x.get("accounts", 0.0))
    v["orders_max"] = np.maximum(0.0, 4.0 - 0.5 * u + 0.5 * e["orders"])
    return v


def nothing_values(seeds, starts: int, fee_unit: float) -> dict[str, np.ndarray]:
    """W42-R1's own do-nothing journey (W42-R2 carries it) on every unit, the workload keys and `net_month_12` at zero
    (`wave42_r2.null_net12`: the do-nothing journey's 12-month net is zero)."""
    W = load_w42()[0]
    z = np.zeros((starts, len(seeds)))
    v = {k: np.full_like(z, float(x)) for k, x in W.null_journeys(fee_unit)["do_nothing"].items()}
    for k in W.REQUIRED:
        v.setdefault(k, z.copy())
    return v


def baseline_values(seeds, starts: int, spread: float = 0.0, base_q: float = 0.0) -> dict[str, dict[str, np.ndarray]]:
    return {b: unit_values(b, base_q + spread * i, seeds, starts) for i, b in enumerate(BASELINES)}


def _manifest_writer(df, name, *, script, seed, parameters, results_dir, description="", require_seed=True, **kw):
    """`write_result`'s signature, writing the vendored manifest's fields (the CSV's raw-bytes sha256)."""
    d = Path(results_dir)
    p = d / (name if name.endswith(".csv") else f"{name}.csv")
    p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    man = {"result_file": p.name, "script": script, "git_commit": "fixture", "seed": seed, "parameters": parameters,
           "timestamp": "fixture", "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "rows": int(len(df)),
           "columns": list(df.columns), "description": description}
    Path(f"{p}.manifest.json").write_text(json.dumps(man, sort_keys=True, indent=1), encoding="utf-8")
    return p, Path(f"{p}.manifest.json")


def _units_file(path: Path, name: str, starts, seeds, values: Mapping[str, np.ndarray], keys) -> str:
    """H4-B's units file of one baseline as W42-R2's application reads it (`wave42_r2_apply.units_net12`): its deciding
    rows, one per start and seed, every key's value written exactly (repr); returns its sha256 (its sidecar written)."""
    import csv as _csv_mod

    W, apply = load_w42()
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = _csv_mod.writer(fh, lineterminator="\n")
        w.writerow(list(apply.UNIT_ID_COLUMNS) + list(keys))
        for si, d in enumerate(starts):
            for ci, c in enumerate(seeds):
                w.writerow([name, W.ARM, W.READING, W.BLOCK, d, str(c),
                            *[repr(float(values[k][si, ci])) for k in keys]])
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    Path(f"{path}.manifest.json").write_text(json.dumps({"sha256": sha}), encoding="utf-8")
    return sha


def w42_root(root: Path, spread: float = 0.0, base_q: float = 0.0) -> dict[str, Any]:
    """A repository root holding W42-R2's real output on this world's H4 reading (the module docstring): the collection
    over W42-R1's keys, H4-B's four units files carrying `net_month_12` beside them, and W42-R2's application run on
    both; returns the values, the readings and their sessions left."""
    W, apply = load_w42()
    res = root / "results"
    res.mkdir(parents=True, exist_ok=True)
    calendar_file(res / W.SEARCH_CALENDAR)
    (res / W.HELD_OUT_CALENDAR).write_bytes(_csv(held_out_calendar()))
    seeds = tuple(range(H4_SEEDS))
    vals = baseline_values(seeds, N_CAL, spread, base_q)
    r1_keys = sorted(_r1().REQUIRED)
    coll = {b: {k: vals[b][k] for k in r1_keys} for b in BASELINES}
    readings = {b: W.BaselineReading(b, W.BLOCK, W.READING, CAL, seeds, coll[b]) for b in BASELINES}
    units = {b: _units_file(res / apply.UNITS_NAME.format(baseline=b), b, CAL, seeds, vals[b],
                            (NET12, *r1_keys)) for b in BASELINES}
    cpath = res / W.COLLECTION_RESULT
    cpath.write_bytes(b"synthetic,h4\n1,1\n")
    man = {"sha256": hashlib.sha256(cpath.read_bytes()).hexdigest(), "parameters": {
        "block": W.BLOCK, "reading": W.READING, "arm": W.ARM, **W.VERDICT, "W": W.W, "baselines": list(BASELINES),
        "starts": list(CAL), "seeds": list(seeds), "calendar_sha256": W.calendar_digest(CAL),
        "readings_sha256": W.readings_digest(readings), apply.UNITS_KEY: units}}
    Path(f"{cpath}.manifest.json").write_text(json.dumps(man), encoding="utf-8")
    loader = importlib.import_module("extended.search_calendar").load_search_calendar
    src = apply.A.Sources(adapter=lambda path, sidecar: readings, calendar_loader=loader,
                          fee=lambda: (50.0, W.FEE_SOURCE, "0" * 64), writer=_manifest_writer)
    apply.apply(res, src)
    out = root / "results" / W.OUTPUT_NAME
    import csv as _csv_mod
    import io
    values = {r["key"]: json.loads(r["value_json"]) for r in
              _csv_mod.DictReader(io.StringIO(out.read_text(encoding="utf-8")))}
    (root / "DECISIONS.md").write_text("| id | date | decision | basis |\n|---|---|---|---|\n", encoding="utf-8")
    return {"values": values, "readings": vals, "sl": np.array([N_CAL - i for i in range(N_CAL)]),
            "values_sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


# ------------------------------------------------------------------------------------------------ the parts


def make_space(x_hi: float = 1.0, extra: list | None = None):
    from extended import search_space as SS

    dims = [SS.Dim("x", SS.REAL, lo=0.0, hi=float(x_hi), step=0.1, lever="S1"),
            SS.Dim("y", SS.INT, lo=0, hi=20, step=2, lever="T3"),
            SS.Dim("k", SS.CAT, values=("a", "b"), lever="T5")]
    for d in extra or []:
        dims.append(SS.Dim(d["name"], SS.CAT, values=tuple(d["values"]), lever=d.get("lever", "")))
    return SS.Space(tuple(dims), fixed={"overlap": "refused"})


def make_gate(floor: float = 0.5, key: str = "supply"):
    def gate(view):
        GATE_SEEN.append(tuple(sorted(view)))
        s = float(np.mean(view[key]))
        return f"{key} {s:.2f} below {floor}" if s < floor else None
    return gate


def make_schedule():
    def build(design):
        return ("toy-schedule", json.dumps(dict(design), sort_keys=True))
    return build


def make_playbook(style: str = "plain"):
    def playbook(design):
        return (f"# Playbook ({style})\n\nLevers: {json.dumps(dict(design), sort_keys=True)}\n"
                "Side: each trade's side is its own trigger's; no two accounts on opposite sides at once.\n")
    return playbook


def bump(d: Mapping[str, Any], height: float = A) -> float:
    return height * float(np.exp(-((d["x"] - 0.7) / 0.3) ** 2 - ((d["y"] - 12) / 8.0) ** 2))


def q_of(kind: str, d: Mapping[str, Any], a_near: float) -> float:
    if kind == "spike":
        return A if abs(d["x"] - 0.3) < 1e-9 else 0.0
    if kind == "noise":
        return 0.0
    if kind == "near":
        return bump(d, a_near)
    if kind == "hedge":
        return bump(d) if d["k"] == "b" else 0.0
    return bump(d)


def make_runner(kind: str = "plateau", tag: str = "search", blocks: list | None = None, horizon: int | None = None,
                shift: float = 0.0, harm: float = 0.0, steady_weight: float = 1.0, hot_tag: str | None = None,
                base_q: float = 0.0, a_near: float = A_NEAR, meagre: dict | None = None, fee_unit: float = 50.0,
                late_start: str | None = None, report_seeds: list | None = None, report_data: dict | None = None,
                ignore_stride: bool = False):
    def runner(schedule, protocol):
        from extended import components as C
        from extended import search_space as SS
        from extended import survey as SV

        design = json.loads(schedule[1])
        did = SS.design_id(design)
        CALLS.append(did)
        seeds = protocol.seeds
        hot = (design["k"] == "b") if kind == "hedge" else bump(design) >= 0.1 * A
        if kind == "mixed":
            hot = hot and design["k"] == "b"
        fresh = min(seeds) >= 200
        extra = {}
        if kind == "ceiling" and hot:
            extra["accounts"] = 4.0
        if kind == "floor" and hot or kind == "risky" and hot and fresh:
            extra["taken"] = 6.0
        stride, off = getattr(protocol, "starts", (1, 0))          # Q-234: a screen reads every k-th start
        if ignore_stride:                                           # Q-234's planted defect: every start, always
            stride, off = 1, 0
        idx = list(range(len(STARTS)))[off::stride]
        n = len(idx)
        q = q_of(kind, design, a_near) + float(shift) + float(base_q)
        if kind == "mixed" and design["k"] == "b":
            q += 0.5 * bump(design)
        if kind == "nothing" and hot:
            arm = nothing_values(seeds, n, fee_unit)
        elif kind == "meagre" and hot:
            arm = {k: np.full((n, len(seeds)), float(meagre[k])) for k in meagre}
        else:
            arm = unit_values(did, q, seeds, n, extra=extra)
        if kind == "unpaid" and hot:
            arm["first_payout_days"] = np.full_like(arm["first_payout_days"], 127.0)
        if kind == "tail" and hot:
            pick = (np.arange(arm["accounts_max"].size).reshape(arm["accounts_max"].shape) % 5) == 0   # a fifth
            arm["accounts_max"] = np.where(pick, 8.0, np.minimum(arm["accounts_max"], 2.5))
        if kind == "censor" and hot:
            arm["taken_mean"] = np.where(np.asarray(STARTS_LEFT)[idx][:, None] < 126, 0.0, arm["taken_mean"])
        if kind == "range" and hot:
            arm["share_months_positive"] = np.full_like(arm["share_months_positive"], 1.5)
        arm["supply"] = np.full((n, len(seeds)), 0.0 if (kind == "gated" and hot) else 1.0)
        arms = {SV.DESIGN_ARM: arm}
        nb = n - 1 if kind == "unpaired" else n
        for b in SV.BASELINES:
            arms[b] = unit_values(b, ((A + 1.0) if (kind == "strong" and b == "p16") else 0.0) + float(base_q),
                                  seeds, nb)
        refl = {k: v for k, v in arm.items() if k != "supply"}
        traded = dict(refl)
        if kind in ("harm", "mixed") and hot:
            traded["share_months_positive"] = np.clip(refl["share_months_positive"] - harm / steady_weight, 0.0, 1.0)
        real = {SV.AS_TRADED: traded, SV.REFLECTED: refl}
        if kind == "realkeys":
            real["mirror"] = refl
        side = "coin" if (kind == "coin_side" and hot) else SV.TRIGGER
        pos = {}
        for s in range(n):
            for c in seeds:
                p = [C.Position("topstep", "a1", s, 10, 20, 1, ref=f"{did}/s{s}c{c}/1")]
                if kind in ("hedge", "overlap") and hot and s == 0:
                    p.append(C.Position("topstep", "a2", s, 12, 18, -1 if kind == "hedge" else 1,
                                        ref=f"{did}/s{s}c{c}/2"))
                pos[f"s{s}c{c}"] = p
        starts = [STARTS[i] for i in idx]
        if kind == "offcal" and hot:
            starts[0] = "2020-01-03" if "2020-01-03" not in CAL else "2020-01-04"
        if late_start:
            starts[-1] = late_start
        data = {"results/undeclared.csv": "0" * 64} if (kind == "data" and hot) else dict(report_data or {})
        return SV.RunOutput(starts=tuple(starts), arms=arms, real_path=real, side_source=side, positions=pos,
                            data=data, seeds=tuple(report_seeds or seeds), blocks=tuple(tuple(b) for b in (blocks or protocol.blocks)),
                            horizon=protocol.horizon if horizon is None else int(horizon),
                            tag=hot_tag if (hot_tag and hot) else tag)
    return runner


# ------------------------------------------------------------------------------------------------ the declaration


SPEC: dict[str, Any] = {
    "prereg_id": "F-99",
    "survey": {"n": 32, "method": "sobol", "seed": 11, "max_proposals": 2048},
    "rounds": {"count": 2, "seed": 12, "batch": 4, "pool": 256, "acquisition": "ei", "kappa": 2.0, "xi": 0.0,
               "centres": 2, "local": 16, "local_scale": 0.05, "restarts": 2, "p_feasible": 0.5},
    "protocol": {"measure": "composite", "blocks": [["2020-01-02", "2021-12-31"], ["2022-01-03", "2023-12-29"]],
                 "seeds": [101, 102, 103, 104], "horizon": 0},
    "baselines": {"names": list(BASELINES), "seed": 13},
    "finalists": {"candidates": 3, "reread_seeds": list(range(201, 233)), "z": 3.0},
    "no_harm": {"margin": NO_HARM_MARGIN, "margin_row": "fixture"},
    "plateau": {"rule": {"steps": {"x": 0.1, "y": 2, "k": "cells"}, "radius": 1, "tolerance_se": 2.5,
                         "margin": "delta_star", "side": "worse", "min_share": 1.0, "min_neighbours": 3,
                         "min_per_lever": 1}, "seed": 14, "box_seed": None},
}


def parts_of(kind: str = "plateau", *, runner: Mapping[str, Any] | None = None, gate: Mapping[str, Any] | None = None,
             space: Mapping[str, Any] | None = None, playbook: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return {"space": {"id": "survey_world:make_space", "params": dict(space or {})},
            "gate": {"id": "survey_world:make_gate", "params": dict(gate or {"floor": 0.5}), "keys": ["supply"]},
            "schedule_builder": {"id": "survey_world:make_schedule", "params": {}},
            "runner": {"id": "survey_world:make_runner", "params": dict(runner or {"kind": kind})},
            "playbook": {"id": "survey_world:make_playbook", "params": dict(playbook or {})}}


def spec(parts_block: Mapping[str, Any], *, protocol_sha256: str, code_sha256: str, values_row: str = "fixture",
         **over: Any) -> dict[str, Any]:
    s = copy.deepcopy(SPEC)
    s["parts"] = copy.deepcopy(dict(parts_block))
    s["objective"] = {"rule_id": W42_RULE, "values_row": values_row, "code_sha256": code_sha256}
    for k, v in over.items():
        s[k] = copy.deepcopy(v)
    s["protocol"] = dict(s["protocol"], sha256=protocol_sha256)
    return s


def declaration(s: Mapping[str, Any]) -> str:
    body = json.dumps(s, indent=2, sort_keys=True)
    return ("# F-99: the survey runner's synthetic search (a test fixture, never pinned)\n\n"
            "## 6. The survey, the surrogate and the rounds\n\n"
            f"```survey-spec\n{body}\n```\n")

"""Q-245 (d)'s child for `tests/test_preflights.py` (in its own process: the identities' pre-flights build the base job
on the vendored ledger, `survey_runner.base_job`, which puts the vendored tree on `sys.path`). Every heavy step past
a pre-flight is stood in by a stub that exits 97 -- the search cut's authorisation and cut, the day calendar's
sources, the stop-column check's two parts -- so a pre-flight that let a run through ends at the stub, opening nothing.

    python tests/preflight_child.py missing stop_columns|levers|screen   # main() as run_clean launches it, S1 absent
    python tests/preflight_child.py holds   levers|screen                 # S1 stood in, inputs in a temporary tree
    python tests/preflight_child.py planted levers|screen                 # a planted variant / side rule / input
    python tests/preflight_child.py budget  levers                        # Q-238b: the sample over a planted budget

S1 absent is `survey_route_world.s1_absent` (a fresh temporary path, whatever `results/` holds); stood in,
`s1_loaded` (the tests' k ranges). Prints one JSON line last."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import time
from pathlib import Path

T0 = time.perf_counter()
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import survey_route_world as RW  # noqa: E402

from extended import day_calendar as DC  # noqa: E402
from extended import search_cut as SC  # noqa: E402

RUNNERS = {"stop_columns": "identity/stop_column_check.py", "levers": "identity/topstep_fast_levers_identity.py",
           "screen": "identity/screen_identity.py"}
STUB_EXIT = 97
BAND = "market,state,narrow_ticks,wide_ticks\nNQ,combine,40,160\n"


def _stub(*_a, **_k):
    raise SystemExit(STUB_EXIT)


def _load(which: str):
    spec = importlib.util.spec_from_file_location(f"preflight_child_{which}", ROOT / RUNNERS[which])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    SC.authorise = _stub
    SC.cut = _stub
    DC.load_sources = _stub
    if which == "stop_columns":
        mod.baselines_part = _stub
        mod.designs_part = _stub
    if which == "screen":                              # the Q-264 red team's m-4: the identity's space cites the map
        # and the stop reference, which only the map's clean run writes; on the toys the box stands in for them, as
        # `s1_loaded` stands in for S1 (the uncited refusal: tests/test_survey_screen.py)
        mod.SPACE_PARAMS = {k: v for k, v in mod.SPACE_PARAMS.items() if k not in ("resolution", "stops")}
    return mod


def _main(mod, argv) -> int:
    try:
        return int(mod.main(argv))
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 1


def _tree(root: Path, rels) -> Path:
    for rel in rels:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(BAND if rel.endswith("stop_band.csv") else "x\n", encoding="utf-8")
    return root


def missing(which: str) -> dict:
    mod = _load(which)
    t = time.perf_counter()
    with RW.s1_absent():
        rc = _main(mod, [])
    return {"exit": rc, "main_s": round(time.perf_counter() - t, 2)}


def holds(which: str) -> dict:
    mod = _load(which)
    with tempfile.TemporaryDirectory(prefix="q245_pf_") as d, RW.s1_loaded():
        pf = mod.preflight(root=_tree(Path(d), mod.INPUTS))
        mod.INPUTS = ()                                # main reads its own ROOT: no input checked there
        only = _main(mod, ["--preflight"])
        full = _main(mod, [])                          # holds: the run goes on to the first stub
    return {"pf": pf, "preflight_exit": only, "run_exit": full,
            "count": len(mod.VARIANTS) if which == "levers" else mod.SAMPLE + 2}


def planted(which: str) -> dict:
    mod = _load(which)
    out = {}
    with tempfile.TemporaryDirectory(prefix="q245_pf_") as d, RW.s1_loaded():
        root = _tree(Path(d), mod.INPUTS[1:])
        out["missing_input"] = mod.INPUTS[0]
        out["pf_input"] = mod.preflight(root=root)
        root = _tree(root, mod.INPUTS[:1])
        if which == "levers":
            mod.VARIANTS["planted"] = {"A12": 99}
            out["pf_plant"] = mod.preflight(root=root)
        else:
            out["pf_plant"] = mod.preflight(root=root, side_rules={"rl3": "fade"})   # P-14's rule withdrawn
    return out


def budget(which: str) -> dict:
    """Q-238b: the levers identity's sample over a budget planted below it -- the pre-flight names the sample, and
    `--preflight` and a run each exit 1 before any stub."""
    if which != "levers":
        raise SystemExit(f"the budget mode is the levers identity's, not {which!r}")
    mod = _load(which)
    with tempfile.TemporaryDirectory(prefix="q245_pf_") as d, RW.s1_loaded():
        mod.MAX_LANE_SESSIONS = 1
        pf = mod.preflight(root=_tree(Path(d), mod.INPUTS))
        mod.INPUTS = ()                                # main reads its own ROOT: no input checked there
        only = _main(mod, ["--preflight"])
        t = time.perf_counter()
        full = _main(mod, [])
        main_s = round(time.perf_counter() - t, 2)
    return {"pf": pf, "preflight_exit": only, "run_exit": full, "main_s": main_s}


def main(mode: str, which: str) -> int:
    out = {"mode": mode, "which": which,
           **{"missing": missing, "holds": holds, "planted": planted, "budget": budget}[mode](which)}
    out["child_s"] = round(time.perf_counter() - T0, 2)
    print(json.dumps(out, sort_keys=True, default=str), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))

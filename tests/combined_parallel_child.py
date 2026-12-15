"""Q-299's child process for `tests/test_combined_parallel.py`: the combined survey's run (`scripts/
combined_survey_run.py`'s `run`) on the synthetic world (`tests/combined_parallel_world.py`), every folder a temporary
one -- serial, in parallel, killed and resumed -- and the flatten smoke and the real reader's construction on the toy
world (`tests/combined_part2_child.py`'s). Never the bar store, never an outcome. Prints one JSON line last.

    python tests/combined_parallel_child.py pregate --tmp T                 # the pre-gate rows of the world
    python tests/combined_parallel_child.py plain --tmp T --out O [--world-kw JSON]   # no wrapper: the serial bytes
    python tests/combined_parallel_child.py run --tmp T --out O [--workers 2] [--resume SHA|self] [--kill-after N]
        [--commit C] [--world-kw JSON] [--smoke-fail] [--no-pregate] [--run-id ID --ledger L --plant-read]
    python tests/combined_parallel_child.py smoke                           # the flatten smoke on the toy world
    python tests/combined_parallel_child.py realbuild                       # the real reader's construction, stubbed
    python tests/combined_parallel_child.py engine                          # m-7: the toy EngineReader at 1 and 2 workers
    python tests/combined_parallel_child.py openrun --tmp T                 # m-2: an open run refuses a new one

`--run-id` sets the run id (`extended.RUN_ID_ENV`) a clean run would; `--ledger` a temporary read ledger the run counts;
`--plant-read` a ledger line written by the smoke (a construction's read, before the old count's start) under the run id.

`--kill-after N` kills the run after its N-th journal record (`tests/survey_parallel_child.kill_after`: a torn record
left, `os._exit`, no handler run). Each run's once-record and checkpoints live in its own `--out`'s parent folder.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")

DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
CRASHED, REFUSED = 5, 3


def script():
    s = importlib.util.spec_from_file_location("_combined_survey_run", ROOT / "scripts" / "combined_survey_run.py")
    mod = importlib.util.module_from_spec(s)
    sys.modules[s.name] = mod
    s.loader.exec_module(mod)
    return mod


def sha() -> str:
    return hashlib.sha256(DRAFT.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def writer(df, name, *, script, seed, parameters, results_dir, **kw):
    d = Path(results_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.csv"
    if p.exists():
        raise FileExistsError(f"{p} exists: a result is never overwritten")
    p.write_bytes(df.to_csv(index=False, lineterminator="\n").encode("utf-8"))
    (d / f"{name}.csv.manifest.json").write_text(json.dumps({"script": script, "seed": seed, "parameters": parameters,
                                                             **kw}, sort_keys=True, default=str), encoding="utf-8")
    return p, None


def variants(rows, results_dir):
    p = Path(results_dir) / "variants.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    return p


def finish(inner, out, spec, base):
    """The playbook pages stood in (the engine's job is the toy-world tests'): a page and a design a finalist."""
    return ({f["cell"]: f"page of {f['cell']}\n" for f in out.finalists},
            {f["cell"]: {"cell": f["cell"], "carries": dict(f["carries"])} for f in out.finalists})


def _world(kw: str | None):
    import combined_parallel_world as PW

    return PW, (json.loads(kw) if kw else {})


def pregate(a) -> dict:
    import pandas as pd

    import combined_parallel_world as PW
    from extended import combined_pregate as PG

    rows = PG.rows(PW.reader().baselines("deciding"))
    t = Path(a.tmp)
    t.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=list(PG.ROW_KEYS)).to_csv(t / "pregate.csv", index=False, lineterminator="\n")
    return {"ok": True, "rows": len(rows)}


def plain(a) -> dict:
    """The serial run with no wrapper, no once-record and no checkpoint: the procedure over the bare reader, emitted --
    the bytes every other mode must give."""
    import pandas as pd

    from extended import combined_pregate as PG
    from extended import combined_survey as CV

    S = script()
    PW, kw = _world(a.world_kw)
    rd = PW.reader(**kw)
    spec = CV.load_spec(DRAFT.read_bytes())
    pre = PG.from_rows(pd.read_csv(Path(a.tmp) / "pregate.csv", float_precision="round_trip").to_dict("records"))
    rec = S.Recorder(rd)
    out = CV.run_procedure(rec, spec, go_row="E-999", pre_gate=pre)
    pages, carried = finish(rd, out, spec, {})
    S.emit(out, rec, spec=spec, sha=sha(), params={"task": "tests"}, pages=pages, carried=carried, writer=writer,
           variants_writer=variants, results_dir=Path(a.out), seed=0)
    return {"ok": True, "finalists": len(out.finalists), "exit": out.exit, "counts": out.counts}


def run(a) -> dict:
    S = script()
    from extended import survey_parallel as SPL

    if a.kill_after is not None:
        import survey_parallel_child as SPC

        SPC.kill_after(SPL, a.kill_after)
    PW, kw = _world(a.world_kw)
    home = Path(a.out).parent
    s = sha()
    resume = {None: None, "self": s}.get(a.resume, a.resume)

    def bad_smoke(inner):
        raise RuntimeError("planted: the flatten smoke fails")

    def reading_smoke(inner):                            # m-3: a construction's read, before the procedure
        from extended import RUN_ID_ENV

        with open(a.ledger, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"who": {"run_id": os.environ.get(RUN_ID_ENV)}, "what": "planted read"}) + "\n")
        return {"smoke": "planted read"}

    if a.run_id:
        from extended import RUN_ID_ENV

        os.environ[RUN_ID_ENV] = a.run_id

    pg = Path(a.tmp) / ("none.csv" if a.no_pregate else "pregate.csv")
    code = S.run({"sha": s, "base": {}, "base_sha256": "b" * 64}, declaration=DRAFT, go_row="E-999", pre_gate=pg,
                 map_path=Path(a.tmp) / "map.csv", map_sha256="0" * 64, workers=a.workers, resume=resume,
                 part=PW.part(**kw), writer=writer, variants_writer=variants, results_dir=Path(a.out),
                 once=home / "once" / "combined_survey_once.jsonl", checkpoints=home / "ck",
                 process={"commit": a.commit, "entry_sha256": "e" * 64},
                 smoke=bad_smoke if a.smoke_fail else (reading_smoke if a.plant_read else None), finish=finish,
                 ledger=Path(a.ledger) if a.ledger else None)
    return {"ok": True, "code": code}


def smoke(a) -> dict:
    """Q-299 (3) on the toy world: the smoke holds, keeps nothing it read (not `baseline_flatten`'s cache), keeps the
    bundles a caller supplied and drops those it built; it reads the stress's protocol cut to one start and two seed
    indices; a flatten bundle built under another rule refuses (before any once-record)."""
    from types import SimpleNamespace as NS

    import combined_part2_child as P2
    from extended import combined_baselines as CB
    from extended import combined_engine as CE
    from extended import combined_news as CN
    from extended import combined_space as CSP
    from extended import combined_survey as CV
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    problems: list[str] = []
    rule, m3 = P2._news()
    w = P2.RDC.world()
    d = P2.RDC.toy(P2.RDC._W["sp"])
    spec = CV.load_spec(DRAFT.read_bytes())
    dof = CE.CSP.design_of
    CE.CSP.design_of = lambda cell, base, *x: d
    out: dict = {}
    try:
        def reader(bundles):
            rn = P2._runner(w, rule, m3, bundles=bundles)
            return CE.EngineReader(rn, spec, P2._Sc(), base_design=d, gate=lambda v: None, gate_keys=(),
                                   news_ctx=P2._toy_ctx(), schedule_of=SP.make_schedule())
        toy = P2._toy_bundles(w)
        rd = reader(toy)
        p = CE.smoke_protocol(rd)
        st = RD.starts_of(rd.rn.world.dates, p)
        if tuple(p.seeds) != tuple(spec.sizes["deciding"][0][:CE.SMOKE_SEEDS]) or len(st) != 1:
            problems.append(f"the smoke's protocol: seeds {p.seeds}, {len(st)} starts")
        got = CE.flatten_smoke(rd)
        if got.get("smoke") != "holds" or got.get("baselines") != sorted(CB.SIX) or not got.get("bundles_kept"):
            problems.append(f"the smoke on supplied bundles: {got}")
        if rd._baseline_flatten is not None or CN.FLATTEN not in rd.rn._rule_bundles:
            problems.append("the smoke kept a reading, or dropped the bundles a caller supplied")
        out["smoke"] = got
        # bundles the smoke builds itself (the real run's case) are dropped after it; the builder stood in
        built = []
        h4 = NS(build_rule_bundle=lambda b, news_rule, last_day: built.append(b) or toy[news_rule.mode][b])
        rd2 = reader({CN.HOLD: toy[CN.HOLD]})
        h0 = RD.h4_runner
        RD.h4_runner = lambda *x, **k: h4
        try:
            got2 = CE.flatten_smoke(rd2)
        finally:
            RD.h4_runner = h0
        if got2.get("smoke") != "holds" or sorted(built) != sorted(CB.REGISTERED) or \
                CN.FLATTEN in rd2.rn._rule_bundles or got2.get("bundles_kept"):
            problems.append(f"the smoke's own bundles: built {built}, kept {sorted(rd2.rn._rule_bundles)}, {got2}")
        # planted: the flatten bundles built under the hold rule -- refused at the smoke, never at the run's end
        rd3 = reader({CN.HOLD: toy[CN.HOLD], CN.FLATTEN: toy[CN.HOLD]})
        try:
            CE.flatten_smoke(rd3)
            problems.append("a flatten bundle built under the hold rule is not refused by the smoke")
        except CE.EngineRefused as e:
            out["planted"] = str(e)[:400]
        # a stand-in reader (no bundles) records it was not read
        if not str(CE.flatten_smoke(NS(rn=None)).get("smoke", "")).startswith("not read"):
            problems.append("a stand-in reader's smoke does not say it was not read")
        # the deciding flatten stress after a smoke reads what it read before (the smoke changes no state it reads) --
        # on the light protocol (`combined_part2_child._light`): under the one band from the cost floor (Q-299 fix
        # round 1) the toy route trades, so the stress at the full deciding size is no longer a quick runner refusal
        sp0 = CE.size_protocol
        CE.size_protocol = lambda s_, size: P2._light(w)
        try:
            rd4 = reader(P2._toy_bundles(w))
            a_ = rd4.flatten_stress(CSP.Cell(2000.0, "table", "off", 1))
            rd5 = reader(P2._toy_bundles(w))
            CE.flatten_smoke(rd5)
            b_ = rd5.flatten_stress(CSP.Cell(2000.0, "table", "off", 1))
        finally:
            CE.size_protocol = sp0
        if a_.get("refused") or not a_.get("baselines"):
            problems.append(f"the light stress did not read (the state check would be vacuous): {a_.get('refused')}")
        if json.dumps(a_, sort_keys=True, default=str) != json.dumps(b_, sort_keys=True, default=str):
            problems.append("the flatten stress after a smoke differs from one without it")
    finally:
        CE.CSP.design_of = dof
    return {"ok": not problems, "problems": problems, **out}


def realbuild(a) -> dict:
    """Q-299 (2): the run's reader built by `combined_engine.real_reader` through its part (W42-R2's rule, objective and
    calendar stood in: the construction's wiring under test, no results file read), its world not loaded."""
    from types import SimpleNamespace as NS

    from extended import combined_engine as CE
    from extended import combined_news as CN
    from extended import survey as SV
    from extended import survey_parallel as SPL

    problems: list[str] = []
    saved = SV._wave42, SV.load_objective, SV.load_calendar
    SV._wave42 = lambda: NS(composite_per_seed=None)
    SV.load_objective = lambda W: NS(values={}, delta=0.05, values_sha256="v" * 64, limits=(), floor=0.0)
    SV.load_calendar = lambda W, values: NS(sessions_left=lambda d: 1)
    try:
        part = CE.real_part(DRAFT.as_posix(), {"x.on": "on", "y": 1.5})
        if part["factory"] != "extended.combined_engine:real_reader" or part["kwargs"]["base"] != {"x.on": "on",
                                                                                                    "y": 1.5}:
            problems.append(f"the part {part}")
        rd = CE.build_reader(part)
        if not isinstance(rd, CE.EngineReader) or not isinstance(rd.rn, CE.CombinedRunner):
            problems.append(f"built {type(rd).__name__}")
        if rd.rn.news_rule.mode != CN.HOLD or rd.no_harm is None or rd.gate is None or rd.base != part["kwargs"]["base"]:
            problems.append("the reader's rule, no-harm floor, gate or base")
        if not SPL.lazy_world(rd.rn):
            problems.append("the construction loaded the world")
        if CE.reader_params(rd).get("objective_values_sha256") != "v" * 64:
            problems.append(f"the reader's parameters {CE.reader_params(rd)}")
        try:
            CE.build_reader({"factory": "no_colon"})
            problems.append("a part without module:callable is not refused")
        except CE.EngineRefused:
            pass
    finally:
        SV._wave42, SV.load_objective, SV.load_calendar = saved
    return {"ok": not problems, "problems": problems}


def _canon(x):
    """Plain, exact and ordered: the identity's bytes (a float by its repr, an array by its dtype, shape and bytes)."""
    import dataclasses

    import numpy as np

    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return ["dc", type(x).__qualname__, [[f.name, _canon(getattr(x, f.name))] for f in dataclasses.fields(x)]]
    if isinstance(x, np.ndarray):
        return ["nd", str(x.dtype), list(x.shape), x.tobytes().hex() if x.dtype != object else _canon(x.tolist())]
    if isinstance(x, np.generic):
        return ["np", str(x.dtype), repr(x.item())]
    if isinstance(x, dict):
        return ["map", [[str(k), _canon(v)] for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))]]
    if isinstance(x, (list, tuple)):
        return ["seq", [_canon(v) for v in x]]
    if isinstance(x, float):
        return ["f", repr(x)]
    if isinstance(x, (str, int, bool)) or x is None:
        return x
    if hasattr(x, "__dict__"):
        return ["obj", type(x).__qualname__, _canon(dict(vars(x)))]
    return ["repr", repr(x)]


def engine(a) -> dict:
    """Q-299 fix round 1 (m-7): `combined_engine.EngineReader` itself on the toy world (`combined_parallel_world.
    toy_engine`) -- the bare reader, `CachedReader` at one worker and at two (prefetched and sent) read the same calls
    and give the same values, `beside` and `baseline_beside`, byte for byte; the calls cover **the cached baselines**
    (a size's baselines read twice: the second served from the reader's cache, its entry untouched) and **a runner's
    refusal** (a cell refused at the deciding size: `beside` keeps its screen entry); a worker's record of each untouched
    entry is None (`_work_reader`, in this process)."""
    import copy

    import combined_parallel_world as PW
    from extended import combined_engine as CE
    from extended import combined_space as CSP
    from extended import combined_survey as CV

    problems: list[str] = []
    c1, c2 = CSP.Cell(2000.0, "table", "off", 1), CSP.Cell(1500.0, "table", "off", 2)
    refuse = [(CV.cell_id(c1), "deciding")]
    part = PW.toy_engine_part(refuse)
    calls = [("baselines", ("screen",)), ("cell", (c1, "screen")), ("cell", (c2, "screen")),
             ("baselines", ("deciding",)), ("cell", (c1, "deciding")), ("baselines", ("deciding",)),
             ("cell", (c2, "deciding"))]
    # the bare reader
    rd = CE.build_reader(part)
    bare, snap = [], None
    for i, (m, args) in enumerate(calls):
        bare.append(getattr(rd, m)(*args))
        if i == 2:
            snap = copy.deepcopy(rd.beside[CV.cell_id(c1)])
    want = _canon([bare, rd.beside, rd.baseline_beside])
    if not str(bare[4].refused or "").startswith("runner: planted (m-7)"):
        problems.append(f"the planted runner refusal did not refuse: {bare[4].refused!r}")
    if _canon(rd.beside[CV.cell_id(c1)]) != _canon(snap):
        problems.append("the runner's refusal moved the cell's beside entry")
    if bare[5] is not bare[3]:
        problems.append("the second deciding baselines were not served from the reader's cache")
    if set(rd.baseline_beside) != {"screen", "deciding"} or set(rd.beside) != {CV.cell_id(c1), CV.cell_id(c2)}:
        problems.append(f"the bare reader's beside: {sorted(rd.beside)}, {sorted(rd.baseline_beside)}")
    out: dict = {}
    for workers in (1, 2):
        cr = CE.CachedReader(CE.build_reader(part), part=part, workers=workers, log=lambda s_: None)
        try:
            if workers > 1:
                cr.prefetch([list(calls[:3]), list(calls[3:5])])
            got = [getattr(cr, m)(*args) for m, args in calls]
        finally:
            cr.close()
        out[workers] = dict(cr.counts)
        if _canon([got, cr.beside, cr.baseline_beside]) != want:
            problems.append(f"at {workers} worker(s) the values or beside differ from the bare reader's")
    if out[2]["prefetched"] < 5 or out[2]["sent"] < 1 or out[2]["computed"] != 0 or out[1]["computed"] != len(calls):
        problems.append(f"the calls were not read where they should be: {out}")
    # a worker's records, in this process: the untouched entries are None
    CE._WORKER["reader"] = CE.build_reader(part)
    try:
        rec = CE._work_reader([("baselines", ("deciding",)), ("baselines", ("deciding",)), ("cell", (c1, "screen")),
                               ("cell", (c1, "deciding"))])
    finally:
        CE._WORKER.pop("reader", None)
    sides = [r[1][1] if r[0] == "ok" else None for r in rec]
    if [r[0] for r in rec] != ["ok"] * 4 or sides[0]["baseline_beside"]["deciding"] is None \
            or sides[1]["baseline_beside"] != {"deciding": None} or sides[2]["beside"][CV.cell_id(c1)] is None \
            or sides[3]["beside"] != {CV.cell_id(c1): None}:
        problems.append(f"a worker's records of the untouched entries: {[r[0] for r in rec]}")
    return {"ok": not problems, "problems": problems, "counts": out}


def openrun(a) -> dict:
    """Q-299 fix round 1 (m-2): a once-recorded combined run neither ended nor closed refuses every new combined run,
    under any declaration, at the preflight; the resume of that same run is allowed; a resume line does not close it,
    its checkpoint's end mark or a closing row does; the preflight on the draft names the refusal (and drops it when the
    open run is the one resuming)."""
    S = script()
    t = Path(a.tmp)
    problems: list[str] = []
    ck = t / "ck"
    one, two = "a" * 64, "b" * 64
    once = t / "o1" / "combined_survey_once.jsonl"
    once.parent.mkdir(parents=True)
    once.write_text(json.dumps({"declaration_sha256": one, "run_id": "r@1"}) + "\n", encoding="utf-8")
    if S.open_runs(once, ck) != [one]:
        problems.append(f"an opened run is not open: {S.open_runs(once, ck)}")
    for sha_, resuming, refused in ((two, False, True), (two, True, True), (one, True, False), (one, False, True)):
        got = S.open_run_problems(once, ck, sha_, resuming)
        if bool(got) is not refused or (got and "m-2" not in got[0]):
            problems.append(f"open_run_problems({sha_[:1]}, resuming={resuming}): {got}")
    with open(once, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"declaration_sha256": one, "resume": True, "run_id": "r@2"}) + "\n")
    if S.open_runs(once, ck) != [one]:
        problems.append("a resume line closed the run")
    (ck / one).mkdir(parents=True)
    (ck / one / "ended.json").write_text("{}", encoding="utf-8")
    if S.open_runs(once, ck) != []:
        problems.append("the checkpoint's end mark does not close the run")
    once2 = t / "o2" / "combined_survey_once.jsonl"
    once2.parent.mkdir(parents=True)
    once2.write_text(json.dumps({"declaration_sha256": two}) + "\n", encoding="utf-8")
    line = json.loads(S.closing_row(once2, two, "E-999"))
    if S.open_runs(once2, ck) != [] or line.get("closed") != "E-999":
        problems.append(f"a closing row does not close the run: {S.open_runs(once2, ck)}")
    # the preflight on the draft (light: no pin, no go row, no pre-gate, no map -- refused on those too)
    once3 = t / "o3" / "combined_survey_once.jsonl"
    once3.parent.mkdir(parents=True)
    once3.write_text(json.dumps({"declaration_sha256": sha()}) + "\n", encoding="utf-8")
    kw = dict(lock=False, decisions_text="", results_dir=t, checkpoints=ck)
    pf = S.preflight(DRAFT, "E-1", t / "none.csv", t / "map.csv", "0" * 64, once=once, **kw)
    if any("m-2" in p_ for p_ in pf["problems"]):
        problems.append(f"an ended run refuses the preflight: {pf['problems']}")
    pf = S.preflight(DRAFT, "E-1", t / "none.csv", t / "map.csv", "0" * 64, once=once3, **kw)
    if pf["holds"] or not any("m-2" in p_ for p_ in pf["problems"]):
        problems.append(f"an open run does not refuse the preflight: {pf['problems']}")
    pf = S.preflight(DRAFT, "E-1", t / "none.csv", t / "map.csv", "0" * 64, once=once3, resuming=True, **kw)
    if any("m-2" in p_ for p_ in pf["problems"]):
        problems.append(f"the open run's own resume is refused: {pf['problems']}")
    with open(once3, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"declaration_sha256": two}) + "\n")
    pf = S.preflight(DRAFT, "E-1", t / "none.csv", t / "map.csv", "0" * 64, once=once3, resuming=True, **kw)
    if not any("m-2" in p_ and two[:12] in p_ for p_ in pf["problems"]):
        problems.append(f"another declaration's open run does not refuse a resume: {pf['problems']}")
    return {"ok": not problems, "problems": problems}


COMMANDS = {"openrun": openrun, "pregate": pregate, "plain": plain, "run": run, "smoke": smoke, "realbuild": realbuild, "engine": engine}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=list(COMMANDS))
    ap.add_argument("--tmp")
    ap.add_argument("--out")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--resume")
    ap.add_argument("--kill-after", type=int)
    ap.add_argument("--commit", default="c0")
    ap.add_argument("--world-kw")
    ap.add_argument("--smoke-fail", action="store_true")
    ap.add_argument("--no-pregate", action="store_true")
    ap.add_argument("--run-id")
    ap.add_argument("--ledger")
    ap.add_argument("--plant-read", action="store_true")
    a = ap.parse_args(argv)
    from extended import survey_parallel as SPL

    try:
        out = COMMANDS[a.command](a)
    except SPL.WorkerCrashed as e:
        print(json.dumps({"ok": False, "crashed": str(e)[:500]}), flush=True)
        return CRASHED
    except Exception as e:                                  # noqa: BLE001 -- the run's refusal, reported
        print(json.dumps({"ok": False, "refused": type(e).__name__, "message": str(e)[:1500],
                          "notes": list(getattr(e, "__notes__", []))}), flush=True)
        return REFUSED
    print(json.dumps(out, default=str), flush=True)
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

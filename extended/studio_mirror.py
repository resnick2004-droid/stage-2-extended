"""Q-305 (#15, E-422): **the Campaign Studio spec that mirrors our engine** for a checkpoint export's design, every
field read from the engine's own settings, never typed, and checked field by field.

    python scripts/studio_mirror_spec.py <export folder> --log <the Studio's name for a journey's uploaded log> ...

**Where each value comes from.** The export's README names its design (a grid cell of the draft,
`combined_checkpoint.pick_cell`). Its job is built by the engine's own `survey_runner.job_args` on the design's keys
-- the draft's design-wide fixed levers (`grid.fixed`) and the cell's (`combined_space.design_keys`) -- the base job
(`survey_runner.base_job`: the verified ledger's rules, the registered sizing, the base draws) and the combined
runner's news keys (`combined_news.with_keys`). Light: no bar, no world, no route (the slot levers -- the stop band, the
triggers -- are the export's trades themselves, already in the log). Each Studio field is then read from that job:

* the protocol (`draws.protocol`): the two legs' R and dollars, the funded seats, the payout path, the payout fraction
  and kept balance, and its parameters (`survey_runner.PROTOCOL_PARAMS`: need-aware exits; A3's consistency cap);
  a parameter the protocol does not carry is the vendored engine's default, read from the vendored source
  (`vendor/stage2/propedge/campaign/lockstep.py`: `seat_frees`, `no_trade_standard_path_only`,
  `decision_inputs_cents`);
* the risk policy (`path.risk_policy`, as the vendored `RiskPolicy.as_dict` writes it): **one trade per account per
  day** (`max_trades` 1 on every trading leaf; a no-trade leaf's 0 kept), the per-phase R from the design (its leaves'
  `rr`), and **the paid phase the registered table's paid branch** (`survey_runner.paid_node` at the funded R after
  the opening and one trade a day, held equal to the policy's own);
* the path (`path`): `max_concurrent_combines`, `max_total_accounts`, `purchase_budget`; a path argument the job does
  not pass is the vendored `simulate_lockstep_path`'s default (`reset_failed_combines`, `activation_timing`,
  `payout_timing`), read from its signature;
* the draws (`draws`): the allocation, the routing (`route_able`), `one_at_a_time`, `hold_to_own_exit`, the
  cross-account rule, the flip stream, and the sizing (`sizing`: its mode, headroom, stand-aside and room cap);
* the conduct model (`base.conduct`): the Responsible Trading Program and the denial probability; the payout method
  (`survey_runner.HELD_CELLS["A21"]`);
* the router's clock (`router_clock_offset_min` 1): the export stamps each entry at its fill bar's open, the bar's end
  less a minute (`studio_export.build_log`), the Studio's SD-27 mirror of a Stage 2 export;
* the Combine exit rules (`need_aware_exits`, `consistency_cap_exits`) and the routing's holds (`one_at_a_time`,
  `hold_to_own_exit`) need the log's outcomes and exits at several R: they are set from the engine only when the
  export carries Q-305 #14's per-R columns, and otherwise the Studio's own validation refuses them -- the script then
  fails, as it fails on any problem.

**What the Studio cannot mirror** is listed beside, each with its engine source (`DIFFERENCES`): the fee re-pricing at
the contracts held (the log carries no `fee_per_micro`; its net dollars carry the engine's fee at the engine's size),
M3's news stand-asides (the export's `_stand_asides.csv`), the news rule's windows, A8's stop-buying-when-queued, A10
and A12's levers, the paid table's R (the engine reads its dollars only), the bankroll (the Studio's run is
unconstrained and reports the bankroll it needed).

**Q-305b: the design's real job.** The job is built through the path `combined_engine.CombinedRunner.job` takes,
the account conventions included (`combined_conventions.apply` with the runner's own `conventions`, after the news
keys): the seat freed the same evening, the 4-5 PM CT request, the room cap on every phase, A3 `cap` with its margin,
M3 decided at routing, the crumb's close, the whole-tick placement, the regime scale. A convention with a Studio field
is that field; one without is a row `conventions.<key>` beside its difference (`DIFFERENCES`). `convention_problems`
holds every convention the declared conventions give (`expected_conventions`, computed from them, not from the job)
against the mirror, a missing or other value a problem.

**Q-306d: an export run under the solved table** (`combined_checkpoint.py --table`; its manifest's
`checkpoint_table.BLOCK_KEY`): the risk policy is that table, loaded and verified (`checkpoint_table.from_block`), and
the risk policy's rows name it, not `survey_runner.policy_for` / `survey_runner.paid_node`; the paid-table difference
is replaced by the table's payout choice, which the exported table does not carry (`TABLE_DIFFERENCES`).

**The check** (`check`): the spec POSTed to the Studio's `/api/validate` (`STUDIO_URL`; that endpoint only), once for
each `--log` given; any problem fails, and every field is listed with its value and its engine source.
"""
from __future__ import annotations

import inspect
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

TASK = "Q-305"
ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
STUDIO_URL = "http://127.0.0.1:8765"
STUDIO_TIMEOUT_S = 60
LOCKSTEP_REL = "vendor/stage2/propedge/campaign/lockstep.py"
#: the protocol parameters the vendored engine reads with a default (`lockstep.py`: `params.get(<key>, <default>)`)
PARAM_DEFAULTS = ("seat_frees", "no_trade_standard_path_only", "decision_inputs_cents")
#: the Studio fields that need the log's outcomes and exits at several R (`studio/specs.py` `validate_spec`)
NEEDS_PER_R = ("need_aware_exits", "consistency_cap_exits", "one_at_a_time", "hold_to_own_exit")
DIFFERENCES: tuple[tuple[str, str], ...] = (
    ("fee_schedule", "the registered sizing re-prices the fee at the contracts held (`sizing.fee_schedule`, D-324); the "
                     "log carries no fee_per_micro, so the Studio keeps the log's fee, the engine's at the engine's size"),
    ("M3", "the major-news floor's stand-asides (`combined_news.M3Draw`): not in the log; the export's "
           "`_stand_asides.csv` lists them"),
    ("news_rule", "the news rule's windows (`combined_news.NewsRule`): no trade enters inside one; the log holds only "
                  "the trades the rule let through"),
    ("A8", "stop_buying_when_queued (`survey_runner.A8_STOP_BUYING`): the vendored path argument; no Studio field"),
    ("A10/A12", "the house and reactivation levers (`survey_replay.levers_of`): no Studio field"),
    ("paid_rr", "the paid table's leaves carry the funded R after the opening (`survey_runner.paid_node`); the engine "
                "reads their dollars and their no-trade rule"),
    ("bankroll", "the engine's journey runs on the registered bankroll; the Studio's run is unconstrained and reports "
                 "the bankroll it needed"),
    # Q-305b: the design's account conventions (Q-304) the Studio has no field for (rows `conventions.<key>`)
    ("payout_timing", "Q-304 #12: the engine requests a payout 4-5 PM CT (`payout_timing` 4_to_5pm_ct, the request "
                      "day not excluded); the Studio's replay runs the vendored path's default (a request after 5 PM "
                      "CT, the next session the request day)"),
    ("margin", "Q-304 #7: the evaluation's consistency allowance and pass need carry the margin m "
               "(`combined_conventions.margin_class`); the Studio's consistency cap and need walk read 0.55 itself"),
    ("placeable", "Q-304 #8: the engine places a need-cut target and a floor-cut level at whole ticks and scales the "
                  "contracts to the cost floor (`combined_conventions.PlaceableRace`); the Studio's need walk closes "
                  "at the need on its carried R grid, and its room cut is the vendored one"),
    ("crumb_room", "Q-304 #9: a funded account whose room at a close is under one micro at the cost floor is closed "
                   "out of room (`combined_conventions.crumb_class`); the Studio has no such close"),
)


#: Q-306d: under the solved table, these replace `paid_rr` (the registered paid table is not the policy)
TABLE_DIFFERENCES: tuple[tuple[str, str], ...] = (
    ("table_payout", "the solved table's per-state payout choice (wait, half, max) is not in the exported policy (no "
                     "payout node, `state_policy.export_policy`): the engine and the Studio both request at the "
                     "protocol's payout_frac at every eligible close; the gap is in the export's manifest "
                     "(`checkpoint_table.payout_finding`)"),
)


class MirrorRefused(RuntimeError):
    """The mirror cannot stand behind an input: nothing is written."""


@dataclass
class Mirror:
    spec: dict[str, Any]
    fields: list[dict[str, Any]] = field(default_factory=list)
    differences: list[dict[str, str]] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


_README_CELL = re.compile(r"^Design (\S+) \(", re.M)


def export_cell(folder: Path | str) -> str:
    """The export's design (its README's cell id)."""
    p = Path(folder) / "README.txt"
    if not p.is_file():
        raise MirrorRefused(f"REFUSED: {p.parent} holds no README.txt naming its design")
    m = _README_CELL.search(p.read_text(encoding="utf-8"))
    if not m:
        raise MirrorRefused("REFUSED: the README names no design")
    return m.group(1)


def carries_per_r(folder: Path | str) -> bool:
    """Whether every journey log of the export carries the per-R columns (Q-305 #14; `studio_export.per_r_grid`)."""
    import pandas as pd

    from extended import studio_export as SE

    logs = [f for f in sorted(Path(folder).glob("zero-edge_*.csv"))
            if not f.name.endswith(("_days.csv", "_stand_asides.csv"))]
    if not logs:
        raise MirrorRefused(f"REFUSED: no journey log in {folder}")
    return all(bool(SE.per_r_grid(list(pd.read_csv(f, nrows=0).columns))) for f in logs)


def design_job(cell_id: str, declaration: Path | str = DRAFT) -> tuple[dict[str, Any], dict[str, Any], Any]:
    """(design, args, base): the design's keys (the draft's fixed design-wide levers and the cell's), its job's
    arguments by the engine's `survey_runner.job_args` with the combined runner's news keys, and the base job."""
    from extended import checkpoint_seeds as CKS
    from extended import combined_checkpoint as CK
    from extended import combined_conventions as CC
    from extended import combined_floor as CFL
    from extended import combined_news as CN
    from extended import combined_space as CSP
    from extended import combined_survey as CV
    from extended import survey_parts as SP
    from extended import survey_runner as RN

    spec = CV.load_spec(Path(declaration).read_bytes())
    cell = CK.pick_cell(spec, cell_id)
    design = {**dict(spec.raw["grid"]["fixed"]), **CSP.design_keys(cell)}
    # the base job's bankroll is no Studio field (the Studio's run is unconstrained, `DIFFERENCES`): not read
    base = RN.base_job(seed=int(CKS.issue(CKS.COIN_ROLE)), bankroll=math.inf)
    # Q-304 #7 (merge with Q-305): the family's A3 `cap` at one trade a session, as `CombinedRunner.job` passes it
    one = CSP.A3_CAP_ONE and design.get("A3") == CSP.A3_FIXED
    args, _, _ = RN.job_args(design, base, trades_per_day=1, phase_w=design.get(SP.PHASE_W_KEY),
                             dll=design.get(SP.DLL_KEY), funded_after=design.get(SP.FUNDED_AFTER_KEY),
                             paid=design.get(SP.PAID_KEY), **({"a3_cap_one": True} if one else {}))
    args = CN.with_keys(args, rule=CN.NewsRule.load(CN.HOLD), m3=CFL.m3_spec(), cap=CN.SHARED_CAP)
    # Q-305b: the design arms' account conventions, as `combined_engine.CombinedRunner.job` applies them after the news
    # keys (`combined_conventions.apply` with the runner's `conventions`, `combined_conventions.declared()`)
    args = CC.apply(args, design_conventions())
    return design, dict(args), base


def design_conventions() -> Any:
    """The conventions a design's job carries: `combined_engine.CombinedRunner.conventions`' own reading (read through
    the runner's property on a bare instance -- no world, no bar)."""
    from extended import combined_engine as CE

    return CE.CombinedRunner.conventions.fget(_Bare())


class _Bare:
    """A stand-in carrying only what `CombinedRunner.conventions` reads (its cache slot)."""

    _conventions = None


def param_default(key: str) -> Any:
    """A protocol parameter's vendored default, read from `lockstep.py`'s `params ... .get("<key>", <default>)`."""
    src = (ROOT / LOCKSTEP_REL).read_text(encoding="utf-8")
    m = re.search(r'\.get\("' + re.escape(key) + r'",\s*("([^"]*)"|True|False)\)', src)
    if not m:
        raise MirrorRefused(f"REFUSED: {LOCKSTEP_REL} reads no default for the protocol parameter {key!r}")
    tok = m.group(1)
    return m.group(2) if tok.startswith('"') else tok == "True"


def path_default(name: str) -> Any:
    """A path argument's vendored default (`simulate_lockstep_path`'s signature)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.lockstep import simulate_lockstep_path

    p = inspect.signature(simulate_lockstep_path).parameters.get(name)
    if p is None or p.default is inspect.Parameter.empty:
        raise MirrorRefused(f"REFUSED: simulate_lockstep_path has no default for {name!r}")
    return p.default


def _leaves(node: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    if node.get("type") == "fixed" or "risk" in node and "type" not in node:
        return [node]
    out: list[Mapping[str, Any]] = []
    for k in ("combine", "funded", "paid"):
        if isinstance(node.get(k), Mapping):
            out += _leaves(node[k])
    for t in node.get("tiers") or ():
        out += _leaves(t["policy"])
    return out


def build(folder: Path | str, *, log: str = "", declaration: Path | str = DRAFT, table: Path | str | None = None
          ) -> Mirror:
    """The mirror spec of the export in `folder` (the module docstring), its fields with their sources, the declared
    differences, and the problems found before any Studio call (a trading leaf off one trade a day, a paid branch
    that is not the registered one, a field that needs the per-R columns the export lacks)."""
    from extended import survey_parts as SP
    from extended import survey_runner as RN

    from extended import checkpoint_table as CT

    cell_id = export_cell(folder)
    per_r = carries_per_r(folder)
    design, args, base = design_job(cell_id, declaration)
    draws, path = args["draws"], args["path"]
    proto, sizing, pol = draws["protocol"], draws["sizing"], path["risk_policy"]
    blk = CT.export_block(folder)                                # Q-306d: the export ran under the solved table
    tid = None
    if blk is not None:
        try:
            tables, tid, pol = CT.from_block(blk, table)
        except CT.TableRefused as e:
            raise MirrorRefused(str(e)) from e
        tsrc = (f"the state solve's table {tid} (Q-306d: the export ran under --table; checkpoint_table.from_block on "
                f"{tables.csv.name}, its policies file's sha256 the result manifest's)")
    params = dict(getattr(proto, "params", None) or {})
    rows: list[dict[str, Any]] = []
    spec: dict[str, Any] = {"name": f"mirror {cell_id}", "log": str(log)}
    problems: list[str] = []

    def put(fld: str, value: Any, source: str) -> None:
        spec[fld] = value
        rows.append({"field": fld, "value": value, "source": source})

    put("allocation", str(draws["mode"]), "job draws['mode'] (survey_runner.BaseJob.draws)")
    put("routing", "able" if draws.get("route_able") else "default",
        "job draws['route_able'] (D-318; survey_runner.BaseJob.draws)")
    put("accounts", int(proto.max_concurrent_accounts), "protocol.max_concurrent_accounts (A6)")
    put("combine_rr", float(proto.combine_rr), "protocol.combine_rr (S2's evaluation w)")
    put("combine_risk", float(proto.combine_risk), "protocol.combine_risk (S3)")
    put("funded_rr", float(proto.funded_rr), "protocol.funded_rr (the funded w after the opening, Q-203c)")
    put("funded_risk", float(proto.funded_risk), "protocol.funded_risk (S4's opening)")
    put("payout_path", str(proto.payout_path), "protocol.payout_path (A5)")
    put("payout_frac", float(proto.payout_frac), "protocol.payout_frac (A19's declared reading 'max')")
    put("keep_balance", float(proto.keep_balance), "protocol.keep_balance")
    for k in PARAM_DEFAULTS:
        if k in params:
            put(k, params[k], f"protocol.params[{k!r}]")
        else:
            put(k, param_default(k), f"the vendored default ({LOCKSTEP_REL}: params.get({k!r}, ...)); the "
                                     "engine's protocol does not set it")
    for k in ("need_aware_exits", "consistency_cap_exits"):
        put(k, bool(params.get(k, False)), f"protocol.params[{k!r}] (survey_runner.PROTOCOL_PARAMS"
                                            + ("; A3" if k == "consistency_cap_exits" else "") + ")")
    put("sizing_mode", str(sizing.mode), "job draws['sizing'].mode (survey_runner.registered_sizing)")
    put("headroom", float(sizing.headroom_frac), "job draws['sizing'].headroom_frac (survey_runner.registered_sizing)")
    put("stand_aside", {str(k): {"min_risk_share": float(s), "floor_risk_per_contract": float(f)}
                        for k, s, f in (sizing.stand_aside or ())},
        "job draws['sizing'].stand_aside (D-272; survey_runner.registered_sizing)")
    put("room_cap", [str(k) for k in (sizing.room_cap or ())] or None,
        "job draws['sizing'].room_cap (D-313; survey_runner.registered_sizing)")
    put("fee_schedule", None, "not mirrored: see the differences (fee_schedule)")
    put("cross_account_rule", bool(draws.get("cross_account", False)), "job draws (no cross_account key: off)")
    put("flip", draws.get("flip"), "job draws['flip']")
    put("one_at_a_time", draws.get("one_at_a_time"), "job draws['one_at_a_time'] (D-429)")
    put("hold_to_own_exit", bool(draws.get("hold_to_own_exit", False)), "job draws['hold_to_own_exit'] (D-351)")
    put("router_clock_offset_min", 1, "studio_export.build_log: each entry stamped at its fill bar's open, the bar's end "
                                      "less a minute (the Studio's SD-27 mirror of a Stage 2 export)")
    put("max_concurrent_combines", int(path["max_concurrent_combines"]), "job path['max_concurrent_combines'] (A7)")
    put("max_total_accounts", path.get("max_total_accounts"), "job path['max_total_accounts'] (survey_runner.JOINT_CAP)")
    pb = path.get("purchase_budget")
    put("purchase_budget", None if pb is None else [int(pb[0]), int(pb[1])],
        "job path['purchase_budget'] (A11, RD-05's month in sessions)")
    for k in ("reset_failed_combines", "activation_timing"):
        if k in path:
            put(k, path[k], f"job path[{k!r}]")
        else:
            put(k, path_default(k), f"the vendored simulate_lockstep_path default ({k}); the job does not pass it")
    put("payout_method", str(RN.HELD_CELLS["A21"]), "survey_runner.HELD_CELLS['A21']")
    conduct = base.conduct
    put("enforcement_p", float(getattr(conduct, "enforcement_p", 0.0)), "survey_runner.base_job: the conduct model "
                                                                        "(0 % denial at the verdict)")
    put("rtp", bool(getattr(conduct, "rtp", False)), "survey_runner.base_job: the conduct model (placement off)")
    put("bankroll_mode", "unconstrained", "not an engine setting: see the differences (bankroll)")
    put("brokerage_mode", "unconstrained", "not an engine setting: the Studio's single-account comparison, outside "
                                           "the journey; unconstrained, as the lead's base spec sets it (the Studio "
                                           "keeps no margin for MNQ in studio/margins.yaml)")
    put("seed", int(args["seed"]), "job args['seed'] (the base job's)")
    put("resample_paths", 0, "the replay only (the engine's journey is one path)")
    pdict = pol.as_dict()
    spec["risk_policy"] = pdict                                  # the tree in the spec; its row names it
    rows.append({"field": "risk_policy", "value": f"the engine's policy {pol.id} (the spec file)",
                 "source": "job path['risk_policy'].as_dict() (survey_runner.policy_for)" if tid is None
                 else f"{tsrc}, as_dict()"})
    if "payout_timing" in path:                                 # m-11: its own name, the table's `tsrc` kept
        timing, timing_src = path["payout_timing"], "job path['payout_timing']"
    else:
        timing, timing_src = (path_default("payout_timing"),
                              "the vendored simulate_lockstep_path default (payout_timing)")
    rows.append({"field": "payout_timing", "value": timing,
                 "source": timing_src + "; no Studio field: its replay runs the same vendored default"})
    # one trade per account per day: every trading leaf at max_trades 1
    leaves = _leaves(pdict["root"])
    bad = [str(lf.get("name")) for lf in leaves if lf.get("max_trades") not in (0, 1)]
    if not any(lf.get("max_trades") == 1 for lf in leaves):
        problems.append("the risk policy has no trading leaf")
    rows.append({"field": "max_trades", "value": 1, "source": "every trading leaf of the risk policy (A3 'one'; the "
                                                              "operator's one trade per account per day)"})
    if bad:
        problems.append(f"{len(bad)} trading leaves are not one trade a day, e.g. {bad[:3]}")
    # the paid phase: the registered table's paid branch
    root = pdict["root"]
    if tid is not None:                                          # Q-306d: the table's own paid branch
        rows.append({"field": "risk_policy.paid", "value": "the solved table's paid branch",
                     "source": f"{tid}'s paid phase ({tsrc}); not survey_runner.paid_node"})
    elif design.get(SP.PAID_KEY) == RN.PAID_TABLE:
        want_paid = RN.paid_node(float(proto.funded_rr), 1).as_dict()
        rows.append({"field": "risk_policy.paid", "value": "the registered paid branch",
                     "source": f"survey_runner.paid_node(funded_rr, 1) on {RN.POLICY_FILE_REL} ({RN.POLICY_ID}); the "
                               f"design's {SP.PAID_KEY} = {RN.PAID_TABLE!r}"})
        if root.get("paid") != want_paid:
            problems.append("the policy's paid phase is not the registered table's paid branch (survey_runner.paid_node)")
    else:
        rows.append({"field": "risk_policy.paid", "value": root.get("paid") and "the funded after-opening leaf",
                     "source": f"the design reads no paid table ({SP.PAID_KEY} {design.get(SP.PAID_KEY)!r}; "
                               "survey_runner.policy_for)"})
    rrs = sorted({float(lf["rr"]) for lf in _leaves(root) if lf.get("rr") is not None})
    rows.append({"field": "risk_policy.rr", "value": rrs,
                 "source": "the design's per-phase w (S2 archetype, Q-203c; the policy's leaves)" if tid is None
                 else f"the leaves of {tid} ({tsrc})"})
    if not per_r:
        on = [k for k in NEEDS_PER_R if spec.get(k)]
        if on:
            problems.append(f"the engine runs {on}, which the Studio replays only from a log carrying each trade's "
                            "outcome and exit at several R (Q-305 #14's columns); this export carries none")
    # Q-305b: the design's account conventions (Q-304), each read from the job: a Studio field where the Studio has
    # one (seat_frees, room_cap, consistency_cap_exits, above), a row with its value beside the differences otherwise
    for k, (v, src) in convention_rows(args).items():
        rows.append({"field": f"conventions.{k}", "value": v, "source": src})
    from extended import combined_floor as CFL

    problems += convention_problems(Mirror(spec, rows), design_conventions(), m3_text(CFL.m3_spec()))
    diffs = DIFFERENCES if tid is None else tuple(d for d in DIFFERENCES if d[0] != "paid_rr") + TABLE_DIFFERENCES
    return Mirror(spec, rows, [{"what": a, "why": b} for a, b in diffs], problems)


#: Q-305b: the conventions a design's job carries that are Studio fields (the spec's key, the same name)
CONVENTION_SPEC_FIELDS = ("seat_frees", "room_cap", "consistency_cap_exits")
#: Q-305b: the conventions with no Studio field (rows `conventions.<key>`, each named in `DIFFERENCES` where the
#: Studio's replay differs)
CONVENTION_ROWS = ("payout_timing", "margin", "m3", "crumb_room", "placeable", "min_target_ticks", "regime",
                   "half_days", "scope")


def m3_text(spec: Any) -> Any:
    """M3's spec (`combined_news.M3Spec`) as plain words: its calendars and its minutes' sha256 (no minute shown)."""
    import hashlib

    if spec is None:
        return None
    mins = ",".join(str(int(x)) for x in getattr(spec, "minutes", ()))
    return {"decided": "at routing (Q-304 #6)", "calendars": [str(c) for c in getattr(spec, "calendars", ())],
            "minutes_sha256": hashlib.sha256(mins.encode()).hexdigest()}


def convention_rows(args: Mapping[str, Any]) -> dict[str, tuple[Any, str]]:
    """The conventions of a design's job with no Studio field (`CONVENTION_ROWS`), each (value, its engine source),
    read from the job itself."""
    from extended import combined_conventions as CC

    conv = CC.check(args.get(CC.KEY))
    path = args["path"]
    if conv is None:
        return {}
    timing = path["payout_timing"] if "payout_timing" in path else path_default("payout_timing")
    ccls, fcls = path.get("combine_account_cls"), path.get("funded_account_cls")
    k = "job args[combined_conventions.KEY]"
    return {"payout_timing": (timing, "job path['payout_timing'] (Q-304 #12)"),
            "margin": (getattr(ccls, "Q304_MARGIN", None),
                       "job path['combine_account_cls'].Q304_MARGIN (Q-304 #7, combined_conventions.margin_class)"),
            "m3": (m3_text(args.get("m3")), "job args['m3'] (Q-304 #6: M3 decided at routing)"),
            "crumb_room": (getattr(fcls, "Q304_CRUMB_ROOM", None),
                           "job path['funded_account_cls'].Q304_CRUMB_ROOM (Q-304 #9, combined_conventions.crumb_class)"),
            "placeable": (bool(conv.placeable), f"{k}.placeable (Q-304 #8)"),
            "min_target_ticks": (int(conv.min_target_ticks), f"{k}.min_target_ticks (Q-304 #8's cost floor)"),
            "regime": (bool(conv.regime), f"{k}.regime (Q-304 #13: carried by the log, h4_regime_scale)"),
            "half_days": (bool(conv.half_days), f"{k}.half_days (Q-304 #11, held off: E-430)"),
            "scope": (str(conv.scope), f"{k}.scope (E-429: the design's)")}


def expected_conventions(conv: Any, m3: Any) -> dict[str, Any]:
    """What the mirror must show of the conventions `conv` (`combined_conventions.Conventions`) with M3 `m3`
    (`m3_text`), as `combined_engine.CombinedRunner.job` applies them: computed from the conventions, not the job."""
    from extended import survey_runner as RN

    reg = tuple(getattr(RN.registered_sizing(RN.micro_tick_value()), "room_cap", None) or ())
    room = sorted({*reg, "combine", "funded"}) if conv.room_cap_funded else (sorted(reg) or None)
    from extended import combined_space as CSP

    return {"seat_frees": conv.seat_frees, "room_cap": room, "consistency_cap_exits": CSP.A3_FIXED == "cap",
            "payout_timing": conv.payout_timing, "margin": float(conv.margin) if float(conv.margin) > 0 else None,
            "m3": m3, "crumb_room": conv.crumb_room if conv.crumb else None, "placeable": bool(conv.placeable),
            "min_target_ticks": int(conv.min_target_ticks), "regime": bool(conv.regime),
            "half_days": bool(conv.half_days), "scope": str(conv.scope)}


def convention_problems(m: Mirror, conv: Any, m3: Any) -> list[str]:
    """Q-305b: every convention of the design's job (`expected_conventions`) against the mirror -- the spec's field
    where the Studio has one, else the row `conventions.<key>` -- each missing or other value a problem."""
    want = expected_conventions(conv, m3)
    rows = {r["field"]: r["value"] for r in m.fields}
    out = []
    for k, v in want.items():
        if k in CONVENTION_SPEC_FIELDS:
            have, where = (m.spec[k], "spec") if k in m.spec else (None, "")
            got = sorted(have) if k == "room_cap" and have is not None else have
        else:
            have = rows.get(f"conventions.{k}", _MISSING)
            got, where = (None if have is _MISSING else have), ("row" if have is not _MISSING else "")
        if not where:
            out.append(f"the convention {k!r} of the design's job is not in the mirror")
        elif not (got == v or (isinstance(v, float) and isinstance(got, float) and math.isclose(got, v))):
            out.append(f"the convention {k!r}: the design's job {v!r}, the mirror's {got!r} ({where})")
    return out


_MISSING = object()


def validate(spec: Mapping[str, Any], url: str = STUDIO_URL, timeout: float = STUDIO_TIMEOUT_S
             ) -> tuple[list[str] | None, str]:
    """The Studio's `/api/validate` on `spec`: (its problems, "") or (None, why it did not answer)."""
    import urllib.error
    import urllib.request

    body = json.dumps({"spec": dict(spec)}).encode("utf-8")
    req = urllib.request.Request(f"{url.rstrip('/')}/api/validate", data=body, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as fh:
            d = json.loads(fh.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return None, f"the Studio at {url} did not answer ({type(e).__name__})"
    return [str(x) for x in (d.get("problems") or [])], ""


def check(m: Mirror, logs: Sequence[str], url: str = STUDIO_URL) -> dict[str, Any]:
    """The mirror validated by the Studio for each log: {log: problems}; a Studio that does not answer is a problem."""
    out: dict[str, Any] = {}
    for lg in logs:
        probs, why = validate({**m.spec, "log": str(lg)}, url)
        out[str(lg)] = [why] if probs is None else probs
    return out


def report(m: Mirror, checked: Mapping[str, Sequence[str]]) -> str:
    """Plain words: every field with its value and its engine source, the differences, the problems."""
    lines = [f"# Studio mirror spec ({TASK})", "", f"Design {m.spec['name'][len('mirror '):]}.", "", "## Fields", ""]
    for r in m.fields:
        v = r["value"]
        shown = json.dumps(v, default=str)
        lines.append(f"- `{r['field']}` = {shown} -- {r['source']}")
    lines += ["", "## Not mirrored (the Studio has no equivalent)", ""]
    lines += [f"- {d['what']}: {d['why']}" for d in m.differences]
    lines += ["", "## Check", ""]
    lines += [f"- before the Studio: {p}" for p in m.problems] or ["- before the Studio: no problem"]
    for lg, probs in checked.items():
        lines.append(f"- `/api/validate` on {lg}: " + ("accepted" if not probs else "; ".join(probs)))
    return "\n".join(lines) + "\n"


__all__ = ["TASK", "STUDIO_URL", "PARAM_DEFAULTS", "NEEDS_PER_R", "DIFFERENCES", "MirrorRefused", "Mirror",
           "export_cell", "carries_per_r", "design_job", "param_default", "path_default", "build", "validate", "check",
           "report", "design_conventions", "CONVENTION_SPEC_FIELDS", "CONVENTION_ROWS", "m3_text", "convention_rows",
           "expected_conventions", "convention_problems"]

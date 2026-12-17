"""Q-306d: the solved state table as the checkpoint's risk policy (`scripts/combined_checkpoint.py --table`).

**What it does.** `load` reads the state solve's result (`results/state_solve.csv`, Q-306, E-422/E-440): the CSV passes
`extended.results.verify_result`, its manifest names the policies file (`parameters.policies_json`, read beside the
CSV) and its line-ending-free sha256 (`parameters.policies_sha256`, the `state_solve_inputs.sha256_file` convention);
the file is refused unless its hash is the manifest's (read, never typed), unless it holds exactly the manifest's
`tables`, and unless each policy loads through the vendored `RiskPolicy.from_dict` (which validates tier 1 conduct)
under its own id. Each table's `dp` row's `conduct_flags` must equal the vendored `RiskPolicy.conduct_flags()` of the
loaded policy (the CSV and the JSON describe one table). `select` picks the table for the cell's A14 and the run's
stop-width dial (`table_id`); an A14 or a dial with no table is refused.

**The walker's verdict (`walker_verdict`).** The survey's zero-edge walker reads a policy through
`survey_route.check_policy_reads` (`survey_runner.prepare`). Without a table it admits strategy leaves at one own w and
refuses collect leaves by name, and its race refuses a stretch exit; round 1 (`check_walker`) found every solved table
refused there. **Round 2 (the coordinator's ruling, E-384 (6)(a)): the walker's table mode**, switched on only by a
table installed (`install`): the route walks every row at every R of the table's grid (`survey_route.with_table`), the
policy check admits each strategy leaf at an R of that grid and each collect leaf (`_check_table_policy`), the
accounting admits any R of it, and the race (`three_way_baseline.TableMode`) sizes a room-sized leaf as the solve does
(`table_room_n`) and plays a collect leaf's stretch at the solve's whole-tick target (`table_collect`), both at the
solve's own cost a micro (`table_costs`: the verified input file the solve read; fix round, B-1) -- the engine's fee
still prices every P&L, its cost logged beside. The verdict runs the walker's own check on an empty route table under
the table's grid; `scripts/combined_checkpoint.py --table` refuses in its preflight, before the world is read, when it
fails, and refuses set 2 (A17's sizing is the table's, E-422 (5)), an A14=elected cell (m-1: `ELECTED_REFUSAL`,
deferred) and a table with a funded or paid room-sized leaf (m-4: `check_tested`). **The conventions (m-3, the lead's
ruling):** strategy trades keep Q-304's #8; a collect trade races with the E-237 fractional stop (`CONVENTIONS_NOTE`,
in the manifest block). **With no table installed** the walker's and the export's outputs are byte-identical to
cba1c06's (m-7: the claim's scope -- the four no-table paths of `tests/test_table_mode.py`; the audit's `audit.json`
is not covered: its `Terms` gained the election's `dll` and `std_cap`).

**The payout (`payout_finding`).** The exported table carries no payout node (the vendored `export_policy`): the walk
keeps the design's own payout rule (`lockstep.FundedAccount.trade_day`: at every eligible close the protocol's
`payout_frac` of min(the balance's share, the cap), taken when at least the minimum). The finding sets the solve's
own payout readouts beside it, computed from the result file: the `dp` row's `xfa_payouts_half` / `xfa_payouts_max`
(payouts an account by kind, by mass) and the `4_payout` readout's `share:none/half/max` weighted by `states` (a count
of states, every state of the band, eligible or not -- the file carries no mass for them). It is recorded in the
export's manifest; it is never carried into the walk (no new payout mechanics, the brief).

**The runner (`TableRunner`).** The checkpoint's runner whose design job carries the selected table as
`path["risk_policy"]` (`install`), its provenance naming it -- the cell's design only (the reading's control and the
baselines keep their own policies); the coin source, the seeds and every other key the checkpoint's own
(`checkpoint_seeds`).
"""
from __future__ import annotations

import dataclasses
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from extended import ROOT

TASK = "Q-306d"
#: the state solve's result, repository-relative (the lead's copy; a clean run supplies it)
DEFAULT_CSV_REL = "results/state_solve.csv"
#: the export manifest's, the checkpoint result's parameters' and the job provenance's key for the table block
BLOCK_KEY = "state_table"
PREFIX = "state_solve_"
#: the A14 levels the solve wrote a table for (`combined_space.A14_LEVELS`, held equal by the test)
A14_LEVELS = ("off", "elected")
#: the payout readout's choices (`state_solve.PAYOUT_CODES`' names)
PAYOUT_CHOICES = ("none", "half", "max")
READOUT_PAYOUT = "4_payout"
ENGINE_PAYOUT_RULE = ("vendor/stage2/propedge/campaign/lockstep.py FundedAccount.trade_day (:800-843): at every close "
                      "the account is eligible (Standard path: the winning days, and a profit since the last payout), "
                      "request = the protocol's payout_frac x min(payout_max_frac_of_balance x B, the cap), taken when "
                      "at least payout_min; the exported table carries no payout node (state_policy.export_policy)")
#: m-3 (the lead's ruling): the two conventions a table's export runs under
CONVENTIONS_NOTE = ("strategy trades keep Q-304's #8 (the need cut, the whole-tick floor level, the minimum target, the "
                    "contract rescale); a collect trade races at the solve's whole-tick target with the E-237 "
                    "fractional stop L = min(l, c - e - x_s), never rounded (#8 not applied)")
#: m-1 (the lead's ruling): an elected table is refused under --table for now -- deferred, never run
ELECTED_REFUSAL = ("A14=elected under --table is deferred: dll_election.ElectedDraw refuses every stretch call "
                   "(its __call__ and can_stretch), so the table's collect leaves would crash the run after the world "
                   "loads; only the A14=off tables are exported (the lead's ruling, Q-306d fix round)")
STRETCH_REFUSAL = ("extended/three_way_baseline.py RaceOver.__call__: 'the baseline race takes no stretch exit' -- a "
                   "collect trade is the draw's stretch mode (D-379)")
_FLAG = re.compile(r"policy '([^']*)', regime '([^']*)': (.*?)(?=; policy '|$)", re.S)


class TableRefused(RuntimeError):
    """The table cannot be stood behind (a hash, a missing table, a walker that cannot execute it)."""


def table_id(a14: str, dial: int) -> str:
    """The solve's table id for an A14 level and a stop-width dial setting (`state_solve_a14_<a14>_set<dial>`)."""
    if str(a14) not in A14_LEVELS:
        raise TableRefused(f"REFUSED ({TASK}): A14 {a14!r} has no solved table (levels {A14_LEVELS})")
    if isinstance(dial, bool) or not isinstance(dial, int):
        raise TableRefused(f"REFUSED ({TASK}): the dial setting is a whole number, got {dial!r}")
    return f"{PREFIX}a14_{a14}_set{int(dial)}"


@dataclass(frozen=True)
class Tables:
    csv: Path
    manifest: dict
    policies_json: Path
    policies_sha256: str
    policies: dict = field(default_factory=dict)        # id -> the vendored RiskPolicy
    raw: dict = field(default_factory=dict)             # id -> its dict as exported
    frame: Any = None                                   # the verified CSV

    @property
    def csv_sha256(self) -> str:
        return str(self.manifest.get("sha256", ""))


def load(csv_path: Path | str) -> Tables:
    """The state solve's tables, verified (the module docstring); refused otherwise."""
    from extended import results as XR
    from extended import state_solve_inputs as SI

    csv = Path(csv_path).resolve()
    if not csv.is_file():
        raise TableRefused(f"REFUSED ({TASK}): {csv} does not exist")
    ok, msg = XR.verify_result(csv)
    if not ok:
        raise TableRefused(f"REFUSED ({TASK}): the state solve's result fails its manifest check: {msg}")
    man = json.loads(Path(str(csv) + ".manifest.json").read_text(encoding="utf-8"))
    p = man.get("parameters") or {}
    rel, want, ids = p.get("policies_json"), p.get("policies_sha256"), p.get("tables")
    if not rel or not want or not ids:
        raise TableRefused(f"REFUSED ({TASK}): the manifest names no policies file, hash or tables")
    pj = csv.parent / Path(str(rel)).name               # written beside the CSV by the solve
    if not pj.is_file():
        raise TableRefused(f"REFUSED ({TASK}): the policies file {pj} is missing")
    got = SI.sha256_file(pj)
    if got != str(want):
        raise TableRefused(f"REFUSED ({TASK}): {pj.name} hashes {got}, the manifest's policies_sha256 is {want}")
    raw = json.loads(pj.read_text(encoding="utf-8"))
    if sorted(raw) != sorted(str(i) for i in ids):
        raise TableRefused(f"REFUSED ({TASK}): the policies file holds {sorted(raw)}, the manifest names {sorted(ids)}")
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import RiskPolicy

    pols = {}
    for k, d in raw.items():
        pol = RiskPolicy.from_dict(d)                    # validates tier 1 conduct
        if pol.id != k:
            raise TableRefused(f"REFUSED ({TASK}): the policy under {k!r} carries the id {pol.id!r}")
        pols[k] = pol
    frame = XR.read_result(csv, text=False)
    t = Tables(csv, man, pj, got, pols, raw, frame)
    for k, pol in pols.items():
        have = "; ".join(pol.conduct_flags())
        row = _dp_row(t, k)
        got = "" if row is None else str(row.get("conduct_flags", "") or "")
        if row is not None and (got if got != "nan" else "") != have:
            raise TableRefused(f"REFUSED ({TASK}): the dp row's conduct_flags for {k} are not the policy's own")
    return t


def select(t: Tables, a14: str, dial: int) -> tuple[str, Any]:
    """(the table id, its policy) for the cell's A14 and the dial setting; refused when the file has no such table."""
    tid = table_id(a14, dial)
    if tid not in t.policies:
        raise TableRefused(f"REFUSED ({TASK}): no solved table {tid!r} in {t.policies_json.name} (it holds "
                           f"{sorted(t.policies)})")
    return tid, t.policies[tid]


def _dp_row(t: Tables, tid: str) -> dict | None:
    f = t.frame
    if f is None or "section" not in f:
        return None
    r = f[(f["section"] == "dp") & (f["table"].astype(str) == tid[len(PREFIX):])]
    return None if r.empty else r.iloc[0].to_dict()


# ------------------------------------------------------------------------------------------------ the table's leaves


def _leaves(policy: Any) -> list[tuple[Any, frozenset]]:
    from propedge.campaign.risk_policy import PHASES

    return list(policy.root.leaves(frozenset(PHASES)))


def leaf_kind(leaf: Any, sentinel: float) -> str:
    """One leaf's action kind: abandon, no_trade (max_trades 0), collect, room_sized (the sentinel ask) or dollar."""
    if bool(getattr(leaf, "abandon", False)):
        return "abandon"
    if leaf.max_trades is not None and int(leaf.max_trades) == 0:
        return "no_trade"
    if str(leaf.source) == "collect":
        return "collect"
    if abs(float(leaf.risk) - float(sentinel)) < 1e-9:
        return "room_sized"
    return "dollar"


def room_sized_sentinel() -> float:
    """The solve's room-sized ask (`config/state_solve_v1.yaml` `room_sized_sentinel`, read)."""
    import yaml

    return float(yaml.safe_load((ROOT / "config" / "state_solve_v1.yaml").read_text(encoding="utf-8"))
                 ["room_sized_sentinel"])


def inventory(policy: Any, sentinel: float | None = None) -> dict[str, Any]:
    """Per phase: the leaves by action kind and the R the trading leaves ask for."""
    s = room_sized_sentinel() if sentinel is None else float(sentinel)
    out: dict[str, Any] = {}
    for leaf, phases in _leaves(policy):
        k = leaf_kind(leaf, s)
        for ph in sorted(phases):
            d = out.setdefault(ph, {"kinds": {}, "rr": set()})
            d["kinds"][k] = d["kinds"].get(k, 0) + 1
            if k in ("dollar", "room_sized") and leaf.rr is not None:
                d["rr"].add(float(leaf.rr))
    return {ph: {"kinds": dict(sorted(d["kinds"].items())), "rr": sorted(d["rr"])} for ph, d in sorted(out.items())}


def table_rs(policy: Any) -> list[float]:
    """The R the table's trading strategy leaves ask for, ascending (a collect leaf asks none: D-379)."""
    from extended import survey_route as SR

    return sorted({float(leaf.rr) for leaf, _ in SR._policy_leaves(policy)
                   if leaf.rr is not None and not leaf.abandon and leaf.max_trades != 0 and float(leaf.risk) > 0})


def walker_verdict(policy: Any) -> dict[str, Any]:
    """Whether the survey's walker can execute the table: its own `check_policy_reads` on an empty route table in the
    table mode, under the table's grid (the module docstring); `executable` False carries the refusal. `one_w` beside:
    the no-table walker's check at each R alone (round 1's reading: refused for every solved table)."""
    import pandas as pd

    from extended import survey_route as SR

    rrs = table_rs(policy)
    one_w: dict[str, str] = {}
    for w in rrs or [1.0]:
        stub = SR.RouteTrades(pd.DataFrame(), pd.DataFrame({"rr": []}), {}, (float(w),))
        try:
            SR.check_policy_reads(policy, stub)
            one_w[f"{w:g}"] = "admitted"
        except SR.RouteRefused as e:
            one_w[f"{w:g}"] = str(e)
    collect = any(str(leaf.source) == SR.COLLECT_SOURCE and not leaf.abandon and leaf.max_trades != 0
                  for leaf, _ in SR._policy_leaves(policy))
    grid = tuple(rrs) or (1.0,)
    stub = SR.RouteTrades(pd.DataFrame(), pd.DataFrame({"rr": []}), {}, grid, table_rs=grid)
    try:
        rep = SR.check_policy_reads(policy, stub)
    except SR.RouteRefused as e:
        return {"executable": False, "mode": "table", "rr": rrs, "refusals": {"table": str(e)}, "collect": collect,
                "one_w": one_w}
    return {"executable": True, "mode": "table", "w": None, "rr": rrs, "reads": len(rep.get("reads", [])),
            "collect_leaves": len(rep.get("collect", [])), "collect": collect, "refusals": {}, "one_w": one_w}


def check_walker(policy: Any, tid: str) -> dict[str, Any]:
    v = walker_verdict(policy)
    if not v["executable"]:
        raise TableRefused(f"REFUSED ({TASK}): the survey's walker cannot execute {tid} in its table mode: "
                           f"survey_route.check_policy_reads refuses ({v['refusals'].get('table', '')})")
    return v


#: the solve's config a table whose manifest names none was solved under (the four C tables: Q-306's v1)
CONFIG_DEFAULT = "config/state_solve_v1.yaml"


def config_of(t: "Tables | None") -> str:
    """m-22: the repository-relative config the table's solve ran (its manifest's `config`), `CONFIG_DEFAULT` where
    it names none (or no table is given)."""
    if t is None:
        return CONFIG_DEFAULT
    return str((t.manifest.get("parameters") or {}).get("config") or CONFIG_DEFAULT)


def _config(t: "Tables | None" = None) -> dict:
    """The solve's settings: with `t`, the config its manifest names (m-22: a v1b table read with v1b's), refused when
    that file is not in the repository or its line-ending-free sha256 is not the manifest's `config_sha256`; without,
    `CONFIG_DEFAULT`."""
    import yaml

    rel = config_of(t)
    path = ROOT / rel
    if not path.is_file():
        raise TableRefused(f"REFUSED ({TASK}, m-22): the table's solve config {rel} is not a file of this repository")
    if t is not None:
        from extended import state_solve_inputs as SI

        want = str((t.manifest.get("parameters") or {}).get("config_sha256") or "")
        if want and SI.sha256_file(path) != want:
            raise TableRefused(f"REFUSED ({TASK}, m-22): {rel} hashes {SI.sha256_file(path)}, the table's manifest "
                               f"names {want}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def table_costs(t: "Tables", dial: int) -> Any:
    """Q-306d fix round (B-1): the solve's cost a micro (`three_way_baseline.TableCosts`) for the dial setting, from
    the input file the solve read (`inputs.file`'s name, beside the table's CSV, else -- Q-306f, a table solved into
    its own folder -- the registered file at `inputs.file`): its manifest passes
    `extended.results.verify_result`, its line-ending-free sha256 is the solve's manifest's `inputs_sha256` (read,
    never typed), its span lies in the search years (`state_solve_inputs.load_inputs`), and its costs are the solve's
    own (`state_solve.spec_from_inputs`: the target side the file's cents, the stop side plus the fills profile's stop
    slippage at the rung's scaled tick). Refused otherwise."""
    from extended import results as XR
    from extended import state_solve as SS
    from extended import state_solve_inputs as SI

    cfg = _config(t)                                    # m-22: the config the table's solve ran
    want = str((t.manifest.get("parameters") or {}).get("inputs_sha256") or "")
    path = t.csv.parent / Path(str(cfg["inputs"]["file"])).name
    if not path.is_file():                              # Q-306f: a table solved into its own folder reads the
        path = ROOT / str(cfg["inputs"]["file"])        # registered input file in place (its hash checked below)
    if not want:
        raise TableRefused(f"REFUSED ({TASK}, B-1): the state solve's manifest names no inputs_sha256")
    if not path.is_file():
        raise TableRefused(f"REFUSED ({TASK}, B-1): the solve's input file {path} is missing")
    ok, msg = XR.verify_result(path)
    if not ok:
        raise TableRefused(f"REFUSED ({TASK}, B-1): the solve's input file fails its manifest check: {msg}")
    try:
        raw = SI.load_inputs(path, int(dial), cfg, expected_sha256=want)
    except SI.InputRefused as e:
        raise TableRefused(f"REFUSED ({TASK}, B-1): {e}") from e
    return costs_from_spec(SS.spec_from_inputs(raw, cfg), cfg, f"{path.name} sha256 {want} (dial {int(dial)})")


def costs_from_spec(spec: Any, cfg: Mapping[str, Any], source: str) -> Any:
    """`three_way_baseline.TableCosts` from the solve's `RungSpec` (`state_solve.spec_from_inputs`): its rungs, its
    Combine and funded costs, the tiers (`state_solve_inputs.tiers_of`) with their caps."""
    from extended import state_solve_inputs as SI
    from extended import three_way_baseline as TB

    tiers = SI.tiers_of(cfg)
    if len(tiers) != 1 + len(spec.funded_costs) or [c for _, c in tiers[1:]] != [c for _, c in spec.funded_caps]:
        raise TableRefused(f"REFUSED ({TASK}, B-1): the solve's tiers {tiers} are not its spec's caps")
    by_tier = (spec.combine_costs,) + tuple(spec.funded_costs)
    scales = tuple(float(x) for x in spec.tick_scales) or (1.0,) * len(spec.stop_ticks)
    return TB.TableCosts(stop_ticks=tuple(int(x) for x in spec.stop_ticks), tick_scales=scales,
                         tick_value=float(spec.tick_value),
                         tiers=tuple((str(n), "combine" if n == SI.COMBINE_TIER else "funded", int(c)) for n, c in tiers),
                         target_side=tuple(tuple(float(c.target_side) for c in row) for row in by_tier),
                         stop_side=tuple(tuple(float(c.stop_side) for c in row) for row in by_tier), source=source)


def table_mode(policy: Any, tid: str, costs: Any, t: "Tables | None" = None) -> Any:
    """The race's table mode (`three_way_baseline.TableMode`): the room-sized sentinel and the solve's widest R, read
    from the solve's config (`room_sized_sentinel`, `funded_menu.rrs`), never typed; the table's carried R
    (`table_rs`, m-10); the solve's cost a micro (`table_costs`, B-1). Refused: a table with a collect leaf whose
    carried R lack the widest (m-10), and one with a funded or paid room-sized leaf (m-4: not tested)."""
    from extended import three_way_baseline as TB

    cfg = _config(t)                                    # m-22: the config the table's solve ran, where given
    sentinel = float(cfg["room_sized_sentinel"])
    r_max = max(float(r) for r in cfg["funded_menu"]["rrs"])
    rs = tuple(table_rs(policy)) or (1.0,)
    check_tested(policy, tid, sentinel)
    has_collect = any(leaf_kind(leaf, sentinel) == "collect" for leaf, _ in _leaves(policy))
    if has_collect and not any(abs(r - r_max) <= 1e-9 for r in rs):
        raise TableRefused(f"REFUSED ({TASK}, m-10): {tid} has a collect leaf and its carried R {list(rs)} lack the "
                           f"menu's widest {r_max:g}")
    return TB.TableMode(sentinel=sentinel, r_max=r_max, table_id=str(tid), rs=rs, costs=costs)


def check_tested(policy: Any, tid: str, sentinel: float | None = None) -> None:
    """m-4: a funded or paid room-sized leaf is refused until it is tested (the four solved tables carry none)."""
    s = room_sized_sentinel() if sentinel is None else float(sentinel)
    bad = sorted({str(leaf.name) for leaf, phases in _leaves(policy)
                  if leaf_kind(leaf, s) == "room_sized" and set(phases) & {"funded", "paid"}})
    if bad:
        raise TableRefused(f"REFUSED ({TASK}, m-4): {tid} has a funded or paid room-sized leaf {bad}: not tested")


# ------------------------------------------------------------------------------------------------ the dp rows


def conduct_flags(t: Tables, tid: str) -> list[dict[str, str]]:
    """The table's tier-2 conduct flags from its dp row's `conduct_flags`, one dict a flag (regime, text)."""
    row = _dp_row(t, tid)
    s = "" if row is None else str(row.get("conduct_flags", "") or "")
    if s == "nan":
        s = ""
    out = []
    for m in _FLAG.finditer(s):
        if m.group(1) != tid:
            raise TableRefused(f"REFUSED ({TASK}): a conduct flag of {tid}'s dp row names the policy {m.group(1)!r}")
        out.append({"regime": m.group(2), "text": m.group(3).strip()})
    return out


def _f(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def payout_finding(t: Tables, tid: str) -> dict[str, Any]:
    """The engine's payout rule beside the table's own choice (the module docstring), every number read from the
    verified result: `gap` when the solve's readout waits ('none') or takes half anywhere the engine's rule is the
    request at full size, `match` when every band's choice is 'max'."""
    f = t.frame
    key = tid[len(PREFIX):]
    row = _dp_row(t, tid) or {}
    ro = f[(f["section"] == "readout") & (f["table"].astype(str) == key) & (f["choice"].astype(str) == READOUT_PAYOUT)]
    n = ro["states"].astype(float)
    tot = float(n.sum())
    shares = {c: (float((n * ro[f"share:{c}"].astype(float)).sum()) / tot if tot else None) for c in PAYOUT_CHOICES}
    bands_waiting = int(((ro["share:none"].astype(float) > 0) & (ro["share:max"].astype(float) > 0)).sum())
    bands_half = int((ro["share:half"].astype(float) > 0).sum())
    comp = f[(f["section"] == "comparison") & (f["table"].astype(str) == key) & (f["policy"].astype(str) == "control_elig")]
    ce = comp.iloc[0].to_dict() if len(comp) else {}
    gap = bool((shares["none"] or 0) > 0 or (shares["half"] or 0) > 0)
    return {"engine_rule": ENGINE_PAYOUT_RULE,
            "table_payouts_by_mass": {"half": _f(row.get("xfa_payouts_half")), "max": _f(row.get("xfa_payouts_max"))},
            "readout_shares_by_state_count": shares, "readout_states": tot, "readout_bands": int(len(ro)),
            "bands_waiting_beside_max": bands_waiting, "bands_with_half": bands_half,
            "dp": {"xfa_p_paid": _f(row.get("xfa_p_paid")), "cycle_cash": _f(row.get("cycle_cash"))},
            "control_elig": {"xfa_p_paid": _f(ce.get("xfa_p_paid")), "cycle_cash": _f(ce.get("cycle_cash"))},
            "verdict": "gap" if gap else "match",
            "carried": False,
            "why_not_carried": "the exported table carries no payout node and the walk has no hook for a per-state "
                               "payout choice; carrying it is new payout mechanics (out of the brief)",
            "mass_note": "the 4_payout readout weighs every state of a band by count (eligible or not; visited_mass "
                         "is empty for these rows): where the table waits by mass is not in the result file"}


def absorbing_of(t: Tables, policy: Any) -> dict[str, Any]:
    """m-22: the export rule the table was exported under and its counts for this policy (the solve manifest's
    `absorbing_no_trade` and `absorbing`), or nothing where the solve ran without it."""
    p = t.manifest.get("parameters") or {}
    rule = p.get("absorbing_no_trade")
    if rule is None:
        return {}
    return {"absorbing_no_trade": str(rule), "absorbing_decision": str(p.get("decision", "")),
            "absorbing": dict((p.get("absorbing") or {}).get(str(policy.id)) or {})}


def manifest_block(t: Tables, tid: str, policy: Any, *, a14: str, dial: int, verdict: Mapping[str, Any] | None = None,
                   mode: Any = None) -> dict[str, Any]:
    """The export manifest's and the checkpoint result's `state_table` block (with the race mode's costs' source and
    the conventions it runs under, m-3, where `mode` is given)."""
    try:
        csv_rel = t.csv.relative_to(ROOT).as_posix()
    except ValueError:
        csv_rel = t.csv.as_posix()
    return {"task": TASK, "table_id": tid, "policy_id": str(policy.id), "policy_version": int(policy.version),
            "a14": str(a14), "dial": int(dial), "csv": csv_rel, "csv_sha256": t.csv_sha256,
            "policies_json": t.policies_json.name, "policies_sha256": t.policies_sha256,
            "csv_git_commit": str(t.manifest.get("git_commit", "")),
            "inventory": inventory(policy), "walker": dict(verdict or {}),
            "conduct_flags": conduct_flags(t, tid), "payout": payout_finding(t, tid),
            "config": config_of(t), **absorbing_of(t, policy),
            "note": "EXPLORATORY: the design's risk policy is the solved table; the checkpoint decides nothing",
            **({} if mode is None else {"costs": mode.costs.source, "rs": list(mode.rs), "r_max": mode.r_max,
                                        "conventions": CONVENTIONS_NOTE})}


def from_block(blk: Mapping[str, Any], csv: Path | str | None = None) -> tuple[Tables, str, Any]:
    """The table an export ran under, from its manifest's block (`manifest_block`): loaded from `csv` or the block's own
    path (repository-relative), verified (`load`), selected by the block's A14 and dial, and refused when its policies'
    hash, table id or policy id are not the block's."""
    path = Path(csv) if csv is not None else Path(str(blk["csv"]))
    path = path if path.is_absolute() else ROOT / path
    t = load(path)
    tid, pol = select(t, str(blk["a14"]), int(blk["dial"]))
    if t.policies_sha256 != str(blk["policies_sha256"]) or tid != str(blk["table_id"]) \
            or str(pol.id) != str(blk["policy_id"]):
        raise TableRefused(f"REFUSED ({TASK}): the table loaded ({tid}, policies {t.policies_sha256}) is not the one the "
                           f"export ran under ({blk.get('table_id')}, policies {blk.get('policies_sha256')})")
    return t, tid, pol


def export_block(folder: Path | str) -> dict | None:
    """The export folder's table block (its `export_manifest.json`'s `BLOCK_KEY`), or None."""
    mp = Path(folder) / "export_manifest.json"
    if not mp.is_file():
        return None
    return json.loads(mp.read_text(encoding="utf-8")).get(BLOCK_KEY)


# ------------------------------------------------------------------------------------------------ the runner


def install(job: Any, tid: str, policy: Any, mode: Any) -> Any:
    """The design job with the table as its risk policy (`path['risk_policy']`), the walker's table mode on -- the route
    under the table's grid (`survey_route.with_table`) and the race's mode `mode` (`three_way_baseline.TABLE_KEY`:
    `table_mode`, with the solve's costs) -- and its provenance naming it; every other key the job's own (new dicts:
    the job given is not changed). Refused on a job carrying A17's state rule (set 2: E-422 (5)) and on one under the
    DLL election (m-1: `dll_election.ElectedDraw` refuses the collect leaf's stretch)."""
    from extended import dll_election as DE
    from extended import survey_route as SR
    from extended import three_way_baseline as TB

    if job.args.get("state_sizing") is not None:
        raise TableRefused(f"REFUSED ({TASK}): A17's state rule under a solved table: the table absorbs the sizing "
                           "(E-422 (5)); set 1 only")
    jp = job.args["path"]
    if DE.is_elected(jp.get("funded_account_cls")) or DE.is_elected(jp.get("combine_account_cls")):
        raise TableRefused(f"REFUSED ({TASK}, m-1): {ELECTED_REFUSAL}")
    if not isinstance(mode, TB.TableMode) or mode.table_id != str(tid):
        raise TableRefused(f"REFUSED ({TASK}): the table's race mode is a TableMode for {tid}")
    path = {**jp, "risk_policy": policy}
    args = {**job.args, "path": path, TB.TABLE_KEY: mode}
    route = SR.with_table(job.route, table_rs(policy) or [1.0], tid)
    prov = {**dict(job.provenance),
            BLOCK_KEY: f"the state solve's table {tid} (Q-306d, --table): its leaf at the account's state sets the risk, "
                       "R, trade limit and abandon; the design's payout rule kept (the table carries no payout node)"}
    for k in ("S4",):                       # the funded dollars by phase: superseded by the table's leaves
        if k in prov:
            prov[k] = f"superseded by {tid} (Q-306d): was -- {prov[k]}"
    return dataclasses.replace(job, route=route, args=args, provenance=prov)


def check_installed(prep: Any, mode: Any, tid: str) -> None:
    """m-14: the prepared design job carries the table -- its race mode (`three_way_baseline.TABLE_KEY`) the one the
    preflight built and its route under the table's grid -- before the manifest's table block is written; refused
    otherwise (a silent non-install would export the job's own policy under the table's name)."""
    from extended import three_way_baseline as TB

    got = prep.args.get(TB.TABLE_KEY)
    if got is not mode or getattr(got, "table_id", None) != str(tid):
        raise TableRefused(f"REFUSED ({TASK}, m-14): the prepared job does not carry {tid}'s race mode")
    if getattr(prep.table, "table_rs", None) is None:
        raise TableRefused(f"REFUSED ({TASK}, m-14): the prepared route is not under {tid}'s grid")
    if prep.args["path"].get("risk_policy") is None or str(prep.args["path"]["risk_policy"].id) != str(tid):
        raise TableRefused(f"REFUSED ({TASK}, m-14): the prepared job's risk policy is not {tid}")


def table_runner_class():
    """`TableRunner`, built on first use (the checkpoint's runner imports the engine's modules)."""
    from extended import combined_checkpoint as CK

    class TableRunner(CK.CheckpointRunner):
        """The checkpoint's runner whose design job carries the solved table (`install`)."""

        def __init__(self, *a: Any, table_id: str, table_policy: Any, design: Mapping[str, Any], table_mode: Any,
                     **kw: Any):
            super().__init__(*a, **kw)
            self.table_id, self.table_policy, self.table_design = str(table_id), table_policy, dict(design)
            self.table_mode = table_mode

        def job(self, schedule: Mapping[str, Any], base: Any) -> Any:
            j = super().job(schedule, base)
            if dict(schedule["design"]) != self.table_design:   # the control and any other design: their own policy
                return j
            return install(j, self.table_id, self.table_policy, self.table_mode)

    return TableRunner


__all__ = ["TASK", "DEFAULT_CSV_REL", "BLOCK_KEY", "TableRefused", "Tables", "table_id", "load", "select",
           "leaf_kind", "inventory", "walker_verdict", "check_walker", "conduct_flags", "payout_finding", "table_rs",
           "table_mode", "table_costs", "check_tested", "ELECTED_REFUSAL",
           "check_installed", "CONVENTIONS_NOTE", "costs_from_spec", "CONFIG_DEFAULT", "config_of", "absorbing_of",
           "manifest_block", "from_block", "export_block", "install", "table_runner_class", "ENGINE_PAYOUT_RULE", "STRETCH_REFUSAL"]

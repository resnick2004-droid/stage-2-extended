"""Q-298b: the checkpoint export's machine audit. Its defects are found by machine before an export goes to the
operator for a visual audit (the operator, after the q298b journeys in the Campaign Studio).

    python scripts/checkpoint_audit.py <export folder> [--studio-run <id>] [--reading <checkpoint reading csv>]

**Reads** one export folder of `scripts/combined_checkpoint.py`: each journey's trade log and its day set, `signals.csv`
and `README.txt`. It can also read the Campaign Studio's replay of one journey (`GET /api/runs/<id>` on the local
Studio; skipped cleanly when the Studio does not answer), and the checkpoint reading's result manifest, read only.
Q-298c: given the bar calendar (`bar_calendar`, from the bar store's `ts` values the script reads through
`extended.reader.read_bars`; no price is kept), a latency is checked against the first bar at or after the alert plus
the latency; without it, exact.

**Writes** `audit.md` (plain words) and `audit.json`, into the export folder only. That folder is never under
`results/`, on OneDrive or in a git tree (`studio_export.guard_out_dir`'s rules). Neither file holds a price:
* every number the two texts hold is checked against the licence guard's level rule (`price_levels.on_level`), and
  every JSON key and table header against its name rule (`price_levels.is_level_name`), before anything is written
  (`price_findings`);
* the trade logs' prices are read for the mechanics only and never printed.

**Each check** gives one line: PASS, FLAG or FAIL with its counts (REPORT for what is only reported, SKIP for what has
no input). Every threshold is a named constant below, with its reason; every firm rule is read from Stage 2's verified
ledger (`firm_terms.stage2_value`), never typed.

* **Mechanics** (FAIL on any):
  * one trade per account per trade date;
  * no two positions at once across accounts, and never opposite sides at once;
  * a stop or target exit at the row's stop or target exactly;
  * `pnl_gross` = points x the micro's point value x micros, to the cent;
  * entry minus alert = the declared latency -- with the bar calendar, the entry at the first bar at or after the alert
    plus the latency (Q-298c: a missing bar moves the fill to the next; any other entry FAILs);
  * micros within the phase cap (the evaluation's `combine_position_size_limit`; funded at the XFA entry tier
    `funded_scaling_entry_tier_minis`, 10 micros a mini);
  * every trade date in the day set;
  * the exit after the entry;
  * the bracket in order (long: stop < entry < target; short the mirror).
* **Supply** (FLAG): the runs of day-set sessions with no trade on any account, longest first, with their dates and the
  design's signals inside each; per calendar month and session, the share of days with a signal and with a trade.
* **Evaluation timing** (FLAG): each evaluation's sessions from its first trade to its pass, its failure or its last
  trade, with the median and the 90th percentile. A funded account's first payout is not in the export (the log
  carries no payout); it is read from the Studio's replay when given, labelled as the Studio's.
* **Risk fidelity** (FLAG, or FAIL when it disagrees with the engine reading): per phase, the realised risk against the
  design's intended risk (read from the cell, `combined_space.design_keys`): within the gate's tolerance, cut by the
  whole-micro floor, at the micro cap, cut by the room, or above the after-opening intention (a paid account's table
  leaf, not in the log). The combined gate's own classes come from `combined_reading.risk_shares` on the same trades.
  Q-298c: the gate's prediction is made in the gate's own form (`combined_engine.CombinedRunner.realised_intention`,
  E-420: the whole-contract intention, `survey_reading.whole_intention`), pooled over the journeys as starts through
  the gate's own `survey_parts.realised_pooled` and `realised_refuses` (`risk_gate`), the capped share beside; with
  the engine reading given, a prediction that disagrees with its refusal is a FAIL-class inconsistency.
* **Conduct** (FLAG on a funded trade, REPORT on an evaluation one): trades risking more than half the drawdown, the
  account-deciding position (Stage 2's `propedge/campaign/conduct.py`, D-145 tier 2), which that file applies to a
  funded leg only (`CONDUCT_FUNDED_ONLY`); the ledger's `responsible_trading_program` entry (article 13620045) states
  trader-level triggers and no half-drawdown line.
* **Exits** (PASS or FAIL):
  * the need-aware cuts: an evaluation's target cut to its remaining need must net the need to the cent and pass
    the account;
  * the floor cuts: the loss ends at the floor, so the balance after equals the floor;
  * the room at entry equals the balance less the trailing floor, rebuilt from the ledger's rules.
* **Rotation** (FLAG): Q-298c, the engine's router replayed (`rotation`: `shared_days.TradeRouter.begin_day`'s stamps
  set at routing, D-216; an account first seen waits since that day; `able` routing, D-318; the one-position rule,
  D-429) from the log and the signal table, with the major-news floor's stand-asides (M3, `combined_news.M3Draw`),
  which spend an account's stamp and trade date after routing with nothing in the log: a booked trade the replay
  would have given to another account FLAGs.
* **Studio parity** (when a run is given): a trade-by-trade join on (trade date, order in the day) of kind,
  contracts and net dollars, with the Studio's known spec differences beside.
* **The engine reading** (REPORT): the checkpoint reading's refusal and its reason, from its manifest.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd

TASK = "Q-298c"
ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "prereg" / "DRAFT_F-XX_combined_survey.md"
CONTRACT_YAML = ROOT / "vendor" / "stage2" / "config" / "atlas_a1.yaml"
CHICAGO = "America/Chicago"

# ----------------------------------------------------------------------------------------------- the thresholds
#: supply: a run of more than one trading week (five sessions) with no trade on any of the five accounts is a supply
#: defect to look at -- the operator's eye found a fortnight (July 2021) that the export had not flagged
MAX_DRY_SESSIONS = 5
#: evaluation timing: an evaluation open more than two trading weeks (ten sessions) from its first trade -- the target
#: is about three winning trades at the evaluation's risk, so ten sessions leaves room for the losses between them
MAX_EVAL_SESSIONS = 10
#: funded timing (the Studio's replay only): the Standard path's five winning days at about one win in two trades take
#: about ten traded sessions; twice that is the line
MAX_PAYOUT_SESSIONS = 20
#: money compared "to the cent": equal when the difference is under half a cent
CENT = 0.005
#: prices and times compared exactly: a float's rounding only
EXACT = 1e-9
#: the declared latency, minutes from the alert to the entry (the draft's T4 row: "fixed at 5")
LATENCY_MINUTES = 5
#: examples listed under a finding
MAX_EXAMPLES = 8
#: the local Campaign Studio and how long to wait for it
STUDIO_URL = "http://127.0.0.1:8765"
STUDIO_TIMEOUT_S = 30
#: micros a mini (rules.yaml's units: "1 mini = 10 micros"), parsed from the ledger's text, never typed
_MICROS_RE = re.compile(r"1 mini = (\d+) micros")

STATUSES = ("FAIL", "FLAG", "PASS", "REPORT", "SKIP")
#: the checks in the order the report gives them: (key, title)
CHECKS: tuple[tuple[str, str], ...] = (
    ("one_per_day", "one trade per account per trade date"),
    ("one_position", "one position at a time, never opposite sides"),
    ("exit_at_bracket", "stop and target exits at the bracket exactly"),
    ("gross_dollars", "gross dollars = points x point value x micros"),
    ("latency", "entry minus alert = the declared latency"),
    ("micro_cap", "micros within the phase cap"),
    ("in_day_set", "every trade date in the day set"),
    ("exit_after_entry", "the exit after the entry"),
    ("bracket_order", "the bracket in order"),
    ("supply", "supply: sessions with no trade"),
    ("eval_timing", "evaluation timing"),
    ("funded_timing", "funded timing to the first payout"),
    ("risk_fidelity", "risk fidelity and the realised-risk gate"),
    ("conduct", "conduct: the account-deciding position"),
    ("exits", "exits: need-aware cuts, floor cuts, the room"),
    ("rotation", "rotation: the longest-waiting account that can take the trade"),
    ("studio_parity", "Studio parity"),
    ("engine_reading", "the engine reading"),
)
MECHANICS = CHECKS[:9]


class AuditRefused(RuntimeError):
    """The audit refuses: nothing is written."""


@dataclass
class Check:
    key: str
    status: str
    summary: str
    counts: dict[str, Any] = field(default_factory=dict)
    examples: list[str] = field(default_factory=list)
    detail: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise AuditRefused(f"REFUSED: a check's status is one of {STATUSES}, got {self.status!r}")


# ------------------------------------------------------------------------------------------------- the inputs


@dataclass(frozen=True)
class Rules:
    profit_target: float
    mll: float
    lock_at: float
    consistency_frac: float
    combine_cap_micros: int
    funded_cap_micros: int
    point_value: float
    tick: float
    conduct_line: float
    conduct_source: str
    #: the registered sizing's stand-aside floor on the risk a micro, by phase, and the phases cut to the room
    #: (`survey_runner.registered_sizing`: D-212 / D-272's stand-aside, D-313's room on the evaluation)
    stand_aside_rpc: tuple[tuple[str, float], ...] = ()
    room_capped: tuple[str, ...] = ()


def rules() -> Rules:
    """The firm's rules from Stage 2's verified ledger, the micro's contract from Stage 2's atlas config and the conduct
    line from Stage 2's conduct module, every one read."""
    import yaml

    from extended import firm_terms as FT
    from extended import use_vendored_stage2

    units = str(FT._stage2()["combine_position_size_limit"].get("units", ""))
    m = _MICROS_RE.search(units)
    if not m:
        raise AuditRefused("REFUSED: the ledger's combine_position_size_limit units do not state micros a mini")
    per_mini = int(m.group(1))
    c = yaml.safe_load(CONTRACT_YAML.read_text(encoding="utf-8"))["contract"]
    use_vendored_stage2()
    from propedge.campaign import conduct as K

    from extended import survey_runner as RN

    sz = RN.registered_sizing(RN.micro_tick_value())

    return Rules(profit_target=float(FT.stage2_value("combine_profit_target")),
                 mll=float(FT.stage2_value("combine_mll")),
                 lock_at=float(FT.stage2_value("combine_mll_lock_at")),
                 consistency_frac=float(FT.stage2_value("combine_consistency_max_day_frac")),
                 combine_cap_micros=int(FT.stage2_value("combine_position_size_limit")) * per_mini,
                 funded_cap_micros=int(FT.stage2_value("funded_scaling_entry_tier_minis")) * per_mini,
                 point_value=float(c["micro_point_value"]), tick=float(c["tick"]),
                 conduct_line=float(K.MAX_FUNDED_RISK_FRACTION_OF_DRAWDOWN) * float(K.FUNDED_DRAWDOWN),
                 conduct_source="vendor/stage2/propedge/campaign/conduct.py: MAX_FUNDED_RISK_FRACTION_OF_DRAWDOWN x "
                                "FUNDED_DRAWDOWN (D-145 tier 2, an account-deciding position; rules.yaml "
                                "responsible_trading_program, article 13620045)",
                 stand_aside_rpc=tuple((str(k), float(f)) for k, _, f in (sz.stand_aside or ())),
                 room_capped=tuple(str(k) for k in (sz.room_cap or ())))


@dataclass(frozen=True)
class Intended:
    """The design's intended risk a trade by phase (dollars at the stop), read from its cell."""

    combine: float
    funded_opening: float
    funded_after: float
    paid: float | None          # None: the registered table's leaf at the account's state (not in the log)


def intended_of(cell_id: str, declaration: Path | str = DRAFT) -> Intended:
    from extended import combined_checkpoint as CK
    from extended import combined_space as CSP
    from extended import combined_survey as CV
    from extended import survey_parts as SP

    spec = CV.load_spec(Path(declaration).read_bytes())
    cell = CK.pick_cell(spec, cell_id)
    k = CSP.design_keys(cell)
    paid = k.get(SP.PAID_KEY)
    return Intended(combine=float(k["S3"]), funded_opening=float(k["S4"]), funded_after=float(k[SP.FUNDED_AFTER_KEY]),
                    paid=None if isinstance(paid, str) else float(paid))


@dataclass
class Journey:
    name: str                   # the log's file stem
    log: pd.DataFrame
    days: list[str]

    @property
    def label(self) -> str:
        m = re.search(r"_start-(\d{4}-\d{2}-\d{2})_seed-(\d+)$", self.name)
        return f"start {m.group(1)}, seed {m.group(2)}" if m else self.name


@dataclass
class Export:
    folder: Path
    readme: str
    cell_id: str | None
    journeys: list[Journey]
    signals: pd.DataFrame | None


_README_CELL = re.compile(r"^Design (\S+) \(", re.M)


def load_export(folder: Path | str) -> Export:
    """The export folder's journeys (each `zero-edge_*.csv` with its `_days.csv`), the signal table and the README."""
    p = Path(folder)
    if not p.is_dir():
        raise AuditRefused(f"REFUSED: {p} is not a folder")
    readme = (p / "README.txt").read_text(encoding="utf-8") if (p / "README.txt").exists() else ""
    m = _README_CELL.search(readme)
    journeys = []
    for f in sorted(p.glob("zero-edge_*.csv")):
        if f.name.endswith("_days.csv"):
            continue
        dpath = f.with_name(f.stem + "_days.csv")
        if not dpath.exists():
            raise AuditRefused(f"REFUSED: the journey {f.name} has no day set")
        log = pd.read_csv(f, float_precision="round_trip")
        days = [str(x)[:10] for x in pd.read_csv(dpath)["date"]]
        journeys.append(Journey(f.stem, log, days))
    if not journeys:
        raise AuditRefused(f"REFUSED: no journey in {p}")
    sig = None
    if (p / "signals.csv").exists():
        want = ("date", "session", "alert_ct", "entry_ct", "stop_ticks", "m3_release_after_entry")
        # the times and the stop only (no price column is read): the exit at each R for the router's hold
        sig = pd.read_csv(p / "signals.csv", usecols=lambda c: c in want or c.startswith("exit_ct_w"), dtype=str,
                          keep_default_na=False)
    return Export(p, readme, m.group(1) if m else None, journeys, sig)


NEEDED = ("timestamp_in", "timestamp_out", "side", "entry_price", "exit_price", "stop", "target", "contracts",
          "pnl_gross", "pnl_net", "exit_reason", "dollars_risked", "signal_time", "h4_trade_date", "h4_acct",
          "h4_exit", "h4_R", "h4_G_ticks", "h4_L_ticks", "h4_stop_ticks", "h4_room", "h4_d")


def prepare(log: pd.DataFrame) -> pd.DataFrame:
    """One row a trade with its clock times (Chicago), account, phase, side sign and trade date, in entry order."""
    miss = [c for c in NEEDED if c not in log.columns]
    if miss:
        raise AuditRefused(f"REFUSED: the trade log lacks {miss}")
    t = log.copy()
    for c in ("timestamp_in", "timestamp_out", "signal_time"):
        t[c] = pd.to_datetime(t[c], utc=True).dt.tz_convert(CHICAGO)
    t["acct"] = t["h4_acct"].astype(str)
    t["kind"] = t["acct"].str.rsplit("-", n=1).str[0]
    t["date"] = t["h4_trade_date"].astype(str).str[:10]
    t["sd"] = np.where(t["side"].astype(str) == "long", 1, -1)
    t = t.reset_index(drop=True)
    t["row"] = np.arange(len(t))
    return t.sort_values(["timestamp_in", "row"], kind="stable").reset_index(drop=True)


def _ex(t: pd.DataFrame, mask: Any, what: str = "") -> list[str]:
    rows = t[np.asarray(mask, bool)].head(MAX_EXAMPLES)
    return [f"{r.date} {r.acct} (log row {int(r.row) + 1}){': ' + what if what else ''}" for r in rows.itertuples()]


def _line(key: str, bad: int, n: int, examples: list[str], what: str, extra: Mapping[str, Any] | None = None) -> Check:
    return Check(key, "FAIL" if bad else "PASS", f"{bad} of {n} trades {what}",
                 {"violations": int(bad), "trades": int(n), **(extra or {})}, examples)


# ------------------------------------------------------------------------------------------------- mechanics


def first_bar_at_or_after(bar_times: np.ndarray, t: pd.Series) -> pd.Series:
    """Each time's first bar of the bar calendar at or after it (bar start times, epoch seconds UTC), NaT past the
    calendar's end."""
    e = _ns(t) // 10**9
    k = np.searchsorted(bar_times, e, side="left")
    got = np.where(k < len(bar_times), bar_times[np.minimum(k, len(bar_times) - 1)], -1)
    out = pd.to_datetime(pd.Series(got, index=t.index), unit="s", utc=True).dt.tz_convert(CHICAGO)
    return out.where(got >= 0)


def bar_calendar(ts: Any) -> np.ndarray:
    """The bar calendar from the bar store's `ts` values (bar open times, epoch seconds UTC): sorted, unique, int64.
    The bars are read by the caller through the one door (`extended.reader.read_bars`, `columns=["ts"]`); this
    module reads no bar."""
    return np.unique(np.asarray(ts, dtype=np.int64))


def mechanics(t: pd.DataFrame, days: Sequence[str], R: Rules, bar_times: np.ndarray | None = None) -> list[Check]:
    n = len(t)
    out = []
    dup = t.duplicated(["acct", "date"], keep=False)
    out.append(_line("one_per_day", int(t.duplicated(["acct", "date"]).sum()), n, _ex(t, dup),
                     "are a second trade of their account on a trade date"))
    over = np.zeros(n, bool)
    opp = np.zeros(n, bool)
    active: list[tuple[pd.Timestamp, int]] = []
    for i, r in enumerate(t.itertuples()):
        active = [a for a in active if a[0] > r.timestamp_in]
        if active:
            over[i] = True
            opp[i] = any(a[1] != r.sd for a in active)
        active.append((r.timestamp_out, int(r.sd)))
    c = _line("one_position", int(over.sum()), n, _ex(t, over), "enter while another position is held",
              {"opposite_sides": int(opp.sum())})
    c.summary += f" ({int(opp.sum())} against an opposite side)"
    out.append(c)
    stop_x = (t["exit_reason"] == "stop") & ((t["exit_price"] - t["stop"]).abs() > EXACT)
    targ_x = (t["exit_reason"] == "target") & ((t["exit_price"] - t["target"]).abs() > EXACT)
    out.append(_line("exit_at_bracket", int((stop_x | targ_x).sum()), n, _ex(t, stop_x | targ_x),
                     "exit at a stop or target away from the row's own", {"stop": int(stop_x.sum()),
                                                                          "target": int(targ_x.sum())}))
    pts = (t["exit_price"] - t["entry_price"]) * t["sd"]
    gross = pts * R.point_value * t["contracts"]
    g_bad = (gross - t["pnl_gross"]).abs() >= CENT
    out.append(_line("gross_dollars", int(g_bad.sum()), n, _ex(t, g_bad),
                     f"book gross dollars other than points x {R.point_value:g} x micros"))
    lat = (t["timestamp_in"] - t["signal_time"]).dt.total_seconds() / 60.0
    exact = (lat - LATENCY_MINUTES).abs() <= EXACT
    if bar_times is None:
        l_bad, gaps, how = ~exact, 0, "no bar calendar given: exact"
    else:
        # Q-298c: the entry is the first bar at or after the alert plus the latency (a missing bar moves it later)
        want = first_bar_at_or_after(bar_times, t["signal_time"] + pd.Timedelta(minutes=LATENCY_MINUTES))
        ok = want.notna() & (t["timestamp_in"] == want)
        l_bad, gaps, how = ~ok, int((ok & ~exact).sum()), "the first bar at or after it"
    c = _line("latency", int(l_bad.sum()), n, _ex(t, l_bad),
              f"enter other than {LATENCY_MINUTES} minutes after the alert ({how})", {"after_a_missing_bar": gaps})
    if gaps:
        c.summary += f"; {gaps} enter later because the bar at the alert plus {LATENCY_MINUTES} minutes is missing"
    out.append(c)
    cap = np.where(t["kind"] == "combine", R.combine_cap_micros, R.funded_cap_micros)
    k = t["contracts"].astype(float)
    m_bad = (k > cap) | (k < 1) | (k != np.round(k))
    out.append(_line("micro_cap", int(m_bad.sum()), n, _ex(t, m_bad),
                     f"hold micros outside 1 to the phase cap ({R.combine_cap_micros} evaluation, "
                     f"{R.funded_cap_micros} funded)", {"cap_combine": R.combine_cap_micros,
                                                         "cap_funded": R.funded_cap_micros}))
    dset = set(days)
    d_bad = ~t["date"].isin(dset)
    out.append(_line("in_day_set", int(d_bad.sum()), n, _ex(t, d_bad), "fall on a date outside the day set"))
    x_bad = ~(t["timestamp_out"] > t["timestamp_in"])
    out.append(_line("exit_after_entry", int(x_bad.sum()), n, _ex(t, x_bad), "exit at or before their entry"))
    e, s, g = t["entry_price"], t["stop"], t["target"]
    longs = t["sd"] > 0
    b_bad = (longs & ~((s < e) & (e < g))) | (~longs & ~((s > e) & (e > g)))
    out.append(_line("bracket_order", int(b_bad.sum()), n, _ex(t, b_bad), "carry a bracket out of order"))
    return out


# ------------------------------------------------------------------------------------- the evaluations' state


def target_ticks(R_mult: float, stop_ticks: float) -> int:
    """The full target in ticks at R (`price_levels.target_ticks`, FV3's floor(R x stop + 1e-9))."""
    from extended import price_levels as PL

    return int(PL.target_ticks(float(R_mult), float(stop_ticks)))


def combine_state(t: pd.DataFrame, R: Rules) -> tuple[pd.DataFrame, dict[str, dict[str, Any]]]:
    """Each evaluation trade's state rebuilt from the log and the ledger: the balance before, the trailing floor at
    the session's start (the end-of-day peak less the MLL, locked at `lock_at`), the room, the effective target
    (max(target, best day / the consistency fraction)) and the balance after (the engine books a loss past the floor
    at the floor). Per account: its first and last trade date and how it ended."""
    rows = []
    accts: dict[str, dict[str, Any]] = {}
    for a, g in t[t["kind"] == "combine"].groupby("acct", sort=False):
        cum = peak = best = day_net = 0.0
        day = None
        floor = min(R.lock_at, peak - R.mll)
        for r in g.itertuples():
            if r.date != day:
                if day is not None:
                    peak, best = max(peak, cum), max(best, day_net)
                floor, day, day_net = min(R.lock_at, peak - R.mll), r.date, 0.0
            eff = max(R.profit_target, best / R.consistency_frac)
            booked = max(float(r.pnl_net), -float(r.h4_room))
            rows.append({"row": int(r.row), "cum_before": cum, "floor": floor, "room": cum - floor, "eff": eff,
                         "cum_after": cum + booked})
            cum += booked
            day_net += booked
        last = g.iloc[-1]
        eff_end = max(R.profit_target, max(best, day_net) / R.consistency_frac)
        if cum >= eff_end - CENT:
            end = "passed"
        elif float(last["pnl_net"]) <= -float(last["h4_room"]) + CENT:
            end = "failed"
        else:
            end = "ended otherwise"
        accts[a] = {"first": str(g["date"].iloc[0]), "last": str(g["date"].iloc[-1]), "end": end,
                    "trades": int(len(g)), "last_row": int(last["row"])}
    st = pd.DataFrame(rows, columns=["row", "cum_before", "floor", "room", "eff", "cum_after"]).set_index("row")
    return st, accts


def exits(t: pd.DataFrame, R: Rules) -> Check:
    st, accts = combine_state(t, R)
    last_rows = {v["last_row"] for v in accts.values()}
    full = np.array([target_ticks(r, s) for r, s in zip(t["h4_R"], t["h4_stop_ticks"])], float)
    cut = t["h4_G_ticks"].astype(float) < full - EXACT
    probs: list[str] = []
    n_cut = {"combine": 0, "funded": 0}
    need_ok = need_bad = cut_lost = funded_cut = 0
    for r in t[cut].itertuples():
        if r.kind != "combine":
            funded_cut += 1
            continue
        n_cut["combine"] += 1
        s = st.loc[int(r.row)]
        need = float(s["eff"]) - float(s["cum_before"])
        if r.h4_exit == "target":
            ok = (abs(float(r.pnl_net) - need) < CENT and float(s["cum_after"]) >= float(s["eff"]) - CENT
                  and int(r.row) in last_rows)
        else:
            cut_lost += 1
            ok = float(r.h4_G_ticks) * float(r.h4_d) >= need - CENT       # the cut target still covers the need
        if ok:
            need_ok += 1
        else:
            need_bad += 1
            probs.append(f"{r.date} {r.acct} (log row {int(r.row) + 1}): a need-aware cut that does not net the "
                         "need or does not pass the account")
    n_cut["funded"] = funded_cut
    fl = t[t["h4_exit"].isin(["floor", "fill_fail"])]
    floor_bad = 0
    for r in fl.itertuples():
        bad = abs(float(r.h4_room) + float(r.pnl_net)) >= CENT
        if r.kind == "combine" and int(r.row) in st.index:
            s = st.loc[int(r.row)]
            bad = bad or abs(float(s["cum_before"]) + float(r.pnl_net) - float(s["floor"])) >= CENT
        if bad:
            floor_bad += 1
            probs.append(f"{r.date} {r.acct} (log row {int(r.row) + 1}): a floor cut whose balance after is not the "
                         "floor")
    room_bad = 0
    for r in t[t["kind"] == "combine"].itertuples():
        if abs(float(st.loc[int(r.row), "room"]) - float(r.h4_room)) >= CENT:
            room_bad += 1
            if room_bad <= MAX_EXAMPLES:
                probs.append(f"{r.date} {r.acct} (log row {int(r.row) + 1}): the room at entry is not the balance "
                             "less the trailing floor")
    over = 0
    for r in t[(t["kind"] == "combine") & (t["h4_exit"] == "target") & ~cut].itertuples():
        s = st.loc[int(r.row)]
        over += int(float(r.pnl_net) > float(s["eff"]) - float(s["cum_before"]) + CENT)
    bad = need_bad + floor_bad + room_bad
    counts = {"need_cuts_evaluation": n_cut["combine"], "need_cuts_verified": need_ok, "need_cuts_wrong": need_bad,
              "need_cuts_that_lost": cut_lost, "need_cuts_funded_not_verifiable": funded_cut,
              "floor_cuts": int(len(fl)), "floor_cuts_wrong": floor_bad,
              "evaluation_trades_room_checked": int((t["kind"] == "combine").sum()), "room_wrong": room_bad,
              "uncut_wins_past_the_need": over}
    summ = (f"{n_cut['combine']} need-aware cuts on evaluations ({need_ok} verified, {need_bad} wrong; "
            f"{cut_lost} of them lost), {funded_cut} on funded accounts (their need is not in the log); "
            f"{len(fl)} floor cuts ({floor_bad} wrong); the room rebuilt on {counts['evaluation_trades_room_checked']} "
            f"evaluation trades ({room_bad} wrong); {over} uncut evaluation wins past the need")
    return Check("exits", "FAIL" if bad else "PASS", summ, counts, probs[:MAX_EXAMPLES])


# ------------------------------------------------------------------------------------------------- supply


def _session_of(t: pd.DataFrame, signals: pd.DataFrame | None) -> pd.Series:
    if signals is None:
        return pd.Series(["unknown"] * len(t), index=t.index)
    key = {(str(d), pd.Timestamp(a).isoformat()): s
           for d, a, s in zip(signals["date"], signals["alert_ct"], signals["session"])}
    return pd.Series([key.get((r.date, r.signal_time.isoformat()), "unmatched") for r in t.itertuples()],
                     index=t.index)


def dry_runs(days: Sequence[str], traded: set[str]) -> list[tuple[int, int]]:
    """The maximal runs of consecutive day-set sessions with no trade: (first index, length), longest first."""
    runs, i = [], 0
    while i < len(days):
        if days[i] in traded:
            i += 1
            continue
        j = i
        while j < len(days) and days[j] not in traded:
            j += 1
        runs.append((i, j - i))
        i = j
    return sorted(runs, key=lambda x: (-x[1], x[0]))


def supply(t: pd.DataFrame, days: Sequence[str], signals: pd.DataFrame | None) -> Check:
    traded = set(t["date"])
    runs = dry_runs(days, traded)
    sig_days = (signals.groupby("date").size().to_dict() if signals is not None else {})
    long_ = [(i, n) for i, n in runs if n > MAX_DRY_SESSIONS]
    listing = [{"first": days[i], "last": days[i + n - 1], "sessions": n,
                "signals": int(sum(sig_days.get(d, 0) for d in days[i:i + n]))} for i, n in long_]
    top = runs[0] if runs else (0, 0)
    # the share of days with a signal and with a trade, by calendar month and session
    sess = _session_of(t, signals)
    tr = {(d, s) for d, s in zip(t["date"], sess)}
    sg = set(zip(signals["date"], signals["session"])) if signals is not None else set()
    names = sorted({s for _, s in sg} | set(sess))
    months: dict[str, list[str]] = {}
    for d in days:
        months.setdefault(d[:7], []).append(d)
    table = []
    for mth, ds in sorted(months.items()):
        row: dict[str, Any] = {"month": mth, "sessions": len(ds),
                               "traded_share": round(sum(d in traded for d in ds) / len(ds), 3)}
        for s in names:
            row[f"{s}_signal_share"] = round(sum((d, s) in sg for d in ds) / len(ds), 3)
            row[f"{s}_trade_share"] = round(sum((d, s) in tr for d in ds) / len(ds), 3)
        table.append(row)
    if top[1]:
        longest = (f"the longest run with no trade is {top[1]} sessions ({days[top[0]]} to "
                   f"{days[top[0] + top[1] - 1]})")
    else:
        longest = "every session has a trade"
    summ = f"{longest}; {len(long_)} runs longer than {MAX_DRY_SESSIONS} sessions"
    if listing:
        summ += ": " + "; ".join(f"{x['first']} to {x['last']} ({x['sessions']} sessions, {x['signals']} signals)"
                                 for x in listing)
    counts = {"sessions": len(days), "sessions_traded": int(sum(d in traded for d in days)),
              "longest_dry_run": int(top[1]), "runs_over_line": len(long_), "line": MAX_DRY_SESSIONS,
              "unmatched_trades": int((sess == "unmatched").sum())}
    return Check("supply", "FLAG" if long_ else "PASS", summ, counts, [],
                 {"runs_over_line": listing, "by_month_and_session": table, "sessions_named": names})


# ------------------------------------------------------------------------------------------------- timing


def _pct(x: Sequence[float], q: float) -> float:
    return float(np.percentile(np.asarray(x, float), q)) if len(x) else float("nan")


def eval_timing(t: pd.DataFrame, days: Sequence[str], R: Rules) -> Check:
    _, accts = combine_state(t, R)
    pos = {d: i for i, d in enumerate(days)}
    spans = []
    for a, v in accts.items():
        if v["first"] in pos and v["last"] in pos:
            spans.append((a, pos[v["last"]] - pos[v["first"]] + 1, v))
    n = [s for _, s, _ in spans]
    med, p90 = _pct(n, 50), _pct(n, 90)
    over = sorted([x for x in spans if x[1] > MAX_EVAL_SESSIONS], key=lambda x: -x[1])
    ends: dict[str, int] = {}
    for _, _, v in spans:
        ends[v["end"]] = ends.get(v["end"], 0) + 1
    flag = bool(len(n)) and p90 > MAX_EVAL_SESSIONS
    summ = (f"{len(n)} evaluations ({', '.join(f'{k} {c}' for k, c in sorted(ends.items()))}): sessions from the "
            f"first trade to the end, median {med:.1f}, 90th percentile {p90:.1f}; {len(over)} above "
            f"{MAX_EVAL_SESSIONS}")
    ex = [f"{a}: {s} sessions, {v['first']} to {v['last']}, {v['end']}" for a, s, v in over[:MAX_EXAMPLES]]
    return Check("eval_timing", "FLAG" if flag else "PASS", summ,
                 {"evaluations": len(n), "median": med, "p90": p90, "above_line": len(over),
                  "line": MAX_EVAL_SESSIONS, **{f"ended_{k.replace(' ', '_')}": c for k, c in ends.items()}}, ex)


def funded_timing(t: pd.DataFrame, days: Sequence[str], studio: Mapping[str, Any] | None) -> Check:
    pos = {d: i for i, d in enumerate(days)}
    life = []
    for a, g in t[t["kind"] == "funded"].groupby("acct", sort=False):
        if g["date"].iloc[0] in pos and g["date"].iloc[-1] in pos:
            life.append(pos[g["date"].iloc[-1]] - pos[g["date"].iloc[0]] + 1)
    base = (f"{len(life)} funded accounts, sessions from the first trade to the last: median {_pct(life, 50):.1f}, "
            f"90th percentile {_pct(life, 90):.1f}")
    counts: dict[str, Any] = {"funded_accounts": len(life), "life_median": _pct(life, 50),
                              "life_p90": _pct(life, 90), "line": MAX_PAYOUT_SESSIONS}
    ttp = None
    if studio is not None:
        ttp = ((studio.get("analytics") or {}).get("accounts") or {}).get("time_to_first_payout")
    if not ttp:
        return Check("funded_timing", "REPORT", base + "; the first payout is not in the export (the log carries no "
                     "payout)" + ("" if studio is None else ", nor in the Studio's replay"), counts)
    p90 = _pct(ttp, 90)
    counts.update({"studio_first_payouts": len(ttp), "studio_median": _pct(ttp, 50), "studio_p90": p90,
                   "studio_above_line": int(sum(x > MAX_PAYOUT_SESSIONS for x in ttp))})
    summ = (base + f"; the Studio's replay (its own spec): {len(ttp)} first payouts, sessions to the first payout "
            f"median {_pct(ttp, 50):.1f}, 90th percentile {p90:.1f}, {counts['studio_above_line']} above "
            f"{MAX_PAYOUT_SESSIONS}")
    return Check("funded_timing", "FLAG" if p90 > MAX_PAYOUT_SESSIONS else "PASS", summ, counts)


# ------------------------------------------------------------------------------------------------- risk


RISK_CLASSES = ("intended", "at_cap", "whole_micro", "room_cut", "above_after")


def gate_intention() -> str:
    """The combined gate's intention form (`combined_engine.CombinedRunner.realised_intention`, E-420: "whole")."""
    from extended import combined_engine as CE

    return str(CE.CombinedRunner.realised_intention)


def risk_rows(t: pd.DataFrame, R: Rules, want: Intended) -> pd.DataFrame:
    """Per trade: its phase, the intended risk, the capped intention as the engine records it (the allowance's cap and,
    on a phase cut to the room, the room: `sizing.py:596`, `capped_intention = min(capped_intention, max(room, 0.0))`),
    the whole-contract intention (`survey_reading.whole_intention`: the capped one floored to whole contracts, one at
    least), the realised risk and its class (against the allowance-capped intention, the room apart)."""
    from extended import survey_parts as SP
    from extended import survey_reading as RD

    tol = SP.REALISED_TOL
    first = ~t.duplicated("acct")
    phase = np.where(t["kind"] == "combine", "evaluation", np.where(first, "funded_opening", "funded_after"))
    intended = np.where(phase == "evaluation", want.combine,
                        np.where(phase == "funded_opening", want.funded_opening, want.funded_after))
    cap = np.where(t["kind"] == "combine", R.combine_cap_micros, R.funded_cap_micros).astype(float)
    rpc = t["h4_stop_ticks"].astype(float) * R.tick * R.point_value
    allowance = np.minimum(intended, cap * rpc)
    room_cut = t["kind"].isin(R.room_capped).to_numpy()
    capped = np.where(room_cut, np.minimum(allowance, np.maximum(t["h4_room"].astype(float).to_numpy(), 0.0)),
                      allowance)
    whole_int = np.array([RD.whole_intention(c, r) for c, r in zip(capped, rpc)], float)
    real = t["contracts"].astype(float) * rpc
    whole = np.floor(allowance / rpc + 1e-9)
    k = t["contracts"].astype(float)
    cls = np.where(np.abs(real / intended - 1) <= tol + 1e-12, "intended",
                   np.where((k == cap) & (cap * rpc < intended), "at_cap",
                            np.where(k == whole, "whole_micro", np.where(k < whole, "room_cut", "above_after"))))
    return pd.DataFrame({"phase": phase, "intended": intended, "capped": capped, "whole_intention": whole_int,
                         "realised": real, "cls": cls,
                         "within_capped": np.abs(real / capped - 1) <= tol + 1e-12,
                         "within_whole": np.abs(real / whole_int - 1) <= tol + 1e-12, "contracts": k.astype(int)})


def _share(within: pd.Series, unknown: pd.Series) -> tuple[float, float]:
    n = len(within)
    if not n:
        return float("nan"), float("nan")
    lo = float((within & ~unknown).sum()) / n
    return lo, lo + float(unknown.sum()) / n


def risk_fidelity(t: pd.DataFrame, R: Rules, want: Intended | None) -> Check:
    """One journey's realised risk against the intention by phase, and its count within `survey_parts.REALISED_TOL` of
    the gate's own intention form (`gate_intention`, E-420: the whole-contract one), the capped (F-13's) beside. The
    trades above the after-opening intention (a paid account's table leaf, not in the log) bound the count: outside at
    its lower end, inside at its upper. The gate's prediction pools every journey (`risk_gate`)."""
    if want is None:
        return Check("risk_fidelity", "SKIP", "the design's intended risk is unknown (no cell id in the README)")
    from extended import combined_reading as CR
    from extended import survey_parts as SP

    form = gate_intention()
    rr = risk_rows(t, R, want)
    by: dict[str, dict[str, int]] = {}
    for p, c in zip(rr["phase"], rr["cls"]):
        by.setdefault(p, {k: 0 for k in RISK_CLASSES})[c] += 1
    known = rr[rr["cls"] != "above_after"]
    gate = CR.risk_shares([{"intended_risk": a, "intended_capped_risk": b, "realised_risk": c, "contracts": n}
                           for a, b, c, n in zip(known["intended"], known["capped"], known["realised"],
                                                 known["contracts"])])
    n = len(rr)
    unk = rr["cls"] == "above_after"
    inside = rr["within_whole"] if form == "whole" else rr["within_capped"]
    w_lo, w_hi = int((inside & ~unk).sum()), int((inside | unk).sum())
    c_lo, c_hi = int((rr["within_capped"] & ~unk).sum()), int((rr["within_capped"] | unk).sum())
    parts = "; ".join(f"{p} " + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in c.items() if v)
                      for p, c in sorted(by.items()))
    rng = (lambda a, b: "none booked" if not n else f"{a / n:.3f}" if a == b else f"{a / n:.3f} to {b / n:.3f}")
    summ = (f"{n} trades -- {parts}. Within {SP.REALISED_TOL:g} of the {form}-contract intention (the gate's form, "
            f"E-420): {rng(w_lo, w_hi)}" + (f" ({int(unk.sum())} paid-table trades bound it)" if unk.any() else "")
            + f"; of the capped intention (F-13's, beside): {rng(c_lo, c_hi)}")
    counts = {"trades": n, "by_phase": by, "intention": form, "within_lower": w_lo, "within_upper": w_hi,
              "capped_within_lower": c_lo, "capped_within_upper": c_hi,
              "risk_shares": {k: (v if not isinstance(v, float) or math.isfinite(v) else None)
                              for k, v in gate.items()}}
    ex = [f"{p}: {c}" for p, c in sorted(by.items())]
    return Check("risk_fidelity", "REPORT", summ, counts, ex, {"intended_by_phase": asdict(want)})


def _reading_refused_on_risk(reading: Mapping[str, Any] | None) -> bool | None:
    if reading is None:
        return None
    ref = (reading.get("parameters") or {}).get("refused")
    return bool(ref) and "realised_risk" in str(ref)


def risk_gate(checks: Sequence[Check], reading: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """The gate's prediction on the export, each journey a start (the gate's cluster): the pooled share within
    tolerance of the gate's intention and its start-clustered error (`survey_parts.realised_pooled`) through the gate's
    own `realised_refuses`, at the lower and the upper end of the paid-table bound. Refusal predicted when even the
    upper end refuses; the line held when even the lower end does not. With the engine reading given, a prediction
    that disagrees with it -- refusal predicted while the reading did not refuse on realised risk, or the line held
    while it did -- is an inconsistency (FAIL); the reading's starts are not the export's journeys, so a sampling
    difference is the first thing to rule out. Each journey's `risk_fidelity` takes the verdict (mutated in place)."""
    from extended import survey_parts as SP

    rf = [c for c in checks if c.key == "risk_fidelity" and c.status != "SKIP"]
    if not rf:
        return {"status": "SKIP"}
    b = np.array([c.counts["trades"] for c in rf], float)
    ends = {}
    for end in ("lower", "upper"):
        w = np.array([c.counts[f"within_{end}"] for c in rf], float)
        if len(rf) >= 2:
            share, se = SP.realised_pooled(w, b)
        else:
            share, se = (float(w.sum() / b.sum()) if b.sum() else 1.0), 0.0
        ends[end] = (share, se, bool(SP.realised_refuses(share, se)))
    refuse, holds = ends["upper"][2], not ends["lower"][2]
    eng = _reading_refused_on_risk(reading)
    agree = None if eng is None else not ((refuse and not eng) or (holds and eng))
    status = "FAIL" if agree is False else ("FLAG" if refuse else "PASS")
    lo, hi = ends["lower"], ends["upper"]
    verdict = ("the gate would refuse" if refuse else "the gate's line holds" if holds
               else "the line falls inside the bound")
    note = (f"Pooled over {len(rf)} journeys (each a start): {lo[0]:.3f}" + ("" if lo[0] == hi[0] else f" to {hi[0]:.3f}")
            + f" within tolerance of the {rf[0].counts['intention']}-contract intention, start-clustered se "
            f"{max(lo[1], hi[1]):.3f}, against {SP.REALISED_SHARE:g} less {SP.REALISED_Z:.3g} se: {verdict}")
    if eng is not None:
        note += (f"; the engine reading {'refused on realised risk' if eng else 'did not refuse on it'}"
                 + (", agreeing" if agree else " -- the prediction DISAGREES with it (an inconsistency, or the export's "
                                               "journeys against the reading's starts: to look at)"))
    for c in rf:
        c.status = status
        c.summary = f"{c.summary}. {note}"
        c.counts.update({"gate_predicts_refusal": refuse, "gate_line_holds": holds, "agrees_with_reading": agree})
    return {"status": status, "lower": lo, "upper": hi, "agrees_with_reading": agree}


#: Q-298c: the account-deciding line is Stage 2's for a funded leg only (`conduct.leg_findings`, `funded and risk > cap`)
CONDUCT_FUNDED_ONLY = "vendor/stage2/propedge/campaign/conduct.py:40 (`if funded and risk > cap`)"


def conduct(t: pd.DataFrame, R: Rules) -> Check:
    """Trades risking more than the vendored line, by phase: funded ones FLAG (an account-deciding position, D-145 tier 2
    on a funded leg); evaluation ones are REPORTed beside -- the line is Stage 2's for a funded leg only
    (`CONDUCT_FUNDED_ONLY`), and the ledger's Responsible Trading Program entry (rules.yaml
    `responsible_trading_program`, article 13620045) states trader-level triggers with no half-drawdown line."""
    big = t["dollars_risked"].astype(float) > R.conduct_line + EXACT
    fun, ev = big & (t["kind"] == "funded"), big & (t["kind"] == "combine")
    status = "FLAG" if fun.any() else ("REPORT" if ev.any() else "PASS")
    summ = (f"{int(fun.sum())} funded trades risk more than ${R.conduct_line:,.0f} (half the drawdown, an "
            f"account-deciding position); beside, {int(ev.sum())} evaluation trades above the same line (reported, not "
            f"flagged: the line is a funded leg's, {CONDUCT_FUNDED_ONLY}); source {R.conduct_source}")
    return Check("conduct", status, summ,
                 {"funded": int(fun.sum()), "evaluation": int(ev.sum()), "line": R.conduct_line},
                 _ex(t, fun, "funded risk above the line") + _ex(t, ev, "evaluation risk above the line (reported)"),
                 {"funded_dates": sorted(set(t.loc[fun, "date"])), "evaluation_dates": sorted(set(t.loc[ev, "date"]))})


# ------------------------------------------------------------------------------------------------- rotation


#: D-429: the base job's strict one-position rule, `survey_runner.BaseJob.draws["one_at_a_time"]` (minutes after a close)
ONE_AT_A_TIME_MINUTES = 5.0


MINUTE_NS = 60_000_000_000
#: a missing time in the events' int64 nanoseconds
NO_TIME = np.iinfo(np.int64).min


def _ns(x: Any) -> np.ndarray:
    """Times (strings or tz-aware) as int64 nanoseconds since the epoch, UTC; a missing one `NO_TIME`."""
    v = pd.to_datetime(pd.Series(x).replace("", None), utc=True)
    return v.dt.tz_localize(None).to_numpy().astype("datetime64[ns]").astype(np.int64)


def _exit_col(r: float) -> str:
    """The events' column of the exit at R (an identifier: `itertuples` keeps it)."""
    return "exit_r" + f"{float(r):g}".replace(".", "p")


def _signal_events(t: pd.DataFrame, signals: pd.DataFrame | None) -> pd.DataFrame:
    """The journey's routing events in the engine's order (each trade's entry, then the table's order): every signal of
    the design on the journey's trade dates -- its entry, its stop, whether its entry precedes a major release (M3), its
    exit at each R (`exit_ct_w<R>`, the times only) -- with this journey's booked trade where one took it (matched on
    trade date and alert); a booked trade the table lacks is added from the log."""
    bk = pd.DataFrame({"date": t["date"].to_numpy(), "alert": _ns(t["signal_time"]),
                       "entry": _ns(t["timestamp_in"]), "exit": _ns(t["timestamp_out"]),
                       "acct": t["acct"].to_numpy(), "row": t["row"].to_numpy(),
                       "stop": t["h4_stop_ticks"].astype(float).to_numpy(), "m3": False, "order": np.inf})
    if signals is None or not {"stop_ticks", "entry_ct"} <= set(signals.columns):
        return bk.sort_values(["entry", "row"], kind="stable").reset_index(drop=True)
    lo, hi = t["date"].min(), t["date"].max()
    s = signals[(signals["date"] >= lo) & (signals["date"] <= hi)]
    ev = pd.DataFrame({"date": s["date"].astype(str).to_numpy(), "alert": _ns(s["alert_ct"]),
                       "entry": _ns(s["entry_ct"]), "stop": s["stop_ticks"].astype(float).to_numpy(),
                       "m3": (s["m3_release_after_entry"].astype(str) == "True").to_numpy()
                       if "m3_release_after_entry" in s else False,
                       "order": np.arange(len(s), dtype=float)})
    for c in [c for c in s.columns if c.startswith("exit_ct_w")]:
        ev[_exit_col(float(c[len("exit_ct_w"):]))] = _ns(s[c])
    ev = ev.merge(bk[["date", "alert", "acct", "row", "exit"]], on=["date", "alert"], how="left")
    got = set(zip(ev["date"], ev["alert"]))
    extra = bk[[(d, a) not in got for d, a in zip(bk["date"], bk["alert"])]]
    ev = pd.concat([ev, extra], ignore_index=True)
    return ev.sort_values(["entry", "order"], kind="stable").reset_index(drop=True)


def first_seen(t: pd.DataFrame, R: Rules, days: Sequence[str] | None) -> dict[str, str]:
    """Each account's first day in the router (`begin_day`'s keys): its first trade's date, and for a funded account
    the session after the evaluation pass it came from if earlier -- the k-th funded account (by index) from the k-th
    pass (in time order), the lockstep's numbering; with no day set, the first trade's date."""
    out = {a: str(g["date"].iloc[0]) for a, g in t.groupby("acct", sort=False)}
    if not days:
        return out
    _, accts = combine_state(t, R)
    last_in = {a: g["timestamp_in"].iloc[-1] for a, g in t.groupby("acct", sort=False)}
    passes = sorted((last_in[a], a) for a, v in accts.items() if v["end"] == "passed")
    fund = sorted((a for a in out if a.startswith("funded-") and a.rsplit("-", 1)[1].isdigit()),
                  key=lambda a: int(a.rsplit("-", 1)[1]))
    ds = sorted(days)
    import bisect

    for (when, a), f in zip(passes, fund):
        i = bisect.bisect_right(ds, str(t.loc[t["acct"] == a, "date"].iloc[-1]))
        if i < len(ds):
            out[f] = min(out[f], ds[i])
    return out


def rotation(t: pd.DataFrame, R: Rules, signals: pd.DataFrame | None = None, want: Intended | None = None,
             days: Sequence[str] | None = None) -> Check:
    """Q-298c: the engine's router replayed from the log and the signal table (`shared_days.TradeRouter.begin_day`,
    D-216, D-318, D-429). Each day the live accounts (from the date of their first trade to that of their last) not yet
    stamped are stamped as of the day (an account first seen waits since today); the day's signals are walked in entry
    order; a signal within `ONE_AT_A_TIME_MINUTES` of an open position's close, or before it, is skipped (D-429); else
    it goes to the account first in (stamp, the engine's order -- earliest start, funded before evaluation, index) that
    has no trade routed today (one a day), is not past its last trade, and can take it (`sizing.can_take`: a risk a
    micro at the stop at or above the registered stand-aside floor, and, on a phase cut to the room, room for one micro
    -- its room then is its next booked trade's, nothing of it booked in between); a routed trade stamps its account and
    holds it to its exit.

    A booked trade FLAGs when the replay would have routed it to another account. A signal of this journey nobody
    booked, entering before a major release (M3), was routed to the first account that could take it and stood aside
    there at its full size (`combined_news.M3Draw.__call__`: after routing, so the stamp, the day's trade and the hold
    to the exit at the account's R are spent with nothing in the log) -- full size read as the design's intended risk
    reaching the phase's cap in micros (the evaluation's, or the funded entry tier's); an account below its full size
    is passed (it would have booked). Any other untaken signal is taken as one no account could take. An evaluation's
    first trade is not judged: the log carries no purchase date, so the day it was first seen (its stamp) is unknown --
    a funded account's is the session after the pass it came from (`first_seen`)."""
    by = {a: x for a, x in t.groupby("acct", sort=False)}
    first_d = first_seen(t, R, days)
    last_d = {a: str(x["date"].iloc[-1]) for a, x in by.items()}
    last_in = {a: int(_ns(x["timestamp_in"])[-1]) for a, x in by.items()}

    def _idx(a: str) -> int:
        tail = a.rsplit("-", 1)[-1]
        return int(tail) if tail.isdigit() else 0

    pos = {a: (first_d[a], 0 if a.startswith("funded") else 1, _idx(a)) for a in by}
    nxt = {a: (_ns(x["timestamp_in"]), x["h4_room"].astype(float).to_numpy(), x["h4_R"].astype(float).to_numpy(),
               x["dollars_risked"].astype(float).to_numpy(), x["contracts"].astype(int).to_numpy())
           for a, x in by.items()}
    floor_rpc = dict(R.stand_aside_rpc)
    gap = int(ONE_AT_A_TIME_MINUTES * MINUTE_NS)
    ev = _signal_events(t, signals)
    row_at = {int(r): i for i, r in enumerate(t["row"])}
    stamps: dict[str, int] = {}
    tick = 0
    open_until = 0
    bad = np.zeros(len(t), bool)
    ahead: dict[int, str] = {}
    m3_routed = busy_booked = unexplained_untaken = 0
    phantoms: list[str] = []
    booked: set[str] = set()
    unjudged = 0

    def _state(a: str, at: int) -> tuple[float, float]:
        times, rooms, rs = nxt[a][:3]
        k = int(np.searchsorted(times, at, side="left"))
        k = min(k, len(rooms) - 1)
        return float(rooms[k]), float(rs[k])

    def _able(a: str, rpc: float, at: int) -> bool:
        kind = a.rsplit("-", 1)[0]
        if rpc + 1e-9 < floor_rpc.get(kind, 0.0):
            return False
        return not (kind in R.room_capped and _state(a, at)[0] < rpc - EXACT)

    def _full(a: str, rpc: float, at: int) -> bool:
        """M3's full size (`survey_reading.max_size_micros`: the cap at headroom 1.0). On a phase cut to the room with
        the design's ask known: the ask, cut to the room (its next booked trade's), in micros at this signal's stop
        reaches the phase's cap. Otherwise estimated from the account's nearest booked trade (its last before, else
        its next): its dollars at the stop re-sized here reach the cap -- the phase's (the funded entry tier's) or that
        trade's contracts if more (a higher tier) -- or it was booked at its cap (its ask unknown, at least the cap)."""
        kind = a.rsplit("-", 1)[0]
        cap0 = R.combine_cap_micros if kind == "combine" else R.funded_cap_micros
        if kind in R.room_capped and want is not None and kind == "combine":
            return math.floor(min(want.combine, _state(a, at)[0]) / rpc + 1e-9) >= cap0
        times, dollars, micros = nxt[a][0], nxt[a][3], nxt[a][4]
        k = max(int(np.searchsorted(times, at, side="left")) - 1, 0)
        cap = max(cap0, int(micros[k]))
        return int(micros[k]) >= cap or math.floor(float(dollars[k]) / rpc + 1e-9) >= cap

    for d, grp in ev.groupby("date", sort=True):
        live = [a for a in by if first_d[a] <= d <= last_d[a]]
        for a in sorted(live, key=lambda x: pos[x]):
            stamps.setdefault(a, tick)
        used: set[str] = set()
        for e in grp.itertuples():
            at = int(e.entry)
            acct = e.acct if isinstance(e.acct, str) else None
            if at < open_until + gap - MINUTE_NS:      # the engine's entry is the fill bar's end, a minute on
                if acct is not None:
                    busy_booked += 1
                else:
                    continue
            rpc = float(e.stop) * R.tick * R.point_value
            line = sorted((a for a in live if a not in used and at <= last_in[a] and _able(a, rpc, at)),
                          key=lambda a: (stamps[a], pos[a]))
            if acct is not None:
                if acct in by and acct.startswith("combine") and acct not in booked:
                    unjudged += int(bool(line) and line[0] != acct)
                elif line and line[0] != acct and acct in by:
                    bad[row_at[int(e.row)]] = True
                    ahead[int(e.row)] = line[0]
                booked.add(acct)
                tick += 1
                stamps[acct] = tick
                used.add(acct)
                held = getattr(e, _exit_col(_state(acct, at)[1]), None) if acct in by else None
                held = int(e.exit) if held is None or pd.isna(held) or int(held) == NO_TIME else int(held)
                open_until = max(open_until, held)          # held to the table's exit at its R (D-349), not a cut
                continue
            if not bool(e.m3):
                unexplained_untaken += 1
                continue
            top = next((a for a in line if _full(a, rpc, at)), None)
            if top is None:
                unexplained_untaken += 1
                continue
            tick += 1
            stamps[top] = tick
            used.add(top)
            m3_routed += 1
            phantoms.append(f"{d} {top}")
            ex_t = getattr(e, _exit_col(_state(top, at)[1]), None)
            if ex_t is not None and not pd.isna(ex_t) and int(ex_t) != NO_TIME:
                open_until = max(open_until, int(ex_t))
    ex = [f"{r.date} {r.acct} (log row {int(r.row) + 1}): {ahead[int(r.row)]} stood ahead in the replayed order"
          for r in t[bad].head(MAX_EXAMPLES).itertuples()]
    return Check("rotation", "FLAG" if bad.any() else "PASS",
                 f"{int(bad.sum())} of {len(t)} trades went to an account while the engine's replayed router "
                 f"(D-216, D-318, D-429) would have given them to another; modelled beside: {m3_routed} untaken signals "
                 "before a major release routed and stood aside at full size (M3, `combined_news.M3Draw.__call__`: "
                 "the stamp, the day's trade and the hold spent with nothing in the log), "
                 f"the other untaken signals (a share {unexplained_untaken / max(len(ev), 1):.3f} of those replayed) "
                 "taken as ones no account could take"
                 + (f"; {busy_booked} booked trades inside the replay's one-position hold (the replay's hold "
                    "differs from the engine's there)" if busy_booked else "")
                 + (f"; {unjudged} evaluations' first trades not judged (the log carries no purchase date, so the "
                    "stamp an evaluation waits from before its first trade is unknown)" if unjudged else ""),
                 {"trades": len(t), "passed_over": int(bad.sum()), "m3_stand_asides_replayed": m3_routed,
                  # shares, not counts: a count of signals can reach the licence guard's level band
                  "untaken_unexplained_share": unexplained_untaken / max(len(ev), 1), "booked_inside_hold": busy_booked,
                  "first_trades_unjudged": unjudged}, ex,
                 {"m3_stand_asides": phantoms,
                  "first_seen_before_first_trade": sorted(f"{a} {first_d[a]}" for a in by
                                                          if first_d[a] < str(by[a]["date"].iloc[0]))})


# ------------------------------------------------------------------------------------------------- the Studio


def fetch_studio(run_id: str, url: str = STUDIO_URL, timeout: float = STUDIO_TIMEOUT_S) -> tuple[dict | None, str]:
    """The Studio's run payload, or (None, why) when the Studio does not answer or the run is not done."""
    import urllib.error
    import urllib.parse
    import urllib.request

    full = f"{url.rstrip('/')}/api/runs/{urllib.parse.quote(str(run_id), safe='')}"
    try:
        with urllib.request.urlopen(full, timeout=timeout) as fh:
            d = json.loads(fh.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return None, f"the Studio at {url} did not answer ({type(e).__name__})"
    if not isinstance(d, dict) or d.get("status") != "done" or not isinstance(d.get("payload"), dict):
        return None, f"the Studio's run {run_id} is not done"
    return d["payload"], ""


def journey_of(studio: Mapping[str, Any], journeys: Sequence[Journey]) -> Journey | None:
    """The journey whose log the Studio's run replays (its upload's file name in the run's log source)."""
    src = str((studio.get("log") or {}).get("source", ""))
    hits = [j for j in journeys if f"{j.name}.csv" in src]
    return hits[0] if len(hits) == 1 else None


def studio_parity(t: pd.DataFrame, studio: Mapping[str, Any]) -> Check:
    from extended import studio_export as SE

    tr = list((studio.get("replay") or {}).get("trades") or [])
    s = pd.DataFrame(tr)
    if s.empty:
        return Check("studio_parity", "SKIP", "the Studio's run holds no replayed trade")
    s["date"] = SE.trading_days(s["entry_time"])
    s["t"] = pd.to_datetime(s["entry_time"], utc=True)
    s = s.sort_values(["date", "t"], kind="stable")
    s["k"] = s.groupby("date").cumcount()
    e = t.sort_values(["date", "timestamp_in"], kind="stable").copy()
    e["k"] = e.groupby("date").cumcount()
    j = e.merge(s[["date", "k", "kind", "contracts", "pnl"]], on=["date", "k"], how="outer",
                suffixes=("", "_studio"), indicator=True)
    both = j[j["_merge"] == "both"]
    d_kind = both["kind"] != both["kind_studio"]
    d_n = both["contracts"].astype(float) != both["contracts_studio"].astype(float)
    d_pnl = (both["pnl_net"].astype(float) - both["pnl"].astype(float)).abs() >= CENT
    diff = d_kind | d_n | d_pnl
    only_e, only_s = int((j["_merge"] == "left_only").sum()), int((j["_merge"] == "right_only").sum())
    n = len(both)
    spec = studio.get("spec") or {}
    known = {"need_aware_exits": spec.get("need_aware_exits"), "cross_account_rule": spec.get("cross_account_rule"),
             "fee_schedule": spec.get("fee_schedule")}
    beside = ("the Studio's known spec differences: need-aware exits " + ("on" if known["need_aware_exits"] else "off")
              + ", the cross-account rule " + ("on" if known["cross_account_rule"] else "off")
              + ", fee re-pricing " + ("on" if known["fee_schedule"] else "off")
              + " (the engine's journey has need-aware cuts and its own fees; the Studio sizes by its own policy)")
    share = float(diff.sum()) / n if n else float("nan")
    summ = (f"{n} trades joined on (trade date, order in the day), {only_e} only in the export, {only_s} only in the "
            f"Studio; {int(diff.sum())} differ ({share:.3f}): kind {int(d_kind.sum())}, contracts {int(d_n.sum())}, "
            f"net dollars {int(d_pnl.sum())}. Beside: {beside}")
    ex = [f"{r.date} trade {int(r.k) + 1} of the day: kind {r.kind}/{r.kind_studio}, contracts "
          f"{int(r.contracts)}/{int(r.contracts_studio)}, net ${float(r.pnl_net):,.2f}/${float(r.pnl):,.2f}"
          for r in both[diff].head(MAX_EXAMPLES).itertuples()]
    bad = int(diff.sum()) + only_e + only_s
    return Check("studio_parity", "FLAG" if bad else "PASS", summ,
                 {"joined": n, "only_export": only_e, "only_studio": only_s, "differ": int(diff.sum()),
                  "differ_share": share, "kind": int(d_kind.sum()), "contracts": int(d_n.sum()),
                  "net_dollars": int(d_pnl.sum())}, ex, {"studio_spec": known})


def engine_reading(manifest: Mapping[str, Any] | None, folder: Path, why: str = "") -> Check:
    if manifest is None:
        return Check("engine_reading", "SKIP", why or "no checkpoint reading given")
    p = manifest.get("parameters") or {}
    ref = p.get("refused")
    same = Path(str(p.get("studio_folder", ""))).resolve() == Path(folder).resolve()
    where = "this export's reading" if same else f"a reading of another folder ({Path(str(p.get('studio_folder', ''))).name})"
    summ = (f"{where}, cell {p.get('cell')}: " + (f"REFUSED -- {ref}" if ref else "not refused"))
    return Check("engine_reading", "REPORT", summ, {"refused": bool(ref), "same_folder": bool(same)})


# ------------------------------------------------------------------------------------------------- the audit


def audit_journey(j: Journey, R: Rules, want: Intended | None, signals: pd.DataFrame | None,
                  studio: Mapping[str, Any] | None, bar_times: np.ndarray | None = None) -> list[Check]:
    t = prepare(j.log)
    out = mechanics(t, j.days, R, bar_times)
    out += [supply(t, j.days, signals), eval_timing(t, j.days, R), funded_timing(t, j.days, studio),
            risk_fidelity(t, R, want), conduct(t, R), exits(t, R), rotation(t, R, signals, want, j.days)]
    return out


def audit_export(folder: Path | str, *, studio: Mapping[str, Any] | None = None, studio_why: str = "",
                 studio_run: str | None = None, reading: Mapping[str, Any] | None = None, reading_why: str = "",
                 declaration: Path | str = DRAFT, bar_times: np.ndarray | None = None) -> dict[str, Any]:
    """The audit of one export folder. `bar_times`: the bar store's open times (epoch seconds, `bar_calendar`) --
    given, an entry is checked against the first bar at or after alert + latency; None, the latency is checked exact."""
    ex = load_export(folder)
    R = rules()
    want = intended_of(ex.cell_id, declaration) if ex.cell_id else None
    sj = journey_of(studio, ex.journeys) if studio is not None else None
    per: dict[str, list[Check]] = {}
    for j in ex.journeys:
        mine = studio if (sj is not None and j.name == sj.name) else None
        checks = audit_journey(j, R, want, ex.signals, mine, bar_times)
        if studio_run is None:
            checks.append(Check("studio_parity", "SKIP", "no Studio run given"))
        elif studio is None:
            checks.append(Check("studio_parity", "SKIP", studio_why or "the Studio's run was not read"))
        elif mine is None:
            checks.append(Check("studio_parity", "SKIP" if sj is not None else "FLAG",
                                f"the Studio's run {studio_run} replays another journey" if sj is not None else
                                f"the Studio's run {studio_run} replays none of this folder's journeys"))
        else:
            checks.append(studio_parity(prepare(j.log), studio))
        checks.append(engine_reading(reading, ex.folder, reading_why))
        per[j.name] = checks
    risk_gate([c for cs in per.values() for c in cs], reading)
    # the folder's own name only: a full path can carry a number the licence guard reads as a level
    return {"task": TASK, "folder": ex.folder.name, "cell": ex.cell_id, "studio_run": studio_run,
            "journeys": {k: {"label": next(j.label for j in ex.journeys if j.name == k),
                             "days": len(next(j.days for j in ex.journeys if j.name == k)),
                             "trades": len(next(j.log for j in ex.journeys if j.name == k)),
                             "checks": [asdict(c) for c in v]} for k, v in per.items()},
            "headline": headline(per),
            "journey_lines": journey_lines(ex.journeys),
            "thresholds": {"MAX_DRY_SESSIONS": MAX_DRY_SESSIONS, "MAX_EVAL_SESSIONS": MAX_EVAL_SESSIONS,
                           "MAX_PAYOUT_SESSIONS": MAX_PAYOUT_SESSIONS, "LATENCY_MINUTES": LATENCY_MINUTES,
                           "CENT": CENT},
            "rules": asdict(R), "intended": asdict(want) if want else None}


def journey_lines(journeys: Sequence[Journey]) -> list[str]:
    """One line a journey for the headline: its label, its sessions (the day set), its trades and its first and last
    trade dates -- a journey that starts late (a short one) is seen before its checks are read."""
    out = []
    for j in journeys:
        d = sorted(str(x)[:10] for x in j.log["h4_trade_date"]) if len(j.log) and "h4_trade_date" in j.log else []
        span = f"trades {d[0]} to {d[-1]}" if d else "no trade"
        out.append(f"{j.label}: {len(j.days)} sessions, {len(j.log)} trades, {span}")
    return out


def _worst(statuses: Sequence[str]) -> str:
    return min(statuses, key=STATUSES.index) if statuses else "SKIP"


def headline(per: Mapping[str, Sequence[Check]]) -> list[dict[str, Any]]:
    out = []
    for key, title in CHECKS:
        got = [(name, c) for name, cs in per.items() for c in cs if c.key == key]
        out.append({"key": key, "title": title, "status": _worst([c.status for _, c in got]),
                    "journeys": {name: c.status for name, c in got}})
    return out


def _label(name: str) -> str:
    return Journey(name, pd.DataFrame(), []).label


def render_md(a: Mapping[str, Any]) -> str:
    js = a["journeys"]
    n = {s: sum(h["status"] == s for h in a["headline"]) for s in STATUSES}
    lines = [f"# Checkpoint audit ({TASK})", "",
             f"Folder `{Path(a['folder']).name}`; design `{a['cell']}`; {len(js)} journeys; Studio run "
             f"{a['studio_run'] or 'none'}. Exploratory: the audit decides nothing; it finds defects before an export "
             "goes to the operator.", "",
             f"**{n['FAIL']} FAIL, {n['FLAG']} FLAG, {n['PASS']} PASS** (each check's worst over the journeys).", "",
             "Journeys:", "", *[f"- {x}" for x in a.get("journey_lines", [])], "",
             "## Headline", ""]
    title = dict(CHECKS)
    for h in a["headline"]:
        each = "; ".join(f"{js[k]['label']}: {next(c for c in js[k]['checks'] if c['key'] == h['key'])['summary']}"
                         for k in h["journeys"] if h["journeys"][k] != "SKIP" or h["status"] == "SKIP")
        lines.append(f"- **{h['status']}** {title[h['key']]} -- {each}")
    for k, j in js.items():
        lines += ["", f"## Journey {j['label']} ({j['trades']} trades, {j['days']} sessions)", ""]
        for c in j["checks"]:
            lines.append(f"- **{c['status']}** {title[c['key']]}: {c['summary']}")
            lines += [f"    - {e}" for e in c["examples"]]
        sup = next(c for c in j["checks"] if c["key"] == "supply")
        tab = sup["detail"].get("by_month_and_session") or []
        names = sup["detail"].get("sessions_named") or []
        if tab:
            lines += ["", "Share of sessions with a signal / with a trade, by month and session:", "",
                      "| month | sessions | any trade | " + " | ".join(names) + " |",
                      "|---|---|---|" + "---|" * len(names)]
            for r in tab:
                lines.append(f"| {r['month']} | {r['sessions']} | {r['traded_share']:.2f} | " + " | ".join(
                    f"{r[f'{s}_signal_share']:.2f} / {r[f'{s}_trade_share']:.2f}" for s in names) + " |")
    lines += ["", "Thresholds: " + ", ".join(f"{k} {v}" for k, v in a["thresholds"].items()) + ".", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------- no price


_NUM = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)")


def _keys(x: Any) -> list[str]:
    if isinstance(x, dict):
        return [str(k) for k in x] + [k for v in x.values() for k in _keys(v)]
    if isinstance(x, list):
        return [k for v in x for k in _keys(v)]
    return []


def price_findings(text: str, keys: Sequence[str] = ()) -> list[str]:
    """The licence guard's level rule on every number of `text` (a number inside its NQ band on the tick grid) and its
    name rule on every key or table header given: what it finds (names and positions only, never the value)."""
    from extended import price_levels as PL

    out = []
    for m in _NUM.finditer(text):
        v = float(m.group(0).replace(",", ""))
        if bool(PL.on_level(np.array([v]))[0]):
            out.append(f"a number in the level band at character {m.start()}")
    out += [f"a level name {k!r}" for k in keys if PL.is_level_name(k)]
    return out


def _md_headers(md: str) -> list[str]:
    lines = md.splitlines()
    return [c.strip() for i, ln in enumerate(lines[:-1]) if ln.startswith("|") and lines[i + 1].startswith("|---")
            for c in ln.strip("|").split("|")]


def write_audit(folder: Path | str, a: Mapping[str, Any], *, replace: bool = False) -> tuple[Path, Path]:
    """`audit.md` and `audit.json` into the export folder, refused under `results/`, OneDrive or a git tree, over an
    earlier audit unless `replace`, or when the licence guard finds a level or a level name in either text."""
    from extended import studio_export as SE

    p = Path(folder).resolve()
    SE.guard_out_dir(p / "audit-location-check")            # the folder's location only: nothing is made
    md = render_md(a)
    js = json.dumps(a, indent=1, default=str, allow_nan=True)
    bad = price_findings(md, _md_headers(md)) + price_findings(js, _keys(a))
    if bad:
        raise AuditRefused(f"REFUSED: the licence guard finds {len(bad)} in the audit, e.g. {bad[:3]}; nothing written")
    out = (p / "audit.md", p / "audit.json")
    if not replace and any(x.exists() for x in out):
        raise AuditRefused(f"REFUSED: an audit is already in {p} (pass --replace to write over the audit's own files)")
    for x, text in zip(out, (md, js)):
        with open(x, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return out


__all__ = ["TASK", "MAX_DRY_SESSIONS", "MAX_EVAL_SESSIONS", "MAX_PAYOUT_SESSIONS", "CENT", "EXACT", "LATENCY_MINUTES",
           "CHECKS", "MECHANICS", "STATUSES", "AuditRefused", "Check", "Rules", "rules", "Intended", "intended_of",
           "Journey", "Export", "load_export", "prepare", "mechanics", "combine_state", "exits", "dry_runs", "supply",
           "eval_timing", "funded_timing", "risk_rows", "risk_fidelity", "conduct", "rotation", "fetch_studio",
           "journey_of", "studio_parity", "engine_reading", "audit_journey", "audit_export", "headline", "render_md",
           "price_findings", "write_audit"]

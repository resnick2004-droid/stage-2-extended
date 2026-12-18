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

**Q-305 (E-422, the operator's #17 and #20)** strengthens the audit; each new check has a planted defect that FLAGs or
FAILs and a clean case that passes (`tests/test_checkpoint_audit.py`):

* **The funded micro cap** is the registered sizing's at the account's balance (`sizing.SizingRule.cap_micros` on the
  ledger's `funded_scaling_plan` ladder, `rules.yaml` near :925-950), the balance from the funded rebuild; the entry
  tier only where no rebuild is had.
* **`in_day_set`** reports beside the day set's void dates (`results/search_calendar.csv`, each reading class) and the
  trades on them.
* **Placeable levels** (FAIL): every entry, stop and target on the tick grid -- a need-aware cut at a fractional tick
  is an order no trader can place.
* **Exits**: a need-aware cut may also sit at the smallest whole tick covering the need (Q-304's placeable targets).
* **Dead and zombie evaluations** (FLAG; FAIL past the cap): an evaluation not passed or failed whose room at a close
  cannot fund the median stop's risk a micro (the design's signals on the journey's dates) holds its seat: counted in
  slot-sessions, between its trades and -- when it never trades again and never ends -- to the journey's end (its life
  extended there); below the registered stand-aside floor it can take no signal at all ("dead"). The live accounts
  (an evaluation from its first trade, a funded account from the session after its pass, each to its end or the
  journey's) stay within the design's joint cap on accounts, every session.
* **Idle seats per slot** (FLAG): the accounts laid on the design's seats (each in the seat freed most recently), and
  every slot-session with no trade by cause -- out of room, zombie, seat wait (a funded account before its opening),
  no signal, news (the account's M3 stand-aside), rotation (the signals went to other accounts), purchase wait (an
  empty seat after its account ended: the log carries no purchase date); FLAG on zombie seats or an empty run past
  `MAX_DRY_SESSIONS`. `supply` reports the same per slot.
* **Shrunk evaluation trades** (FLAG): risk below `SHRUNK_LINES` of the ask (the design's evaluation risk, capped at
  the phase's micros at the trade's stop).
* **Signals lost on news days** (FLAG; FAIL on a sidecar row that contradicts the log): from the export's
  `_stand_asides.csv` (Q-305 #23a), by reason; without one, estimated from the signal table (an M3-bound signal of a
  journey date nobody booked).
* **Funded payouts rebuilt** (FAIL on a room that differs; FLAG on an early payout or a request-day death): every
  funded account replayed session by session through the vendored close-of-day rules (`lockstep.py` near :784-843:
  the trailing floor and its lock, the winning days, the eligibility, the request, the floor hardened at the payout,
  the excluded request day), each value from the verified ledger (`rules_from_ledger`) and the design's protocol; the
  log's room checked at every funded trade. Reported: sessions to the first payout (also `funded_timing`), the
  never-paid accounts, the deaths on a request day, the payouts requested before the floor locked ("early").
* **Conduct warnings** (FLAG): two or more accounts at the loss limit on one day, losers larger than winners after
  fees in a phase, a trade whose risk at its stop exceeds its room ("loss limit as a stop") -- the Responsible
  Trading Program's triggers and its "don't" list (`rules.yaml` `responsible_trading_program`); the share of trades at
  the maximum position beside.
* **Purchases** (FLAG): evaluations bought per A11 window (their first trade's session: the log carries no purchase
  date) against A11's cap, and the evaluations failed and replaced within the window, beside the ledger's conduct rows
  (`combine_count_limit`: excessive purchases; `prohibited_trading_strategies`: account stacking), which publish no
  threshold.

**Q-305b (E-430)** reads Q-304's account conventions as the design's job carries them (`Terms`, from
`studio_mirror.design_job`, which applies them); each change has a planted defect (`tests/test_checkpoint_audit.py`):

* **The regime scale (#13)**: a contract's dollars a tick are a micro's times its session's s_d (the log's
  `h4_regime_scale`, the day set's `regime_scale`); the gross dollars, the risk a contract, the shrunk ask, the
  router's can-take test and the out-of-room and median lines read it; FAIL on a scale the columns contradict.
* **Placeable levels (#8)**: every target whole, and the race's notes (`h4_G_whole`, `h4_L_whole`, `h4_room_placed`)
  the levels the log carries; a floor cut at a whole tick loses the placed room, leaving under one tick.
* **Exits (#7)**: the need carries the margin (a pass's: the effective target plus m x the profit target less the
  balance; the consistency allowance's: (0.55 - m) x the effective target less the day's gain, rounded down), and the
  race's `h4_need_asked` is the one rebuilt; #8's declared corner (the least target, the need exceeded) is accepted.
* **Shrunk trades** split by cause: a need cut (#8, `h4_need_scaled` from `h4_contracts_asked`), a room cut, or
  unexplained; the `below_min` stand-asides beside.
* **#9's crumb close**: a funded account whose room at a close is under the crumb room ends there ("out of room"),
  an ending and not a zombie; a trade after it FAILs the rebuild.
* **#18**: with the room cap on both phases, a trade risking more than its room FAILs `conduct_rtp`.
* **News**: the sidecar's M3 rows beside the router replay's estimate; an M3 row on no signal of the table FAILs.
* **The cell (item 4)**: a checkpoint reading of another cell than the export's (its `export_manifest.json`, else
  its README) is refused, as is an export whose manifest and README name different cells.
"""
from __future__ import annotations

import dataclasses
import json
import math
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np
import pandas as pd

TASK = "Q-305"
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
#: Q-305: an evaluation trade's risk below these shares of its ask is shrunk (the operator: "kill it rather than
#: undersizing"); the first FLAGs
SHRUNK_LINES = (0.5, 0.25)
#: Q-305: the stand-aside reasons that are news (M3, `combined_news.M3Draw`; the sidecar's `reason`)
NEWS_REASONS = ("m3",)
#: Q-305: an idle slot-session's causes, in the order they are tried
SEAT_CAUSES = ("traded", "out_of_room", "dead", "zombie", "seat_wait", "no_signal", "news", "rotation",
               "purchase_wait", "not_yet_used", "no_trade_leaf", "idle_at_trading_leaf", "idle_at_abandon_leaf")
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
    ("placeable_levels", "entry, stop and target on the tick grid"),
    ("supply", "supply: sessions with no trade"),
    ("eval_timing", "evaluation timing"),
    ("funded_timing", "funded timing to the first payout"),
    ("risk_fidelity", "risk fidelity and the realised-risk gate"),
    ("conduct", "conduct: the account-deciding position"),
    ("exits", "exits: need-aware cuts, floor cuts, the room"),
    ("rotation", "rotation: the longest-waiting account that can take the trade"),
    ("zombies", "dead and zombie evaluations; the live accounts within the cap"),
    ("idle_seats", "idle seats per slot, by cause"),
    ("shrunk_trades", "shrunk evaluation trades"),
    ("news_losses", "signals lost on news days"),
    ("funded_payouts", "funded payouts rebuilt"),
    ("conduct_rtp", "conduct warnings: the Responsible Trading Program's triggers"),
    ("purchases", "evaluations bought per window"),
    ("studio_parity", "Studio parity"),
    ("engine_reading", "the engine reading"),
)
MECHANICS = CHECKS[:10]
#: Q-306d: the solved table's checks, in an export run under `--table` only (`checkpoint_table`; absent otherwise, so
#: an export without a table audits as before)
TABLE_CHECKS: tuple[tuple[str, str], ...] = (
    ("table_match", "the solved table: each trade's risk and R its leaf's at the account's state"),
    ("table_conduct", "the solved table's conduct flags beside the trades that hit them"),
    ("table_idle", "the solved table: each session an account did not trade against its leaf there (abandons "
                   "inferred from the table, not observed)"),
)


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
    #: Q-305: the registered sizing's funded cap in micros from each balance threshold of the ledger's ladder
    #: (`SizingRule.cap_micros("funded", threshold)`; `funded_scaling_plan`)
    funded_ladder: tuple[tuple[float, int], ...] = ()
    #: Q-305: the funded account's close-of-day rules, from `rules_from_ledger` (the vendored engine's names)
    funded_rules: tuple[tuple[str, Any], ...] = ()


#: Q-305: the funded rebuild's rules (`rules_from_ledger` attributes the vendored `FundedAccount` reads)
FUNDED_RULE_NAMES = ("xfa_mll_start", "xfa_lock_at", "mll", "std_winning_day_min", "std_winning_days",
                     "payout_max_frac_of_balance", "std_cap", "payout_min", "require_profit_since_payout",
                     "liquidate_at_floor")


def funded_cap(R: Rules, balance: float) -> int:
    """The funded micro cap at `balance` (the ladder's tier: the highest threshold at or below it); the entry tier
    without a ladder."""
    cap = R.funded_cap_micros
    for th, c in R.funded_ladder:
        if balance >= th:
            cap = int(c)
    return int(cap)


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
    from propedge.contract.adapter import rules_from_ledger

    rl = rules_from_ledger()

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
                 room_capped=tuple(str(k) for k in (sz.room_cap or ())),
                 funded_ladder=tuple((float(th), int(sz.cap_micros("funded", float(th))))
                                     for th in sz.ladder.thresholds),
                 funded_rules=tuple((k, getattr(rl, k)) for k in FUNDED_RULE_NAMES))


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


@dataclass(frozen=True)
class Terms:
    """Q-305: the design's journey terms the new checks read, from the engine's own job (`studio_mirror.design_job`:
    `survey_runner.job_args` on the design's keys, the combined runner's news keys)."""

    seats: int                  # the joint cap on accounts (path `max_total_accounts`, else A6's seats)
    purchase_k: int | None      # A11 (path `purchase_budget`)
    purchase_window: int | None
    payout_path: str
    payout_frac: float
    keep_balance: float
    request_day_excluded: bool  # the payout timing's request day left out of the new cycle
    vendored_funded: bool       # the vendored accounts (no A18 elig; A14's election admitted, Q-306d): the rebuild's
    #: Q-305b: the design job's account conventions (Q-304), read from the job: whether it carries them, #7's margin,
    #: the phases its sizing cuts to the room (#18: both), #9's crumb room (None: no crumb close), #8's placement
    conventions: bool = False
    margin: float = 0.0
    room_capped: tuple[str, ...] = ()
    crumb_room: float | None = None
    placeable: bool = False
    min_target_ticks: int | None = None
    #: Q-306d: A14's DLL election (Q-282), read from the job's elected classes: the limit (None: not elected) and the
    #: job's own Standard-path cap (the election's doubled one; None: the ledger's) -- the funded rebuild's terms
    dll: float | None = None
    std_cap: float | None = None


def _stripped(cls: Any, base: type, convention: str) -> tuple[bool, float | None]:
    """Whether `cls` is the vendored `base` under at most Q-304's class (`convention`: the attribute its factory sets
    in the class's own dict) and Q-282's elected class, in that order (`combined_conventions.crumb_class` /
    `margin_class` over `dll_election.elected_class`), and the election's limit (None: not elected). None (the path's
    default) is the vendored class; `base` itself, as before Q-306d, is not (a path names a class only to change
    it)."""
    if cls is None:
        return True, None
    c, layers = cls, 0
    if convention in vars(c):
        c, layers = c.__mro__[1], layers + 1
    dll = vars(c).get("Q282_ELECTED_DLL")
    if dll is not None:
        c, layers = c.__mro__[1], layers + 1
    return (c is base and layers > 0), (None if dll is None else float(dll))


def design_terms(cell_id: str, declaration: Path | str = DRAFT) -> Terms:
    from extended import studio_mirror as SM
    from extended import use_vendored_stage2

    _, args, _ = SM.design_job(cell_id, declaration)
    path, proto = args["path"], args["draws"]["protocol"]
    timing = path["payout_timing"] if "payout_timing" in path else SM.path_default("payout_timing")
    use_vendored_stage2()
    from propedge.contract.payout_timing import request_day_excluded

    from propedge.campaign.lockstep import CombineAccount, FundedAccount

    from extended import combined_conventions as CC

    pb = path.get("purchase_budget")
    seats = path.get("max_total_accounts") or proto.max_concurrent_accounts
    conv = CC.check(args.get(CC.KEY))
    fcls, ccls = path.get("funded_account_cls"), path.get("combine_account_cls")
    crumb = getattr(fcls, "Q304_CRUMB_ROOM", None)
    # Q-305b: Q-304's classes are the vendored ones with #9's close (funded) and #7's margin (evaluation) added: the
    # funded rebuild reads the vendored rules and the crumb's close beside them. Q-306d: and A14's election under them
    # (`dll_election.elected_class`, the limit on both classes): the rebuild reads its limit and the doubled cap
    f_ok, dll = _stripped(fcls, FundedAccount, "Q304_CRUMB_ROOM")
    c_ok, c_dll = _stripped(ccls, CombineAccount, "Q304_MARGIN")
    vendored = f_ok and c_ok and c_dll == dll
    std_cap = None if dll is None else float(path["rules"].std_cap)
    sizing = args["draws"]["sizing"]
    return Terms(seats=int(seats), purchase_k=None if pb is None else int(pb[0]),
                 purchase_window=None if pb is None else int(pb[1]), payout_path=str(proto.payout_path),
                 payout_frac=float(proto.payout_frac), keep_balance=float(proto.keep_balance),
                 request_day_excluded=bool(request_day_excluded(timing)), vendored_funded=bool(vendored),
                 conventions=conv is not None, margin=float(getattr(ccls, "Q304_MARGIN", None) or 0.0),
                 room_capped=tuple(str(k) for k in (getattr(sizing, "room_cap", None) or ())),
                 crumb_room=None if crumb is None else float(crumb),
                 placeable=bool(conv is not None and conv.placeable),
                 min_target_ticks=None if conv is None else int(conv.min_target_ticks),
                 dll=dll if vendored else None, std_cap=std_cap if vendored else None)


@dataclass
class Journey:
    name: str                   # the log's file stem
    log: pd.DataFrame
    days: list[str]
    stand_asides: pd.DataFrame | None = None   # Q-305 #23a: the journey's `_stand_asides.csv`, if the export has one
    scales: dict[str, float] | None = None     # Q-305b: each session's regime scale (the day set's column), if any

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
    manifest: dict | None = None               # Q-305b: the export's own manifest (`export_manifest.json`), if any


_README_CELL = re.compile(r"^Design (\S+) \(", re.M)
#: Q-305 #23a: a journey's stand-aside sidecar (`combined_checkpoint.STAND_ASIDES_SUFFIX`)
STAND_ASIDES_SUFFIX = "_stand_asides.csv"
#: Q-305b: the export's own manifest (`combined_checkpoint.EXPORT_MANIFEST`)
EXPORT_MANIFEST = "export_manifest.json"


def load_export(folder: Path | str) -> Export:
    """The export folder's journeys (each `zero-edge_*.csv` with its `_days.csv`), the signal table, the README and
    (Q-305b) the export's manifest; a manifest naming another cell than the README is refused."""
    from extended import studio_export as SE

    p = Path(folder)
    if not p.is_dir():
        raise AuditRefused(f"REFUSED: {p} is not a folder")
    readme = (p / "README.txt").read_text(encoding="utf-8") if (p / "README.txt").exists() else ""
    m = _README_CELL.search(readme)
    journeys = []
    for f in sorted(p.glob("zero-edge_*.csv")):
        if f.name.endswith(("_days.csv", STAND_ASIDES_SUFFIX)):
            continue
        dpath = f.with_name(f.stem + "_days.csv")
        if not dpath.exists():
            raise AuditRefused(f"REFUSED: the journey {f.name} has no day set")
        log = pd.read_csv(f, float_precision="round_trip")
        days, scales = SE.read_day_set(dpath)
        spath = f.with_name(f.stem + STAND_ASIDES_SUFFIX)
        side = pd.read_csv(spath, dtype=str, keep_default_na=False) if spath.exists() else None
        journeys.append(Journey(f.stem, log, days, side, scales))
    if not journeys:
        raise AuditRefused(f"REFUSED: no journey in {p}")
    sig = None
    if (p / "signals.csv").exists():
        want = ("date", "session", "alert_ct", "entry_ct", "stop_ticks", "m3_release_after_entry")
        # the times and the stop only (no price column is read): the exit at each R for the router's hold
        sig = pd.read_csv(p / "signals.csv", usecols=lambda c: c in want or c.startswith("exit_ct_w"), dtype=str,
                          keep_default_na=False)
    man = None
    if (p / EXPORT_MANIFEST).exists():
        man = json.loads((p / EXPORT_MANIFEST).read_text(encoding="utf-8"))
        if m and str(man.get("cell")) != m.group(1):
            raise AuditRefused(f"REFUSED: the export's manifest names the cell {man.get('cell')!r}, its README "
                               f"{m.group(1)!r}")
    cell = m.group(1) if m else (str(man["cell"]) if man and man.get("cell") else None)
    return Export(p, readme, cell, journeys, sig, man)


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
    # Q-305b: the trade's regime scale (Q-304 #13; 1 on a log without it): its dollars a tick a contract are the micro's
    # times it, so every risk a contract and gross dollar the audit rebuilds is read at it
    sc = (pd.to_numeric(t["h4_regime_scale"], errors="coerce") if "h4_regime_scale" in t
          else pd.Series(np.nan, index=t.index))
    t["scale"] = sc.fillna(1.0).astype(float)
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


def mechanics(t: pd.DataFrame, days: Sequence[str], R: Rules, bar_times: np.ndarray | None = None,
              void: Mapping[str, Mapping[str, str]] | None = None, scales: Mapping[str, float] | None = None,
              terms: "Terms | None" = None) -> list[Check]:
    """The ten mechanics checks. Q-305: the micro cap per row (`cap_micros`, the funded ladder at the account's
    balance, when `prepare`d with it); `void` (date -> reading class -> why, the day set's void dates) reported beside
    the day set; the placeable levels. Q-305b: the gross dollars at the trade's regime scale, the scale its session's
    (`scales`, the day set's) and its dollars a tick a contract the micro's times it; the placeable levels under the
    design's conventions (`terms`)."""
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
    gross = pts * R.point_value * t["scale"] * t["contracts"]
    g_bad = (gross - t["pnl_gross"]).abs() >= CENT
    # Q-305b: the trade's scale is its session's (the day set's) and its dollars a tick a contract the micro's times it
    s_bad = np.zeros(n, bool)
    if scales is not None:
        s_bad |= np.array([abs(float(scales.get(d, np.nan)) - float(x)) > EXACT or not math.isfinite(
            float(scales.get(d, np.nan))) for d, x in zip(t["date"], t["scale"])], bool)
    if "h4_contract_tick_value" in t:
        ctv = pd.to_numeric(t["h4_contract_tick_value"], errors="coerce")
        s_bad |= ((ctv - R.tick * R.point_value * t["scale"]).abs() > EXACT).to_numpy() | ctv.isna().to_numpy()
        s_bad |= ((t["h4_d"].astype(float) - ctv * t["contracts"]).abs() > EXACT * np.maximum(
            1.0, t["h4_d"].astype(float).abs())).to_numpy()
    scaled = bool((t["scale"] != 1.0).any())
    c = _line("gross_dollars", int((g_bad | s_bad).sum()), n, _ex(t, g_bad | s_bad),
              f"book gross dollars other than points x {R.point_value:g} x micros"
              + (" x the session's regime scale" if scaled else "")
              + ", or carry a scale or dollars a tick a contract other than the session's",
              {"gross": int(g_bad.sum()), "scale": int(s_bad.sum()), "scaled_trades": int((t["scale"] != 1.0).sum())})
    out.append(c)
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
    cap = (t["cap_micros"].to_numpy() if "cap_micros" in t
           else np.where(t["kind"] == "combine", R.combine_cap_micros, R.funded_cap_micros))
    k = t["contracts"].astype(float)
    m_bad = (k > cap) | (k < 1) | (k != np.round(k))
    ladder = ", ".join(f"{c} from ${th:,.0f}" for th, c in R.funded_ladder) or f"{R.funded_cap_micros}"
    c = _line("micro_cap", int(m_bad.sum()), n, _ex(t, m_bad),
              f"hold micros outside 1 to the phase cap ({R.combine_cap_micros} evaluation; funded at the account's "
              f"balance on the ladder, {ladder}"
              + ("" if "cap_micros" in t else "; no balance rebuilt: the entry tier") + ")",
              {"cap_combine": R.combine_cap_micros, "cap_funded_entry": R.funded_cap_micros,
               "funded_above_entry_tier": int(((t["kind"] == "funded") & (k > R.funded_cap_micros)).sum())})
    out.append(c)
    dset = set(days)
    d_bad = ~t["date"].isin(dset)
    c = _line("in_day_set", int(d_bad.sum()), n, _ex(t, d_bad), "fall on a date outside the day set")
    if void is not None:
        # Q-305: the day set's void dates beside (the search calendar's flag per reading class), and trades on them
        classes = sorted({k for v in void.values() for k in v})
        per = {k: sorted(d for d in days if k in void.get(d, {})) for k in classes}
        on = {k: int(t["date"].isin(set(per[k])).sum()) for k in classes}
        c.summary += "; void dates in the day set " + ", ".join(
            f"{k} {len(per[k])} ({on[k]} trades on them)" for k in classes)
        c.counts.update({f"void_{k}_dates": len(per[k]) for k in classes})
        c.counts.update({f"trades_on_void_{k}": on[k] for k in classes})
        c.detail["void_dates"] = {k: [f"{d} ({void[d][k]})" for d in per[k]] for k in classes}
    else:
        c.summary += "; void dates not read (no search calendar)"
    out.append(c)
    x_bad = ~(t["timestamp_out"] > t["timestamp_in"])
    out.append(_line("exit_after_entry", int(x_bad.sum()), n, _ex(t, x_bad), "exit at or before their entry"))
    e, s, g = t["entry_price"], t["stop"], t["target"]
    longs = t["sd"] > 0
    b_bad = (longs & ~((s < e) & (e < g))) | (~longs & ~((s > e) & (e > g)))
    out.append(_line("bracket_order", int(b_bad.sum()), n, _ex(t, b_bad), "carry a bracket out of order"))
    out.append(placeable(t, R, terms))
    return out


def _off_grid(x: pd.Series, tick: float) -> np.ndarray:
    v = x.astype(float).to_numpy() / tick
    return np.abs(v - np.round(v)) > 1e-6


def _scale(t: pd.DataFrame) -> pd.Series:
    """Q-305b: each trade's regime scale (`prepare`'s `scale`; 1 on a log without it)."""
    return t["scale"].astype(float) if "scale" in t else pd.Series(1.0, index=t.index)


def _num_col(t: pd.DataFrame, c: str) -> pd.Series:
    """A column of the log as numbers (NaN where blank or absent)."""
    return pd.to_numeric(t[c], errors="coerce") if c in t else pd.Series(np.nan, index=t.index)


def _whole(x: pd.Series) -> np.ndarray:
    v = x.astype(float).to_numpy()
    return np.isfinite(v) & (np.abs(v - np.round(v)) <= 1e-6)


def placeable(t: pd.DataFrame, R: Rules, terms: "Terms | None" = None) -> Check:
    """Q-305: every entry, stop and target on the tick grid -- a level between ticks is an order no trader can place
    (a need-aware cut to the exact need lands between ticks). The exit of a liquidation at the floor is not a placed
    order and is not read.

    Q-305b, under the design's conventions (Q-304 #8, `terms.placeable`): every target whole in ticks; a target the
    race placed whole (`h4_G_whole`) is the log's `h4_G_ticks`; a floor-cut level placed whole (`h4_L_whole`) is the
    log's `h4_L_ticks`, the room the barrier was placed at (`h4_room_placed`) never above the room the account had."""
    off = {c: _off_grid(t[c], R.tick) for c in ("entry_price", "stop", "target")}
    bad = off["entry_price"] | off["stop"] | off["target"]
    full = np.array([target_ticks(r, s) for r, s in zip(t["h4_R"], t["h4_stop_ticks"])], float)
    cut = t["h4_G_ticks"].astype(float).to_numpy() < full - EXACT
    conv = bool(terms is not None and terms.placeable)
    g, gw, lw = t["h4_G_ticks"].astype(float), _num_col(t, "h4_G_whole"), _num_col(t, "h4_L_whole")
    rp = _num_col(t, "h4_room_placed")
    not_whole = ~_whole(g) if conv else np.zeros(len(t), bool)
    g_off = (gw.notna() & ((gw - g).abs() > 1e-6)).to_numpy()
    l_off = (lw.notna() & (((lw - _num_col(t, "h4_L_ticks")).abs() > 1e-6) | ~pd.Series(_whole(lw), index=t.index))
             ).to_numpy()
    r_off = (rp.notna() & (rp > t["h4_room"].astype(float) + CENT)).to_numpy()
    q = not_whole | g_off | l_off | r_off
    c = _line("placeable_levels", int((bad | q).sum()), len(t), _ex(t, bad | q, "a level between ticks"),
              f"carry an entry, stop or target between ticks (tick {R.tick:g})"
              + ("; under the conventions (Q-304 #8) a target not whole, or a whole-tick target, floor-cut level or "
                 "placed room the race's notes contradict" if conv else ""),
              {"entry": int(off["entry_price"].sum()), "stop": int(off["stop"].sum()),
               "target": int(off["target"].sum()), "target_off_grid_cut": int((off["target"] & cut).sum()),
               "target_not_whole": int(not_whole.sum()), "G_whole_differs": int(g_off.sum()),
               "L_whole_differs": int(l_off.sum()), "room_placed_above_room": int(r_off.sum()),
               "G_whole_notes": int(gw.notna().sum()), "L_whole_notes": int(lw.notna().sum()),
               "conventions": conv})
    if (bad | q).any():
        c.summary += (f" (entry {int(off['entry_price'].sum())}, stop {int(off['stop'].sum())}, target "
                      f"{int(off['target'].sum())}, of which {int((off['target'] & cut).sum())} are need-aware cuts"
                      + (f"; target not whole {int(not_whole.sum())}, G_whole differs {int(g_off.sum())}, L_whole "
                         f"differs {int(l_off.sum())}, placed room above the room {int(r_off.sum())}" if conv or
                         q.any() else "") + ")")
    return c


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
            close_floor = min(R.lock_at, max(peak, cum + booked) - R.mll)   # the close's trailing floor (one a day)
            rows.append({"row": int(r.row), "cum_before": cum, "floor": floor, "room": cum - floor, "eff": eff,
                         "cum_after": cum + booked, "room_close": cum + booked - close_floor, "day_before": day_net})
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
    st = pd.DataFrame(rows, columns=["row", "cum_before", "floor", "room", "eff", "cum_after", "room_close",
                                     "day_before"]).set_index("row")
    return st, accts


def exits(t: pd.DataFrame, R: Rules, terms: "Terms | None" = None) -> Check:
    """The need-aware cuts, the floor cuts and the room. Q-305b, under the design's conventions (`terms`): the need is
    D-306's plus #7's margin (the effective target plus m x the profit target less the balance) for a pass, and
    (0.55 - m) x the effective target less the day's gain for the consistency allowance (`h4_need_kind`), rounded
    down to a whole tick there; the race's own need (`h4_need_asked`) must be the one the audit rebuilds; a floor cut
    placed at a whole tick (`h4_room_placed`) loses the placed room, leaving under one tick of the position above the
    floor."""
    st, accts = combine_state(t, R)
    last_rows = {v["last_row"] for v in accts.values()}
    full = np.array([target_ticks(r, s) for r, s in zip(t["h4_R"], t["h4_stop_ticks"])], float)
    cut = t["h4_G_ticks"].astype(float) < full - EXACT
    probs: list[str] = []
    n_cut = {"combine": 0, "funded": 0}
    need_ok = need_bad = cut_lost = funded_cut = asked_bad = consistency = 0
    m = float(terms.margin) if terms is not None else 0.0
    kinds = t["h4_need_kind"].astype(str) if "h4_need_kind" in t else pd.Series("", index=t.index)
    asked = _num_col(t, "h4_need_asked")
    corner = (t["h4_min_target_corner"].astype(str).str.lower().isin(["true", "1", "1.0"])
              if "h4_min_target_corner" in t else pd.Series(False, index=t.index))
    for r in t[cut].itertuples():
        if r.kind != "combine":
            funded_cut += 1
            continue
        n_cut["combine"] += 1
        s = st.loc[int(r.row)]
        kind = str(kinds.loc[r.Index])
        g, dd = float(r.h4_G_ticks), float(r.h4_d)
        if kind == "consistency":                                  # #7: the allowance, rounded down (Q-304 #8)
            consistency += 1
            need = (R.consistency_frac - m) * float(s["eff"]) - float(s["day_before"])
            ok = float(r.pnl_net) <= need + CENT and (r.h4_exit != "target" or float(r.pnl_net) > need - dd - CENT)
        else:
            need = float(s["eff"]) + m * R.profit_target - float(s["cum_before"])
            if r.h4_exit == "target":
                netted = abs(float(r.pnl_net) - need) < CENT            # the cut to the exact need
                if not netted and abs(g - round(g)) <= EXACT:          # Q-305: the smallest whole tick covering it
                    netted = need - CENT <= float(r.pnl_net) < need + dd - CENT
                    if not netted and corner.loc[r.Index] and terms is not None and terms.min_target_ticks:
                        # Q-304 #8's declared corner: the least target, the need exceeded
                        netted = (abs(g - float(terms.min_target_ticks)) <= EXACT
                                  and float(r.pnl_net) >= need - CENT)
                ok = netted and float(s["cum_after"]) >= float(s["eff"]) - CENT and int(r.row) in last_rows
            else:
                cut_lost += 1
                ok = g * dd >= need - CENT                             # the cut target still covers the need
        a = asked.loc[r.Index]
        if pd.notna(a) and abs(float(a) - need) >= CENT:                # the race's need is not the rebuilt one
            asked_bad += 1
            ok = False
        if ok:
            need_ok += 1
        else:
            need_bad += 1
            probs.append(f"{r.date} {r.acct} (log row {int(r.row) + 1}): a need-aware cut that does not net the "
                         "need, does not pass the account, or whose need asked is not the rebuilt one")
    n_cut["funded"] = funded_cut
    fl = t[t["h4_exit"].isin(["floor", "fill_fail"])]
    floor_bad = 0
    placed = _num_col(t, "h4_room_placed")
    for r in fl.itertuples():
        rp = placed.loc[r.Index]
        if pd.notna(rp) and r.h4_exit == "floor":                  # Q-304 #8: the barrier at a whole tick
            gap = float(r.h4_room) - float(rp)
            bad = abs(float(rp) + float(r.pnl_net)) >= CENT or not (-CENT < gap < float(r.h4_d) + CENT)
        else:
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
              "consistency_cuts": consistency, "need_asked_differs": asked_bad, "margin": m,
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


def supply(t: pd.DataFrame, days: Sequence[str], signals: pd.DataFrame | None, sx: "Seats | None" = None) -> Check:
    """Sessions with no trade on any account, and (Q-305) each seat's idle sessions (`seat_table`)."""
    traded = set(t["date"])
    runs = dry_runs(days, traded)
    sig_days = (signals.groupby("date").size().to_dict() if signals is not None else {})
    long_ = [(i, n) for i, n in runs if n > MAX_DRY_SESSIONS]
    # Q-306e (A): the design's signals inside a run as a rate a session, never a count -- a count of four or more
    # digits can reach the licence guard's level band (as `rotation`'s shares, below)
    listing = [{"first": days[i], "last": days[i + n - 1], "sessions": n,
                "signals_per_session": round(sum(sig_days.get(d, 0) for d in days[i:i + n]) / n, 2)}
               for i, n in long_]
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
        summ += ": " + "; ".join(f"{x['first']} to {x['last']} ({x['sessions']} sessions, "
                                 f"{x['signals_per_session']:.2f} signals a session)" for x in listing)
    counts = {"sessions": len(days), "sessions_traded": int(sum(d in traded for d in days)),
              "longest_dry_run": int(top[1]), "runs_over_line": len(long_), "line": MAX_DRY_SESSIONS,
              "unmatched_trades": int((sess == "unmatched").sum())}
    per_seat = []
    if sx is not None:
        per_seat = [{"seat": k + 1, "idle": sum(c != "traded" for c in row),
                     "idle_occupied": sum(c not in ("traded", "purchase_wait", "not_yet_used") for c in row),
                     "empty": sum(c in ("purchase_wait", "not_yet_used") for c in row)} for k, row in enumerate(sx.causes)]
        summ += "; idle sessions per seat " + ", ".join(f"{x['seat']}: {x['idle']}" for x in per_seat)
        counts["idle_per_seat"] = [x["idle"] for x in per_seat]
    return Check("supply", "FLAG" if long_ else "PASS", summ, counts, [],
                 {"runs_over_line": listing, "by_month_and_session": table, "sessions_named": names,
                  "per_seat": per_seat})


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


def funded_timing(t: pd.DataFrame, days: Sequence[str], studio: Mapping[str, Any] | None,
                  fr: "Rebuild | None" = None) -> Check:
    """The funded accounts' lives and, Q-305, the sessions to the first payout from the funded rebuild (FLAG when its
    90th percentile passes `MAX_PAYOUT_SESSIONS`), the Studio's replay beside when given."""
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
    if fr is not None and fr.status == "ok":
        first = [v["payouts"][0]["session"] - v["first"] + 1 for v in fr.accounts.values() if v["payouts"]]
        p90 = _pct(first, 90)
        counts.update({"first_payouts": len(first), "median": _pct(first, 50), "p90": p90,
                       "above_line": int(sum(x > MAX_PAYOUT_SESSIONS for x in first))})
        summ = (base + f"; rebuilt from the log (`funded_payouts`): {len(first)} first payouts, sessions from the first "
                f"trade median {_pct(first, 50):.1f}, 90th percentile {p90:.1f}, {counts['above_line']} above "
                f"{MAX_PAYOUT_SESSIONS}")
        if ttp:
            counts.update({"studio_first_payouts": len(ttp), "studio_median": _pct(ttp, 50)})
            summ += f"; the Studio's replay (its own spec) beside: median {_pct(ttp, 50):.1f}"
        status = "FLAG" if first and p90 > MAX_PAYOUT_SESSIONS else ("PASS" if first else "REPORT")
        return Check("funded_timing", status, summ, counts)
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
    cap = (t["cap_micros"].to_numpy() if "cap_micros" in t
           else np.where(t["kind"] == "combine", R.combine_cap_micros, R.funded_cap_micros)).astype(float)
    rpc = t["h4_stop_ticks"].astype(float) * R.tick * R.point_value * _scale(t)   # Q-305b: a contract's at s_d
    allowance = np.minimum(intended, cap * rpc)
    room_cut = t["kind"].isin(R.room_capped).to_numpy()
    capped = np.where(room_cut, np.minimum(allowance, np.maximum(t["h4_room"].astype(float).to_numpy(), 0.0)),
                      allowance)
    whole_int = np.array([RD.whole_intention(c, r) for c, r in zip(capped, rpc)], float)
    real = t["contracts"].astype(float) * rpc
    whole = np.floor(allowance / rpc + 1e-9)
    k = t["contracts"].astype(float)
    # E-434: #8's declared need cut by count, apart from the gate (`survey_reading.need_scaled`, a false flag refusing)
    from extended import survey_reading as RD2

    asked = _num_col(t, "h4_contracts_asked")
    flags = t["h4_need_scaled"] if "h4_need_scaled" in t else pd.Series(None, index=t.index)
    try:
        scaled = np.array([RD2.need_scaled({"need_scaled": f, "contracts_asked": None if pd.isna(a) else int(a),
                                            "contracts": int(c)}) for f, a, c in zip(flags, asked, k)], bool)
    except RD2.ReadingRefused as e:
        raise AuditRefused(f"REFUSED (E-434): {e}") from e
    cls = np.where(np.abs(real / intended - 1) <= tol + 1e-12, "intended",
                   np.where((k == cap) & (cap * rpc < intended), "at_cap",
                            np.where(k == whole, "whole_micro", np.where(k < whole, "room_cut", "above_after"))))
    return pd.DataFrame({"phase": phase, "intended": intended, "capped": capped, "whole_intention": whole_int,
                         "realised": real, "cls": cls,
                         "within_capped": np.abs(real / capped - 1) <= tol + 1e-12,
                         "within_whole": np.abs(real / whole_int - 1) <= tol + 1e-12, "contracts": k.astype(int),
                         "need_scaled": scaled, "contracts_asked": asked.to_numpy()})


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
    gate = CR.risk_shares([{"intended_risk": a, "intended_capped_risk": b, "realised_risk": c, "contracts": n,
                            "need_scaled": bool(s_), "contracts_asked": None if pd.isna(q) else int(q)}
                           for a, b, c, n, s_, q in zip(known["intended"], known["capped"], known["realised"],
                                                        known["contracts"], known["need_scaled"],
                                                        known["contracts_asked"])])
    n = len(rr)
    # E-434: #8's need-scaled trades are declared need cuts, set apart from the gate's count (counted beside)
    sc_ = rr["need_scaled"].astype(bool)
    n_gate = n - int(sc_.sum())
    unk = (rr["cls"] == "above_after") & ~sc_
    inside = (rr["within_whole"] if form == "whole" else rr["within_capped"]) & ~sc_
    w_lo, w_hi = int((inside & ~unk).sum()), int((inside | unk).sum())
    c_lo, c_hi = int(((rr["within_capped"] & ~sc_) & ~unk).sum()), int(((rr["within_capped"] & ~sc_) | unk).sum())
    parts = "; ".join(f"{p} " + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in c.items() if v)
                      for p, c in sorted(by.items()))
    rng = (lambda a, b: "none booked" if not n_gate else f"{a / n_gate:.3f}" if a == b
           else f"{a / n_gate:.3f} to {b / n_gate:.3f}")
    summ = (f"{n} trades -- {parts}. Within {SP.REALISED_TOL:g} of the {form}-contract intention (the gate's form, "
            f"E-420): {rng(w_lo, w_hi)}" + (f" ({int(unk.sum())} paid-table trades bound it)" if unk.any() else "")
            + f"; of the capped intention (F-13's, beside): {rng(c_lo, c_hi)}"
            + (f"; {int(sc_.sum())} need-scaled trades (Q-304 #8's declared need cuts, E-434) set apart from the gate"
               if sc_.any() else ""))
    counts = {"trades": n, "gate_booked": n_gate, "need_scaled": int(sc_.sum()), "by_phase": by, "intention": form,
              "within_lower": w_lo, "within_upper": w_hi,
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
    b = np.array([c.counts.get("gate_booked", c.counts["trades"]) for c in rf], float)   # E-434: need cuts apart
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
             days: Sequence[str] | None = None, scales: Mapping[str, float] | None = None) -> Check:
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
    a funded account's is the session after the pass it came from (`first_seen`). Q-305b: a signal's risk a contract
    is at its session's regime scale (`scales`, the day set's; else the day's trades', else 1), as the engine's scaled
    blocks carry it into `can_take`."""
    by = {a: x for a, x in t.groupby("acct", sort=False)}
    sc_day = dict(zip(t["date"].astype(str), _scale(t))) if "scale" in t else {}
    sc_day.update({str(k): float(v) for k, v in (scales or {}).items()})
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
            rpc = float(e.stop) * R.tick * R.point_value * float(sc_day.get(str(d), 1.0))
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


# ------------------------------------------------------------------------------------------------- Q-305


@dataclass
class Rebuild:
    """The funded rebuild of one journey (`funded_rebuild`): per account its sessions, payouts and end; per funded row
    the balance before it; the rooms that differ from the log's."""

    status: str                                    # "ok" or "SKIP"
    why: str = ""
    accounts: dict[str, dict[str, Any]] = field(default_factory=dict)
    balance: dict[int, float] = field(default_factory=dict)      # log row -> the balance before the trade
    #: Q-306d: log row -> the account at its session's start (B, F, winning days, profit since the last payout, paid,
    #: the request day, the session, the session it entered its phase), what a risk policy reads (`table_states`)
    state: dict[int, tuple] = field(default_factory=dict)
    #: Q-306d: log row -> the session's P&L before the trade (a collect trade's need: the winning day's minimum less it)
    day_before: dict[int, float] = field(default_factory=dict)
    #: Q-306e: (account, session) -> the account at that session's start, every session the rebuild walks (the
    #: `state` tuple's form): the sessions it did not trade too (`table_idle`)
    sessions: dict[tuple[str, int], tuple] = field(default_factory=dict)
    mismatches: list[str] = field(default_factory=list)
    checked: int = 0


def funded_rebuild(t: pd.DataFrame, days: Sequence[str], R: Rules, terms: Terms | None,
                   scales: Mapping[str, float] | None = None) -> Rebuild:
    """Every funded account replayed from its first trade to its death or the journey's end, one session at a time,
    through the vendored close-of-day rules (`lockstep.py` `FundedAccount.trade_day` near :784-843, the Standard path):
    the trade booked (liquidated at the floor), a death at the floor; at the close the trailing floor locked at
    `xfa_lock_at`, the excluded request day, the winning day, the eligibility (the winning days, and a profit since the
    last payout), the request (the design's payout fraction of min(the balance's share, the cap), above the minimum),
    the floor hardened at the payout and the next session the request day. Every value from the ledger
    (`Rules.funded_rules`) and the design's protocol (`Terms`); the log's room checked at every funded trade. Only for
    the vendored accounts on the Standard path (otherwise SKIP). Q-305b: under Q-304's #9 (`Terms.crumb_room`) the
    account ends at a close, after the payout, whose room is under the crumb room at the next session's regime scale
    (`scales`; `combined_conventions.crumb_class`) -- an ending ("out of room"), not a zombie; a trade after it is a
    mismatch. Q-306d: under A14's election (`Terms.dll`) the vendored limit (`lockstep.py` :708, :731-732, :756): the
    room the nearer of the floor's and the day's (the limit plus the day's P&L), a trade liquidated at the limit, the
    session ended once the day has lost it (a later trade that session a mismatch), the cap the election's
    (`Terms.std_cap`, the job's doubled one)."""
    if terms is None:
        return Rebuild("SKIP", "the design's terms are unknown (no cell id in the README)")
    if not terms.vendored_funded or terms.payout_path != "standard":
        return Rebuild("SKIP", "the design's funded account is not the vendored Standard-path one")
    f = dict(R.funded_rules)
    dll = None if terms.dll is None else float(terms.dll)
    if dll is not None:
        if terms.std_cap is None or abs(float(terms.std_cap) - 2.0 * float(f["std_cap"])) > EXACT:
            return Rebuild("SKIP", "the elected design's cap is not double the ledger's (Q-282)")
        f["std_cap"] = float(terms.std_cap)
    pos = {d: i for i, d in enumerate(days)}
    n = len(days)
    out = Rebuild("ok")
    for a, g in t[t["kind"] == "funded"].groupby("acct", sort=False):
        by: dict[int, list[Any]] = {}
        for r in g.itertuples():
            if r.date in pos:                          # a date outside the day set FAILs in_day_set
                by.setdefault(pos[r.date], []).append(r)
        if not by:
            continue
        d0 = min(by)
        B, F = 0.0, float(f["xfa_mll_start"])
        wd, since, paid, rq_next = 0, 0.0, False, False
        pays: list[dict[str, Any]] = []
        died, rq_death, crumb = None, False, None
        sc = scales or {}
        for d in range(d0, n):
            rq_today = rq_next
            day_pnl = 0.0
            open_ = (B, F, wd, since, paid, bool(rq_today), d, (pays[0]["session"] + 1) if pays else d0)
            out.sessions[(a, d)] = open_
            stopped = False
            for r in by.get(d, ()):
                if stopped:
                    out.mismatches.append(f"{r.date} {a} (log row {int(r.row) + 1}): a trade after the day lost the "
                                          "daily loss limit (Q-282: the session ends)")
                cushion = B - F
                room = cushion if dll is None else min(cushion, dll + day_pnl)
                out.balance[int(r.row)] = B
                out.state[int(r.row)] = open_
                out.day_before[int(r.row)] = day_pnl
                out.checked += 1
                if abs(float(r.h4_room) - room) >= CENT:
                    out.mismatches.append(f"{r.date} {a} (log row {int(r.row) + 1}): the log's room differs from the "
                                          "rebuilt balance less its floor" + ("" if dll is None else
                                                                               " and the day's limit"))
                pnl = float(r.pnl_net)
                if f["liquidate_at_floor"]:
                    pnl = max(pnl, -cushion)
                if dll is not None:
                    pnl = max(pnl, -(dll + day_pnl))           # liquidated at the daily loss limit
                B += pnl
                day_pnl += pnl
                if B <= F + EXACT:
                    died = d
                    break
                if dll is not None and day_pnl <= -dll + EXACT:
                    stopped = True                             # the limit ends the session, not the account
            if died is not None:
                rq_death = bool(rq_today)
                break
            F = min(float(f["xfa_lock_at"]), max(F, B - float(f["mll"])))
            excluded, rq_next = rq_next, False
            since += day_pnl
            if not excluded and day_pnl >= float(f["std_winning_day_min"]) - EXACT:
                wd += 1
            eligible = wd >= int(f["std_winning_days"]) and (
                not f["require_profit_since_payout"] or not paid or since > EXACT)
            request = terms.payout_frac * min(float(f["payout_max_frac_of_balance"]) * B, float(f["std_cap"]))
            if terms.keep_balance > 0:
                request = min(request, max(B - terms.keep_balance, 0.0))
            if eligible and request >= float(f["payout_min"]) - EXACT:
                pays.append({"session": d, "date": days[d], "request": request, "balance_before": B,
                             "floor_before": F, "locked_before": F >= float(f["xfa_lock_at"]) - EXACT})
                B -= request
                since, paid, wd = 0.0, True, 0
                F = float(f["xfa_lock_at"])
                rq_next = terms.request_day_excluded
            if terms.crumb_room is not None:                   # Q-304 #9: closed at the close, out of room
                s_next = float(sc.get(days[min(d + 1, n - 1)], 1.0))
                if B - F < float(terms.crumb_room) * s_next - 1e-9:
                    crumb = d
                    break
        if crumb is not None and max(by) > crumb:
            out.mismatches.append(f"{days[max(by)]} {a}: a trade after the account's out-of-room close (Q-304 #9) "
                                  f"on {days[crumb]}")
        out.accounts[a] = {"first": d0, "last": max(by), "died": died, "request_day_death": rq_death,
                           "payouts": pays, "balance_end": B, "floor_end": F, "out_of_room": crumb}
    return out


def funded_payouts(fr: Rebuild, days: Sequence[str]) -> Check:
    """The funded rebuild's reading: FAIL on a log room that differs from it; FLAG on a payout requested before the
    floor locked (a small balance's payout hardens the floor at the lock and leaves the account its balance less the
    request -- "early") or a death on a payout request day; the sessions to the first payout and the never-paid
    accounts reported."""
    if fr.status != "ok":
        return Check("funded_payouts", "SKIP", fr.why)
    acc = fr.accounts
    first = [v["payouts"][0]["session"] - v["first"] + 1 for v in acc.values() if v["payouts"]]
    never = [a for a, v in acc.items() if not v["payouts"]]
    never_died = [a for a in never if acc[a]["died"] is not None]
    early = [(a, p) for a, v in acc.items() for p in v["payouts"] if not p["locked_before"]]
    rq = [a for a, v in acc.items() if v["request_day_death"]]
    crumbs = [a for a, v in acc.items() if v.get("out_of_room") is not None]
    n_pay = sum(len(v["payouts"]) for v in acc.values())
    status = "FAIL" if fr.mismatches else ("FLAG" if early or rq else "PASS")
    summ = (f"{len(acc)} funded accounts rebuilt session by session ({fr.checked} trades, {len(fr.mismatches)} rooms "
            f"differ from the log's); {n_pay} payouts, sessions from the first trade to the first payout median "
            f"{_pct(first, 50):.1f}, 90th percentile {_pct(first, 90):.1f}; {len(never)} accounts never paid "
            f"({len(never_died)} died first, {len(never) - len(never_died)} alive at the end); {len(early)} payouts "
            f"requested before the floor locked; {len(rq)} deaths on a payout request day; {len(crumbs)} accounts "
            "ended out of room at a close (Q-304 #9)")
    ex = fr.mismatches[:MAX_EXAMPLES] + [f"{p['date']} {a}: a payout requested before the floor locked"
                                         for a, p in early[:MAX_EXAMPLES]] + [
        f"{a}: died on a payout request day" for a in rq[:MAX_EXAMPLES]]
    return Check("funded_payouts", status, summ,
                 {"accounts": len(acc), "trades_checked": fr.checked, "room_mismatches": len(fr.mismatches),
                  "payouts": n_pay, "first_payout_median": _pct(first, 50), "first_payout_p90": _pct(first, 90),
                  "never_paid": len(never), "never_paid_died": len(never_died), "early_payouts": len(early),
                  "request_day_deaths": len(rq), "ended_out_of_room": len(crumbs)}, ex,
                 {"sessions_to_first_payout": sorted(first)})


@dataclass
class Life:
    """One account's life in the journey's sessions (positions in the day set)."""

    acct: str
    kind: str
    start: int                  # an evaluation's first trade; a funded account's session after its pass
    first: int                  # its first trade
    last: int                   # its last trade
    end: int                    # its last session: its end (pass, failure, death) or the journey's
    status: str                 # passed / failed / out_of_room / died / open
    traded: frozenset[int]
    rooms: tuple[tuple[int, float], ...] = ()   # an evaluation's room at each trade's close
    leaf: str = ""              # Q-306e/f B-2: an UNTRADED account's leaf kind at its state (`table_lives`)


def lives(t: pd.DataFrame, days: Sequence[str], R: Rules, fr: Rebuild | None = None,
          offered: float = 0.0, scale_at: Callable[[int], float] | None = None) -> list[Life]:
    """Every account's life: an evaluation whose room at its last close buys no micro at the smallest stop offered
    (`offered`, the vendored `TierSizedDraw.out_of_room`, D-318) ends out of room at that close; an open account (an
    evaluation neither passed nor failed nor out of room, a funded account that did not die) lives to the journey's
    end -- one that never trades again and never ends keeps its seat. Q-305b: the out-of-room line at the next session's
    regime scale (`scale_at`); a funded account the rebuild closed out of room (#9) ends then. Q-306e: under a solved
    table the log alone cannot show an abandon or a funded account that never trades -- `table_lives` adds both."""
    pos = {d: i for i, d in enumerate(days)}
    n = len(days)
    st, accts = combine_state(t, R)
    seen = first_seen(t, R, days)
    out = []
    for a, g in t.groupby("acct", sort=False):
        ps = [pos[d] for d in g["date"] if d in pos]
        if not ps:
            continue
        kind = a.rsplit("-", 1)[0]
        first, last = min(ps), max(ps)
        start = min(first, pos.get(seen.get(a, ""), first))
        rooms: tuple[tuple[int, float], ...] = ()
        ended_at = None
        if kind == "combine":
            status = {"passed": "passed", "failed": "failed"}.get(accts[a]["end"], "open")
            rooms = tuple((pos[r.date], float(st.loc[int(r.row), "room_close"])) for r in g.itertuples()
                          if r.date in pos)
            nxt = min(rooms[-1][0] + 1, n - 1) if rooms else 0
            if (status == "open" and rooms and kind in R.room_capped
                    and rooms[-1][1] + 1e-9 < offered * _sc(scale_at, nxt)):
                status = "out_of_room"
        elif fr is not None and fr.status == "ok" and a in fr.accounts:
            v = fr.accounts[a]
            status = ("died" if v["died"] is not None else
                      "out_of_room" if v.get("out_of_room") is not None else "open")
            if status == "out_of_room":
                ended_at = max(last, int(v["out_of_room"]))
        else:
            lr = g.iloc[-1]
            status = "died" if float(lr["pnl_net"]) <= -float(lr["h4_room"]) + CENT else "open"
        end = (ended_at if ended_at is not None else
               last if status in ("passed", "failed", "out_of_room", "died") else n - 1)
        out.append(Life(a, kind, start, first, last, end, status, frozenset(ps), rooms))
    return out


def _sc(scale_at: Callable[[int], float] | None, s: int) -> float:
    """Q-305b: session `s`'s regime scale (1 without one)."""
    return 1.0 if scale_at is None else float(scale_at(int(s)))


def _room_at(L: Life, s: int) -> float | None:
    """An evaluation's room in session `s`: the room at its last trade's close before `s` (None before any)."""
    got = None
    for p, r in L.rooms:
        if p < s:
            got = r
        else:
            break
    return got


#: Q-306e: `Life.status` of an evaluation whose leaf at its last close abandons -- an abandon INFERRED from the table
#: (the engine writes no row for it, D-334; the audit does not observe it) -- and of a pass's funded account with no
#: log row (its life rebuilt from the pass, `table_lives`; its leaf kind in `Life.leaf`)
ABANDONED = "abandon_inferred"
UNTRADED = "untraded"
#: B-2: the leaf kinds that trade (`_leaf_kind`)
TRADING_KINDS = ("dollar", "room_sized", "collect")


def _leaf_kind(dec: Any, sentinel: float) -> str:
    """Q-306e: a decision's kind -- abandon, no trade (max_trades 0), or a trade (room-sized, collect, dollar)."""
    if dec.abandon:
        return "abandon"
    if dec.max_trades == 0:
        return "no_trade"
    if dec.source == "collect":
        return "collect"
    return "room_sized" if abs(float(dec.risk) - float(sentinel)) <= EXACT else "dollar"


def _fresh(phase: str, request_day: int = 0) -> dict[str, Any]:
    """Q-306e: an account's state before its first trade (the vendored `account_state` of a fresh account: balance 0,
    the cushion the full drawdown, no winning day)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import MLL, NO_LINE

    return {"phase": phase, "balance": 0.0, "cushion": float(MLL), "cushion_frac": 1.0, "days_in_state": 0,
            "win_days": 0, "line_gap": NO_LINE, "request_day": int(request_day)}


def _close_states(t: pd.DataFrame, R: Rules) -> dict[str, list[tuple[int, dict[str, Any]]]]:
    """Q-306e: each evaluation's state after each of its trades' closes, as the next session's start reads it (the
    vendored `account_state`, the dollars to the cent): the balance after, the cushion to the close's trailing floor
    (`combine_state`'s `room_close`). Per account, (log row, state) in entry order."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import MLL, NO_LINE

    cs, _ = combine_state(t, R)
    out: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for r in t[t["kind"] == "combine"].itertuples():
        if int(r.row) not in cs.index:
            continue
        x = cs.loc[int(r.row)]
        bal, cush = round(float(x["cum_after"]) + 0.0, 2), round(float(x["room_close"]) + 0.0, 2)
        out.setdefault(r.acct, []).append((int(r.row), {"phase": "combine", "balance": bal, "cushion": cush,
                                                         "cushion_frac": cush / MLL, "days_in_state": 0,
                                                         "win_days": 0, "line_gap": NO_LINE, "request_day": 0}))
    return out


def table_lives(lv: Sequence[Life], t: pd.DataFrame, days: Sequence[str], R: Rules, tb: "Table",
                fr: "Rebuild | None" = None) -> list[Life]:
    """Q-306e: the lives under a solved table, two things the log alone cannot show -- both INFERRED from the table,
    not observed (the engine writes no row for either; B-2). (1) An evaluation whose leaf at its last close's state is
    abandon: the engine's rule is to end it at that close and free its seat (D-334, the vendored `lockstep.py` near
    :1870-1899), so it is taken to end there (`ABANDONED`, "abandon inferred"); the log cannot tell an abandon the
    engine left undone from one it did, unless the account trades again (`table_idle`). (2) A pass's funded account
    with no log row: the engine opens it at the pass and it holds its seat (the purchase gate counts it, `lockstep.py`
    near :2128) -- each pass no logged funded account starts after (matched in order) gets a life from the next session
    to the journey's end (`UNTRADED`), its leaf kind at its state (`Life.leaf`): an account at a trading leaf that never
    trades is what `table_idle` FAILs. (3) E-448: a funded or paid account whose leaf at the state the rebuild
    (`fr`, `Rebuild.sessions`) finds after its last trade's close is abandon -- the engine closes it there (`lockstep.py`
    near :1891-1895) and frees its seat -- ends at that close (`ABANDONED`: inferred from the table, not observed); a
    trade after it FAILs (`table_idle`). Without a table the lives are `lives`' unchanged."""
    n = len(days)
    closes = _close_states(t, R)
    out: list[Life] = []
    for L in lv:
        if L.kind == "combine" and L.status == "open" and closes.get(L.acct):
            if tb.policy.decide(dict(closes[L.acct][-1][1])).abandon:
                L = dataclasses.replace(L, status=ABANDONED, end=L.last)
        elif L.kind == "funded" and L.status == "open" and fr is not None and fr.status == "ok" and L.last < n - 1:
            tup = fr.sessions.get((L.acct, L.last + 1))      # E-448: the state its last close leaves
            if tup is not None and tb.policy.decide(funded_state(tup)).abandon:
                L = dataclasses.replace(L, status=ABANDONED, end=L.last)
        out.append(L)
    passes = sorted(L.last for L in out if L.kind == "combine" and L.status == "passed")
    for L in sorted((x for x in out if x.kind == "funded"), key=lambda x: x.start):
        before = [p for p in passes if p < L.start]
        if before:
            passes.remove(before[0])
    kind = _leaf_kind(tb.policy.decide(_fresh("funded")), tb.sentinel)
    for k, p in enumerate(passes):
        if p + 1 <= n - 1:
            out.append(Life(f"funded-untraded-{k}", "funded", p + 1, n, p, n - 1, UNTRADED, frozenset(), leaf=kind))
    return out


def offered_rpc(t: pd.DataFrame, R: Rules, signals: pd.DataFrame | None) -> float:
    """The smallest stop's risk a micro offered in the design's whole signal table (the log's without it): the vendored
    out-of-room line (`sizing.TierSizedDraw._min_offered_rpc`, the log's least risk a micro)."""
    stops = (signals["stop_ticks"].astype(float) if signals is not None and "stop_ticks" in signals and len(signals)
             else t["h4_stop_ticks"].astype(float))
    return float(stops.min()) * R.tick * R.point_value if len(stops) else 0.0


def median_rpc(t: pd.DataFrame, R: Rules, signals: pd.DataFrame | None) -> float:
    """The median stop's risk a micro: the design's signals on the journey's dates (the log's stops without them)."""
    stops = None
    if signals is not None and "stop_ticks" in signals and len(t):
        lo, hi = t["date"].min(), t["date"].max()
        s = signals[(signals["date"] >= lo) & (signals["date"] <= hi)]
        if len(s):
            stops = s["stop_ticks"].astype(float)
    if stops is None:
        stops = t["h4_stop_ticks"].astype(float)
    return float(np.median(stops)) * R.tick * R.point_value if len(stops) else float("nan")


def _room_class(L: Life, s: int, floor_rpc: float, med: float, offered: float = 0.0, sc: float = 1.0) -> str | None:
    """An evaluation's room in session `s`: below the smallest stop offered ("out_of_room": the engine ends it at the
    close, so a live session there is a defect), below the stand-aside floor ("dead": no signal can be taken, and it
    never ends), below the median stop's risk a micro ("zombie"), or None. Q-305b: the offered and the median lines at
    the session's regime scale `sc` (a contract's dollars at s); the stand-aside floor is the engine's unscaled one."""
    if L.kind != "combine":
        return None
    room = _room_at(L, s)
    if room is None:
        return None
    if room + 1e-9 < offered * sc:
        return "out_of_room"
    if room < floor_rpc - EXACT:
        return "dead"
    if room < med * sc - EXACT:
        return "zombie"
    return None


def zombies(lv: Sequence[Life], days: Sequence[str], R: Rules, med: float, seats: int, offered: float = 0.0,
            scale_at: Callable[[int], float] | None = None) -> Check:
    """Dead and zombie evaluations: the slot-sessions an evaluation neither passed nor failed holds while its room
    cannot fund the median stop's risk a micro (`median_rpc`) -- below the registered stand-aside floor ("out of
    room", dead: no signal can be taken) or above it ("zombie") -- between its trades, and after its last when it never
    trades again and never ends (its life extended to the journey's end). FLAG on any; FAIL when the live accounts
    exceed the design's joint cap in any session."""
    floor_rpc = dict(R.stand_aside_rpc).get("combine", 0.0)
    n = len(days)
    cnt = {"out_of_room": 0, "dead": 0, "zombie": 0}
    tail = {"out_of_room": 0, "dead": 0, "zombie": 0}
    stuck = []
    for L in lv:
        if L.kind != "combine":
            continue
        for s in range(L.first + 1, L.end + 1):
            if s in L.traded:
                continue
            c = _room_class(L, s, floor_rpc, med, offered, _sc(scale_at, s))
            if c:
                cnt[c] += 1
                tail[c] += int(s > L.last)
        if L.status == "open" and _room_class(L, L.last + 1, floor_rpc, med, offered,
                                              _sc(scale_at, min(L.last + 1, n - 1))):
            stuck.append(L)
    ended = sum(1 for L in lv if L.status == "out_of_room" and L.kind == "combine")
    ended_funded = sum(1 for L in lv if L.status == "out_of_room" and L.kind == "funded")   # #9: endings
    live = np.zeros(n, int)
    for L in lv:
        live[L.start:L.end + 1] += 1
    over = np.flatnonzero(live > seats)
    zs = sum(cnt.values())
    status = "FAIL" if len(over) or cnt["out_of_room"] else ("FLAG" if zs else "PASS")
    summ = (f"{zs} evaluation slot-sessions whose room cannot fund the median stop's risk a micro "
            f"(${med:,.2f}): {cnt['dead']} below the stand-aside floor (${floor_rpc:,.2f}: dead, never trading, "
            f"never ended), {cnt['zombie']} above it (zombie), {cnt['out_of_room']} below the smallest stop offered "
            f"(${offered:,.2f}: the engine ends these at the close); {sum(tail.values())} of them after the account's "
            f"last trade; {len(stuck)} evaluations never trade again and never end; {ended} ended out of room"
            + (f" ({ended_funded} funded accounts ended out of room at a close, Q-304 #9: endings)" if ended_funded
               else "") + "; the "
            f"live accounts at most {int(live.max()) if n else 0} against the cap of {seats}"
            + (f", above it in {len(over)} sessions" if len(over) else ""))
    ex = [f"{L.acct}: last trade {days[L.last]}, room ${_room_at(L, L.last + 1):,.2f}, holds its seat "
          f"{n - 1 - L.last} sessions to the end" for L in stuck[:MAX_EXAMPLES]]
    ex += [f"{days[i]}: {int(live[i])} accounts live" for i in over[:MAX_EXAMPLES]]
    return Check("zombies", status, summ,
                 {"slot_sessions": zs, "out_of_room": cnt["out_of_room"], "dead": cnt["dead"],
                  "zombie": cnt["zombie"], "after_last_trade": sum(tail.values()), "never_end": len(stuck),
                  "ended_out_of_room": ended, "funded_ended_out_of_room": ended_funded, "offered_rpc": offered,
                  "live_max": int(live.max()) if n else 0, "cap": int(seats), "sessions_over_cap": int(len(over)),
                  "median_rpc": med, "floor_rpc": floor_rpc}, ex)


@dataclass
class Seats:
    """The accounts laid on the design's seats and every slot-session's cause (`SEAT_CAUSES`)."""

    causes: list[list[str]]                        # per seat, per session
    occupants: list[list[str]]                     # per seat, its accounts in order
    overflow: int                                  # seats past the cap the accounts needed


def seat_table(t: pd.DataFrame, lv: Sequence[Life], days: Sequence[str], R: Rules, seats: int, med: float,
               signals: pd.DataFrame | None, stand_asides: pd.DataFrame | None, offered: float = 0.0,
               replayed_m3: Sequence[str] = (), scale_at: Callable[[int], float] | None = None) -> Seats:
    """Each account takes, at its start, the seat freed most recently (a pass's funded account the seat its evaluation
    left), else the first seat never used, else a seat past the cap. A slot-session is then: traded; an occupant that
    did not trade -- out of room or zombie (an evaluation, `zombies`), seat wait (a funded account before its opening),
    no signal (no signal that date), news (its M3 stand-aside that date, from the sidecar; without one, the router
    replay's M3 stand-aside, `rotation`'s `m3_stand_asides`), rotation (the signals went to other accounts or none suited it); an empty seat --
    purchase wait after an account left it (the log carries no purchase date), not yet used before its first."""
    n = len(days)
    floor_rpc = dict(R.stand_aside_rpc).get("combine", 0.0)
    free: list[int | None] = [None] * int(seats)
    occ: list[list[Life]] = [[] for _ in range(int(seats))]

    def _order(L: Life) -> tuple:
        tail = L.acct.rsplit("-", 1)[-1]
        return (L.start, 0 if L.kind == "funded" else 1, int(tail) if tail.isdigit() else 0)

    for L in sorted(lv, key=_order):
        used = [k for k in range(len(free)) if free[k] is not None and free[k] <= L.start]
        never = [k for k in range(len(free)) if free[k] is None]
        if used:
            k = max(used, key=lambda x: (free[x], -x))
        elif never:
            k = never[0]
        else:
            free.append(None)
            occ.append([])
            k = len(free) - 1
        occ[k].append(L)
        free[k] = L.end + 1
    sig_dates = set(signals["date"]) if signals is not None else None
    if stand_asides is not None:
        sa = stand_asides[stand_asides["reason"].isin(NEWS_REASONS)]
        news_days = set(zip(sa["date"].astype(str), sa["account"].astype(str)))
    else:
        news_days = {tuple(x.split(" ", 1)) for x in replayed_m3}
    causes: list[list[str]] = []
    for k, Ls in enumerate(occ):
        row = ["not_yet_used"] * n
        at = {s: L for L in Ls for s in range(L.start, L.end + 1)}
        first_use = min((L.start for L in Ls), default=n)
        for s in range(n):
            L = at.get(s)
            if L is None:
                row[s] = "not_yet_used" if s < first_use else "purchase_wait"
            elif s in L.traded:
                row[s] = "traded"
            elif L.status == UNTRADED:                       # B-2: an untraded account by its leaf's actual kind
                row[s] = ("no_trade_leaf" if L.leaf == "no_trade" else
                          "idle_at_abandon_leaf" if L.leaf == "abandon" else "idle_at_trading_leaf")
            elif _room_class(L, s, floor_rpc, med, offered, _sc(scale_at, s)):
                row[s] = str(_room_class(L, s, floor_rpc, med, offered, _sc(scale_at, s)))
            elif L.kind == "funded" and s < L.first:
                row[s] = "seat_wait"
            elif sig_dates is not None and days[s] not in sig_dates:
                row[s] = "no_signal"
            elif (days[s], L.acct) in news_days:
                row[s] = "news"
            else:
                row[s] = "rotation"
        causes.append(row)
    return Seats(causes, [[L.acct for L in Ls] for Ls in occ], max(0, len(occ) - int(seats)))


def _runs(row: Sequence[str], what: str) -> list[tuple[int, int]]:
    out, i = [], 0
    while i < len(row):
        if row[i] != what:
            i += 1
            continue
        j = i
        while j < len(row) and row[j] == what:
            j += 1
        out.append((i, j - i))
        i = j
    return out


def idle_seats(sx: Seats, days: Sequence[str]) -> Check:
    """Every slot-session by cause, per seat and in all. FLAG on zombie or dead seats, on a seat an untraded account
    held at a trading or abandon leaf (B-2: `table_idle` FAILs such an account), or a seat empty after its account left
    it for more than `MAX_DRY_SESSIONS` sessions in a row."""
    tot = {c: 0 for c in SEAT_CAUSES}
    per = []
    long_ = []
    for k, row in enumerate(sx.causes):
        c = {x: row.count(x) for x in SEAT_CAUSES}
        per.append({"seat": k + 1, **c})
        for x in SEAT_CAUSES:
            tot[x] += c[x]
        for i, m in _runs(row, "purchase_wait"):
            if m > MAX_DRY_SESSIONS:
                long_.append(f"seat {k + 1}: empty {m} sessions, {days[i]} to {days[i + m - 1]}")
    allc = sum(tot.values())
    zs = tot["zombie"] + tot["dead"] + tot["out_of_room"] + tot["idle_at_trading_leaf"] + tot["idle_at_abandon_leaf"]
    status = "FLAG" if zs or long_ or sx.overflow else "PASS"
    shown = ", ".join(f"{x.replace('_', ' ')} {tot[x]}" for x in SEAT_CAUSES if tot[x])
    summ = (f"the slot-sessions of {len(sx.causes)} seats by cause: {shown}; {len(long_)} empty runs past "
            f"{MAX_DRY_SESSIONS} sessions" + (f"; {sx.overflow} seats past the cap" if sx.overflow else ""))
    return Check("idle_seats", status, summ, {"slot_sessions": allc, **tot, "empty_runs_over_line": len(long_)},
                 long_[:MAX_EXAMPLES], {"per_seat": per, "occupants": sx.occupants})


def _truthy(t: pd.DataFrame, c: str) -> pd.Series:
    if c not in t:
        return pd.Series(False, index=t.index)
    return t[c].astype(str).str.strip().str.lower().isin(["true", "1", "1.0"])


def shrunk(t: pd.DataFrame, R: Rules, want: Intended | None, stand_asides: pd.DataFrame | None = None) -> Check:
    """Evaluation trades whose risk at the stop is below `SHRUNK_LINES` of the ask (the design's evaluation risk capped
    at the phase's micros at the trade's stop, a contract at its session's regime scale): FLAG below the first. Q-305b:
    each shrunk trade by cause -- a **need cut** (Q-304 #8's least target: the race scaled the count down,
    `h4_need_scaled`, from `h4_contracts_asked`), a **room cut** (D-313 / #18: the count is the room's whole contracts,
    below the ask's), or unexplained; FAIL on a need cut the log contradicts (no fewer contracts than asked, or an ask
    above the cap). The `below_min` stand-asides (#8: no whole target or count at the cost floor) counted beside."""
    if want is None:
        return Check("shrunk_trades", "SKIP", "the design's intended risk is unknown (no cell id in the README)")
    ev = t[t["kind"] == "combine"]
    rpc = ev["h4_stop_ticks"].astype(float) * R.tick * R.point_value * _scale(ev)
    ask = np.minimum(want.combine, R.combine_cap_micros * rpc)
    k = ev["contracts"].astype(float)
    share = k * rpc / ask
    lines = {f"below_{int(x * 100)}pct": int((share < x - EXACT).sum()) for x in SHRUNK_LINES}
    first = share < SHRUNK_LINES[0] - EXACT
    scaled = _truthy(ev, "h4_need_scaled")
    asked = _num_col(ev, "h4_contracts_asked")
    whole_ask = np.floor(ask / rpc + 1e-9)
    whole_room = np.floor(np.maximum(ev["h4_room"].astype(float), 0.0) / rpc + 1e-9)
    need_cut = first & scaled
    room_cut = first & ~scaled & (k == whole_room) & (whole_room < whole_ask)
    other = first & ~need_cut & ~room_cut
    bad = scaled & (asked.isna() | (asked <= k) | (asked > R.combine_cap_micros))
    below_min = 0
    if stand_asides is not None and len(stand_asides):
        below_min = int((stand_asides["reason"].astype(str) == "below_min").sum())
    summ = (f"{len(ev)} evaluation trades; " + ", ".join(f"{v} below {k_[6:-3]} % of the ask" for k_, v in lines.items())
            + f" (the ask ${want.combine:,.0f}, capped at {R.combine_cap_micros} micros at the trade's stop); below "
            f"{int(SHRUNK_LINES[0] * 100)} % by cause: need cut {int(need_cut.sum())}, room cut {int(room_cut.sum())}, "
            f"unexplained {int(other.sum())}; {below_min} below-minimum stand-asides (no whole target at the floor)"
            + (f"; {int(bad.sum())} need cuts the log contradicts" if bad.any() else ""))
    why = np.where(need_cut, "need cut", np.where(room_cut, "room cut", "unexplained"))
    ex = [f"{r.date} {r.acct} (log row {int(r.row) + 1}): {float(sh):.0%} of the ask ({w})"
          for r, sh, w in zip(ev[first].head(MAX_EXAMPLES).itertuples(), share[first].head(MAX_EXAMPLES),
                              why[first.to_numpy()][:MAX_EXAMPLES])]
    ex += _ex(ev, bad, "a need cut the log contradicts (no fewer contracts than asked, or an ask above the cap)")
    status = "FAIL" if bad.any() else ("FLAG" if first.any() else "PASS")
    return Check("shrunk_trades", status, summ,
                 {"evaluation_trades": len(ev), **lines, "need_cut": int(need_cut.sum()),
                  "room_cut": int(room_cut.sum()), "unexplained": int(other.sum()), "need_cut_contradicted":
                  int(bad.sum()), "below_min_stand_asides": below_min}, ex)


def news_losses(t: pd.DataFrame, stand_asides: pd.DataFrame | None, signals: pd.DataFrame | None,
                rot: Check | None = None) -> Check:
    """The signals lost to news: the sidecar's stand-asides by reason (FAIL on a row that is a booked trade, or an M3
    row whose signal the table marks free of a release); without a sidecar, estimated by the router replay (`rotation`:
    an M3-bound signal nobody booked, routed to the first account that could take it at full size, which stood aside
    and lost its trade that day). FLAG on any signal lost to news."""
    booked = set(zip(t["date"], [x.isoformat() for x in t["signal_time"]], t["acct"]))
    lo, hi = (t["date"].min(), t["date"].max()) if len(t) else ("", "")
    n_sig = None
    if signals is not None and len(t):
        n_sig = int(((signals["date"] >= lo) & (signals["date"] <= hi)).sum())
    if stand_asides is not None:
        sa = stand_asides
        by = sa["reason"].value_counts().to_dict() if len(sa) else {}
        when = [pd.Timestamp(x).isoformat() for x in sa["signal_time"]]
        clash = [f"{d} {a}: a stand-aside the log books as a trade" for d, w, a in zip(sa["date"], when, sa["account"])
                 if (str(d), w, str(a)) in booked]
        wrong = []
        if signals is not None and "m3_release_after_entry" in signals:
            free = {(str(d), pd.Timestamp(x).isoformat()) for d, x, m in
                    zip(signals["date"], signals["alert_ct"], signals["m3_release_after_entry"]) if str(m) != "True"}
            wrong = [f"{d} {a}: an M3 stand-aside on a signal free of a release"
                     for d, w, a, r in zip(sa["date"], when, sa["account"], sa["reason"])
                     if r in NEWS_REASONS and (str(d), w) in free]
        news = int(sum(v for k, v in by.items() if k in NEWS_REASONS))
        src = "the export's stand-aside sidecar"
        unknown = []
        if signals is not None and len(sa):                   # Q-305b: an M3 row is a signal of the table
            known = {(str(d), pd.Timestamp(x).isoformat()) for d, x in zip(signals["date"], signals["alert_ct"])}
            unknown = [f"{d} {a}: an M3 stand-aside on no signal of the table"
                       for d, w, a, r in zip(sa["date"], when, sa["account"], sa["reason"])
                       if r in NEWS_REASONS and (str(d), w) not in known]
        bad = clash + wrong + unknown
        replay = None if rot is None else len(rot.detail.get("m3_stand_asides") or [])
        status = "FAIL" if bad else ("FLAG" if news else "PASS")
        summ = (f"{news} signals lost to news (M3) by {src}" + (f", a share {news / n_sig:.4f} of the signals on "
                                                                 "the journey's dates" if n_sig else "")
                + "; every stand-aside by reason: " + (", ".join(f"{k} {v}" for k, v in sorted(by.items())) or "none")
                + (f"; {len(bad)} sidecar rows contradict the log or the table" if bad else "")
                + ("" if replay is None else f"; the router replay estimates {replay} beside (M3 rows, the sidecar's "
                   f"{'matched' if replay == news else 'differing'})"))
        return Check("news_losses", status, summ, {"news": news, "by_reason": by, "contradictions": len(bad),
                                                   "source": "sidecar", "replay_estimate": replay,
                                                   "replay_matches": None if replay is None else replay == news},
                     bad[:MAX_EXAMPLES])
    if signals is None or "m3_release_after_entry" not in signals or not len(t) or rot is None:
        return Check("news_losses", "PASS" if signals is not None else "SKIP",
                     "no stand-aside sidecar and no M3 column in the signal table: no signal is known lost to news",
                     {"news": 0, "source": "none"})
    lost = list(rot.detail.get("m3_stand_asides") or [])
    summ = (f"{len(lost)} signals lost to news, estimated by the router replay (an M3-bound signal routed to the first "
            "account that could take it at full size, which stood aside and lost its trade that day; the export has no "
            "stand-aside sidecar)" + (f", a share {len(lost) / n_sig:.4f} of the signals on the journey's dates"
                                      if n_sig else ""))
    return Check("news_losses", "FLAG" if lost else "PASS", summ, {"news": len(lost), "source": "router replay"},
                 [f"{x}: an M3 stand-aside (replayed)" for x in lost[:MAX_EXAMPLES]])


def conduct_rtp(t: pd.DataFrame, R: Rules, lv: Sequence[Life], days: Sequence[str]) -> Check:
    """The Responsible Trading Program's triggers and its "don't" list (`rules.yaml` `responsible_trading_program`):
    FLAG on two or more accounts at the loss limit on one day, on losers larger than winners after fees in a phase
    (the mean net loser against the mean net winner), and on a trade whose risk at its stop exceeds its room ("Use MLL
    as a stop loss"); the share of trades at the maximum position reported beside. Q-305b: under #18's room cap on both
    phases (`R.room_capped`) no trade risks more than its room -- one that does FAILs; #9's crumb close (an account
    ended out of room) counts at the loss limit's day beside the failed and the dead."""
    from extended import firm_terms as FT

    art = str(FT._stage2()["responsible_trading_program"].get("article_id", ""))
    ends = [(days[L.end], L.acct) for L in lv if L.status in ("failed", "died", "out_of_room")]
    per_day: dict[str, list[str]] = {}
    for d, a in ends:
        per_day.setdefault(d, []).append(a)
    multi = {d: a for d, a in per_day.items() if len(a) >= 2}
    phase = np.where(t["kind"] == "combine", "evaluation", "funded")
    net = t["pnl_net"].astype(float)
    wl = {}
    for p in ("evaluation", "funded"):
        x = net[phase == p]
        w, l_ = x[x > 0], -x[x < 0]
        wl[p] = (float(w.mean()) if len(w) else float("nan"), float(l_.mean()) if len(l_) else float("nan"))
    big_l = [p for p, (w, l_) in wl.items() if math.isfinite(w) and math.isfinite(l_) and l_ > w + CENT]
    over = t["dollars_risked"].astype(float) > t["h4_room"].astype(float) + CENT
    cap = (t["cap_micros"] if "cap_micros" in t else
           pd.Series(np.where(t["kind"] == "combine", R.combine_cap_micros, R.funded_cap_micros), index=t.index))
    at_cap = float((t["contracts"].astype(float) >= cap.astype(float)).mean()) if len(t) else 0.0
    capped_all = {"combine", "funded"} <= set(R.room_capped)
    status = "FAIL" if capped_all and over.any() else ("FLAG" if multi or big_l or over.any() else "PASS")
    summ = (f"{len(multi)} days with two or more accounts at the loss limit; mean winner / mean loser after fees "
            + ", ".join(f"{p} ${w:,.2f} / ${l_:,.2f}" for p, (w, l_) in wl.items())
            + (f" (losers larger in {', '.join(big_l)})" if big_l else "")
            + f"; {int(over.sum())} trades risk more at their stop than their room (the loss limit as a stop: "
            f"{int((over & (t['kind'] == 'combine')).sum())} evaluation, {int((over & (t['kind'] == 'funded')).sum())} "
            "funded" + ("; the room cap is on both phases (#18), so none is expected" if capped_all else "") + "); "
            f"{at_cap:.3f} of the trades at the maximum position; source rules.yaml responsible_trading_program "
            f"(article {art})")
    ex = [f"{d}: {', '.join(a)} at the loss limit" for d, a in sorted(multi.items())[:MAX_EXAMPLES]]
    ex += _ex(t, over, "risk at the stop above the room")
    return Check("conduct_rtp", status, summ,
                 {"multi_limit_days": len(multi), "losers_larger_in": big_l, "risk_above_room": int(over.sum()),
                  "at_max_position_share": at_cap,
                  "mean_winner_loser": {p: [w, l_] for p, (w, l_) in wl.items()}}, ex)


def purchases(lv: Sequence[Life], days: Sequence[str], terms: Terms | None) -> Check:
    """Evaluations bought per A11 window -- each at its first trade's session (the log carries no purchase date) --
    against A11's cap (FLAG above it), and beside, the evaluations failed and those replaced within the window (the
    ledger's conduct rows publish no threshold: `combine_count_limit`, excessive purchases; `prohibited_trading_
    strategies`, account stacking)."""
    if terms is None or terms.purchase_k is None:
        return Check("purchases", "SKIP", "the design's purchase budget is unknown")
    from extended import firm_terms as FT

    led = FT._stage2()
    arts = {k: str(led[k].get("article_id", "")) for k in ("combine_count_limit", "prohibited_trading_strategies")}
    K, w = int(terms.purchase_k), int(terms.purchase_window)
    st = sorted(L.first for L in lv if L.kind == "combine")
    n = len(days)
    arr = np.zeros(n + w, int)
    for s in st:
        arr[s] += 1
    win = np.array([arr[i:i + w].sum() for i in range(max(n - w + 1, 1))])
    mx = int(win.max()) if len(win) else 0
    at = int(win.argmax()) if len(win) else 0
    fails = sorted(L.end for L in lv if L.kind == "combine" and L.status == "failed")
    replaced = sum(1 for f in fails if any(f < s <= f + w for s in st))
    status = "FLAG" if mx > K else "PASS"
    summ = (f"{len(st)} evaluations bought (at their first trade), at most {mx} in any {w} sessions "
            f"({days[at] if n else ''} on) against A11's cap of {K}; {len(fails)} evaluations failed, {replaced} replaced "
            f"within {w} sessions; the ledger's conduct rows publish no threshold (combine_count_limit, article "
            f"{arts['combine_count_limit']}: excessive purchases; prohibited_trading_strategies, article "
            f"{arts['prohibited_trading_strategies']}: account stacking)")
    return Check("purchases", status, summ, {"evaluations": len(st), "max_in_window": mx, "window": w, "cap": K,
                                             "failed": len(fails), "replaced_within_window": replaced})


def void_days(days: Sequence[str]) -> dict[str, dict[str, str]] | None:
    """The day set's void dates by reading class (`results/search_calendar.csv`, loaded against its manifest): date ->
    class -> why; None when the calendar is not had."""
    from extended import search_calendar as SC

    try:
        cal = SC.load_search_calendar()
    except Exception:                                   # no calendar: the void dates are not read (reported)
        return None
    want = set(days)
    out: dict[str, dict[str, str]] = {}
    for r in cal.rows:
        d = str(r["date"])
        if d in want:
            v = {c: str(r.get(f"why_void_{c}") or "void") for c in SC.CLASSES if int(r.get(f"void_{c}") or 0)}
            if v:
                out[d] = v
    return out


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


def export_cell(ex: "Export") -> str | None:
    """Q-305b: the export's cell -- its manifest's (`export_manifest.json`), else its README's."""
    if ex.manifest is not None and ex.manifest.get("cell"):
        return str(ex.manifest["cell"])
    return ex.cell_id


def refuse_other_cell(reading: Mapping[str, Any] | None, ex: "Export") -> None:
    """Q-305b (item 4): a checkpoint reading audited beside an export is of the export's own cell -- its
    `parameters.cell` the export manifest's (else the README's); a reading without a cell, or of another cell, is
    refused (`AuditRefused`), nothing written. No reading given: nothing to refuse."""
    if reading is None:
        return
    mine = export_cell(ex)
    theirs = (reading.get("parameters") or {}).get("cell")
    if theirs is None or mine is None or str(theirs) != str(mine):
        raise AuditRefused(f"REFUSED: the checkpoint reading's cell ({theirs}) is not the export's ({mine}); a "
                           "reading is audited only beside the export of its own cell")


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


# ------------------------------------------------------------------------------------------------- Q-306d: the table


@dataclass(frozen=True)
class Table:
    """The solved table an export ran under (`load_table`)."""

    table_id: str
    policy_id: str
    policy: Any
    flags: tuple[tuple[str, str], ...]       # (regime, text): the dp row's conduct flags
    sentinel: float                          # the room-sized ask
    source: str
    r_max: float = math.inf                  # Q-306d: the solve's widest R (a collect target's reach; `table_mode`)
    rs: tuple[float, ...] = ()               # m-10: the table's carried R (`checkpoint_table.table_rs`), the walker's
    costs: "SolveCosts | None" = None        # B-1: the solve's cost a micro, read here from the input file (`solve_costs`)


def load_table(ex: "Export", csv: Path | str | None = None) -> Table | None:
    """The table the export's manifest names (`checkpoint_table.BLOCK_KEY`), loaded through `checkpoint_table.load`
    (the result's manifest check and the policies' hash) from `csv` or the manifest's own path; refused when its hash
    or ids differ from the export's, or when a table is given for an export that ran under none. None: no table."""
    from extended import checkpoint_table as CT

    blk = (ex.manifest or {}).get(CT.BLOCK_KEY)
    if blk is None:
        if csv is not None:
            raise AuditRefused("REFUSED (Q-306d): a table is given, but the export's manifest names none")
        return None
    try:
        t, tid, pol = CT.from_block(blk, csv)
    except CT.TableRefused as e:
        raise AuditRefused(str(e)) from e
    flags = tuple((f["regime"], f["text"]) for f in CT.conduct_flags(t, tid))
    try:
        cfg = CT._config(t)                                # m-22: the config the table's solve ran
    except CT.TableRefused as e:
        raise AuditRefused(str(e)) from e
    return Table(tid, str(pol.id), pol, flags, float(cfg["room_sized_sentinel"]), t.csv.name,
                 max(float(r) for r in cfg["funded_menu"]["rrs"]), tuple(CT.table_rs(pol)),
                 solve_costs(t.csv, t.manifest, int(blk["dial"]), cfg))


@dataclass(frozen=True)
class SolveCosts:
    """B-1: the solve's cost a micro, read by the audit itself from the input file the solve read (never from the
    log): per rung its stop (real ticks) and tick scale, per tier (name -> cap, phase) the target side (the file's
    cents) and the stop side (plus the fills profile's stop slippage at the rung's scaled tick)."""

    stop_ticks: tuple[int, ...]
    tick_scales: tuple[float, ...]
    tick_value: float
    tiers: tuple[tuple[str, str, int], ...]
    target: dict
    stop: dict
    source: str

    def at(self, kind: str, cap: Any, rpc: float) -> dict[str, Any] | None:
        """The trade's rung (the dollars at the stop a micro nearest its risk a contract, the lower on a tie) and tier
        (the Combine's; on a funded account the tier whose cap is `cap`), and the two costs; None: no tier."""
        key = float(rpc) / self.tick_value
        gaps = [abs(key - s * c) for s, c in zip(self.stop_ticks, self.tick_scales)]
        k = gaps.index(min(gaps))
        if kind == "combine":
            names = [n for n, ph, _ in self.tiers if ph == "combine"]
        else:
            names = [n for n, ph, c in self.tiers if ph == "funded" and cap is not None and pd.notna(cap)
                     and int(c) == int(cap)]
        if len(names) != 1:
            return None
        return {"rung": k + 1, "tier": names[0], "target_side": self.target[names[0]][k],
                "stop_side": self.stop[names[0]][k]}


def solve_costs(csv: Path, manifest: Mapping[str, Any], dial: int, cfg: Mapping[str, Any]) -> SolveCosts:
    """The solve's cost a micro at the dial setting, from the input file beside the table's CSV (the config's
    `inputs.file` name): its line-ending-free sha256 the solve's manifest's `inputs_sha256`, read with pandas and the
    vendored fills profile here -- the audit's own reading, apart from the walker's (`checkpoint_table.table_costs`).
    Refused (`AuditRefused`) when the file is missing or its hash differs."""
    import hashlib

    import yaml

    want = str((manifest.get("parameters") or {}).get("inputs_sha256") or "")
    path = Path(csv).parent / Path(str(cfg["inputs"]["file"])).name
    if not path.is_file():                              # Q-306f: a table solved into its own folder (hash checked)
        path = ROOT / str(cfg["inputs"]["file"])
    if not want or not path.is_file():
        raise AuditRefused(f"REFUSED (Q-306d, B-1): the solve's input file {path.name} or its hash is missing")
    got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if got != want:
        raise AuditRefused(f"REFUSED (Q-306d, B-1): {path.name} hashes {got}, the solve's manifest names {want}")
    df = pd.read_csv(path)
    df = df[df["dial_setting"].astype(int) == int(dial)]
    if df.empty:
        raise AuditRefused(f"REFUSED (Q-306d, B-1): {path.name} has no rows for dial setting {dial}")
    fills = yaml.safe_load((ROOT / "vendor" / "stage2" / "config" / "fills.yaml").read_text(encoding="utf-8"))
    slip = float(fills["profiles"][str(cfg["costs"]["fills_profile"])][str(cfg["costs"]["stop_extra_key"])])
    tv = float(cfg["rungs"]["tick_value"])
    rungs = sorted(int(x) for x in df["rung"].unique())
    first = df.drop_duplicates("rung").set_index("rung")
    stops = tuple(int(first.loc[k, "stop_ticks"]) for k in rungs)
    scales = tuple(float(first.loc[k, "tick_scale"]) for k in rungs)
    caps = {"combine": int(cfg["rungs"]["combine_cap_micros"])}
    caps.update({f"funded_{int(float(lo))}": int(c) for lo, c in cfg["rungs"]["funded_caps"].items()})
    target: dict = {}
    stop: dict = {}
    for name in caps:
        cents = []
        for k in rungs:
            c = df[(df["rung"].astype(int) == k) & (df["contracts_cap_tier"].astype(str) == name)]
            vals = c["cost_per_contract_cents"].astype(float).unique()
            if len(vals) != 1:
                raise AuditRefused(f"REFUSED (Q-306d, B-1): rung {k} has no single cost at tier {name}")
            cents.append(float(vals[0]))
        target[name] = tuple(x / 100.0 for x in cents)
        stop[name] = tuple(x / 100.0 + slip * tv * scales[i] for i, x in enumerate(cents))
    tiers = tuple((n, "combine" if n == "combine" else "funded", c) for n, c in caps.items())
    return SolveCosts(stops, scales, tv, tiers, target, stop, f"{path.name} sha256 {got} (dial {int(dial)})")


def table_states(t: pd.DataFrame, R: Rules, fr: Rebuild) -> dict[int, dict[str, Any]]:
    """Each trade's account at its session's start as a risk policy reads it (the vendored `account_state`, the dollar
    inputs to the cent): an evaluation's from `combine_state` (the balance before the day's trades, less the session
    start's floor), a funded account's from the funded rebuild (`Rebuild.state`; none where the rebuild SKIPs)."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import MLL, NO_LINE

    cs, _ = combine_state(t, R)
    out: dict[int, dict[str, Any]] = {}
    first: dict[str, int] = {}
    pos = {d: i for i, d in enumerate(sorted(set(t["date"])))}
    for r in t[t["kind"] == "combine"].itertuples():
        row = int(r.row)
        if row not in cs.index:
            continue
        x = cs.loc[row]
        bal = round(float(x["cum_before"]) - float(x["day_before"]) + 0.0, 2)
        cush = round(bal - float(x["floor"]) + 0.0, 2)
        first.setdefault(r.acct, pos[r.date])
        out[row] = {"phase": "combine", "balance": bal, "cushion": cush, "cushion_frac": cush / MLL,
                    "days_in_state": pos[r.date] - first[r.acct], "win_days": 0, "line_gap": NO_LINE,
                    "request_day": 0}
    for row, tup in fr.state.items():
        out[int(row)] = funded_state(tup)
    return out


def funded_state(tup: tuple) -> dict[str, Any]:
    """A funded account at a session's start as a risk policy reads it, from the rebuild's tuple (`Rebuild.state`,
    `Rebuild.sessions`): the vendored `account_state`, the dollars to the cent."""
    from extended import use_vendored_stage2

    use_vendored_stage2()
    from propedge.campaign.risk_policy import MLL, NO_LINE

    B, F, wd, since, paid, rq, d, since_d = tup
    bal, cush = round(float(B) + 0.0, 2), round(float(B) - float(F) + 0.0, 2)
    return {"phase": "paid" if paid else "funded", "balance": bal, "cushion": cush, "cushion_frac": cush / MLL,
            "days_in_state": max(0, int(d) - int(since_d)), "win_days": int(wd),
            "line_gap": round(float(since) + 0.0, 2) if paid else NO_LINE, "request_day": int(bool(rq))}


def _leaf_name(dec: Any) -> str:
    return str(dec.regime).split(" / ")[-1]


def _engine_n(risk: float, rpc: float, cap: int, room: float, room_cut: bool) -> int:
    """The contracts the engine sizes an ask to (`sizing.TierSizedDraw._plain_size`): the ask's whole micros under the
    cap, then, on a phase cut to the room, the room's whole micros."""
    n = min(int(math.floor(float(risk) / rpc)), int(cap))
    if room_cut:
        n = min(n, int(math.floor(max(float(room), 0.0) / rpc + 1e-9)))
    return n


def _same(a: Any, b: float) -> bool:
    return a is not None and pd.notna(a) and abs(float(a) - float(b)) <= EXACT * max(1.0, abs(float(b)))


def table_rows(t: pd.DataFrame, R: Rules, tb: Table, states: Mapping[int, Mapping[str, Any]],
               day_before: Mapping[int, float] | None = None, room_capped: Sequence[str] | None = None
               ) -> pd.DataFrame:
    """Per trade: the table's leaf at its account's state, the leaf's kind, its R and the contracts the table's walker
    sizes its ask to, beside the log's R and the count traded (m-9: `contracts`; a trade #8 rescaled from the leaf's
    count, its asked count the leaf's, is marked `rescaled`, reported apart). The solve's cost a micro is the audit's
    own (`Table.costs`, read from the solve's input file, B-1): never the log's. The contracts: a dollar ask the
    engine's (`_engine_n`); a room-sized ask (the sentinel) min(the engine's, the most whole micros n with n x (rpc +
    the solve's stop side a micro) strictly inside the room), the log's engine count, its stop-side cost, rung and tier
    each checked. A collect leaf (the walker's table mode): the log marks it (`h4_table_collect`); its need the
    winning day's minimum less the session's P&L before it (the funded rebuild's `day_before`, never the log's); its
    target g = max(ceil((need + n x the solve's target side) / d - 1e-9), 1) (`h4_G_ticks`), within the solve's widest
    R (`Table.r_max`); its R the least of the table's carried R (`Table.rs`, the walker's grid: m-10) whose full
    target holds g; the log's need, target-side cost (`h4_table_collect_ct`), rung and tier the audit's; a target exit
    nets g d less the engine's own e + x_t (`h4_table_collect_ct_engine`). A strategy leaf's trade is not marked
    collect. Any difference in cost, count or target is a difference. The phases cut to the room: the design's
    (`Terms.room_capped`, Q-304 #18) where given, else the ledger's (`Rules.room_capped`)."""
    from extended import checkpoint_table as CT
    from extended import three_way_baseline as TB

    asked = _num_col(t, "h4_contracts_asked")
    unit_c, eng_c = _num_col(t, "h4_table_unit_cost"), _num_col(t, "h4_table_contracts_engine")
    need_c, ct_c, cte_c = (_num_col(t, "h4_table_need"), _num_col(t, "h4_table_collect_ct"),
                           _num_col(t, "h4_table_collect_ct_engine"))
    rung_c = _num_col(t, "h4_table_rung")
    tier_c = t["h4_table_tier"].astype(str) if "h4_table_tier" in t else pd.Series("", index=t.index)
    coll = _truthy(t, "h4_table_collect")
    rs = sorted(tb.rs) if tb.rs else sorted(CT.table_rs(tb.policy))
    win_min = float(dict(R.funded_rules)["std_winning_day_min"])
    capped = tuple(room_capped) if room_capped else tuple(R.room_capped)
    rows = []
    for i, r in enumerate(t.itertuples()):
        st = states.get(int(r.row))
        base = {"row": int(r.row), "date": r.date, "acct": r.acct, "kind": r.kind}
        if st is None:
            rows.append({**base, "leaf": None, "leaf_kind": "unknown", "rr_ok": False, "risk_ok": False,
                         "rescaled": False, "want_n": np.nan, "got_n": np.nan, "why": "no rebuilt state"})
            continue
        dec = tb.policy.decide(dict(st))
        leaf = tb.policy._leaf_at(dict(st))
        kind = CT.leaf_kind(leaf, tb.sentinel)
        is_coll = bool(coll.iloc[i])
        why: list[str] = []
        got = float(r.contracts)                                       # m-9: the count traded
        rpc = float(r.h4_stop_ticks) * R.tick * R.point_value * float(r.scale)
        cap = (int(r.cap_micros) if "cap_micros" in t and pd.notna(r.cap_micros) else
               R.combine_cap_micros if r.kind == "combine" else funded_cap(R, float(st["balance"])))
        sc = None
        if kind in ("room_sized", "collect"):
            if tb.costs is None:
                why.append("the solve's costs are not read")
            else:
                sc = tb.costs.at(str(r.kind), cap, rpc)
                if sc is None:
                    why.append(f"no solve tier for a {r.kind} account at cap {cap}")
                else:
                    if not _same(rung_c.iloc[i], sc["rung"]) or tier_c.iloc[i] != sc["tier"]:
                        why.append(f"rung/tier {rung_c.iloc[i]}/{tier_c.iloc[i]}, the solve's {sc['rung']}/{sc['tier']}")
        if kind == "collect":
            stop = float(r.h4_stop_ticks)
            need, d = need_c.iloc[i], float(r.h4_d)
            want_need = None if day_before is None or int(r.row) not in day_before else (
                win_min - float(day_before[int(r.row)]))
            if not is_coll:
                why.append("a collect leaf's trade not marked collect")
            elif want_need is None:
                why.append("the session's P&L before the trade is not rebuilt")
            elif sc is not None:
                ct = got * sc["target_side"]
                g = max(int(math.ceil((want_need + ct) / d - 1e-9)), 1)
                held = [x for x in rs if target_ticks(x, stop) >= g]
                if not _same(need, want_need) or abs(float(need) - want_need) >= CENT:
                    why.append("the need is not the winning day's minimum less the session's P&L")
                if not _same(ct_c.iloc[i], ct):
                    why.append(f"target-side cost {ct_c.iloc[i]}, the solve's {ct:.6f}")
                if abs(float(r.h4_G_ticks) - g) > EXACT:
                    why.append(f"target {float(r.h4_G_ticks):g} ticks, the solve's {g}")
                if g > target_ticks(tb.r_max, stop):
                    why.append("the target is past the widest R")
                if not held or abs(float(r.h4_R) - held[0]) > EXACT:
                    why.append("R is not the table's least carried R holding the target")
                if str(r.h4_exit) == "target":
                    cte = cte_c.iloc[i]
                    if pd.isna(cte) or abs(float(r.pnl_net) - (g * d - float(cte))) >= CENT:
                        why.append("the target exit does not net the target less the engine's cost")
            rr_ok = not why
        else:
            rr_ok = dec.rr is not None and abs(float(r.h4_R) - float(dec.rr)) <= EXACT
            if is_coll:
                rr_ok = False
                why.append("a strategy leaf's trade marked collect")
            elif not rr_ok:
                why.append("R differs")
            if why and kind == "room_sized":
                rr_ok = False
        want_n = np.nan
        sized = None if kind in ("abandon", "no_trade") else (
            "room" if abs(float(leaf.risk) - float(tb.sentinel)) < 1e-9 else "dollar")
        eng_ok = True
        if sized is not None:
            n = _engine_n(float(dec.risk), rpc, cap, float(r.h4_room), r.kind in capped)
            if sized == "room":
                e_n = eng_c.iloc[i]
                eng_ok = pd.notna(e_n) and float(e_n) == n
                if not eng_ok:
                    why.append("the engine's count differs from the log's")
                if sc is None:
                    n = np.nan
                else:
                    if not _same(unit_c.iloc[i], sc["stop_side"]):
                        eng_ok = False
                        why.append(f"stop-side cost {unit_c.iloc[i]}, the solve's {sc['stop_side']:.6f}")
                    n = min(n, TB.table_room_n(float(r.h4_room), rpc, float(sc["stop_side"])))
            want_n = float(n)
        risk_ok = bool(np.isfinite(want_n) and got == want_n and eng_ok)
        a = asked.iloc[i]
        rescaled = bool(not risk_ok and eng_ok and np.isfinite(want_n) and pd.notna(a) and float(a) == want_n
                        and got < want_n and kind != "collect")
        if np.isfinite(want_n) and got != want_n and not rescaled:
            why.append(f"contracts {got:g}, the leaf's {want_n:g}")
        if kind in ("abandon", "no_trade"):
            why.append(f"a trade at a {kind} leaf")
        rows.append({**base, "leaf": _leaf_name(dec), "leaf_kind": kind, "rr_ok": bool(rr_ok), "risk_ok": risk_ok,
                     "rescaled": rescaled, "want_n": want_n, "got_n": got, "why": "; ".join(why)})
    return pd.DataFrame(rows, columns=["row", "date", "acct", "kind", "leaf", "leaf_kind", "rr_ok", "risk_ok",
                                       "rescaled", "want_n", "got_n", "why"])


def table_match(t: pd.DataFrame, R: Rules, tb: Table | None, states: Mapping[int, Mapping[str, Any]],
                day_before: Mapping[int, float] | None = None, room_capped: Sequence[str] | None = None) -> Check:
    """Q-306d: each trade's risk, R, target and costs against the table's leaf at its account's state (`table_rows`):
    FAIL on any trade whose R, target, cost or count traded differs, or taken at a leaf that takes none (abandon, no
    trade); a collect leaf's trade read as the walker's table mode takes it; FLAG on a trade whose state is not rebuilt
    and on a trade #8 rescaled from the leaf's count (m-9: reported apart, not matched); the share that match,
    exactly (matched / trades)."""
    if tb is None:
        return Check("table_match", "SKIP", "the export ran under no solved table")
    tr = table_rows(t, R, tb, states, day_before, room_capped)
    n = len(tr)
    ok = tr["rr_ok"] & tr["risk_ok"]
    unknown = tr["leaf_kind"] == "unknown"
    resc = tr["rescaled"] & tr["rr_ok"] & ~unknown
    bad = ~ok & ~unknown & ~resc
    by = {k: int(v) for k, v in tr["leaf_kind"].value_counts().sort_index().items()}
    status = "FAIL" if bad.any() else ("FLAG" if unknown.any() or resc.any() else "PASS")
    m = int(ok.sum())
    summ = (f"{n} trades read against {tb.table_id}'s leaf at the account's state: {m} of {n} match in R, target, "
            f"cost and the count traded" + (f" (share {m / n:.4f})" if n else "") + f"; R {int(tr['rr_ok'].sum())}, "
            f"contracts {int(tr['risk_ok'].sum())}; {int(bad.sum())} differ, {int(resc.sum())} rescaled by #8 (apart), "
            f"{int(unknown.sum())} with no rebuilt state; by the leaf's kind " + ", ".join(f"{k} {v}" for k, v in by.items()))
    ex = [f"{r.date} {r.acct} (log row {int(r.row) + 1}): leaf {r.leaf!r} ({r.leaf_kind}), {r.why}"
          for r in tr[bad].head(MAX_EXAMPLES).itertuples()]
    return Check("table_match", status, summ,
                 {"trades": n, "matched": m, "share": (m / n) if n else None, "share_exact": f"{m}/{n}",
                  "rr_matched": int(tr["rr_ok"].sum()), "contracts_matched": int(tr["risk_ok"].sum()),
                  "differ": int(bad.sum()), "rescaled_by_8": int(resc.sum()), "unknown_state": int(unknown.sum()),
                  "by_leaf_kind": by},
                 ex, {"table_id": tb.table_id, "policy_id": tb.policy_id,
                      "costs": None if tb.costs is None else tb.costs.source})


def table_conduct(t: pd.DataFrame, tb: Table | None, states: Mapping[int, Mapping[str, Any]]) -> Check:
    """Q-306d: every conduct flag the table's dp row carries (its regime and text), each beside the trades whose leaf
    at the account's state is that regime -- REPORTed (tier 2: allowed, priced; D-145)."""
    if tb is None:
        return Check("table_conduct", "SKIP", "the export ran under no solved table")
    leaf = {}
    for r in t.itertuples():
        st = states.get(int(r.row))
        if st is not None:
            leaf[int(r.row)] = _leaf_name(tb.policy.decide(dict(st)))
    hits = {}
    ex = []
    for regime, text in tb.flags:
        rows = [r for r in t.itertuples() if leaf.get(int(r.row)) == regime]
        hits[regime] = len(rows)
        ex += [f"{regime!r}: {text} -- {r.date} {r.acct} (log row {int(r.row) + 1})" for r in rows[:MAX_EXAMPLES]]
    summ = (f"{len(tb.flags)} conduct flags on {tb.table_id} (its dp row): "
            + "; ".join(f"{g!r} ({x}) -- {hits[g]} trades" for g, x in tb.flags) if tb.flags
            else f"{tb.table_id}'s dp row carries no conduct flag")
    return Check("table_conduct", "REPORT", summ,
                 {"flags": len(tb.flags), "trades_hitting": int(sum(hits.values())), "by_regime": hits},
                 ex[:MAX_EXAMPLES * 2], {"flags": [{"regime": g, "text": x} for g, x in tb.flags]})


def table_idle(lv: Sequence[Life], t: pd.DataFrame, days: Sequence[str], R: Rules, tb: Table | None, fr: Rebuild,
               signals: pd.DataFrame | None = None, stand_asides: pd.DataFrame | None = None,
               replayed_m3: Sequence[str] = ()) -> Check:
    """Q-306e: every session an account held its seat and did not trade, against the table's leaf at its state there
    (an evaluation's after its last close before the session, fresh before its first; a funded account's from the
    rebuild, `Rebuild.sessions`; a pass's account with no log row, fresh). A no-trade leaf (the table's skip) explains
    the session; at a trading leaf the reason is read -- no signal that date, the account's news stand-aside (M3), or
    rotation (the signals went to other accounts or none suited it; the room-sized leaf's stand-aside, m-5, among
    them). B-2: rotation is not verified for an account the router never saw, so the audit does not take it on trust:
    an account -- logged or not -- that goes more than `MAX_DRY_SESSIONS` sessions in a row at a trading leaf, on
    dates the design had signals (every date without a signal table) and not its news stand-aside, without a trade,
    FAILs (`dry_at_trading_leaf`). FAIL too on an abandon leaf at a session the account still held its seat -- the log
    shows it trading after a close whose leaf abandons, contradicting the abandon the audit infers there (abandons are
    inferred from the table, never observed: the engine writes no row for one, D-334); and (E-448) on a trade at a
    state whose leaf is abandon (`traded_at_abandon_leaf`: a funded or paid account trading after its close). FLAG on accounts held to the
    journey's end at a no-trade leaf (its state cannot change without a trade, so the seat never frees), and on
    sessions whose state is not rebuilt."""
    if tb is None:
        return Check("table_idle", "SKIP", "the export ran under no solved table")
    n = len(days)
    pos = {d: i for i, d in enumerate(days)}
    closes = _close_states(t, R)
    row_pos = {int(r): pos.get(d, -1) for r, d in zip(t["row"], t["date"])}
    sig_dates = set(signals["date"]) if signals is not None else None
    if stand_asides is not None:
        sa = stand_asides[stand_asides["reason"].isin(NEWS_REASONS)]
        news_days = set(zip(sa["date"].astype(str), sa["account"].astype(str)))
    else:
        news_days = {tuple(x.split(" ", 1)) for x in replayed_m3}
    memo: dict[tuple, str] = {}

    def kind(st: Mapping[str, Any]) -> str:
        key = tuple(sorted((k, v) for k, v in st.items() if k != "day"))
        if key not in memo:
            memo[key] = _leaf_kind(tb.policy.decide(dict(st)), tb.sentinel)
        return memo[key]

    def state_at(L: Life, s: int) -> dict[str, Any] | None:
        if L.status == UNTRADED:
            return _fresh("funded")
        if L.kind == "combine":
            prev = [st for r, st in closes.get(L.acct, ()) if row_pos.get(r, n) < s]
            return prev[-1] if prev else _fresh("combine")
        tup = fr.sessions.get((L.acct, s)) if fr.status == "ok" else None
        if tup is not None:
            return funded_state(tup)
        return _fresh("funded") if s < L.first else None

    by: dict[str, int] = {}
    bad: list[str] = []
    traded_bad: list[str] = []                                # E-448: trades at an abandon leaf (after the close)
    dry: list[tuple[str, int, int, str]] = []                 # (account, first session, length, its leaf kind)
    held: list[tuple[str, int]] = []
    unrebuilt = 0
    for L in lv:
        run, run_at, run_kind = 0, -1, ""

        def close_run() -> None:
            if run > MAX_DRY_SESSIONS:
                dry.append((L.acct, run_at, run, run_kind))

        for s in range(L.start, L.end + 1):
            if s in L.traded:
                close_run()
                run = 0
                st = state_at(L, s)                           # E-448: a trade at an abandon leaf -- after a close
                if st is not None and kind(st) == "abandon":  # the table's leaf decides -- contradicts it
                    traded_bad.append(f"{days[s]} {L.acct}: it trades at a state whose leaf is abandon (after the "
                                      "close inferred from the table)")
                continue
            st = state_at(L, s)
            if st is None:
                unrebuilt += 1
                continue
            k = kind(st)
            if k == "abandon":
                bad.append(f"{days[s]} {L.acct}: its leaf at its state is abandon, yet it holds its seat ("
                           + ("a pass's funded account with no log row" if L.status == UNTRADED else
                              "the log shows it trading after") + "): the abandon inferred from the table is "
                           "contradicted")
                why = "held_at_abandon_leaf"
            elif k == "no_trade":
                why = "no_trade_leaf"
            elif sig_dates is not None and days[s] not in sig_dates:
                why = "no_signal"
            elif (days[s], L.acct) in news_days:
                why = "news"
            elif L.status == UNTRADED:                       # B-2: the router replay never saw it: no rotation
                why = "untraded_at_trading_leaf"
            else:
                why = "rotation"
            by[why] = by.get(why, 0) + 1
            if k in TRADING_KINDS and why in ("rotation", "untraded_at_trading_leaf"):   # B-2: a signal date, no trade
                if run == 0:
                    run_at, run_kind = s, k
                run += 1
        close_run()
        if L.end == n - 1 and L.status in ("open", UNTRADED):
            st = state_at(L, n - 1)
            if st is not None and kind(st) == "no_trade":
                held.append((L.acct, n - 1 - max(L.last, L.start - 1), st))
    status = "FAIL" if bad or dry or traded_bad else ("FLAG" if held or unrebuilt else "PASS")
    tot = sum(by.values())
    untraded = [L for L in lv if L.status == UNTRADED]
    summ = (f"{tot} slot-sessions an account held its seat without trading, read against {tb.table_id}'s leaf at its "
            "state: " + (", ".join(f"{k.replace('_', ' ')} {v}" for k, v in sorted(by.items())) or "none")
            + f"; {len(dry)} runs of more than {MAX_DRY_SESSIONS} signal sessions at a trading leaf without a trade; "
            f"{len(bad)} sessions held at an abandon leaf; {len(traded_bad)} trades at an abandon leaf; {len(held)} accounts held their seats to the journey's "
            f"end at a no-trade leaf ({sum(h for _, h, _ in held)} slot-sessions after their last trade or opening: a "
            "no-trade state no session can change); "
            f"{sum(1 for L in lv if L.status == ABANDONED)} abandons inferred from the table (not observed); "
            f"{len(untraded)} funded accounts with no log row"
            + (f"; {unrebuilt} sessions with no rebuilt state" if unrebuilt else ""))
    ex = (bad[:MAX_EXAMPLES] + traded_bad[:MAX_EXAMPLES]
          + [f"{a}: {m} signal sessions in a row at a {k} leaf without a trade, from {days[i]}" for a, i, m, k in
             dry[:MAX_EXAMPLES]]
          + [f"{a}: held at a no-trade leaf for its last {h} sessions" for a, h, _ in held[:MAX_EXAMPLES]])
    return Check("table_idle", status, summ,
                 {"slot_sessions": tot, "by_reason": dict(sorted(by.items())), "held_at_abandon_leaf": len(bad),
                  "traded_at_abandon_leaf": len(traded_bad),
                  "dry_at_trading_leaf": len(dry),
                  "dry_untraded": sum(1 for a, *_ in dry if a.startswith("funded-untraded-")),
                  "held_to_end_at_no_trade": len(held), "held_sessions": int(sum(h for _, h, _ in held)),
                  "unrebuilt": unrebuilt,
                  "abandons_inferred": sum(1 for L in lv if L.status == ABANDONED),
                  "untraded_funded": len(untraded),
                  "untraded_by_leaf": {k: sum(1 for L in untraded if L.leaf == k)
                                       for k in sorted({L.leaf for L in untraded})}},
                 ex, {"table_id": tb.table_id,
                      "held": [{"account": a, "sessions": h, "state": dict(st)} for a, h, st in held],
                      "dry": [{"account": a, "from": days[i], "sessions": m, "leaf": k} for a, i, m, k in dry]})


def audit_journey(j: Journey, R: Rules, want: Intended | None, signals: pd.DataFrame | None,
                  studio: Mapping[str, Any] | None, bar_times: np.ndarray | None = None, terms: Terms | None = None,
                  void: Mapping[str, Mapping[str, str]] | None = None, table: "Table | None" = None) -> list[Check]:
    t = prepare(j.log)
    if terms is not None and terms.conventions:          # Q-305b: #18's room cap as the design's job carries it
        R = dataclasses.replace(R, room_capped=tuple(terms.room_capped))
    scales = j.scales
    sc_by_pos = None if not scales else [float(scales.get(d, 1.0)) for d in j.days]
    scale_at = None if sc_by_pos is None else (lambda s_: sc_by_pos[min(max(int(s_), 0), len(sc_by_pos) - 1)])
    fr = funded_rebuild(t, j.days, R, terms, scales)
    # Q-305: the funded micro cap at the account's balance (the rebuild's), the entry tier where it is not had
    if fr.status == "ok":
        bal = t["row"].map(fr.balance)
        t["cap_micros"] = np.where(t["kind"] == "combine", R.combine_cap_micros,
                                   [funded_cap(R, b) if pd.notna(b) else R.funded_cap_micros for b in bal])
    offered = offered_rpc(t, R, signals)
    lv = lives(t, j.days, R, fr, offered, scale_at)
    if table is not None:                                  # Q-306e: the table's abandons and untraded funded accounts
        lv = table_lives(lv, t, j.days, R, table, fr)
    seats = terms.seats if terms is not None else _shared_cap()
    med = median_rpc(t, R, signals)
    rot = rotation(t, R, signals, want, j.days, scales)
    sx = seat_table(t, lv, j.days, R, seats, med, signals, j.stand_asides, offered,
                    rot.detail.get("m3_stand_asides") or (), scale_at)
    out = mechanics(t, j.days, R, bar_times, void, scales, terms)
    out += [supply(t, j.days, signals, sx), eval_timing(t, j.days, R), funded_timing(t, j.days, studio, fr),
            risk_fidelity(t, R, want), conduct(t, R), exits(t, R, terms), rot,
            zombies(lv, j.days, R, med, seats, offered, scale_at), idle_seats(sx, j.days),
            shrunk(t, R, want, j.stand_asides),
            news_losses(t, j.stand_asides, signals, rot), funded_payouts(fr, j.days), conduct_rtp(t, R, lv, j.days),
            purchases(lv, j.days, terms)]
    if table is not None:                                  # Q-306d: an export run under the solved table
        states = table_states(t, R, fr)
        out += [table_match(t, R, table, states, fr.day_before, None if terms is None else terms.room_capped),
                table_conduct(t, table, states),
                table_idle(lv, t, j.days, R, table, fr, signals, j.stand_asides,
                           rot.detail.get("m3_stand_asides") or ())]
    return out


def _shared_cap() -> int:
    """The joint cap on accounts without the design's terms (`combined_news.SHARED_CAP`, section 1)."""
    from extended import combined_news as CN

    return int(CN.SHARED_CAP)


def audit_export(folder: Path | str, *, studio: Mapping[str, Any] | None = None, studio_why: str = "",
                 studio_run: str | None = None, reading: Mapping[str, Any] | None = None, reading_why: str = "",
                 declaration: Path | str = DRAFT, bar_times: np.ndarray | None = None,
                 void: Mapping[str, Mapping[str, str]] | None | bool = True,
                 table: Path | str | None = None) -> dict[str, Any]:
    """The audit of one export folder. `bar_times`: the bar store's open times (epoch seconds, `bar_calendar`) --
    given, an entry is checked against the first bar at or after alert + latency; None, the latency is checked exact.
    `void`: the day sets' void dates (`void_days`; True reads them from the search calendar, None reads none).
    `table` (Q-306d): the state solve's result file the export ran under (default: the one its manifest names); an
    export without a table refuses one given."""
    ex = load_export(folder)
    refuse_other_cell(reading, ex)
    tb = load_table(ex, table)
    R = rules()
    want = intended_of(ex.cell_id, declaration) if ex.cell_id else None
    terms = design_terms(ex.cell_id, declaration) if ex.cell_id else None
    sj = journey_of(studio, ex.journeys) if studio is not None else None
    per: dict[str, list[Check]] = {}
    for j in ex.journeys:
        mine = studio if (sj is not None and j.name == sj.name) else None
        vd = void_days(j.days) if void is True else (void or None)
        checks = audit_journey(j, R, want, ex.signals, mine, bar_times, terms, vd, tb)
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
    out = {"task": TASK, "folder": ex.folder.name, "cell": ex.cell_id, "studio_run": studio_run,
            "journeys": {k: {"label": next(j.label for j in ex.journeys if j.name == k),
                             "days": len(next(j.days for j in ex.journeys if j.name == k)),
                             "trades": len(next(j.log for j in ex.journeys if j.name == k)),
                             "checks": [asdict(c) for c in v]} for k, v in per.items()},
            "headline": headline(per),
            "journey_lines": journey_lines(ex.journeys),
            "thresholds": {"MAX_DRY_SESSIONS": MAX_DRY_SESSIONS, "MAX_EVAL_SESSIONS": MAX_EVAL_SESSIONS,
                           "MAX_PAYOUT_SESSIONS": MAX_PAYOUT_SESSIONS, "LATENCY_MINUTES": LATENCY_MINUTES,
                           "CENT": CENT, "SHRUNK_LINES": list(SHRUNK_LINES)},
            "rules": asdict(R), "intended": asdict(want) if want else None,
            "terms": asdict(terms) if terms else None}
    if tb is not None:                                     # Q-306d: the audit without a table as before
        out["state_table"] = {"table_id": tb.table_id, "policy_id": tb.policy_id, "source": tb.source}
    return out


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
    table_keys = {k for k, _ in TABLE_CHECKS}
    for key, title in CHECKS + TABLE_CHECKS:
        got = [(name, c) for name, cs in per.items() for c in cs if c.key == key]
        if key in table_keys and not got:                  # Q-306d: no table, no row (the headline as before)
            continue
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
    title = dict(CHECKS + TABLE_CHECKS)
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
           "CHECKS", "MECHANICS", "STATUSES", "TABLE_CHECKS", "Table", "load_table", "table_states", "table_rows",
           "table_match", "table_conduct", "table_idle", "table_lives", "funded_state", "ABANDONED", "UNTRADED",
           "TRADING_KINDS",
           "AuditRefused", "Check", "Rules", "rules", "Intended", "intended_of",
           "Journey", "Export", "load_export", "prepare", "mechanics", "combine_state", "exits", "dry_runs", "supply",
           "SHRUNK_LINES", "NEWS_REASONS", "SEAT_CAUSES", "STAND_ASIDES_SUFFIX", "FUNDED_RULE_NAMES", "funded_cap",
           "Terms", "design_terms", "placeable", "Rebuild", "funded_rebuild", "funded_payouts", "Life", "lives",
           "offered_rpc", "median_rpc", "zombies", "Seats", "seat_table", "idle_seats", "shrunk", "news_losses", "conduct_rtp",
           "purchases", "void_days",
           "eval_timing", "funded_timing", "risk_rows", "risk_fidelity", "conduct", "rotation", "fetch_studio",
           "journey_of", "studio_parity", "engine_reading", "audit_journey", "audit_export", "headline", "render_md",
           "price_findings", "write_audit", "EXPORT_MANIFEST", "export_cell", "refuse_other_cell"]

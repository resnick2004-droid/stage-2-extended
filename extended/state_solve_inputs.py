"""Q-306 A3 (E-422 (5), ruling (f)): the state solve's input interface -- the one file the solve reads its rungs and
availability from, the guarded readers of what that file is built from, and the stop scaling's single door.

    from extended import state_solve_inputs as SI
    spec = SI.load_inputs(path, setting, cfg)               # the solve's rungs, availability and costs (a plain dict)
    sig = SI.read_signals(path)                             # the signal list, through its column allowlist only
    rows = SI.build_inputs(...)                             # scripts/state_solve_inputs.py's rows (the lead runs it)

**The file** `results/state_solve_inputs.csv` has exactly the columns `INPUT_COLUMNS` (the brief's A3, with Q-306b's
`tick_scale` added): one row per (dial setting, rung, R, contract tier). Within a (setting, rung) the stop, the tick
scale and the share are one value; within a (setting, rung, R) the availability is one value; within a (setting, rung,
tier) the cost is one value -- each held on load. The contract tiers are `combine` and `funded_<balance from>` for each
rung of the funded ladder (the config's `rungs.funded_caps`). `tick_scale` is the rung's dollars a tick as a multiple
of a micro's (Q-304's s; the solve's risk a micro is stop_ticks x tick value x tick_scale). `cost_per_contract_cents`
is what one micro pays on a **target exit** (the round turn and the entry's slippage at the rung's scaled tick); the
stop side adds the fills profile's stop slippage (`costs.stop_extra_key` of the config's `costs.fills_profile` in
`vendor/stage2/config/fills.yaml`) at the same scaled tick, read by the solve, never typed.

**The held-out years.** Every date a builder reads -- the signal list's `date`, the stop reference's `day` -- is
refused from 2024-01-02 on (`HeldOutRow`, a `reader.ReadRefused`), and the input file's manifest must carry its span
(`parameters.span_first`, `parameters.span_last`), refused the same way (`extended.reader.span` refuses the
confirmation window and anything before 2020-01-02 first). The input file itself has no date column: its span is its
manifest's.

**The signal list** is read only through `SIGNAL_ALLOWLIST`: a request for any other column is refused
(`ColumnRefused`), and the file is opened with that list as `usecols`, so no other column's values are parsed; a file
that carries an outcome column (`OUTCOME_PREFIXES`: `result_*`, `exit_ct_*`, `r_net_*`, `j*`) is refused whole -- it
is not the declared signal list. The checkpoint's own `signals.csv` carries `side` (`combined_checkpoint.SIGNAL_COLUMNS`),
which is never requested and never parsed.

**Regime normalisation is Q-304's** (ruling (f); Q-306b, E-433): `normalise_stops` is the one door, and it reads the
scale the survey's designs and re-read baselines read -- Q-304's #13 (`combined_conventions`), which normalises a stop
in its **tick value, not its distance**: a row keeps its stop in real ticks (the walk's, the band's), and its dollars a
tick are a micro's times s_d, the day's regime scale. `regime_by_date` computes {day: s_d} with the function the config
names (`inputs.normaliser`, which must be `NORMALISER`, `combined_conventions.regime_scale`: the function
`combined_conventions.world_scale` calls) on the stop reference's trail measure (`survey_route.trailing`'s arrays, the
file's `trail_ticks`, E-417) pooled over every S1 session, the reference the pooled median over 2023-10-02 to
2023-12-29 -- refused where the history holds no such day (a real world's rule: no synthetic fallback here). The real
builder (`scripts/state_solve_inputs.py`) takes its scale from `combined_conventions.world_scale` on the run's own
world (E-433's ruling: the survey's path, at the run's commit and void days); `regime_by_date` is the tests' path and
the builder's cross-check (`compare_scales`, a side section of its manifest).
`normalise_stops` returns each row's s_d (`combined_conventions.scale_for`). The rungs then split on the stops' dollars
at the scale (stop ticks x s_d), each rung keeps its members' median stop in real ticks and carries their median scale
(`tick_scale`), and its cost a micro is priced at that scale (the fee unscaled, a slippage's ticks at the scaled tick,
as Q-304's race prices them). Nothing here normalises by itself; a caller may pass a scaler (a test's synthetic one).

This module imports no engine (no vendored path is touched): the test runner imports it directly.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np
import pandas as pd

from extended import reader as R

TASK = "Q-306"
#: the input file's columns, in this order (the brief's A3, fixed)
INPUT_COLUMNS = ("dial_setting", "rung", "stop_ticks", "tick_scale", "share", "R", "availability",
                 "contracts_cap_tier", "cost_per_contract_cents")
#: Q-306b (E-433): the one normaliser the config may name -- Q-304's regime scale, the function `world_scale` calls
NORMALISER = "extended.combined_conventions:regime_scale"
#: the signal list's readable columns (the note's 2.3; the brief's A3)
SIGNAL_ALLOWLIST = ("date", "session", "component", "alert_ct", "entry_ct", "stop_ticks", "news_day",
                    "m3_release_after_entry")
#: an outcome column's prefixes: a file carrying one is not the declared signal list
OUTCOME_PREFIXES = ("result_", "exit_ct_", "r_net_", "j")
#: columns never requested, whatever the file holds
NEVER = ("side",)
COMBINE_TIER = "combine"
#: the manifest's span keys
SPAN_KEYS = ("span_first", "span_last")


class InputRefused(R.ReadRefused):
    """The input file or a builder's input does not meet the interface."""


class HeldOutRow(R.ReadRefused):
    """A date from 2024-01-02 on (the held-out years) reached a reader of the solve's inputs."""


class ColumnRefused(R.ReadRefused):
    """A signal-list column outside the allowlist was requested, or the file carries an outcome column."""


# ------------------------------------------------------------------------------------------------ the held-out years


def refuse_heldout(days: Iterable[Any], what: str) -> tuple[date, date] | None:
    """Every day in `days` inside the search years: `reader.span` on their range (the confirmation window and anything
    before 2020-01-02 refused first), then anything after the choice block's last day refused. Returns the range, or
    None for no day."""
    ds = sorted({R._day(d) for d in days})
    if not ds:
        return None
    s, e = R.span(ds[0], ds[-1], what)
    if e > R.CHOICE_END:
        late = [d for d in ds if d > R.CHOICE_END]
        raise HeldOutRow(f"REFUSED (Q-306): {what} holds {len(late)} day(s) from {late[0]} on -- the held-out years "
                         f"open {R.JUDGED_START}; the state solve reads the search years only (to {R.CHOICE_END})")
    return s, e


# ------------------------------------------------------------------------------------------------ the signal list


def read_signals(path: Path | str, columns: Sequence[str] = SIGNAL_ALLOWLIST) -> pd.DataFrame:
    """The signal list's `columns` (each in the allowlist), every date in the search years."""
    bad = [c for c in columns if c not in SIGNAL_ALLOWLIST or c in NEVER]
    if bad:
        raise ColumnRefused(f"REFUSED (Q-306): signal-list column(s) {bad} are outside the allowlist "
                            f"{list(SIGNAL_ALLOWLIST)}; the solve reads no direction and no walked result")
    head = pd.read_csv(path, nrows=0)
    outcome = [c for c in head.columns if str(c).startswith(OUTCOME_PREFIXES)]
    if outcome:
        raise ColumnRefused(f"REFUSED (Q-306): {Path(path).name} carries outcome column(s) {outcome[:5]} -- not the "
                            "declared signal list (date, session, component, alert_ct, entry_ct, stop_ticks, news_day, "
                            "m3_release_after_entry)")
    missing = [c for c in columns if c not in head.columns]
    if missing:
        raise InputRefused(f"REFUSED (Q-306): {Path(path).name} lacks column(s) {missing}")
    df = pd.read_csv(path, usecols=list(columns), dtype={"date": str, "session": str, "component": str})
    if "date" in df.columns:
        refuse_heldout(df["date"], f"the signal list {Path(path).name}")
    return df[list(columns)]


def read_stop_reference(path: Path | str) -> pd.DataFrame:
    """The stop reference (session, day, trail_ticks), every day in the search years."""
    df = pd.read_csv(path, dtype={"session": str, "day": str})
    if list(df.columns) != ["session", "day", "trail_ticks"]:
        raise InputRefused(f"REFUSED (Q-306): {Path(path).name}'s columns are {list(df.columns)}, not session, day, "
                           "trail_ticks")
    refuse_heldout(df["day"], f"the stop reference {Path(path).name}")
    return df


# ------------------------------------------------------------------------------------------------ the normaliser's door


def q304_normaliser(normaliser: str) -> Callable[..., Any]:
    """The function the config's `inputs.normaliser` names, which must be `NORMALISER` (Q-304's `regime_scale`):
    blank or any other name is refused -- the solve writes no normaliser of its own (E-433)."""
    name = str(normaliser or "").strip()
    if not name:
        raise InputRefused(f"REFUSED (Q-306b): the config names no normaliser; the solve reads Q-304's ({NORMALISER})")
    if name != NORMALISER:
        raise InputRefused(f"REFUSED (Q-306b): the normaliser is Q-304's {NORMALISER}, not {name}")
    mod, _, fn = name.partition(":")
    return getattr(importlib.import_module(mod), fn)


def regime_by_date(ref: pd.DataFrame, normaliser: str = NORMALISER) -> dict[str, float]:
    """Q-304's world scale on the stop reference (`read_stop_reference`'s frame): {day: s_d}, the config's normaliser
    (`combined_conventions.regime_scale`, as `world_scale` calls it) on the reference's trail measure (the route's
    `survey_route.trailing`, in ticks: the scale is a ratio of medians, so the unit cancels) pooled over every S1
    session (`s1_range.SESSIONS`, `world_scale`'s pool), over the reference's days in order. Refused: a day from
    2024-01-02 on (here and by Q-304's own check), sessions other than the S1 sessions, sessions not on the same days
    in order, and a history without the reference quarter (Q-304's `ConventionRefused`; no synthetic fallback)."""
    from extended import s1_range as S1R

    fn = q304_normaliser(normaliser)
    if list(ref.columns) != ["session", "day", "trail_ticks"]:
        raise InputRefused(f"REFUSED (Q-306b): the stop reference's columns are {list(ref.columns)}")
    refuse_heldout(ref["day"], "the stop reference")
    sessions = tuple(S1R.SESSIONS)
    got = sorted(set(ref["session"].astype(str)))
    if got != sorted(sessions):
        raise InputRefused(f"REFUSED (Q-306b): the stop reference's sessions are {got}, not the S1 sessions {sessions}")
    days = list(dict.fromkeys(str(d)[:10] for d in ref["day"]))
    if days != sorted(days):
        raise InputRefused("REFUSED (Q-306b): the stop reference's days are not in order")
    trail = {}
    for s in sessions:
        g = ref[ref["session"].astype(str) == s]
        if [str(d)[:10] for d in g["day"]] != days:
            raise InputRefused(f"REFUSED (Q-306b): the stop reference's {s} rows are not the same days in order")
        trail[s] = pd.to_numeric(g["trail_ticks"], errors="raise").to_numpy(float)
    sc = np.asarray(fn(trail, sessions, days), float)
    return {d: float(v) for d, v in zip(days, sc)}


def compare_scales(used: Mapping[str, float], other: Mapping[str, float]) -> dict[str, Any]:
    """The cross-check's side section (E-433's ruling): the scale the build used (the world's) against another (the
    stop reference file's `regime_by_date`) -- the days compared (in both), the days that differ (not exactly equal),
    the largest relative gap |used - other| / other over the days compared, and the days in one only. A check only:
    nothing reads it back."""
    both = sorted(set(used) & set(other))
    gaps = [abs(float(used[d]) - float(other[d])) / abs(float(other[d])) for d in both
            if float(used[d]) != float(other[d])]
    return {"days_compared": len(both), "days_differ": len(gaps), "max_rel_gap": float(max(gaps)) if gaps else 0.0,
            "days_used_only": len(set(used) - set(other)), "days_other_only": len(set(other) - set(used))}


def normalise_stops(rows: pd.DataFrame, scale: Mapping[str, float] | None = None, *,
                    scaler: Callable[[pd.DataFrame], Any] | None = None) -> np.ndarray:
    """The rows' regime normalisation, Q-304's way (ruling (f), E-433): **in the tick value, not the distance** -- each
    row's stop stays in real ticks and this returns its s_d, the tick value's multiple on the row's date
    (`combined_conventions.scale_for` on `scale`, `regime_by_date`'s map; a date it lacks or one after 2023-12-29 is
    refused there), or `scaler(rows)` when a caller passes one (a test's synthetic scaler). Neither: refused. The
    result is one positive, finite scale per row."""
    if scaler is not None:
        out = np.asarray(scaler(rows), float)
    elif scale is not None:
        from extended import combined_conventions as CC

        out = CC.scale_for(list(rows["date"]), scale)
    else:
        raise InputRefused("REFUSED (Q-306b): no regime scale -- the solve reads its stops at Q-304's scale "
                           "(regime_by_date)")
    if out.shape != (len(rows),) or not np.all(np.isfinite(out)) or np.any(out <= 0):
        raise InputRefused("REFUSED (Q-306b): the normalisation is one positive, finite scale per row")
    return out


# ------------------------------------------------------------------------------------------------ the builder


def quantile_rungs(stops: np.ndarray, K: int, scales: np.ndarray | None = None) -> list[dict[str, Any]]:
    """K quantile rungs of the stops' dollars at the scale (stop ticks x `scales`, each row's s_d; all ones without
    one): the rows split at the j/K quantiles of that product (each row in one rung, ties kept in the rows' order by a
    stable rank), each rung's stop the median of its rows' **real ticks** rounded to a whole tick (at least one), its
    `tick_scale` the median of its rows' scales, its share its rows' share, `members` its rows' positions. Rungs whose
    rows coincide are kept apart (their stops may be equal). At every scale one the split is the stops' own."""
    st = np.asarray(stops, float)
    sc = np.ones_like(st) if scales is None else np.asarray(scales, float)
    if sc.shape != st.shape:
        raise InputRefused("REFUSED (Q-306b): one scale a stop")
    key = st * sc
    order = np.argsort(key, kind="stable")
    n = len(st)
    if n < K or K < 1:
        raise InputRefused(f"REFUSED (Q-306): {n} stops cannot make {K} rungs")
    cuts = [round(j * n / K) for j in range(K + 1)]
    out = []
    for j in range(K):
        idx = order[cuts[j]:cuts[j + 1]]
        out.append({"rung": j + 1, "stop_ticks": max(1, int(round(float(np.median(st[idx]))))),
                    "tick_scale": float(np.median(sc[idx])), "share": len(idx) / n,
                    "lo": float(key[idx].min()), "hi": float(key[idx].max()), "members": idx})
    return out


def day_supply(sig: pd.DataFrame, days: Sequence[Any], cap: int) -> float:
    """E over `days` of min(the day's takeable signals, cap) / cap, one signal a (day, session) -- one position at a
    time per session, since the list's exits are never read."""
    per = sig.groupby("date")["session"].nunique()
    n = np.array([float(per.get(str(d), 0)) for d in days])
    return float(np.mean(np.minimum(n, cap) / cap)) if len(n) else 0.0


def resolves(res_map: pd.DataFrame, session: str, w: float, k: float, line: float) -> bool:
    """Whether w resolves at the session's k on the map: the grid's unresolved share at w and the grid point at or
    above k (the map's next wider stop, the conservative side) is at most the line."""
    g = res_map[(res_map["section"].astype(str) == "grid") & (res_map["session"].astype(str) == str(session))]
    g = g[np.isclose(g["w"].astype(float), float(w))]
    if g.empty:
        return False
    ks = np.sort(g["k"].astype(float).unique())
    above = ks[ks >= float(k) - 1e-12]
    kk = float(above[0]) if len(above) else float(ks[-1])
    row = g[np.isclose(g["k"].astype(float), kk)]
    return bool(float(row["share"].iloc[0]) <= float(line) + 1e-12)


def build_inputs(signals: Mapping[int, pd.DataFrame], days: Sequence[Any], res_map: pd.DataFrame,
                 session_k: Mapping[int, Mapping[str, float]], *, K: int, rrs: Sequence[float], line: float,
                 band: tuple[float, float], supply_cap: int, tiers: Sequence[tuple[str, int]],
                 cost_cents: Callable[[int, int, float], float], scale: Mapping[str, float] | None = None,
                 scaler: Callable[[pd.DataFrame], Any] | None = None) -> pd.DataFrame:
    """The input file's rows. Per dial setting: the takeable signals (not stood aside by M3's news floor,
    `m3_release_after_entry`; inside the band `band` on the stop in real ticks, the route's stand-aside rule), each
    row's regime scale (`normalise_stops` on `scale`, `regime_by_date`'s map, or a test's `scaler`), the K quantile
    rungs of their stops' dollars at the scale (`quantile_rungs`), the day supply a (`day_supply` over `days`), and per
    rung and R the availability a x the share of the rung's signals whose session resolves R at the setting's k
    (`resolves`). Per rung and tier the cost a micro pays at the tier's cap size and the rung's scale
    (`cost_cents(stop_ticks, cap, tick_scale)`). No direction, no walked result, no outcome is read."""
    refuse_heldout(days, "the solve's day list")
    rows = []
    for setting, sig in sorted(signals.items()):
        bad = [c for c in sig.columns if c not in SIGNAL_ALLOWLIST]
        if bad:
            raise ColumnRefused(f"REFUSED (Q-306): setting {setting}'s signals carry {bad}")
        refuse_heldout(sig["date"], f"setting {setting}'s signals")
        take = sig[~sig["m3_release_after_entry"].astype(bool)].copy()
        take["tick_scale"] = normalise_stops(take, scale, scaler=scaler)
        st = take["stop_ticks"].astype(float)
        take = take[(st >= band[0] - 1e-9) & (st <= band[1] + 1e-9)]
        take = take.sort_values(["date", "session", "alert_ct"], kind="stable").drop_duplicates(["date", "session"])
        a = day_supply(take, [str(R._day(d)) for d in days], supply_cap)
        rungs = quantile_rungs(take["stop_ticks"].to_numpy(float), K, take["tick_scale"].to_numpy(float))
        sess = take["session"].to_numpy()
        for rg in rungs:
            members = sess[rg["members"]]
            for rr in rrs:
                ok = np.array([resolves(res_map, s, rr, session_k[setting][str(s)], line) for s in members])
                av = a * float(ok.mean()) if len(ok) else 0.0
                for tier, cap in tiers:
                    rows.append({"dial_setting": int(setting), "rung": int(rg["rung"]), "stop_ticks": int(rg["stop_ticks"]),
                                 "tick_scale": float(rg["tick_scale"]), "share": float(rg["share"]), "R": float(rr),
                                 "availability": float(av), "contracts_cap_tier": str(tier),
                                 "cost_per_contract_cents": float(cost_cents(int(rg["stop_ticks"]), int(cap),
                                                                             float(rg["tick_scale"])))})
    return pd.DataFrame(rows, columns=list(INPUT_COLUMNS))


def tiers_of(cfg: Mapping[str, Any]) -> list[tuple[str, int]]:
    """The contract tiers and their caps: the Combine's, then the funded ladder's (`funded_<balance from>`)."""
    r = cfg["rungs"]
    out = [(COMBINE_TIER, int(r["combine_cap_micros"]))]
    out += [(f"funded_{int(float(lo))}", int(c)) for lo, c in sorted((float(k), int(v)) for k, v in r["funded_caps"].items())]
    return out


# ------------------------------------------------------------------------------------------------ the solve's reader


def sha256_file(path: Path | str) -> str:
    """The file's sha256, line-ending-free (Stage 2 D-503's convention: a Windows checkout's CRLF is not a change)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_manifest_span(path: Path | str) -> tuple[date, date]:
    """The input file's manifest span, refused from 2024-01-02 on (and by `reader.span`)."""
    mp = Path(str(path) + ".manifest.json")
    if not mp.is_file():
        raise InputRefused(f"REFUSED (Q-306): {Path(path).name} has no sidecar manifest")
    par = (json.loads(mp.read_text(encoding="utf-8")).get("parameters") or {})
    if any(k not in par for k in SPAN_KEYS):
        raise InputRefused(f"REFUSED (Q-306): {mp.name} carries no span ({SPAN_KEYS})")
    out = refuse_heldout([par["span_first"], par["span_last"]], f"{Path(path).name}'s span")
    assert out is not None
    return out


def load_inputs(path: Path | str, setting: int, cfg: Mapping[str, Any], *, expected_sha256: str | None = None
                ) -> dict[str, Any]:
    """One dial setting's rungs from the input file: {"stop_ticks", "tick_scales", "shares", "rrs", "availability"
    (per rung, (R, share) pairs), "cost_cents" ({tier: per-rung cents})}. Refused: a sha256 other than
    `expected_sha256` (when given: the config's), a tick scale not positive and finite, a manifest span reaching the
    held-out years, columns other than `INPUT_COLUMNS`, a value not single
    where the interface makes it one, shares not summing to one, a rung, R or tier missing."""
    if expected_sha256 is not None:
        got = sha256_file(path)
        if not expected_sha256 or got != expected_sha256:
            raise InputRefused(f"REFUSED (Q-306): {Path(path).name} hashes {got}, the config names "
                               f"{expected_sha256 or '(blank)'}")
    check_manifest_span(path)
    df = pd.read_csv(path)
    if tuple(df.columns) != INPUT_COLUMNS:
        raise InputRefused(f"REFUSED (Q-306): {Path(path).name}'s columns are {list(df.columns)}, not {list(INPUT_COLUMNS)}")
    df = df[df["dial_setting"].astype(int) == int(setting)]
    if df.empty:
        raise InputRefused(f"REFUSED (Q-306): no rows for dial setting {setting}")
    tiers = [t for t, _ in tiers_of(cfg)]
    rungs = sorted(int(x) for x in df["rung"].unique())
    rrs = sorted(float(x) for x in df["R"].unique())
    stops, scales, shares, avail, cents = [], [], [], [], {t: [] for t in tiers}
    for k in rungs:
        d = df[df["rung"].astype(int) == k]
        for col in ("stop_ticks", "tick_scale", "share"):
            if d[col].nunique() != 1:
                raise InputRefused(f"REFUSED (Q-306): rung {k} carries more than one {col}")
        stops.append(int(d["stop_ticks"].iloc[0]))
        sc = float(d["tick_scale"].iloc[0])
        if not (math.isfinite(sc) and sc > 0):
            raise InputRefused(f"REFUSED (Q-306b): rung {k}'s tick scale is positive and finite, got {sc}")
        scales.append(sc)
        shares.append(float(d["share"].iloc[0]))
        tab = []
        for rr in rrs:
            a = d[np.isclose(d["R"].astype(float), rr)]
            if a.empty or a["availability"].nunique() != 1:
                raise InputRefused(f"REFUSED (Q-306): rung {k} at R {rr:g} has no single availability")
            v = float(a["availability"].iloc[0])
            if not 0.0 <= v <= 1.0:
                raise InputRefused(f"REFUSED (Q-306): an availability lies in [0, 1], got {v}")
            tab.append((rr, v))
        avail.append(tuple(tab))
        for t in tiers:
            c = d[d["contracts_cap_tier"].astype(str) == t]["cost_per_contract_cents"]
            if c.empty or c.nunique() != 1:
                raise InputRefused(f"REFUSED (Q-306): rung {k} has no single cost at tier {t}")
            cents[t].append(float(c.iloc[0]))
    if abs(sum(shares) - 1.0) > 1e-9:
        raise InputRefused(f"REFUSED (Q-306): the rungs' shares sum to {sum(shares)}, not one")
    if any(not (s > 0 and math.isfinite(s)) for s in stops):
        raise InputRefused("REFUSED (Q-306): a rung's stop is a positive whole number of ticks")
    return {"stop_ticks": tuple(stops), "tick_scales": tuple(scales), "shares": tuple(shares), "rrs": tuple(rrs),
            "availability": tuple(avail), "cost_cents": {t: tuple(v) for t, v in cents.items()}}


__all__ = ["INPUT_COLUMNS", "NORMALISER", "SIGNAL_ALLOWLIST", "OUTCOME_PREFIXES", "InputRefused", "HeldOutRow",
           "ColumnRefused", "refuse_heldout", "read_signals", "read_stop_reference", "q304_normaliser",
           "regime_by_date", "compare_scales", "normalise_stops", "quantile_rungs", "day_supply", "resolves",
           "build_inputs", "tiers_of", "sha256_file", "check_manifest_span", "load_inputs"]

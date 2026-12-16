"""Q-306 A3 (E-422 (5), ruling (f)): the state solve's input interface -- the one file the solve reads its rungs and
availability from, the guarded readers of what that file is built from, and the stop scaling's single door.

    from extended import state_solve_inputs as SI
    spec = SI.load_inputs(path, setting, cfg)               # the solve's rungs, availability and costs (a plain dict)
    sig = SI.read_signals(path)                             # the signal list, through its column allowlist only
    rows = SI.build_inputs(...)                             # scripts/state_solve_inputs.py's rows (the lead runs it)

**The file** `results/state_solve_inputs.csv` has exactly the columns `INPUT_COLUMNS` (the brief's A3, fixed):
one row per (dial setting, rung, R, contract tier). Within a (setting, rung) the stop and share are one value; within
a (setting, rung, R) the availability is one value; within a (setting, rung, tier) the cost is one value -- each held
on load. The contract tiers are `combine` and `funded_<balance from>` for each rung of the funded ladder (the config's
`rungs.funded_caps`). `cost_per_contract_cents` is what one micro pays on a **target exit** (the round turn and the
entry's slippage); the stop side adds the fills profile's stop slippage (`costs.stop_extra_key` of the config's
`costs.fills_profile` in `vendor/stage2/config/fills.yaml`), read by the solve, never typed.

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

**Regime normalisation is Q-304's** (ruling (f)): `normalise_stops` is the one door. It calls the normaliser the config
names (`inputs.normaliser`: "module:function", blank until Q-304 merges) and otherwise raises
`NotImplementedError("Q-304 not merged")`, unless a caller passes a scaler (a test's synthetic one). Nothing here
normalises by itself.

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
INPUT_COLUMNS = ("dial_setting", "rung", "stop_ticks", "share", "R", "availability", "contracts_cap_tier",
                 "cost_per_contract_cents")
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


def normalise_stops(rows: pd.DataFrame, *, normaliser: str = "", scaler: Callable[[pd.DataFrame], Any] | None = None
                    ) -> np.ndarray:
    """The rows' stops in ticks, regime-normalised by Q-304's normaliser (ruling (f)): `scaler(rows)` when a caller
    passes one (a test's synthetic scaler), else the config's "module:function" (called with the rows), else
    `NotImplementedError("Q-304 not merged")`. The result is one positive stop per row."""
    if scaler is None:
        if not str(normaliser or "").strip():
            raise NotImplementedError("Q-304 not merged")
        mod, _, fn = str(normaliser).partition(":")
        try:
            scaler = getattr(importlib.import_module(mod), fn)
        except (ImportError, AttributeError) as exc:
            raise NotImplementedError(f"Q-304 not merged ({normaliser}: {exc})") from exc
    out = np.asarray(scaler(rows), float)
    if out.shape != (len(rows),) or not np.all(np.isfinite(out)) or np.any(out <= 0):
        raise InputRefused("REFUSED (Q-306): the normaliser must return one positive, finite stop per row")
    return out


# ------------------------------------------------------------------------------------------------ the builder


def quantile_rungs(stops: np.ndarray, K: int) -> list[dict[str, Any]]:
    """K quantile rungs of `stops`: the rows split at the j/K quantiles (each row in one rung, ties kept together by
    a stable rank), each rung's stop the median of its rows rounded to a whole tick (at least one), its share its rows'
    share. Rungs whose rows coincide are kept apart (their stops may be equal)."""
    s = np.sort(np.asarray(stops, float))
    n = len(s)
    if n < K or K < 1:
        raise InputRefused(f"REFUSED (Q-306): {n} stops cannot make {K} rungs")
    cuts = [round(j * n / K) for j in range(K + 1)]
    out = []
    for j in range(K):
        part = s[cuts[j]:cuts[j + 1]]
        out.append({"rung": j + 1, "stop_ticks": max(1, int(round(float(np.median(part))))),
                    "share": len(part) / n, "lo": float(part[0]), "hi": float(part[-1])})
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
                 cost_cents: Callable[[int, int], float], normaliser: str = "",
                 scaler: Callable[[pd.DataFrame], Any] | None = None) -> pd.DataFrame:
    """The input file's rows. Per dial setting: the takeable signals (not stood aside by M3's news floor,
    `m3_release_after_entry`; inside the band `band` on the normalised stop), their stops in K quantile rungs, the day
    supply a (`day_supply` over `days`), and per rung and R the availability a x the share of the rung's signals whose
    session resolves R at the setting's k (`resolves`). Per rung and tier the cost a micro pays at the tier's cap size
    (`cost_cents(stop_ticks, cap)`). No direction, no walked result, no outcome is read."""
    refuse_heldout(days, "the solve's day list")
    rows = []
    for setting, sig in sorted(signals.items()):
        bad = [c for c in sig.columns if c not in SIGNAL_ALLOWLIST]
        if bad:
            raise ColumnRefused(f"REFUSED (Q-306): setting {setting}'s signals carry {bad}")
        refuse_heldout(sig["date"], f"setting {setting}'s signals")
        take = sig[~sig["m3_release_after_entry"].astype(bool)].copy()
        take["stop_norm"] = normalise_stops(take, normaliser=normaliser, scaler=scaler)
        take = take[(take["stop_norm"] >= band[0] - 1e-9) & (take["stop_norm"] <= band[1] + 1e-9)]
        take = take.sort_values(["date", "session", "alert_ct"], kind="stable").drop_duplicates(["date", "session"])
        a = day_supply(take, [str(R._day(d)) for d in days], supply_cap)
        rungs = quantile_rungs(take["stop_norm"].to_numpy(), K)
        order = np.argsort(take["stop_norm"].to_numpy(), kind="stable")
        sess = take["session"].to_numpy()[order]
        n = len(order)
        cuts = [round(j * n / K) for j in range(K + 1)]
        for j, rg in enumerate(rungs):
            members = sess[cuts[j]:cuts[j + 1]]
            for rr in rrs:
                ok = np.array([resolves(res_map, s, rr, session_k[setting][str(s)], line) for s in members])
                av = a * float(ok.mean()) if len(ok) else 0.0
                for tier, cap in tiers:
                    rows.append({"dial_setting": int(setting), "rung": int(rg["rung"]), "stop_ticks": int(rg["stop_ticks"]),
                                 "share": float(rg["share"]), "R": float(rr), "availability": float(av),
                                 "contracts_cap_tier": str(tier),
                                 "cost_per_contract_cents": float(cost_cents(int(rg["stop_ticks"]), int(cap)))})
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
    """One dial setting's rungs from the input file: {"stop_ticks", "shares", "rrs", "availability" (per rung, (R,
    share) pairs), "cost_cents" ({tier: per-rung cents})}. Refused: a sha256 other than `expected_sha256` (when given:
    the config's), a manifest span reaching the held-out years, columns other than `INPUT_COLUMNS`, a value not single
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
    stops, shares, avail, cents = [], [], [], {t: [] for t in tiers}
    for k in rungs:
        d = df[df["rung"].astype(int) == k]
        for col in ("stop_ticks", "share"):
            if d[col].nunique() != 1:
                raise InputRefused(f"REFUSED (Q-306): rung {k} carries more than one {col}")
        stops.append(int(d["stop_ticks"].iloc[0]))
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
    return {"stop_ticks": tuple(stops), "shares": tuple(shares), "rrs": tuple(rrs), "availability": tuple(avail),
            "cost_cents": {t: tuple(v) for t, v in cents.items()}}


__all__ = ["INPUT_COLUMNS", "SIGNAL_ALLOWLIST", "OUTCOME_PREFIXES", "InputRefused", "HeldOutRow", "ColumnRefused",
           "refuse_heldout", "read_signals", "read_stop_reference", "normalise_stops", "quantile_rungs", "day_supply",
           "resolves", "build_inputs", "tiers_of", "sha256_file", "check_manifest_span", "load_inputs"]

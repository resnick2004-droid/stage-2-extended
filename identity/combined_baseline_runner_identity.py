"""Q-297b item 16 (the combined survey's draft, section 1 "Each baseline's runner identity"; F-13's B-I1 to B-I3 adopted
unchanged): **each registered baseline's runner identity**, on the search years only. Heavy (it builds the four
registered jobs from the search years' bars and runs the baseline arms on H4-B's units): the lead runs it from a clean
checkout under `run.lock`, H4-B's four units files supplied; built here, never run by a test.

    python identity/combined_baseline_runner_identity.py --preflight        # the refusals that need no bars (light)
    python scripts/run_clean.py --name q297b-bi --hours 5 --mem-gb 6 --task Q-297b \\
        --supply <commit>=<run>/results/h4_units_p14.csv ... (one a baseline, at the commit its manifest names) \\
        -- python identity/combined_baseline_runner_identity.py --workers 2

**What each compares** (the draft's text, read before this build; tolerance as stated there):
- **(B-I1) the schedules:** each registered baseline (P-14, P-15, P-16), built exactly as the survey's world builds it
  (`scripts/h4_rebaseline.py` `build_bundle`, through `extended.search_cut`, as `survey_reading.load_world` calls it),
  has its trigger-level trades on the trading days to 2023-12-29 equal to its registered ones by the search-year
  sub-hash and count in `results/h4_registered_constants.csv` (raw sha256 `H4_REG_CONSTANTS_SHA256`, E-287), compared
  exactly (H4's I-1: the builder refuses on a difference, and `b_i1` compares again).
- **(B-I2) the naive coin's offers:** H4's I-5 source -- the naive coin's offer builder (`extended/h4_coin_source.py`) in
  P-16's mode -- reproduces P-16's registered search-year trades by `rc_dev_test.trades_hash` and count, exactly
  (`scripts/h4_rebaseline.py` `_check_i5_coin_vs_p16`, H4's own check, read by `b_i2`).
- **(B-I3) the readings:** the runner's baseline arm (`survey_reading.baseline_arm`, the call the combined survey's
  `combined_engine.EngineReader.baseline_arms` makes) on each registered job as built above -- the registered calendar
  and cap, M3 and the election off -- at H4-B's own keys: the coin role `h4b_coins` in part H4-B (`h4b_coin`, issued
  and checked by `three_way_seeds`; used only as H4 registers it), the vendored out-of-room threshold
  `survey_replay.VENDORED_D318`, each start at min(252, its sessions left); on every 10th search-year start (offset 0;
  `protocol`) and every H4 seed index (0 .. `h4_audit.H4_J` - 1), each unit's `wave42_r2.REQUIRED` keys
  (`net_month_12` among them) against H4-B's deciding arm `off` in `results/h4_units_<baseline>.csv`: counts, shares
  and day counts exactly, a dollar key (`DOLLAR_KEYS`) within a millionth of a dollar (`DOLLAR_TOL`); a blank on one
  side is a blank on the other. **The stored value is the merge's default parse of the written value; the runner's is
  put through the same parse** (`merge_parse`, the B-I3 fix after the clean run q297b-bi at 3bb2d45): H4-B's merge
  re-read its part files with pandas' default float parser (`scripts/h4_rebaseline.py` `pd.read_csv(up)` and
  `_verified_read`; `scripts/h4_merge_memory.py`), which is not correctly rounded, and wrote what it read -- so a
  stored ratio (`taken_mean` = k/126, `share_months_positive` = m/12) is that parser's reading of `repr` of the exact
  quotient, an ulp or two from it. Each exact key's matrix of the runner (`MERGE_PARSED`: every non-dollar key; the
  merge parsed every column, and a whole number parses to itself) is written as `repr` and read back by that same
  default parse before the exact compare; the stored column is still read round trip (the numbers compared are the
  stored ones); no tolerance is added, and a genuine difference of one unit (k against k + 1) still differs. The parse
  is checked on its reference value before any comparison (`check_merge_parse`: `repr(449 / 126)` must read back as
  `MERGE_PARSE_REFERENCE`), refusing in an environment whose parser does not reproduce the merge's.

**Refusing before any comparison** (each prints one line and the run exits 1): the registered constants' raw sha256;
the search calendar (its manifest) and any held-out date (after 2023-12-29) in the protocol's block, the calendar
read, a job's dates or a units file's start dates; each units file's bytes against its sidecar manifest and against
the sha256 W42-R2 recorded for it (`results/w42_r2_values.csv`'s manifest, `units_files_sha256`); **the start set**
(F-13: "a start set that differs from H4's, from its declared stride's subset, refuses"): H4's deciding rows cover
every session of the search calendar, each at its own date, every seed index once, and their every-10th subset
(offset 0) is the runner's starts, index for index and date for date; the job B-I3 runs is the one H4-B ran (its
schedule's sub-hash, and its kept schedule's where H4-B's manifest records one, equal to the units manifest's). A
refusal is recorded as the identity not holding; it is never retried here.

**Output:** JSON lines on stdout -- counts and pass/fail only: per identity and baseline, the cells compared, the cells
differing by key, and the first differing unit's (start index, seed index); never a value. The registered rows (H4's
units compared) are counted beside. Timings and each process's peak working set beside (`extended.procmem`). Writes no
file. Exit 0 only when B-I1, B-I2 and B-I3 hold for every baseline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

if __name__ == "__main__":
    for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[_k] = "1"

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from extended import h4_audit as HA  # noqa: E402
from extended import search_cut as SC  # noqa: E402

TASK = "Q-297b item 16"
#: the four registered baselines, in the order the run reads them (the naive coin second: it carries B-I2's build)
BASELINES = ("p14", "naive_coin", "p15", "p16")
#: B-I1's baselines: those with a registered trigger-level schedule (H4's `REGISTERED`)
SCHEDULED = ("p14", "p15", "p16")
#: the draft's stride and offset for B-I3 (section 1: "every 10th search-year start (offset 0)")
STRIDE, OFFSET = 10, 0
#: H4-B's deciding arm (`scripts/h4_rebaseline.py` `ARM_SPECS[0]`, the race at response off)
ARM = "off"
#: the draft's dollar tolerance (MEASURES 1.2's, "within a millionth of a dollar")
DOLLAR_TOL = 1e-6
#: the dollar keys of `wave42_r2.REQUIRED` (W42-R1's limits' kind `dollars`, W42-R2's `net_dollars`); every other key
#: is a count, a share or a day count, compared exactly (`key_classes` refuses a key in neither)
DOLLAR_KEYS = frozenset({"net_month_1", "net_month_2", "net_month_3", "net_month_12", "peak_month_1", "peak_month_2",
                         "peak_month_3", "spent_before_first_payout", "cash_to_first_pass", "peak_oop_12_months"})
EXACT_KEYS = frozenset({"first_pass_days", "first_payout_days", "share_months_positive", "orders_max", "accounts_max",
                        "taken_mean"})
#: the B-I3 fix: the runner's keys put through H4-B's merge's default parse before the exact compare (every non-dollar
#: key; the dollar keys keep `DOLLAR_TOL`), and the parse's reference -- `repr(449 / 126)` as that parser reads it
MERGE_PARSED = EXACT_KEYS
MERGE_PARSE_REFERENCE = (449, 126, 3.563492063492064)
#: H4-B's units files, by the name H4-C and W42-R2 read them under
UNITS_NAME = "h4_units_{baseline}.csv"
#: where W42-R2 recorded the four units files' sha256 (its manifest's parameters, `units_files_sha256`)
UNITS_RECORD = "results/w42_r2_values.csv"
UNITS_RECORD_KEY = "units_files_sha256"
#: the columns read from a units file besides the keys
ID_COLUMNS = ("arm", "start_idx", "start", "seed")
CHUNK_ROWS = 100_000


class IdentityRefused(RuntimeError):
    """A refusal before a comparison (the module docstring): the identity does not hold."""


# ------------------------------------------------------------------------------------------------ the declared pieces


def required_keys() -> tuple[str, ...]:
    """Every key B-I3 compares: the runner's own (`survey_reading.required_keys`, `wave42_r2.REQUIRED`)."""
    from extended import survey_reading as RD

    return tuple(RD.required_keys())


def key_classes(keys: Sequence[str]) -> dict[str, str]:
    """{key: 'dollar' | 'exact'}; a key in neither declared set refuses (a key added to the rule is classed here
    before it is compared), and `net_month_12` must be among them (the draft names it)."""
    out = {}
    for k in keys:
        if k in DOLLAR_KEYS:
            out[k] = "dollar"
        elif k in EXACT_KEYS:
            out[k] = "exact"
        else:
            raise IdentityRefused(f"REFUSED: the key {k!r} is neither a dollar key nor an exact one (classed here first)")
    if "net_month_12" not in out:
        raise IdentityRefused("REFUSED: the keys compared lack net_month_12 (the draft names it)")
    return out


def protocol() -> Any:
    """B-I3's protocol: the search block, every H4 seed index, horizon 0, every `STRIDE`-th start from `OFFSET`."""
    from extended import search_space as SS
    from extended import survey_reading as RD

    return SS.Protocol("composite", (tuple(RD.SEARCH_BLOCK),), tuple(range(int(HA.H4_J))), 0, start_stride=STRIDE,
                       start_offset=OFFSET)


def refuse_held_out(dates: Sequence[Any], what: str) -> None:
    """Refused when any date lies after the search years' last day (`search_cut.LAST_DAY`)."""
    last = SC.LAST_DAY.isoformat()
    late = sorted({str(d)[:10] for d in dates if str(d)[:10] > last})
    if late:
        raise IdentityRefused(f"REFUSED (held-out): {what} holds {len(late)} date(s) after {last}, first {late[0]}")


def search_dates(root: Path) -> tuple[str, ...]:
    """The pinned search calendar's sessions to the last search day (its manifest checked by the loader)."""
    from extended import search_calendar as SCAL

    cal = SCAL.load_search_calendar(Path(root) / HA.H4_SEARCH_CALENDAR_REL)
    last = SC.LAST_DAY.isoformat()
    return tuple(str(d) for d in cal.dates if str(d) <= last)


def constants(root: Path) -> dict[str, dict[str, Any]]:
    """H4's registered constants, refused unless their raw sha256 is the registered one (E-287)."""
    return SC.load_constants(Path(root) / HA.H4_REG_CONSTANTS_REL, expected_sha256=HA.H4_REG_CONSTANTS_SHA256)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def units_record(root: Path) -> dict[str, str]:
    """The units files' sha256 as W42-R2 recorded them (its result's manifest, read for these hashes only)."""
    side = Path(root) / f"{UNITS_RECORD}.manifest.json"
    if not side.is_file():
        raise IdentityRefused(f"REFUSED: {UNITS_RECORD}'s manifest is missing (the units files' recorded sha256)")
    rec = (json.loads(side.read_text(encoding="utf-8")).get("parameters") or {}).get(UNITS_RECORD_KEY)
    if not isinstance(rec, Mapping) or sorted(rec) != sorted(BASELINES):
        raise IdentityRefused(f"REFUSED: {UNITS_RECORD}'s manifest records no {UNITS_RECORD_KEY} for each of "
                              f"{sorted(BASELINES)}")
    return {str(k): str(v) for k, v in rec.items()}


def units_manifest(root: Path, baseline: str, record: Mapping[str, str]) -> tuple[Path, dict[str, Any]]:
    """(the units file, its manifest), refused unless the file's bytes are its manifest's sha256 and the one W42-R2
    recorded for it."""
    p = Path(root) / "results" / UNITS_NAME.format(baseline=baseline)
    side = Path(f"{p}.manifest.json")
    if not p.is_file() or not side.is_file():
        raise IdentityRefused(f"REFUSED: {p.name} and its sidecar manifest are both required (supply them with "
                              f"run_clean.py --supply)")
    man = json.loads(side.read_text(encoding="utf-8"))
    sha = sha256_file(p)
    if man.get("sha256") != sha:
        raise IdentityRefused(f"REFUSED: {p.name}'s bytes are not its manifest's sha256")
    if record.get(baseline) != sha:
        raise IdentityRefused(f"REFUSED: {p.name} is not the units file W42-R2 recorded ({UNITS_RECORD_KEY})")
    return p, man


def read_units(path: Path, *, keys: Sequence[str] = (), starts: Sequence[int] | None = None) -> Any:
    """H4-B's deciding rows (`arm` == `ARM`) of a units file: the id columns and `keys`, those of `starts` only when
    given; read in chunks, every float as written (round trip)."""
    import pandas as pd

    cols = list(ID_COLUMNS) + [k for k in keys if k not in ID_COLUMNS]
    want = None if starts is None else {int(s) for s in starts}
    parts = []
    reader = pd.read_csv(path, usecols=cols, chunksize=CHUNK_ROWS, float_precision="round_trip",
                         dtype={"arm": str, "start": str}, keep_default_na=True)
    for ch in reader:
        ch = ch[ch["arm"] == ARM]
        if want is not None:
            ch = ch[ch["start_idx"].astype(int).isin(want)]
        if len(ch):
            parts.append(ch)
    if not parts:
        return pd.DataFrame(columns=cols)
    return pd.concat(parts, ignore_index=True)


def check_start_set(rows: Any, dates: Sequence[str], starts: Sequence[Any], seeds: Sequence[int], *,
                    stride: int = STRIDE, offset: int = OFFSET) -> dict[str, int]:
    """The start set's refusal (the module docstring): H4's deciding rows -- `start_idx`, `start`, `seed` -- cover
    every session of `dates` at its own date and every seed index of `seeds` once, no date after the search years, and
    their every-`stride`-th subset from `offset` (the draft's `STRIDE`, `OFFSET`; a test's toy its own) is `starts`
    (the runner's `survey_reading.Start`s), index and date."""
    refuse_held_out(rows["start"].astype(str).tolist(), "the units file's start dates")
    n, J = len(dates), len(seeds)
    idx = rows["start_idx"].astype(int).to_numpy()
    sd = rows["seed"].astype(int).to_numpy()
    if len(rows) != n * J:
        raise IdentityRefused(f"REFUSED (start set): H4's deciding rows are {len(rows)}, not {n} starts x {J} seeds")
    pairs = set(zip(idx.tolist(), sd.tolist()))
    if len(pairs) != len(rows):
        raise IdentityRefused("REFUSED (start set): H4's deciding rows repeat a (start, seed index)")
    if set(idx.tolist()) != set(range(n)) or set(sd.tolist()) != {int(c) for c in seeds}:
        raise IdentityRefused("REFUSED (start set): H4's deciding rows do not cover every search start and seed index")
    at = {}
    for i, d in zip(idx.tolist(), rows["start"].astype(str).tolist()):
        if at.setdefault(i, d) != d:
            raise IdentityRefused(f"REFUSED (start set): start {i} carries two dates")
    bad = [i for i in range(n) if at[i] != str(dates[i])]
    if bad:
        raise IdentityRefused(f"REFUSED (start set): {len(bad)} start(s) of H4's rows are not at the calendar's date, "
                              f"first index {bad[0]}")
    h4_sub = sorted(at)[int(offset)::int(stride)]
    mine = [(int(s.index), str(s.date)) for s in starts]
    if mine != [(i, at[i]) for i in h4_sub]:
        raise IdentityRefused(f"REFUSED (start set): the runner's {len(mine)} starts are not H4's every-{stride}th "
                              f"from {offset} ({len(h4_sub)})")
    return {"h4_starts": n, "h4_seeds": J, "starts": len(mine)}


def matrices_of(rows: Any, starts: Sequence[int], seeds: Sequence[int], keys: Sequence[str]) -> dict[str, np.ndarray]:
    """{key: start-by-seed matrix} of H4's rows, in the runner's start and seed order; a missing or repeated unit
    refuses."""
    pos = {int(s): a for a, s in enumerate(starts)}
    col = {int(c): b for b, c in enumerate(seeds)}
    out = {k: np.full((len(starts), len(seeds)), np.nan) for k in keys}
    seen = np.zeros((len(starts), len(seeds)), dtype=int)
    si = rows["start_idx"].astype(int).to_numpy()
    ci = rows["seed"].astype(int).to_numpy()
    vals = {k: rows[k].to_numpy(dtype=float) for k in keys}
    for r, (s, c) in enumerate(zip(si.tolist(), ci.tolist())):
        if s not in pos or c not in col:
            continue
        a, b = pos[s], col[c]
        seen[a, b] += 1
        for k in keys:
            out[k][a, b] = vals[k][r]
    if (seen != 1).any():
        raise IdentityRefused(f"REFUSED: H4's rows hold {int((seen == 0).sum())} unit(s) missing and "
                              f"{int((seen > 1).sum())} repeated among the compared starts")
    return out


def merge_parse(a: Any) -> np.ndarray:
    """`a` as H4-B's merge stored it (the module docstring): each cell written as `repr(float(v))` (a blank for NaN) and
    read back by pandas' default float parser (`pd.read_csv`, no `float_precision`), the shape kept. Each cell is a
    row beside its index (`i,v`), as in the merge's many-column rows: a blank cell is never a blank line (which
    `read_csv` would skip); the index read back must be every row's, in order."""
    import io

    import pandas as pd

    x = np.asarray(a, dtype=float)
    flat = x.ravel()
    if not flat.size:
        return x.copy()
    text = "i,v\n" + "".join(f"{i},{'' if math.isnan(v) else repr(float(v))}\n" for i, v in enumerate(flat))
    df = pd.read_csv(io.StringIO(text))
    if df["i"].tolist() != list(range(flat.size)):
        raise IdentityRefused(f"REFUSED: the merge's parse read {len(df)} rows back of {flat.size}, or out of order")
    return df["v"].to_numpy(dtype=float).reshape(x.shape)


def check_merge_parse() -> None:
    """The parse reproduces H4-B's merge on its reference value (`MERGE_PARSE_REFERENCE`), else refused."""
    k, d, want = MERGE_PARSE_REFERENCE
    got = float(merge_parse(np.array([k / d]))[0])
    if got != want:
        raise IdentityRefused(f"REFUSED: the default parse reads repr({k}/{d}) as {got!r}, not {want!r}: this "
                              "environment's parser does not reproduce H4-B's merge")


def merge_parsed(got: Mapping[str, np.ndarray], classes: Mapping[str, str]) -> dict[str, np.ndarray]:
    """The runner's matrices with every `MERGE_PARSED` exact key put through `merge_parse`; the others as they are."""
    return {k: (merge_parse(v) if k in MERGE_PARSED and classes.get(k) == "exact" else v) for k, v in got.items()}


def compare(got: Mapping[str, np.ndarray], want: Mapping[str, np.ndarray], classes: Mapping[str, str],
            starts: Sequence[int], seeds: Sequence[int]) -> dict[str, Any]:
    """B-I3's comparison (the module docstring), counts only: per key the cells differing (an exact key unequal, a
    dollar key beyond `DOLLAR_TOL`, a blank against a number), and the first differing unit's (start, seed index)."""
    differing: dict[str, int] = {}
    first: dict[str, list[int]] = {}
    cells = 0
    for k, kind in classes.items():
        a = np.asarray(got[k], dtype=float)
        b = np.asarray(want[k], dtype=float)
        if a.shape != b.shape or a.shape != (len(starts), len(seeds)):
            raise IdentityRefused(f"REFUSED: key {k}'s matrices are {a.shape} and {b.shape}, not "
                                  f"{(len(starts), len(seeds))}")
        na, nb = np.isnan(a), np.isnan(b)
        with np.errstate(invalid="ignore"):
            if kind == "exact":
                bad = (na != nb) | (~na & ~nb & (a != b))
            else:
                bad = (na != nb) | (~na & ~nb & ~(np.abs(a - b) <= DOLLAR_TOL))
        cells += int(a.size)
        n = int(bad.sum())
        if n:
            differing[k] = n
            r, c = (int(x) for x in np.argwhere(bad)[0])
            first[k] = [int(starts[r]), int(seeds[c])]
    return {"cells": cells, "units": int(len(starts) * len(seeds)), "keys": len(classes), "differing": differing,
            "first_differing": first, "holds": not differing and cells > 0}


def b_i1(design: str, got_sha: str, got_n: int, reg: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """B-I1 for one registered baseline: the built schedule's search-year sub-hash and count against the registered
    constants', exactly."""
    if design not in SCHEDULED or design not in reg:
        raise IdentityRefused(f"REFUSED: B-I1 reads a registered schedule {SCHEDULED}, got {design!r}")
    r = reg[design]
    same_n = int(got_n) == int(r["search_trades"])
    same_h = str(got_sha) == str(r["search_trades_sha256"])
    return {"identity": "B-I1", "baseline": design, "compared": int(got_n), "registered": int(r["search_trades"]),
            "count_equal": bool(same_n), "subhash_equal": bool(same_h), "holds": bool(same_n and same_h)}


def b_i2(check: Mapping[str, Any], reg: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """B-I2: H4's I-5 check's report (`_check_i5_coin_vs_p16`) read as holding only when it says so, differs nowhere,
    at tolerance zero, and compared P-16's registered count."""
    want_n = int(reg["p16"]["search_trades"])
    ok = (check.get("identity") == "I-5" and check.get("holds") is True and int(check.get("differing", -1)) == 0
          and float(check.get("tolerance", -1.0)) == 0.0 and int(check.get("compared", -1)) == want_n)
    return {"identity": "B-I2", "baseline": "naive_coin", "source": "I-5 (P-16 mode)",
            "compared": int(check.get("compared", -1)), "registered": want_n, "holds": bool(ok)}


def schedule_problems(bundle: Any, man: Mapping[str, Any]) -> list[str]:
    """The job B-I3 runs against the one H4-B ran (the module docstring): its schedule's sub-hash, and its kept
    schedule's where H4-B's units manifest records one."""
    pm = man.get("parameters") or {}
    out = []
    if str(getattr(bundle, "trades_sha256", None)) != str(pm.get("schedules_sha256")):
        out.append("the schedule's sub-hash is not the one H4-B's units were run on (schedules_sha256)")
    kept = pm.get("kept_schedule_sha256")
    if kept is not None and str((getattr(bundle, "meta", None) or {}).get("kept_trades_sha256")) != str(kept):
        out.append("the kept schedule's sub-hash is not the one H4-B's units were run on (kept_schedule_sha256)")
    return out


# ------------------------------------------------------------------------------------------------ the runner's arm


def h4b_coin(role: str, synthetic: bool) -> tuple[Any, int] | None:
    """The identity world's coin source (`survey_reading.World.coin_source`): H4-B's coin field -- the role
    `h4b_coins` issued by `three_way_seeds` and checked to draw coin keys in part H4-B -- on a real world only."""
    from extended import survey_reading as RD
    from extended import three_way_seeds as S

    if synthetic or role != RD.IDENTITY_COIN_ROLE:
        return None
    seed, part = S.issue(RD.IDENTITY_COIN_ROLE), S.PARTS["H4-B"]
    S.check_use(seed, "coin", part)
    return seed, part


def identity_world(jobs: Mapping[str, Any], *, tick_value: float,
                   coin_source: Callable[[str, bool], Any] = h4b_coin) -> Any:
    """The world B-I3's arms read: the registered jobs and H4-B's coin field. `baseline_arm` reads nothing else of a
    world at B-I3's threshold without a news count (its coin, and its tick value for the causal threshold it does not
    take); the history, calendar and bands are the design's, never read here."""
    from extended import survey_reading as RD

    return RD.World(hist=None, cal=None, day_kinds={}, news_windows=lambda i: (), fee_for_stop=lambda s: math.nan,
                    tick_value=float(tick_value), market_entry_ticks=math.nan, band=(math.nan, math.nan), base=None,
                    baselines=dict(jobs), data={}, coin_role=RD.IDENTITY_COIN_ROLE, synthetic=False, news=None,
                    coin_source=coin_source)


def run_arm(job: Any, starts: Sequence[Any], seeds: Sequence[int], *, world: Any) -> dict[str, np.ndarray]:
    """The runner's baseline arm at B-I3's threshold (`survey_reading.baseline_arm`, `identity_arm`)."""
    from extended import survey_reading as RD
    from extended import survey_replay as SRP

    return RD.baseline_arm(job, starts, tuple(int(c) for c in seeds), world=world, min_rpc=SRP.VENDORED_D318)


def registered_job(bundle: Any) -> Any:
    """A bundle as the survey's world holds it (`survey_reading.load_world`'s line, held equal by a test)."""
    from extended import survey_reading as RD

    bd = bundle
    return RD.BaselineJob(bd.name, tuple(str(d) for d in bd.dates), list(bd.blocks), dict(bd.args), dict(bd.facts))


def b_i3(job: Any, rows_index: Any, rows: Any, *, world: Any, dates: Sequence[str]) -> dict[str, Any]:
    """B-I3 for one baseline: the start set refused first, then the runner's arm against H4's rows (counts only)."""
    from extended import survey_reading as RD

    refuse_held_out(job.dates, f"{job.name}'s job")
    if tuple(job.dates) != tuple(dates):
        raise IdentityRefused(f"REFUSED: {job.name}'s job is not on the search calendar's sessions")
    p = protocol()
    starts = RD.starts_of(job.dates, p)
    seeds = tuple(int(c) for c in p.seeds)
    st = check_start_set(rows_index, dates, starts, seeds)
    keys = required_keys()
    classes = key_classes(keys)
    want = matrices_of(rows, [s.index for s in starts], seeds, keys)
    check_merge_parse()
    got = merge_parsed(run_arm(job, starts, seeds, world=world), classes)     # the stored values' own parse
    out = compare(got, want, classes, [s.index for s in starts], seeds)
    return {"identity": "B-I3", "baseline": job.name, **st, "registered_rows": int(out["units"]), **out}


# ------------------------------------------------------------------------------------------------ pre-flight and run


def preflight(root: Path = ROOT) -> dict[str, Any]:
    """Every refusal that needs no bars (the module docstring), in order; `{"preflight": TASK, "holds": bool,
    "why": [...], ...}` -- counts only."""
    out: dict[str, Any] = {"preflight": TASK, "holds": False, "why": []}
    try:
        from extended import survey_reading as RD
        from extended import survey_replay as SRP

        p = protocol()
        refuse_held_out([d for b in p.blocks for d in b], "B-I3's protocol block")
        key_classes(required_keys())
        check_merge_parse()                                     # the B-I3 fix: the merge's parse reproduced here
        import pandas as pd

        out["pandas"] = pd.__version__                          # Q-299 fix round 1 (m-5): the parser's version, beside
        if not isinstance(SRP.VENDORED_D318, str):
            raise IdentityRefused("REFUSED: survey_replay.VENDORED_D318 is not the identities' name")
        reg = constants(root)
        out["constants"] = "registered sha256"
        if any(d not in reg for d in SCHEDULED + ("p16",)):
            raise IdentityRefused(f"REFUSED: the registered constants lack one of {SCHEDULED}")
        dates = search_dates(root)
        refuse_held_out(dates, "the search calendar read")
        if not dates or dates[-1] != SC.LAST_DAY.isoformat():
            raise IdentityRefused("REFUSED: the search calendar read does not end on the search years' last day")
        out["sessions"] = len(dates)
        starts = RD.starts_of(dates, p)
        out["starts"], out["seeds"] = len(starts), len(p.seeds)
        if h4b_coin(RD.IDENTITY_COIN_ROLE, False) is None:
            raise IdentityRefused("REFUSED: H4-B's coin role is not issued for the identity's world")
        record = units_record(root)
        units = {}
        for b in BASELINES:
            path, _ = units_manifest(root, b, record)
            st = check_start_set(read_units(path), dates, starts, tuple(int(c) for c in p.seeds))
            units[b] = st
        out["units"] = units
        out["holds"] = True
    except Exception as e:                                       # noqa: BLE001 -- a refusal, printed, never a pass
        out["why"].append(f"{type(e).__name__}: {e}")
    return out


def _peak_mb() -> float | None:
    try:
        from extended import procmem

        return round(float(procmem.working_set_mb(peak=True)), 1)
    except Exception:                                            # noqa: BLE001 -- beside, never deciding
        return None


def one_baseline(baseline: str, root_s: str) -> list[dict[str, Any]]:
    """**Heavy**: one baseline's identities (the module docstring) in this process -- its registered job built from
    the bars inside the search cut, B-I1 (or B-I2 for the naive coin), then B-I3. Counts only."""
    from extended import survey_reading as RD
    from extended import survey_runner as RN

    root = Path(root_s)
    t0 = time.perf_counter()
    lines: list[dict[str, Any]] = []
    h4 = RD.h4_runner(root)
    reg = constants(root)
    dates = search_dates(root)
    record = units_record(root)
    path, man = units_manifest(root, baseline, record)
    try:
        bundle = h4.build_bundle(baseline, last_day=SC.LAST_DAY.isoformat(), root=root)   # the world's builder
    except SC.ConstantsMismatch as e:
        lines.append({"identity": "B-I1", "baseline": baseline, "holds": False, "refused": str(e)[:300]})
        return lines
    HA.check_job_ends_search_window(bundle.dates, f"B-I3 {baseline}")
    if baseline in SCHEDULED:
        lines.append({**b_i1(baseline, bundle.trades_sha256, int(bundle.meta["raw_trades"]), reg),
                      "seconds": round(time.perf_counter() - t0, 1)})
    else:
        lines.append({**b_i2(h4._check_i5_coin_vs_p16(root, None), reg), "seconds": round(time.perf_counter() - t0, 1)})
    why = schedule_problems(bundle, man)
    if why:
        lines.append({"identity": "B-I3", "baseline": baseline, "holds": False, "refused": why})
        return lines
    job = registered_job(bundle)
    del bundle
    world = identity_world({baseline: job}, tick_value=RN.micro_tick_value())
    t1 = time.perf_counter()
    rows = read_units(path, keys=required_keys())                # every deciding row: the start set, then the keys
    try:
        rep = b_i3(job, rows, rows, world=world, dates=dates)
    except IdentityRefused as e:
        rep = {"identity": "B-I3", "baseline": baseline, "holds": False, "refused": str(e)[:300]}
    lines.append({**rep, "seconds": round(time.perf_counter() - t1, 1), "peak_mb": _peak_mb(), "pid": os.getpid()})
    return lines


def verdict(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """HOLDS only when B-I1 holds for each scheduled baseline, B-I2 for the naive coin and B-I3 for all four; REFUSED
    when any line refused; else FAILS."""
    need = {("B-I1", b) for b in SCHEDULED} | {("B-I2", "naive_coin")} | {("B-I3", b) for b in BASELINES}
    held = {(str(x.get("identity")), str(x.get("baseline"))) for x in lines if x.get("holds") is True}
    refused = sorted({f"{x.get('identity')}:{x.get('baseline')}" for x in lines if x.get("refused")})
    missing = sorted(f"{i}:{b}" for i, b in need - held)
    state = "HOLDS" if not missing else ("REFUSED" if refused else "FAILS")
    return {"verdict": state, "not_holding": missing, "refused": refused}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--preflight", action="store_true", help="the refusals that need no bars, then exit (light)")
    ap.add_argument("--workers", type=int, default=2, help="processes, one baseline each (1 or 2; unmeasured: <= 2)")
    a = ap.parse_args(argv)
    pf = preflight(ROOT)
    print(json.dumps(pf, sort_keys=True, default=str), flush=True)
    if a.preflight or not pf["holds"]:
        return 0 if pf["holds"] else 1
    if a.workers not in (1, 2):
        print(json.dumps({"refused": f"--workers is 1 or 2 (an unmeasured job), got {a.workers}"}), flush=True)
        return 1
    t0 = time.perf_counter()
    lines: list[dict[str, Any]] = []
    if a.workers == 1:
        for b in BASELINES:
            for ln in one_baseline(b, str(ROOT)):
                print(json.dumps(ln, sort_keys=True, default=str), flush=True)
                lines.append(ln)
    else:
        import concurrent.futures as cf

        with cf.ProcessPoolExecutor(max_workers=a.workers) as ex:
            futs = [(b, ex.submit(one_baseline, b, str(ROOT))) for b in BASELINES]
            for b, f in futs:
                try:
                    got = f.result()
                except Exception as e:                           # noqa: BLE001 -- the baseline's lines refused
                    got = [{"identity": "B-I3", "baseline": b, "holds": False,
                            "refused": f"{type(e).__name__}: {str(e)[:300]}"}]
                for ln in got:
                    print(json.dumps(ln, sort_keys=True, default=str), flush=True)
                    lines.append(ln)
    v = verdict(lines)
    print(json.dumps({**v, "seconds": round(time.perf_counter() - t0, 1), "peak_mb": _peak_mb()}, sort_keys=True),
          flush=True)
    return 0 if v["verdict"] == "HOLDS" else 1


if __name__ == "__main__":
    sys.exit(main())

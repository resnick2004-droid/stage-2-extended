"""Q-294, Q-296: the trigger screen's freeze file, run 2's refusals (a) to (e) and the short list's guard (F-15
sections 9, 16 and 17). The once rule (f) is the door's (`ts_reader.LedgerDoor.rank`).

    from extended import ts_freeze as FZ
    text, sha = FZ.freeze_bytes(payload)                   # canonical JSON (sorted keys, LF), its sha256
    pins = FZ.check_row(repo, freeze_rel, run1_rel, manifest_rel)      # (a) to (d): refuses, or the row's pins
    FZ.check_picks(run1_rows, freeze)                      # (e), the picks recomputed by section 9's choice rule
    FZ.check_fields(recomputed, freeze, run1_params)       # (e), every bar-derived field recomputed and equal
    FZ.check_list(run2_frame)                              # the list's guard: membership and order by section 9's rule

**The freeze row** (the lead's, section 16 item 3) carries three pins, each "`<path>` sha256 `<hex>`" (the reader's
pin form): the freeze file, run 1's result file and run 1's manifest, every sha256 over the file's bytes with CRLF
read as LF (the bytes git stores, the same on any checkout). **Run 2 refuses unless**, before it reads a bar of
2022-01-03 on:

* (a) exactly one row of HEAD's committed `DECISIONS.md` (the working copy equal to it) carries the freeze file's pin,
  and it pins run 1's result and manifest too;
* (b) the freeze file at HEAD hashes to the row's sha256, and its working-tree bytes are HEAD's;
* (c) the commit that first holds the row is an ancestor of HEAD, and the three files at that commit already hash to
  the row's pins (frozen with the row, never after);
* (d) the freeze file's sha256 equals the one in run 1's manifest (`freeze_sha256` among its parameters), and run 1's
  result file and manifest at HEAD each hash to the row's pin for them;
* (e) the picks recomputed from run 1's result file by section 9's choice rule equal the freeze file's, id for id,
  exposure for exposure, in number; and every bar-derived field (`STAGE_A_FIELDS`) recomputed by stage A's own code
  from the choice years' bars equals the freeze file's and run 1's manifest's.

**What the recompute reads** (F-15 section 17a item 6): each row's category, e_bal and SE, its trades and K1 recomputed
from the per-year and per-(side, year) counts with K2 and K3 (`rows_of`); a file whose `passes` disagrees with that
recomputation refuses.

**The list's guard**: run 2's result file holds each pick's statistics (section `pick`, with the place section 9's rule
gives it over all eight categories) and the short list (section `list`, with its rank and gap flag); the list
recomputed by section 9's ranking rule from the pick rows -- the six new categories only, e_bal above zero -- must equal
it, each listed pick's gap flag recomputed (e_bal under the gap rebook at or below zero), and every pick's place: a
pick swapped in, two swapped in order, a fifth added, a `p14` pick ranked in, a pick listed on its pooled e_bar with
e_bal at or below zero, a gap flag dropped -- each refuses the screen's row.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd

from extended import ts_screen as TSS
from extended import ts_stats as ST

TASK = "Q-296"
PIN = re.compile(r"`([^`\s]+)` sha256 `([0-9a-f]{64})`")
ROW = re.compile(r"^\|\s*(E-\d+)\s*\|", re.M)
#: the stage A fields every freeze file carries and run 2 recomputes (section 16 (e))
STAGE_A_FIELDS = ("k_range", "k_values", "ceilings", "terciles", "x_q", "v_q", "cutoffs")
PICK_KEYS = ("variant", "category", "exposed")


class FreezeRefused(RuntimeError):
    """Run 2, or the screen's row, refused by section 16's checks."""


def sha256_lf(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _canon(x: Any) -> Any:
    if isinstance(x, float):
        if math.isnan(x):
            return None
        return float(x)
    if isinstance(x, Mapping):
        return {str(k): _canon(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_canon(v) for v in x]
    return x


def freeze_bytes(payload: Mapping[str, Any]) -> tuple[bytes, str]:
    """The freeze file's canonical bytes (sorted keys, LF, NaN as null) and its sha256."""
    missing = [k for k in ("picks", "stage_a", "declaration", "declaration_sha256") if k not in payload]
    if missing or any(f not in payload["stage_a"] for f in STAGE_A_FIELDS):
        raise FreezeRefused(f"a freeze file carries picks, stage A's fields {STAGE_A_FIELDS} and its declaration")
    b = (json.dumps(_canon(payload), sort_keys=True, indent=1) + "\n").encode("utf-8")
    return b, sha256_lf(b)


def read_freeze(path: Path | str) -> dict[str, Any]:
    return json.loads(Path(path).read_bytes().decode("utf-8"))


# ------------------------------------------------------------------------------------------------ git


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(repo), capture_output=True)


def _show(repo: Path, rev: str, rel: str) -> bytes | None:
    r = _git(repo, "show", f"{rev}:{rel}")
    return r.stdout if r.returncode == 0 else None


def _rows_with(log: str, rel: str) -> list[str]:
    return [ln for ln in log.splitlines() if ROW.match(ln) and any(p == rel for p, _ in PIN.findall(ln))]


def check_row(repo: Path | str, freeze_rel: str, run1_rel: str, manifest_rel: str) -> dict[str, str]:
    """(a) to (d) of the module docstring, against git; returns the row's pins {path: sha256}."""
    repo = Path(repo)
    head_log = _show(repo, "HEAD", "DECISIONS.md")
    wt = repo / "DECISIONS.md"
    if head_log is None or not wt.is_file():
        raise FreezeRefused("REFUSED (16 (a)): no committed DECISIONS.md at HEAD")
    if wt.read_bytes().replace(b"\r\n", b"\n") != head_log.replace(b"\r\n", b"\n"):
        raise FreezeRefused("REFUSED (16 (a)): DECISIONS.md differs from HEAD's")
    log = head_log.decode("utf-8").replace("\r\n", "\n")
    rows = _rows_with(log, freeze_rel)
    if len(rows) != 1:
        raise FreezeRefused(f"REFUSED (16 (a)): {len(rows)} rows carry the freeze file's pin (no freeze row, or more "
                            "than one)")
    row = rows[0]
    pins = {}
    for p, s in PIN.findall(row):
        if p in pins and pins[p] != s:
            raise FreezeRefused(f"REFUSED (16 (a)): the row pins {p} twice")
        pins[p] = s
    for rel in (run1_rel, manifest_rel):
        if rel not in pins:
            raise FreezeRefused(f"REFUSED (16 (a)): the freeze row does not pin {rel}")
    # (b)
    head_f = _show(repo, "HEAD", freeze_rel)
    if head_f is None or sha256_lf(head_f) != pins[freeze_rel]:
        raise FreezeRefused("REFUSED (16 (b)): the freeze file at HEAD does not hash to the row's sha256")
    fp = repo / freeze_rel
    if not fp.is_file() or fp.read_bytes().replace(b"\r\n", b"\n") != head_f.replace(b"\r\n", b"\n"):
        raise FreezeRefused("REFUSED (16 (b)): the freeze file in the working tree is not HEAD's")
    # (c)
    r = _git(repo, "log", "--reverse", "--format=%H", "HEAD", "--", "DECISIONS.md")
    first = None
    for c in r.stdout.decode().split():
        b = _show(repo, c, "DECISIONS.md")
        if b is not None and row in b.decode("utf-8").replace("\r\n", "\n").splitlines():
            first = c
            break
    if first is None or _git(repo, "merge-base", "--is-ancestor", first, "HEAD").returncode != 0:
        raise FreezeRefused("REFUSED (16 (c)): the freeze row's commit is not an ancestor of HEAD")
    for rel in (freeze_rel, run1_rel, manifest_rel):
        b = _show(repo, first, rel)
        if b is None or sha256_lf(b) != pins[rel]:
            raise FreezeRefused(f"REFUSED (16 (c)): {rel} at the row's commit does not hash to its pin")
    # (d)
    for rel in (run1_rel, manifest_rel):
        b = _show(repo, "HEAD", rel)
        p = repo / rel
        if b is None or sha256_lf(b) != pins[rel] or not p.is_file() or sha256_lf(p.read_bytes()) != pins[rel]:
            raise FreezeRefused(f"REFUSED (16 (d)): {rel} does not hash to the freeze row's pin")
    return {freeze_rel: pins[freeze_rel], run1_rel: pins[run1_rel], manifest_rel: pins[manifest_rel]}


def check_freeze_row(repo: Path | str, freeze_rel: str, freeze_sha: str) -> str:
    """The reader's `ts_rank` grant (Q-294b; section 16 (a) to (c) for the freeze file alone, the reader's
    `go_row_present` form): exactly one row of HEAD's committed `DECISIONS.md` (the working copy equal to it) pins
    `freeze_rel`, at `freeze_sha`; the file at HEAD and in the working tree hashes to it; the commit that first holds
    the row is an ancestor of HEAD and holds the file at that sha256. Returns the row's id."""
    repo = Path(repo)
    head_log = _show(repo, "HEAD", "DECISIONS.md")
    wt = repo / "DECISIONS.md"
    if head_log is None or not wt.is_file():
        raise FreezeRefused("REFUSED (16 (a)): no committed DECISIONS.md at HEAD")
    if wt.read_bytes().replace(b"\r\n", b"\n") != head_log.replace(b"\r\n", b"\n"):
        raise FreezeRefused("REFUSED (16 (a)): DECISIONS.md differs from HEAD's")
    rows = _rows_with(head_log.decode("utf-8").replace("\r\n", "\n"), freeze_rel)
    if len(rows) != 1:
        raise FreezeRefused(f"REFUSED (16 (a)): {len(rows)} rows carry the freeze file's pin (no freeze row, or more "
                            "than one)")
    row = rows[0]
    shas = {s for p, s in PIN.findall(row) if p == freeze_rel}
    if shas != {str(freeze_sha)}:
        raise FreezeRefused("REFUSED (16 (a)): the freeze row does not pin the freeze file at the sha256 named")
    head_f = _show(repo, "HEAD", freeze_rel)
    fp = repo / freeze_rel
    if (head_f is None or sha256_lf(head_f) != freeze_sha or not fp.is_file()
            or fp.read_bytes().replace(b"\r\n", b"\n") != head_f.replace(b"\r\n", b"\n")):
        raise FreezeRefused("REFUSED (16 (b)): the freeze file at HEAD, or in the working tree, does not hash to the "
                            "row's sha256")
    r = _git(repo, "log", "--reverse", "--format=%H", "HEAD", "--", "DECISIONS.md")
    first = None
    for c in r.stdout.decode().split():
        b = _show(repo, c, "DECISIONS.md")
        if b is not None and row in b.decode("utf-8").replace("\r\n", "\n").splitlines():
            first = c
            break
    if first is None or _git(repo, "merge-base", "--is-ancestor", first, "HEAD").returncode != 0:
        raise FreezeRefused("REFUSED (16 (c)): the freeze row's commit is not an ancestor of HEAD")
    b = _show(repo, first, freeze_rel)
    if b is None or sha256_lf(b) != freeze_sha:
        raise FreezeRefused("REFUSED (16 (c)): the freeze file at the row's commit does not hash to its pin")
    m = ROW.match(row)
    return m.group(1) if m else ""


def check_manifest_sha(manifest_params: Mapping[str, Any], freeze_sha: str) -> None:
    """(d): the freeze file's sha256 is the one run 1 wrote in its manifest."""
    if str(manifest_params.get("freeze_sha256", "")) != str(freeze_sha):
        raise FreezeRefused("REFUSED (16 (d)): the freeze file's sha256 is not the one in run 1's manifest")


# ------------------------------------------------------------------------------------------------ (e)


def _bool(x: Any) -> bool:
    return x if isinstance(x, bool) else str(x).strip().lower() == "true"


def _int(x: Any) -> int:
    try:
        f = float(x)
    except (TypeError, ValueError):
        return 0
    return int(f) if math.isfinite(f) else 0


def rows_of(frame: pd.DataFrame, years: Sequence[str]) -> list[dict[str, Any]]:
    """A result file's per-variant rows as the choice and ranking rules read them: category, e_bal, SE, trades, the
    gap rebook's e_bal, and `passes` recomputed -- K1 from the per-year and per-(side, year) counts
    (`ts_stats.k1_holds`), with the file's K2 and K3. A row whose own `passes` differs from that refuses."""
    out = []
    for r in frame.to_dict("records"):
        by_year = {str(y): _int(r.get(f"trades_{y}")) for y in years}
        side = {str(y): {nm: _int(r.get(f"trades_{nm}_{y}")) for nm in ST.SIDE_NAMES.values()} for y in years}
        k1 = ST.k1_holds(by_year, side, years)
        passes = bool(k1 and _bool(r.get("k2")) and _bool(r.get("k3")))
        if passes != _bool(r.get("passes")):
            raise FreezeRefused(f"REFUSED: the row {r.get('variant')!r} records passes={r.get('passes')!r}, but K1 to K3 "
                                f"recomputed from its counts give {passes}")
        out.append({"variant": str(r["variant"]), "category": str(r["category"]), "w": float(r["w"]),
                    "trades": _int(r["trades"]), "e_bal": float(r["e_bal"]), "se": float(r["se"]),
                    "e_bal_gap": float(r.get("e_bal_gap", float("nan"))), "passes": passes,
                    "exposed": _bool(r.get("exposed", True))})
    return out


def run1_rows(frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Run 1's per-variant rows as the choice rule reads them (`rows_of` on the choice years)."""
    return rows_of(frame, TSS.CHOICE_YEARS)


def check_run1_file(frame: pd.DataFrame, params: Mapping[str, Any]) -> None:
    """(e), the file's reads: run 1's rows are section 6's variants, id for id, in order -- every one in mode `full`;
    in mode `staged` (section 15's fallback) every setting's (k_1, w = 1) variant at stage 1 and exactly the other
    bracket (k_2, 1) of the settings `ts_stats.staged_settings` gives on those stage-1 rows at stage 2."""
    ids = [str(x) for x in frame["variant"]]
    vs = TSS.variants()
    mode = str(params.get("mode", "full"))
    if mode == "full":
        if ids != [v.id for v in vs]:
            raise FreezeRefused("REFUSED (16 (e)): run 1's file (mode full) does not hold section 6's variants id for "
                                "id in order")
        return
    if mode != "staged":
        raise FreezeRefused(f"REFUSED (16 (e)): run 1's manifest names an unknown mode {mode!r}")
    stage = {str(v): int(s) for v, s in zip(frame["variant"], frame["stage"])}
    first = [v.id for v in vs if (v.k, v.w) == TSS.STAGED_BRACKET]
    rows = [r for r in run1_rows(frame) if stage.get(r["variant"]) == 1]
    best = set(ST.staged_settings(rows))
    second = [v.id for v in vs if v.setting_id in best and (v.k, v.w) != TSS.STAGED_BRACKET]
    want = [v.id for v in vs if v.id in set(first) | set(second)]
    got_first = [i for i in ids if stage.get(i) == 1]
    got_second = [i for i in ids if stage.get(i) == 2]
    if ids != want or got_first != first or got_second != second or int(params.get("variants_read", -1)) != len(ids):
        raise FreezeRefused("REFUSED (16 (e)): run 1's file (mode staged) does not hold section 15's staged reads: "
                            "each setting at (k_1, w = 1), then the other bracket of each category's best four there")


def check_picks(rows: Sequence[Mapping[str, Any]], freeze: Mapping[str, Any]) -> list[dict[str, Any]]:
    """(e): the picks recomputed from run 1's rows equal the freeze file's, id for id, exposure for exposure."""
    want = ST.choose(rows)
    got = list(freeze["picks"])
    a = [(p["variant"], p["category"], bool(p["exposed"])) for p in want]
    b = [(p["variant"], p["category"], bool(p["exposed"])) for p in got]
    if a != b:
        raise FreezeRefused(f"REFUSED (16 (e)): the freeze file's picks {b} are not those section 9's choice rule "
                            f"gives on run 1's result file {a}")
    return want


def check_fields(recomputed: Mapping[str, Any], freeze: Mapping[str, Any], run1_params: Mapping[str, Any]) -> None:
    """(e): every stage A field recomputed equals the freeze file's and run 1's manifest's (canonical JSON)."""
    for f in STAGE_A_FIELDS:
        r = json.dumps(_canon(recomputed[f]), sort_keys=True)
        fz = json.dumps(_canon(freeze["stage_a"][f]), sort_keys=True)
        m = json.dumps(_canon((run1_params.get("stage_a") or {}).get(f)), sort_keys=True)
        if not r == fz == m:
            raise FreezeRefused(f"REFUSED (16 (e)): stage A's field {f!r} recomputed differs from the freeze file's or "
                                "run 1's")


# ------------------------------------------------------------------------------------------------ the list's guard


def check_list(frame: pd.DataFrame, freeze: Mapping[str, Any] | None = None,
               years: Sequence[str] | None = None) -> list[str]:
    """The short list in run 2's result file equals section 9's ranking rule applied to that file's pick rows (read by
    `rows_of` on the ranking years: K1 recomputed from the per-side counts), each listed pick's gap flag and every
    pick's place recomputed; with the freeze file given, those pick rows are its picks, id for id, in its order (the
    red team's m-1: a dropped pick would otherwise never show)."""
    years = tuple(TSS.RANK_YEARS if years is None else years)
    picks = frame[frame["section"] == "pick"]
    if freeze is not None:
        have = [str(v) for v in picks["variant"]]
        want_picks = [str(p["variant"]) for p in freeze["picks"]]
        if have != want_picks:
            raise FreezeRefused(f"REFUSED (the list's guard): the file's pick rows {have} are not the freeze file's "
                                f"picks {want_picks}")
    listed = frame[frame["section"] == "list"].sort_values("rank", kind="stable")
    rows = rows_of(picks, years)
    short = ST.rank(rows)
    want = [r["variant"] for r in short]
    got = [str(v) for v in listed["variant"]]
    if got != want or list(listed["rank"]) != list(range(1, len(got) + 1)):
        raise FreezeRefused(f"REFUSED (the list's guard): the file's short list {got} is not section 9's ranking of "
                            f"its picks {want}")
    flags = [_bool(x) for x in listed["gap_flag"]] if "gap_flag" in listed.columns else [None] * len(got)
    if flags != [ST.gap_flag(r) for r in short]:
        raise FreezeRefused(f"REFUSED (the list's guard): the file's gap flags {flags} are not section 9's rule on its "
                            "picks' e_bal under the gap rebook")
    place = ST.places(rows)
    have_place = {str(v): (None if p is None or pd.isna(p) else int(p))
                  for v, p in zip(picks["variant"], picks["place"] if "place" in picks.columns else [None] * len(picks))}
    if have_place != place:
        raise FreezeRefused(f"REFUSED (the list's guard): the file's places {have_place} are not section 9's rule's "
                            f"{place}")
    return want


__all__ = ["TASK", "PIN", "STAGE_A_FIELDS", "FreezeRefused", "sha256_lf", "freeze_bytes", "read_freeze", "check_row",
           "check_run1_file", "check_manifest_sha", "check_freeze_row", "rows_of", "run1_rows", "check_picks", "check_fields", "check_list"]

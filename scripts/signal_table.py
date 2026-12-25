"""Write the features study's price-free signal table: day, read, signal, side (extended/signal_library.py).

    python scripts/signal_table.py --out DIR                      2020 and 2021, all 150 signals and round 2's two conditions
    python scripts/signal_table.py --out DIR --picks FILE         2020 to 2023, the frozen picks only

Without the committed file of frozen picks no day from 2022 on is read. That file is prop-fastlane's
`research/lucid_signals_picks_v1.json`; it must be committed there, unchanged since, before this script accepts it.
2024 on is never read (the end of the choice block is the last day asked for). The output goes under %LOCALAPPDATA% or any
folder outside this repository: signals.npz (A: int8 (signals, days, 276 reads)) and a manifest.
A pick is a round 1 signal ("brk_5"), a round 2 one ("brk_5|fast"), or a vote whose 150 weights and level stand under "votes" in the
file; for a vote the 150 inputs are made in memory and only its own fires are written."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extended import reader, signal_library as SL  # noqa: E402

FIRST, CHOOSE_END, CHECK_END = "2020-01-02", "2021-12-31", "2023-12-29"


def git(folder: Path, *a) -> str:
    return subprocess.run(["git", "-C", str(folder), *a], capture_output=True, text=True, check=True).stdout.strip()


def frozen(path: Path) -> dict:
    """The committed picks; refused if the file is not in its repository's last commit exactly as it stands."""
    path = path.resolve()
    if git(path.parent, "status", "--porcelain", "--", path.name) or not git(path.parent, "log", "-1", "--format=%H", "--", path.name):
        raise SystemExit("REFUSED: the picks are not committed as they stand, so 2022 and 2023 stay closed")
    p = json.loads(path.read_text(encoding="utf-8"))
    ids, votes, names = [x["signal"] for x in p["picks"]], p.get("votes", {}), [r["id"] for r in SL.library()]
    known = set(names) | {f"{i}|{c}" for i in names for c in SL.CONDITIONS} | set(votes)
    if not ids or len(p["picks"]) > 6 or not set(ids) <= known or not set(votes) <= set(ids):
        raise SystemExit("REFUSED: the file does not hold one to six picks from the library, or a vote that is not picked")
    if any(v["signals"] != names or len(v["weights"]) != len(names) for v in votes.values()):
        raise SystemExit("REFUSED: a vote's weights are not for the library's signals in their order")
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--picks", type=Path)
    o = ap.parse_args(argv)
    if ROOT in o.out.resolve().parents:
        raise SystemExit("REFUSED: the table is written outside the repository")
    commit = git(ROOT, "rev-parse", "--short", "HEAD")
    if git(ROOT, "status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("REFUSED: uncommitted code")
    picks = frozen(o.picks) if o.picks else None
    ids = sorted({x["signal"] for x in picks["picks"]}) if picks else [r["id"] for r in SL.library()]
    end = CHECK_END if picks else CHOOSE_END
    bars = reader.read_bars(FIRST, end)
    votes = picks.get("votes", {}) if picks else {}
    days, T = SL.table(bars, [i for i in ids if i not in votes])
    if votes:
        full = np.stack(list(SL.table(bars)[1].values()))
        T |= {k: SL.vote(full, v["weights"], v["level"]) for k, v in votes.items()}
    more = {} if picks else dict(zip(("trend", "speed"), SL.conditions(SL.Day(bars))))
    if days[-1] > end or days[0] < FIRST:
        raise SystemExit("REFUSED: a day outside the years asked for")
    o.out.mkdir(parents=True, exist_ok=False)
    f = o.out / "signals.npz"
    np.savez_compressed(f, A=np.stack([T[i] for i in ids]), ids=np.array(ids), days=np.array(days), reads=SL.READS, **more)
    man = {"made": dt.datetime.now().isoformat(timespec="seconds"), "commit": commit, "first": days[0], "last": days[-1], "signals": len(ids), "days": len(days),
           "picks": None if picks is None else {"file": o.picks.name, "sha256": hashlib.sha256(o.picks.read_bytes()).hexdigest(), "commit": git(o.picks.resolve().parent, "log", "-1", "--format=%h", "--", o.picks.name)},
           "list_sha256": hashlib.sha256(SL.LIST.read_bytes().replace(b"\r\n", b"\n")).hexdigest(), "signals_npz_sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
    (o.out / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    print(f"{len(ids)} signals, {len(days)} days, {days[0]} to {days[-1]}: {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

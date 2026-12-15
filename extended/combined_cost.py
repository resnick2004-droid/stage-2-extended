"""Q-300 item 4 (E-418): **the combined survey's cost arithmetic as a function of the grid's size G** -- the draft's
section 6 formulas (`prereg/DRAFT_F-XX_combined_survey.md`, "The cost" and "Q-297a's measured costs, filled by the
rule below"), exactly as its guard test computes them (`tests/test_combined_survey_draft.py` `_cost`, held equal to
this function at G = 48 by `tests/test_q300_fill.py`), with G a parameter: a stop-width dial of n levels makes every
one of the 48 cells n cells, so G = 48 n and the screen's cell rows grow n-fold, every later row unchanged (the
promotion, the candidates and the probes are counted per survey, not per cell). Light: two committed cost files, no
bar.

    from extended import combined_cost as CC
    c = CC.project(96, filled=True)              # every arm's hours, S, T(1), T(2), I(2), the chain, F1, F2
    CC.over(c, "T2_F1F2", "chain_F1F2")          # against the 40-hour and 48-hour lines

**The inputs** (each read, never typed): r10's per-unit rates (`results/f13_pilot_cost_r10.csv`, E-368) and Q-297a's
re-run (`results/q297_pilot_cost_r2.csv`, E-411), the identity and stop-column checks' `SAMPLE`
(`identity/screen_identity.py`, `identity/stop_column_check.py`), `h4_audit.H4_J`, `resolution_range.MAP_K_POINTS`.
**`phase_rate`** (design, real seconds a unit): a measured per-phase cell's rate in place of the stand-in (1.5 x the
costliest measured cell), for the re-check the draft owes once the screen reads per-phase w; None keeps the stand-in.
**What G does not scale, stated**: the heavy checks before the first screen read (I(2)) are r10's as the draft counts
them -- the map's re-run is counted once although a dial that moves k needs it once a level -- and the pre-gate.
"""
from __future__ import annotations

import ast
import csv
import json
import math
from pathlib import Path
from typing import Any, Mapping

TASK = "Q-300"
ROOT = Path(__file__).resolve().parent.parent
COST_FILE = ROOT / "results" / "f13_pilot_cost_r10.csv"
FILL_FILE = ROOT / "results" / "q297_pilot_cost_r2.csv"
#: section 6's declared counts (the guard test's, restated and held equal to it by a test)
G_DECLARED, M, C, N_PLATEAU, SEEDS_SCREEN, SEEDS_DECIDING, SEEDS_REREAD = 48, 8, 2, 3, 16, 16, 64
N_BASELINES, N_BASELINES_TIMED = 6, 4
STRIDE_SCREEN, STRIDE_DECIDING = 10, 5
PROBES = 3
COST_LINE_H, CHAIN_LINE_H = 40.0, 48.0
STAND_IN_MARGIN = 1.5
FILL_CELLS = ("control", "a3one", "dll", "a17", "rl3", "ny_p14", "five", "control_end")
ARCHETYPES = ("flat", "table", "wide_eval", "flat_open")
PRE_GATE = "before the go row: the pre-gate baseline reading"


class CostRefused(ValueError):
    """A grid size or an input the formula cannot take."""


def _rows(path: Path) -> dict[tuple[str, str, str], float | None]:
    rows = {}
    with Path(path).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows[(r["kind"], r["label"], r["metric"])] = float(r["value"]) if r["value"] else None
    return rows


def _sample(rel: str, root: Path = ROOT) -> int:
    tree = ast.parse((Path(root) / rel).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(x, "id", "") == "SAMPLE" for x in node.targets):
            return int(ast.literal_eval(node.value))
    raise CostRefused(f"{rel}: no SAMPLE")


def filled_rates(fill_file: Path = FILL_FILE) -> dict[str, dict[str, Any]]:
    """Section 6's rule on Q-297a's rows, per arm: each lever's per-unit ratio against the pilot's own control cell,
    `rl3`'s against `ny_p14`, the stand-in the costliest measured cell's rate times the margin."""
    q = _rows(fill_file)

    def pu(arm: str, cell: str) -> float:
        label = f"{arm}:screen:{cell}"
        return q[("call", label, "wall_s")] / q[("call", label, "units")]

    out = {}
    for arm in ("design", "real"):
        ctl = pu(arm, "control")
        top = max(FILL_CELLS, key=lambda c: pu(arm, c))
        out[arm] = {"five": pu(arm, "five") / ctl, "dll": pu(arm, "dll") / ctl, "a17": pu(arm, "a17") / ctl,
                    "rl3": pu(arm, "rl3") / pu(arm, "ny_p14"), "control": ctl, "costliest": top,
                    "drift": 1 - pu(arm, "control_end") / ctl, "stand_in": STAND_IN_MARGIN * pu(arm, top)}
    return out


def project(G: int = G_DECLARED, *, broadcast: bool = True, filled: bool = False,
            phase_rate: tuple[float, float] | None = None, cost_file: Path = COST_FILE, fill_file: Path = FILL_FILE,
            root: Path = ROOT) -> dict[str, float]:
    """Every arm's hours and the totals at a grid of G cells (G a positive multiple of 48: the 48 cells' composition
    repeated G / 48 times); `broadcast`, `filled` as the guard's `_cost`; `phase_rate` the module docstring's."""
    if int(G) != G or G <= 0 or int(G) % G_DECLARED:
        raise CostRefused(f"REFUSED: G is a positive multiple of {G_DECLARED} (a dial's levels times the 48 cells), "
                          f"got {G!r}")
    if phase_rate is not None and not filled:
        raise CostRefused("REFUSED: a measured per-phase rate replaces the filled rule's stand-in (filled=True)")
    from extended import h4_audit as HA
    from extended import resolution_range as RR

    rows = _rows(cost_file)

    def pu(label: str) -> float:
        return rows[("call", label, "wall_s")] / rows[("call", label, "units")]

    d_s, r_s, b_s = pu("design:screen"), pu("real:screen"), pu("baselines:screen")
    d_d, r_d, b_d = pu("design:deciding"), pu("real:deciding"), pu("baselines:deciding")
    beta_s, beta_d = N_BASELINES * b_s / N_BASELINES_TIMED, N_BASELINES * b_d / N_BASELINES_TIMED
    t = rows[("call", "table:design", "wall_s")] + rows[("call", "prune:screen", "wall_s")]
    w_ = rows[("call", "world", "wall_s")]
    n = int(json.loads((Path(cost_file).parent / (Path(cost_file).name + ".manifest.json")).read_text("utf-8"))
            ["parameters"]["all_starts"])
    n10, n5 = math.ceil(n / STRIDE_SCREEN), math.ceil(n / STRIDE_DECIDING)
    u_s, u_d, u_r = SEEDS_SCREEN * n10, SEEDS_DECIDING * n5, SEEDS_REREAD * n5
    u_p = u_d

    def h(m: int) -> float:
        return (1 + 1 / m) / 2 if broadcast else 1.0

    h_s, h_d, h_r = h(SEEDS_SCREEN), h(SEEDS_DECIDING), h(SEEDS_REREAD)
    ratio_s, ratio_d = r_s / d_s, r_d / d_d
    if filled:
        fr = filled_rates(fill_file)
        fd, fq = fr["design"], fr["real"]
        pd_, pq = (fd["stand_in"], fq["stand_in"]) if phase_rate is None else (float(phase_rate[0]),
                                                                                 float(phase_rate[1]))
        cells = []
        for _level in range(int(G) // G_DECLARED):
            for arch in ARCHETYPES:
                for _risk in range(3):
                    for elected in (False, True):
                        for setting2 in (False, True):
                            if arch != "flat":
                                cells.append((pd_, pq))
                                continue
                            dc, rc = d_s * fd["five"], r_s * fq["five"]
                            if elected:
                                dc, rc = dc * fd["dll"], rc * fq["dll"]
                            if setting2:
                                dc, rc = dc * fd["a17"], rc * fq["a17"]
                            cells.append((dc, rc))
        flat_top_d = d_d * fd["five"] * fd["dll"] * fd["a17"]
        flat_top_r = r_d * fq["five"] * fq["dll"] * fq["a17"]
        d_d = max(max(c[0] for c in cells), flat_top_d)
        r_d = max(max(c[1] for c in cells), flat_top_r)
        rho_d, rho_r = fd["rl3"], fq["rl3"]
        beta_s = b_s * (N_BASELINES_TIMED + 2 * fd["dll"]) / N_BASELINES_TIMED
        beta_d = b_d * (N_BASELINES_TIMED + 2 * fd["dll"]) / N_BASELINES_TIMED
    else:
        cells = [(d_s, r_s)] * int(G)
        rho_d = rho_r = 1.0
    if len(cells) != int(G):
        raise CostRefused(f"the cells {len(cells)} are not G = {G}")
    arms = {
        "the screen: the cells": sum(t + u_s * dc for dc, _ in cells),
        "the screen: the cells' real paths": sum(u_s * rc * h_s for _, rc in cells),
        "the screen: the baselines": u_s * beta_s,
        "the screen: the baselines' real paths": u_s * beta_s * ratio_s * h_s,
        "the deciding size: the promoted cells": M * u_d * d_d,
        "the deciding size: their real paths": M * u_d * r_d * h_d,
        "the deciding size: the baselines": u_d * beta_d,
        "the deciding size: the baselines' real paths": u_d * beta_d * ratio_d * h_d,
        "the re-read: the candidates": C * u_r * d_d,
        "the re-read: their real paths": C * u_r * r_d * h_r,
        "the re-read: the baselines": u_r * beta_d,
        "the re-read: the baselines' real paths": u_r * beta_d * ratio_d * h_r,
        "the `rl3` probes": C * (t + u_r * (d_d * rho_d + r_d * rho_r * h_r)),
        "the latency probes": C * 2 * (t + u_r * (d_d + r_d * h_r)),
        "the plateau": C * N_PLATEAU * (t + u_p * d_d) + u_p * beta_d,
        "the stress arms": C * 2 * u_d * d_d,
        "the flatten stress": C * u_d * d_d + u_d * beta_d,
        PRE_GATE: u_d * beta_d,
    }
    s = sum(v for k, v in arms.items() if k != PRE_GATE)

    def tw(total: float, w: int) -> float:
        return (total / w + w_ * (w + 3) / 2) / 3600

    n_i = _sample("identity/screen_identity.py", root)
    n_c = _sample("identity/stop_column_check.py", root)
    checks = [w_, n10 * HA.H4_J * b_d, (n_i + 2) * (t + u_s * d_s), (n_c + 2) * t, 5 * RR.MAP_K_POINTS * t,
              arms[PRE_GATE]]
    i2 = sum(v / 2 + w_ * (2 + 3) / 2 for v in checks) / 3600
    f1 = arms["the screen: the cells' real paths"] + arms["the screen: the baselines' real paths"]
    f2 = C * ((u_r * (d_d * rho_d + r_d * rho_r * h_r) - u_d * (d_d * rho_d + r_d * rho_r * h_d))
              + (PROBES - 1) * (u_r * (d_d + r_d * h_r) - u_d * (d_d + r_d * h_d)))
    out = {f"arm:{k}": v / 3600 for k, v in arms.items()}
    out.update({"S": s / 3600, "T1": tw(s, 1), "T2": tw(s, 2), "I2": i2, "chain": tw(s, 2) + i2,
                "F1": f1 / 3600, "T2_F1": tw(s - f1, 2), "chain_F1": tw(s - f1, 2) + i2,
                "F2": f2 / 3600, "T2_F1F2": tw(s - f1 - f2, 2), "chain_F1F2": tw(s - f1 - f2, 2) + i2, "N": n})
    return out


def over(c: Mapping[str, float], t2: str = "T2_F1F2", chain: str = "chain_F1F2") -> bool:
    """Whether T(2) is above the 40-hour line or the chain above the 48-hour line (E-326)."""
    return c[t2] > COST_LINE_H or c[chain] > CHAIN_LINE_H


def rows_for(Gs: tuple[int, ...] = (48, 96, 144), *, phase_rate: tuple[float, float] | None = None
             ) -> list[dict[str, Any]]:
    """The result's rows: for each G, each reading (r10's rates; the filled rates; the filled rates with every h_m = 1,
    the failed item 19 case), every quantity, in hours (the count N a count), and the two lines' crossings."""
    out = []
    readings = (("r10", dict(filled=False, broadcast=True)), ("filled", dict(filled=True, broadcast=True)),
                ("filled_one_lane", dict(filled=True, broadcast=False)))
    for G in Gs:
        for name, kw in readings:
            c = project(G, phase_rate=phase_rate if kw["filled"] else None, **kw)
            for k, v in c.items():
                out.append({"section": "cost", "G": int(G), "rates": name, "quantity": k,
                            "unit": "count" if k == "N" else "hours", "value": float(v)})
            for t2, ch in (("T2", "chain"), ("T2_F1", "chain_F1"), ("T2_F1F2", "chain_F1F2")):
                out.append({"section": "cost", "G": int(G), "rates": name, "quantity": f"over_lines:{t2}",
                            "unit": "flag", "value": float(over(c, t2, ch))})
    return out


__all__ = ["TASK", "G_DECLARED", "PRE_GATE", "CostRefused", "filled_rates", "project", "over", "rows_for"]

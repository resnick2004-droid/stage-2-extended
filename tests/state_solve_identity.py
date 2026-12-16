"""Q-306's identity at Stage 2's full state space (HEAVY: run by `tests/test_state_solve.py`'s heavy test, under
`run.lock`, never by a worker): with every override neutralised (`state_solve.NEUTRAL`) the adapter's tables, run
through Stage 2's own D-501 re-solve (`vendor/stage2/scripts/a3_compliance.py` `solve_one`, lines 180-212 -- the
oracles, `state_policy_dp.solve_rent` from the config's start, the tie-broken table exported at version 12), reproduce
the no-closure table's stored policy JSON sha256 (`state_policy_v12_noclose.csv.manifest.json`'s `policies_sha256`)
and its rent (`lambda_star_noclose`, to 1e-9).

    python tests/state_solve_identity.py <repository root>         # prints one JSON line last

The vendored driver's `cell` is bound to the adapter's (`state_solve.bound_cell`) for the solve only; the description
text the stored export carries is read from `a3_compliance.solve_table`'s source (its `description_extra` literal),
never typed here. Reads Stage 2's configuration and result files (`vendor/stage2/config`, `vendor/stage2/results`):
no bar, no atlas, no walk.
"""
from __future__ import annotations

import ast
import hashlib
import inspect
import json
import sys
import time
from pathlib import Path

REPO = Path(sys.argv[1])
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from extended import VENDOR_STAGE2  # noqa: E402
from extended import state_solve as SS  # noqa: E402

import a3_compliance as A3  # noqa: E402  (vendor/stage2/scripts)
import state_policy_dp as dp  # noqa: E402
from propedge.campaign.payout_method import rules_for_method  # noqa: E402


def description_extra() -> str:
    """The `description_extra` string literal `a3_compliance.solve_table` passes for the no-closure table."""
    tree = ast.parse(inspect.getsource(A3.solve_table))
    found = [kw.value for node in ast.walk(tree) if isinstance(node, ast.Call)
             for kw in node.keywords if kw.arg == "description_extra"]
    if len(found) != 1:
        raise SystemExit(f"REFUSED: {len(found)} description_extra keywords in a3_compliance.solve_table, not one")
    return ast.literal_eval(found[0])


def main() -> dict:
    rd = VENDOR_STAGE2 / "results"
    cfg = dp.config(dp.config_for(A3.TABLE_VERSION))
    cfg2 = A3.noclose_config(cfg)
    rules = rules_for_method(cfg["campaign_check"]["payout_method"])
    calls = {"n": 0}

    def cell(cfg_, rules_, edge, lam, menu_, *, payout_choice="optimal", tie_break=True):
        calls["n"] += 1
        return SS.run_cell(SS.neutral_problem(cfg_, rules_, menu_, edge), float(lam), tie_break=tie_break,
                           payout_mode=payout_choice)

    t0 = time.time()
    with SS.bound_cell(cell):
        out = A3.solve_one(cfg2, rules, rd, A3.NOCLOSE_ID, description_extra=description_extra())
    payload = json.dumps({A3.NOCLOSE_ID: out["policy"].as_dict()}, indent=1).replace("\r\n", "\n")
    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    man = json.loads((rd / f"{A3.TABLE_RESULT}.csv.manifest.json").read_text(encoding="utf-8"))["parameters"]
    probs = []
    if calls["n"] == 0:
        probs.append("the adapter's cell was never called")
    if sha != man["policies_sha256"]:
        probs.append(f"policies sha256 {sha} != the stored {man['policies_sha256']}")
    if not abs(out["lam"] - float(man["lambda_star_noclose"])) <= 1e-9:
        probs.append(f"lambda* {out['lam']!r} != the stored {man['lambda_star_noclose']!r}")
    return {"problems": probs, "sha256": sha, "stored_sha256": man["policies_sha256"], "lam": out["lam"],
            "cells": calls["n"], "seconds": time.time() - t0}


if __name__ == "__main__":
    print(json.dumps(main()))

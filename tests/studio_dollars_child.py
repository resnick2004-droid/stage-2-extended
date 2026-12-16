"""Q-305b (item 1): the Campaign Studio's own sizing on an export under #13's regime scale, in its own process (the
Studio imports Stage 2's engine from its own sibling tree, which never shares a process with this repository's
vendored one).

    python tests/studio_dollars_child.py <studio repo> <store folder> <inputs json>

The inputs (written by `tests/test_studio_mirror.py`): the log and its day set, the mirror spec, and per log row the
engine's sizing inputs (the account kind, the intended risk, the micro cap, the room). For each log it imports the log
into the temporary store (`STUDIO_STORE`; the Studio's own `import_log`), loads its day blocks as the Studio's replay
does (`studio.logs.load_blocks`), builds the spec's sizing rule (`studio.specs.sizing_for`) and asks Stage 2's
`TierSizedDraw` -- the draw the Studio's replay sizes with -- for each trade's size (`_plain_size`) and outcome
(`_outcome`, the log's own R). It prints one JSON line: per row the Studio's contracts and dollars, and the block's
own P&L for the row (the (day, order) join checked by the test). Nothing is written outside the store; no Studio code
is edited.
"""
from __future__ import annotations

import json
import os
import sys


def main(argv: list[str]) -> int:
    repo, store, inputs = argv[0], argv[1], argv[2]
    os.environ["STUDIO_STORE"] = store
    sys.path.insert(0, repo)
    from studio.logs import import_log, load_blocks
    from studio.specs import RunSpec, sizing_for

    from propedge.campaign.sizing import TierSizedDraw

    spec_in = json.loads(open(inputs, encoding="utf-8").read())
    out = {}
    for name, job in spec_in["logs"].items():
        try:
            import_log(job["log"], name=name, sessions=job["days"])
        except Exception as e:                                   # reported to the test, which decides
            out[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
            continue
        blocks, _meta = load_blocks(name)
        rule = sizing_for(RunSpec.from_dict({**spec_in["spec"], "log": name}))
        days = list(job["sessions"])
        seen: dict[int, int] = {}
        draws: dict[tuple[str, float], TierSizedDraw] = {}
        rows = []
        for r in job["rows"]:
            h = days.index(r["date"])
            j = seen.get(h, 0)
            seen[h] = j + 1
            key = (r["kind"], float(r["target"]))
            if key not in draws:
                draws[key] = TierSizedDraw(None, blocks, start_day=0, kind=r["kind"], rule=rule,
                                           target_risk=float(r["target"]))
            dr = draws[key]
            u, _ = dr._outcome(h, j)
            s, why = dr._plain_size(h, j, float(r["room"]), int(r["cap"]))
            rows.append({"block_pnl": float(blocks[h].pnl[j]), "contracts": None if s is None else int(s["contracts"]),
                         "dollars": None if s is None else float((u + s["adj"]) * s["risk"]), "why": why,
                         "rpc": None if s is None else float(s["rpc"])})
        out[name] = {"ok": True, "rows": rows}
    print(json.dumps(out), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

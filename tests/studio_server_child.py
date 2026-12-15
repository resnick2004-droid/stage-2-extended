"""Q-305 (#14, #15): a private Campaign Studio for the tests, in its own process (the Studio imports Stage 2's engine
from its own sibling tree, which never shares a process with this repository's vendored one).

    python tests/studio_server_child.py <studio repo> <store folder> <log csv> <name> <day set csv> [...]

It imports each named log into the temporary store (`STUDIO_STORE`; the Studio's own `import_log`, its validation),
prints one JSON line -- the port it serves on (an ephemeral one, never the operator's 8765) and each log's metadata
(or its import error) -- and serves until killed. Nothing is written outside the store folder; no Studio code is
edited; the tests only ask it `/api/validate`.
"""
from __future__ import annotations

import json
import os
import sys
import threading


def main(argv: list[str]) -> int:
    repo, store, rest = argv[0], argv[1], argv[2:]
    os.environ["STUDIO_STORE"] = store
    sys.path.insert(0, repo)
    from studio.api import make_server
    from studio.logs import import_log

    metas = {}
    for i in range(0, len(rest), 3):
        path, name, days = rest[i:i + 3]
        try:
            m = import_log(path, name=name, sessions=days)
            metas[name] = {"ok": True, "rr_carried": list(m.rr_carried or []),
                           "has_risk_per_contract": bool(m.has_risk_per_contract)}
        except Exception as e:                                   # reported to the test, which decides
            metas[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    srv = make_server(0, "127.0.0.1")
    print(json.dumps({"port": srv.server_address[1], "logs": metas}), flush=True)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    sys.stdin.read()                                             # until the test closes our stdin (or kills us)
    srv.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Q-237 step (b): a light smoke run of `scripts/topstep_fast_identity.py`'s per-job loop on a synthetic Topstep job
(`tests/topstep_fast_fixture.py`, the tests' role, undated, a few starts). Its own process; prints one JSON line. No
bar, no result."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "scripts"))

if __name__ == "__main__":
    # E-328 m2-1: the pytest exemption needs pytest loaded in the process as well as its variable; this helper runs as
    # a child of a pytest test (its variable inherited), so it loads pytest -- only as that main, never when imported
    import pytest  # noqa: E402, F401

from extended import use_vendored_stage2  # noqa: E402

use_vendored_stage2()

import topstep_fast_fixture as FX  # noqa: E402
import topstep_fast_identity as TI  # noqa: E402


def main() -> None:
    blocks, args, facts = FX.job("base")
    dates = tuple(f"2021-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(len(blocks)))
    bundle = SimpleNamespace(blocks=blocks, args=args, facts=facts, dates=dates)
    # rate_history 1 (E-328 m2-2): the rate pass's audit draws the run's audit role, so the test reads a history the
    # run never reads (the run's is 0)
    r = TI.run_baseline("p14", "numpy", ("off", "missed_0.1"), bundle=bundle, coin_role="tests", coin_part="tests",
                        dated=False, max_starts=int(sys.argv[1]) if len(sys.argv) > 1 else 40, rate_history=1)
    print(json.dumps(r, default=str))


if __name__ == "__main__":
    main()

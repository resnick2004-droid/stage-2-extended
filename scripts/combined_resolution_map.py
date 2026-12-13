"""Q-297b part 3 (the combined survey's draft, the head's item 8): F-13's resolution map (`scripts/f13_resolution_map.py`,
unchanged -- F-15's pinned run holds its blob, `ts_runner.REFERENCE_BLOBS`) read under **the combined survey's news
rule** (`extended/combined_news.py`, `NewsRule.load("hold")`: every `ts_news` window and the closed window, no entry
inside one, positions held through it with stop and target working, FOMC days traded, no BLS 07:35 window), on the
search years 2020-2023 whole, with its stop reference.

    python scripts/run_clean.py --name q297-resolution-map --new --task Q-297b --hours 1.5 --mem-gb 3 \
        --supply <s1_range's commit>=<the main tree>/results/s1_range.csv -- python scripts/combined_resolution_map.py

**What it changes, and nothing else** (`install`): the map script's world is loaded as before
(`survey_reading.load_world`) and its route windows replaced by the rule's (`NewsRule.for_days`); the results are
written under **their own names** (`combined_resolution_map`, `combined_stop_reference` -- never F-13's files, which
stay as they are); the rule's calendar key (its mode and every file's raw sha256) and this entry point join both
results' parameters; and **w_max and k*(3) are printed per session** from the region (the red team's m-8) before
anything is written. Every other step, check and refusal is the map script's own. **Heavy** (the search years' bars):
the lead's clean run under `run.lock`, one BLAS thread.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (ROOT, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

TASK = "Q-297b"
NAME = "combined_resolution_map"
STOPS_NAME = "combined_stop_reference"
ENTRY = "scripts/combined_resolution_map.py"


def install(M, mode: str = "hold", rule=None):
    """Patch the map module `M` (`f13_resolution_map`, imported) in this process only: its world under the rule, its
    results' names and parameters, the per-session print. Returns the rule."""
    from extended import combined_news as CN

    rule = rule or CN.NewsRule.load(mode)
    if not isinstance(rule, CN.NewsRule) or rule.mode != CN.HOLD:
        raise CN.NewsRuleRefused("REFUSED: the map is read under the deciding rule (mode 'hold')")
    load0, params0, compute0 = M.load, M.parameters, M.compute

    def load(env: dict) -> None:
        import dataclasses

        load0(env)                                       # the map's own world (a no-op once loaded)
        w = env["world"]
        if isinstance(w.news_windows, CN.DayWindows) and w.news_windows.news_rule is rule:
            return
        w = dataclasses.replace(w, news_windows=rule.for_days(w.dates))
        env["world"] = w
        env["runner"].world = w

    def parameters(env: dict) -> dict:
        return {**params0(env), "news_rule": dict(rule.key), "entry": ENTRY, "task": TASK}

    def compute(env: dict):
        frame, region = compute0(env)
        ceilings(region)
        return frame, region

    M.load, M.parameters, M.compute = load, parameters, compute
    M.NAME, M.STOPS_NAME = NAME, STOPS_NAME
    return rule


def ceilings(region) -> dict:
    """Per session, w_max and k*(3) (the region's ceiling at w = 3), printed (the red team's m-8)."""
    out = {s: {"w_max": region.w_max(s), "k_star_3": region.ceiling(s, 3.0)} for s in region.boxes}
    print(json.dumps({"stage": "ceilings", "news_rule": "hold", "per_session": out}, sort_keys=True, default=str),
          flush=True)
    return out


def main(argv: list[str] | None = None) -> int:
    import f13_resolution_map as M

    install(M)
    return M.main(argv)


if __name__ == "__main__":
    sys.exit(main())

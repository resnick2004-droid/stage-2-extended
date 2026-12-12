# Parking lot

Out-of-scope ideas, kept so they are not lost. Each is promoted only under a decision row.

| date | idea | why parked |
|---|---|---|
| 2026-11-15 | Rare calendar effects (pre-announcement drift, turn of month, FOMC cycle) | dropped by the operator (handoff 3.3): too few signals to matter, about 2 % power on six years |
| 2026-11-15 | More history (QuantConnect's free NQ/ES from 2009) | needs the operator's QuantConnect user ID and API token configured; the operator's call (handoff 3.4 item 4, section 6) |
| 2026-11-16 | The scout's A2-A4 (`docs/research/mechanisms_2026-11-15.md`): the pre-ISM/GDP overnight drift on the funded opening; rebalancing pressure (Harvey, Mazzoleni and Melone 2026); the day after a VIX spike (Hu et al. 2022) | too rare to judge on the development span at the program's level (E-021); revisit only if the operator adds history (OPERATOR_SETUP items 7, 8) |
| 2026-11-18 | A mixed-firm basket rotation (RD-06: accounts rotated across firms against single-firm D-429 rotation, on P, spend before the first payout and the funded-cap wait) | the operator (E-205): the funded-cap wait binds only at My Funded Futures' capped plans (RD-05 2.8, U-14), not Topstep; spreading firm-closure risk lies outside the verdict (0 % denial); revisit if those plans are targeted or denial risk enters the judging; cross-firm hedging stays tier 1 |
| 2026-11-18 | Q-126's one-sample calibration (30 h) and its validation | the journey objective reads no trade-lift line (E-208); pinned E-187, built E-195, seed blocks undrawn -- run unchanged from E-195's commit if a trade-edge claim is ever declared |
| 2026-11-18 | Family B (Q-14, Q-95, Q-149), F-02, B-ON as families | written for the trade-edge pass line (E-208); their features and machinery kept as components |
| 2026-12-11 | After the infrastructure freeze lifts (the outside audit, E-406): (a) `fasttier_lock.py` single-slot on the 16 GB PC, or an xdist count re-read when a neighbour ends (a hook fixed at n=1 stays there); (b) review the `records_marker_exempt.txt` ratchet -- a code edit that voids a test's digest re-measures the test instead of marking it `records`; (c) trim `.claude/agents/prereg-gatekeeper.md` and `.claude/skills/prereg-discipline/SKILL.md` of the shelved F-13 survey / surrogate / multi-firm F-HT text; (d) move the reader purposes into `reader.authorise` when the W42 freezes lift, and give `reader.py`'s held-out `_once` the same cross-checkout marker as `ts_rank` | the infrastructure freeze (E-384 (3)); the briefs' Governing overrides block covers (c) meanwhile |

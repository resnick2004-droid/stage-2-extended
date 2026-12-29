# Parking lot

Ideas kept so they are not lost and do not derail the open step. Each is promoted only under a decision row.

## Adding a feature (the operator, 2026-12-21, E-461)

1. **Park it** here in one row.
2. **Write a card**, five lines: what it does; which part it plugs into (firms, accounts, risk or entries); what it could
   change; what it costs in hours; how we will know it worked.
3. **The operator picks when**, between steps, never during one.
4. **Build it apart**, on its own branch, switched off by default.
5. **Prove that off means unchanged:** `python -m pytest tests/test_unchanged.py` in prop-fastlane reproduces every stored
   answer exactly.
6. **Switch it on and compare** with the same seeds, then add it to the plan.

An idea that cannot plug into one of the four parts changes the core itself: that is a planned upgrade, with the old version
kept running until the new one matches it.

## The list

| date | idea | why parked |
|---|---|---|
| 2026-11-15 | Rare calendar effects (pre-announcement drift, turn of month, FOMC cycle) | dropped by the operator (handoff 3.3): too few signals to matter, about 2 % power on six years |
| 2026-11-15 | More history (QuantConnect's free NQ/ES from 2009) | needs the operator's QuantConnect user ID and API token configured; the operator's call (handoff 3.4 item 4, section 6) |
| 2026-11-16 | The scout's A2-A4 (`docs/research/mechanisms_2026-11-15.md`): the pre-ISM/GDP overnight drift on the funded opening; rebalancing pressure (Harvey, Mazzoleni and Melone 2026); the day after a VIX spike (Hu et al. 2022) | too rare to judge on the development span at the program's level (E-021); revisit only if the operator adds history (OPERATOR_SETUP items 7, 8) |
| 2026-11-18 | A mixed-firm basket rotation (RD-06: accounts rotated across firms against single-firm D-429 rotation, on P, spend before the first payout and the funded-cap wait) | the operator (E-205): the funded-cap wait binds only at My Funded Futures' capped plans (RD-05 2.8, U-14), not Topstep; spreading firm-closure risk lies outside the verdict (0 % denial); revisit if those plans are targeted or denial risk enters the judging; cross-firm hedging stays tier 1 |
| 2026-11-18 | Q-126's one-sample calibration (30 h) and its validation | the journey objective reads no trade-lift line (E-208); pinned E-187, built E-195, seed blocks undrawn -- run unchanged from E-195's commit if a trade-edge claim is ever declared |
| 2026-11-18 | Family B (Q-14, Q-95, Q-149), F-02, B-ON as families | written for the trade-edge pass line (E-208); their features and machinery kept as components |
| 2026-12-11 | After the infrastructure freeze lifts (the outside audit, E-406): (a) `fasttier_lock.py` single-slot on the 16 GB PC, or an xdist count re-read when a neighbour ends (a hook fixed at n=1 stays there); (b) review the `records_marker_exempt.txt` ratchet -- a code edit that voids a test's digest re-measures the test instead of marking it `records`; (c) trim `.claude/agents/prereg-gatekeeper.md` and `.claude/skills/prereg-discipline/SKILL.md` of the shelved F-13 survey / surrogate / multi-firm F-HT text; (d) move the reader purposes into `reader.authorise` when the W42 freezes lift, and give `reader.py`'s held-out `_once` the same cross-checkout marker as `ts_rank` | the infrastructure freeze (E-384 (3)); the briefs' Governing overrides block covers (c) meanwhile |
| 2026-12-14 | A below-1:1 evaluation set (reward smaller than risk; Stage 2 D-316 opened 0.25R to 3R for the Combine at the operator's request) as a named archetype | the combined survey's grid is set; a later family, costs counted, the Responsible Trading Program flag (D-151) beside (E-418) |
| 2026-12-15 | Q-299 m-10: a cross-process lock around the read ledger's verify-and-append in `extended/reader.py` (built, shown to stop a torn-line race; the patch kept outside the tree) | editing `reader.py` voids the records-marker exemptions of the modules its digest covers; waits for the freeze's end and a re-measure of the records tier; one heavy writer under `run.lock` meanwhile (E-420) |
| 2026-12-15 | Q-299 m-8: `readings_frame`'s TODO (the red team's minor) | minor, no effect on a reading; the freeze (E-420) |
| 2026-12-15 | `test_fasttier_parity::test_run_tier_under_xdist_records_the_same` passes only serially (an isolation defect) | the freeze (E-420) |
| 2026-12-15 | The checkpoint export's journey logs carry per-trade outcomes at several R (`r_net_<R>` columns) so Campaign Studio can take need-aware exits and mirror the engine's journey | a third child of Q-298 (E-384 (6)(a)); the operator's review decides whether parity is needed (E-421) |
| 2026-12-18 | A standard step in `scripts/worktrees.py` that links or copies the git-ignored supply files (`results/s1_range.csv`, `f13_resolution_map.csv`, `f13_stop_reference.csv`, `q121_vol_descriptive_a1.csv` and their manifests) into a fresh worktree, so its hook does not refuse `test_checkpoint_table.py` and `test_q297_pilot.py` | Q-309's hook failed twice on them; the freeze (E-455, E-456) |
| 2026-12-24 | Lucid 2.2, one step past the edge: the best changed-risk design sits at the smallest early risk and the largest later target that were tried | found by the audit; it does not make the result wrong; the operator decides after the Studio review |
| 2026-12-24 | Lucid setups refused by version 3's stricter 2-hour reading in the other parts of the day (evening, London, afternoon) and at larger targets | test 1 re-opened New York mornings only (E-466); the operator decides after the Studio review |
| 2026-12-26 | The one-command firm test: an evaluation win that clears an equal share of the target by cents; the cost of the hand rule "half a point further"; a reading in which the last payout also closes running evaluations and stops new ones | found by the fix check and the audit (E-471); none changes the answer, and a change of the search is a new version of the method |
| 2026-12-27 | The one-command firm test: a reset that starts the billing month again; a free reset credit; a payout limit per user and not per account; no buying after a move to live; a left account that keeps its place for a month; a firm's review after each lost funded account; holidays counted with the next day; steady size and the number of purchases as limits of the search | found while testing Topstep, TradeDay, DayTraders and MFFU (E-475, E-476); each is said beside the results, and a change of the search is a new version of the method |
| 2026-12-30 | Faster testing on this PC: (a) prop-fastlane's save runs its test files side by side instead of one after another; (b) a search drops clearly weak versions after a rough first pass, proven to keep the same leaders on a stored run | the operator asked how to speed testing up; offered, waits for their yes, after the Lucid pick. Cloud sessions are out for anything that reads prices: the licensed bars stay on this PC |

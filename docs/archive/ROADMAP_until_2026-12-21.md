# ROADMAP -- the single progress board (E-384 (5); rebuilt as the goal tree, E-457)

Fixed columns: Milestone | Owner | State | Remaining Gates. States: DONE / CODING / REVIEW / BLOCKED BY X / QUEUED; a
DONE row says in brackets whether it is a **foundation** (finished and still in use: never break it), a **reference**
(answered and on record) or **archived** (superseded or abandoned). No percentages, no calendar dates for unbuilt work,
no typed result numbers (each outcome names its decision row or result file). The lead updates this file in the same
commit as the step it reports; every progress update is this file verbatim plus what holds `run.lock`.

## Top block

**The goal.** The most profitable way to trade prop-firm accounts: the best journey for a real user to making money
(the least bankroll, the fastest and cheapest pass and payout, a steady income, the lowest chance of ruin). The money
comes from the firms' **contract shape**, found by risk measurement with zero edge assumed. Then test whether **real
entry triggers** add profit; small predictive value counts (E-372). Across **several firms**, each on its own verified
rules. Finalists confirmed once on the sealed 2024-2026 years, then piloted by hand, never by automated orders.
(Sources: CHARTER sections 1-2; E-207, E-210, E-372.)

**The operator's three-stage map (E-372):** Stage 1 parameters (coin-flip baselines; per firm: risk, reward-to-risk per
phase, account settings) -> Stage 2 execution model (triggers scored against those baselines; the main line) ->
Stage 3 confirmation, final exam and pilot by hand. The baselines are quick inputs, not the end product.

**Where the work happens.** This repository is the home and the confirmation engine (E-455, E-457). Per-firm
baselines are explored in `C:\Users\resni\prop-fastlane`. Campaign Studio (2C) displays runs; it finds nothing.

**Current priority:** P1 Lucid's baseline (Stage 1, I.4), approved 2026-12-20 and handed to a new session. The read-only audit of 2026-12-20 is done (`pipeline-map.html`; the written audit `%LOCALAPPDATA%\stage2-extended-evidence\source_of_truth_audit_2026-12-20.md`); you marked Lucid's firm rules complete for modelling (pipeline step 1.1), and the next step is Lucid's realistic brackets and windows (step 1.2): steps 1-2 approved 2026-12-20 (the facts sheet `prop-fastlane/research/FACTS_lucid_brackets_2026-12-20.md` and the draft `research/DECL_lucid_brackets_2026-12-20.md`, red-team BLOCK on B1-B4 (undefined news, midnight frame, gap and cost-label rules; block cycle 1 of 2), re-declared as `research/DECL_lucid_brackets_v2_2026-12-20.md`; its fix check BLOCKED again on N1-N2 (block cycle 2: you chose option B, item 10); v3 blocked once more and you chose simplify (item 11); v4 passed; you signed off 2026-12-20 (item 12), v5 adds your sign-off's three requests and is in change review; all uncommitted); next the pin, the January 2020 timing pilot, the build and one run. The project cleanup is done;
its leftovers wait for your yes (the Infrastructure table).

**Waiting on the operator:**
1. ~~Approve P1~~ approved 2026-12-20 ("Yes, start with the timing pilot", with its steps delegated through your confirmation in the Studio); P2 follows it.
2. The sealed years: prop-fastlane's declared Lucid-only 2024+ check, or E-221's one joint read of every firm's
   finalists?
3. P2, the main line: lift the E-453 pause (the combined survey, the checkpoint, Q-302/303)?
4. The history null's (H3-D) course (E-330, E-337).
5. Does "$10,000 a year is the binding economic threshold" (SERP v3, July) still stand?
6. Close the dormant repositories formally (Stage 1, Stage 2B, Stage 2's own close)?
7. Stage 3's SERP-livelog branch (3 commits not in Main): merge or drop? Stage 4's uncommitted restructure: commit or
   drop?
8. Confirm Lucid's rules on Lucid's own pages before buying (for modelling you accepted them as they stand, 2026-12-20): most of Lucid's rule leaves are third-party readings
   (firm sites are never fetched by automation, E-020 (2)).
9. ~~Lucid's execution-rules search: simplify or drop?~~ answered 2026-12-20 with a redesign: fixed brackets (a fixed dollar risk, reward-to-risk, and stop and target in points, from the contract limit at each stage), no ATR stop; v2 is not run. You ruled the points come from evidence, not an option: step 1, the read-only search of the other repositories for the earlier stop and target research, approved 2026-12-20 and under way. Also: the brief's breaker rule overrode the older 2026-12-10 "take the default" rule; and the last two records commits took over an hour each in pre-commit (E-384 (6c)).
10. ~~Lucid 1.2's declaration reached 2 red-team blocks: fix or simplify?~~ answered 2026-12-20: option B (no entry whose 2-hour window holds a listed release), with the excluded New York morning slots counted per year and an independent recount sharing no code with the pipeline, tested on edge cases; re-declared as `research/DECL_lucid_brackets_v3_2026-12-20.md`; its fix check BLOCKED a third time (one look-ahead: the news rule stood aside for two unscheduled 2020 Fed actions) -- the circuit breaker (E-384 (6a)): item 11.
11. ~~Lucid 1.2 circuit breaker: simplify or drop?~~ answered 2026-12-20: simplify (only releases scheduled in advance count; the unscheduled March 2020 Fed actions stay in the data, listed by name), plus a required 1-second check on January-June 2023 (G3 within 1 percentage point, no pass/fail flip, failing cells kept out of the box) and a stop-overshoot log (median and 95th percentile ticks per block); re-declared as `research/DECL_lucid_brackets_v4_2026-12-20.md`; change review PASS, its minors Q1-Q5 applied.
12. ~~Sign off Lucid 1.2 before it is built~~ signed off 2026-12-20: the 96-bracket grid, the pass/fail lines, Lucid's limits including the evaluation's 4 minis and the 4:45 PM ET close (both third party, accepted for modelling, tagged with the plan LucidFlex 50K in `prop-fastlane/firms/lucid_flex_50k.yaml`); the 15-minute marks are a sampling grid only, never a live trade-frequency target; the audit output carries the skipped New York morning slot counts and a regime/overlap note. Re-declared as `research/DECL_lucid_brackets_v5_2026-12-20.md` (v4 plus those additions); change review PASS, its minors V1-V8 applied (among them: the 4:45 PM close's source is Lucid support 11404729 as read by an automated scout, which E-197 marks untrusted); **pinned** in prop-fastlane `e13064b` (LF sha256 `14afb2c9b0243ec95ddab22ba93970d0403b520fcd72735abd06e540ab973b58`). Building now in separate prop-fastlane worktrees: the main pipeline; the independent recount (which never sees the main code) -- **built** (branch `lucid-brackets-recount` `f2e30b7`, 23 edge-case tests pass and catch all 13 planted defects; January 2020 recount took seconds); the 1-second check's data side -- **built** (branch `lucid-brackets-1s` `b401f66`, 25 tests pass; its first day matched the minute store exactly) and the licensed 1-second file **decoded** under `run.lock` (about 30 seconds; cache under `%LOCALAPPDATA%` only; the four contract-roll days excluded; the 100-day minimum PASS); then the January 2020 timing pilot, the 1-second check, and the one run under `run.lock`. The Studio chat was not running to be warned of the prop-fastlane commit; nothing it reads changed.
13. ~~CME daily halt: A or B?~~ answered 2026-12-20: **A** (the 4:15-4:30 PM ET pause is an exchange halt on session days before 2021-06-28, the date CME's own notice of 2021-06-14 gives); re-declared as `research/DECL_lucid_brackets_v6_2026-12-20.md`, change review PASS (minors W1-W5 applied), **pinned** prop-fastlane `ea8825e` (LF sha256 `245f84cfcdf28d214513a90eb994e3274fc964eaaf01d2ec698158e51ae50774`); the halt built into the main pipeline and the recount separately; all three builds merged (prop-fastlane `c83633c`, then `52ddec0`). **Run** from a clean checkout of `52ddec0` under `run.lock`: the January 2020 timing pilot projected well under a minute; the synthetic controls C2, C3, C4, C5(a), C5(b) PASS and the recount matched exactly; the real 2020-2023 run (26 seconds) with C2, C3, C4 PASS and the independent recount **identical** on every cell and census row. The checkout's `results/trials.csv` held the synthetic run's ledger row when the real run started (prop-fastlane's dirty flag excludes `results/`; the code was exactly `52ddec0`). C7 run from a clean checkout of `09d6e76` (its `run.lock` take was refused for memory and the run went ahead anyway: a breach, disclosed; nothing else was running): the flagged cells were none of the table's tradable cells. Results collected in prop-fastlane `2570e79`; **audit PASS with notes** (`results/AUDIT_lucid_brackets_20261220_235601_52ddec0.md`, `f6f980e`): the box re-derives cell for cell, six cells recomputed from raw bars match exactly, the New York morning skipped slots match the calendar-only count exactly, no held-out read; notes F1-F9, none blocking (among them: every entry cutoff is the 120-minute fallback, set by holiday and early-close sessions; the stop overshoot's median equals the 2-tick model, its 95th percentile is far above it; the news calendars are incomplete). **Lucid 1.2 is DONE** (2026-12-21). You asked to be told only when you are needed (2026-12-20). Lucid 1.2's main pipeline is **built** (prop-fastlane branch `lucid-brackets-main` `fdf865b`, 49 tests pass; it agrees with the recount on the two likeliest points of mismatch). It found CME's daily 4:15-4:30 PM ET pause, which read literally would have failed the New York afternoon block by schedule; ruled A above.
14. ~~Lucid 2.1: start drafting?~~ answered 2026-12-21: go ahead and test the baselines, questions after; P-14 and P-15 dropped (baselines: the naive coin on Lucid's rules, P-16 translated as a comparator only); the judging defaults are the lead's, recorded in the declaration. Handed to a new session: `docs/HANDOFF_lucid_2_1_2026-12-21.md`. Since then: the facts sheet by script (`prop-fastlane/research/FACTS_lucid_coinflip_2026-12-21.md`); the declaration v1 red-team BLOCK (flats not zero-edge, rule 2's standard error, the independent check's tolerance; block cycle 1 of 2), re-declared as v2; its fix check **PASS** (minors m1-m7 taken, re-checked on the diff); **pinned** in prop-fastlane `059f9c5` (`research/DECL_lucid_coinflip_baseline_v2_2026-12-21.md`, LF sha256 `6088a233ad8e7e53a69c2d7359fc343a83e0cbb68869bf9c93b1202d4560b6b5`); the build (the label-reading market, the runner, two oracles that would catch a reading that is not zero-edge, 13 tests) merged in prop-fastlane `4b2caf8`; the independent check (C5), written by a worker from the declaration only, merged in prop-fastlane `0c9dbf4` (65 tests, 13 planted defects caught); the label table built under `run.lock` (C2 and C2b identities PASS); the timing pilot; **the one run** from a clean checkout of `4b2caf8` under `run.lock`, exit 0 (C2, C2b, C3, C4 PASS); **C5 PASS** from a clean checkout of `0c9dbf4`; results collected in prop-fastlane `f1a4a6f` (`results/lucid_coinflip_20261221_012406_4b2caf8/`); **audit PASS, clean with caveats** (`research/AUDIT_lucid_coinflip_20261221_012406_4b2caf8.md`, `14c4d2f`; no blocking finding; minors M1-M10, among them: rule 2's stream SE is not re-derivable from a written file, though the decision is robust; on the winner's evaluation trades the $1,200 daily loss limit sets the loss level, so its "risk above the limit" is nominal). **Lucid 2.1 is DONE** (2026-12-21); the winner is a candidate until the sealed check. The Studio chat was warned before each prop-fastlane commit.
15. ~~Lucid 2.1 in the Studio: move the Studio's pin from prop-fastlane `2cf6555` to `14c4d2f`?~~ answered 2026-12-21: yes, typed in the Studio chat. The Studio made its checkout of `14c4d2f` (the `2cf6555` checkout and the live manifest untouched); the export of the winner's journeys and the side-named manifest written by prop-fastlane `73d516a` from a clean checkout under `run.lock`, the replay identical user for user to the run; P-16 translated is a preset only (its evening entries cross the calendar date the export check keys on). The export's machine-audit PASS with notes (prop-fastlane `research/AUDIT_studio_export_lucid21_winner_2026-12-21.md`; its text notes fixed in `5d70f50` and re-issued, data identical); the Studio's parity suite PASS (Studio commit `ba91615`, SD-132): the two runs `20261221T151723Z_Lucid_2_1_winner` and `20261221T152157Z_Lucid_2_1_P-16_translated` are **ready for your review** in the Studio.

16. ~~Lucid 2.1 after your Studio review: the score, trade frequency, the 2-hour rule, the Studio columns?~~ answered 2026-12-21 (verbatim in `docs/OPERATOR_COMMENTS.md`): (a) no bankroll limit in the test: score on the typical user's 12-month net, bankroll needed reported after; no constraint that could hide better designs; (b) one position at a time stays, and the goal is all 3 account slots traded each day, so the window now runs to the day's entry cutoff; (c) the 2-hour rule stays; (d) left to the lead: the Studio now shows each trade's stop and target in points and minutes held (Studio 76ba220), candles hidden. The re-run (2.1 v3): declared and red-teamed (PASS), pinned in prop-fastlane `f88d8a5`; the runner and the independent check built and merged (`387d49c`); **The run is done, not yet audited** (E-462; prop-fastlane `78d89fc`): the build review and the pre-run check PASS; the first run was ended from outside at 6 of 8 parts and rerun from the same commit and seeds, the shared designs identical; the independent check PASS. What it found is item 17.
17. **Lucid 2.1 v3: accept the winner, or search again?** (prop-fastlane `results/lucid_coinflip_v3_20261221_144544_90c92cf/`) The winner is not a design to use: it trades once a day at most, so about one of your three account slots is used, and its typical user ends the year slightly behind. The search did test thousands of designs that pass the 2-hour rule and leave the typical user ahead, the best of them with most of the slots used. All were rejected by one stability rule, the lead's own default: a design is dropped if any small change to it (10 % in risk or target, or one entry slot) lowers its result by more than a set margin. That is a constraint that hid better designs, against your answer to item 16. The lead's advice: do not accept this winner; rank by the typical year, show stability beside the score instead of filtering on it, and retest the best designs on fresh seeds. A new declaration, so it needs your yes; the shared study of the rebuild may carry it. The audit and the Studio export of v3 wait for your answer.

**`run.lock`:** free (Lucid 2.1 v3's run and C5 released it, 2026-12-21). The Lucid execution-rules run v2 waits for your item 9.

**Words used here.** P is the share of simulated users ahead in cash, never a payout chance. A "pick" is only the
objective winner of a declared test. Each limit names its origin: the firm, the operator, or our own safeguard.

## 0. Foundations (finished and in use: never break these)

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| Stage 2's vendored engine (lockstep, gate, state_policy v12_noclose, adapter) and the P-14 / P-15 / P-16 identities, path for path | lead | DONE (foundation; `vendor/` read-only, E-002) | the identities re-run at every engine merge |
| The reader and its read ledger (`results/read_ledger.jsonl`), results with manifests, `run_clean.py`, the licence guard, identity tokens | lead | DONE (foundation) | -- |
| Firm rules: `vendor/stage2/config/rules.yaml`, `config/rules_extended.yaml`; no automated reading of firm sites (E-020 (2)) | lead | DONE (foundation) | per-firm re-reads before each firm's turn |
| Calendars: the eleven news publishers, BEA GDP, FOMC minutes, early closes (`config/calendar_*`; prop-fastlane reads them) | lead | DONE (foundation; E-383, E-387, E-424) | -- |
| Measures and multiplicity: `docs/MEASURES.md`, the journey measures; 0.05 / (k (k+1)); next k = 13 | lead | DONE (foundation) | -- |
| Conduct and execution rules: no hedging and no opposite positions across accounts or firms (firm rules and our conduct tier 1, D-145); 0 % payout denial in the verdict, placement off (our safeguard, D-234, D-289); entry latency 5 / 3 / 2 minutes, never below 2 (the operator, E-372); one position at a time and one trade per account a day (the operator's own rules, E-372); never copy trades | lead | DONE (foundation) | -- |
| The feature library (`features.py`, `triggers.py`, `components.py`) | lead | DONE (foundation) | -- |

## Stage 1 -- Parameters: the coin-flip baselines

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| I.1 Topstep baselines re-measured on 2020-2023: P-14, P-15, P-16 and the naive coin (H4) | lead | DONE (foundation; E-393: only the deciding readings may be cited) | -- |
| I.1 Limits, budgets, weights and delta* applied once from the baselines (`results/w42_r2_values.csv`) | lead | DONE (foundation; E-397, audited clean, caveats printed beside every limit) | -- |
| I.1 News-day release calendars, 2020-2023 | lead | DONE (foundation; E-383, E-387) | -- |
| I.1 Supply probe: how often five accounts sit idle | lead | DONE (reference; E-386, exploratory; its reading does not carry to the survey's stops, E-418) | -- |
| I.2 Levers built for the survey: per-phase reward-to-risk (Q-203c), the $1,000 daily loss limit election (Q-282), rotation and state sizing (Q-203b) | workers | DONE (foundation; E-402, E-405, E-374) | -- |
| I.3 The operator's checkpoint export and the state solve (Q-298, Q-304 to Q-306) | lead + worker | BLOCKED BY your pause (E-453; paused at the v1c exports, whose audit FAILs were diagnosed as the audit's misreading, E-452) | commit the audit fix parked uncommitted on wt/wt-survey -> re-audit both exports -> Studio check -> your review -> the re-solve at the $25 grid and K = 12 with the fee fix (E-442, E-445) |
| I.4 prop-fastlane's sweep line: calibration v2 (`50ad638becbe`), the fragility gate, sweep run 7b80 and its campaign json (the identity anchor); runs 6d48, 9201, ae3f, aa31 superseded | prop-fastlane | DONE (foundation; the superseded runs archived) | -- |
| I.4 Checkpoints B2, B2b and the placebo twins (the de-drift gate) | prop-fastlane | DONE (reference; failed, the de-drift gate dropped, RULEBOOK 2.11) | -- |
| I.4 **Lucid Flex 50K** baseline: done -- stop width, rule sensitivities, simple 1:1, consistency v1 and v2, the funded target at 0.5:1 (audit PASS; you kept the current pick instead: it makes more money), the export plan check | lead (prop-fastlane) | CODING (your yes 2026-12-20; the execution-rules search, I.5): pilot done (prop-fastlane e35dd5d, `results/lucid_exec_rules_pilot_2026-12-20.md`); declaration, red-team BLOCK fixed, fix check PASS (83aba00, `research/DECL_lucid_execution_rules_2026-12-20.md`); run v1 stopped after 2 of 12 settings with no passing design (the funded half was cut to 5 brackets before the 2-hour gate; diagnosis `results/lucid_exec_rules_stop_diagnosis_2026-12-20.md`, uncommitted); amendment v2 (gate before the cut) red-team PASS, not run: you replaced it 2026-12-20 with fixed brackets (no ATR stop; item 9); the redesign: step 1, finding the earlier stop and target research (your yes 2026-12-20), under way | run (under `run.lock`) -> fresh seeds (rule-2 tests 80801 / 80802; report 80803 / 80804) -> audit -> Studio (the winner likely needs a pin move: only your yes typed in the Studio chat) -> your confirmation |
| I.4 TPT EOD 50K: accepted at the fragility gate; the payout-aim sweep stopped (one firm at a time) | lead (prop-fastlane) | BLOCKED BY your confirmation of Lucid in the Studio | I.5's execution rules carried to TPT -> the aim sweep -> audit -> Studio -> your confirmation |
| I.4 Tradeify Select 50K | prop-fastlane | BLOCKED BY its FLAG (information only; B2, fragility, block-21 checks) | the funded-gap diagnosis, only if you ask for Tradeify |
| I.4 Topstep, MFFU, Apex, TradeDay, DayTraders plans | prop-fastlane | DONE (reference; an appendix, no follow-up) | -- |
| I.4 Bulenox and Earn2Trade | lead | DONE (archived; struck, their terms forbid automated access, E-454, E-456) | -- |
| I.5 Execution rules for every firm (the operator, 2026-12-20): ~~about 3 in 100 trades closed at the session end (a design above 5 % in any year is dropped)~~ amended 2026-12-20: no hard session-end limit, but no entry too close to the session close (a session-end exit should reflect timing, not resolution); fixed brackets (dollar risk, reward-to-risk, stop and target in points from evidence, contracts under the stage's limit), no ATR stop; risk above the daily loss limit only if it beats the best within-limit design by more than chance on fresh seeds (the same for floor handling); at least 90 % of trades resolved at target or stop within 2 hours, each year (widened trades reported apart) | lead | DONE (defined for Lucid) | carried to each firm in its turn |
| I.6 Stage 2's program U (the journey's ancestor): U1-U5 still apply; ranks 2-8 never run; nine lever families closed | -- | DONE (reference; parts set aside) | -- |

## Stage 2 -- Execution model: do real triggers beat the baseline? (the main line)

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| II.1 July-August trigger benchmarks (SERP v1-v4, the Execution Engine): about 30 specs, mostly killed; v4 found no direction information at its resolution | -- | DONE (reference) | -- |
| II.2 Stage 2B literature: hypotheses graded, mostly negative; the idea bank | -- | DONE (reference) | -- |
| II.3 Stage 2: the A4 coin-twin lift (the gains were schedules, not direction); program S, S1-S4; FV3-C, the only passed confirmation (P-06) | -- | DONE (reference / archived) | -- |
| II.4 This repository's trades-first programme (E-001 to E-205): F-01 (k = 10 spent), F-02 (k = 11 retired), F-03 (k = 12 spent), family R, B and B-ON parked (their feature library in use), RL3 kept as a component; Q-18: P-14's mean trade is negative, so the money comes from the contract | lead | DONE (reference) | -- |
| II.5 F-13, the 81-cell survey | lead | DONE (archived; shelved, E-384) | -- |
| II.6 F-14 trigger screen (372 variants) | lead + worker | DONE (reference; its calibration failed, the declaration at fault, E-394, E-395) | -- |
| II.7 F-15 trigger screen at 1:1 | lead + worker | DONE (reference; its one pick lost on 2022-2023, the short list is empty, E-409) | -- |
| II.8 **F-16 combined survey**: `p14` and `rl3` x per-phase reward-to-risk x daily loss limit x risk x rotation, 48 cells; declared and built, not pinned (Q-297, Q-297a/b, Q-299 to Q-301) | lead + worker | BLOCKED BY your pause (E-453) | lift the pause -> 1 review -> gatekeeper -> pin (F-16) -> your review of the checkpoint (I.3) -> the pre-gate baseline reading -> go row -> run -> the family power gate declared after the finalists (E-412) |
| II.9 Next family Q-302 / Q-303: why accounts sit idle; same-direction overlap as a lever | lead + worker | BLOCKED BY your pause (E-453) | measures amended -> declaration -> 1 review -> pin -> run |
| II.10 Benchmarks and costings (F-13 pilots r1-r10, Q-297a pilots, Q-300 measurements, Q-237 / Q-238 fast paths, H3 costings) | -- | DONE (reference) | -- |
| II.11 How prop-fastlane's per-firm baselines feed the trigger test (each firm is traded on its own execution protocol, E-202, so a trigger is scored on that firm's own baseline settings) | operator, then lead | BLOCKED BY your decision (P2) | your decision -> a design note -> 1 review |

## Stage 3 -- Confirmation, final exam and pilot

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| III.1 Re-run each firm's finalists on this repository's trusted engine (search years), E-455 | lead | BLOCKED BY finalists from Stage 1 and 2 | -- |
| III.2 History null H3-D: how often a design passes by a lucky history; must run before any 2024-2026 read | operator, then lead | BLOCKED BY finalists (E-455 (3)) and your choice of its course (E-330, E-337) | your choice -> declaration -> 1 review -> run |
| III.3 Owed before the final exam: the held-out test's form (Q-249), the family power gate (E-412), the three-firm brief (Q-256), the stress readings (Q-286), the XFA rule re-reads (E-450) | lead | BLOCKED BY finalists | each drafted -> 1 review -> pinned |
| III.4 Final exam on 2024-2026: once, every firm's finalists jointly (E-221), k = 13; the years stay sealed until then | lead | BLOCKED BY III.1-III.3 and your ruling on the sealed years | declaration -> 1 review -> pin -> one read -> audit |
| IV Campaign Studio (2C), display only: pinned to prop-fastlane 2cf6555; Lucid shown, not yet confirmed | Studio chat | BLOCKED BY your answer to item 17 (2.1 v3 is run and checked, not audited or exported) | export -> machine audit -> pin move on your yes in the Studio chat -> your confirmation |
| V Multi-firm portfolio: Stage 2 found Lucid seats worse than Topstep alone (D-577, D-601), but with Topstep-tuned trades (now forbidden) and Lucid's fees unpriced; re-opened per firm | lead | BLOCKED BY each firm's own baseline | -- |
| VI.1 Stage 3 Execution Terminal (the pilot tool): pinned to Stage 2 c561ec9 (FV3-C, Topstep only), so a pilot needs a new pin | -- | BLOCKED BY a final-exam pass | a new pin under a decision row -> pilot plan -> your go (manual entry, never automated orders) |
| VI.2 Stage 4 Marketing: a separate commercial track | -- | BLOCKED BY your decision on its uncommitted restructure | -- |

## Infrastructure and records

| Milestone | Owner | State | Remaining Gates |
|---|---|---|---|
| Project cleanup around the goal (`docs/cleanup_2026-12-20/HANDOFF.md` section 4; E-457) | lead | DONE (foundation; 19093d5, the fast tier and the identity passed: 1 E-457 and `docs/OPERATOR_COMMENTS.md`; 2 this board; 3 CLAUDE.md cut to the goal and the rules, the orchestration detail moved verbatim to `docs/ORCHESTRATION.md`, LEAD_ORIENTATION.md pointing to this board; 4 `TASK_QUEUE.md` cut to its live rows, the rest archived verbatim (E-458; the set-aside list below); 5 memory consolidated to nine notes, retired notes archived, not deleted; 6 global config: the Chrome permission for lucidtrading.com removed, the video plugin off in this repository; 7 a hook that reminds the lead, at the end of a turn that changed files but not this board, to update it (`scripts/hooks/board_reminder.py`); 8 Stage 2's clean worktrees removed (data links unlinked first, the data untouched), Stage 3's two clean merged worktrees removed, the pre-Stage folders and Desktop zips moved, not deleted, to `Desktop\Archive\Pre-Stage` (a README there; the purchased data moved unopened); 9 prop-fastlane's CLAUDE.md fixed and its superseded results moved to its archive folders, the Studio warned first) | your yes on the leftovers: 6 Stage 2 run checkouts and 2 locked Stage 2 worktrees; Stage 3's unmerged worktrees; this repository's own worktrees; deleting duplicate pre-Stage zips |
| The infrastructure freeze (E-384 (3)) and "no code changes here" (E-455 (4)) | lead | DONE (in force) | lifted for the cleanup only (E-457); ends when real trigger results land |
| Commit-speed fix: records form gate, frozen-study quarantine, parallel measurement (Q-293), the lock heartbeat (Q-308) | worker (wt-verify) | DONE (foundation; E-399, E-432) | -- |
| Commit-speed alarm (E-384 (6c)): full fast-tier hooks take hours; a records-only commit takes the full tier whenever an untracked file sits in the work tree (the hook's safeguard; the cleanup notes are excluded locally) | lead | BLOCKED BY the freeze (E-384 (3)) | a measured fix proposed after the cleanup |
| Your setup for the long run (`docs/OPERATOR_SETUP.md`): Windows Update restarts paused, the PC plugged in and never sleeping, memory-heavy apps closed | operator | QUEUED (before any long run) | the steps written -> you do them -> confirmed |
| Architecture audit for Opus 5.6: instructions, memory, boards, agents, chats (your request 2026-12-21) | a new chat | QUEUED (handoff `docs/HANDOFF_opus56_architecture_audit_2026-12-21.md`; Lucid 2.1 comes first) | the move to the new PC restored -> Lucid 2.1 v3 collected -> the audit (read-only) -> your choice of changes |

## Set aside (reopen only by a new decision row; E-458)

| Item | What it is | Why it waits |
|---|---|---|
| Q-139 | Q-17's reading, second version: fees and pay days per start, so two readings re-derive under every response | owed since E-201; no current milestone needs it |
| Q-98 | Q-86's spend reading from a clean checkout | owed since E-112; no current milestone needs it |
| Q-18b | P-14's stress checks completed per the audit (its check and run) | merged (E-135); the run never queued |
| Q-46 | Stage 2 D-566's buffer reading checked (exploratory) | owed; no current milestone needs it |
| Q-121c | a spot-check of a few sessions' ranges against Q-121's file | owed since E-179; RD-04 never used it |
| Q-133 | F-03's realised-risk path kept, and two of its readings computed from the file | owed since E-192 |
| Q-146 | RD-03's three should-fix items | RD-03 closed obsolete (E-384) |
| Q-217 | `_git` test helpers decode `git show` as UTF-8 | never closed; not verified fixed |
| Q-251, Q-252, Q-253, Q-255, Q-259, Q-260, Q-261 | quiet output, the pin lint, the safeguard-slimming list, pruning run checkouts, hook hardening, the stricter clean-run check, a slow test | the infrastructure freeze (E-384 (3), E-455 (4)) |
| Q-254 | one realistic-human stress arm | until a finalist exists |
| Q-256, Q-286 | the three-firm brief; two real-path stress readings | until finalists exist (carried in III.3) |

## Lineage (where each piece came from)

July-September 2026, before the Stage line (nothing imported now): SERP v2 -> SERP Execution Modeling (v1, scrapped by
the operator) -> v2 -> v3 -> SERP-v4 -> Contract Optimization Research, the Execution Engine -> PCEE -> the
Evaluation / XFA Optimization / Quantitative Research / Backtest Environment engines. From 2026-09-21: Stage 1 propsim
(Topstep), then Stage 1 multi-firm (the XFA Eval Repository) -> Stage 2B literature (grades ideas, never tests) ->
Stage 2 (campaigns; vendored here as the engine) -> Stage 2 Extended (this repository; the journey objective; the
confirmation engine since E-455) -> prop-fastlane (fast per-firm coin baselines, from 2026-12-18). Beside them: 2C
Campaign Studio (display), 3 Execution Terminal (the pilot tool), 4 Marketing (commercial).

## Lessons learned early (check before re-learning them; from the pre-Stage scan -- read its source before citing)

- Same-day correlation across accounts: five accounts do not diversify a bad day.
- Day-banking raised the payout probability (bears on the daily-loss-limit work).
- A touched target is not a filled target.
- Never reuse a P measured at one stop distance at another.
- Building at a higher reward-to-risk is a trap: the mean is carried by a few tail accounts and the median is a loss.
- Exact-touch fill conventions carry an uncertainty band far wider than sampling noise.
- Contract caps set stop floors.

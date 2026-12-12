# Task queue

Ranked: work that can cancel later work comes first. Only the lead edits this file (E-005); a worker's hand-back
proposes changes. Something needed that is not here is added under a decision row before it is done.

**Columns.** `owner` is the worktree (`%LOCALAPPDATA%\stage2-extended-wt\<owner>`, branch `wt/<owner>`) or `lead`
(on `master`) or `scout` (a read-only agent, no worktree). `state`: queued / running / review (hand-back in, the
lead's merge checklist pending) / done / blocked / NEEDS_OPERATOR. `weight`: **light** (reads, code, unit tests on
synthetic data with a time limit, small checks -- run in parallel) or **heavy** (reads the full bars, a solve, a
campaign, the engine beyond a few paths -- one at a time, under `run.lock`). `retries`: corrective cycles used of the
two allowed (DIRECTIVE Part 5 step 3); a third is `NEEDS_OPERATOR`.

Rows whose state begins with `done` are moved, verbatim and under their section, to [`docs/archive/TASK_QUEUE_ARCHIVE.md`](docs/archive/TASK_QUEUE_ARCHIVE.md) by `scripts/archive_queue.py` (Q-147).

## Phase 0 -- set up, then check the research is right (bootstrap Part 4)

| id | task | owner | state | depends on | weight | retries | row |
|---|---|---|---|---|---|---|---|

## Phase 1 -- research tracks (bootstrap Part 6; families start only after Q-08)

| id | task | owner | state | depends on | weight | retries | row |
|---|---|---|---|---|---|---|---|
| Q-187 | H3: the three-way test's null calibration and power runs (heavy, parts of 8 h at most) | lead | running (E-310: the stop's report audited, PASS WITH NOTES, collected; A3, the stress and the smaller-J report remain deferred by their rulings) | Q-167 stands, Q-170, H3's pin | heavy | 0 | E-246 |
| Q-188 | H4: the re-baseline -- the four baselines through the journey scorecard on the search years (the first real reading) | lead | done (E-393): the deciding readings audited clean; as-walked and cvar10 rows not cited (the operator's 'simplify') | Q-184 pinned, Q-185, Q-187, Q-172's search_cut | heavy | 0 | E-246 |
| Q-189 | W42-R2 applied to H4's readings (`scripts/wave42_r2_apply.py`, pinned E-299); the limits, budgets, weights and delta* pinned in one row before the survey | lead | done (E-397): applied once, audited HOLDS, the values pinned by sha256 | Q-188, Q-221, Q-243 (E-339) | light | 0 | E-246, E-296, E-299 |
| Q-190 | The Wave 5 Topstep design survey, then the MFFU and Lucid surveys | lead | queued (E-246) | Q-186, Q-189, Q-168 stands, Q-177, Q-180, Q-181 | heavy | 0 | E-246 |
| Q-188b | H4's fixes after the audit and the re-check: F-3 (the sigma-rule drops) diagnosed first, B-1, F-2's coin identity, B-2's exact-run classification, tests that can fail, rc-3 disk, labels, the worker-count lever, P-15 p5's re-run | wt-h4fix | done (E-393) | Q-188 | light | 0 | E-289 |
| Q-188d | The price-level scan's findings on the merged H4-B files (`be_open`'s name rule; the ratio-pair rules on reading and trade columns): each column diagnosed from its defining code, no value read; a price level kept out of anything committed, a false positive allow-listed with its reason | wt-h4fix | done (E-388): eight pair false positives listed, H4-C declared; no price level | Q-188c | light | 0 | E-309 |
| Q-217 | The test-encoding defect: `_git` helpers decode `git show` with utf-8 (in Q-188b) | wt-h4fix | running (E-289) | - | light | 0 | E-289 |
| Q-223 | F-13's exact-bound screen: gate keys on the trade table before the campaign; plateau gate-first; lazy real-path arms; baseline arms once per protocol; identities S-I1 to S-I3 | wt-survey | running (E-329: built with Q-234's reading call on wt/wt-survey, the red team's review stands; its fix round committing) | Q-215, Q-189 | light (S-I3's real-bar part heavy) | 0 | E-294 |
| Q-224 | MEASURES rows 28 and 29's stress arms (missed, late, worse fills) for F-13's finalists, as declared in F-13 | - | queued (E-294) | F-13's pin | light | 0 | E-294 |
| Q-225 | Parameterised trigger sources (the breakout's k, the marks' step and window), each with a shift-invariance test | - | queued (E-294) | Q-215 | light | 0 | E-294 |
| Q-235 | H3-D's declaration, `prereg/H3_three_way_deciding.md` (the plants, generator and replicate counts, its seeds by role), red-team read and pinned; cited by F-13 by sha256 | wt-h3a | held (E-329, E-330: the trimmed design does not fit, at the real rate by far; the operator decides H3-D's course) | Q-187's stop, Q-233 | light | 0 | E-311 |
| Q-236 | The records commit's test scope (E-207, an efficiency study, nothing changed until ruled): find by measurement every test whose result can depend on a record or a document (the four record files, `docs/`, `prereg/`): a static scan for reads, then each candidate file mutated and the whole fast tier run once against it; the proposal -- a tree whose change is records and documents only runs that measured set, any other change the full fast tier -- adopted only with the evidence, a decoy control and a red-team read | wt-verify | held (E-333; folded into Q-240) | - | light | 0 | E-313 |
| Q-238 | Q-237's fast path widened to F-13's design options (the evaluation's TierSizedDraw, room cap and stand-aside, the lever path's A10 and A12, `able` routing) under its own tolerance-zero identity to TB and the lever path, fixtures and mutants for each new branch, then wired as F-13's stage-1 screen evaluator (E-326 (3)); the existing replay path serves meanwhile | wt-verify | built and merged (E-336); its real-bar identity on the Mac (E-355) | Q-237 | light | 0 | E-326 |
| Q-239 | The clean-run guard (E-329 (4)): `extended/results.py` `clean_run_problem` accepts only the checkout `run_clean.py` made (its own stamp naming the commit, HEAD at that commit, the tree clean), with a refusing test of a tree placed under `stage2-extended-runs` with the marker; `fasttier_lock.is_main_worktree` stops reading such a clone as the lead's tree | wt-verify | running inside Q-245 (E-339) | - | light | 0 | E-329 |
| Q-241 | H3-D redesigned under the compute-first gate (E-333 (2)): pilot-and-scale with a full-J validation subset, start striding, D1 by exchangeability, larger lane batches, the Mac; a plan and its costing, no run | wt-h3a | review (E-337; R2 with the operator) | Q-237 | light | 0 | E-333 |
| Q-244 | The lanes-per-call bench (Q-241's R2 safeguard): c(L) and peak(L) up to 4,096 lanes a call on the fast path, a measurement not a result; real-bar timing, if needed, under the lock | wt-verify | superseded (E-339 (4): part of Q-247's pilot) | - | light | 0 | E-338 |
| Q-248 | H3-D right-sized (E-339 (3)): J with c_h * sqrt(Q) <= delta*/4, the freed compute on D2 and a small-J pass-line simulation across resampled histories with the era spread; amends Q-241's plan | wt-h3a | queued (E-339) | Q-189 | light | 0 | E-339 |
| Q-249 | The held-out test's form (E-339 (2)): limits relative to the baselines re-read on the held-out years plus a pinned margin; Holm across the finalists with the selection shrinkage beside; a successor to the pinned W42-R2, red-teamed; owed before F-HT | lead | queued (E-339) | - | light | 0 | E-339 |
| Q-251 | Quiet output and decision latency (E-340, G-7, G-11): agents' pytest `-q --tb=line` with full tracebacks to a log; the hook's one-line verdict and log path (output only); `scripts/status.py` prints the days since the last decision-changing reading and the next reading with its planned date | wt-verify | queued (E-340), after Q-245 | Q-245 | light | 0 | E-340 |
| Q-252 | The pin lint (E-340, P5-5): a declaration cannot be pinned without a measured c and a total T within 48 hours, or an E-326 brief on record; a refusing test | wt-verify | queued (E-340), after Q-251 | Q-245 | light | 0 | E-340 |
| Q-253 | The safeguard-slimming batch (E-340, G-2): each over-built layer listed with its cost in hours and what it protects, for the operator's ruling; nothing removed without it | lead | queued (E-340), after F-13's pin | - | light | 0 | E-340 |
| Q-254 | One realistic-human stress arm (E-340, G-13 / B-005): a session missed with probability q, late entries L + U(0, 5) min; beside, never deciding; F-13's finalists only, priced under E-333 | wt-fs1 | deferred (E-340) until F-13 has finalists | Q-214 | light | 0 | E-340 |
| Q-255 | Prune run checkouts whose outputs are collected into master (never H4-B's, never a failed run's record) | lead | queued (E-340) | - | light | 0 | E-340 |
| Q-256 | The three-firm link's decision brief to the operator (E-340, G-5): dates and each option's statistical cost, including Topstep spending NQ's held-out years alone | lead | deferred (E-340) until a Topstep finalist exists | Q-214 | light | 0 | E-340 |
| Q-259 | Hook and chain hardening (E-343): **first, Q-258's m-7 (`caffeinate -is`: the Mac slept on battery, E-348)**; the installed hook checks its own bytes against master's blob and runs master's committed scripts, never a tree's uncommitted copies (Q-245's m-1, m-11); `pc_chain` skips a run on record only when its stamp names the plan's commit and command (n-1); the chain's own exit codes kept apart from the runs' (n-2); Q-258's minors m-1 to m-5 and m-7 (E-345), with its staged follow-up tests; `run_clean --remove` retries a permission-denied removal of the checkout's git directory (OneDrive), and `pc_chain`'s pre-flight clean-up tolerates it (E-347); a non-guard recheck reason masks whole numbers too (E-348); Q-240's backstop, a warning when master's tip is more than a few records commits past its last full verdict (E-349) | wt-verify | queued (E-343), after Q-240 | Q-245 | light | 0 | E-343 |
| Q-260 | The stricter clean-run check (`extended/clean_stamp.py`) wired into the frozen guards of `extended/results.py` and `extended/reader.py` by a successor pin to W42-R1/R2 (E-343) | wt-verify | queued (E-343), after F-13's pin | Q-245 | light | 0 | E-343 |
| Q-261 | Diagnose the slow `test_the_pipeline_on_four_starts` (tests/test_q35_openings.py, tests/test_user_spend.py) failing at the reader's authorisation (held-out rule 3, no verdict row): a stale test or a real refusal; the failure stays on record (E-343) | scout | queued (E-343) | - | light | 0 | E-343 |
| Q-263 | F-13's runtime follow-up before the survey runs (E-347): Q-247's fix-check minors f-1 (an unpicklable worker exception is a refusal, never a crash; `HeldOutRefused`/`SupersededRefused` made picklable), f-2 (a deterministic worker MemoryError re-run serially once, then spent), f-3, f-4, f-5, f-6 | wt-fs1 | built 550baa0 (E-349); under review with Q-264 | Q-247 | light | 0 | E-347 |
| Q-264 | F-13's feasible space (E-349): one stop band for the route and the gate; a joint resolution ceiling k*(w) per session enforced at sampling; the draft's forced-flatten wording; the table gate's pass rate measured (below one in four: stop and report) | wt-fs1 | round 9 merged; pilot read (E-365); the redesign's levers in Q-273 and Q-274, FULL | Q-263 | light, bounded probes | 0 | E-349 |
| Q-280 | The trigger screen's declaration (`prereg/DRAFT_F-TS_trigger_screen.md`): trigger categories, each over its declared variant grid; latency by entry type; chosen on 2020-2021, confirmed once on 2022-2023, frozen and pinned before that read; red team before the pin | wt-features | PINNED as F-14 (E-381); before any bar: the reader purposes, the news data row, the calibration, the identities | - | light | 0 | E-372 |
| Q-282 | The DLL election modelled (E-372 (7)): a mode with the $1,000 daily loss limit and the doubled payout cap; A17's risk at most min(cushion to the trailing floor, the limit's room that day), replacing Q-203b's refusal under a daily loss limit; identities at the defaults | wt-levels | done (E-405) | Q-203b | light | 0 | E-372 |
| Q-203c | Per-phase w (Q-203b's brief item (3); E-374 (6)): the route takes a w for each phase (evaluation, funded opening trade, funded after it), each trade read at its own w, the redraw at each trade's own bracket's driftless odds; one w for all phases reproduces master byte for byte; with the red team's m-1 docstring and m-5 test (the router holds the wrapper) | wt-levels | done (E-402) | Q-203b | light | 0 | E-374 |
| Q-286 | Two real-path stress readings (E-375 (2)(a)), beside and never deciding: a gap-through-stop charge (a stop filled at the open of a bar opening beyond it) and cross-account daily P&L correlation with the share of days all five accounts lose together; declared in `docs/MEASURES.md` first under a red-team read; finalists only, priced under E-333 | wt-verify | queued (E-375), LIGHT | Q-203c | light | 0 | E-375 |
| Q-188e | Q-188b's remainder on the PC (E-380): B-2's classification for the coin and P-16 (clean, at 7ed79fb), Q-188d's check, H4-C, the four real audits and the auditor's note; then Q-188 and Q-189 | lead | done (E-392, E-393) | - | heavy | 0 | E-289, E-298, E-309 |
| Q-293 | The records tier's form gate (E-382): staged records valid UTF-8, DECISIONS.md HEAD's text plus appended well-formed rows with new ids, `mac_assignments.json` parses, a failure taking the full tier; then one re-measurement with only the mutations a gated commit can carry; no check weakened | wt-verify | done (E-399): merged; the freeze in force | - | light | 0 | E-382 |
| Q-294 | F-14's build (section 17): the six new sources, the runner's two runs against a reader interface, the calibration with R a parameter, the count, freeze and list guards, section 15's timings | wt-features | closed (E-395): built and merged; its calibration not passed -- the declaration's worlds (b); the operator: a new family at w = 1 only | F-14 (E-381) | light | 0 | E-381 |
| Q-294b | F-14's reader purposes `ts_choose` and `ts_rank` in `extended/reader.py`, from Q-294's design note; after Q-189 (E-299 (3)) | wt-features | done (E-406) | Q-189, Q-294 | light | 0 | E-381 |
| Q-294c | F-15 run 1's crash: the ranking-session count walks stored trading days only; sweep of run 1's and run 2's date loops (child of Q-296, E-396) | wt-features | done (E-407) | Q-294b | light | 0 | E-406 |
| Q-296 | F-15: F-14's trigger screen read at w = 1 only (E-395): the draft, the challenger brief and one red-team review, the gatekeeper's pin, the bracket-set change built, a new calibration clean run | wt-features | done (E-409): run 2 read once and audited; the short list empty | E-395 | light | 0 | E-381, E-394, E-395 |
| Q-297 | The combined survey's declaration (E-384 (1), E-385's bounds): triggers `p14` and `rl3` (F-15's short list empty, E-409); risk per trade at most 3 viable levels; per-phase R:R as at most 4 archetypes; the daily loss limit on/off; rotation and sizing at most 2 settings; staged pruning; its news handling declared; the cell count and cost computed under E-333 before drafting; challenger brief, one red-team review, the gatekeeper's pin | lead | queued (E-409) | E-409, Q-203c, Q-282 | light | 0 | E-384, E-385, E-409 |
| Q-274 | Q-238's compiled path for F-13's design arm, stress arms and baselines: the records adapter, its tolerance-zero real-bar identity, the baselines at the causal threshold; the real path on the kernel only if the strict option misses 48 h | wt-verify | held: not needed for the narrowed plan (E-372 (1)) | Q-238, Q-273 | light | 0 | E-365 |
| Q-267 | F-13's survey split across the PC and the Mac (E-349): designs partitioned, journals merged, equal to one machine's bytes | wt-fs1 | held (E-384): the Mac runs heavy partitions of the final combined survey when needed | Q-264, the pilot's T | light | 0 | E-349 |

## Done before the bootstrap (the handoff's section 7)

- [x] Charter -- `CHARTER.md` (E-001).
- [x] Stage 2 vendored read-only with its identity -- `vendor/stage2/`, `identity/stage2_identity.py`, `tests/` (E-002);
  the gate-row identity holding at all 500 registered paths of P-14 and P-16 from a clean clone (E-004).
- [x] First family declared before it is built -- `prereg/F-01_resting_order_level_atlas.md` (E-003).

## Later sides (handoff 3.3), each a family declared in its own row

- Payout policy for a user's first months (tested in Stage 2 for long-run growth only).
- Closing a crippled funded account at request -- only once Topstep answers (`docs/OPERATOR_SETUP.md` item 3).

## Closing checklist (CHARTER section 5)

- [ ] every declaration and outcome on record; the decision log complete
- [ ] every number in a document traced to a result file with a manifest
- [ ] `vendor/stage2/` unedited (`tests/test_vendor_integrity.py`) and its identity holding
- [ ] (A) a carried design, registered, audited and confirmed on unread data -- or (B) the documented negative result
